# screener.py

import yfinance as yf
import pandas as pd
from main import analizza_sentiment_ticker # Importiamo la nostra funzione AI!
from tqdm import tqdm # Libreria per creare barre di progresso

# --- CONFIGURAZIONE ---
# Espandi questa lista con i titoli che ti interessano
LISTA_TICKER = [
    'AAPL', 'GOOGL', 'MSFT', 'AMZN', 'NVDA', 'TSLA', 'META', 'JPM', 'V', 
    'PFE', 'DIS', 'NFLX', 'SPY', 'QQQ'
]
PERIODO_DATI_STORICI = "3mo" # Scarichiamo 3 mesi di dati per calcolare le medie
PERIODO_VELOCE = 10
PERIODO_LENTO = 20

# --- LOGICA DELLO SCREENER ---

print("1. Download dei dati storici per tutti i titoli...")
# Scarichiamo tutti i dati in un'unica chiamata, molto più efficiente
dati_prezzi = yf.download(LISTA_TICKER, period=PERIODO_DATI_STORICI, group_by='ticker')
print("✅ Dati scaricati.")

candidati_positivi = []

print("\n2. Analisi e screening dei singoli titoli...")
# Usiamo tqdm per creare una barra di progresso visiva
for ticker in tqdm(LISTA_TICKER, desc="Analisi Ticker"):
    # Estraiamo i dati per il singolo ticker
    prezzi_ticker = dati_prezzi[ticker]
    prezzi_ticker.dropna(inplace=True)

    if len(prezzi_ticker) < PERIODO_LENTO:
        continue # Salta il ticker se non ha abbastanza dati storici

    # --- Filtro Tecnico: La nostra strategia a medie mobili ---
    prezzi_ticker['SMA_fast'] = prezzi_ticker['Close'].rolling(window=PERIODO_VELOCE).mean()
    prezzi_ticker['SMA_slow'] = prezzi_ticker['Close'].rolling(window=PERIODO_LENTO).mean()

    # Controlliamo il segnale sull'ultimo giorno disponibile
    ultimo_segnale_tecnico = prezzi_ticker['SMA_fast'].iloc[-1] > prezzi_ticker['SMA_slow'].iloc[-1]

    # Se il segnale tecnico non è positivo, passiamo al prossimo titolo
    if not ultimo_segnale_tecnico:
        continue

    # --- Filtro Sentiment: Se il segnale tecnico è OK, analizziamo le notizie ---
    sentiment_attuale = analizza_sentiment_ticker(ticker)

    # Se anche il sentiment è positivo, abbiamo un candidato!
    if sentiment_attuale > 0:
        candidati_positivi.append({
            'Ticker': ticker,
            'Punteggio Sentiment': sentiment_attuale,
            'Prezzo Chiusura': prezzi_ticker['Close'].iloc[-1]
        })

# --- PRESENTAZIONE DEI RISULTATI ---
print("\n--- ✅ RICERCA COMPLETATA ---")

if not candidati_positivi:
    print("Nessun titolo ha superato i criteri di selezione oggi.")
else:
    # Creiamo un DataFrame pandas per una visualizzazione ordinata
    df_risultati = pd.DataFrame(candidati_positivi)
    
    # Ordiniamo i risultati per il punteggio di sentiment, dal migliore al peggiore
    df_risultati = df_risultati.sort_values(by='Punteggio Sentiment', ascending=False)
    
    print("🏆 Classifica dei titoli con segnale di ACQUISTO (Trend Tecnico + Sentiment Positivo):\n")
    print(df_risultati.to_string(index=False))

print("\n**Disclaimer**: Questa è un'analisi automatizzata e non costituisce un consiglio finanziario.")
