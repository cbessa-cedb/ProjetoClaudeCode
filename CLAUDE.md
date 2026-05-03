# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the development server (http://127.0.0.1:5000)
python app.py

# Alternatively
flask run
```

There are no tests or linter configurations in this project.

## Architecture

This is a Flask dashboard for Brazilian stock data (PETR4, ITUB4, VALE3) covering 2025, fetched from Yahoo Finance.

**Data flow:**
1. `data.py` — fetches OHLCV data from Yahoo Finance (`yfinance`), computes base-100 cumulative returns and per-ticker summary metrics (total return, volatility, best/worst day, price range).
2. `app.py` — on first request, calls `data.py` and stores results in a module-level `_cache` dict. Three Plotly figures (returns, price, volume) are built server-side and serialized to HTML `<div>` strings via `plotly.offline.plot(..., output_type="div")`. The `/refresh` route clears the cache and re-fetches.
3. `templates/index.html` — single Jinja2 template; receives `charts` (pre-rendered Plotly divs injected with `| safe`) and `metrics` (dict of per-ticker stats). Plotly JS is loaded from CDN, not bundled.

**Key constants to update when extending:**
- `data.py`: `TICKERS` (dict mapping display name → Yahoo ticker), `START`/`END` date strings.
- `app.py`: `COLORS` (dict mapping display name → hex color, must stay in sync with `TICKERS`).
- `templates/index.html`: `card_colors` Jinja variable (same color mapping, duplicated in the template).
