
from decimal import Decimal

from app.database.sqlserver_connection import SQLServerConnection
from app.database.mongo_connection import MongoConnection

from app.services.instrument_cache_service import InstrumentCacheService
from app.services.trade_service import TradePulseService

from app.models import Instrument, LimitOrder, OrderSide


# Temporary repository for review demonstration
class DemoTradeRepository:

    def __init__(self):
        self.next_trade_id = 1

    def save_trade(self, trade):
        trade_id = self.next_trade_id
        self.next_trade_id += 1
        return trade_id


def main():

    print("\n======================================")
    print("          TRADEPULSE DEMO")
    print("======================================")

    try:

        # 1. Database connections
        print("\n[1] DATABASE CONNECTIONS")

        if not SQLServerConnection.health_check():
            raise RuntimeError("SQL Server connection failed")

        print("SQL Server: Connected")

        mongo_db = MongoConnection.get_database()
        mongo_db.command("ping")

        print("MongoDB: Connected")

        # 2. Instrument retrieval
        print("\n[2] INSTRUMENT RETRIEVAL")

        instrument_id = int(
            input("Enter InstrumentID (example 106): ")
        )

        data = InstrumentCacheService().get_instrument(
            instrument_id
        )

        print("\nInstrument Details:")
        print("ID:", data["instrument_id"])
        print("Symbol:", data["symbol"])
        print("Company:", data["company_name"])
        print("Status:", data["trading_status"])

        instrument = Instrument(
            instrument_id=data["instrument_id"],
            symbol=data["symbol"],
            company_name=data["company_name"],
            trading_status=data["trading_status"]
        )

        # 3. Initialize matching engine
        print("\n[3] INITIALIZING MATCHING ENGINE")

        demo_repository = DemoTradeRepository()

        service = TradePulseService(
            instruments=[instrument],
            trade_repository=demo_repository
        )

        print("Matching engine initialized.")

        # 4. Submit buyer order
        print("\n[4] SUBMIT BUY ORDER")

        buyer_order = LimitOrder(
            order_id=900001,
            trader_id=9001,
            instrument_id=instrument_id,
            side=OrderSide.BUY,
            quantity=100,
            limit_price=Decimal("150")
        )

        service.submit_order(buyer_order)

        print("BUY order submitted successfully.")
        print("Buyer quantity:", buyer_order.quantity)
        print("Buyer price: 150")

        # 5. Submit seller order
        print("\n[5] SUBMIT SELL ORDER")

        seller_order = LimitOrder(
            order_id=900002,
            trader_id=9002,
            instrument_id=instrument_id,
            side=OrderSide.SELL,
            quantity=60,
            limit_price=Decimal("145")
        )

        service.submit_order(seller_order)

        print("SELL order submitted successfully.")
        print("Seller quantity:", seller_order.quantity)
        print("Seller price: 145")

        # 6. Display executed trades
        print("\n[6] TRADE EXECUTION")

        trades = service.get_trades()

        if trades:

            for trade in trades:

                print("\nTrade Details")
                print("-------------------------")
                print("Trade ID:", trade.trade_id)
                print("Instrument:", trade.instrument_id)
                print("Buyer Order:", trade.buy_order_id)
                print("Seller Order:", trade.sell_order_id)
                print("Execution Price:", trade.price)
                print("Matched Quantity:", trade.quantity)

        else:
            print("No matching trades found.")

        # 7. Display order status
        print("\n[7] FINAL ORDER STATUS")

        print(
            "Buyer Remaining:",
            buyer_order.quantity
        )

        print(
            "Buyer Status:",
            buyer_order.status.value
        )

        print(
            "Seller Remaining:",
            seller_order.quantity
        )

        print(
            "Seller Status:",
            seller_order.status.value
        )

        # 8. Summary
        print("\n======================================")
        print("       TRADEPULSE DEMO COMPLETED")
        print("======================================")

    except Exception as exc:

        print("\nDEMO FAILED:", exc)

    finally:

        MongoConnection.close()


if __name__ == "__main__":
    main()
