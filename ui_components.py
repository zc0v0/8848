import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Optional

from models import News, NewsType, Account, Position
from config import GameConfig, STOCKS


class StockListPanel(tk.Frame):
    def __init__(self, parent, on_select=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.on_select = on_select
        self.selected_code = None
        self.stock_vars = {}
        
        self.configure(relief=tk.GROOVE, bd=2, padx=5, pady=5)
        
        title_label = tk.Label(self, text="股票列表 (点击选择)", font=("Arial", 10, "bold"))
        title_label.pack(anchor=tk.W, pady=(0, 5))
        
        columns = ("代码", "名称", "价格", "涨跌", "涨跌幅")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=7)
        
        self.tree.heading("代码", text="代码")
        self.tree.heading("名称", text="名称")
        self.tree.heading("价格", text="当前价格")
        self.tree.heading("涨跌", text="涨跌")
        self.tree.heading("涨跌幅", text="涨跌幅")
        
        self.tree.column("代码", width=60, anchor=tk.CENTER)
        self.tree.column("名称", width=80, anchor=tk.W)
        self.tree.column("价格", width=80, anchor=tk.E)
        self.tree.column("涨跌", width=80, anchor=tk.E)
        self.tree.column("涨跌幅", width=80, anchor=tk.E)
        
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree.tag_configure("green", foreground="#00cc00")
        self.tree.tag_configure("red", foreground="#ff0000")
        self.tree.tag_configure("selected", background="#e6f3ff")
    
    def _on_select(self, event):
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            code = self.tree.item(item, "values")[0]
            self.selected_code = code
            if self.on_select:
                self.on_select(code)
    
    def update_stocks(self, prices: Dict[str, float], price_engines: dict):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for code, info in STOCKS.items():
            current_price = prices.get(code, 0)
            engine = price_engines.get(code)
            
            if engine:
                change, change_percent = engine.get_total_change()
            else:
                change = current_price - info["init_price"]
                change_percent = (change / info["init_price"]) * 100 if info["init_price"] != 0 else 0
            
            tag = "green" if change >= 0 else "red"
            
            change_str = f"+{change:.2f}" if change >= 0 else f"{change:.2f}"
            change_percent_str = f"+{change_percent:.2f}%" if change_percent >= 0 else f"{change_percent:.2f}%"
            
            self.tree.insert("", tk.END, values=(
                code,
                info["name"],
                f"{current_price:.2f}",
                change_str,
                change_percent_str
            ), tags=(tag,))
    
    def get_selected(self) -> Optional[str]:
        return self.selected_code


