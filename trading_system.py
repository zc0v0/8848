from datetime import datetime
from typing import Optional, List

from config import GameConfig
from models import Account, OrderType, Trade


class TradingSystem:
    def __init__(self, account: Account):
        self.account = account
        
    def can_buy(self, stock_code: str, price: float, quantity: int) -> tuple:
        if quantity <= 0:
            return False, "买入数量必须大于0"
        
        position = self.account.get_position(stock_code)
        if position.is_short and position.quantity != 0:
            return False, "请先平掉空单再买入"
        
        total_cost = price * quantity
        fee = total_cost * GameConfig.TRANSACTION_FEE_RATE
        total_amount = total_cost + fee
        
        if self.account.cash < total_amount:
            return False, f"资金不足！需要 {total_amount:.2f} 元，当前可用 {self.account.cash:.2f} 元"
        
        return True, ""
    
    def buy(self, stock_code: str, price: float, quantity: int) -> Optional[Trade]:
        can, message = self.can_buy(stock_code, price, quantity)
        if not can:
            return None
        
        total_cost = price * quantity
        fee = total_cost * GameConfig.TRANSACTION_FEE_RATE
        total_amount = total_cost + fee
        
        self.account.cash -= total_amount
        
        position = self.account.get_position(stock_code)
        position.update_position(quantity, price, is_buy=True)
        
        trade = Trade(
            stock_code=stock_code,
            order_type=OrderType.BUY,
            quantity=quantity,
            price=price,
            fee=fee,
            timestamp=datetime.now()
        )
        self.account.history.append(trade)
        
        return trade
    
    def can_sell(self, stock_code: str, quantity: int) -> tuple:
        if quantity <= 0:
            return False, "卖出数量必须大于0"
        
        position = self.account.get_position(stock_code)
        if position.quantity <= 0 or position.is_short:
            return False, "没有可用的持仓可以卖出"
        
        if quantity > position.quantity:
            return False, f"持仓不足！当前持仓 {position.quantity} 股，无法卖出 {quantity} 股"
        
        return True, ""
    
    def sell(self, stock_code: str, price: float, quantity: int) -> Optional[Trade]:
        can, message = self.can_sell(stock_code, quantity)
        if not can:
            return None
        
        total_revenue = price * quantity
        fee = total_revenue * GameConfig.TRANSACTION_FEE_RATE
        net_amount = total_revenue - fee
        
        self.account.cash += net_amount
        
        position = self.account.get_position(stock_code)
        position.update_position(quantity, price, is_buy=False)
        
        trade = Trade(
            stock_code=stock_code,
            order_type=OrderType.SELL,
            quantity=quantity,
            price=price,
            fee=fee,
            timestamp=datetime.now()
        )
        self.account.history.append(trade)
        
        return trade
    
    def can_short(self, stock_code: str, price: float, quantity: int) -> tuple:
        if quantity <= 0:
            return False, "做空数量必须大于0"
        
        position = self.account.get_position(stock_code)
        if position.quantity > 0 and not position.is_short:
            return False, "请先平掉多单再做空"
        
        margin = price * quantity * 0.5
        fee = price * quantity * GameConfig.TRANSACTION_FEE_RATE
        total_amount = margin + fee
        
        if self.account.cash < total_amount:
            return False, f"保证金不足！需要 {total_amount:.2f} 元，当前可用 {self.account.cash:.2f} 元"
        
        return True, ""
    
    def short(self, stock_code: str, price: float, quantity: int) -> Optional[Trade]:
        can, message = self.can_short(stock_code, price, quantity)
        if not can:
            return None
        
        total_value = price * quantity
        fee = total_value * GameConfig.TRANSACTION_FEE_RATE
        
        self.account.cash -= fee
        
        position = self.account.get_position(stock_code)
        position.update_position(quantity, price, is_buy=False)
        
        trade = Trade(
            stock_code=stock_code,
            order_type=OrderType.SHORT,
            quantity=quantity,
            price=price,
            fee=fee,
            timestamp=datetime.now()
        )
        self.account.history.append(trade)
        
        return trade
    
    def can_cover(self, stock_code: str, quantity: int) -> tuple:
        if quantity <= 0:
            return False, "平仓数量必须大于0"
        
        position = self.account.get_position(stock_code)
        if position.quantity >= 0 or not position.is_short:
            return False, "没有空单可以平仓"
        
        if quantity > abs(position.quantity):
            return False, f"空单不足！当前空单 {abs(position.quantity)} 股，无法平掉 {quantity} 股"
        
        return True, ""
    
    def cover(self, stock_code: str, price: float, quantity: int) -> Optional[Trade]:
        can, message = self.can_cover(stock_code, quantity)
        if not can:
            return None
        
        total_value = price * quantity
        fee = total_value * GameConfig.TRANSACTION_FEE_RATE
        
        self.account.cash -= (total_value + fee)
        
        position = self.account.get_position(stock_code)
        position.update_position(quantity, price, is_buy=True)
        
        trade = Trade(
            stock_code=stock_code,
            order_type=OrderType.COVER,
            quantity=quantity,
            price=price,
            fee=fee,
            timestamp=datetime.now()
        )
        self.account.history.append(trade)
        
        return trade
    
    def force_liquidation_all(self, current_prices: dict) -> List[Trade]:
        trades = []
        for stock_code, position in list(self.account.positions.items()):
            if position.quantity == 0:
                continue
            
            price = current_prices.get(stock_code, 0)
            if price <= 0:
                continue
                
            if position.is_short:
                quantity = abs(position.quantity)
                trade = self.cover(stock_code, price, quantity)
                if trade:
                    trades.append(trade)
            else:
                quantity = position.quantity
                trade = self.sell(stock_code, price, quantity)
                if trade:
                    trades.append(trade)
        return trades
