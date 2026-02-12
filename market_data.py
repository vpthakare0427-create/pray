import time
import pandas as pd
import numpy as np
from datetime import datetime
from dhanhq import dhanhq

# ================= CONFIG =================

CLIENT_ID = "1106812224"
ACCESS_TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzcwOTcwMTM5LCJpYXQiOjE3NzA4ODM3MzksInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTA2ODEyMjI0In0.0lCVaszmFNL4b__l81NOLEkBuuuogzsWKuJzJuQfhOsZB_I5Uw7kvc50w988QyzPLx1kCNlDItfB2U8JbwY4JA"

TIMEFRAME = "15T"
FETCH_INTERVAL_SECONDS = 120   # Avoid rate limit

dhan = dhanhq(CLIENT_ID, ACCESS_TOKEN)

SYMBOLS = {
    "RELIANCE": "2885",
    "HDFCBANK": "1333",
    "ICICIBANK": "4963",
}

print("\n🚀 STABLE 15M LIVE ENGINE STARTED")
print("=====================================")

# ================= FUNCTION =================

def build_dataframe(api_data):

    d = api_data["data"]

    if not d or "startTime" not in d:
        return None

    df = pd.DataFrame({
        "datetime": pd.to_datetime(d["startTime"]),
        "open": d["open"],
        "high": d["high"],
        "low": d["low"],
        "close": d["close"],
        "volume": d["volume"],
    })

    df.set_index("datetime", inplace=True)
    df["close"] = df["close"].astype(float)

    return df

# ================= LOOP =================

while True:

    now = datetime.now()
    today = now.strftime("%Y-%m-%d")

    print(f"\n⏱ HEARTBEAT: {now.strftime('%H:%M:%S')}")

    for symbol, security_id in SYMBOLS.items():

        try:
            data = dhan.intraday_minute_data(
                security_id=security_id,
                exchange_segment="NSE_EQ",
                instrument_type="EQUITY",
                interval=1,
                from_date=today,
                to_date=today
            )

            if data.get("status") != "success":
                print(symbol, "❌ API FAIL:", data["remarks"]["error_type"])
                time.sleep(1)  # throttle
                continue

            df = build_dataframe(data)

            if df is None or df.empty:
                print(symbol, "⚠ No data")
                continue

            # RESAMPLE TO 15 MIN
            df_15 = df["close"].resample(TIMEFRAME).last().dropna()

            if len(df_15) < 2:
                print(symbol, "⌛ Waiting 15m candle")
                continue

            last_candle_time = df_15.index[-2]
            last_price = round(df_15.iloc[-2], 2)

            print(f"{symbol} | 15m: {last_candle_time} | Price: {last_price}")

            time.sleep(1)  # throttle between symbols

        except Exception as e:
            print(symbol, "ERROR:", e)

    print("=====================================")

    time.sleep(FETCH_INTERVAL_SECONDS)