class LineChart(tk.Canvas):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.price_history: List[float] = []
        self.stock_code: Optional[str] = None
        self.stock_name: str = ""
        self.max_price = 0
        self.min_price = 0
        
    def update_chart(self, price_history: List[float], stock_code: str = "", stock_name: str = ""):
        self.price_history = price_history.copy() if price_history else []
        self.stock_code = stock_code
        self.stock_name = stock_name
        
        if self.price_history:
            self.max_price = max(self.price_history)
            self.min_price = min(self.price_history)
            
            price_range = self.max_price - self.min_price
            if price_range < 0.01:
                padding = self.max_price * 0.05 if self.max_price > 0 else 0.5
                self.max_price += padding
                self.min_price -= padding if self.min_price > padding else 0
        else:
            self.max_price = 100
            self.min_price = 80
        
        self.draw_chart()
        
    def draw_chart(self):
        self.delete("all")
        
        width = self.winfo_width()
        height = self.winfo_height()
        
        if width < 10 or height < 10:
            self.after(100, self.draw_chart)
            return
        
        margin_left = 70
        margin_right = 50
        margin_top = 40
        margin_bottom = 40
        
        chart_width = width - margin_left - margin_right
        chart_height = height - margin_top - margin_bottom
        
        title = f"{self.stock_name} ({self.stock_code}) - 价格走势"
        self.create_text(width / 2, 20, text=title, font=("Arial", 12, "bold"))
        
        if self.max_price == self.min_price or len(self.price_history) < 2:
            self.create_text(width / 2, height / 2, text="等待数据...", font=("Arial", 14), fill="#888888")
            return
        
        price_scale = chart_height / (self.max_price - self.min_price)
        
        grid_lines = 5
        for i in range(grid_lines + 1):
            price = self.min_price + (self.max_price - self.min_price) * i / grid_lines
            y = margin_top + chart_height - (price - self.min_price) * price_scale
            
            self.create_line(margin_left, y, width - margin_right, y, fill="#e0e0e0", dash=(2, 2))
            self.create_text(margin_left - 10, y, text=f"{price:.2f}", anchor=tk.E, font=("Arial", 9))
        
        if not self.price_history:
            return
        
        visible_points = min(100, len(self.price_history))
        points_to_show = self.price_history[-visible_points:] if visible_points > 0 else []
        
        if len(points_to_show) < 2:
            return
        
        x_step = chart_width / (visible_points - 1) if visible_points > 1 else chart_width
        
        line_points = []
        fill_points = []
        
        for i, price in enumerate(points_to_show):
            x = margin_left + i * x_step
            y = margin_top + chart_height - (price - self.min_price) * price_scale
            line_points.extend([x, y])
            
            if i == 0:
                fill_points.extend([x, margin_top + chart_height])
            fill_points.extend([x, y])
            if i == len(points_to_show) - 1:
                fill_points.extend([x, margin_top + chart_height])
        
        if len(fill_points) >= 6:
            self.create_polygon(fill_points, fill="#e6f3ff", outline="")
        
        if len(line_points) >= 4:
            self.create_line(line_points, fill="#3366cc", width=2, smooth=True)
        
        first_price = points_to_show[0]
        last_price = points_to_show[-1]
        
        for i, price in enumerate(points_to_show):
            x = margin_left + i * x_step
            y = margin_top + chart_height - (price - self.min_price) * price_scale
            
            if i % max(1, len(points_to_show) // 10) == 0 or i == len(points_to_show) - 1:
                color = "#00cc00" if price >= first_price else "#ff0000"
                self.create_oval(x - 2, y - 2, x + 2, y + 2, fill=color, outline=color)
        
        current_y = margin_top + chart_height - (last_price - self.min_price) * price_scale
        self.create_line(margin_left, current_y, width - margin_right, current_y, 
                         fill="#ff6600", dash=(4, 2), width=1.5)
        
        label_bg = self.create_rectangle(
            width - margin_right + 5, current_y - 12, 
            width - margin_right + 65, current_y + 12,
            fill="#ff6600", outline=""
        )
        self.create_text(
            width - margin_right + 35, current_y,
            text=f"{last_price:.2f}", anchor=tk.CENTER,
            font=("Arial", 9, "bold"), fill="white"
        )


class AccountPanel(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.configure(relief=tk.GROOVE, bd=2, padx=10, pady=10)
        
        title_label = tk.Label(self, text="账户总览", font=("Arial", 12, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky=tk.W)
        
        labels = [
            ("可用资金:", "cash_label"),
            ("账户净资产:", "equity_label"),
            ("总浮动盈亏:", "total_profit_label"),
            ("初始资金:", "initial_label"),
            ("清算线:", "liquidation_label")
        ]
        
        self.labels = {}
        for i, (text, key) in enumerate(labels, start=1):
            tk.Label(self, text=text, font=("Arial", 10)).grid(row=i, column=0, sticky=tk.W, pady=2)
            label = tk.Label(self, text="", font=("Arial", 10, "bold"))
            label.grid(row=i, column=1, sticky=tk.W, pady=2)
            self.labels[key] = label
    
    def update_display(self, account: Account, current_prices: Dict[str, float]):
        self.labels["cash_label"].config(text=f"{account.cash:.2f} 元")
        
        equity = account.total_equity(current_prices)
        self.labels["equity_label"].config(text=f"{equity:.2f} 元")
        
        total_profit = account.total_floating_profit(current_prices)
        color = "#00cc00" if total_profit >= 0 else "#ff0000"
        sign = "+" if total_profit >= 0 else ""
        self.labels["total_profit_label"].config(text=f"{sign}{total_profit:.2f} 元", fg=color)
        
        self.labels["initial_label"].config(text=f"{GameConfig.INITIAL_CAPITAL:.2f} 元")
        self.labels["liquidation_label"].config(text=f"{GameConfig.INITIAL_CAPITAL * GameConfig.LIQUIDATION_LINE:.2f} 元")


class PositionListPanel(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.configure(relief=tk.GROOVE, bd=2, padx=5, pady=5)
        
        title_label = tk.Label(self, text="我的持仓", font=("Arial", 10, "bold"))
        title_label.pack(anchor=tk.W, pady=(0, 5))
        
        columns = ("代码", "数量", "方向", "成本价", "当前价", "浮动盈亏", "盈亏率")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=6)
        
        self.tree.heading("代码", text="代码")
        self.tree.heading("数量", text="数量")
        self.tree.heading("方向", text="方向")
        self.tree.heading("成本价", text="成本价")
        self.tree.heading("当前价", text="当前价")
        self.tree.heading("浮动盈亏", text="浮动盈亏")
        self.tree.heading("盈亏率", text="盈亏率")
        
        self.tree.column("代码", width=50, anchor=tk.CENTER)
        self.tree.column("数量", width=50, anchor=tk.CENTER)
        self.tree.column("方向", width=50, anchor=tk.CENTER)
        self.tree.column("成本价", width=60, anchor=tk.E)
        self.tree.column("当前价", width=60, anchor=tk.E)
        self.tree.column("浮动盈亏", width=70, anchor=tk.E)
        self.tree.column("盈亏率", width=60, anchor=tk.E)
        
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree.tag_configure("green", foreground="#00cc00")
        self.tree.tag_configure("red", foreground="#ff0000")
    
    def update_positions(self, account: Account, current_prices: Dict[str, float]):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        has_position = False
        for stock_code, position in account.positions.items():
            if position.quantity == 0:
                continue
            
            has_position = True
            current_price = current_prices.get(stock_code, 0)
            profit = account.floating_profit(stock_code, current_price)
            profit_rate = account.floating_profit_rate(stock_code, current_price) * 100
            
            direction = "空单" if position.is_short else "多单"
            tag = "green" if profit >= 0 else "red"
            
            profit_str = f"+{profit:.2f}" if profit >= 0 else f"{profit:.2f}"
            profit_rate_str = f"+{profit_rate:.2f}%" if profit_rate >= 0 else f"{profit_rate:.2f}%"
            
            self.tree.insert("", tk.END, values=(
                stock_code,
                abs(position.quantity),
                direction,
                f"{position.avg_cost_price:.2f}",
                f"{current_price:.2f}",
                profit_str,
                profit_rate_str
            ), tags=(tag,))
        
        if not has_position:
            self.tree.insert("", tk.END, values=("暂无持仓", "", "", "", "", "", ""))


class TradingPanel(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.configure(relief=tk.GROOVE, bd=2, padx=10, pady=10)
        
        title_label = tk.Label(self, text="交易操作", font=("Arial", 12, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky=tk.W)
        
        tk.Label(self, text="当前股票:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.stock_info_label = tk.Label(self, text="-- 请选择股票 --", font=("Arial", 10, "bold"), fg="#666666")
        self.stock_info_label.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        tk.Label(self, text="当前价格:", font=("Arial", 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.price_label = tk.Label(self, text="--", font=("Arial", 10, "bold"), fg="#ff6600")
        self.price_label.grid(row=2, column=1, sticky=tk.W, pady=5)
        
        tk.Label(self, text="交易数量:", font=("Arial", 10)).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.quantity_var = tk.StringVar(value="100")
        self.quantity_entry = tk.Entry(self, textvariable=self.quantity_var, font=("Arial", 10), width=12)
        self.quantity_entry.grid(row=3, column=1, sticky=tk.W, pady=5)
        
        quick_frame = tk.Frame(self)
        quick_frame.grid(row=4, column=0, columnspan=2, pady=2)
        
        for qty in [100, 500, 1000]:
            btn = tk.Button(quick_frame, text=f"{qty}股", font=("Arial", 8), 
                           width=6, command=lambda q=qty: self._set_quantity(q))
            btn.pack(side=tk.LEFT, padx=2)
        
        button_frame = tk.Frame(self)
        button_frame.grid(row=5, column=0, columnspan=2, pady=10)
        
        self.buy_button = tk.Button(button_frame, text="市价买入", font=("Arial", 10, "bold"),
                                     bg="#00cc00", fg="white", width=10, height=1)
        self.buy_button.pack(side=tk.LEFT, padx=5)
        
        self.sell_button = tk.Button(button_frame, text="市价卖出", font=("Arial", 10, "bold"),
                                      bg="#ff6600", fg="white", width=10, height=1)
        self.sell_button.pack(side=tk.LEFT, padx=5)
        
        button_frame2 = tk.Frame(self)
        button_frame2.grid(row=6, column=0, columnspan=2, pady=5)
        
        self.short_button = tk.Button(button_frame2, text="做空", font=("Arial", 10, "bold"),
                                       bg="#ff0000", fg="white", width=10, height=1)
        self.short_button.pack(side=tk.LEFT, padx=5)
        
        self.cover_button = tk.Button(button_frame2, text="平仓", font=("Arial", 10, "bold"),
                                       bg="#9933ff", fg="white", width=10, height=1)
        self.cover_button.pack(side=tk.LEFT, padx=5)
    
    def _set_quantity(self, quantity: int):
        self.quantity_var.set(str(quantity))
    
    def update_stock(self, stock_code: str, stock_name: str, price: float):
        self.stock_info_label.config(text=f"{stock_name} ({stock_code})", fg="#333333")
        self.price_label.config(text=f"{price:.2f} 元")
    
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
        
        self.news_text = tk.Text(self, font=("Arial", 9), width=50, height=6, wrap=tk.WORD, state=tk.DISABLED)
        self.news_text.pack(fill=tk.BOTH, expand=True)
        
        self.news_text.tag_configure("positive", foreground="#00cc00")
        self.news_text.tag_configure("negative", foreground="#ff0000")
        self.news_text.tag_configure("title", font=("Arial", 9, "bold"))
        self.news_text.tag_configure("time", foreground="#888888", font=("Arial", 8))
    
    def update_news(self, news_list: List[News]):
        self.news_text.config(state=tk.NORMAL)
        self.news_text.delete(1.0, tk.END)
        
        for news in reversed(news_list[-15:]):
            time_str = news.timestamp.strftime("%H:%M:%S")
            tag = "positive" if news.news_type == NewsType.POSITIVE else "negative"
            type_str = "【利好】" if news.news_type == NewsType.POSITIVE else "【利空】"
            
            self.news_text.insert(tk.END, f"[{time_str}] ", "time")
            self.news_text.insert(tk.END, type_str, tag)
            self.news_text.insert(tk.END, f"{news.title}\n", "title")
            self.news_text.insert(tk.END, f"{news.content}\n\n")
        
        self.news_text.config(state=tk.DISABLED)
        self.news_text.see(tk.END)
