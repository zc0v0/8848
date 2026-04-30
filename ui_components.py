import tkinter as tk
from tkinter import ttk, messagebox
from typing import List

from models import Candle, News, NewsType, Account
from config import GameConfig


class KlineChart(tk.Canvas):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.candles: List[Candle] = []
        self.current_price = GameConfig.INITIAL_PRICE
        self.max_price = self.current_price
        self.min_price = self.current_price
        
    def update_chart(self, candles: List[Candle], current_price: float):
        self.candles = candles.copy()
        self.current_price = current_price
        
        if self.candles:
            all_prices = []
            for c in self.candles:
                all_prices.extend([c.high_price, c.low_price])
            all_prices.append(current_price)
            
            self.max_price = max(all_prices)
            self.min_price = min(all_prices)
            
            price_range = self.max_price - self.min_price
            if price_range < current_price * 0.1:
                padding = current_price * 0.05
                self.max_price += padding
                self.min_price -= padding
        else:
            self.max_price = current_price * 1.05
            self.min_price = current_price * 0.95
        
        self.draw_chart()
        
    def draw_chart(self):
        self.delete("all")
        
        width = self.winfo_width()
        height = self.winfo_height()
        
        if width < 10 or height < 10:
            self.after(100, self.draw_chart)
            return
        
        margin = 60
        chart_width = width - margin * 2
        chart_height = height - margin * 2
        
        self.create_text(30, margin, text="价格", anchor=tk.W)
        self.create_text(width - 30, height - 30, text="时间", anchor=tk.E)
        
        if self.max_price == self.min_price:
            return
        
        price_scale = chart_height / (self.max_price - self.min_price)
        
        grid_lines = 5
        for i in range(grid_lines + 1):
            price = self.min_price + (self.max_price - self.min_price) * i / grid_lines
            y = margin + chart_height - (price - self.min_price) * price_scale
            
            self.create_line(margin, y, width - margin, y, fill="#e0e0e0", dash=(2, 2))
            self.create_text(margin - 5, y, text=f"{price:.2f}", anchor=tk.E)
        
        if not self.candles:
            return
        
        visible_candles = min(50, len(self.candles))
        candles_to_show = self.candles[-visible_candles:] if visible_candles > 0 else []
        
        if not candles_to_show:
            return
        
        candle_width = chart_width / visible_candles
        candle_body_width = max(2, candle_width * 0.6)
        
        for i, candle in enumerate(candles_to_show):
            x = margin + i * candle_width + candle_width / 2
            
            open_y = margin + chart_height - (candle.open_price - self.min_price) * price_scale
            close_y = margin + chart_height - (candle.close_price - self.min_price) * price_scale
            high_y = margin + chart_height - (candle.high_price - self.min_price) * price_scale
            low_y = margin + chart_height - (candle.low_price - self.min_price) * price_scale
            
            is_green = candle.close_price >= candle.open_price
            color = "#00cc00" if is_green else "#ff0000"
            
            self.create_line(x, high_y, x, low_y, fill=color, width=1)
            
            if is_green:
                self.create_rectangle(
                    x - candle_body_width / 2, close_y,
                    x + candle_body_width / 2, open_y,
                    fill=color, outline=color
                )
            else:
                self.create_rectangle(
                    x - candle_body_width / 2, open_y,
                    x + candle_body_width / 2, close_y,
                    fill=color, outline=color
                )
        
        current_y = margin + chart_height - (self.current_price - self.min_price) * price_scale
        self.create_line(margin, current_y, width - margin, current_y, fill="#ff6600", dash=(4, 2), width=2)
        self.create_text(width - margin + 5, current_y, text=f"{self.current_price:.2f}", anchor=tk.W, fill="#ff6600", font=("Arial", 10, "bold"))


