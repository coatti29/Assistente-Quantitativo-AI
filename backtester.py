# backtester.py

import pandas as pd
import numpy as np

def esegui_backtest(ticker: str, capitale_iniziale: float = 10000.0):
    """
    Esegue una simulazione basata sull'incrocio di medie mobili filtrate dal sentiment.
    """
    nome_file_input = f"dati_combinati_{ticker}.csv"
    try:
        df = pd.read_csv(nome_file_input, index_col='Data', parse_dates=True)
    except FileNotFoundError:
        print(f"❌ Errore: File '{nome_file_input}' non trovato. Esegui prima analisi_storica.py.")
        return
        
    if len(df) < 21:
        print("⚠️ Dati insufficienti per calcolare le medie mobili e fare un backtest.")
        return

    # --- Calcolo Indicatori Tecnici ---
    PERIODO_VELOCE = 10
    PERIODO_LENTO = 20
    df['SMA_fast'] = df['Close'].rolling(window=PERIODO_VELOCE).mean()
    df['SMA_slow'] = df['Close'].rolling(window=PERIODO_LENTO).mean()
    df.dropna(inplace=True)

    # --- Definizione Segnali ---
    condizione_buy = (df['SMA_fast'].shift(1) > df['SMA_slow'].shift(1)) & (df['SentimentScore'].shift(1) > 0)
    condizione_sell = (df['SMA_fast'].shift(1) < df['SMA_slow'].shift(1)) & (df['SentimentScore'].shift(1) < 0)

    # --- Simulazione ---
    capitale = capitale_iniziale
    posizione_aperta = False
    prezzo_acquisto = 0
    operazioni_eseguite = 0

    print(f"\n--- 🚀 Inizio Backtest: Strategia Ibrida (Medie Mobili + Sentiment) per {ticker} ---")
    for i in range(len(df)):
        if not posizione_aperta and condizione_buy.iloc[i]:
            posizione_aperta = True
            prezzo_acquisto = df['Close'].iloc[i]
            print(f"{df.index[i].date()}: BUY @ ${prezzo_acquisto:.2f}")
            operazioni_eseguite += 1
        elif posizione_aperta and condizione_sell.iloc[i]:
            posizione_aperta = False
            prezzo_corrente = df['Close'].iloc[i]
            profitto = prezzo_corrente - prezzo_acquisto
            capitale += profitto
            print(f"{df.index[i].date()}: SELL @ ${prezzo_corrente:.2f} (Profitto: ${profitto:.2f})")

    if posizione_aperta:
        prezzo_corrente = df['Close'][-1]
        profitto = prezzo_corrente - prezzo_acquisto
        capitale += profitto
        print(f"{df.index[-1].date()}: CLOSE @ ${prezzo_corrente:.2f} (Profitto: ${profitto:.2f})")

    if operazioni_eseguite == 0:
        print("Nessuna operazione eseguita secondo i criteri della strategia.")

    # --- Risultati Finali ---
    profitto_totale = capitale - capitale_iniziale
    print("\n--- 📊 Riepilogo ---")
    print(f"Capitale Finale: ${capitale:,.2f} | Profitto/Perdita: ${profitto_totale:,.2f}")
    
    prezzo_iniziale_bh = df['Close'][0]
    prezzo_finale_bh = df['Close'][-1]
    rendimento_bh = ((prezzo_finale_bh / prezzo_iniziale_bh) - 1) * 100
    print(f"Rendimento Buy & Hold: {rendimento_bh:.2f}%")

if __name__ == "__main__":
    esegui_backtest("AAPL")
