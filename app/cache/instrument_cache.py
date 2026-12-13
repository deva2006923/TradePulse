from datetime import datetime, timedelta, timezone
from pymongo import ASCENDING
from pymongo.errors import PyMongoError
from app.config import settings
from app.database.mongo_connection import MongoConnection
from app.exceptions import CacheConnectionError

class MongoInstrumentCache:
    def __init__(self, collection=None, ttl_seconds=None):
        self._collection = collection
        self.ttl_seconds = ttl_seconds or settings.mongodb_ttl_seconds

    @property
    def collection(self):
        if self._collection is None:
            self._collection = MongoConnection.get_database()[settings.mongodb_collection]
            self._collection.create_index([("expires_at", ASCENDING)], expireAfterSeconds=0)
            self._collection.create_index([("instrument_id", ASCENDING)], unique=True)
        return self._collection

    def get(self, instrument_id: int):
        try:
            doc = self.collection.find_one({
                "instrument_id": instrument_id,
                "expires_at": {"$gt": datetime.now(timezone.utc)}
            })
            if doc:
                doc.pop("_id", None)
                doc.pop("expires_at", None)
                return doc
            return None
        except PyMongoError as exc:
            raise CacheConnectionError("MongoDB cache read failed.") from exc

    def set(self, instrument_id: int, payload: dict):
        try:
            doc = dict(payload)
            doc["instrument_id"] = instrument_id
            doc["expires_at"] = datetime.now(timezone.utc) + timedelta(seconds=self.ttl_seconds)
            self.collection.replace_one({"instrument_id": instrument_id}, doc, upsert=True)
        except PyMongoError as exc:
            raise CacheConnectionError("MongoDB cache write failed.") from exc

    def get_or_load(self, instrument_id: int, loader):
        cached = self.get(instrument_id)
        if cached is not None:
            return cached
        fresh = loader(instrument_id)
        self.set(instrument_id, fresh)
        return fresh
