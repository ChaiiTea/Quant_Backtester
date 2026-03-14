# backtester/engine.py
# ─────────────────────────────────────────────────────────────
# The engine is the traffic controller of the whole system.
# It does ONE thing: pull events off the queue and route them
# to the correct handler.
#
# It doesn't know anything about trading logic — it just knows:
#   MARKET event  → send to strategy
#   SIGNAL event  → send to portfolio
#   ORDER  event  → send to execution handler
#   FILL   event  → send to portfolio
#
# The 'async/await' keywords here are what make the system
# event-driven and non-blocking. asyncio.Queue is thread-safe
# and allows multiple coroutines to read/write concurrently.
# ─────────────────────────────────────────────────────────────

import asyncio
import time
from backtester.events import EventType


class BacktestEngine:
    def __init__(self, data_handler, strategy, portfolio, execution_handler):
        self.data_handler      = data_handler
        self.strategy          = strategy
        self.portfolio         = portfolio
        self.execution_handler = execution_handler
        self.event_queue       = asyncio.Queue()

        # performance tracking
        self.events_processed  = 0
        self.start_time        = None

    async def run(self):
        print("\n" + "="*50)
        print("  BACKTESTER STARTING")
        print("="*50 + "\n")

        self.start_time = time.perf_counter()

    # Process one market event at a time, then drain any
    # signals/orders/fills it generated before moving to the next
        for timestamp, row in self.data_handler.data.iterrows():
            from backtester.events import MarketEvent
            event = MarketEvent(
                symbol    = self.data_handler.symbol,
                timestamp = timestamp.to_pydatetime(),
                open      = float(row["Open"]),
                high      = float(row["High"]),
                low       = float(row["Low"]),
                close     = float(row["Close"]),
                volume    = float(row["Volume"]),
            )
            await self._route(event)
            self.events_processed += 1

        # Drain any signals/orders/fills triggered by this bar
            while not self.event_queue.empty():
                follow_up = await self.event_queue.get()
                await self._route(follow_up)
                self.events_processed += 1

        elapsed    = time.perf_counter() - self.start_time
        throughput = self.events_processed / elapsed if elapsed > 0 else 0

        print("\n" + "="*50)
        print(f"  BACKTEST COMPLETE")
        print(f"  Events processed : {self.events_processed:,}")
        print(f"  Time elapsed     : {elapsed:.4f} seconds")
        print(f"  Throughput       : {throughput:,.0f} events/sec")
        print("="*50 + "\n")

    async def _route(self, event):
        """Routes a single event to the right handler."""

        if event.type == EventType.MARKET:
            # Update portfolio's price tracker first
            self.portfolio.update_price(event.symbol, event.close, event.timestamp)
            # Then let the strategy decide if it wants to trade
            await self.strategy.on_market(event, self.event_queue)

        elif event.type == EventType.SIGNAL:
            await self.portfolio.on_signal(event, self.event_queue)

        elif event.type == EventType.ORDER:
            await self.execution_handler.on_order(event, self.event_queue)

        elif event.type == EventType.FILL:
            await self.portfolio.on_fill(event)
