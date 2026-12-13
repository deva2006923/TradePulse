import pytest
from app.models import Trader, Instrument, LimitOrder, OrderSide, PriceLevel, Trade
from app.exceptions import ValidationError

def test_valid_entities():
    assert Trader(1, "Deva", "deva@example.com").trader_id == 1
    assert Instrument(106, "ADANI", "Adani Enterprises").symbol == "ADANI"

def test_invalid_trader():
    with pytest.raises(ValidationError):
        Trader(0, "", "bad")

def test_limit_order_validation():
    assert str(LimitOrder(1, 1, 106, OrderSide.BUY, 10, limit_price="990").limit_price) == "990"
    with pytest.raises(ValidationError):
        LimitOrder(2, 1, 106, OrderSide.BUY, 10, limit_price="0")

def test_price_level_and_trade_validation():
    assert PriceLevel(1, 106, OrderSide.BUY, "990", 50).total_quantity == 50
    with pytest.raises(ValidationError):
        Trade(1, 106, 1, 2, "0", 5)
