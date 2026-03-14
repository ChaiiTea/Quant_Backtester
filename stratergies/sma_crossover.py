# strategies/sma_crossover.py
# ─────────────────────────────────────────────────────────────
# This is a CONCRETE STRATEGY — it inherits from the base
# Strategy class and implements actual trading logic.
#
# THE IDEA BEHIND SMA CROSSOVER:
#   SMA = Simple Moving Average = average closing price over N days
#
#   - Short SMA (e.g. 10 days) reacts quickly to price changes
#   - Long SMA  (e.g. 50 days) reacts slowly, shows the big trend
#
#   Signal logic:
#     • Short crosses ABOVE long → momentum is UP  → BUY  (go LONG)
#     • Short crosses BELOW long → momentum is DOWN → SELL (EXIT)
#
#   Example with short=3, long=5 and closing prices:
#   Day 1: 100
#   Day 2: 102
#   Day 3: 104  → short_sma = (100+102+104)/3 = 102
#   Day 4: 106
#   Day 5: 108  → short_sma = (104+106+108)/3 = 106
#               → long_sma  = (100+102+104+106+108)/5 = 104
#               → short > long → BUY signal
# ─────────────────────────────────────────────────────────────

import asyncio
from collections import deque   # deque = efficient list with max size

from backtester.strategy import Strategy
from backtester.events import MarketEvent, SignalEvent


class SMACrossover(Strategy):
    """
    Generates BUY signals when short SMA crosses above long SMA,
    and EXIT signals when it crosses below.
    """

    def __init__(self, symbol: str, short_window: int = 10, long_window: int = 50):
        super().__init__(symbol)          # call the parent class __init__
        self.short_window = short_window
        self.long_window  = long_window

        # deque with maxlen automatically drops oldest values
        # so self.prices never grows beyond long_window entries
        self.prices = deque(maxlen=long_window)

        self.invested = False   # tracks whether we currently hold the stock

    async def on_market(self, event: MarketEvent, queue: asyncio.Queue):
        """
        Called on every new price bar.
        Adds the close price, computes SMAs, and emits signals.
        """
        self.prices.append(event.close)

        # We need at least long_window prices before we can compute both SMAs
        if len(self.prices) < self.long_window:
            return   # not enough data yet, do nothing

        # Compute the two moving averages
        prices_list = list(self.prices)
        short_sma = sum(prices_list[-self.short_window:]) / self.short_window
        long_sma  = sum(prices_list) / self.long_window

        # ── Signal logic ─────────────────────────────────────
        if short_sma > long_sma and not self.invested:
            # Short average crossed above long → upward momentum → BUY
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
            # Short average crossed below long → downward momentum → SELL
            signal = SignalEvent(
                symbol    = event.symbol,
                timestamp = event.timestamp,
                direction = "EXIT",
            )
            await queue.put(signal)
            self.invested = False
            print(f"[Strategy] SELL signal | {event.timestamp.date()} | "
                  f"short={short_sma:.2f} < long={long_sma:.2f}")
