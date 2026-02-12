import pandas as pd
from config import (
    EMA_TRIGGER,
    EMA_TREND,
    BB_LENGTH,
    BB_STD,
)


def apply_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df["ema_trigger"] = df["close"].ewm(span=EMA_TRIGGER, adjust=False).mean()
    df["ema_trend"] = df["close"].ewm(span=EMA_TREND, adjust=False).mean()

    df["bb_mid"] = df["close"].rolling(BB_LENGTH).mean()
    df["bb_std"] = df["close"].rolling(BB_LENGTH).std()
    df["bb_upper"] = df["bb_mid"] + BB_STD * df["bb_std"]

    return df


def generate_signal(df: pd.DataFrame):
    # ---- SAFETY CHECK ----
    if len(df) < max(EMA_TREND, BB_LENGTH) + 2:
        return None

    last = df.iloc[-1]
    prev = df.iloc[-2]

    # -------------------------------------------------
    # CLOSED 1-MINUTE CANDLE CHECK
    # -------------------------------------------------
    now_floor = pd.Timestamp.now().floor("min")

    # If last candle is still forming, skip
    if last.name >= now_floor:
        return None

    # -------------------------------------------------
    # ENTRY LOGIC (UNCHANGED STRATEGY)
    # -------------------------------------------------
    if (
        last.close > last.bb_upper              # BB breakout
        and last.close > last.ema_trigger       # above EMA trigger
        and last.ema_trigger > last.ema_trend   # trend filter
        and prev.close <= prev.bb_upper         # fresh breakout
    ):
        return "BUY"

    return None
