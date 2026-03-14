# backtester/execution_handler.py
# ─────────────────────────────────────────────────────────────
# This file simulates a brokerage executing your trades.
#
# In real life, two things reduce your profits that naive
# backtests ignore:
#
#   1. COMMISSION — the broker charges a fee per trade
#      e.g. $1 flat fee or 0.1% of trade value
#
#   2. SLIPPAGE — when you place a large order, the act of
#      buying pushes the price up slightly before you're filled.
#      e.g. you wanted to buy at $150.00 but actually paid $150.08
#
# By modelling these, our backtest results are more realistic.
# This is where the "15% more accurate" resume bullet comes from —
# you'll measure the P&L difference with and without these models.
# ─────────────────────────────────────────────────────────────

import asyncio
from backtester.events import OrderEvent, FillEvent


class ExecutionHandler:
    """
    Simulates order execution with configurable slippage and commission.

    slippage_pct  : fraction of price added as slippage  (e.g. 0.001 = 0.1%)
    commission    : flat dollar fee per trade             (e.g. 1.0 = $1)
    """

    def __init__(
        self,
        current_prices: dict,        # reference to portfolio's price dict
        slippage_pct: float = 0.001, # 0.1% slippage
        commission:   float = 1.0,   # $1 flat commission per trade
    ):
        self.current_prices = current_prices
        self.slippage_pct   = slippage_pct
        self.commission     = commission

    async def on_order(self, event: OrderEvent, queue: asyncio.Queue):
        """
        Takes an OrderEvent, applies slippage + commission,
        and emits a FillEvent back into the queue.
        """
        symbol    = event.symbol
        base_price = self.current_prices.get(symbol, 0)

        if base_price == 0:
            print(f"[Execution] WARNING: No price for {symbol}, order skipped.")
            return

        # Apply slippage: buying costs slightly more, selling gets slightly less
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
