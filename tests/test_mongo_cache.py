from app.cache.instrument_cache import MongoInstrumentCache

class FakeCollection:
    def __init__(self): self.docs = {}
    def create_index(self, *args, **kwargs): pass
    def find_one(self, query):
        doc = self.docs.get(query["instrument_id"])
        if doc and doc["expires_at"] > query["expires_at"]["$gt"]:
            return dict(doc)
        return None
    def replace_one(self, query, document, upsert=False):
        self.docs[query["instrument_id"]] = dict(document)

def test_cache_round_trip():
    cache = MongoInstrumentCache(FakeCollection(), ttl_seconds=60)
    cache.set(106, {"symbol": "ADANI", "company_name": "Adani Enterprises"})
    result = cache.get(106)
    assert result["symbol"] == "ADANI"
    assert "expires_at" not in result

def test_cache_miss_then_hit():
    cache = MongoInstrumentCache(FakeCollection(), ttl_seconds=60)
    calls = []
    def loader(key):
        calls.append(key)
        return {"symbol": "SBIN"}
    assert cache.get_or_load(107, loader)["symbol"] == "SBIN"
    assert cache.get_or_load(107, loader)["symbol"] == "SBIN"
    assert calls == [107]
