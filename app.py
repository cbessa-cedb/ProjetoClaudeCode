from flask import Flask, render_template
import plotly.graph_objects as go
import plotly.offline as pyo
from data import fetch_stocks, calc_returns, calc_metrics

app = Flask(__name__)

COLORS = {"PETR4": "#2563eb", "ITUB4": "#ea580c", "VALE3": "#16a34a"}

_cache = {}


def load_data():
    if "metrics" not in _cache:
        _cache.clear()
        close, volume = fetch_stocks()
        _cache["close"] = close
        _cache["volume"] = volume
        _cache["returns"] = calc_returns(close)
        _cache["metrics"] = calc_metrics(close)
    return _cache


def _fig_to_div(fig):
    return pyo.plot(fig, output_type="div", include_plotlyjs=False)


def build_returns_chart(returns):
    fig = go.Figure()
    for col in returns.columns:
        fig.add_trace(go.Scatter(
            x=returns.index, y=returns[col],
            name=col, line=dict(color=COLORS[col], width=2),
            hovertemplate="%{x|%d/%m/%Y}<br>Base 100: %{y:.1f}<extra>" + col + "</extra>",
        ))
    fig.update_layout(
        title="Rentabilidade Acumulada (Base 100)",
        xaxis_title="Data", yaxis_title="Base 100",
        hovermode="x unified", template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return _fig_to_div(fig)


def build_price_chart(close):
    fig = go.Figure()
    for col in close.columns:
        fig.add_trace(go.Scatter(
            x=close.index, y=close[col],
            name=col, line=dict(color=COLORS[col], width=2),
            hovertemplate="%{x|%d/%m/%Y}<br>R$ %{y:.2f}<extra>" + col + "</extra>",
        ))
    fig.update_layout(
        title="Preço de Fechamento (R$)",
        xaxis_title="Data", yaxis_title="Preço (R$)",
        hovermode="x unified", template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return _fig_to_div(fig)


def build_volume_chart(volume):
    fig = go.Figure()
    for col in volume.columns:
        fig.add_trace(go.Bar(
            x=volume.index, y=volume[col],
            name=col, marker_color=COLORS[col], opacity=0.8,
            hovertemplate="%{x|%d/%m/%Y}<br>Volume: %{y:,.0f}<extra>" + col + "</extra>",
        ))
    fig.update_layout(
        title="Volume Negociado Diário",
        xaxis_title="Data", yaxis_title="Volume",
        barmode="group", template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return _fig_to_div(fig)


@app.route("/")
def index():
    data = load_data()
    charts = {
        "returns": build_returns_chart(data["returns"]),
        "price": build_price_chart(data["close"]),
        "volume": build_volume_chart(data["volume"]),
    }
    return render_template("index.html", charts=charts, metrics=data["metrics"])


@app.route("/refresh")
def refresh():
    _cache.clear()
    load_data()
    return '<p>Dados atualizados. <a href="/">Voltar</a></p>'


if __name__ == "__main__":
    app.run(debug=True)
