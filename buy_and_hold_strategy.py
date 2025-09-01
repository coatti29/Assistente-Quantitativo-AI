# buy_and_hold_strategy.py (Versione Corretta)

from event import SignalEvent
from strategy import Strategy

class BuyAndHoldStrategy(Strategy):
    """
    Strategia molto semplice che invia un segnale di acquisto
    per ogni titolo non appena riceve i primi dati di mercato.
    """

    def __init__(self, bars, event_queue):
        self.bars = bars
        self.event_queue = event_queue
        self.symbol_list = self.bars.symbol_list
        self.bought = self._calculate_initial_bought()

    def _calculate_initial_bought(self):
        """Prepara un dizionario per tenere traccia di cosa è stato comprato."""
        bought = {}
        for s in self.symbol_list:
            bought[s] = False
        return bought

    def calculate_signals(self, event):
        """
        Genera un segnale di acquisto (LONG) per ogni simbolo.
        """
        if event.type == 'MARKET':
            for s in self.symbol_list:
                bars = self.bars.get_latest_bar(s)
                if bars is not None and not self.bought[s]:
                    # Correzione: prima il simbolo (s), poi la data (bars.name)
                    signal = SignalEvent(s, bars.name, 'LONG')
                    self.event_queue.put(signal)
                    self.bought[s] = True
