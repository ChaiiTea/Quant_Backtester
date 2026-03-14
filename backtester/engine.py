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
        """
        Main entry point. Streams all data into the queue,
        then processes every event until the queue is empty.
        """
        print("\n" + "="*50)
        print("  BACKTESTER STARTING")
        print("="*50 + "\n")

        self.start_time = time.perf_counter()

        # Step 1: load all market data into the queue
        await self.data_handler.stream_data(self.event_queue)

        # Step 2: process events one by one until queue is drained
        while not self.event_queue.empty():
            event = await self.event_queue.get()
            await self._route(event)
            self.events_processed += 1

        elapsed = time.perf_counter() - self.start_time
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
            self.portfolio.update_price(event.symbol, event.close)
            # Then let the strategy decide if it wants to trade
            await self.strategy.on_market(event, self.event_queue)

        elif event.type == EventType.SIGNAL:
            await self.portfolio.on_signal(event, self.event_queue)

        elif event.type == EventType.ORDER:
            await self.execution_handler.on_order(event, self.event_queue)

        elif event.type == EventType.FILL:
            await self.portfolio.on_fill(event)
