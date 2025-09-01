# motore_previsionale.py

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib # Per salvare il nostro modello

def addestra_e_salva_modello(ticker: str):
    """
    Carica i dati storici, crea le feature, addestra un modello
    e lo salva su file per un uso futuro.
    """
    nome_file_dati = f"dati_combinati_{ticker}.csv"
    print(f"--- 🧠 Inizio Addestramento Modello per {ticker} ---")

    try:
        df = pd.read_csv(nome_file_dati, index_col='Data', parse_dates=True)
    except FileNotFoundError:
        print(f"❌ Errore: File dati '{nome_file_dati}' non trovato. Esegui prima analisi_storica.py.")
        return

    # --- 1. Feature Engineering ---
    # Creiamo le feature (gli "ingredienti" per il modello)
    # Usiamo i dati passati (lag) per prevedere il futuro
    df['Variazione_Prezzo'] = df['Close'].diff()
    df['Variazione_Volume'] = df['Volume'].diff()

    # Aggiungiamo il sentiment di ieri
    df['Sentiment_Lag1'] = df['SentimentScore'].shift(1)

    # Aggiungiamo la variazione di prezzo di ieri
    for i in range(1, 4): # Variazioni degli ultimi 3 giorni
        df[f'Prezzo_Lag{i}'] = df['Variazione_Prezzo'].shift(i)

    # --- 2. Creazione del Target ---
    # La nostra "risposta giusta": 1 se il prezzo di domani sale, 0 se scende
    df['Target'] = (df['Variazione_Prezzo'].shift(-1) > 0).astype(int)

    # Rimuoviamo le righe con dati mancanti (create dai lag)
    df.dropna(inplace=True)

    if df.empty:
        print("❌ Dati insufficienti dopo il feature engineering.")
        return

    # --- 3. Addestramento del Modello ---
    # Definiamo le feature (X) e il target (y)
    features = ['Sentiment_Lag1', 'Prezzo_Lag1', 'Prezzo_Lag2', 'Prezzo_Lag3', 'Variazione_Volume']
    X = df[features]
    y = df['Target']

    # Dividiamo i dati: 80% per imparare, 20% per testare
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

    # Usiamo un modello "Random Forest", potente e versatile
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    print("Addestramento in corso...")
    model.fit(X_train, y_train)
    print("✅ Modello addestrato.")

    # --- 4. Valutazione ---
    previsioni = model.predict(X_test)
    accuratezza = accuracy_score(y_test, previsioni)
    print(f"🎯 Accuratezza del modello sui dati di test: {accuratezza * 100:.2f}%")

    # --- 5. Salvataggio ---
    nome_file_modello = f"modello_previsionale_{ticker}.joblib"
    joblib.dump(model, nome_file_modello)
    print(f"💾 Modello salvato come '{nome_file_modello}'.")

if __name__ == "__main__":
    # Puoi addestrare il modello per più ticker se hai i loro file di dati
    addestra_e_salva_modello("AAPL")
