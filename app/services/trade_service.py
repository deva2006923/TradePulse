
from app.services.interfaces import ITradePulseService
from app.services.analytics_service import AnalyticsService

from app.exceptions import (
    InstrumentNotFoundError,
    OrderNotFoundError,
    ValidationError
)

from app.models import (
    Order,
    LimitOrder,
    Instrument,
    OrderSide,
    OrderStatus,
    Trade
)

from app.database.trade_repository import TradeRepository


class TradePulseService(ITradePulseService):

    def __init__(
        self,
        instruments=None,
        orders=None,
        trade_repository=None
    ):
        self.instruments = {
            item.instrument_id: item
            for item in (instruments or [])
        }

        self.orders = {
            item.order_id: item
            for item in (orders or [])
        }

        self.trades = []
        self.analytics = AnalyticsService()

        self.trade_repository = (
            trade_repository
            if trade_repository is not None
            else TradeRepository()
        )

    def submit_order(self, order: Order) -> Order:

        if order.instrument_id not in self.instruments:
            raise InstrumentNotFoundError(
                f"Instrument {order.instrument_id} not found."
            )

        if order.order_id in self.orders:
            raise ValidationError(
                f"Order {order.order_id} already exists."
            )

        self.orders[order.order_id] = order

        self.match_orders()

        return order

    def match_orders(self) -> list[Trade]:

        new_trades = []

        instrument_ids = {
            order.instrument_id
            for order in self.orders.values()
        }

        for instrument_id in instrument_ids:

            buys = [
                order for order in self.orders.values()
                if order.instrument_id == instrument_id
                and order.side == OrderSide.BUY
                and order.status in (
                    OrderStatus.NEW,
                    OrderStatus.PARTIALLY_FILLED
                )
                and isinstance(order, LimitOrder)
                and order.quantity > 0
            ]

            sells = [
                order for order in self.orders.values()
                if order.instrument_id == instrument_id
                and order.side == OrderSide.SELL
                and order.status in (
                    OrderStatus.NEW,
                    OrderStatus.PARTIALLY_FILLED
                )
                and isinstance(order, LimitOrder)
                and order.quantity > 0
            ]

            # Price-time priority
            buys.sort(
                key=lambda order: (
                    -order.limit_price,
                    order.created_at,
                    order.order_id
                )
            )

            sells.sort(
                key=lambda order: (
                    order.limit_price,
                    order.created_at,
                    order.order_id
                )
            )

            for buy in buys:

                for sell in sells:

                    if buy.quantity <= 0:
                        break

                    if sell.quantity <= 0:
                        continue

                    # Prevent self-trading
                    if buy.trader_id == sell.trader_id:
                        continue

                    # Check price compatibility
                    if buy.limit_price < sell.limit_price:
                        break

                    matched_quantity = min(
                        buy.quantity,
                        sell.quantity
                    )

                    # Execution at the earlier order's price
                    execution_price = (
                        buy.limit_price
                        if (buy.created_at, buy.order_id)
                        <= (sell.created_at, sell.order_id)
                        else sell.limit_price
                    )

                    # Trade ID must be positive
                    trade = Trade(
                        trade_id=len(self.trades) + 1,
                        instrument_id=instrument_id,
                        buy_order_id=buy.order_id,
                        sell_order_id=sell.order_id,
                        price=execution_price,
                        quantity=matched_quantity
                    )

                    # Save using the configured repository
                    saved_trade_id = (
                        self.trade_repository.save_trade(trade)
                    )

                    saved_trade = Trade(
                        trade_id=saved_trade_id,
                        instrument_id=instrument_id,
                        buy_order_id=buy.order_id,
                        sell_order_id=sell.order_id,
                        price=execution_price,
                        quantity=matched_quantity,
                        executed_at=trade.executed_at
                    )

                    self.trades.append(saved_trade)
                    new_trades.append(saved_trade)

                    # Update remaining quantities
                    buy.quantity -= matched_quantity
                    sell.quantity -= matched_quantity

                    buy.status = (
                        OrderStatus.FILLED
                        if buy.quantity == 0
                        else OrderStatus.PARTIALLY_FILLED
                    )

                    sell.status = (
                        OrderStatus.FILLED
                        if sell.quantity == 0
                        else OrderStatus.PARTIALLY_FILLED
                    )

        return new_trades

    def get_trades(self) -> list[Trade]:
        return list(self.trades)

    def cancel_order(self, order_id: int) -> bool:

        order = self.orders.get(order_id)

        if order is None:
            raise OrderNotFoundError(
                f"Order {order_id} not found."
            )

        if order.status == OrderStatus.FILLED:
            raise ValidationError(
                "Cannot cancel a filled order."
            )

        order.status = OrderStatus.CANCELLED

        return True

    def get_instrument(self, instrument_id: int) -> Instrument:

        if instrument_id not in self.instruments:
            raise InstrumentNotFoundError(
                f"Instrument {instrument_id} not found."
            )

        return self.instruments[instrument_id]

    def get_orders_by_status(self, status: str) -> list[Order]:

        return self.analytics.filter_orders_by_status(
            list(self.orders.values()),
            status
        )

    def group_orders_by_side(self) -> dict[str, int]:

        return self.analytics.group_orders_by_side(
            list(self.orders.values())
        )

    def get_top_traded_instruments(
        self,
        trades: list[Trade],
        top_n: int
    ) -> list[dict]:

        return self.analytics.top_traded_instruments(
            trades,
            top_n
        )
