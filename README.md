# Long-Short Momentum on the S&P 500

A cross-sectional, dollar-neutral long-short equity strategy on the S&P 500.

## Strategy

- **Universe**: current S&P 500 constituents
- **Signal**: 12-1 momentum — log return from t-252 to t-21
- **Portfolio**: long top 30 / short bottom 30, 50/50 dollar-neutral, equal-weighted
- **Rebalance**: monthly (last trading day)
- **Ranking window**: rolling prior ~12 months (the Dec-2023 rebalance feeding the first 2024 holding period uses 2023 data)
- **Backtest period**: 2024 (first rebalance: 2023-12-29)
- **Benchmark**: SPY

## Results (2024)

| Metric        | Long-Short Momentum | S&P 500 (SPY) |
|---------------|--------------------:|--------------:|
| Annual Return | 25.0%               | 26.7%         |
| Annual Vol    | 12.8%               | 12.5%         |
| Sharpe        | 1.95                | 2.14          |
| Sortino       | 2.67                | 2.78          |
| Max Drawdown  | -7.8%               | -8.4%         |
| Alpha (ann.)  | 10.7%               | -             |
| Beta vs SPY   | 0.51                | -             |

![Cumulative Return](assets/results.png)

The strategy nearly matched SPY's outright return while running with roughly half the
market beta, producing **+10.7% annualised alpha** and a smaller max drawdown than the
index. Compared to a 2023-2024 run (where dollar-neutral construction badly lagged a
mega-cap-led rally), 2024 was a friendlier regime: cross-sectional dispersion improved
and the short book stopped fighting the index as hard.

## Usage

```bash
pip install -r requirements.txt
jupyter notebook long_short.ipynb
```

All knobs (dates, lookback, skip, portfolio size, benchmark) live in the **Parameters**
cell of the notebook.

## Layout

```
src/
  data.py       # S&P 500 tickers + yfinance price downloads
  signals.py    # momentum (lookback - skip)
  backtest.py   # dollar-neutral monthly rebalanced long-short
  metrics.py    # AnnRet, Vol, Sharpe, Sortino, MaxDD, Alpha, Beta
long_short.ipynb
```

## Caveats

- One year of monthly rebalances (~12 holdings periods) is a small sample — treat
  Sharpe / alpha point estimates as indicative, not statistically tight.
- Universe is the *current* S&P 500 list, so there is mild survivorship bias.
- No transaction costs or borrow fees are modelled.
