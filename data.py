import yfinance as yf
import pandas as pd

TICKERS = {
    "PETR4": "PETR4.SA",
    "ITUB4": "ITUB4.SA",
    "VALE3": "VALE3.SA",
}

START = "2025-01-01"
END = "2025-12-31"


def fetch_stocks():
    raw = yf.download(
        list(TICKERS.values()),
        start=START,
        end=END,
        auto_adjust=True,
        progress=False,
    )
    close = raw["Close"].copy()
    close.columns = list(TICKERS.keys())
    close = close.dropna(how="all")

    volume = raw["Volume"].copy()
    volume.columns = list(TICKERS.keys())
    volume = volume.dropna(how="all")

    return close, volume


def calc_returns(close: pd.DataFrame) -> pd.DataFrame:
    first = close.iloc[0]
    return (close / first * 100).round(2)


def calc_metrics(close: pd.DataFrame) -> dict:
    metrics = {}
    for col in close.columns:
        s = close[col].dropna()
        if len(s) < 2:
            continue
        daily_ret = s.pct_change().dropna()
        total_ret = float((s.iat[-1] / s.iat[0] - 1) * 100)
        vol = float(daily_ret.std() * (252 ** 0.5) * 100)
        best_day = float(daily_ret.max() * 100)
        worst_day = float(daily_ret.min() * 100)
        metrics[col] = {
            "retorno_total": round(total_ret, 2),
            "preco_inicial": round(float(s.iat[0]), 2),
            "preco_final": round(float(s.iat[-1]), 2),
            "maximo": round(float(s.max()), 2),
            "minimo": round(float(s.min()), 2),
            "volatilidade": round(vol, 2),
            "melhor_dia": round(best_day, 2),
            "pior_dia": round(worst_day, 2),
        }
    return metrics
