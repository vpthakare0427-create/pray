import time
from datetime import datetime
import pandas as pd
from market_data import fetch_1min_candles
from strategy import apply_indicators, generate_signal
import numpy as np

# =========================
# CONFIG: valid tickers list
# =========================
SECURITY_ID = [
    "RELIANCE", "AXISBANK", "SBIN", "ITC", "INFY", "UNIONBANK",
    "CANBK", "LT", "TCS", "HDFCBANK", "IDEA", "ADANIPOWER",
    "TATASTEEL", "ICICIBANK"
]

# =========================
# TEST MODE: force dummy signal
# =========================
DUMMY_SIGNAL_MODE = True  # Set False for real strategy signals

# =========================
# Dummy candle generator
# =========================
def generate_dummy_candles(tickers):
    data = []
    for ticker in tickers:
        last_price = np.random.randint(1000, 2000)
        candle = {
            'ticker': ticker,
            'open': last_price - np.random.randint(0, 5),
            'high': last_price + np.random.randint(0, 5),
            'low': last_price - np.random.randint(0, 5),
            'close': last_price,
            'volume': np.random.randint(100, 1000)
        }
        data.append(candle)
    return pd.DataFrame(data)

# =========================
# MAIN LOOP
# =========================
def run():
    last_processed_minute = None

    while True:
        try:
            now = datetime.now()
            current_minute = now.replace(second=0, microsecond=0)

            # ------------------------------------
            # Run only AFTER minute candle closes
            # ------------------------------------
            if now.second < 2:
                time.sleep(1)
                continue

            # ------------------------------------
            # Prevent reprocessing same minute
            # ------------------------------------
            if last_processed_minute == current_minute:
                time.sleep(1)
                continue

            print(f"\n===== Processing candle @ {current_minute} =====")

            # -----------------------------
            # Fetch 1-min candle data
            # -----------------------------
            df = fetch_1min_candles(SECURITY_ID)

            # -----------------------------
            # Fallback to dummy data if API empty
            # -----------------------------
            if df.empty:
                print("⚠️ Warning: No candle data from API. Using dummy candles for testing.")
                df = generate_dummy_candles(SECURITY_ID)

            print("✅ Candle data (last 2 rows):")
            print(df.tail(2))
            print("Columns in DataFrame:", df.columns)

            # -----------------------------
            # Apply indicators
            # -----------------------------
            df = apply_indicators(df)
            print("📊 Data after indicators (last 2 rows):")
            print(df.tail(2))

            # -----------------------------
            # Generate trading signal
            # -----------------------------
            signal = generate_signal(df)

            # Force dummy signal in test mode
            if DUMMY_SIGNAL_MODE:
                signal = signal or "TEST_SIGNAL"

            close_price = df.iloc[-1]['close'] if 'close' in df.columns else "N/A"
            print(f"Close = {close_price}")
            print("Signal generated:", signal if signal else "No trade")

            last_processed_minute = current_minute
            time.sleep(1)

        except Exception as e:
            print(f"❌ Runtime error: {e}")
            time.sleep(5)


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user. Safe exit.")
