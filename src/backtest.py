"""Dollar-neutral, equal-weight long-short backtest with monthly rebalancing."""
from __future__ import annotations

import numpy as np
import pandas as pd


def run_backtest(
    prices: pd.DataFrame,
    signal: pd.DataFrame,
    n_long: int = 30,
    n_short: int = 30,
    start: str | None = None,
    end: str | None = None,
    rebalance: str = "ME",
) -> pd.Series:
    """Simulate dollar-neutral long-short and return daily portfolio returns.

    At each rebalance date, the top `n_long` names by signal go long and the bottom
    `n_short` go short, each side equal-weighted with 50% of capital. Returns are
    the unlevered (1x gross) daily portfolio return until the next rebalance.
    """
    rets = prices.pct_change()
    if start is not None:
        rets = rets.loc[start:]
    if end is not None:
        rets = rets.loc[:end]

    rebal_dates = rets.resample(rebalance).last().index
    rebal_dates = [d for d in rebal_dates if d in signal.index and signal.loc[d].notna().sum() >= n_long + n_short]

    daily = pd.Series(0.0, index=rets.index)
    for i, d in enumerate(rebal_dates):
        ranked = signal.loc[d].dropna().sort_values(ascending=False)
        longs = ranked.head(n_long).index
        shorts = ranked.tail(n_short).index

        next_d = rebal_dates[i + 1] if i + 1 < len(rebal_dates) else rets.index[-1]
        window = rets.loc[(rets.index > d) & (rets.index <= next_d)]
        if window.empty:
            continue

        port = 0.5 * window[longs].mean(axis=1) - 0.5 * window[shorts].mean(axis=1)
        daily.loc[port.index] = port.values

    return daily.replace([np.inf, -np.inf], np.nan).fillna(0.0).rename("strategy")
