# strategy.py
from abc import ABC, abstractmethod

class Strategy(ABC):
    """Classe base per tutte le strategie."""
    @abstractmethod
    def calculate_signals(self, event):
        raise NotImplementedError("La funzione calculate_signals() deve essere implementata")
