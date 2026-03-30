import asyncio
from backtester.events import MarketEvent


class Strategy:
    def __init__(self, symbol: str):
        self.symbol = symbol

    async def on_market(self, event: MarketEvent, queue: asyncio.Queue):
        raise NotImplementedError("Your strategy must implement on_market()")
