from collections import Counter, defaultdict
from app.models import Order, Trade, OrderStatus

class AnalyticsService:
    def filter_orders_by_status(self, orders: list[Order], status: str) -> list[Order]:
        wanted = OrderStatus(status)
        return [order for order in orders if order.status == wanted]

    def group_orders_by_side(self, orders: list[Order]) -> dict[str, int]:
        counts = Counter(order.side.value for order in orders)
        return {"Buy": counts.get("Buy", 0), "Sell": counts.get("Sell", 0)}

    def top_traded_instruments(self, trades: list[Trade], top_n: int = 5) -> list[dict]:
        totals = defaultdict(int)
        for trade in trades:
            totals[trade.instrument_id] += trade.quantity
        return [{"instrument_id": key, "total_quantity": value}
                for key, value in sorted(totals.items(), key=lambda item: (-item[1], item[0]))[:max(0, top_n)]]
