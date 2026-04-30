class GameConfig:
    INITIAL_CAPITAL = 200000.0
    LIQUIDATION_LINE = 0.3
    MIN_PRICE = 1.0
    MAX_PRICE = 10000.0
    PRICE_VOLATILITY = 0.015
    PRICE_UPDATE_INTERVAL = 2000
    CANDLE_INTERVAL = 10
    NEWS_INTERVAL = 60
    NEWS_VOLATILITY = 0.12
    TRANSACTION_FEE_RATE = 0.001
    MAX_HISTORY_CANDLES = 100
    MAX_HISTORY_PRICES = 200


STOCKS = {
    "AAPL": {
        "name": "苹果科技",
        "init_price": 150.0,
        "volatility": 0.012,
        "sector": "科技"
    },
    "GOOGL": {
        "name": "谷歌股份",
        "init_price": 120.0,
        "volatility": 0.015,
        "sector": "科技"
    },
    "MSFT": {
        "name": "微软集团",
        "init_price": 85.0,
        "volatility": 0.010,
        "sector": "科技"
    },
    "TSLA": {
        "name": "特斯拉汽车",
        "init_price": 250.0,
        "volatility": 0.025,
        "sector": "新能源"
    },
    "BABA": {
        "name": "阿里巴巴",
        "init_price": 95.0,
        "volatility": 0.018,
        "sector": "电商"
    },
    "JPM": {
        "name": "摩根大通",
        "init_price": 140.0,
        "volatility": 0.008,
        "sector": "金融"
    }
}
