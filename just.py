import time
import pandas as pd
import numpy as np
import logging
from datetime import datetime
from dhanhq import dhanhq
import os

TRADE_LOG_FILE = "trade_log.csv"

# Create file if not exists
if not os.path.exists(TRADE_LOG_FILE):
    pd.DataFrame(columns=[
        "Time", "Symbol", "Type",
        "Entry", "Exit",
        "Qty", "PnL", "Capital"
    ]).to_csv(TRADE_LOG_FILE, index=False)

# =====================================================
# 🔐 DHAN CREDENTIALS
# =====================================================

CLIENT_ID = "1106812224"
ACCESS_TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzcwOTcwMTM5LCJpYXQiOjE3NzA4ODM3MzksInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTA2ODEyMjI0In0.0lCVaszmFNL4b__l81NOLEkBuuuogzsWKuJzJuQfhOsZB_I5Uw7kvc50w988QyzPLx1kCNlDItfB2U8JbwY4JA"


dhan = dhanhq(CLIENT_ID, ACCESS_TOKEN)

# =====================================================
# 📊 STOCK LIST
# =====================================================

SYMBOLS = {
    "RELIANCE": "2885",
    "HDFCBANK": "1333",
    "ICICIBANK": "4963",
    "SBIN": "3045",
    "INFY": "1594",
    "TCS": "11536",
    "ITC": "1660",
    "LT": "11483",
    "AXISBANK": "5900",
    "CANBK": "10794",
    "UNIONBANK": "16675",
    "IDEA": "14366",
    "ADANIPOWER": "17388",
    "TATASTEEL": "3499"
}

# =====================================================
# ⚙️ STRATEGY CONFIG
# =====================================================

EMA_LENGTH = 50
BB_LENGTH = 20
BB_STD = 2
TP_MULTIPLE = 4.0

STARTING_CAPITAL = 1_000_000
capital = STARTING_CAPITAL
risk_per_trade = 0.01  # 1%

monthly_loss_limit = 0.10
month_start_capital = STARTING_CAPITAL
trading_locked = False

positions = {}

# =====================================================
# 📝 LOGGING
# =====================================================

logging.basicConfig(
    filename="live_trading_log.txt",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)

print("🚀 LIVE PAPER TRADING ENGINE STARTED")

saved_month = datetime.now().month

# =====================================================
# 🔁 MAIN LOOP
# =====================================================

while True:

    try:

        print("\n========================================")
        print("Time:", datetime.now())
        print("Capital:", round(capital, 2))
        print("Open Positions:", list(positions.keys()))
        print("========================================")

        # -------- Monthly Reset --------
        current_month = datetime.now().month
        if current_month != saved_month:
            saved_month = current_month
            month_start_capital = capital
            trading_locked = False
            print("🔄 NEW MONTH — Trading Unlocked")

        # -------- Monthly Loss Lock --------
        if capital <= month_start_capital * (1 - monthly_loss_limit):
            trading_locked = True
            print("🚨 MONTHLY LOSS LIMIT HIT — TRADING LOCKED")

        today = datetime.now().strftime("%Y-%m-%d")

        for symbol, security_id in SYMBOLS.items():

            try:

                data = dhan.intraday_minute_data(
                    security_id=security_id,
                    exchange_segment="NSE_EQ",
                    instrument_type="EQUITY",
                    from_date=today,
                    to_date=today
                )

                if data["status"] != "success":
                    print(symbol, "API Error")
                    continue

                df = pd.DataFrame(data["data"])

                if df.empty or len(df) < 60:
                    print(symbol, "Not enough data")
                    continue

                df["close"] = df["close"].astype(float)
                df["low"] = df["low"].astype(float)

                # Indicators
                df["ema50"] = df["close"].ewm(span=EMA_LENGTH).mean()
                df["bb_mid"] = df["close"].rolling(BB_LENGTH).mean()
                df["bb_std"] = df["close"].rolling(BB_LENGTH).std()
                df["bb_up"] = df["bb_mid"] + BB_STD * df["bb_std"]

                last = df.iloc[-2]
                prev = df.iloc[-3]

                trend = last["close"] > last["ema50"]
                breakout = prev["close"] <= prev["bb_up"] and last["close"] > last["bb_up"]

                print(f"{symbol} | Close: {round(last['close'],2)} | Trend: {trend} | Breakout: {breakout}")

                # =====================================================
                # ENTRY
                # =====================================================

                if symbol not in positions and trend and breakout and not trading_locked:

                    entry = last["close"]
                    stop = df["low"].iloc[-2]
                    risk = entry - stop

                    if risk <= 0:
                        continue

                    risk_amount = capital * risk_per_trade
                    qty = int(risk_amount / risk)

                    if qty > 0:

                        target = entry + TP_MULTIPLE * risk

                        positions[symbol] = {
                            "entry": entry,
                            "stop": stop,
                            "target": target,
                            "qty": qty
                        }

                        msg = f"✅ BUY {symbol} | Entry: {entry} | SL: {stop} | Target: {round(target,2)} | Qty: {qty}"
                        print(msg)
                        logging.info(msg)

                # =====================================================
                # EXIT
                # =====================================================

                if symbol in positions:

                    pos = positions[symbol]
                    current_price = last["close"]

                    # Stop Loss
                    if current_price <= pos["stop"]:

                        pnl = (current_price - pos["entry"]) * pos["qty"]
                        capital += pnl

                        msg = f"❌ SL HIT {symbol} | PnL: {round(pnl,2)} | Capital: {round(capital,2)}"
                        print(msg)
                        logging.info(msg)

                        del positions[symbol]

                    # Target
                    elif current_price >= pos["target"]:

                        pnl = (current_price - pos["entry"]) * pos["qty"]
                        capital += pnl

                        msg = f"🎯 TARGET HIT {symbol} | PnL: {round(pnl,2)} | Capital: {round(capital,2)}"
                        print(msg)
                        logging.info(msg)

                        del positions[symbol]

                time.sleep(0.4)

            except Exception as e:
                print("Error in", symbol, ":", e)
                continue

        time.sleep(60)

    except Exception as main_error:
        print("Main Loop Error:", main_error)
        time.sleep(10)
