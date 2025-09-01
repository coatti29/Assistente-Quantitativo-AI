# ottimizzatore.py

import yfinance as yf
from backtesting import Backtest, Strategy
import pandas as pd

def SMA(series, n):
    """Funzione per calcolare la Media Mobile Semplice."""
    return pd.Series(series).rolling(n).mean()

# La strategia è quasi identica, ma i parametri ora sono variabili
# che il motore di ottimizzazione potrà modificare.
class MaCrossStrategy(Strategy):
    # Definiamo i parametri che vogliamo ottimizzare
    fast_ma_period = 10 
    slow_ma_period = 20

    def init(self):
        # Il codice calcola le medie mobili usando i parametri della classe
        self.sma_fast = self.I(SMA, self.data.Close, self.fast_ma_period)
        self.sma_slow = self.I(SMA, self.data.Close, self.slow_ma_period)

    def next(self):
        if self.sma_fast > self.sma_slow and not self.position:
            self.buy()
        elif self.sma_fast < self.sma_slow and self.position:
            self.position.close()

# --- Preparazione Dati ---
print("Recupero dati storici per l'ottimizzazione...")
TICKER = 'AAPL'
data = yf.download(TICKER, start='2020-01-01', end='2023-12-31')

if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)
print("✅ Dati recuperati.")

# --- Ottimizzazione ---
bt = Backtest(data, MaCrossStrategy, cash=100000, commission=.002)

print("\nAvvio del processo di ottimizzazione (potrebbe richiedere tempo)...")

# Qui diciamo al backtester di provare diverse combinazioni di parametri
stats = bt.optimize(
    # Definiamo l'intervallo di valori da testare per ogni parametro
    fast_ma_period=range(5, 31, 5),   # Prova 5, 10, 15, 20, 25, 30
    slow_ma_period=range(20, 61, 10), # Prova 20, 30, 40, 50, 60
    
    # Definiamo la metrica che vogliamo massimizzare
    maximize='Equity Final [$]',
    
    # Aggiungiamo un vincolo per evitare combinazioni illogiche
    # (la media veloce non può essere più lenta di quella lenta)
    constraint=lambda p: p.fast_ma_period < p.slow_ma_period
)

print("✅ Ottimizzazione completata.")

# --- Risultati ---
print("\n--- 📊 Risultati della Migliore Combinazione Trovata ---")
print(stats)

print("\n--- 📈 Parametri Ottimali ---")
print(stats['_strategy'])
