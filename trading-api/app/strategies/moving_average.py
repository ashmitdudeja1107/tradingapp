import pandas as pd
import numpy as np
from typing import List, Dict
from decimal import Decimal

class MovingAverageCrossoverStrategy:
    def __init__(self, short_window: int = 10, long_window: int = 30):
        self.short_window = short_window
        self.long_window = long_window
    
    def calculate_moving_averages(self, data: List[Dict]) -> pd.DataFrame:
        """Calculate short and long term moving averages"""
        df = pd.DataFrame(data)
        df['datetime'] = pd.to_datetime(df['datetime'])
        df = df.sort_values('datetime')
        
        # Convert Decimal to float for calculations
        df['close'] = df['close'].apply(lambda x: float(x) if isinstance(x, Decimal) else x)
        
        # Calculate moving averages
        df['short_ma'] = df['close'].rolling(window=self.short_window).mean()
        df['long_ma'] = df['close'].rolling(window=self.long_window).mean()
        
        return df
    
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate buy/sell signals based on MA crossover"""
        df = df.copy()
        df['signal'] = 0
        
        # Generate signals: 1 for buy, -1 for sell
        df['signal'][self.short_window:] = np.where(
            df['short_ma'][self.short_window:] > df['long_ma'][self.short_window:], 1, -1
        )
        
        # Detect crossover points
        df['position'] = df['signal'].diff()
        
        return df
    
    def calculate_performance(self, data: List[Dict]) -> Dict:
        """Calculate strategy performance metrics"""
        df = self.calculate_moving_averages(data)
        df = self.generate_signals(df)
        
        # Get buy and sell signals
        buy_signals = df[df['position'] == 2].copy()
        sell_signals = df[df['position'] == -2].copy()
        
        signals = []
        trades = []
        
        # Record buy signals
        for idx, row in buy_signals.iterrows():
            signals.append({
                'datetime': str(row['datetime']),
                'type': 'BUY',
                'price': float(row['close']),
                'short_ma': float(row['short_ma']),
                'long_ma': float(row['long_ma'])
            })
        
        # Record sell signals
        for idx, row in sell_signals.iterrows():
            signals.append({
                'datetime': str(row['datetime']),
                'type': 'SELL',
                'price': float(row['close']),
                'short_ma': float(row['short_ma']),
                'long_ma': float(row['long_ma'])
            })
        
        # Sort signals by datetime
        signals.sort(key=lambda x: x['datetime'])
        
        # Calculate returns for completed trades
        buy_price = None
        for signal in signals:
            if signal['type'] == 'BUY':
                buy_price = signal['price']
            elif signal['type'] == 'SELL' and buy_price is not None:
                sell_price = signal['price']
                return_pct = ((sell_price - buy_price) / buy_price) * 100
                trades.append({
                    'buy_price': buy_price,
                    'sell_price': sell_price,
                    'return': return_pct
                })
                buy_price = None
        
        # Calculate performance metrics
        total_trades = len(trades)
        winning_trades = len([t for t in trades if t['return'] > 0])
        losing_trades = len([t for t in trades if t['return'] < 0])
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        total_return = sum([t['return'] for t in trades])
        
        return {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': round(win_rate, 2),
            'total_return': round(total_return, 2),
            'signals': signals
        }