"""Data loading: S&P 500 universe + price history via yfinance."""
from __future__ import annotations

import time
import pandas as pd
import requests
import yfinance as yf

_WIKI_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
_UA = "Mozilla/5.0 (compatible; long-short-research/1.0)"


def get_sp500_tickers() -> list[str]:
    """Current S&P 500 constituents from Wikipedia (Yahoo-style tickers)."""
    html = requests.get(_WIKI_URL, headers={"User-Agent": _UA}, timeout=30).text
    df = pd.read_html(html)[0]
    return df["Symbol"].str.replace(".", "-", regex=False).tolist()


def _close_frame(df: pd.DataFrame, tickers: list[str]) -> pd.DataFrame:
    """Return a wide DataFrame of adjusted closes from a yfinance download."""
    if isinstance(df.columns, pd.MultiIndex):
        close = df["Close"] if "Close" in df.columns.get_level_values(0) else df.xs("Close", axis=1, level=1)
    else:
        close = df[["Close"]].rename(columns={"Close": tickers[0]})
    return close.dropna(axis=1, how="all")


def download_prices(tickers: list[str], start: str, end: str, chunk_size: int = 50) -> pd.DataFrame:
    """Download adjusted close prices for `tickers` in chunks; returns wide DataFrame."""
    frames = []
    for i in range(0, len(tickers), chunk_size):
        batch = tickers[i : i + chunk_size]
        raw = yf.download(batch, start=start, end=end, auto_adjust=True, progress=False, threads=False)
        frames.append(_close_frame(raw, batch))
        time.sleep(0.5)
    prices = pd.concat(frames, axis=1).sort_index().ffill()
    return prices.loc[:, ~prices.columns.duplicated()]


def download_benchmark(start: str, end: str, ticker: str = "SPY") -> pd.Series:
    """Download a single benchmark adjusted close series."""
    raw = yf.download(ticker, start=start, end=end, auto_adjust=True, progress=False)
    close = raw["Close"]
    s = close.iloc[:, 0] if isinstance(close, pd.DataFrame) else close
    return s.astype(float).rename(ticker)
