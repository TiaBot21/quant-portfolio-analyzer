from __future__ import annotations
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import streamlit as st
st.set_page_config(page_title="Risk Metrics | AQRF", layout="wide")

from utils.style import inject_css, render_header
from utils.i18n import T, DEFAULT_LANG
from data.data_loader import fetch_ohlcv, fetch_benchmark, align_to_benchmark
from strategies.ma_crossover import MACrossoverStrategy
from strategies.backtester import run_backtest
from risk.metrics import compute_all_metrics, drawdown_series
from utils.charts import drawdown_chart, return_histogram, equity_chart

inject_css()
render_header()

lang           = st.session_state.get("lang", DEFAULT_LANG)
t              = T[lang]
is_it          = lang == "it"
ticker         = st.session_state.get("ticker", "AAPL")
period         = st.session_state.get("period", "2y")
rf_rate        = float(st.session_state.get("rf_rate", 0.05))
slippage       = float(st.session_state.get("slippage", 0.0005))
commission     = float(st.session_state.get("commission", 1.0))
cost_of_borrow = float(st.session_state.get("cost_of_borrow", 0.005))

st.markdown(f"## {t['risk_title']}")
st.markdown(
    f"""<div class="status-bar">
      <span class="pill accent">{ticker}</span>
      <span class="pill">{period}</span>
      <span class="pill">rf {rf_rate*100:.2f}%</span>
      <span class="pill">MA 20/50</span>
    </div>""",
    unsafe_allow_html=True,
)
st.markdown(
    f"<p class='page-intro'>{t['risk_caption'].format(ticker=ticker, period=period)}</p>",
    unsafe_allow_html=True,
)

with st.spinner(t["risk_spinner"]):
    df           = fetch_ohlcv(ticker, period)
    benchmark_df = fetch_benchmark(period)

if df.empty:
    st.error(t["risk_error"].format(ticker=ticker))
    st.stop()

df_aligned, bm_aligned = align_to_benchmark(df, benchmark_df)
strategy = MACrossoverStrategy(short_window=20, long_window=50)
signals  = strategy.generate_signals(df_aligned)
result   = run_backtest(df_aligned, signals, benchmark_df=bm_aligned, ticker=ticker,
                        slippage_pct=slippage, commission_flat=commission,
                        cost_of_borrow_annual=cost_of_borrow)
m    = compute_all_metrics(result.daily_returns, result.equity_curve, rf_rate)
bm_m = compute_all_metrics(result.benchmark_returns, result.benchmark_curve, rf_rate)

def _fmt_pct(v: float)   -> str: return f"{v*100:+.2f}%"
def _fmt_ratio(v: float) -> str: return f"{v:.3f}"

tab1, tab2 = st.tabs([t["risk_tab_strategy"], t["risk_tab_benchmark"]])

for tab, metrics, is_strategy in [(tab1, m, True), (tab2, bm_m, False)]:
    with tab:
        row1 = st.columns(4)
        row1[0].metric(t["risk_sharpe"],    _fmt_ratio(metrics.sharpe),
                       delta=None, help="Return per unit of total risk")
        row1[1].metric(t["risk_sortino"],   _fmt_ratio(metrics.sortino),
                       help="Return per unit of downside risk only")
        row1[2].metric(t["risk_mdd"],       _fmt_pct(metrics.max_drawdown),
                       help="Worst peak to trough equity decline")
        row1[3].metric(t["risk_cagr"],      _fmt_pct(metrics.cagr),
                       help="Compound Annual Growth Rate")

        row2 = st.columns(4)
        row2[0].metric(t["risk_calmar"],    _fmt_ratio(metrics.calmar),
                       help="CAGR / |Max Drawdown|")
        row2[1].metric(t["risk_vol"],       _fmt_pct(metrics.volatility_annual),
                       help="Annualised daily return std dev")
        row2[2].metric(t["risk_win_rate"],  f"{metrics.win_rate*100:.1f}%")
        row2[3].metric(t["risk_total_ret"], _fmt_pct(metrics.total_return))

        mdd_pct = abs(metrics.max_drawdown) * 100
        mdd_cls = "red" if mdd_pct > 20 else "gold" if mdd_pct > 10 else ""
        st.markdown(
            f"""<div style="margin-top:0.5rem;padding:8px 14px;background:var(--bg-card);
                border-left:3px solid {'#ff3056' if mdd_cls=='red' else '#f5c518' if mdd_cls=='gold' else '#1e2d4a'};
                border-radius:0 6px 6px 0;font-size:0.78rem;color:var(--text-muted);">
              {t['risk_mdd_period']}: &nbsp;
              <span style="font-family:'JetBrains Mono',monospace;color:var(--text-primary);">
                {metrics.mdd_start.strftime('%b %Y')} to {metrics.mdd_end.strftime('%b %Y')}
              </span>
              &nbsp;&middot;&nbsp; <span style="color:{'#ff3056' if mdd_cls=='red' else '#f5c518' if mdd_cls=='gold' else '#6b7fa3'}">
                -{mdd_pct:.1f}%
              </span>
            </div>""",
            unsafe_allow_html=True,
        )

st.markdown(
    f"<div class='section-divider'>{'Curva Equity' if is_it else 'Equity Curve'}</div>",
    unsafe_allow_html=True,
)
st.plotly_chart(
    equity_chart(result.equity_curve, result.benchmark_curve,
                 strategy_name=strategy.name, benchmark_name=t["risk_tab_benchmark"]),
    use_container_width=True,
)

st.markdown(
    f"<div class='section-divider'>{t['risk_uw_chart']}</div>",
    unsafe_allow_html=True,
)
dd_s = drawdown_series(result.equity_curve)
st.plotly_chart(drawdown_chart(dd_s), use_container_width=True)

st.markdown(
    f"<div class='section-divider'>{t['risk_dist_title']}</div>",
    unsafe_allow_html=True,
)
col_a, col_b = st.columns(2)
with col_a:
    st.plotly_chart(return_histogram(result.daily_returns, title=t["risk_dist_s"]),
                    use_container_width=True)
with col_b:
    st.plotly_chart(return_histogram(result.benchmark_returns, title=t["risk_dist_b"]),
                    use_container_width=True)

with st.expander(t["risk_notes"], expanded=False):
    if is_it:
        st.markdown("""
Indice di Sharpe: $S = \\frac{E[R_p - R_f]}{\\sigma_p} \\cdot \\sqrt{252}$

Indice di Sortino: $\\text{Sortino} = \\frac{E[R_p - R_f]}{\\sigma_{\\text{ribasso}}} \\cdot \\sqrt{252}$

Max Drawdown: $\\text{MDD} = \\max_t \\left(\\frac{\\text{Picco}_t - \\text{Valle}_t}{\\text{Picco}_t}\\right)$

Calmar: CAGR / |MDD|. Più alto = maggior rendimento per unità di perdita peggiore.

Friction attiva: Slippage, Commissione piatta e Cost of Borrow.
""")
    else:
        st.markdown("""
Sharpe: $S = \\frac{E[R_p - R_f]}{\\sigma_p} \\cdot \\sqrt{252}$

Sortino: $\\text{Sortino} = \\frac{E[R_p - R_f]}{\\sigma_{\\text{downside}}} \\cdot \\sqrt{252}$

Max Drawdown: $\\text{MDD} = \\max_t \\left(\\frac{\\text{Peak}_t - \\text{Trough}_t}{\\text{Peak}_t}\\right)$

Calmar: CAGR / |MDD|. Higher = more return per unit of historical worst-case loss.

Friction: Slippage, flat Commission and Cost of Borrow.
""")
