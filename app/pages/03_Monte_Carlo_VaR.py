from __future__ import annotations
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import streamlit as st
st.set_page_config(page_title="Monte Carlo VaR | AQRF", layout="wide")

from utils.style import inject_css, render_header
from utils.i18n import T, DEFAULT_LANG
from data.data_loader import fetch_ohlcv
from risk.monte_carlo import run_simulation, cornish_fisher_var
from utils.charts import mc_fan_chart, var_histogram
from scipy import stats

inject_css()
render_header()

lang   = st.session_state.get("lang", DEFAULT_LANG)
t      = T[lang]
ticker = st.session_state.get("ticker", "AAPL")
period = st.session_state.get("period", "2y")


st.markdown(f"## {t['mc_title']}")
st.caption(t["mc_caption"].format(ticker=ticker, period=period))

col1, col2, col3, col4 = st.columns(4)
with col1:
    n_sims = st.select_slider(t["mc_n_sims"],
        options=[1_000, 2_000, 5_000, 10_000, 20_000], value=10_000)
with col2:
    horizon = st.slider(t["mc_horizon"], 1, 252, 21)
with col3:
    confidence = st.select_slider(t["mc_confidence"],
        options=[0.90, 0.95, 0.99], value=0.95,
        format_func=lambda x: f"{int(x*100)}%")
with col4:
    seed = st.number_input(t["mc_seed"], value=42, min_value=0, max_value=99999, step=1)

if lang == "it":
    method_opts = ["Standard (Normale)", "Modificato (Cornish-Fisher)"]
else:
    method_opts = ["Standard (Normal)", "Modified (Cornish-Fisher)"]

var_method = st.radio(
    "Metodo VaR" if lang == "it" else "VaR Method",
    method_opts, horizontal=True, index=0, key="var_method",
)
use_cf = "Cornish" in var_method

run_mc = st.button(t["mc_run"], type="primary")
st.divider()

if run_mc or st.session_state.get("mc_ran"):
    st.session_state["mc_ran"] = True

    with st.spinner(t["mc_spinner"].format(n=n_sims, h=horizon)):
        df = fetch_ohlcv(ticker, period)
        if df.empty:
            st.error(t["mc_error"].format(ticker=ticker))
            st.stop()

        returns = df["Close"].pct_change().dropna()
        sim = run_simulation(returns, n_sims=n_sims, horizon=horizon,
                             confidence=confidence, seed=int(seed))

    ci = int(confidence * 100)

    if use_cf:
        cf_var, cf_cvar = cornish_fisher_var(returns, confidence=confidence, horizon=horizon)
        improvement = (cf_var - sim.var) / sim.var * 100 if sim.var > 0 else 0

        c1, c2, c3, c4 = st.columns(4)
        c1.metric(f"VaR {ci}% Standard", f"-{sim.var*100:.2f}%",
                  help="GBM simulato")
        c2.metric(f"VaR {ci}% Cornish-Fisher",
                  f"-{cf_var*100:.2f}%",
                  delta=f"+{improvement:.1f}% conservativo",
                  delta_color="inverse",
                  help="Aggiustato" if lang == "it" else "Adjusted")
        c3.metric("CVaR Standard",       f"-{sim.cvar*100:.2f}%")
        c4.metric("CVaR Cornish-Fisher", f"-{cf_cvar*100:.2f}%")

        sk = float(stats.skew(returns.dropna()))
        ku = float(stats.kurtosis(returns.dropna()))

        st.markdown("---")
        label_sk = "Asimmetria Skewness" if lang == "it" else "Skewness"
        label_ku = "Curtosi Kurtosis" if lang == "it" else "Excess Kurtosis"
        m1, m2 = st.columns(2)
        m1.metric(label_sk, f"{sk:+.4f}")
        m2.metric(label_ku, f"{ku:+.4f}")

        with st.expander("Cornish-Fisher Expansion", expanded=True):
            st.markdown(r"""
Formula di Cornish-Fisher che corregge il quantile Normale $z_\alpha$:

$$z_{CF} = z_\alpha + \frac{z_\alpha^2 - 1}{6} S + \frac{z_\alpha^3 - 3z_\alpha}{24} K - \frac{2z_\alpha^3 - 5z_\alpha}{36} S^2$$
""" if lang == "it" else r"""
Cornish-Fisher expansion correcting the Normal quantile $z_\alpha$:

$$z_{CF} = z_\alpha + \frac{z_\alpha^2 - 1}{6} S + \frac{z_\alpha^3 - 3z_\alpha}{24} K - \frac{2z_\alpha^3 - 5z_\alpha}{36} S^2$$
""")

    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric(t["mc_var_label"].format(ci=ci), f"-{sim.var*100:.2f}%",
                  help=t["mc_var_help"].format(h=horizon, ci=ci))
        c2.metric(t["mc_cvar_label"], f"-{sim.cvar*100:.2f}%", help=t["mc_cvar_help"])
        c3.metric(t["mc_median"],     f"{float(sim.paths[:,-1].mean()-1)*100:+.2f}%")
        c4.metric(t["mc_paths_label"], f"{sim.n_sims:,}")

    st.divider()
    st.subheader(t["mc_fan_title"])
    st.plotly_chart(mc_fan_chart(sim.paths, sim.var, sim.cvar, confidence, horizon),
                    use_container_width=True)

    st.subheader(t["mc_hist_title"])
    st.plotly_chart(var_histogram(sim.final_returns, sim.var, sim.cvar, confidence),
                    use_container_width=True)

    with st.expander(t["mc_model_notes"], expanded=False):
        mu_d  = returns.mean()
        sig_d = returns.std()
        if lang == "it":
            st.markdown(f"""
GBM base: μ = `{mu_d:.6f}`, σ = `{sig_d:.6f}`
I mercati reali hanno code grasse. Usa il Cornish-Fisher per VaR più robusto.
""")
        else:
            st.markdown(f"""
Base GBM: μ = `{mu_d:.6f}`, σ = `{sig_d:.6f}`
Real markets have fat tails. Switch to Cornish-Fisher for a more robust VaR.
""")
else:
    st.info(t["mc_info"])
