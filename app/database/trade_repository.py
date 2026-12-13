
from app.database.sqlserver_connection import SQLServerConnection


class TradeRepository:

    def save_trade(self, trade):

        connection = SQLServerConnection.get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("SET XACT_ABORT ON")
            cursor.execute("BEGIN TRANSACTION")

            # Lock and retrieve both orders
            cursor.execute("""
                SELECT OrderID, RemainingQuantity, Status
                FROM dbo.[Order] WITH (UPDLOCK, HOLDLOCK)
                WHERE OrderID IN (?, ?)
            """, (
                trade.buy_order_id,
                trade.sell_order_id
            ))

            rows = {
                row.OrderID: row
                for row in cursor.fetchall()
            }

            buy = rows.get(trade.buy_order_id)
            sell = rows.get(trade.sell_order_id)

            if buy is None or sell is None:
                raise ValueError("Buyer or seller order not found.")

            if buy.RemainingQuantity < trade.quantity:
                raise ValueError("Insufficient buyer quantity.")

            if sell.RemainingQuantity < trade.quantity:
                raise ValueError("Insufficient seller quantity.")

            # Generate TradeID safely within transaction
            cursor.execute("""
                SELECT ISNULL(MAX(TradeID), 0) + 1
                FROM dbo.Trade WITH (UPDLOCK, HOLDLOCK)
            """)

            trade_id = cursor.fetchone()[0]

            # Insert trade
            cursor.execute("""
                INSERT INTO dbo.Trade (
                    TradeID,
                    BuyOrderID,
                    SellOrderID,
                    InstrumentID,
                    TradePrice,
                    TradeQuantity,
                    TradeTime
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                trade_id,
                trade.buy_order_id,
                trade.sell_order_id,
                trade.instrument_id,
                trade.price,
                trade.quantity,
                trade.executed_at.replace(tzinfo=None)
            ))

            # Update buyer order
            cursor.execute("""
                UPDATE dbo.[Order]
                SET RemainingQuantity = RemainingQuantity - ?,
                    Status = CASE
                        WHEN RemainingQuantity - ? = 0
                        THEN 'Filled'
                        ELSE 'PartiallyFilled'
                    END
                WHERE OrderID = ?
            """, (
                trade.quantity,
                trade.quantity,
                trade.buy_order_id
            ))

            # Update seller order
            cursor.execute("""
                UPDATE dbo.[Order]
                SET RemainingQuantity = RemainingQuantity - ?,
                    Status = CASE
                        WHEN RemainingQuantity - ? = 0
                        THEN 'Filled'
                        ELSE 'PartiallyFilled'
                    END
                WHERE OrderID = ?
            """, (
                trade.quantity,
                trade.quantity,
                trade.sell_order_id
            ))

            connection.commit()

            return trade_id

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
