STARTING_CAPITAL = 1_000_000
TP_MULTIPLE = 4.0
BB_LENGTH = 20
BB_STD = 2
EMA_LENGTH = 50
MONTHLY_MAX_LOSS = 0.20
RISK_PER_TRADE = 0.005

MARKET_START = "09:15"
MARKET_END = "15:30"
# =========================
# CAPITAL & RISK
# =========================
STARTING_CAPITAL = 1_000_000
RISK_PER_TRADE = 0.01   # 1%

# =========================
# TIMEFRAME
# =========================
CANDLE_INTERVAL_MIN = 1 # in minutes
LOOKBACK_DAYS = 1 

# =========================
# EMA FILTERS
# =========================
EMA_TRIGGER = 50
EMA_TREND = 200

# =========================
# BOLLINGER BANDS
# =========================
BB_LENGTH = 20
BB_STD = 2.0

# =========================
# EXECUTION RULES
# =========================
TRADE_ON_CLOSED_CANDLE_ONLY = True
ALLOW_FIRST_HOUR_TRADE = False   # safety

WATCHLIST = {
    "UNIONBANK": 10753,
    "CANBK": 10794,
    "LT": 11483,
    "TCS": 11536,
    "HDFCBANK": 1333,
    "IDEA": 14366,
    "INFY": 1594,
    "ITC": 1660,
    "ADANIPOWER": 17388,
    "RELIANCE": 2885,
    "SBIN": 3045,
    "TATASTEEL": 3499,
    "ICICIBANK": 4963,
    "AXISBANK": 5900,
}
EXCHANGE = "NSE"
INSTRUMENT = "EQ"
LOOKBACK_DAYS = 1