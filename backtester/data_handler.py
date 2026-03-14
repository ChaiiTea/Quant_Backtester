# backtester/data_handler.py
# ─────────────────────────────────────────────────────────────
# This file is the "data source" of the system.
# It reads historical price data (from CSV or yfinance),
# then feeds each row into the event queue as a MarketEvent.
#
# Analogy: imagine a clerk reading out stock prices one by one
# from a ledger book — row by row, oldest to newest.
# ─────────────────────────────────────────────────────────────

import asyncio
import pandas as pd
import yfinance as yf
from datetime import datetime
from backtester.events import MarketEvent


class DataHandler:
    """
    Loads historical OHLCV data and streams it as MarketEvents.

    OHLCV = Open, High, Low, Close, Volume
    These are the standard columns in any stock price dataset.
    """

    def __init__(self, symbol: str, start: str, end: str, source: str = "yfinance"):
        """
        symbol : stock ticker, e.g. "AAPL"
        start  : start date as string "YYYY-MM-DD"
        end    : end date as string   "YYYY-MM-DD"
        source : "yfinance" to download, or "csv" to read locally
        """
        self.symbol = symbol
        self.start  = start
        self.end    = end
        self.source = source
        self.data   = self._load_data()

    def _load_data(self) -> pd.DataFrame:
        """Downloads or reads price data and returns a clean DataFrame."""
        if self.source == "yfinance":
            print(f"[DataHandler] Downloading {self.symbol} from Yahoo Finance...")
            df = yf.download(self.symbol, start=self.start, end=self.end, progress=False)

            # yfinance sometimes returns multi-level column headers — flatten them
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
            print(f"[DataHandler] Loaded {len(df)} rows.")
            return df

        elif self.source == "csv":
            df = pd.read_csv(f"data/{self.symbol}.csv", index_col=0, parse_dates=True)
            df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
            return df

        else:
            raise ValueError(f"Unknown source: {self.source}")

    async def stream_data(self, queue: asyncio.Queue):
        """
        Iterates over every row in the DataFrame and puts a
        MarketEvent into the queue for each one.

        'async def' means this function can be paused mid-execution
        so other parts of the system can run concurrently.
        """
        for timestamp, row in self.data.iterrows():
            event = MarketEvent(
                symbol    = self.symbol,
                timestamp = timestamp.to_pydatetime(),
                open      = float(row["Open"]),
                high      = float(row["High"]),
                low       = float(row["Low"]),
                close     = float(row["Close"]),
                volume    = float(row["Volume"]),
            )
            await queue.put(event)   # drop it in the queue

        print(f"[DataHandler] Finished streaming {len(self.data)} MarketEvents.")
