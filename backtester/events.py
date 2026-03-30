from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class EventType(Enum):
    MARKET = "MARKET"   
    SIGNAL = "SIGNAL"   
    ORDER  = "ORDER"    
    FILL   = "FILL"     


@dataclass
class MarketEvent:
    type: EventType = field(default=EventType.MARKET, init=False)
    symbol: str          
    timestamp: datetime
    open:   float        
    high:   float        
    low:    float        
    close:  float        
    volume: float        


@dataclass
class SignalEvent:
    type: EventType = field(default=EventType.SIGNAL, init=False)
    symbol: str
    timestamp: datetime
    direction: str    


@dataclass
class OrderEvent:
    type: EventType = field(default=EventType.ORDER, init=False)
    symbol: str
    order_type: str   
    quantity: int     
    direction: str    


@dataclass
class FillEvent:
    type: EventType = field(default=EventType.FILL, init=False)
    symbol: str
    quantity: int
    direction: str
    fill_price: float    
    commission: float    