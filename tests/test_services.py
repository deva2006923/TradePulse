import pytest
from app.models import Instrument, LimitOrder, OrderSide
from app.services.trade_service import TradePulseService
from app.exceptions import InstrumentNotFoundError, OrderNotFoundError

def test_submit_cancel_and_filter():
    service = TradePulseService([Instrument(106, "ADANI", "Adani Enterprises")])
    order = LimitOrder(1, 1, 106, OrderSide.BUY, 10, limit_price="990")
    assert service.submit_order(order).order_id == 1
    assert service.cancel_order(1)
    assert service.get_orders_by_status("Cancelled")[0].order_id == 1

def test_unknown_instrument():
    with pytest.raises(InstrumentNotFoundError):
        TradePulseService().submit_order(LimitOrder(1, 1, 999, OrderSide.BUY, 10, limit_price="10"))

def test_unknown_order():
    with pytest.raises(OrderNotFoundError):
        TradePulseService().cancel_order(404)

def test_side_analytics():
    service = TradePulseService([Instrument(106, "ADANI", "Adani Enterprises")])
    service.submit_order(LimitOrder(1, 1, 106, OrderSide.BUY, 10, limit_price="990"))
    assert service.group_orders_by_side() == {"Buy": 1, "Sell": 0}
