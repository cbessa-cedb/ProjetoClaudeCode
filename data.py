import datetime
import yfinance as yf
import pandas as pd

AVAILABLE_TICKERS = {
    "PETR4": "PETR4.SA",
    "ITUB4": "ITUB4.SA",
    "VALE3": "VALE3.SA",
    "BBDC4": "BBDC4.SA",
    "BBAS3": "BBAS3.SA",
    "ABEV3": "ABEV3.SA",
    "WEGE3": "WEGE3.SA",
    "RENT3": "RENT3.SA",
    "GGBR4": "GGBR4.SA",
    "SUZB3": "SUZB3.SA",
}

DEFAULT_TICKERS = ["PETR4", "ITUB4", "VALE3"]


def fetch_stocks(year: int, tickers: list):
    start = f"{year}-01-01"
    today = datetime.date.today()
    end = today.strftime("%Y-%m-%d") if year >= today.year else f"{year}-12-31"

    yahoo_tickers = [AVAILABLE_TICKERS[t] for t in tickers]

    if len(yahoo_tickers) == 1:
        raw = yf.download(yahoo_tickers[0], start=start, end=end, auto_adjust=True, progress=False)
        close = raw[["Close"]].rename(columns={"Close": tickers[0]})
        volume = raw[["Volume"]].rename(columns={"Volume": tickers[0]})
    else:
        raw = yf.download(yahoo_tickers, start=start, end=end, auto_adjust=True, progress=False)
        close = raw["Close"].copy()
        close.columns = tickers
        volume = raw["Volume"].copy()
        volume.columns = tickers

    close = close.dropna(how="all")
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
