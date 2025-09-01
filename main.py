# main.py (Versione 3.0 con funzione per estrarre le notizie)
import requests
from bs4 import BeautifulSoup
from transformers import pipeline
import numpy as np
import os

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

def initialize_pipeline():
    try:
        print("🤖 Inizializzazione del modello AI...")
        pipeline_model = pipeline("sentiment-analysis", model="ProsusAI/finbert")
        print("✅ Modello AI pronto.")
        return pipeline_model
    except Exception as e:
        print(f"❌ Errore critico: impossibile caricare il modello AI. {e}")
        return None

SENTIMENT_PIPELINE = initialize_pipeline()

def ottieni_notizie_ticker(ticker: str) -> list:
    """Funzione dedicata a scaricare e restituire solo i titoli delle notizie."""
    try:
        url = f"https://finviz.com/quote.ashx?t={ticker}"
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        news_table = soup.find(id='news-table')
        if not news_table: return []
        
        headlines = [row.a.get_text() for row in news_table.findAll('tr') if row.a]
        return headlines
    except Exception as e:
        print(f"Errore durante lo scraping per {ticker}: {e}")
        return []

def analizza_sentiment_ticker(ticker: str) -> float:
    """Analizza un ticker e restituisce il punteggio di sentiment aggregato."""
    if SENTIMENT_PIPELINE is None: return 0.0
    
    headlines = ottieni_notizie_ticker(ticker)
    if not headlines: return 0.0
        
    risultati = SENTIMENT_PIPELINE(headlines)
    sentiment_map = {'positive': 1.0, 'negative': -1.0, 'neutral': 0.0}
    punteggi = [sentiment_map.get(res['label'], 0.0) for res in risultati]
    
    return np.mean(punteggi) if punteggi else 0.0
