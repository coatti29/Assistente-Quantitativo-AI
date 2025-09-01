# backtest_engine.py

import queue
import time
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Importiamo tutti i nostri moduli
from data_handler import DataHandler
from portfolio import Portfolio
from execution import SimulatedExecutionHandler
# Importiamo la nuova strategia ibrida
from hybrid_strategy import HybridStrategy 

# --- Configurazione del Backtest ---
symbol_list = ['AAPL']
start_date = '2020-01-01'
end_date = '2023-12-31'
initial_capital = 100000.0

# --- Inizializzazione dei Moduli ---
event_queue = queue.Queue()
bars = DataHandler(event_queue, symbol_list, start_date, end_date)
# Colleghiamo la nostra HybridStrategy
strategy = HybridStrategy(bars, event_queue) 
portfolio = Portfolio(bars, event_queue, start_date, initial_capital)
broker = SimulatedExecutionHandler(event_queue)

print("Architettura inizializzata. Avvio del ciclo di eventi con Strategia Ibrida...")

# --- Ciclo Principale degli Eventi (Event Loop) ---
while True:
    if bars.continue_backtest:
        bars.update_bars()
    else:
        break

    while True:
        try:
            event = event_queue.get(block=False)
        except queue.Empty:
            break
        else:
            if event is not None:
                if event.type == 'MARKET':
                    strategy.calculate_signals(event)
                    portfolio.update_timeindex(event)
                elif event.type == 'SIGNAL':
                    portfolio.update_signal(event)
                elif event.type == 'ORDER':
                    broker.execute_order(event, bars)
                elif event.type == 'FILL':
                    portfolio.update_fill(event)

print("Backtest completato.")

# --- Analisi dei Risultati ---
print("Analisi delle performance...")
equity_curve = portfolio.create_equity_curve_dataframe()

print("\n--- Statistiche Finali ---")
print(f"Capitale Iniziale: ${initial_capital:,.2f}")
if not equity_curve.empty:
    print(f"Capitale Finale: ${equity_curve['total'].iloc[-1]:,.2f}")
    print(f"Rendimento Totale: {((equity_curve['total'].iloc[-1] / initial_capital) - 1) * 100:.2f}%")

    sns.set_style("whitegrid")
    equity_curve['total'].plot(figsize=(12, 8), label='Performance Strategia Ibrida')
    plt.title('Curva di Crescita del Capitale (Equity Curve)')
    plt.xlabel('Data')
    plt.ylabel('Valore Totale del Portafoglio ($)')
    plt.legend()
    plt.show()
else:
    print("Nessun dato per generare il grafico della performance.")
