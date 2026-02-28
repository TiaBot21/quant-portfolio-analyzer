from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.optimize import minimize


@dataclass
class PortfolioResult:
    tickers: list[str]
    weights: np.ndarray
    returns_df: pd.DataFrame
    corr_matrix: pd.DataFrame
    cov_matrix: pd.DataFrame
    port_return: float
    port_vol: float
    port_sharpe: float
    frontier: pd.DataFrame
    per_asset: pd.DataFrame


def compute_portfolio(
    returns_df: pd.DataFrame,
    weights: np.ndarray,
    rf_rate: float = 0.05,
    n_frontier: int = 100,
) -> PortfolioResult:
    tickers = list(returns_df.columns)
    weights = np.array(weights, dtype=float)
    weights /= weights.sum()

    cov_matrix  = returns_df.cov() * 252
    corr_matrix = returns_df.corr()

    port_var    = float(weights @ cov_matrix.values @ weights)
    port_vol    = float(np.sqrt(port_var))
    mu_annual   = returns_df.mean() * 252
    port_return = float(weights @ mu_annual.values)
    port_sharpe = (port_return - rf_rate) / port_vol if port_vol > 0 else 0.0

    asset_vols   = np.sqrt(np.diag(cov_matrix.values))
    asset_rets   = mu_annual.values
    asset_sharpe = (asset_rets - rf_rate) / asset_vols

    per_asset = pd.DataFrame({
        "Ticker":        tickers,
        "Weight":        weights,
        "Ann. Return":   asset_rets,
        "Ann. Vol":      asset_vols,
        "Sharpe":        asset_sharpe,
    })

    n = len(tickers)
    cov_np = cov_matrix.values
    mu_np  = mu_annual.values

    def _neg_sharpe(w):
        r = w @ mu_np
        v = np.sqrt(w @ cov_np @ w)
        return -(r - rf_rate) / v if v > 0 else 0.0

    def _port_vol_fn(w):
        return np.sqrt(w @ cov_np @ w)

    bounds      = [(0.0, 1.0)] * n
    constraints = [{"type": "eq", "fun": lambda w: w.sum() - 1}]

    target_returns = np.linspace(mu_np.min(), mu_np.max(), n_frontier)
    frontier_pts   = []
    x0 = np.ones(n) / n

    for target_r in target_returns:
        cons = constraints + [{"type": "eq", "fun": lambda w, r=target_r: w @ mu_np - r}]
        res  = minimize(_port_vol_fn, x0, method="SLSQP", bounds=bounds, constraints=cons)
        if res.success:
            v = _port_vol_fn(res.x)
            frontier_pts.append({"Vol": v, "Return": target_r})

    frontier_df = pd.DataFrame(frontier_pts) if frontier_pts else pd.DataFrame({"Vol": [], "Return": []})

    return PortfolioResult(
        tickers=tickers,
        weights=weights,
        returns_df=returns_df,
        corr_matrix=corr_matrix,
        cov_matrix=cov_matrix,
        port_return=port_return,
        port_vol=port_vol,
        port_sharpe=port_sharpe,
        frontier=frontier_df,
        per_asset=per_asset,
    )
