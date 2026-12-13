from app.database.sqlserver_connection import SQLServerConnection
from app.exceptions import InstrumentNotFoundError, DatabaseConnectionError

class InstrumentRepository:
    # Column names confirmed from your screenshot.
    FIND_BY_ID_SQL = '''
        SELECT InstrumentID, Symbol, CompanyName, TradingStatus
        FROM dbo.Instrument
        WHERE InstrumentID = ?
    '''

    def find_by_id(self, instrument_id: int) -> dict:
        connection = SQLServerConnection.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(self.FIND_BY_ID_SQL, instrument_id)
            row = cursor.fetchone()
            if row is None:
                raise InstrumentNotFoundError(f"Instrument {instrument_id} not found.")
            return {
                "instrument_id": row.InstrumentID,
                "symbol": row.Symbol,
                "company_name": row.CompanyName,
                "trading_status": row.TradingStatus,
            }
        except InstrumentNotFoundError:
            raise
        except Exception as exc:
            raise DatabaseConnectionError("Instrument read from SQL Server failed.") from exc
        finally:
            connection.close()
