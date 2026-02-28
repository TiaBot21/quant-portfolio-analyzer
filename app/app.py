from __future__ import annotations
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import numpy as np
import pandas as pd
from dotenv import load_dotenv
load_dotenv()

_CHART_CFG = {"scrollZoom": True, "displayModeBar": True,
              "modeBarButtonsToRemove": ["lasso2d", "select2d"]}

st.set_page_config(
    page_title="AQRF | Aegis Quantitative Risk Framework",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from utils.style import inject_css, render_header, exec_row_html
from utils.i18n import T, LANGUAGES, DEFAULT_LANG
from data.data_loader import fetch_ohlcv, fetch_benchmark, align_to_benchmark
from strategies.backtester import run_backtest
from strategies.ma_crossover import MACrossoverStrategy
from strategies.mean_reversion import MeanReversionStrategy
from strategies.momentum import MomentumStrategy
from strategies.indicators import (
    compute_rsi, compute_atr, compute_adx,
    compute_volume_ma, compute_sma, compute_bollinger, compute_momentum,
)
from strategies.engine import apply_tp_sl, apply_rsi_filter, apply_atr_filter, apply_volume_filter
from strategies.playbooks import PLAYBOOKS, get_playbook
from risk.metrics import compute_all_metrics
from risk.monte_carlo import run_simulation
from risk.portfolio import compute_portfolio
from utils.charts import (
    candlestick_chart, equity_chart, return_histogram,
    correlation_heatmap, efficient_frontier_chart,
)

inject_css()
render_header()

from utils.ticker_catalog import all_tickers_by_category, extract_ticker

_cats = all_tickers_by_category()
_cat_names = list(_cats.keys())

ctrl_lang, ctrl_cat, ctrl_asset, ctrl_period = st.columns([0.8, 1.2, 1.8, 1.0])

with ctrl_lang:
    lang_label = list(LANGUAGES.keys())[list(LANGUAGES.values()).index(
        st.session_state.get("lang", DEFAULT_LANG)
    )] if st.session_state.get("lang", DEFAULT_LANG) in LANGUAGES.values() else list(LANGUAGES.keys())[0]
    lang_sel = st.selectbox("", list(LANGUAGES.keys()), index=list(LANGUAGES.keys()).index(lang_label),
                            label_visibility="collapsed", key="ctl_lang")
    lang = LANGUAGES[lang_sel]
    st.session_state["lang"] = lang

with ctrl_cat:
    cat_default = st.session_state.get("ctl_cat_mem", _cat_names[0])
    if cat_default not in _cat_names:
        cat_default = _cat_names[0]
    category = st.selectbox(
        "", _cat_names, index=_cat_names.index(cat_default),
        label_visibility="collapsed", key="ctl_cat",
        help="Categoria di asset" if lang == "it" else "Asset category",
    )
    st.session_state["ctl_cat_mem"] = category

with ctrl_asset:
    asset_options = _cats[category]
    prev_sel = st.session_state.get("ctl_asset_mem", asset_options[0])
    if prev_sel not in asset_options:
        prev_sel = asset_options[0]
    asset_sel = st.selectbox(
        "", asset_options, index=asset_options.index(prev_sel),
        label_visibility="collapsed", key="ctl_asset",
        help="Seleziona l'asset da analizzare" if lang == "it" else "Select the asset to analyse",
    )
    st.session_state["ctl_asset_mem"] = asset_sel
    ticker = extract_ticker(asset_sel)
    st.session_state["ticker"] = ticker

with ctrl_period:
    period_opts = ["6mo", "1y", "2y", "5y", "max"]
    period = st.select_slider("", options=period_opts,
                              value=st.session_state.get("ctl_period", "2y"),
                              key="ctl_period", label_visibility="collapsed",
                              help="Finestra storica" if lang == "it" else "Historical window")

st.session_state["period"] = period

rf_rate = float(st.session_state.get("rf_rate", 0.05))
slippage       = float(st.session_state.get("slippage", 0.0005))
commission     = float(st.session_state.get("commission", 1.0))
cost_of_borrow = float(st.session_state.get("cost_of_borrow", 0.005))

is_it = lang == "it"
t     = T[lang]

tab_dashboard, tab_alpha, tab_portfolio = st.tabs([
    "Dashboard" if is_it else "Dashboard",
    "Alpha Engine",
    "Portfolio Mode" if is_it else "Portfolio Mode",
])

with tab_dashboard:
    st.markdown(f"## {t['home_title']}")
    st.markdown(f"""<div class="status-bar">
      <span class="pill accent">{ticker}</span>
      <span class="pill">{period}</span>
      <span class="pill">rf {rf_rate*100:.2f}%</span>
    </div>""", unsafe_allow_html=True)
    
    loading_placeholder = st.empty()
    loading_placeholder.markdown(f"""
<div style="text-align:center;padding:3rem 0;">
  <div style="font-size:2rem;margin-bottom:0.6rem;animation:pulse 1.5s ease-in-out infinite;">⬡</div>
  <div style="font-size:0.9rem;color:var(--text-muted);">
    {'Download dati di mercato per' if is_it else 'Downloading market data for'}
    <strong style="color:var(--accent);">{ticker}</strong>
  </div>
  <div style="margin:1rem auto;width:200px;height:3px;background:var(--border);border-radius:2px;overflow:hidden;">
    <div style="width:60%;height:100%;background:linear-gradient(90deg,var(--accent),#0088cc);border-radius:2px;
         animation:loading-bar 1.2s ease-in-out infinite;"></div>
  </div>
</div>
<style>
@keyframes loading-bar {{
  0% {{ width:10%; margin-left:0; }}
  50% {{ width:60%; margin-left:20%; }}
  100% {{ width:10%; margin-left:90%; }}
}}
@keyframes pulse {{
  0%,100% {{ opacity:0.4; }}
  50% {{ opacity:1; }}
}}
</style>
""", unsafe_allow_html=True)

    df = fetch_ohlcv(ticker, period)
    loading_placeholder.empty() 

    if df.empty:
        st.error(t["home_error"].format(ticker=ticker))
    else:
        last_close = df["Close"].iloc[-1]
        prev_close = df["Close"].iloc[-2] if len(df) > 1 else last_close
        daily_chg  = (last_close - prev_close) / prev_close
        total_ret  = df["Close"].iloc[-1] / df["Close"].iloc[0] - 1
        vol_annual = df["Close"].pct_change().std() * 252**0.5
        n_days     = len(df)

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric(t["home_last_close"],  f"${last_close:,.2f}",
                  help="Prezzo di chiusura più recente" if is_it else "Most recent closing price")
        c2.metric(t["home_daily_chg"],   f"{daily_chg*100:+.2f}%", delta=f"{daily_chg*100:+.2f}%",
                  help="Variazione percentuale rispetto alla chiusura precedente" if is_it else "Percentage change vs previous close")
        c3.metric(t["home_period_ret"],  f"{total_ret*100:+.1f}%",
                  help="Rendimento cumulativo sull'intero periodo selezionato" if is_it else "Cumulative return over the selected period")
        c4.metric(t["home_vol"],         f"{vol_annual*100:.1f}%",
                  help="Deviazione standard annualizzata dei rendimenti giornalieri" if is_it else "Annualised standard deviation of daily returns")
        c5.metric(t["home_days"],        f"{n_days:,}",
                  help="Numero totale di giorni di trading nel dataset" if is_it else "Total trading days in the dataset")

        from strategies.indicators import compute_rsi, compute_atr
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots

        dash_range = st.select_slider(
            "Finestra grafico" if is_it else "Chart window",
            options=["1mo","3mo","6mo","1y","2y","max"],
            value="1y", key="dash_range",
        )
        n_bars = {"1mo":21,"3mo":63,"6mo":126,"1y":252,"2y":504,"max":len(df)}[dash_range]
        df_view = df.tail(n_bars)

        st.markdown(
            f"<div class='section-divider'>{'Grafico Prezzo Volume RSI' if is_it else 'Price Volume RSI Chart'}</div>",
            unsafe_allow_html=True,
        )

        rsi14_d = compute_rsi(df["Close"], 14).reindex(df_view.index)
        sma20_d = df["Close"].rolling(20).mean().reindex(df_view.index)
        sma50_d = df["Close"].rolling(50).mean().reindex(df_view.index)

        fig_dash = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            row_heights=[0.58, 0.22, 0.20],
            vertical_spacing=0.03,
            subplot_titles=(
                f"{ticker} {'Prezzo' if is_it else 'Price'}",
                "Volume",
                "RSI (14)",
            ),
        )

        fig_dash.add_trace(go.Candlestick(
            x=df_view.index,
            open=df_view["Open"], high=df_view["High"],
            low=df_view["Low"],   close=df_view["Close"],
            name=ticker,
            increasing_line_color="#00ff88", decreasing_line_color="#ff3056",
        ), row=1, col=1)
        fig_dash.add_trace(go.Scatter(x=df_view.index, y=sma20_d,
            line=dict(color="#00d4ff", width=1.5), name="SMA 20"), row=1, col=1)
        fig_dash.add_trace(go.Scatter(x=df_view.index, y=sma50_d,
            line=dict(color="#f5c518", width=1.5, dash="dot"), name="SMA 50"), row=1, col=1)

        if "Volume" in df_view.columns:
            vol_colours = ["#00ff88" if c >= o else "#ff3056"
                           for c, o in zip(df_view["Close"], df_view["Open"])]
            fig_dash.add_trace(go.Bar(
                x=df_view.index, y=df_view["Volume"],
                marker_color=vol_colours, name="Volume", showlegend=False,
            ), row=2, col=1)

        fig_dash.add_trace(go.Scatter(x=df_view.index, y=rsi14_d,
            line=dict(color="#a78bfa", width=1.8), name="RSI 14"), row=3, col=1)
        fig_dash.add_hline(y=70, line_dash="dash", line_color="#ff3056",
            line_width=1, annotation_text="OB", row=3, col=1)
        fig_dash.add_hline(y=30, line_dash="dash", line_color="#00ff88",
            line_width=1, annotation_text="OS", row=3, col=1)
        fig_dash.add_hrect(y0=70, y1=100, fillcolor="rgba(255,48,86,0.07)",
            line_width=0, row=3, col=1)
        fig_dash.add_hrect(y0=0, y1=30, fillcolor="rgba(0,255,136,0.07)",
            line_width=0, row=3, col=1)

        fig_dash.update_layout(
            paper_bgcolor="#161b27", plot_bgcolor="#0E1117",
            font=dict(family="Inter, JetBrains Mono", color="#e8edf5", size=11),
            xaxis_rangeslider_visible=False,
            height=600,
            legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#1e2d4a", borderwidth=1),
            hovermode="x unified",
            margin=dict(l=40, r=20, t=50, b=20),
        )
        for i in range(1, 4):
            fig_dash.update_xaxes(gridcolor="#1e2d4a", zeroline=False, row=i, col=1)
            fig_dash.update_yaxes(gridcolor="#1e2d4a", zeroline=False, row=i, col=1)
        fig_dash.update_yaxes(range=[0, 100], row=3, col=1)

        st.plotly_chart(fig_dash, use_container_width=True,
                        config=_CHART_CFG, key="dash_main_chart")

        with st.expander(t["home_raw_data"], expanded=False):
            st.dataframe(df.sort_index(ascending=False).head(100).style.format("{:.4f}"),
                         use_container_width=True)

