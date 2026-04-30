from datetime import datetime
from typing import Optional

from config import GameConfig
from models import Account, OrderType, Trade


class TradingSystem:
    def __init__(self, account: Account):
        self.account = account
        
    def can_buy(self, price: float, quantity: int) -> tuple:
        if quantity <= 0:
            return False, "买入数量必须大于0"
        
        total_cost = price * quantity
        fee = total_cost * GameConfig.TRANSACTION_FEE_RATE
        total_amount = total_cost + fee
        
        if self.account.cash < total_amount:
            return False, f"资金不足！需要 {total_amount:.2f} 元，当前可用 {self.account.cash:.2f} 元"
        
        if self.account.position.is_short and self.account.position.quantity != 0:
            return False, "请先平掉空单再买入"
        
        return True, ""
    
    def buy(self, price: float, quantity: int) -> Optional[Trade]:
        can, message = self.can_buy(price, quantity)
        if not can:
            return None
        
        total_cost = price * quantity
        fee = total_cost * GameConfig.TRANSACTION_FEE_RATE
        total_amount = total_cost + fee
        
        self.account.cash -= total_amount
        self.account.position.update_position(quantity, price, is_buy=True)
        
        trade = Trade(
            order_type=OrderType.BUY,
            quantity=quantity,
            price=price,
            fee=fee,
            timestamp=datetime.now()
        )
        self.account.history.append(trade)
        
        return trade
    
    def can_sell(self, quantity: int) -> tuple:
        if quantity <= 0:
            return False, "卖出数量必须大于0"
        
        if self.account.position.quantity <= 0 or self.account.position.is_short:
            return False, "没有可用的持仓可以卖出"
        
        if quantity > self.account.position.quantity:
            return False, f"持仓不足！当前持仓 {self.account.position.quantity} 股，无法卖出 {quantity} 股"
        
        return True, ""
    
    def sell(self, price: float, quantity: int) -> Optional[Trade]:
        can, message = self.can_sell(quantity)
        if not can:
            return None
        
        total_revenue = price * quantity
        fee = total_revenue * GameConfig.TRANSACTION_FEE_RATE
        net_amount = total_revenue - fee
        
        self.account.cash += net_amount
        self.account.position.update_position(quantity, price, is_buy=False)
        
        trade = Trade(
            order_type=OrderType.SELL,
            quantity=quantity,
            price=price,
            fee=fee,
            timestamp=datetime.now()
        )
        self.account.history.append(trade)
        
        return trade
    
    def can_short(self, price: float, quantity: int) -> tuple:
        if quantity <= 0:
            return False, "做空数量必须大于0"
        
        margin = price * quantity * 0.5
        fee = price * quantity * GameConfig.TRANSACTION_FEE_RATE
        total_amount = margin + fee
        
        if self.account.cash < total_amount:
            return False, f"保证金不足！需要 {total_amount:.2f} 元，当前可用 {self.account.cash:.2f} 元"
        
        if self.account.position.quantity > 0 and not self.account.position.is_short:
            return False, "请先平掉多单再做空"
        
        return True, ""
    
    def short(self, price: float, quantity: int) -> Optional[Trade]:
        can, message = self.can_short(price, quantity)
        if not can:
            return None
        
        total_value = price * quantity
        fee = total_value * GameConfig.TRANSACTION_FEE_RATE
        
        self.account.cash -= fee
        self.account.position.update_position(quantity, price, is_buy=False)
        
        trade = Trade(
            order_type=OrderType.SHORT,
            quantity=quantity,
            price=price,
            fee=fee,
            timestamp=datetime.now()
        )
        self.account.history.append(trade)
        
        return trade
    
    def can_cover(self, quantity: int) -> tuple:
        if quantity <= 0:
            return False, "平仓数量必须大于0"
        
        if self.account.position.quantity >= 0 or not self.account.position.is_short:
            return False, "没有空单可以平仓"
        
        if quantity > abs(self.account.position.quantity):
            return False, f"空单不足！当前空单 {abs(self.account.position.quantity)} 股，无法平掉 {quantity} 股"
        
        return True, ""
    
    def cover(self, price: float, quantity: int) -> Optional[Trade]:
        can, message = self.can_cover(quantity)
        if not can:
            return None
        
        total_value = price * quantity
        fee = total_value * GameConfig.TRANSACTION_FEE_RATE
        
        self.account.cash -= (total_value + fee)
        self.account.position.update_position(quantity, price, is_buy=True)
        
        trade = Trade(
            order_type=OrderType.COVER,
            quantity=quantity,
            price=price,
            fee=fee,
            timestamp=datetime.now()
        )
        self.account.history.append(trade)
        
        return trade
    
    def force_liquidation(self, price: float) -> list:
        trades = []
        if self.account.position.quantity != 0:
            if self.account.position.is_short:
                quantity = abs(self.account.position.quantity)
                trade = self.cover(price, quantity)
                if trade:
                    trade.order_type = OrderType.COVER
                    trades.append(trade)
            else:
                quantity = self.account.position.quantity
                trade = self.sell(price, quantity)
                if trade:
                    trade.order_type = OrderType.SELL
                    trades.append(trade)
        return trades
