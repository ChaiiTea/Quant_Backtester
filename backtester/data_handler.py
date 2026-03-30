import asyncio
import pandas as pd
import yfinance as yf
from datetime import datetime
from backtester.events import MarketEvent


class DataHandler:
    def __init__(self, symbol: str, start: str, end: str, source: str = "yfinance"):
        self.symbol = symbol
        self.start  = start
        self.end    = end
        self.source = source
        self.data   = self._load_data()

    def _load_data(self) -> pd.DataFrame:
        if self.source == "yfinance":
            print(f"[DataHandler] Downloading {self.symbol} from Yahoo Finance...")
            df = yf.download(self.symbol, start=self.start, end=self.end, progress=False)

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
            await queue.put(event)   

        print(f"[DataHandler] Finished streaming {len(self.data)} MarketEvents.")
