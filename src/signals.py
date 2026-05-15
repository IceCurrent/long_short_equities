"""Cross-sectional ranking signals."""
from __future__ import annotations

import numpy as np
import pandas as pd


def momentum(prices: pd.DataFrame, lookback: int = 252, skip: int = 21) -> pd.DataFrame:
    """Classic (lookback - skip) momentum: log return from t-`lookback` to t-`skip`.

    Default 252/21 is the canonical "12-1" momentum. Set skip=0 for plain 12m return.
    """
    logp = np.log(prices.replace(0, np.nan))
    return logp.shift(skip) - logp.shift(lookback)
