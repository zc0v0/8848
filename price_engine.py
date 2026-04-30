import random
from datetime import datetime
from typing import List, Optional, Dict

from config import GameConfig, STOCKS
from models import Candle


class SingleStockEngine:
    def __init__(self, stock_code: str, init_price: float, volatility: float):
        self.stock_code = stock_code
        self.current_price = init_price
        self.init_price = init_price
        self.volatility = volatility
        self.price_history: List[float] = [init_price]
        self.candles: List[Candle] = []
        self.current_candle_open = self.current_price
        self.current_candle_high = self.current_price
        self.current_candle_low = self.current_price
        self.candle_start_time = datetime.now()
        
    def generate_price(self) -> float:
        change_percent = random.uniform(-self.volatility, self.volatility)
        new_price = self.current_price * (1 + change_percent)
        new_price = max(GameConfig.MIN_PRICE, min(GameConfig.MAX_PRICE, new_price))
        
        self.current_price = new_price
        self.price_history.append(new_price)
        
        if len(self.price_history) > GameConfig.MAX_HISTORY_PRICES:
            self.price_history = self.price_history[-GameConfig.MAX_HISTORY_PRICES:]
        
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
        self.price_history.append(new_price)
        
        if len(self.price_history) > GameConfig.MAX_HISTORY_PRICES:
            self.price_history = self.price_history[-GameConfig.MAX_HISTORY_PRICES:]
        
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
        if len(self.price_history) < 2:
            return 0.0, 0.0
        last_price = self.price_history[-2] if len(self.price_history) >= 2 else self.init_price
        change = self.current_price - last_price
        change_percent = (change / last_price) * 100 if last_price != 0 else 0.0
        return change, change_percent
    
    def get_total_change(self) -> tuple:
        change = self.current_price - self.init_price
        change_percent = (change / self.init_price) * 100 if self.init_price != 0 else 0.0
        return change, change_percent


class PriceEngineManager:
    def __init__(self):
        self.engines: Dict[str, SingleStockEngine] = {}
        self.price_update_count = 0
        
        for code, info in STOCKS.items():
            self.engines[code] = SingleStockEngine(
                stock_code=code,
                init_price=info["init_price"],
                volatility=info["volatility"]
            )
    
    def get_all_codes(self) -> List[str]:
        return list(self.engines.keys())
    
    def get_engine(self, code: str) -> Optional[SingleStockEngine]:
        return self.engines.get(code)
    
    def get_current_price(self, code: str) -> float:
        engine = self.get_engine(code)
        return engine.current_price if engine else 0.0
    
    def get_all_prices(self) -> Dict[str, float]:
        return {code: engine.current_price for code, engine in self.engines.items()}
    
    def generate_all_prices(self) -> Dict[str, float]:
        self.price_update_count += 1
        for engine in self.engines.values():
            engine.generate_price()
        return self.get_all_prices()
    
    def close_all_candles(self):
        for engine in self.engines.values():
            engine.close_candle()
    
    def apply_news_to_stock(self, code: str, is_positive: bool):
        engine = self.get_engine(code)
        if engine:
            engine.apply_news_impact(is_positive)
    
    def apply_news_to_sector(self, sector: str, is_positive: bool):
        for code, info in STOCKS.items():
            if info.get("sector") == sector:
                self.apply_news_to_stock(code, is_positive)
    
    def apply_news_to_all(self, is_positive: bool):
        for engine in self.engines.values():
            engine.apply_news_impact(is_positive)
