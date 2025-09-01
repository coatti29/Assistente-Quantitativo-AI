# centro_controllo.py
import PySimpleGUI as sg
from main import analizza_sentiment_ticker

def classifica_punteggio(punteggio):
    """Converte un punteggio numerico in un giudizio."""
    if punteggio > 0.4: return "👍 Molto Positivo"
    if punteggio > 0.1: return "🙂 Positivo"
    if punteggio < -0.4: return "👎 Molto Negativo"
    if punteggio < -0.1: return "🙁 Negativo"
    return "😐 Neutro"

TITOLI_DA_ANALIZZARE = ['AAPL', 'GOOG', 'TSLA', 'MSFT', 'NVDA', 'AMZN', 'SPY']
sg.theme('SystemDefaultForReal')

layout = [
    [sg.Text("Centro di Controllo Sentiment", font=("Helvetica", 20))],
    [sg.Button("🚀 Avvia Analisi", key='-AVVIA-', size=(20, 2))],
    [sg.HSeparator()],
    [sg.Table(
        values=[], headings=['Ticker', 'Punteggio', 'Giudizio'], key='-TABELLA-',
        display_row_numbers=False, auto_size_columns=False, col_widths=[10, 10, 20],
        justification='left', font=("Helvetica", 14), row_height=25
    )],
    [sg.StatusBar("Pronto per l'analisi.", key='-STATUS-', size=(40, 1))]
]

window = sg.Window("Centro Controllo Quant", layout)

while True:
    event, values = window.read()
    if event == sg.WIN_CLOSED:
        break
    if event == '-AVVIA-':
        risultati = []
        for i, ticker in enumerate(TITOLI_DA_ANALIZZARE):
            status_text = f"Analisi in corso: {ticker} ({i+1}/{len(TITOLI_DA_ANALIZZARE)})..."
            window['-STATUS-'].update(status_text)
            window.refresh()

            punteggio = analizza_sentiment_ticker(ticker)
            giudizio = classifica_punteggio(punteggio)
            risultati.append([ticker, f"{punteggio:.2f}", giudizio])

        risultati_ordinati = sorted(risultati, key=lambda x: float(x[1]), reverse=True)
        window['-TABELLA-'].update(values=risultati_ordinati)
        window['-STATUS-'].update("Analisi completata!")

window.close()
