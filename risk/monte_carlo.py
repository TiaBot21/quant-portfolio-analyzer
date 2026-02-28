from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy import stats


@dataclass
class SimResult:
    var: float
    cvar: float
    confidence: float
    horizon: int
    n_sims: int
    paths: np.ndarray
    final_returns: np.ndarray
    hist_values: np.ndarray
    hist_bins: np.ndarray


def run_simulation(
    returns: pd.Series,
    n_sims: int = 10_000,
    horizon: int = 21,
    confidence: float = 0.95,
    seed: int = 42,
) -> SimResult:
    rng = np.random.default_rng(seed)

    clean = returns.dropna()
    mu = clean.mean()
    sigma = clean.std()

    dt = 1.0
    drift = (mu - 0.5 * sigma ** 2) * dt
    diffusion = sigma * np.sqrt(dt)

    shocks = rng.standard_normal((n_sims, horizon))
    daily_log_returns = drift + diffusion * shocks

    paths = np.ones((n_sims, horizon + 1))
    paths[:, 1:] = np.exp(daily_log_returns.cumsum(axis=1))

    final_values = paths[:, -1]
    final_returns = final_values - 1.0

    loss_dist = -final_returns
    var_val = float(np.percentile(loss_dist, confidence * 100))

    tail_losses = loss_dist[loss_dist >= var_val]
    cvar_val = float(tail_losses.mean()) if len(tail_losses) > 0 else var_val

    hist_values, hist_bins = np.histogram(final_returns, bins=100)

    return SimResult(
        var=var_val,
        cvar=cvar_val,
        confidence=confidence,
        horizon=horizon,
        n_sims=n_sims,
        paths=paths,
        final_returns=final_returns,
        hist_values=hist_values,
        hist_bins=hist_bins,
    )


def cornish_fisher_var(
    returns: pd.Series,
    confidence: float = 0.95,
    horizon: int = 21,
) -> tuple[float, float]:
    clean = returns.dropna()
    mu    = clean.mean()
    sigma = clean.std()
    S     = float(stats.skew(clean))
    K     = float(stats.kurtosis(clean))

    z_c = stats.norm.ppf(confidence)

    z_cf = (
        z_c
        + (z_c**2 - 1) / 6 * S
        + (z_c**3 - 3 * z_c) / 24 * K
        - (2 * z_c**3 - 5 * z_c) / 36 * S**2
    )

    var_daily = mu - z_cf * sigma
    var_horizon = -(mu * horizon - z_cf * sigma * np.sqrt(horizon))

    pdf_z = stats.norm.pdf(z_cf)
    cvar_horizon = -(mu * horizon - sigma * np.sqrt(horizon) * pdf_z / (1 - confidence))

    return max(0.0, var_horizon), max(0.0, cvar_horizon)
