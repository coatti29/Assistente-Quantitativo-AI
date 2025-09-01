# validatore_strategia.py (Versione 2.0 con Stop Loss)

import yfinance as yf
from backtesting import Backtest, Strategy
import pandas as pd

# --- Funzioni Indicatore (invariate) ---
def SMA(series, n):
    return pd.Series(series).rolling(n).mean()

def RSI(series, n=14):
    series = pd.Series(series)
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).ewm(alpha=1/n, adjust=False).mean()
    loss = (-delta.where(delta < 0, 0)).ewm(alpha=1/n, adjust=False).mean()
    rs = gain / loss
    rs.fillna(0, inplace=True)
    return 100 - (100 / (1 + rs))

# --- Strategia Ibrida con Stop Loss ---
class HybridStrategyOptimized(Strategy):
    fast_ma_period = 5
    slow_ma_period = 20
    rsi_period = 14
    
    # Definiamo la nostra soglia di Stop Loss (5%)
    percentuale_stop_loss = 0.05

    def init(self):
        self.sma_fast = self.I(SMA, self.data.Close, self.fast_ma_period)
        self.sma_slow = self.I(SMA, self.data.Close, self.slow_ma_period)
        self.rsi = self.I(RSI, self.data.Close, self.rsi_period)

    def next(self):
        sentiment_positivo = self.rsi[-1] > 50
        sentiment_negativo = self.rsi[-1] < 50
        
        prezzo_attuale = self.data.Close[-1]
        
        if self.sma_fast > self.sma_slow and sentiment_positivo and not self.position:
            # --- MODIFICA CHIAVE ---
            # Quando compriamo, impostiamo uno stop loss al 5% sotto il prezzo di acquisto
            sl_price = prezzo_attuale * (1 - self.percentuale_stop_loss)
            self.buy(sl=sl_price)
            
        elif self.sma_fast < self.sma_slow and sentiment_negativo and self.position:
            self.position.close()

# --- Esecuzione della Validazione (invariata) ---
LISTA_VALIDAZIONE = ['AAPL', 'MSFT']
PERIODO_OUT_OF_SAMPLE_START = '2024-01-01'
PERIODO_OUT_OF_SAMPLE_END = '2024-12-31'

for ticker in LISTA_VALIDAZIONE:
    print(f"\n--- VALIDAZIONE (con Stop Loss) PER {ticker} ---")
    print(f"Periodo di test: da {PERIODO_OUT_OF_SAMPLE_START} a {PERIODO_OUT_OF_SAMPLE_END}\n")

    data = yf.download(ticker, start=PERIODO_OUT_OF_SAMPLE_START, end=PERIODO_OUT_OF_SAMPLE_END, progress=False)
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    
    if data.empty:
        print(f"Nessun dato trovato per {ticker} nel periodo specificato.")
        continue

    bt = Backtest(data, HybridStrategyOptimized, cash=100000, commission=.002)
    stats = bt.run()
    
    print(f"\n--- 📊 Statistiche di Performance per {ticker} (con Stop Loss) ---")
    print(stats)
