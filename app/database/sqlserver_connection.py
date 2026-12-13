
import pyodbc

from app.config import settings
from app.exceptions import DatabaseConnectionError


class SQLServerConnection:

    @staticmethod
    def connection_string():
        parts = [
            f"DRIVER={{{settings.sqlserver_driver}}}",
            f"SERVER={settings.sqlserver_server}",
            f"DATABASE={settings.sqlserver_database}",
            "TrustServerCertificate=yes",
        ]

        if settings.sqlserver_trusted_connection:
            parts.append("Trusted_Connection=yes")
        else:
            parts.extend([
                f"UID={settings.sqlserver_username}",
                f"PWD={settings.sqlserver_password}"
            ])

        return ";".join(parts) + ";"

    @classmethod
    def get_connection(cls):
        try:
            return pyodbc.connect(
                cls.connection_string(),
                timeout=5
            )
        except pyodbc.Error as exc:
            raise DatabaseConnectionError(
                "SQL Server connection failed. "
                "Check ODBC driver, server and .env settings."
            ) from exc

    @classmethod
    def health_check(cls):
        connection = cls.get_connection()

        try:
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            return cursor.fetchone()[0] == 1

        finally:
            connection.close()
