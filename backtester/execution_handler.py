import asyncio
from backtester.events import OrderEvent, FillEvent


class ExecutionHandler:
    def __init__(
        self,
        current_prices: dict,        
        slippage_pct: float = 0.001,
        commission:   float = 1.0,   
    ):
        self.current_prices = current_prices
        self.slippage_pct   = slippage_pct
        self.commission     = commission

    async def on_order(self, event: OrderEvent, queue: asyncio.Queue):
        symbol    = event.symbol
        base_price = self.current_prices.get(symbol, 0)

        if base_price == 0:
            print(f"[Execution] WARNING: No price for {symbol}, order skipped.")
            return

        if event.direction == "BUY":
            fill_price = base_price * (1 + self.slippage_pct)
        else:
            fill_price = base_price * (1 - self.slippage_pct)

        fill = FillEvent(
            symbol     = symbol,
            quantity   = event.quantity,
            direction  = event.direction,
            fill_price = round(fill_price, 4),
            commission = self.commission,
        )

        await queue.put(fill)
        print(f"[Execution] Filled: {event.direction} {event.quantity} {symbol} "
              f"@ ${fill_price:.4f} (slippage: {self.slippage_pct*100:.2f}%, "
              f"commission: ${self.commission})")
