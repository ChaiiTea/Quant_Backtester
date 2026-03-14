# backtester/strategy.py
# ─────────────────────────────────────────────────────────────
# This file defines the BASE CLASS for all strategies.
#
# A base class is like a job description:
#   "Anyone hired as a Strategy MUST implement on_market()."
#
# The actual trading logic lives in the child classes (like
# sma_crossover.py). The engine doesn't care which strategy
# you're using — it just calls on_market() and the right
# child class handles it.
#
# This pattern is called "polymorphism" — one interface,
# many implementations. It lets you swap strategies without
# touching the engine code.
# ─────────────────────────────────────────────────────────────

import asyncio
from backtester.events import MarketEvent


class Strategy:
    """
    Abstract base class for all trading strategies.

    Every strategy you build must inherit from this class
    and implement the on_market() method.
    """

    def __init__(self, symbol: str):
        self.symbol = symbol

    async def on_market(self, event: MarketEvent, queue: asyncio.Queue):
        """
        Called every time a new MarketEvent arrives.
        Child classes must override this with real logic.

        If you forget to implement it in a child class,
        Python will raise NotImplementedError to remind you.
        """
        raise NotImplementedError("Your strategy must implement on_market()")
