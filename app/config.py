import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    sqlserver_driver: str = os.getenv("SQLSERVER_DRIVER", "ODBC Driver 17 for SQL Server")
    sqlserver_server: str = os.getenv("SQLSERVER_SERVER", r"localhost\\SQLEXPRESS")
    sqlserver_database: str = os.getenv("SQLSERVER_DATABASE", "TradePulseDB")
    sqlserver_trusted_connection: bool = os.getenv("SQLSERVER_TRUSTED_CONNECTION", "yes").lower() in {"yes", "true", "1"}
    sqlserver_username: str = os.getenv("SQLSERVER_USERNAME", "")
    sqlserver_password: str = os.getenv("SQLSERVER_PASSWORD", "")
    mongodb_uri: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    mongodb_database: str = os.getenv("MONGODB_DATABASE", "TradePulseCache")
    mongodb_collection: str = os.getenv("MONGODB_INSTRUMENT_CACHE_COLLECTION", "instrument_cache")
    mongodb_ttl_seconds: int = int(os.getenv("MONGODB_CACHE_TTL_SECONDS", "300"))

settings = Settings()
