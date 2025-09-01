# data_handler.py (Versione Corretta)
import pandas as pd
import yfinance as yf

class DataHandler:
    def __init__(self, event_queue, symbol_list, start_date, end_date):
        self.event_queue = event_queue
        self.symbol_list = symbol_list
        self.start_date = start_date
        self.end_date = end_date
        self.symbol_data = {}
        self.latest_symbol_data = {}
        self.continue_backtest = True
        self._get_data()
        self.data_iterator = self._create_iterator()

    def _get_data(self):
        print("Recupero dati di mercato...")
        for symbol in self.symbol_list:
            # Scarichiamo i dati e ci assicuriamo che l'indice delle colonne sia semplice
            data = yf.download(symbol, self.start_date, self.end_date, group_by='ticker')
            if isinstance(data.columns, pd.MultiIndex):
                data = data[symbol]
            self.symbol_data[symbol] = data
        print("Dati recuperati.")

    def _create_iterator(self):
        # --- CORREZIONE APPLICATA QUI ---
        # Uniamo tutti gli indici delle date in uno unico, ordinato e senza duplicati
        combined_index = pd.DatetimeIndex([])
        for symbol in self.symbol_list:
            combined_index = combined_index.union(self.symbol_data[symbol].index)
        
        return iter(combined_index)

    def get_latest_bar(self, symbol):
        try:
            return self.latest_symbol_data[symbol]
        except KeyError:
            return None

    def update_bars(self):
        try:
            current_date = next(self.data_iterator)
        except StopIteration:
            self.continue_backtest = False
            return

        for symbol in self.symbol_list:
            try:
                bar = self.symbol_data[symbol].loc[current_date]
                self.latest_symbol_data[symbol] = bar
            except KeyError:
                pass
        
        from event import MarketEvent
        self.event_queue.put(MarketEvent())
