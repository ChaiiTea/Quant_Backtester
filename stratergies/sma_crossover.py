import asyncio
from collections import deque   

from backtester.strategy import Strategy
from backtester.events import MarketEvent, SignalEvent


class SMACrossover(Strategy):
    def __init__(self, symbol: str, short_window: int = 10, long_window: int = 50):
        super().__init__(symbol)          
        self.short_window = short_window
        self.long_window  = long_window
        self.prices = deque(maxlen=long_window)
        self.invested = False   

    async def on_market(self, event: MarketEvent, queue: asyncio.Queue):
        self.prices.append(event.close)
        if len(self.prices) < self.long_window:
            return   

        # Compute two moving averages
        prices_list = list(self.prices)
        short_sma = sum(prices_list[-self.short_window:]) / self.short_window
        long_sma  = sum(prices_list) / self.long_window

        if short_sma > long_sma and not self.invested:
            signal = SignalEvent(
                symbol    = event.symbol,
                timestamp = event.timestamp,
                direction = "LONG",
            )
            await queue.put(signal)
            self.invested = True
            print(f"[Strategy] BUY signal  | {event.timestamp.date()} | "
                  f"short={short_sma:.2f} > long={long_sma:.2f}")

        elif short_sma < long_sma and self.invested:
            signal = SignalEvent(
                symbol    = event.symbol,
                timestamp = event.timestamp,
                direction = "EXIT",
            )
            await queue.put(signal)
            self.invested = False
            print(f"[Strategy] SELL signal | {event.timestamp.date()} | "
                  f"short={short_sma:.2f} < long={long_sma:.2f}")
