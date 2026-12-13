from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from app.exceptions import ValidationError

class OrderSide(str, Enum):
    BUY = "Buy"
    SELL = "Sell"

class OrderStatus(str, Enum):
    NEW = "New"
    PARTIALLY_FILLED = "PartiallyFilled"
    FILLED = "Filled"
    CANCELLED = "Cancelled"
    REJECTED = "Rejected"

@dataclass
class Trader:
    trader_id: int
    name: str
    email: str
    def __post_init__(self):
        if self.trader_id <= 0 or not self.name.strip() or "@" not in self.email:
            raise ValidationError("Trader requires a positive ID, name and valid email.")

@dataclass
class Instrument:
    instrument_id: int
    symbol: str
    company_name: str
    trading_status: str = "Active"
    def __post_init__(self):
        if self.instrument_id <= 0 or not self.symbol.strip() or not self.company_name.strip():
            raise ValidationError("Instrument requires a positive ID, symbol and company name.")

@dataclass
class Order:
    order_id: int
    trader_id: int
    instrument_id: int
    side: OrderSide
    quantity: int
    status: OrderStatus = OrderStatus.NEW
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    def __post_init__(self):
        if min(self.order_id, self.trader_id, self.instrument_id, self.quantity) <= 0:
            raise ValidationError("Order IDs and quantity must be positive.")
        self.side = OrderSide(self.side)
        self.status = OrderStatus(self.status)

@dataclass
class LimitOrder(Order):
    limit_price: Decimal = Decimal("0")
    def __post_init__(self):
        super().__post_init__()
        self.limit_price = Decimal(str(self.limit_price))
        if self.limit_price <= 0:
            raise ValidationError("Limit price must be positive.")

@dataclass
class MarketOrder(Order):
    pass

@dataclass(frozen=True)
class Trade:
    trade_id: int
    instrument_id: int
    buy_order_id: int
    sell_order_id: int
    price: Decimal
    quantity: int
    executed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    def __post_init__(self):
        if min(self.trade_id, self.instrument_id, self.buy_order_id, self.sell_order_id, self.quantity) <= 0:
            raise ValidationError("Trade IDs and quantity must be positive.")
        if Decimal(str(self.price)) <= 0:
            raise ValidationError("Trade price must be positive.")

@dataclass(frozen=True)
class PriceLevel:
    level_id: int
    instrument_id: int
    side: OrderSide
    price: Decimal
    total_quantity: int
    def __post_init__(self):
        if min(self.level_id, self.instrument_id, self.total_quantity) <= 0 or Decimal(str(self.price)) <= 0:
            raise ValidationError("Price level values must be positive.")
        object.__setattr__(self, "side", OrderSide(self.side))
        object.__setattr__(self, "price", Decimal(str(self.price)))
