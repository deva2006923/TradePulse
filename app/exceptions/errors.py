class TradePulseError(Exception): pass
class ValidationError(TradePulseError): pass
class DatabaseConnectionError(TradePulseError): pass
class CacheConnectionError(TradePulseError): pass
class InstrumentNotFoundError(TradePulseError): pass
class OrderNotFoundError(TradePulseError): pass
class InvalidOrderStateError(TradePulseError): pass
