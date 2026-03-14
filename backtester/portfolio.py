# backtester/portfolio.py
import asyncio
from backtester.events import SignalEvent, OrderEvent, FillEvent


class Portfolio:
    def __init__(self, initial_cash: float = 100_000.0):
        self.initial_cash   = initial_cash
        self.cash           = initial_cash
        self.positions      = {}
        self.equity_curve   = []
        self.current_prices = {}
        self.current_time   = None

    def total_equity(self) -> float:
        holdings_value = sum(
            self.positions.get(sym, 0) * price
            for sym, price in self.current_prices.items()
        )
        return self.cash + holdings_value

    def update_price(self, symbol: str, price: float, timestamp=None):
        self.current_prices[symbol] = price
        if timestamp:
            self.current_time = timestamp
        # Record equity every single day — this is what fixes the Sharpe calculation
        self.equity_curve.append({
            "timestamp": self.current_time,
            "equity":    self.total_equity(),
        })

    async def on_signal(self, event: SignalEvent, queue: asyncio.Queue):
        symbol    = event.symbol
        direction = event.direction
        price     = self.current_prices.get(symbol, 0)

        if price == 0:
            return

        if direction == "LONG":
            affordable  = self.cash * 0.95
            trade_value = min(self.total_equity() * 0.10, affordable)
            quantity    = int(trade_value / price)

            if quantity > 0:
                order = OrderEvent(symbol=symbol, order_type="MARKET",
                                   quantity=quantity, direction="BUY")
                await queue.put(order)
                print(f"[Portfolio] Order placed: BUY {quantity} {symbol} @ ~${price:.2f}")

        elif direction == "EXIT":
            quantity = self.positions.get(symbol, 0)
            if quantity > 0:
                order = OrderEvent(symbol=symbol, order_type="MARKET",
                                   quantity=quantity, direction="SELL")
                await queue.put(order)
                print(f"[Portfolio] Order placed: SELL {quantity} {symbol} @ ~${price:.2f}")

    async def on_fill(self, event: FillEvent):
        symbol    = event.symbol
        quantity  = event.quantity
        direction = event.direction

        if direction == "BUY":
            cost       = event.fill_price * quantity + event.commission
            self.cash -= cost
            self.positions[symbol] = self.positions.get(symbol, 0) + quantity
            print(f"[Portfolio] Bought {quantity} {symbol} @ ${event.fill_price:.2f} | "
                  f"Cash: ${self.cash:,.2f}")

        elif direction == "SELL":
            proceeds   = event.fill_price * quantity - event.commission
            self.cash += proceeds
            self.positions[symbol] = self.positions.get(symbol, 0) - quantity
            print(f"[Portfolio] Sold {quantity} {symbol} @ ${event.fill_price:.2f} | "
                  f"Cash: ${self.cash:,.2f}")
