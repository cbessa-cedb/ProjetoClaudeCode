from flask import Flask, render_template, request
import plotly.graph_objects as go
import plotly.offline as pyo
from data import fetch_stocks, calc_returns, calc_metrics, AVAILABLE_TICKERS, DEFAULT_TICKERS

app = Flask(__name__)

_COLOR_PALETTE = [
    "#2563eb", "#ea580c", "#16a34a", "#9333ea", "#dc2626",
    "#0891b2", "#d97706", "#be185d", "#0d9488", "#854d0e",
]
TICKER_COLORS = {t: _COLOR_PALETTE[i] for i, t in enumerate(AVAILABLE_TICKERS)}
AVAILABLE_YEARS = [2025, 2026]

_cache = {}


def load_data(year: int, tickers: tuple):
    key = (year, tickers)
    if key not in _cache:
        close, volume = fetch_stocks(year, list(tickers))
        _cache[key] = {
            "close": close,
            "volume": volume,
            "returns": calc_returns(close),
            "metrics": calc_metrics(close),
        }
    return _cache[key]


def _fig_to_div(fig):
    return pyo.plot(fig, output_type="div", include_plotlyjs=False)


def build_returns_chart(returns, colors):
    fig = go.Figure()
    for col in returns.columns:
        fig.add_trace(go.Scatter(
            x=returns.index, y=returns[col],
            name=col, line=dict(color=colors[col], width=2),
            hovertemplate="%{x|%d/%m/%Y}<br>Base 100: %{y:.1f}<extra>" + col + "</extra>",
        ))
    fig.update_layout(
        title="Rentabilidade Acumulada (Base 100)",
        xaxis_title="Data", yaxis_title="Base 100",
        hovermode="x unified", template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return _fig_to_div(fig)


def build_price_chart(close, colors):
    fig = go.Figure()
    for col in close.columns:
        fig.add_trace(go.Scatter(
            x=close.index, y=close[col],
            name=col, line=dict(color=colors[col], width=2),
            hovertemplate="%{x|%d/%m/%Y}<br>R$ %{y:.2f}<extra>" + col + "</extra>",
        ))
    fig.update_layout(
        title="Preço de Fechamento (R$)",
        xaxis_title="Data", yaxis_title="Preço (R$)",
        hovermode="x unified", template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return _fig_to_div(fig)


def build_volume_chart(volume, colors):
    fig = go.Figure()
    for col in volume.columns:
        fig.add_trace(go.Bar(
            x=volume.index, y=volume[col],
            name=col, marker_color=colors[col], opacity=0.8,
            hovertemplate="%{x|%d/%m/%Y}<br>Volume: %{y:,.0f}<extra>" + col + "</extra>",
        ))
    fig.update_layout(
        title="Volume Negociado Diário",
        xaxis_title="Data", yaxis_title="Volume",
        barmode="group", template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return _fig_to_div(fig)


def _parse_request(req):
    try:
        year = int(req.args.get("year", 2025))
    except ValueError:
        year = 2025
    if year not in AVAILABLE_YEARS:
        year = AVAILABLE_YEARS[-1]

    selected = [t for t in req.args.getlist("t") if t in AVAILABLE_TICKERS][:3]
    if not selected:
        selected = list(DEFAULT_TICKERS)
    return year, selected


@app.route("/")
def index():
    year, selected = _parse_request(request)
    colors = {t: TICKER_COLORS[t] for t in selected}
    data = load_data(year, tuple(selected))
    charts = {
        "returns": build_returns_chart(data["returns"], colors),
        "price": build_price_chart(data["close"], colors),
        "volume": build_volume_chart(data["volume"], colors),
    }
    return render_template(
        "index.html",
        charts=charts,
        metrics=data["metrics"],
        year=year,
        available_years=AVAILABLE_YEARS,
        available_tickers=list(AVAILABLE_TICKERS.keys()),
        selected_tickers=selected,
        ticker_colors=TICKER_COLORS,
    )


@app.route("/refresh")
def refresh():
    year, selected = _parse_request(request)
    _cache.pop((year, tuple(selected)), None)
    load_data(year, tuple(selected))
    qs = "&".join(f"t={t}" for t in selected)
    return f'<p>Dados de {year} atualizados. <a href="/?year={year}&{qs}">Voltar</a></p>'


if __name__ == "__main__":
    app.run(debug=True)