class AccountPanel(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.configure(relief=tk.GROOVE, bd=2, padx=10, pady=10)
        
        title_label = tk.Label(self, text="账户信息", font=("Arial", 12, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky=tk.W)
        
        labels = [
            ("可用资金:", "cash_label"),
            ("持仓数量:", "position_qty_label"),
            ("持仓方向:", "position_dir_label"),
            ("持仓成本:", "cost_price_label"),
            ("浮动盈亏:", "profit_label"),
            ("浮动盈亏率:", "profit_rate_label"),
            ("账户净资产:", "equity_label"),
            ("清算线:", "liquidation_label")
        ]
        
        self.labels = {}
        for i, (text, key) in enumerate(labels, start=1):
            tk.Label(self, text=text, font=("Arial", 10)).grid(row=i, column=0, sticky=tk.W, pady=2)
            label = tk.Label(self, text="", font=("Arial", 10, "bold"))
            label.grid(row=i, column=1, sticky=tk.W, pady=2)
            self.labels[key] = label
    
    def update_display(self, account: Account, current_price: float):
        self.labels["cash_label"].config(text=f"{account.cash:.2f} 元")
        
        if account.position.quantity == 0:
            self.labels["position_qty_label"].config(text="0 股")
            self.labels["position_dir_label"].config(text="无持仓")
            self.labels["cost_price_label"].config(text="--")
            self.labels["profit_label"].config(text="0.00 元", fg="black")
            self.labels["profit_rate_label"].config(text="0.00%", fg="black")
        else:
            qty = abs(account.position.quantity)
            direction = "空单" if account.position.is_short else "多单"
            
            self.labels["position_qty_label"].config(text=f"{qty} 股")
            self.labels["position_dir_label"].config(text=direction)
            self.labels["cost_price_label"].config(text=f"{account.position.avg_cost_price:.2f} 元")
            
            profit = account.floating_profit(current_price)
            profit_rate = account.floating_profit_rate(current_price) * 100
            
            color = "#00cc00" if profit >= 0 else "#ff0000"
            sign = "+" if profit >= 0 else ""
            
            self.labels["profit_label"].config(text=f"{sign}{profit:.2f} 元", fg=color)
            self.labels["profit_rate_label"].config(text=f"{sign}{profit_rate:.2f}%", fg=color)
        
        equity = account.equity(current_price)
        self.labels["equity_label"].config(text=f"{equity:.2f} 元")
        
        liquidation = GameConfig.INITIAL_CAPITAL * GameConfig.LIQUIDATION_LINE
        self.labels["liquidation_label"].config(text=f"{liquidation:.2f} 元")


class TradingPanel(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.configure(relief=tk.GROOVE, bd=2, padx=10, pady=10)
        
        title_label = tk.Label(self, text="交易操作", font=("Arial", 12, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky=tk.W)
        
        tk.Label(self, text="交易数量:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.quantity_var = tk.StringVar(value="100")
        self.quantity_entry = tk.Entry(self, textvariable=self.quantity_var, font=("Arial", 10), width=15)
        self.quantity_entry.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        button_frame = tk.Frame(self)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        self.buy_button = tk.Button(button_frame, text="市价买入", font=("Arial", 10, "bold"),
                                     bg="#00cc00", fg="white", width=10, height=1)
        self.buy_button.pack(side=tk.LEFT, padx=5)
        
        self.sell_button = tk.Button(button_frame, text="市价卖出", font=("Arial", 10, "bold"),
                                      bg="#ff6600", fg="white", width=10, height=1)
        self.sell_button.pack(side=tk.LEFT, padx=5)
        
        button_frame2 = tk.Frame(self)
        button_frame2.grid(row=3, column=0, columnspan=2, pady=5)
        
        self.short_button = tk.Button(button_frame2, text="做空", font=("Arial", 10, "bold"),
                                       bg="#ff0000", fg="white", width=10, height=1)
        self.short_button.pack(side=tk.LEFT, padx=5)
        
        self.cover_button = tk.Button(button_frame2, text="平仓", font=("Arial", 10, "bold"),
                                       bg="#9933ff", fg="white", width=10, height=1)
        self.cover_button.pack(side=tk.LEFT, padx=5)
    
    def get_quantity(self) -> int:
        try:
            return int(self.quantity_var.get())
        except ValueError:
            return 0


class NewsPanel(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.configure(relief=tk.GROOVE, bd=2, padx=10, pady=10)
        
        title_label = tk.Label(self, text="新闻快讯", font=("Arial", 12, "bold"))
        title_label.pack(anchor=tk.W, pady=(0, 10))
        
        self.news_text = tk.Text(self, font=("Arial", 9), width=50, height=8, wrap=tk.WORD, state=tk.DISABLED)
        self.news_text.pack(fill=tk.BOTH, expand=True)
        
        self.news_text.tag_configure("positive", foreground="#00cc00")
        self.news_text.tag_configure("negative", foreground="#ff0000")
        self.news_text.tag_configure("title", font=("Arial", 9, "bold"))
        self.news_text.tag_configure("time", foreground="#888888", font=("Arial", 8))
    
    def update_news(self, news_list: List[News]):
        self.news_text.config(state=tk.NORMAL)
        self.news_text.delete(1.0, tk.END)
        
        for news in reversed(news_list[-10:]):
            time_str = news.timestamp.strftime("%H:%M:%S")
            tag = "positive" if news.news_type == NewsType.POSITIVE else "negative"
            type_str = "【利好】" if news.news_type == NewsType.POSITIVE else "【利空】"
            
            self.news_text.insert(tk.END, f"[{time_str}] ", "time")
            self.news_text.insert(tk.END, type_str, tag)
            self.news_text.insert(tk.END, f"{news.title}\n", "title")
            self.news_text.insert(tk.END, f"{news.content}\n\n")
        
        self.news_text.config(state=tk.DISABLED)
        self.news_text.see(tk.END)
