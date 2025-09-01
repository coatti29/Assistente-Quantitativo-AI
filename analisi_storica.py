# analisi_storica.py
import os
import pandas as pd
import yfinance as yf
from datetime import timedelta

def carica_dati_sentiment(cartella_storico: str) -> pd.DataFrame:
    print(f"📚 Caricamento dati di sentiment da '{cartella_storico}'...")
    lista_dati_giornalieri = []
    if not os.path.exists(cartella_storico):
        os.makedirs(cartella_storico)
        print(f"⚠️ Cartella '{cartella_storico}' creata. Nessun dato da caricare.")
        return pd.DataFrame()
    for nome_file in sorted(os.listdir(cartella_storico)):
        if nome_file.endswith(".csv"):
            try:
                percorso_file = os.path.join(cartella_storico, nome_file)
                df_giorno = pd.read_csv(percorso_file)
                data_str = nome_file.split('_')[2].replace('.csv', '')
                sentiment_map = {'positive': 1, 'negative': -1, 'neutral': 0}
                df_giorno['Valore'] = df_giorno['Sentiment'].map(sentiment_map).fillna(0)
                punteggio_aggregato = df_giorno['Valore'].mean()
                lista_dati_giornalieri.append({'Data': pd.to_datetime(data_str), 'SentimentScore': punteggio_aggregato})
            except Exception as e:
                print(f"⚠️ Impossibile processare {nome_file}: {e}")
    if not lista_dati_giornalieri: return pd.DataFrame()
    df_sentiment = pd.DataFrame(lista_dati_giornalieri).set_index('Data').sort_index()
    print(f"✅ Dati di sentiment caricati per {len(df_sentiment)} giorni.")
    return df_sentiment

def scarica_dati_prezzo(ticker: str, start_date, end_date) -> pd.DataFrame:
    print(f"💹 Download dati di mercato per {ticker}...")
    dati_prezzo = yf.download(ticker, start=start_date, end=end_date + timedelta(days=1), group_by='ticker')
    if dati_prezzo.empty: return pd.DataFrame()
    if isinstance(dati_prezzo.columns, pd.MultiIndex):
        dati_prezzo = dati_prezzo[ticker]
    print("✅ Dati di mercato normalizzati.")
    return dati_prezzo[['Close', 'Volume']]

if __name__ == "__main__":
    TICKER = "AAPL"
    CARTELLA = "storico_sentiment"
    df_sentiment = carica_dati_sentiment(CARTELLA)
    if not df_sentiment.empty:
        df_prezzi = scarica_dati_prezzo(TICKER, start_date=df_sentiment.index.min(), end_date=df_sentiment.index.max())
        if not df_prezzi.empty:
            print("🔗 Unione dati...")
            dati_combinati = df_prezzi.join(df_sentiment).dropna()
            nome_file_output = f"dati_combinati_{TICKER}.csv"
            dati_combinati.to_csv(nome_file_output, index_label='Data')
            print(f"✅ File dati '{nome_file_output}' creato con successo.")
        else:
            print("❌ Nessun dato di mercato trovato.")
    else:
        print("❌ Nessun dato di sentiment trovato.")