with tab_alpha:
    st.markdown("## Alpha Engine")
    st.markdown(f"""<div class="status-bar">
      <span class="pill accent">{ticker}</span>
      <span class="pill">{period}</span>
      <span class="pill gold">Slip {slippage*100:.2f}%</span>
      <span class="pill gold">Comm ${commission:.0f}</span>
      <span class="pill gold">CoB {cost_of_borrow*100:.1f}%</span>
    </div>""", unsafe_allow_html=True)

    st.markdown(f"""<p class='page-intro'>{'Testa strategie di trading algoritmico su dati storici reali.' if is_it else 'Backtest algorithmic trading strategies on real historical data.'}</p>""",
                unsafe_allow_html=True)

    mode_a_label = "Playbook" if is_it else "Playbook"
    mode_b_label = "Builder" if is_it else "Builder"
    mode_a_desc = "Strategie pre-configurate pronte all'uso" if is_it else "Pre-built strategies ready to run"
    mode_b_desc = "Costruisci la tua strategia personalizzata" if is_it else "Build your own custom strategy"

    cur_mode = st.session_state.get("engine_mode_v2", "playbook")

    seg_left, seg_right = st.columns(2)
    with seg_left:
        sel_a = "border-color:var(--accent);background:rgba(0,212,255,0.06);" if cur_mode == "playbook" else "border-color:var(--border);background:transparent;"
        lbl_a_color = "var(--accent)" if cur_mode == "playbook" else "var(--text-muted)"
        st.markdown(f"""<div style="border:1.5px solid;{sel_a}border-radius:10px;padding:14px 16px;
             cursor:pointer;text-align:center;transition:all 0.2s;">
          <div style="font-size:1rem;font-weight:700;color:{lbl_a_color};margin-bottom:4px;">{mode_a_label}</div>
          <div style="font-size:0.72rem;color:var(--text-muted);line-height:1.4;">{mode_a_desc}</div>
        </div>""", unsafe_allow_html=True)
        if st.button("Seleziona " + mode_a_label, key="mode_sel_playbook", use_container_width=True):
            st.session_state["engine_mode_v2"] = "playbook"
            st.rerun()
    with seg_right:
        sel_b = "border-color:var(--accent);background:rgba(0,212,255,0.06);" if cur_mode == "builder" else "border-color:var(--border);background:transparent;"
        lbl_b_color = "var(--accent)" if cur_mode == "builder" else "var(--text-muted)"
        st.markdown(f"""<div style="border:1.5px solid;{sel_b}border-radius:10px;padding:14px 16px;
             cursor:pointer;text-align:center;transition:all 0.2s;">
          <div style="font-size:1rem;font-weight:700;color:{lbl_b_color};margin-bottom:4px;">{mode_b_label}</div>
          <div style="font-size:0.72rem;color:var(--text-muted);line-height:1.4;">{mode_b_desc}</div>
        </div>""", unsafe_allow_html=True)
        if st.button("Seleziona " + mode_b_label, key="mode_sel_builder", use_container_width=True):
            st.session_state["engine_mode_v2"] = "builder"
            st.rerun()

    use_playbook = cur_mode == "playbook"

    st.divider()

    if use_playbook:
        pb_header = "SELEZIONA PLAYBOOK" if is_it else "SELECT PLAYBOOK"
        st.markdown(f"<div class='section-label'>{pb_header}</div>", unsafe_allow_html=True)

        pb_cols = st.columns(len(PLAYBOOKS))
        selected_pb_id = st.session_state.get("selected_pb_id", PLAYBOOKS[0].id)

        for col, pb in zip(pb_cols, PLAYBOOKS):
            with col:
                is_selected = pb.id == selected_pb_id
                risk_colours = {"Conservative": "#00ff88", "Moderate": "#f5c518", "Aggressive": "#ff3056"}
                rc = risk_colours.get(pb.risk_profile, "#6b7fa3")
                border_col = "#00d4ff" if is_selected else "#1e2d4a"
                bg_col = "rgba(0,212,255,0.06)" if is_selected else "transparent"
                name = pb.name_it if is_it else pb.name_en
                st.markdown(f"""
<div style="border:1.5px solid {border_col};border-radius:10px;padding:12px 10px;
     background:{bg_col};cursor:pointer;text-align:center;min-height:100px;">
  <div style="font-size:0.85rem;font-weight:700;color:#e8edf5;margin-bottom:6px;">{name}</div>
  <div style="display:inline-block;background:rgba(0,0,0,0.3);border:1px solid {rc};
       border-radius:12px;padding:2px 8px;font-size:0.62rem;color:{rc};letter-spacing:1px;">
    {pb.risk_profile.upper()}
  </div>
  <div style="font-size:0.7rem;color:#6b7fa3;margin-top:8px;line-height:1.4;">
    TP {pb.tp_pct*100:.0f}% SL {pb.sl_pct*100:.0f}%
  </div>
</div>""", unsafe_allow_html=True)
                if st.button("Scegli" if is_it else "Choose", key=f"pb_{pb.id}",
                             use_container_width=True):
                    st.session_state["selected_pb_id"] = pb.id
                    st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        pb = get_playbook(st.session_state.get("selected_pb_id", PLAYBOOKS[0].id))
        desc = pb.description_it if is_it else pb.description_en
        entry_txt = pb.entry_it if is_it else pb.entry_en
        name = pb.name_it if is_it else pb.name_en
        risk_colours = {"Conservative": "#00ff88", "Moderate": "#f5c518", "Aggressive": "#ff3056"}
        rc = risk_colours.get(pb.risk_profile, "#6b7fa3")

        detail_left, detail_right = st.columns([3, 1])
        with detail_left:
            st.markdown(f"#### {name}")
            st.markdown(f"<p class='page-intro'>{desc}</p>", unsafe_allow_html=True)
            st.code(entry_txt, language="text")
        with detail_right:
            st.metric("Take Profit", f"{pb.tp_pct*100:.0f}%")
            st.metric("Stop Loss",   f"{pb.sl_pct*100:.0f}%")
            st.markdown(f"<span class='friction-badge' style='color:{rc};border-color:{rc};'>{pb.risk_profile}</span>",
                        unsafe_allow_html=True)

        run_pb = st.button("Esegui Playbook" if is_it else "Run Playbook",
                           type="primary", use_container_width=True)
        st.divider()

        if run_pb or st.session_state.get("pb_ran") == pb.id:
            st.session_state["pb_ran"] = pb.id
            with st.spinner("Esecuzione playbook" if is_it else "Running playbook"):
                df_raw       = fetch_ohlcv(ticker, period)
                benchmark_df = fetch_benchmark(period)
                if df_raw.empty:
                    st.error(t["alpha_no_data"].format(ticker=ticker))
                    st.stop()
                df_aligned, bm_aligned = align_to_benchmark(df_raw, benchmark_df)
                df_work = df_aligned.copy()
                signals  = pb.generate(df_work)
                result   = run_backtest(df_work, signals, benchmark_df=bm_aligned,
                    ticker=ticker, strategy_name=name,
                    slippage_pct=slippage, commission_flat=commission,
                    cost_of_borrow_annual=cost_of_borrow)
                metrics  = compute_all_metrics(result.daily_returns, result.equity_curve, rf_rate)
                try:
                    sim  = run_simulation(result.daily_returns.replace(0,float("nan")).dropna(),
                                          n_sims=2000, horizon=21, seed=42)
                    var95 = sim.var
                except Exception:
                    var95 = 0.0

            st.markdown(exec_row_html(metrics.sharpe, metrics.max_drawdown, var95, lang),
                        unsafe_allow_html=True)

            indicators = {}
            for col_name in ["SMA_Short","SMA_Long","BB_Upper","BB_Lower"]:
                if col_name in df_work.columns:
                    indicators[col_name.replace("_"," ")] = df_work[col_name]

            ch1, ch2 = st.columns(2)
            with ch1:
                st.plotly_chart(candlestick_chart(df_work.tail(252), ticker=ticker,
                    indicators=indicators or None), use_container_width=True,
                    config=_CHART_CFG, key="pb_candle")
            with ch2:
                st.plotly_chart(equity_chart(result.equity_curve, result.benchmark_curve,
                    strategy_name=name, benchmark_name="SPY"), use_container_width=True,
                    config=_CHART_CFG, key="pb_equity")

            st.plotly_chart(return_histogram(result.daily_returns,
                title=f"{name} {'Distribuzione Rendimenti' if is_it else 'Return Distribution'}"),
                use_container_width=True, config=_CHART_CFG, key="pb_hist")

            if not result.trades.empty:
                with st.expander(("Log Operazioni" if is_it else "Trade Log") +
                                 f" ({len(result.trades)} trade)", expanded=False):
                    st.dataframe(result.trades.set_index("Date"), use_container_width=True)
        else:
            st.info("Seleziona un playbook e clicca Esegui Playbook." if is_it
                             else "Select a playbook above and click Run Playbook.")

    else:
        st.markdown(f"<div class='section-label'>{'SEGNALE PRIMARIO' if is_it else 'PRIMARY SIGNAL'}</div>",
                    unsafe_allow_html=True)

        sig_opts_it = ["MA Crossover", "Bollinger Mean Reversion", "Momentum", "RSI Levels"]
        sig_opts_en = ["MA Crossover", "Bollinger Mean Reversion", "Momentum", "RSI Levels"]
        sig_choice = st.radio("", sig_opts_it if is_it else sig_opts_en, horizontal=True,
                              label_visibility="collapsed", key="builder_sig")
        sig_idx = (sig_opts_it if is_it else sig_opts_en).index(sig_choice)

        p1, p2, p3, p4 = st.columns(4)
        if sig_idx == 0:
            with p1: short_w = st.slider("SMA Veloce" if is_it else "Fast SMA", 5, 50, 20, key="b_ma_s")
            with p2: long_w  = st.slider("SMA Lenta" if is_it else "Slow SMA", 20, 200, 50, key="b_ma_l")
            with p3: allow_short_b = st.checkbox("Abilita Short" if is_it else "Enable Short",
                                                  key="b_allow_short")
        elif sig_idx == 1:
            with p1: bb_win = st.slider("Finestra BB" if is_it else "BB Window", 5, 60, 20, key="b_bb_w")
            with p2: bb_std = st.slider("Std Dev Bande" if is_it else "Band Std Dev", 1.0, 3.5, 2.0, step=0.25, key="b_bb_s")
        elif sig_idx == 2:
            with p1: mom_lb = st.slider("Lookback giorni" if is_it else "Lookback days", 5, 120, 21, key="b_mom")
        else:
            with p1: rsi_entry = st.slider("RSI Entrata" if is_it else "RSI Entry", 10, 50, 30, key="b_rsi_e")
            with p2: rsi_exit  = st.slider("RSI Uscita" if is_it else "RSI Exit", 50, 90, 60, key="b_rsi_x")

        with st.expander("Filtri Aggiuntivi" if is_it else "Additional Filters", expanded=False):
            f1, f2, f3 = st.columns(3)

            with f1:
                use_rsi_filter = st.checkbox("Filtro RSI" if is_it else "RSI Filter", key="b_f_rsi")
                if use_rsi_filter:
                    rsi_lo = st.slider("RSI min entry", 0, 50, 20, key="b_rsi_lo",
                                       help="Soglia RSI minima" if is_it else "Minimum RSI threshold")
                    rsi_hi = st.slider("RSI max entry", 50, 100, 70, key="b_rsi_hi",
                                       help="Soglia RSI massima" if is_it else "Maximum RSI threshold")
            with f2:
                use_atr_filter = st.checkbox("Filtro ATR" if is_it else "ATR Filter", key="b_f_atr")
                if use_atr_filter:
                    atr_mult = st.slider("ATR min moltiplicatore" if is_it else "Min ATR multiplier",
                                         0.5, 2.0, 0.8, step=0.1, key="b_atr_m",
                                         help="Volatilità minima richiesta" if is_it else "Min volatility required")
            with f3:
                use_vol_filter = st.checkbox("Filtro Volume" if is_it else "Volume Filter", key="b_f_vol")
                if use_vol_filter:
                    vol_mult = st.slider("Volume min moltiplicatore" if is_it else "Min Volume multiplier",
                                         1.0, 3.0, 1.4, step=0.1, key="b_vol_m",
                                         help="Volume minimo richiesto" if is_it else "Min volume required")

        with st.expander("Gestione del Rischio" if is_it else "Risk Management", expanded=False):
            r1, r2, r3 = st.columns(3)
            with r1: use_tp = st.checkbox("Take Profit %", value=True, key="b_use_tp")
            if use_tp:
                with r1: tp_val = st.slider("TP %", 2.0, 50.0, 12.0, step=1.0, key="b_tp") / 100.0
            else:
                tp_val = 999.0

            with r2: use_sl = st.checkbox("Stop Loss %", value=True, key="b_use_sl")
            if use_sl:
                with r2: sl_val = st.slider("SL %", 1.0, 30.0, 6.0, step=0.5, key="b_sl") / 100.0
            else:
                sl_val = 999.0

        st.markdown("<br>", unsafe_allow_html=True)
        run_builder = st.button("Esegui Builder" if is_it else "Run Builder",
                                type="primary", use_container_width=True)
        st.divider()

        if run_builder or st.session_state.get("builder_ran"):
            st.session_state["builder_ran"] = True
            with st.spinner(
                ("Download dati storici e generazione segnali" if is_it
                 else "Downloading historical data generating signals")):
                df_raw       = fetch_ohlcv(ticker, period)
                benchmark_df = fetch_benchmark(period)
                if df_raw.empty:
                    st.error(t["alpha_no_data"].format(ticker=ticker))
                    st.stop()
                df_aligned, bm_aligned = align_to_benchmark(df_raw, benchmark_df)
                df_work = df_aligned.copy()
                close   = df_work["Close"]

                if sig_idx == 0:
                    strategy = MACrossoverStrategy(min(short_w,long_w-1), max(long_w,short_w+1),
                                                   allow_short=allow_short_b)
                    raw_sig = strategy.generate_signals(df_work)
                elif sig_idx == 1:
                    strategy = MeanReversionStrategy(window=bb_win, num_std=bb_std)
                    raw_sig = strategy.generate_signals(df_work)
                elif sig_idx == 2:
                    strategy = MomentumStrategy(lookback=mom_lb)
                    raw_sig = strategy.generate_signals(df_work)
                else:
                    rsi_s = compute_rsi(close, 14)
                    raw_sig = pd.Series(0, index=close.index)
                    raw_sig[rsi_s <= rsi_entry] = 1
                    raw_sig[rsi_s >= rsi_exit]  = 0
                    df_work["RSI"] = rsi_s

                filtered_sig = raw_sig.copy()
                if use_rsi_filter:
                    rsi_for_filter = compute_rsi(close, 14)
                    filtered_sig = apply_rsi_filter(filtered_sig, rsi_for_filter, rsi_lo, rsi_hi)
                if use_atr_filter:
                    atr_s = compute_atr(df_work, 14)
                    filtered_sig = apply_atr_filter(filtered_sig, atr_s, atr_mult)
                if use_vol_filter:
                    vol    = df_work.get("Volume", pd.Series(1, index=close.index))
                    vol_ma = compute_volume_ma(vol, 20)
                    filtered_sig = apply_volume_filter(filtered_sig, vol, vol_ma, vol_mult)

                final_sig = apply_tp_sl(filtered_sig, close, tp_val, sl_val)

                builder_name = f"Custom {sig_choice.split()[1] if ' ' in sig_choice else sig_choice}"
                result   = run_backtest(df_work, final_sig, benchmark_df=bm_aligned,
                    ticker=ticker, strategy_name=builder_name,
                    slippage_pct=slippage, commission_flat=commission,
                    cost_of_borrow_annual=cost_of_borrow)
                metrics  = compute_all_metrics(result.daily_returns, result.equity_curve, rf_rate)
                try:
                    sim  = run_simulation(result.daily_returns.replace(0,float("nan")).dropna(),
                                          n_sims=2000, horizon=21, seed=42)
                    var95 = sim.var
                except Exception:
                    var95 = 0.0

            active_filters = []
            if use_rsi_filter: active_filters.append(f"RSI [{rsi_lo} {rsi_hi}]")
            if use_atr_filter:  active_filters.append(f"ATR {atr_mult:.1f}")
            if use_vol_filter:  active_filters.append(f"Vol {vol_mult:.1f}")
            if use_tp:          active_filters.append(f"TP {tp_val*100:.0f}%")
            if use_sl:          active_filters.append(f"SL {sl_val*100:.0f}%")

            if active_filters:
                pills = "".join(f"<span class='pill'>{f}</span> " for f in active_filters)
                st.markdown(f"<div class='status-bar'>{pills}</div>", unsafe_allow_html=True)

            trade_count = len(result.trades)
            base_count  = int((raw_sig.diff().fillna(0).abs() > 0).sum())
            st.caption(f"{'Trade filtrati:' if is_it else 'Filtered trades:'} {trade_count}"
                       f"  {'Segnali base:' if is_it else 'Base signals:'} {base_count}")

            st.markdown(exec_row_html(metrics.sharpe, metrics.max_drawdown, var95, lang),
                        unsafe_allow_html=True)

            indicators_b = {}
            for col_name in ["SMA_Short","SMA_Long","BB_Upper","BB_Lower"]:
                if col_name in df_work.columns:
                    indicators_b[col_name.replace("_"," ")] = df_work[col_name]

            ch1, ch2 = st.columns(2)
            with ch1:
                st.plotly_chart(candlestick_chart(df_work.tail(252), ticker=ticker,
                    indicators=indicators_b or None), use_container_width=True,
                    config=_CHART_CFG, key="bld_candle")
            with ch2:
                st.plotly_chart(equity_chart(result.equity_curve, result.benchmark_curve,
                    strategy_name=builder_name, benchmark_name="SPY"), use_container_width=True,
                    config=_CHART_CFG, key="bld_equity")

            st.plotly_chart(return_histogram(result.daily_returns,
                title=f"{builder_name} {'Distribuzione Rendimenti' if is_it else 'Return Distribution'}"),
                use_container_width=True, config=_CHART_CFG, key="bld_hist")

            if not result.trades.empty:
                with st.expander(("Log Operazioni" if is_it else "Trade Log") +
                                 f" ({trade_count} trade)", expanded=False):
                    st.dataframe(result.trades.set_index("Date"), use_container_width=True)
        else:
            st.markdown(f"""<div style="text-align:center;padding:2.5rem 0;color:var(--text-muted);">
              <div style="font-size:1rem;font-weight:600;color:var(--text-primary);margin-bottom:0.4rem;">
                {'Configura la tua strategia' if is_it else 'Configure your strategy'}
              </div>
              <div style="font-size:0.8rem;">
                {'Scegli segnale e premi Esegui Builder.' if is_it
                 else 'Pick a signal, then press Run Builder.'}
              </div>
            </div>""", unsafe_allow_html=True)

