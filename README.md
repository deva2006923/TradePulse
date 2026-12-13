# TradePulse Backend — SQL Server + MongoDB

This folder matches your existing database setup:
- SQL Server Express: `localhost\\SQLEXPRESS`
- Database: `TradePulseDB`
- Python SQL connectivity: `pyodbc`
- MongoDB connectivity/cache: `pymongo`

SQL Server remains the source of truth for relational trading data. MongoDB is used only for temporary instrument caching (`instrument_cache`) with TTL expiry. No SQL tables are created, dropped or altered.

## Windows setup
Install Microsoft ODBC Driver 17 or 18 for SQL Server. Then in VS Code PowerShell:

```powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` to match your SQL Server and MongoDB setup. The default SQL Server configuration uses Windows Authentication, so you do not need a SQL Server password.

Start MongoDB locally, or configure `MONGODB_URI` with your Atlas connection string.

## Run tests and connection demo
```powershell
pytest -q
python -m app.main
```

Tests mock database access and do not require live database services. The demo checks SQL Server and MongoDB, then asks for an existing `InstrumentID`. On cache miss it loads from SQL Server and stores a temporary copy in MongoDB.

## Schema note
The project code uses the visible Instrument columns from your screenshot:
`InstrumentID`, `Symbol`, `CompanyName`, `TradingStatus`.
The other table column lists were not visible, so their SQL repositories are intentionally not guessed. This backend does not modify your existing database schema.
