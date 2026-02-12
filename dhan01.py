

import time
import pandas as pd
import numpy as np
from datetime import datetime
from dhanhq import dhanhq

# ==============================
# 🔐 DHAN CREDENTIALS
# ==============================
CLIENT_ID = "1106812224"
ACCESS_TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzcwOTcwMTM5LCJpYXQiOjE3NzA4ODM3MzksInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTA2ODEyMjI0In0.0lCVaszmFNL4b__l81NOLEkBuuuogzsWKuJzJuQfhOsZB_I5Uw7kvc50w988QyzPLx1kCNlDItfB2U8JbwY4JA"

dhan = dhanhq(CLIENT_ID, ACCESS_TOKEN)

# ==============================
# STOCK LIST (PUT CORRECT SECURITY IDs)
# ==============================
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

EMA_LENGTH = 50
BB_LENGTH = 20
BB_STD = 2

print("🚀 LIVE ENGINE STARTED")

# ==============================
# LOOP
# ==============================

while True:

    print("\n========================================")
    print("Time:", datetime.now())
    print("========================================")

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
                print(symbol, "API Error:", data)
                continue

            df = pd.DataFrame(data["data"])

            if df.empty or len(df) < 60:
                print(symbol, "Not enough data")
                continue

            df["close"] = df["close"].astype(float)

            # Indicators
            df["ema50"] = df["close"].ewm(span=EMA_LENGTH).mean()
            df["bb_mid"] = df["close"].rolling(BB_LENGTH).mean()
            df["bb_std"] = df["close"].rolling(BB_LENGTH).std()
            df["bb_up"] = df["bb_mid"] + BB_STD * df["bb_std"]

            last = df.iloc[-2]

            trend = last["close"] > last["ema50"]
            breakout = last["close"] > last["bb_up"]

            print(f"{symbol} | Close: {round(last['close'],2)} | Trend: {trend} | Breakout: {breakout}")

        except Exception as e:
            print("Error in", symbol, ":", e)

        time.sleep(0.5)

    time.sleep(60)
