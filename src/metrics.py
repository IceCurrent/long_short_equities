"""Performance metrics for a daily return series, with SPY-relative alpha/beta."""
from __future__ import annotations

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def cumulative_return(r: pd.Series) -> pd.Series:
    return (1 + r.fillna(0)).cumprod()


def drawdown(r: pd.Series) -> pd.Series:
    cum = cumulative_return(r)
    return cum / cum.cummax() - 1


def _annualised(r: pd.Series) -> tuple[float, float]:
    ann_ret = (1 + r.mean()) ** TRADING_DAYS - 1
    ann_vol = r.std() * np.sqrt(TRADING_DAYS)
    return ann_ret, ann_vol


def performance_summary(r: pd.Series, benchmark: pd.Series | None = None) -> pd.Series:
    """Summary stats: AnnRet, AnnVol, Sharpe, Sortino, MaxDD, and (vs benchmark) Alpha/Beta."""
    r = r.dropna()
    ann_ret, ann_vol = _annualised(r)
    downside = r[r < 0].std() * np.sqrt(TRADING_DAYS)
    sharpe = ann_ret / ann_vol if ann_vol else np.nan
    sortino = ann_ret / downside if downside else np.nan
    mdd = drawdown(r).min()

    out = {
        "AnnReturn": ann_ret,
        "AnnVol": ann_vol,
        "Sharpe": sharpe,
        "Sortino": sortino,
        "MaxDD": mdd,
    }

    if benchmark is not None:
        b = benchmark.reindex(r.index).dropna()
        common = r.index.intersection(b.index)
        if len(common) > 30:
            x, y = r.loc[common], b.loc[common]
            beta = np.cov(x, y, ddof=1)[0, 1] / np.var(y, ddof=1)
            alpha_daily = x.mean() - beta * y.mean()
            out["Alpha"] = (1 + alpha_daily) ** TRADING_DAYS - 1
            out["Beta"] = beta

    return pd.Series(out)
