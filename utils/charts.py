from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

_DARK_BG    = "#0E1117"
_PAPER_BG   = "#161b27"
_GRID_COLOR = "#1e2d4a"
_TEXT_COLOR = "#e8edf5"
_ACCENT     = "#00d4ff"
_GREEN      = "#00ff88"
_RED        = "#ff3056"
_GOLD       = "#f5c518"

_BASE_LAYOUT = dict(
    paper_bgcolor=_PAPER_BG,
    plot_bgcolor=_DARK_BG,
    font=dict(family="Inter, JetBrains Mono, monospace", color=_TEXT_COLOR, size=12),
    xaxis=dict(gridcolor=_GRID_COLOR, zeroline=False, showspikes=True),
    yaxis=dict(gridcolor=_GRID_COLOR, zeroline=False),
    hovermode="x unified",
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=_GRID_COLOR, borderwidth=1),
    margin=dict(l=40, r=24, t=56, b=44),
)


def _apply_base(fig: go.Figure) -> go.Figure:
    fig.update_layout(**_BASE_LAYOUT)
    return fig


def candlestick_chart(
    df: pd.DataFrame,
    ticker: str,
    indicators: dict[str, pd.Series] | None = None,
) -> go.Figure:
    fig = go.Figure()

    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df["Open"], high=df["High"],
        low=df["Low"],  close=df["Close"],
        name=ticker,
        increasing_line_color=_GREEN,
        decreasing_line_color=_RED,
    ))

    if indicators:
        colours = [_ACCENT, _GOLD, "#ff8c00", "#ff3dff"]
        for i, (label, series) in enumerate(indicators.items()):
            fig.add_trace(go.Scatter(
                x=series.index, y=series,
                name=label,
                line=dict(color=colours[i % len(colours)], width=1.5),
                opacity=0.85,
            ))

    fig.update_layout(
        title=f"{ticker} — Price Chart",
        xaxis_rangeslider_visible=False,
    )
    return _apply_base(fig)


def equity_chart(
    strategy_curve: pd.Series,
    benchmark_curve: pd.Series,
    strategy_name: str = "Strategy",
    benchmark_name: str = "Benchmark (SPY)",
) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=strategy_curve.index, y=strategy_curve,
        name=strategy_name,
        line=dict(color=_ACCENT, width=2),
        fill="tozeroy",
        fillcolor="rgba(0,212,255,0.04)",
    ))
    fig.add_trace(go.Scatter(
        x=benchmark_curve.index, y=benchmark_curve,
        name=benchmark_name,
        line=dict(color=_GOLD, width=1.5, dash="dot"),
    ))
    fig.add_hline(y=1.0, line_dash="dash",
                  line_color=_GRID_COLOR, opacity=0.6)
    fig.update_layout(
        title="Equity Curve",
        yaxis_title="Portfolio NAV (starts at 1.0)",
    )
    return _apply_base(fig)


def drawdown_chart(drawdown_series: pd.Series) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=drawdown_series.index, y=drawdown_series * 100,
        name="Drawdown %",
        line=dict(color=_RED, width=1.5),
        fill="tozeroy",
        fillcolor="rgba(255,48,86,0.08)",
    ))
    fig.update_layout(
        title="Underwater Drawdown",
        yaxis_title="Drawdown (%)",
        yaxis_tickformat=".1f",
    )
    return _apply_base(fig)


def return_histogram(daily_returns: pd.Series, title: str = "Daily Return Distribution") -> go.Figure:
    mu, sigma = daily_returns.mean(), daily_returns.std()
    x_range = np.linspace(daily_returns.min(), daily_returns.max(), 300)
    normal_pdf = (
        np.exp(-0.5 * ((x_range - mu) / sigma) ** 2)
        / (sigma * np.sqrt(2 * np.pi))
    )
    n_bins = 60
    scale = len(daily_returns) * (daily_returns.max() - daily_returns.min()) / n_bins

    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=daily_returns,
        nbinsx=n_bins,
        name="Actual Returns",
        marker_color=_ACCENT,
        opacity=0.75,
    ))
    fig.add_trace(go.Scatter(
        x=x_range, y=normal_pdf * scale,
        name="Normal Fit",
        line=dict(color=_GOLD, width=2, dash="dash"),
    ))
    fig.update_layout(
        title=title,
        xaxis_title="Daily Return",
        yaxis_title="Frequency",
        barmode="overlay",
    )
    return _apply_base(fig)


