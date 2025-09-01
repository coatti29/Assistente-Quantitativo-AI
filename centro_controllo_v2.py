# centro_controllo_v2.py (Versione 4.0 - Interattiva con Grafici)
import PySimpleGUI as sg
import pandas as pd
import yfinance as yf
import joblib
from main import analizza_sentiment_ticker
from analizzatore_grafico import analizza_e_visualizza_ticker # Importiamo la nostra funzione grafica

# --- CONFIGURAZIONE ---
TITOLI_DA_ANALIZZARE = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'NVDA', 'TSLA', 'SPY']
TICKER_CON_MODELLO = "AAPL" 

# Colori per la barra di sentiment
COLORE_POSITIVO = ('green', '#d3d3d3')  # (colore barra, colore sfondo)
COLORE_NEGATIVO = ('red', '#d3d3d3')
COLORE_NEUTRO = ('#f5a742', '#d3d3d3') # Arancione per neutro

# --- FUNZIONI DI SUPPORTO ---
def classifica_punteggio(punteggio):
    if punteggio > 0.4: return "👍 Molto Positivo"
    if punteggio > 0.1: return "🙂 Positivo"
    if punteggio < -0.4: return "👎 Molto Negativo"
    if punteggio < -0.1: return "🙁 Negativo"
    return "😐 Neutro"

def ottieni_previsione(ticker):
    try:
        model = joblib.load(f"modello_previsionale_{ticker}.joblib")
        dati_freschi = yf.download(ticker, period="10d", progress=False)
        dati_freschi['Variazione_Prezzo'] = dati_freschi['Close'].diff()
        dati_freschi['Variazione_Volume'] = dati_freschi['Volume'].diff()
        dati_freschi['Sentiment_Lag1'] = 0 # Placeholder, per ottenere il sentiment di oggi
        for i in range(1, 4):
            dati_freschi[f'Prezzo_Lag{i}'] = dati_freschi['Variazione_Prezzo'].shift(i)
        
        ultimo_dato = dati_freschi.dropna().tail(1)
        
        features = ['Sentiment_Lag1', 'Prezzo_Lag1', 'Prezzo_Lag2', 'Prezzo_Lag3', 'Variazione_Volume']
        if not ultimo_dato.empty:
            previsione = model.predict(ultimo_dato[features])[0]
            return "🔼 Rialzo Atteso" if previsione == 1 else "🔽 Ribasso Atteso"
        else:
            return "Dati Insuff."
        
    except FileNotFoundError:
        return "Modello N/A" # Modello non trovato
    except Exception as e:
        # print(f"Errore nella previsione per {ticker}: {e}") # Debugging
        return "Errore Prev."

# --- LAYOUT DELL'INTERFACCIA ---
sg.theme('SystemDefaultForReal')

# Modifichiamo la creazione delle righe per includere un pulsante "Dettagli"
layout_titoli = []
for ticker in TITOLI_DA_ANALIZZARE:
    layout_titoli.append([
        sg.Text(f"{ticker: <6}", font=("Helvetica", 16, "bold"), size=(6, 1)),
        sg.ProgressBar(100, orientation='h', size=(20, 20), key=f'-PROG-{ticker}-', bar_color=COLORE_NEUTRO),
        sg.Text("In attesa...", size=(15, 1), key=f'-JUDG-{ticker}-'),
        sg.Text("N/A", font=("Helvetica", 12, "bold"), size=(15, 1), key=f'-PREV-{ticker}-'),
        sg.Button("Dettagli 📈", key=f'-DETTAGLI-{ticker}-', size=(10, 1), font=("Helvetica", 10), disabled=True) # Pulsante dettagli
    ])

layout = [
    [sg.Text("Assistente Virtuale Quant", font=("Helvetica", 24, "bold"))],
    [sg.Button("🚀 Avvia Analisi e Previsioni", key='-AVVIA-', font=("Helvetica", 14))],
    [sg.HSeparator()],
    [
        sg.Text("Ticker", font=("Helvetica", 10, "bold"), size=(6,1)), 
        sg.Text("Sentiment", font=("Helvetica", 10, "bold"), size=(17,1), pad=((0,0),(0,0))), 
        sg.Text("Giudizio", font=("Helvetica", 10, "bold"), size=(14,1), pad=((10,0),(0,0))), 
        sg.Text("Previsione Domani", font=("Helvetica", 10, "bold"), size=(15,1), pad=((0,0),(0,0))),
        sg.Text(" ", size=(10,1)) # Spazio per l'intestazione del pulsante
    ],
    [sg.Column(layout_titoli)],
    [sg.HSeparator()],
    [sg.StatusBar("Pronto.", key='-STATUS-')]
]

window = sg.Window("Assistente Quant v4.0", layout)

# --- LOGICA DEL PROGRAMMA ---
while True:
    event, values = window.read()
    if event == sg.WIN_CLOSED:
        break
    if event == '-AVVIA-':
        window['-AVVIA-'].update(disabled=True)
        # Disabilita tutti i pulsanti Dettagli all'inizio dell'analisi
        for ticker in TITOLI_DA_ANALIZZARE:
            window[f'-DETTAGLI-{ticker}-'].update(disabled=True)

        for i, ticker in enumerate(TITOLI_DA_ANALIZZARE):
            window['-STATUS-'].update(f"Analisi: {ticker} ({i+1}/{len(TITOLI_DA_ANALIZZARE)})...")
            
            punteggio = analizza_sentiment_ticker(ticker)
            valore_barra = (punteggio + 1) * 50
            colore_barra = ('green', '#d3d3d3') if punteggio > 0.1 else (('red', '#d3d3d3') if punteggio < -0.1 else ('#f5a742', '#d3d3d3'))
            
            window[f'-PROG-{ticker}-'].update(current_count=valore_barra, bar_color=colore_barra)
            window[f'-JUDG-{ticker}-'].update(classifica_punteggio(punteggio))

            if ticker == TICKER_CON_MODELLO:
                previsione_testo = ottieni_previsione(ticker)
                window[f'-PREV-{ticker}-'].update(previsione_testo)
            
            # Abilita il pulsante Dettagli per il ticker appena analizzato
            window[f'-DETTAGLI-{ticker}-'].update(disabled=False)

        window['-STATUS-'].update("Analisi completata!")
        window['-AVVIA-'].update(disabled=False)
    
    # Gestione dei clic sui pulsanti "Dettagli"
    if event and event.startswith('-DETTAGLI-'):
        ticker_cliccato = event.split('-')[-2] # Estrai il ticker dal key
        window['-STATUS-'].update(f"Caricamento dettagli per {ticker_cliccato}...")
        analizza_e_visualizza_ticker(ticker_cliccato) # Chiama la funzione di analisi grafica
        window['-STATUS-'].update("Dettagli caricati.")

window.close()
