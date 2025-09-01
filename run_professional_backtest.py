# run_professional_backtest.py (Versione 6.0 - Sincronizzazione Dati Multi-Asset)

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

# --- Strategia di Asset Allocation Dinamica (con Sincronizzazione) ---
class DynamicAssetAllocator(Strategy):
    fast_ma_period = 10
    slow_ma_period = 30
    rsi_period = 14
    market_regime_period = 200
    
    spy_data = None
    ticker_name = None

    def init(self):
        # Indicatori per l'asset corrente (es. AAPL, MSFT)
        self.sma_fast = self.I(SMA, self.data.Close, self.fast_ma_period)
        self.sma_slow = self.I(SMA, self.data.Close, self.slow_ma_period)
        self.rsi = self.I(RSI, self.data.Close, self.rsi_period)
        
        # --- CORREZIONE CHIAVE: Sincronizziamo i dati di SPY ---
        # Allineiamo l'indice di SPY con quello dell'asset corrente.
        # Per i giorni mancanti (es. weekend per crypto), usiamo l'ultimo valore valido (forward-fill).
        aligned_spy_close = self.spy_data.Close.reindex(self.data.index, method='ffill')
        
        # Calcoliamo l'indicatore di regime sui dati sincronizzati
        self.market_sma = self.I(SMA, aligned_spy_close, self.market_regime_period, overlay=False)

    def next(self):
        # Determina il regime di mercato
        # Usiamo .iloc[-1] per evitare warning futuri
        is_risk_on = self.data.Close[-1] > self.market_sma[-1]
        
        is_risky_asset = self.ticker_name not in ['GLD']
        is_defensive_asset = self.ticker_name == 'GLD'

        if is_risk_on:
            if is_defensive_asset and self.position.is_long:
                self.position.close()
            
            if is_risky_asset:
                sentiment_positivo = self.rsi[-1] > 50
                if self.sma_fast > self.sma_slow and sentiment_positivo and not self.position:
                    self.buy()
        else: # Regime Risk-Off
            if is_risky_asset and self.position.is_long:
                self.position.close()
            
            if is_defensive_asset and not self.position:
                self.buy()

# --- Esecuzione del Ciclo di Backtest ---
ASSET_UNIVERSE = ['AAPL', 'MSFT', 'TSLA', 'GLD', 'BTC-USD']
START_DATE = '2020-01-01'
END_DATE = '2023-12-31'

print("Recupero dati per il barometro di mercato (SPY)...")
spy_data = yf.download('SPY', start=START_DATE, end=END_DATE)
if isinstance(spy_data.columns, pd.MultiIndex):
    spy_data.columns = spy_data.columns.get_level_values(0)
print("✅ Dati SPY recuperati.")

for ticker in ASSET_UNIVERSE:
    print(f"\n--- INIZIO BACKTEST PER {ticker} ---")
    
    data = yf.download(ticker, start=START_DATE, end=END_DATE)
    if data.empty:
        print(f"Dati non disponibili per {ticker}. Salto.")
        continue

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    
    bt = Backtest(data, DynamicAssetAllocator, cash=100000, commission=.002)

    stats = bt.run(spy_data=spy_data, ticker_name=ticker)
    
    print(f"\n--- 📊 Statistiche di Performance per {ticker} ---")
    print(stats)
