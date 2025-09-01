# analizzatore_grafico.py (Versione 2.0 - Funzione Chiamabile)

import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from main import ottieni_notizie_ticker # Importiamo la funzione da main.py

def analizza_e_visualizza_ticker(ticker: str):
    """
    Scarica i dati di un ticker, mostra il grafico con le medie mobili
    e stampa le ultime notizie.
    """
    print(f"\n--- 🔍 Analisi Approfondita per {ticker} ---")

    # --- 1. Analisi Grafica ---
    print("\nRecupero dati di mercato e calcolo indicatori...")
    dati = yf.download(ticker, period="6mo", progress=False) # Scarichiamo 6 mesi di dati
    
    if dati.empty:
        print(f"❌ Impossibile scaricare i dati per {ticker}.")
        return

    # Calcolo medie mobili
    PERIODO_VELOCE = 10
    PERIODO_LENTO = 20
    dati['SMA_fast'] = dati['Close'].rolling(window=PERIODO_VELOCE).mean()
    dati['SMA_slow'] = dati['Close'].rolling(window=PERIODO_LENTO).mean()

    # Creazione del grafico
    sns.set_style("whitegrid")
    plt.figure(figsize=(15, 8))
    
    plt.plot(dati.index, dati['Close'], label='Prezzo di Chiusura', color='royalblue', linewidth=2)
    plt.plot(dati.index, dati['SMA_fast'], label=f'Media Mobile Veloce ({PERIODO_VELOCE} gg)', color='darkorange', linestyle='--')
    plt.plot(dati.index, dati['SMA_slow'], label=f'Media Mobile Lenta ({PERIODO_LENTO} gg)', color='crimson', linestyle='--')
    
    plt.title(f'Analisi Tecnica per {ticker}', fontsize=18)
    plt.xlabel('Data')
    plt.ylabel('Prezzo ($)')
    plt.legend()
    plt.grid(True)
    print("✅ Grafico generato.")
    
    # --- 2. Analisi Qualitativa (Notizie) ---
    print("\nRecupero delle ultime notizie in tempo reale...")
    notizie = ottieni_notizie_ticker(ticker)
    
    if not notizie:
        print("Nessuna notizia trovata.")
    else:
        print("\n--- 📰 Ultime Notizie ---")
        for i, titolo in enumerate(notizie, 1):
            print(f"{i}. {titolo}")

    # Mostra il grafico alla fine
    plt.show() # Questa riga è rimasta, ma la chiamiamo solo quando vogliamo mostrare il grafico

# Non c'è più il blocco if __name__ == "__main__": per l'esecuzione diretta
# Questo script è ora pensato per essere "importato" e le sue funzioni chiamate
