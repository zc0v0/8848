from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict


class OrderType(Enum):
    BUY = "买入"
    SELL = "卖出"
    SHORT = "做空"
    COVER = "平仓"


class NewsType(Enum):
    POSITIVE = "利好"
    NEGATIVE = "利空"


@dataclass
class Candle:
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Position:
    quantity: int = 0
    avg_cost_price: float = 0.0
    is_short: bool = False

    def update_position(self, quantity: int, price: float, is_buy: bool):
        if self.quantity == 0:
            self.quantity = quantity
            self.avg_cost_price = price
            self.is_short = not is_buy
        elif is_buy:
            if self.is_short:
                if quantity <= abs(self.quantity):
                    total_cost = abs(self.quantity) * self.avg_cost_price
                    total_revenue = quantity * price
                    remaining_qty = abs(self.quantity) - quantity
                    if remaining_qty == 0:
                        self.quantity = 0
                        self.avg_cost_price = 0.0
                    else:
                        self.avg_cost_price = (total_cost - total_revenue) / remaining_qty
                        self.quantity = -remaining_qty
                else:
                    self.avg_cost_price = price
                    self.quantity = quantity - abs(self.quantity)
                    self.is_short = False
            else:
                total_qty = self.quantity + quantity
                self.avg_cost_price = (self.quantity * self.avg_cost_price + quantity * price) / total_qty
                self.quantity = total_qty
        else:
            if not self.is_short:
                if quantity <= self.quantity:
                    remaining_qty = self.quantity - quantity
                    if remaining_qty == 0:
                        self.quantity = 0
                        self.avg_cost_price = 0.0
                    else:
                        total_cost = self.quantity * self.avg_cost_price
                        total_revenue = quantity * price
                        self.avg_cost_price = (total_cost - total_revenue) / remaining_qty
                        self.quantity = remaining_qty
                else:
                    self.avg_cost_price = price
                    self.quantity = -(quantity - self.quantity)
                    self.is_short = True
            else:
                total_qty = self.quantity - quantity
                self.avg_cost_price = (abs(self.quantity) * self.avg_cost_price + quantity * price) / abs(total_qty)
                self.quantity = total_qty


@dataclass
class Trade:
    stock_code: str
    order_type: OrderType
    quantity: int
    price: float
    fee: float
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class News:
    news_type: NewsType
    title: str
    content: str
    related_stock: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Account:
    cash: float
    positions: Dict[str, Position] = field(default_factory=dict)
    history: List[Trade] = field(default_factory=list)

    def get_position(self, stock_code: str) -> Position:
        if stock_code not in self.positions:
            self.positions[stock_code] = Position()
        return self.positions[stock_code]

    def total_equity(self, current_prices: Dict[str, float]) -> float:
        equity = self.cash
        for stock_code, position in self.positions.items():
            if position.quantity == 0:
                continue
            current_price = current_prices.get(stock_code, 0)
            if position.is_short:
                position_value = abs(position.quantity) * position.avg_cost_price
                position_value += abs(position.quantity) * (position.avg_cost_price - current_price)
                equity += position_value
            else:
                equity += position.quantity * current_price
        return equity

    def stock_equity(self, stock_code: str, current_price: float) -> float:
        position = self.get_position(stock_code)
        if position.quantity == 0:
            return 0.0
        if position.is_short:
            position_value = abs(position.quantity) * position.avg_cost_price
            position_value += abs(position.quantity) * (position.avg_cost_price - current_price)
            return position_value
        else:
            return position.quantity * current_price

    def floating_profit(self, stock_code: str, current_price: float) -> float:
        position = self.get_position(stock_code)
        if position.quantity == 0:
            return 0.0
        if position.is_short:
            return abs(position.quantity) * (position.avg_cost_price - current_price)
        else:
            return position.quantity * (current_price - position.avg_cost_price)

    def floating_profit_rate(self, stock_code: str, current_price: float) -> float:
        position = self.get_position(stock_code)
        if position.quantity == 0:
            return 0.0
        if position.is_short:
            if position.avg_cost_price == 0:
                return 0.0
            return (position.avg_cost_price - current_price) / position.avg_cost_price
        else:
            if position.avg_cost_price == 0:
                return 0.0
            return (current_price - position.avg_cost_price) / position.avg_cost_price

    def total_floating_profit(self, current_prices: Dict[str, float]) -> float:
        total = 0.0
        for stock_code, position in self.positions.items():
            if position.quantity != 0:
                current_price = current_prices.get(stock_code, 0)
                total += self.floating_profit(stock_code, current_price)
        return total
