import random
from datetime import datetime
from typing import List, Optional

from config import GameConfig
from models import Candle


class PriceEngine:
    def __init__(self):
        self.current_price = GameConfig.INITIAL_PRICE
        self.candles: List[Candle] = []
        self.current_candle_open = self.current_price
        self.current_candle_high = self.current_price
        self.current_candle_low = self.current_price
        self.candle_start_time = datetime.now()
        
    def generate_price(self) -> float:
        change_percent = random.uniform(-GameConfig.PRICE_VOLATILITY, GameConfig.PRICE_VOLATILITY)
        new_price = self.current_price * (1 + change_percent)
        new_price = max(GameConfig.MIN_PRICE, min(GameConfig.MAX_PRICE, new_price))
        
        self.current_price = new_price
        
        if new_price > self.current_candle_high:
            self.current_candle_high = new_price
        if new_price < self.current_candle_low:
            self.current_candle_low = new_price
            
        return new_price
    
    def apply_news_impact(self, is_positive: bool):
        volatility = GameConfig.NEWS_VOLATILITY
        if is_positive:
            change_percent = random.uniform(volatility * 0.5, volatility)
        else:
            change_percent = random.uniform(-volatility, -volatility * 0.5)
            
        new_price = self.current_price * (1 + change_percent)
        new_price = max(GameConfig.MIN_PRICE, min(GameConfig.MAX_PRICE, new_price))
        
        self.current_price = new_price
        
        if new_price > self.current_candle_high:
            self.current_candle_high = new_price
        if new_price < self.current_candle_low:
            self.current_candle_low = new_price
    
    def close_candle(self) -> Optional[Candle]:
        candle = Candle(
            open_price=self.current_candle_open,
            high_price=self.current_candle_high,
            low_price=self.current_candle_low,
            close_price=self.current_price,
            timestamp=self.candle_start_time
        )
        self.candles.append(candle)
        
        if len(self.candles) > GameConfig.MAX_HISTORY_CANDLES:
            self.candles = self.candles[-GameConfig.MAX_HISTORY_CANDLES:]
        
        self.current_candle_open = self.current_price
        self.current_candle_high = self.current_price
        self.current_candle_low = self.current_price
        self.candle_start_time = datetime.now()
        
        return candle
    
    def get_price_change(self) -> tuple:
        if not self.candles:
            return 0.0, 0.0
        last_close = self.candles[-1].close_price
        change = self.current_price - last_close
        change_percent = (change / last_close) * 100 if last_close != 0 else 0.0
        return change, change_percent
