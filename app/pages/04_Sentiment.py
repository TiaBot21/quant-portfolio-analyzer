from __future__ import annotations
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import streamlit as st
st.set_page_config(page_title="Macro Sentiment | AQRF", layout="wide")

from utils.style import inject_css, render_header
from utils.i18n import T, DEFAULT_LANG
from sentiment.scraper import fetch_headlines
from sentiment.scorer import score_headlines
from utils.charts import sentiment_bar
import plotly.graph_objects as go

inject_css()
render_header()

lang         = st.session_state.get("lang", DEFAULT_LANG)
t            = T[lang]
is_it        = lang == "it"
ticker       = st.session_state.get("ticker", "AAPL")


st.markdown(f"## {t['sent_title']}")
st.markdown(
    f"""<div class="status-bar">
      <span class="pill accent">{ticker}</span>
      <span class="pill">NLP VADER</span>
      <span class="pill">Yahoo RSS</span>
    </div>""",
    unsafe_allow_html=True,
)
st.markdown(
    f"<p class='page-intro'>{t['sent_caption'].format(ticker=ticker)}</p>",
    unsafe_allow_html=True,
)

ctrl_left, ctrl_mid, ctrl_right = st.columns([3, 1, 2])
with ctrl_left:
    max_headlines = st.slider(
        t["sent_n_headlines"], 5, 25, 15,
        help="Numero di titoli da analizzare" if is_it else "Headlines to fetch",
    )
with ctrl_right:
    st.markdown("<br>", unsafe_allow_html=True)
    fetch_btn = st.button(t["sent_fetch_btn"], type="primary", use_container_width=True)

st.divider()

if fetch_btn or st.session_state.get("sentiment_ran"):
    st.session_state["sentiment_ran"] = True

    with st.spinner(t["sent_spinner_fetch"].format(ticker=ticker)):
        headlines = fetch_headlines(ticker, api_key=None, max_results=max_headlines)

    with st.spinner(t["sent_spinner_score"]):
        result = score_headlines(headlines)

    label_map_it = {"Bullish": "Rialzista", "Bearish": "Ribassista", "Neutral": "Neutrale"}
    display_label = label_map_it.get(result.label, result.label) if is_it else result.label
    COLOUR_MAP = {"Bullish": "#00ff88", "Bearish": "#ff3056", "Neutral": "#6b7fa3",
                  "Rialzista": "#00ff88", "Ribassista": "#ff3056", "Neutrale": "#6b7fa3"}
    label_colour = COLOUR_MAP.get(display_label, "#e8edf5")

    gauge_title = ("Punteggio Aggregato" if is_it else "Aggregate Score") + f" <b>{display_label}</b>"
    gauge_fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=result.compound,
        delta={"reference": 0, "valueformat": ".3f"},
        number={"valueformat": ".3f", "font": {"color": label_colour, "family": "JetBrains Mono", "size": 40}},
        title={"text": gauge_title, "font": {"color": "#e8edf5", "size": 13}},
        gauge={
            "axis":        {"range": [-1, 1], "tickcolor": "#6b7fa3", "tickfont": {"color": "#6b7fa3"}},
            "bar":         {"color": label_colour, "thickness": 0.28},
            "bgcolor":     "#1a2035",
            "bordercolor": "#1e2d4a",
            "steps": [
                {"range": [-1.0, -0.05], "color": "rgba(255,48,86,0.15)"},
                {"range": [-0.05, 0.05], "color": "rgba(107,127,163,0.10)"},
                {"range": [0.05, 1.0],   "color": "rgba(0,255,136,0.15)"},
            ],
            "threshold": {"line": {"color": label_colour, "width": 3}, "thickness": 0.75, "value": result.compound},
        },
    ))
    gauge_fig.update_layout(
        paper_bgcolor="#161b27", plot_bgcolor="#161b27",
        font={"color": "#e8edf5", "family": "Inter"},
        height=300, margin=dict(l=20, r=20, t=50, b=10),
    )

    col_gauge, col_kpi, col_bar = st.columns([3, 1, 2])

    with col_gauge:
        st.plotly_chart(gauge_fig, use_container_width=True)

    with col_kpi:
        st.markdown(
            f"""<div style="background:rgba{(0,255,136,30) if result.label=='Bullish' else (255,48,86,30) if result.label=='Bearish' else (107,127,163,30)};
                border:1px solid {label_colour};border-radius:8px;padding:12px;text-align:center;margin-bottom:12px;">
              <div style="font-size:0.6rem;color:#6b7fa3;letter-spacing:2px;text-transform:uppercase;margin-bottom:4px;">
                {t['sent_signal']}
              </div>
              <div style="font-size:1.5rem;font-weight:700;color:{label_colour};font-family:'JetBrains Mono';">
                {display_label}
              </div>
              <div style="font-size:1rem;color:{label_colour};font-family:'JetBrains Mono';margin-top:4px;">
                {result.compound:+.4f}
              </div>
            </div>""",
            unsafe_allow_html=True,
        )
        st.metric(t["sent_bullish"], result.n_bullish)
        st.metric(t["sent_bearish"], result.n_bearish)
        st.metric(t["sent_neutral"], result.n_neutral)

    with col_bar:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.plotly_chart(sentiment_bar(result.n_bullish, result.n_bearish, result.n_neutral),
                        use_container_width=True)

    st.markdown(
        f"<div class='section-divider'>{t['sent_table_title']}</div>",
        unsafe_allow_html=True,
    )
    if not result.headline_df.empty:
        st.dataframe(
            result.headline_df.style
                .background_gradient(subset=["Compound"], cmap="RdYlGn", vmin=-1, vmax=1)
                .format({"Compound": "{:+.4f}", "Positive": "{:.3f}",
                         "Negative": "{:.3f}", "Neutral": "{:.3f}"}),
            use_container_width=True,
            height=380,
        )

    with st.expander(t["sent_notes"], expanded=False):
        if is_it:
            st.markdown("""
VADER e boosters finanziari
Beat, upgrade, rally: +1.8 a +2.0
Downgrade, miss, crash: -2.0 a -2.5
Dividend, buyback: +1.2 a +1.5
Debt, recession, default: -0.8 a -2.5

Soglia positiva Rialzista e negativa Ribassista.
""")
        else:
            st.markdown("""
VADER and finance boosters
Beat, upgrade, rally: +1.8 to +2.0
Downgrade, miss, crash: -2.0 to -2.5
Dividend, buyback: +1.2 to +1.5
Debt, recession, default: -0.8 to -2.5

Threshold positive Bullish and negative Bearish.
""")

else:
    st.markdown(
        f"""<div style="text-align:center;padding:3.5rem 0;color:var(--text-muted);">
          <div style="font-size:1.05rem;font-weight:600;color:var(--text-primary);margin-bottom:0.4rem;">
            {'Nessuna analisi attiva' if is_it else 'No analysis yet'}
          </div>
          <div style="font-size:0.82rem;">{t['sent_info'].format(ticker=ticker)}</div>
        </div>""",
        unsafe_allow_html=True,
    )
