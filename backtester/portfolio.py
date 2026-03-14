# backtester/portfolio.py
# ─────────────────────────────────────────────────────────────
# The portfolio is your "account manager."
# It knows:
#   - How much cash you have
#   - How many shares of each stock you hold
#   - Your total equity (cash + value of holdings)
#
# It does two jobs:
#   1. on_signal() → converts a SignalEvent into an OrderEvent
#      (decides HOW MANY shares to buy based on available cash)
#   2. on_fill()   → updates cash and positions after a trade executes
# ─────────────────────────────────────────────────────────────

import asyncio
from backtester.events import SignalEvent, OrderEvent, FillEvent


class Portfolio:
    def __init__(self, initial_cash: float = 100_000.0):
        """
        initial_cash : how much fake money you start with (default $100,000)
        """
        self.cash      = initial_cash
        self.positions = {}    # { "AAPL": 50 }  ← shares held per symbol
        self.equity_curve = [] # list of (timestamp, total_equity) for charting

        # track the last known price so we can value our holdings
        self.current_prices = {}

    def total_equity(self) -> float:
        """Cash + market value of all open positions."""
        holdings_value = sum(
            self.positions.get(sym, 0) * price
            for sym, price in self.current_prices.items()
        )
        return self.cash + holdings_value

    async def on_signal(self, event: SignalEvent, queue: asyncio.Queue):
        """
        Receives a SignalEvent and decides what order to place.

        For simplicity: we use 10% of current equity per trade.
        This is called "fixed fractional position sizing."
        """
        symbol    = event.symbol
        direction = event.direction
        price     = self.current_prices.get(symbol, 0)

        if price == 0:
            return   # we don't know the price yet, skip

        if direction == "LONG":
            # Allocate 10% of equity to this trade
            trade_value = self.total_equity() * 0.10
            quantity    = int(trade_value / price)   # whole shares only

            if quantity > 0 and self.cash >= quantity * price:
                order = OrderEvent(
                    symbol     = symbol,
                    order_type = "MARKET",
                    quantity   = quantity,
                    direction  = "BUY",
                )
                await queue.put(order)
                print(f"[Portfolio] Order placed: BUY {quantity} {symbol} @ ~${price:.2f}")

        elif direction == "EXIT":
            # Sell everything we hold
            quantity = self.positions.get(symbol, 0)
            if quantity > 0:
                order = OrderEvent(
                    symbol     = symbol,
                    order_type = "MARKET",
                    quantity   = quantity,
                    direction  = "SELL",
                )
                await queue.put(order)
                print(f"[Portfolio] Order placed: SELL {quantity} {symbol} @ ~${price:.2f}")

    async def on_fill(self, event: FillEvent):
        """
        Updates cash and positions after a trade is filled.
        Called after ExecutionHandler simulates the trade.
        """
        symbol    = event.symbol
        quantity  = event.quantity
        direction = event.direction
        cost      = event.fill_price * event.quantity + event.commission

        if direction == "BUY":
            self.cash -= cost
            self.positions[symbol] = self.positions.get(symbol, 0) + quantity
            print(f"[Portfolio] Bought {quantity} {symbol} | "
                  f"Cash remaining: ${self.cash:,.2f}")

        elif direction == "SELL":
            proceeds = event.fill_price * event.quantity - event.commission
            self.cash += proceeds
            self.positions[symbol] = self.positions.get(symbol, 0) - quantity
            print(f"[Portfolio] Sold {quantity} {symbol} | "
                  f"Cash: ${self.cash:,.2f}")

        # Record equity snapshot for performance chart
        self.equity_curve.append({
            "timestamp": event.timestamp if hasattr(event, "timestamp") else None,
            "equity":    self.total_equity(),
        })

    def update_price(self, symbol: str, price: float):
        """Called by the engine to keep current prices up to date."""
        self.current_prices[symbol] = price
