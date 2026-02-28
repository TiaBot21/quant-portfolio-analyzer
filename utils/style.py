"""
Dark Pool CSS Theme Injector  (v2 — Bloomberg Brutalist)
=========================================================
"""

from __future__ import annotations
import streamlit as st


_DARK_POOL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

:root {
    --bg-primary:   #0E1117;
    --bg-secondary: #161b27;
    --bg-card:      #1a2035;
    --accent:       #00d4ff;
    --accent-green: #00ff88;
    --accent-red:   #cc2233;
    --accent-red-bright: #ff3056;
    --accent-gold:  #f5c518;
    --text-primary: #e8edf5;
    --text-muted:   #8899b8;
    --border:       #1e2d4a;
    --glow:         rgba(0, 212, 255, 0.12);
    --bg-positive:  rgba(0,255,136,0.06);
    --bg-negative:  rgba(255,48,86,0.06);
}

html, body, [data-testid="stAppViewContainer"] {
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
}

/* Generous breathing room — extra top offset for Streamlit header */
.block-container {
    padding-top: 2.8rem !important;
    padding-left: 2.5rem !important;
    padding-right: 2.5rem !important;
    max-width: 100% !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: var(--bg-secondary) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stSlider label,
[data-testid="stSidebar"] .stTextInput label,
[data-testid="stSidebar"] p {
    color: var(--text-primary) !important;
    font-size: 0.82rem !important;
}

/* Headings */
h1, h2, h3, h4 {
    font-family: 'Inter', sans-serif !important;
    font-weight: 700 !important;
    color: var(--text-primary) !important;
}
h2 { font-size: 1.4rem !important; letter-spacing: -0.3px; }
h3 { font-size: 1.1rem !important; }
.accent { color: var(--accent) !important; }

/* ── Standard metric cards ───────────────────────────────────────────────── */
[data-testid="metric-container"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    padding: 18px 22px !important;
    box-shadow: 0 0 16px var(--glow) !important;
    transition: box-shadow 0.25s ease !important;
    margin-bottom: 0.3rem !important;
}
[data-testid="metric-container"]:hover {
    box-shadow: 0 0 28px rgba(0,212,255,0.22) !important;
}
[data-testid="stMetricLabel"] {
    color: var(--text-muted) !important;
    font-size: 0.72rem !important;
    text-transform: uppercase !important;
    letter-spacing: 1.5px !important;
    margin-bottom: 4px !important;
}
[data-testid="stMetricValue"] {
    color: var(--text-primary) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 1.55rem !important;
    font-weight: 600 !important;
}

/* ── Executive Row — giant KPI numbers ───────────────────────────────────── */
.exec-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 20px 24px;
    text-align: center;
    box-shadow: 0 0 20px var(--glow);
    transition: box-shadow 0.25s;
}
.exec-card:hover { box-shadow: 0 0 36px rgba(0,212,255,0.28); }
.exec-label {
    font-size: 0.65rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-bottom: 6px;
}
.exec-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2.6rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1;
}
.exec-value.positive { color: var(--accent-green); }
.exec-value.negative { color: var(--text-primary); }
.exec-value.danger   {
    color: var(--accent-red-bright);
    animation: pulse-red 1.6s ease-in-out infinite;
}
@keyframes pulse-red {
    0%, 100% { text-shadow: 0 0 0px var(--accent-red); }
    50%       { text-shadow: 0 0 14px var(--accent-red), 0 0 30px rgba(204,34,51,0.4); }
}
.exec-sub {
    font-size: 0.72rem;
    color: var(--text-muted);
    margin-top: 6px;
    font-family: 'JetBrains Mono', monospace;
}

/* ── Friction badge ──────────────────────────────────────────────────────── */
.friction-badge {
    display: inline-block;
    background: rgba(245,197,24,0.12);
    border: 1px solid rgba(245,197,24,0.3);
    color: var(--accent-gold);
    font-size: 0.65rem;
    font-family: 'JetBrains Mono', monospace;
    padding: 2px 8px;
    border-radius: 4px;
    letter-spacing: 0.5px;
}

