# portfolio.py
import pandas as pd
from event import OrderEvent

class Portfolio:
    def __init__(self, bars, event_queue, start_date, initial_capital=100000.0):
        self.bars = bars
        self.event_queue = event_queue
        self.start_date = start_date
        self.initial_capital = initial_capital
        self.all_positions = self.construct_all_positions()
        self.current_positions = {symbol: 0 for symbol in self.bars.symbol_list}
        self.all_holdings = self.construct_all_holdings()
        self.current_holdings = self.construct_current_holdings()

    def construct_all_positions(self):
        # Costruisce il dizionario delle posizioni nel tempo
        d = {symbol: 0 for symbol in self.bars.symbol_list}
        d['datetime'] = self.start_date
        return [d]

    def construct_all_holdings(self):
        # Costruisce il dizionario del valore del portafoglio nel tempo
        d = {symbol: 0.0 for symbol in self.bars.symbol_list}
        d['datetime'] = self.start_date
        d['cash'] = self.initial_capital
        d['commission'] = 0.0
        d['total'] = self.initial_capital
        return [d]

    def construct_current_holdings(self):
        d = {symbol: 0.0 for symbol in self.bars.symbol_list}
        d['cash'] = self.initial_capital
        d['commission'] = 0.0
        d['total'] = self.initial_capital
        return d
        
    def update_timeindex(self, event):
        # Aggiorna il valore totale del portafoglio
        latest_datetime = self.bars.latest_symbol_data[self.bars.symbol_list[0]].name
        
        dp = {'datetime': latest_datetime}
        for symbol in self.bars.symbol_list:
            dp[symbol] = self.current_positions[symbol]
        self.all_positions.append(dp)

        dh = {'datetime': latest_datetime, 'cash': self.current_holdings['cash'], 'commission': 0.0}
        market_value = 0.0
        for symbol in self.bars.symbol_list:
            bar = self.bars.get_latest_bar(symbol)
            if bar is not None:
                market_value += self.current_positions[symbol] * bar['Close']
        
        dh['total'] = self.current_holdings['cash'] + market_value
        self.all_holdings.append(dh)

    def update_positions_from_fill(self, fill):
        fill_dir = 1 if fill.direction == 'BUY' else -1
        self.current_positions[fill.symbol] += fill_dir * fill.quantity

    def update_holdings_from_fill(self, fill):
        fill_dir = 1 if fill.direction == 'BUY' else -1
        fill_cost = fill.fill_cost
        cost = fill_dir * fill_cost * fill.quantity
        self.current_holdings['cash'] -= (cost + fill.commission)
        self.current_holdings['commission'] += fill.commission


    def generate_naive_order(self, signal):
        # Semplice logica per generare un ordine: investe il 10% del capitale
        symbol = signal.symbol
        direction = signal.signal_type
        
        # --- CORREZIONE APPLICATA QUI ---
        # 1. Chiediamo i dati del prezzo una sola volta
        latest_bar = self.bars.get_latest_bar(symbol)

        # 2. CONTROLLO DI SICUREZZA: Procediamo solo se i dati del prezzo esistono
        if latest_bar is not None:
            market_value = self.all_holdings[-1]['total']
            
            # Evitiamo divisione per zero se il prezzo fosse 0
            if latest_bar['Close'] > 0:
                size = int(market_value * 0.1 / latest_bar['Close'])
            else:
                size = 0

            if size > 0:
                order = None
                if direction == 'LONG' and self.current_positions[symbol] == 0:
                    order = OrderEvent(symbol, 'MKT', size, 'BUY')
                if direction == 'SHORT' and self.current_positions[symbol] > 0:
                    order = OrderEvent(symbol, 'MKT', self.current_positions[symbol], 'SELL')
                
                if order is not None:
                    self.event_queue.put(order)

    def update_signal(self, event):
        if event.type == 'SIGNAL':
            self.generate_naive_order(event)

    def update_fill(self, event):
        if event.type == 'FILL':
            self.update_positions_from_fill(event)
            self.update_holdings_from_fill(event)

    def create_equity_curve_dataframe(self):
        curve = pd.DataFrame(self.all_holdings)
        curve.set_index('datetime', inplace=True)
        curve['returns'] = curve['total'].pct_change()
        curve['equity_curve'] = (1.0 + curve['returns']).cumprod()
        return curve
