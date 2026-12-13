from unittest.mock import MagicMock, patch
from app.database.sqlserver_connection import SQLServerConnection

def test_health_check_runs_select_one_and_closes():
    fake = MagicMock()
    cursor = MagicMock()
    cursor.fetchone.return_value = (1,)
    fake.cursor.return_value = cursor
    with patch("app.database.sqlserver_connection.pyodbc.connect", return_value=fake):
        assert SQLServerConnection.health_check()
    cursor.execute.assert_called_once_with("SELECT 1")
    fake.close.assert_called_once()
