from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional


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
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Account:
    cash: float
    position: Position = field(default_factory=Position)
    history: List[Trade] = field(default_factory=list)

    @property
    def equity(self, current_price: float) -> float:
        if self.position.quantity == 0:
            return self.cash
        if self.position.is_short:
            position_value = abs(self.position.quantity) * self.position.avg_cost_price
            position_value += abs(self.position.quantity) * (self.position.avg_cost_price - current_price)
            return self.cash + position_value
        else:
            return self.cash + self.position.quantity * current_price

    @property
    def floating_profit(self, current_price: float) -> float:
        if self.position.quantity == 0:
            return 0.0
        if self.position.is_short:
            return abs(self.position.quantity) * (self.position.avg_cost_price - current_price)
        else:
            return self.position.quantity * (current_price - self.position.avg_cost_price)

    @property
    def floating_profit_rate(self, current_price: float) -> float:
        if self.position.quantity == 0:
            return 0.0
        if self.position.is_short:
            if self.position.avg_cost_price == 0:
                return 0.0
            return (self.position.avg_cost_price - current_price) / self.position.avg_cost_price
        else:
            if self.position.avg_cost_price == 0:
                return 0.0
            return (current_price - self.position.avg_cost_price) / self.position.avg_cost_price
