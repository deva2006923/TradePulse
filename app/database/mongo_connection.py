from pymongo import MongoClient
from pymongo.errors import PyMongoError
from app.config import settings
from app.exceptions import CacheConnectionError

class MongoConnection:
    _client = None

    @classmethod
    def get_database(cls):
        try:
            if cls._client is None:
                cls._client = MongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=3000)
            cls._client.admin.command("ping")
            return cls._client[settings.mongodb_database]
        except PyMongoError as exc:
            raise CacheConnectionError("MongoDB connection failed. Check MONGODB_URI and MongoDB service.") from exc

    @classmethod
    def close(cls):
        if cls._client is not None:
            cls._client.close()
            cls._client = None
