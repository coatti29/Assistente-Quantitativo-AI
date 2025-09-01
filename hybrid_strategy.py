# hybrid_strategy.py

import pandas as pd
import numpy as np
from event import SignalEvent
from strategy import Strategy

class HybridStrategy(Strategy):
    """
    Strategia che combina l'incrocio di medie mobili con un filtro di sentiment.
    """
    def __init__(self, bars, event_queue, fast_window=10, slow_window=20):
        self.bars = bars
        self.event_queue = event_queue
        self.symbol_list = self.bars.symbol_list
        self.fast_window = fast_window
        self.slow_window = slow_window
        
        # Dati calcolati una sola volta all'inizio per efficienza
        self.invested = {symbol: False for symbol in self.symbol_list}
        self.signals_df = self._calculate_initial_signals()

    def _calculate_initial_signals(self):
        """
        Pre-calcola gli indicatori tecnici e il sentiment simulato per l'intero dataset.
        """
        signals_df = pd.DataFrame()
        
        # Usiamo un solo simbolo per questo esempio
        symbol = self.symbol_list[0]
        df = self.bars.symbol_data[symbol].copy()
        
        # 1. Calcolo Medie Mobili
        df['SMA_fast'] = df['Close'].rolling(window=self.fast_window).mean()
        df['SMA_slow'] = df['Close'].rolling(window=self.slow_window).mean()
        
        # 2. Simulazione del Sentiment
        # NOTA: In un sistema reale, qui caricheremmo dati di sentiment storici.
        # Per ora, generiamo valori casuali tra -1 e 1 per testare la logica.
        np.random.seed(42) # Rende i numeri casuali "ripetibili" per test consistenti
        df['SentimentScore'] = np.random.uniform(-1, 1, size=len(df))
        
        # 3. Creazione del segnale tecnico (1 per incrocio rialzista, 0 altrimenti)
        df['signal_technical'] = 0.0
        df['signal_technical'] = np.where(df['SMA_fast'] > df['SMA_slow'], 1.0, 0.0)
        
        # 'positions' rileva il giorno esatto del cambio di segnale (es. da 0 a 1)
        df['positions'] = df['signal_technical'].diff()
        
        return df

    def calculate_signals(self, event):
        """
        Controlla i segnali pre-calcolati per la data corrente e genera eventi.
        """
        if event.type == 'MARKET':
            for s in self.symbol_list:
                # Prendiamo la data corrente dall'evento di mercato
                bar_date = self.bars.get_latest_bar(s).name
                
                try:
                    # Estraiamo i segnali calcolati per la data corrente
                    posizione = self.signals_df.loc[bar_date]['positions']
                    sentiment = self.signals_df.loc[bar_date]['SentimentScore']

                    # CONDIZIONE DI ACQUISTO:
                    # C'è un incrocio rialzista (positions == 1.0) E il sentiment è positivo
                    if posizione == 1.0 and sentiment > 0:
                        if not self.invested[s]:
                            signal = SignalEvent(s, bar_date, 'LONG') # LONG = Comprare
                            self.event_queue.put(signal)
                            self.invested[s] = True
                            
                    # CONDIZIONE DI VENDITA:
                    # C'è un incrocio ribassista (positions == -1.0) E il sentiment è negativo
                    elif posizione == -1.0 and sentiment < 0:
                        if self.invested[s]:
                            signal = SignalEvent(s, bar_date, 'SHORT') # SHORT = Vendere
                            self.event_queue.put(signal)
                            self.invested[s] = False
                except (KeyError, IndexError):
                    # Salta il giorno se non ci sono dati o segnali calcolati (es. all'inizio)
                    pass
