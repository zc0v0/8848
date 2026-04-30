import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

from config import GameConfig
from models import Account, NewsType
from price_engine import PriceEngine
from trading_system import TradingSystem
from news_system import NewsSystem
from ui_components import KlineChart, AccountPanel, TradingPanel, NewsPanel


class StockTradingGame:
    def __init__(self, root):
        self.root = root
        self.root.title("模拟股票交易游戏")
        self.root.geometry("1400x900")
        self.root.resizable(True, True)
        
        self.is_running = True
        self.is_game_over = False
        self.price_update_count = 0
        self.last_news_time = datetime.now()
        
        self.account = Account(cash=GameConfig.INITIAL_CAPITAL)
        self.price_engine = PriceEngine()
        self.trading_system = TradingSystem(self.account)
        self.news_system = NewsSystem()
        
        self._create_menu()
        self._create_ui()
        self._bind_events()
        
        self._update_display()
        self._game_loop()
    
    def _create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        game_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="游戏", menu=game_menu)
        game_menu.add_command(label="重新开始", command=self._restart_game)
        game_menu.add_separator()
        game_menu.add_command(label="退出", command=self.root.quit)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="游戏说明", command=self._show_help)
    
    def _create_ui(self):
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        top_frame = tk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.current_price_label = tk.Label(top_frame, text="当前价格: --", 
                                             font=("Arial", 16, "bold"), fg="#ff6600")
        self.current_price_label.pack(side=tk.LEFT, padx=20)
        
        self.price_change_label = tk.Label(top_frame, text="涨跌: --", 
                                            font=("Arial", 14))
        self.price_change_label.pack(side=tk.LEFT, padx=20)
        
        self.time_label = tk.Label(top_frame, text="", font=("Arial", 12))
        self.time_label.pack(side=tk.RIGHT, padx=20)
        
        content_frame = tk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = tk.Frame(content_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.kline_chart = KlineChart(left_frame, bg="white", relief=tk.GROOVE, bd=2)
        self.kline_chart.pack(fill=tk.BOTH, expand=True)
        
        self.news_panel = NewsPanel(left_frame)
        self.news_panel.pack(fill=tk.X, pady=(10, 0))
        
        right_frame = tk.Frame(content_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.account_panel = AccountPanel(right_frame)
        self.account_panel.pack(fill=tk.X, pady=(0, 10))
        
        self.trading_panel = TradingPanel(right_frame)
        self.trading_panel.pack(fill=tk.X)
        
        log_frame = tk.LabelFrame(right_frame, text="交易日志", font=("Arial", 10, "bold"))
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        self.log_text = tk.Text(log_frame, font=("Arial", 9), width=40, height=15, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.status_label = tk.Label(self.root, text="游戏进行中...", 
                                      font=("Arial", 10), bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
    
    def _bind_events(self):
        self.trading_panel.buy_button.config(command=self._on_buy)
        self.trading_panel.sell_button.config(command=self._on_sell)
        self.trading_panel.short_button.config(command=self._on_short)
        self.trading_panel.cover_button.config(command=self._on_cover)
        
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _on_buy(self):
        if self.is_game_over:
            return
        
        quantity = self.trading_panel.get_quantity()
        if quantity <= 0:
            messagebox.showerror("错误", "请输入有效的交易数量")
            return
        
        trade = self.trading_system.buy(self.price_engine.current_price, quantity)
        if trade:
            self._add_log(f"【买入】价格: {trade.price:.2f} 数量: {trade.quantity} 费用: {trade.fee:.2f}")
        else:
            can, msg = self.trading_system.can_buy(self.price_engine.current_price, quantity)
            messagebox.showerror("买入失败", msg)
        
        self._update_display()
    
    def _on_sell(self):
        if self.is_game_over:
            return
        
        quantity = self.trading_panel.get_quantity()
        if quantity <= 0:
            messagebox.showerror("错误", "请输入有效的交易数量")
            return
        
        trade = self.trading_system.sell(self.price_engine.current_price, quantity)
        if trade:
            self._add_log(f"【卖出】价格: {trade.price:.2f} 数量: {trade.quantity} 费用: {trade.fee:.2f}")
        else:
            can, msg = self.trading_system.can_sell(quantity)
            messagebox.showerror("卖出失败", msg)
        
        self._update_display()
    
    def _on_short(self):
        if self.is_game_over:
            return
        
        quantity = self.trading_panel.get_quantity()
        if quantity <= 0:
            messagebox.showerror("错误", "请输入有效的交易数量")
            return
        
        trade = self.trading_system.short(self.price_engine.current_price, quantity)
        if trade:
            self._add_log(f"【做空】价格: {trade.price:.2f} 数量: {trade.quantity} 费用: {trade.fee:.2f}")
        else:
            can, msg = self.trading_system.can_short(self.price_engine.current_price, quantity)
            messagebox.showerror("做空失败", msg)
        
        self._update_display()
    
    def _on_cover(self):
        if self.is_game_over:
            return
        
        quantity = self.trading_panel.get_quantity()
        if quantity <= 0:
            messagebox.showerror("错误", "请输入有效的交易数量")
            return
        
        trade = self.trading_system.cover(self.price_engine.current_price, quantity)
        if trade:
            self._add_log(f"【平仓】价格: {trade.price:.2f} 数量: {trade.quantity} 费用: {trade.fee:.2f}")
        else:
            can, msg = self.trading_system.can_cover(quantity)
            messagebox.showerror("平仓失败", msg)
        
        self._update_display()
    
    def _add_log(self, message):
        self.log_text.config(state=tk.NORMAL)
        time_str = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{time_str}] {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def _game_loop(self):
        if not self.is_running:
            return
        
        try:
            self.price_engine.generate_price()
            self.price_update_count += 1
            
            if self.price_update_count % GameConfig.CANDLE_INTERVAL == 0:
                self.price_engine.close_candle()
            
            current_time = datetime.now()
            if (current_time - self.last_news_time).total_seconds() >= GameConfig.NEWS_INTERVAL:
                self._generate_news_event()
                self.last_news_time = current_time
            
            self._check_liquidation()
            self._update_display()
            
        except Exception as e:
            print(f"Game loop error: {e}")
        
        self.root.after(500, self._game_loop)
    
    def _generate_news_event(self):
        news = self.news_system.generate_news()
        is_positive = news.news_type == NewsType.POSITIVE
        
        self.price_engine.apply_news_impact(is_positive)
        
        type_str = "利好" if is_positive else "利空"
        self._add_log(f"【新闻】{type_str}: {news.title}")
        
        self.status_label.config(text=f"新闻事件: {news.title}", fg="green" if is_positive else "red")
        self.root.after(5000, lambda: self.status_label.config(text="游戏进行中...", fg="black"))
    
    def _check_liquidation(self):
        if self.is_game_over:
            return
        
        equity = self.account.equity(self.price_engine.current_price)
        liquidation_line = GameConfig.INITIAL_CAPITAL * GameConfig.LIQUIDATION_LINE
        
        if equity <= liquidation_line:
            self.is_game_over = True
            
            trades = self.trading_system.force_liquidation(self.price_engine.current_price)
            for trade in trades:
                self._add_log(f"【强制平仓】价格: {trade.price:.2f} 数量: {trade.quantity}")
            
            final_equity = self.account.equity(self.price_engine.current_price)
            
            messagebox.showinfo(
                "游戏结束",
                f"您的账户已触发强制平仓！\n\n"
                f"初始资金: {GameConfig.INITIAL_CAPITAL:.2f} 元\n"
                f"最终净资产: {final_equity:.2f} 元\n"
                f"盈亏: {final_equity - GameConfig.INITIAL_CAPITAL:.2f} 元\n"
                f"盈亏率: {(final_equity / GameConfig.INITIAL_CAPITAL - 1) * 100:.2f}%\n\n"
                f"点击'游戏'菜单选择'重新开始'继续游戏。"
            )
            
            self.status_label.config(text="游戏结束 - 已触发强制平仓", fg="red")
    
    def _update_display(self):
        current_price = self.price_engine.current_price
        change, change_percent = self.price_engine.get_price_change()
        
        self.current_price_label.config(text=f"当前价格: {current_price:.2f}")
        
        if change >= 0:
            self.price_change_label.config(
                text=f"涨跌: +{change:.2f} (+{change_percent:.2f}%)",
                fg="#00cc00"
            )
        else:
            self.price_change_label.config(
                text=f"涨跌: {change:.2f} ({change_percent:.2f}%)",
                fg="#ff0000"
            )
        
        self.time_label.config(text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        self.kline_chart.update_chart(self.price_engine.candles, current_price)
        self.account_panel.update_display(self.account, current_price)
        self.news_panel.update_news(self.news_system.get_recent_news(10))
    
    def _restart_game(self):
        self.is_game_over = False
        self.price_update_count = 0
        self.last_news_time = datetime.now()
        
        self.account = Account(cash=GameConfig.INITIAL_CAPITAL)
        self.price_engine = PriceEngine()
        self.trading_system = TradingSystem(self.account)
        self.news_system = NewsSystem()
        
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        
        self.status_label.config(text="游戏进行中...", fg="black")
        self._add_log("【系统】游戏已重新开始！")
        
        self._update_display()
    
    def _show_help(self):
        help_text = """
游戏说明：

【基本规则】
• 初始资金: 100,000 元
• 清算线: 30% (即净资产低于30,000元时强制平仓)
• 交易费用: 0.1%

【交易操作】
• 市价买入: 以当前价格买入股票
• 市价卖出: 卖出持有的股票
• 做空: 借入股票卖出，待价格下跌后买回平仓
• 平仓: 买回做空时借入的股票

【价格机制】
• 价格每0.5秒随机波动
• 每5秒生成一根K线
• 每30秒随机发布利好/利空新闻
• 新闻会导致价格剧烈波动

【风险提示】
• 做空风险较大，价格上涨会导致亏损
• 请合理控制仓位，避免触发强制平仓
        """
        messagebox.showinfo("游戏说明", help_text)
    
    def _on_closing(self):
        self.is_running = False
        self.root.destroy()


def main():
    root = tk.Tk()
    app = StockTradingGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
