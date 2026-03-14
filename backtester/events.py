# backtester/events.py
# ─────────────────────────────────────────────────────────────
# This file defines the 4 "message types" that flow through
# the system. Think of them as sticky notes passed between
# departments in an office. Each department reads the note,
# does its job, and passes a new note to the next department.
# ─────────────────────────────────────────────────────────────

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class EventType(Enum):
    MARKET = "MARKET"   # new price data arrived
    SIGNAL = "SIGNAL"   # strategy wants to buy/sell
    ORDER  = "ORDER"    # portfolio sized up the trade
    FILL   = "FILL"     # trade was executed


# ── 1. MarketEvent ───────────────────────────────────────────
# Created by: data_handler.py
# Read by:    strategy.py
# Meaning:    "Here is the price of a stock at a given moment."
@dataclass
class MarketEvent:
    type: EventType = field(default=EventType.MARKET, init=False)
    symbol: str          # e.g. "AAPL"
    timestamp: datetime
    open:   float        # price at market open
    high:   float        # highest price that period
    low:    float        # lowest price that period
    close:  float        # price at market close  ← strategies mostly use this
    volume: float        # number of shares traded


# ── 2. SignalEvent ───────────────────────────────────────────
# Created by: strategy.py
# Read by:    portfolio.py
# Meaning:    "My rules say we should go LONG (buy) or EXIT."
@dataclass
class SignalEvent:
    type: EventType = field(default=EventType.SIGNAL, init=False)
    symbol: str
    timestamp: datetime
    direction: str    # "LONG", "SHORT", or "EXIT"


# ── 3. OrderEvent ────────────────────────────────────────────
# Created by: portfolio.py
# Read by:    execution_handler.py
# Meaning:    "Place an order for N shares in this direction."
@dataclass
class OrderEvent:
    type: EventType = field(default=EventType.ORDER, init=False)
    symbol: str
    order_type: str   # "MARKET" (execute now) or "LIMIT" (only at a price)
    quantity: int     # how many shares
    direction: str    # "BUY" or "SELL"


# ── 4. FillEvent ─────────────────────────────────────────────
# Created by: execution_handler.py
# Read by:    portfolio.py
# Meaning:    "The trade went through at this price with this commission."
@dataclass
class FillEvent:
    type: EventType = field(default=EventType.FILL, init=False)
    symbol: str
    quantity: int
    direction: str
    fill_price: float    # actual execution price (includes slippage)
    commission: float    # broker fee