/* Buttons — Secondary (default) */
.stButton > button {
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border) !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    letter-spacing: 0.5px !important;
    transition: all 0.2s ease !important;
    padding: 0.5rem 1.6rem !important;
}
.stButton > button:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    box-shadow: 0 2px 12px rgba(0,212,255,0.15) !important;
}

/* Buttons — Primary CTA (Run / Execute) */
[data-testid="stButton"] button[kind="primary"] {
    background: linear-gradient(135deg, #00d4ff 0%, #0088cc 100%) !important;
    color: #0E1117 !important;
    border: none !important;
    font-weight: 700 !important;
    width: 100%;
    font-size: 0.95rem !important;
    padding: 0.65rem 1.8rem !important;
}
[data-testid="stButton"] button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 18px rgba(0,212,255,0.4) !important;
}

/* DataFrames */
[data-testid="stDataFrame"] {
    background: var(--bg-card) !important;
    border-radius: 8px !important;
    border: 1px solid var(--border) !important;
}

/* Inputs */
.stSelectbox > div > div,
.stTextInput > div > div {
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    color: var(--text-primary) !important;
    border-radius: 6px !important;
}

/* Alerts */
.stAlert {
    border-radius: 6px !important;
    border-left-width: 3px !important;
}

/* Divider */
hr {
    border-color: var(--border) !important;
    margin: 1.2rem 0 !important;
}

/* Plotly */
.js-plotly-plot {
    border-radius: 10px !important;
    overflow: hidden;
    margin-top: 0.5rem !important;
    margin-bottom: 0.5rem !important;
}

/* Expanders — polished styling */
[data-testid="stExpander"] {
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    background: var(--bg-card) !important;
    margin-bottom: 0.6rem !important;
}
[data-testid="stExpander"]:hover {
    border-color: rgba(0,212,255,0.3) !important;
}
[data-testid="stExpander"] summary {
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    color: var(--text-primary) !important;
    padding: 10px 14px !important;
}

/* Spinner */
[data-testid="stSpinner"] { color: var(--accent) !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--accent); }

/* Tab strip */
[data-testid="stTabs"] [aria-selected="true"] {
    color: var(--accent) !important;
    border-bottom-color: var(--accent) !important;
}

/* ── Status bar: ticker / period / friction summary ─────────────────────── */
.status-bar {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 1.0rem;
    padding: 6px 0;
}

/* ── Pill badge (ticker label, period, mode flags) ───────────────────────── */
.pill {
    display: inline-flex;
    align-items: center;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 3px 10px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--text-muted);
    letter-spacing: 0.3px;
}
.pill.accent { border-color: var(--accent); color: var(--accent); }
.pill.green  { border-color: var(--accent-green); color: var(--accent-green); }
.pill.red    { border-color: var(--accent-red-bright); color: var(--accent-red-bright); }
.pill.gold   { border-color: var(--accent-gold); color: var(--accent-gold); }

/* ── Section label (uppercase muted small caps) ──────────────────────────── */
.section-label {
    font-size: 0.62rem;
    color: var(--text-muted);
    letter-spacing: 2.5px;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
    margin-top: 1.2rem;
    display: flex;
    align-items: center;
    gap: 8px;
}
.section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
}

/* ── Control panel: framed parameter box ─────────────────────────────────── */
.control-panel {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px 20px;
    margin-bottom: 1rem;
}

/* ── Metric card emphasis variants ───────────────────────────────────────── */
.metric-pos { color: var(--accent-green) !important; }
.metric-neg { color: var(--accent-red-bright) !important; }
.metric-neu { color: var(--text-muted) !important; }

/* ── Inline divider with text ────────────────────────────────────────────── */
.section-divider {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 1.8rem 0 1.0rem;
    color: var(--text-muted);
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
}
.section-divider::before,
.section-divider::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
}

/* ── Page intro caption ──────────────────────────────────────────────────── */
.page-intro {
    color: var(--text-muted);
    font-size: 0.82rem;
    line-height: 1.6;
    margin-bottom: 1rem;
    max-width: 760px;
}

/* ── Hide sidebar completely ──────────────────────────────────────────── */
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }

