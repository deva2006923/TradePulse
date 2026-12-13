from app.services.instrument_cache_service import InstrumentCacheService

class FakeRepository:
    def __init__(self): self.calls = 0
    def find_by_id(self, key):
        self.calls += 1
        return {"instrument_id": key, "symbol": "ADANI"}

class FakeCache:
    def __init__(self): self.docs = {}
    def get_or_load(self, key, loader):
        if key not in self.docs:
            self.docs[key] = loader(key)
        return self.docs[key]

def test_cache_service_uses_repository_only_on_miss():
    repo = FakeRepository()
    service = InstrumentCacheService(repo, FakeCache())
    service.get_instrument(106)
    service.get_instrument(106)
    assert repo.calls == 1
