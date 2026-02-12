from market_data import fetch_1min_candles

df = fetch_1min_candles(["RELIANCE"])
print(df)