</style>
"""

_HEADER_HTML = """
<div style="
    display:flex; align-items:center; gap:12px;
    border-bottom: 1px solid #1e2d4a;
    padding-bottom: 0.8rem; margin-bottom: 0.8rem;">
  <div style="
      width:40px; height:40px; border-radius:8px;
      background: linear-gradient(135deg,#00d4ff,#0055aa);
      display:flex; align-items:center; justify-content:center;
      font-size:1.2rem; font-weight:900; color:#0E1117;">
    ⬡
  </div>
  <div style="flex:1;">
    <div style="font-size:1.1rem; font-weight:700; color:#e8edf5; letter-spacing:-0.2px;">
      AEGIS <span style="color:#00d4ff;">QUANTITATIVE</span> RISK FRAMEWORK
    </div>
    <div style="font-size:0.65rem; color:#8899b8; letter-spacing:2px; text-transform:uppercase;">
      Institutional Backtesting &amp; Stochastic Risk Terminal · v3.0
    </div>
  </div>
  <a href="https://www.linkedin.com/in/mattia-rossi-48063b340/" target="_blank"
     style="display:flex;align-items:center;gap:6px;text-decoration:none;
            background:rgba(0,212,255,0.08);border:1px solid rgba(0,212,255,0.25);
            border-radius:20px;padding:5px 12px 5px 8px;transition:all 0.2s;">
    <div style="width:24px;height:24px;border-radius:50%;flex-shrink:0;
         background:linear-gradient(135deg,#00d4ff,#0055aa);
         display:flex;align-items:center;justify-content:center;
         font-size:0.65rem;font-weight:800;color:#0E1117;">MR</div>
    <div>
      <div style="font-size:0.72rem;font-weight:600;color:#e8edf5;line-height:1.2;">Mattia Rossi</div>
      <div style="font-size:0.55rem;color:#00d4ff;">🔗 LinkedIn</div>
    </div>
  </a>
</div>
"""


def inject_css() -> None:
    st.markdown(_DARK_POOL_CSS, unsafe_allow_html=True)


def render_header() -> None:
    st.markdown(_HEADER_HTML, unsafe_allow_html=True)


def metric_color(value: float, *, positive_good: bool = True) -> str:
    if positive_good:
        return "#00ff88" if value >= 0 else "#ff3056"
    return "#ff3056" if value >= 0 else "#00ff88"


def exec_row_html(
    sharpe: float,
    mdd: float,
    var95: float,
    lang: str = "it",
) -> str:
    """Render the Executive Row as raw HTML for st.markdown injection.

    MDD card flashes blood-red if |MDD| > 20%.
    """
    sharpe_cls = "positive" if sharpe >= 0 else "negative"
    mdd_danger  = abs(mdd) > 0.20
    mdd_cls     = "danger" if mdd_danger else ("negative" if mdd < 0 else "positive")

    labels = {
        "it": ("Indice di Sharpe", "Max Drawdown", "VaR 95% (MC)"),
        "en": ("Sharpe Ratio",     "Max Drawdown", "VaR 95% (MC)"),
    }
    l1, l2, l3 = labels.get(lang, labels["en"])

    sub_mdd = "⚠️ SOGLIA SUPERATA" if (mdd_danger and lang == "it") else ("⚠️ THRESHOLD EXCEEDED" if mdd_danger else "")

    return f"""
<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-bottom:1.2rem;">
  <div class="exec-card">
    <div class="exec-label">{l1}</div>
    <div class="exec-value {sharpe_cls}">{sharpe:+.3f}</div>
    <div class="exec-sub">{'≥ 1.0 ottimale' if lang=='it' else '≥ 1.0 optimal'}</div>
  </div>
  <div class="exec-card">
    <div class="exec-label">{l2}</div>
    <div class="exec-value {mdd_cls}">{mdd*100:.1f}%</div>
    <div class="exec-sub">{sub_mdd if sub_mdd else ('picco→valle' if lang=='it' else 'peak-to-trough')}</div>
  </div>
  <div class="exec-card">
    <div class="exec-label">{l3}</div>
    <div class="exec-value negative">-{var95*100:.2f}%</div>
    <div class="exec-sub">{'perdita max attesa 21g' if lang=='it' else 'max expected loss 21d'}</div>
  </div>
</div>
"""
