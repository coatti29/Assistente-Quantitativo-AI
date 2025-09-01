# execution.py
from event import FillEvent

class SimulatedExecutionHandler:
    def __init__(self, event_queue):
        self.event_queue = event_queue

    def execute_order(self, event, bars):
        if event.type == 'ORDER':
            # Simuliamo che l'ordine venga eseguito al prezzo di chiusura del giorno
            bar = bars.get_latest_bar(event.symbol)
            if bar is not None:
                fill_event = FillEvent(
                    bar.name, event.symbol, 'ARCA', event.quantity, 
                    event.direction, bar['Close'], commission=5.0
                )
                self.event_queue.put(fill_event)