with tab_portfolio:
    st.markdown("## Portfolio Mode")
    st.markdown(f"<p class='page-intro'>{'Inserisci ticker per analizzare correlazioni e frontiera efficiente.' if is_it else 'Enter tickers to analyse correlations and the efficient frontier.'}</p>",
                unsafe_allow_html=True)

    st.markdown(f"<div class='section-label'>{'COMPOSIZIONE PORTAFOGLIO' if is_it else 'PORTFOLIO COMPOSITION'}</div>",
                unsafe_allow_html=True)

    with st.form("portfolio_form"):
        defaults = ["AAPL","MSFT","GOOGL","JPM","GLD"]
        n_assets = st.slider("N asset", 3, 7, 5, key="port_n_main")
        ticker_cols = st.columns(n_assets)
        port_tickers: list[str] = []
        for i, col in enumerate(ticker_cols):
            with col:
                tk = st.text_input(f"{i+1}", value=defaults[i] if i < len(defaults) else "SPY",
                                   key=f"pt_{i}").upper().strip()
                port_tickers.append(tk)

        use_equal = st.checkbox("Pesi uguali" if is_it else "Equal Weights", value=True, key="pt_eq")
        if not use_equal:
            st.markdown("**" + ("Pesi" if is_it else "Weights") + "**")
            wc = st.columns(n_assets)
            raw_w = []
            for i, (col, tk) in enumerate(zip(wc, port_tickers)):
                with col:
                    w = st.number_input(f"{tk}", 0.0, 100.0, 100.0/n_assets, step=1.0, key=f"pw_{i}")
                    raw_w.append(w)
            weights = np.array(raw_w, dtype=float)
        else:
            weights = np.ones(n_assets) / n_assets

        run_port = st.form_submit_button(
            "Calcola Portafoglio" if is_it else "Compute Portfolio",
            type="primary", use_container_width=True,
        )
    st.divider()

    if run_port or st.session_state.get("port_ran_main"):
        st.session_state["port_ran_main"] = True
        with st.spinner(
            ("Download dati e calcolo Frontiera Efficiente" if is_it
             else "Downloading data and computing Efficient Frontier")):
            returns_dict: dict[str, pd.Series] = {}
            failed_tickers: list[str] = []
            for tk in port_tickers:
                d = fetch_ohlcv(tk, period)
                if d.empty: failed_tickers.append(tk)
                else: returns_dict[tk] = d["Close"].pct_change().dropna()

            if len(returns_dict) < 2:
                st.error("Dati insufficienti" if is_it else "Not enough data")
                st.stop()
            if failed_tickers:
                st.warning(f"Ticker non trovati: {', '.join(failed_tickers)}")

            returns_df   = pd.DataFrame(returns_dict).dropna()
            valid_tickers = list(returns_df.columns)
            w = weights[:len(valid_tickers)]
            port_result  = compute_portfolio(returns_df, w, rf_rate=rf_rate)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Rendimento Ann." if is_it else "Ann. Return",    f"{port_result.port_return*100:+.2f}%")
        c2.metric("Volatilità Ann." if is_it else "Ann. Volatility", f"{port_result.port_vol*100:.2f}%")
        c3.metric("Sharpe Portafoglio" if is_it else "Portfolio Sharpe", f"{port_result.port_sharpe:.3f}")
        c4.metric("Varianza",   f"{port_result.port_vol**2*100:.4f}%²",
                  help="wTw")

        st.markdown(f"<div class='section-divider'>{'Matrice di Correlazione' if is_it else 'Correlation Matrix'}</div>",
                    unsafe_allow_html=True)
        st.plotly_chart(correlation_heatmap(port_result.corr_matrix),
                        use_container_width=True, config=_CHART_CFG, key="port_heatmap")

        st.markdown(f"<div class='section-divider'>{'Metriche per Asset' if is_it else 'Per-Asset Metrics'}</div>",
                    unsafe_allow_html=True)
        pa = port_result.per_asset.copy()
        pa["Weight"]      = pa["Weight"].map("{:.1%}".format)
        pa["Ann. Return"] = pa["Ann. Return"].map("{:+.2%}".format)
        pa["Ann. Vol"]    = pa["Ann. Vol"].map("{:.2%}".format)
        pa["Sharpe"]      = pa["Sharpe"].map("{:.3f}".format)
        st.dataframe(pa.set_index("Ticker"), use_container_width=True)

        st.markdown(f"<div class='section-divider'>{'Frontiera Efficiente' if is_it else 'Efficient Frontier'}</div>",
                    unsafe_allow_html=True)
        import numpy as np_inner
        asset_vols = np_inner.sqrt(np_inner.diag(port_result.cov_matrix.values))
        asset_rets = (returns_df.mean() * 252).values
        st.plotly_chart(efficient_frontier_chart(
            port_result.frontier, port_result.port_vol, port_result.port_return,
            valid_tickers, asset_vols, asset_rets),
            use_container_width=True, config=_CHART_CFG, key="port_frontier")

    else:
        st.markdown(f"""<div style="text-align:center;padding:3.5rem 0;color:var(--text-muted);">
          <div style="font-size:1.05rem;font-weight:600;color:var(--text-primary);margin-bottom:0.5rem;">
            {'Componi il tuo portafoglio' if is_it else 'Build your portfolio'}
          </div>
        </div>""", unsafe_allow_html=True)
