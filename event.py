# event.py
class Event:
    """Classe base per tutti gli eventi."""
    pass

class MarketEvent(Event):
    """Evento che segnala l'arrivo di nuovi dati di mercato."""
    def __init__(self):
        self.type = 'MARKET'

class SignalEvent(Event):
    """Evento generato da una strategia per suggerire un'operazione."""
    def __init__(self, symbol, datetime, signal_type, strength=1.0):
        self.type = 'SIGNAL'
        self.symbol = symbol
        self.datetime = datetime
        self.signal_type = signal_type  # 'LONG' o 'SHORT'
        self.strength = strength

class OrderEvent(Event):
    """Evento che rappresenta l'invio di un ordine al broker."""
    def __init__(self, symbol, order_type, quantity, direction):
        self.type = 'ORDER'
        self.symbol = symbol
        self.order_type = order_type  # 'MKT' (Market) o 'LMT' (Limit)
        self.quantity = quantity
        self.direction = direction    # 'BUY' o 'SELL'

class FillEvent(Event):
    """Evento che rappresenta un ordine eseguito con successo."""
    def __init__(self, timeindex, symbol, exchange, quantity, direction, fill_cost, commission=0.0):
        self.type = 'FILL'
        self.timeindex = timeindex
        self.symbol = symbol
        self.exchange = exchange
        self.quantity = quantity
        self.direction = direction
        self.fill_cost = fill_cost
        self.commission = commission