def mc_fan_chart(
    paths: np.ndarray,
    var: float,
    cvar: float,
    confidence: float,
    horizon: int,
    n_display: int = 200,
) -> go.Figure:
    rng = np.random.default_rng(0)
    idx = rng.choice(paths.shape[0], size=min(n_display, paths.shape[0]), replace=False)
    x = list(range(horizon + 1))

    fig = go.Figure()

    p5  = np.percentile(paths, 5, axis=0)
    p25 = np.percentile(paths, 25, axis=0)
    p50 = np.percentile(paths, 50, axis=0)
    p75 = np.percentile(paths, 75, axis=0)
    p95 = np.percentile(paths, 95, axis=0)

    fig.add_trace(go.Scatter(
        x=x + x[::-1], y=list(p95) + list(p5[::-1]),
        fill="toself", fillcolor="rgba(0,212,255,0.06)",
        line=dict(color="rgba(0,0,0,0)"), name="5th-95th Pct",
    ))
    fig.add_trace(go.Scatter(
        x=x + x[::-1], y=list(p75) + list(p25[::-1]),
        fill="toself", fillcolor="rgba(0,212,255,0.12)",
        line=dict(color="rgba(0,0,0,0)"), name="25th-75th Pct",
    ))

    for i in idx[:100]:
        fig.add_trace(go.Scatter(
            x=x, y=paths[i],
            line=dict(color="rgba(0,212,255,0.07)", width=0.8),
            showlegend=False,
        ))

    fig.add_trace(go.Scatter(x=x, y=p50, line=dict(color=_ACCENT, width=2), name="Median"))

    ci_pct = int(confidence * 100)
    var_line = 1.0 - var
    cvar_line = 1.0 - cvar

    fig.add_hline(y=var_line, line_dash="dash", line_color=_GOLD,
                  annotation_text=f"VaR {ci_pct}%")
    fig.add_hline(y=cvar_line, line_dash="dash", line_color=_RED,
                  annotation_text=f"CVaR {ci_pct}%")
    fig.add_hline(y=1.0, line_dash="dash", line_color="rgba(255,255,255,0.3)")

    fig.update_layout(
        title="Monte Carlo Paths",
        xaxis_title="Days",
        yaxis_title="Portfolio NAV",
        hovermode="x",
    )
    return _apply_base(fig)


def var_histogram(
    final_returns: np.ndarray,
    var: float,
    cvar: float,
    confidence: float,
) -> go.Figure:
    fig = go.Figure()

    ci_pct = int(confidence * 100)

    fig.add_trace(go.Histogram(
        x=final_returns,
        nbinsx=100,
        marker_color="rgba(0, 212, 255, 0.6)",
        name="Returns",
        showlegend=False,
    ))
    fig.add_vline(x=-var, line_dash="dash", line_color=_GOLD, line_width=2,
                  annotation_text=f"VaR {ci_pct}%", annotation_position="top left")
    fig.add_vline(x=-cvar, line_dash="dash", line_color=_RED, line_width=2,
                  annotation_text="CVaR", annotation_position="top left")

    fig.update_layout(
        title="Simulated Final Return Distribution",
        xaxis_title="Final Return",
        yaxis_title="Frequency",
        xaxis_tickformat=".1%",
    )
    return _apply_base(fig)


def sentiment_bar(n_bullish: int, n_bearish: int, n_neutral: int) -> go.Figure:
    total = n_bullish + n_bearish + n_neutral
    if total == 0:
        return go.Figure()

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=["Sentiment "], x=[n_bearish],
        name="Bearish", orientation="h",
        marker=dict(color=_RED),
        text=f"{n_bearish}", textposition="inside",
    ))
    fig.add_trace(go.Bar(
        y=["Sentiment "], x=[n_neutral],
        name="Neutral", orientation="h",
        marker=dict(color="#6b7fa3"),
        text=f"{n_neutral}" if n_neutral > 0 else "", textposition="inside",
    ))
    fig.add_trace(go.Bar(
        y=["Sentiment "], x=[n_bullish],
        name="Bullish", orientation="h",
        marker=dict(color=_GREEN),
        text=f"{n_bullish}", textposition="inside",
    ))

    fig.update_layout(
        barmode="stack",
        height=220,
        margin=dict(l=20, r=20, t=10, b=10),
        xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        yaxis=dict(showgrid=False, zeroline=False),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        font=dict(family="JetBrains Mono", color=_TEXT_COLOR, size=18),
    )
    return fig


def correlation_heatmap(corr_df: pd.DataFrame) -> go.Figure:
    fig = px.imshow(
        corr_df,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="RdBu_r",
        zmin=-1, zmax=1,
    )
    fig.update_layout(
        margin=dict(l=20, r=20, t=20, b=20),
        plot_bgcolor=_PAPER_BG,
        paper_bgcolor=_PAPER_BG,
        font=dict(family="Inter", color=_TEXT_COLOR, size=11),
    )
    return fig


def efficient_frontier_chart(
    frontier_df: pd.DataFrame,
    per_asset: pd.DataFrame,
    port_vol: float,
    port_ret: float,
) -> go.Figure:
    fig = go.Figure()

    if not frontier_df.empty:
        fig.add_trace(go.Scatter(
            x=frontier_df["Vol"], y=frontier_df["Return"],
            mode="lines", name="Efficient Frontier",
            line=dict(color=_TEXT_COLOR, width=2, dash="dash"),
        ))

    fig.add_trace(go.Scatter(
        x=per_asset["Ann. Vol"], y=per_asset["Ann. Return"],
        mode="markers+text",
        name="Individual Assets",
        text=per_asset["Ticker"],
        textposition="top center",
        marker=dict(size=10, color=_TEXT_COLOR, opacity=0.6),
    ))

    fig.add_trace(go.Scatter(
        x=[port_vol], y=[port_ret],
        mode="markers",
        name="Optimal Portfolio",
        marker=dict(size=14, color=_ACCENT, symbol="star"),
    ))

    fig.update_layout(
        title="Efficient Frontier",
        xaxis_title="Annualised Volatility",
        yaxis_title="Annualised Return",
        xaxis_tickformat=".1%",
        yaxis_tickformat=".1%",
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
    )
    return _apply_base(fig)
