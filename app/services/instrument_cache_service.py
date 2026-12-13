from app.cache.instrument_cache import MongoInstrumentCache
from app.repositories.instrument_repository import InstrumentRepository

class InstrumentCacheService:
    def __init__(self, repository=None, cache=None):
        self.repository = repository or InstrumentRepository()
        self.cache = cache or MongoInstrumentCache()

    def get_instrument(self, instrument_id: int) -> dict:
        # Mongo cache first; SQL Server is the source of truth on a cache miss.
        return self.cache.get_or_load(instrument_id, self.repository.find_by_id)
