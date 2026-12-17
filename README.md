# EdgeTrade AI

**Research project:** Resource-Efficient Cryptocurrency Prediction and Trading Using Quantized Machine Learning

EdgeTrade AI investigates whether quantized recurrent neural networks can make useful short-horizon cryptocurrency forecasts under constrained CPU and memory resources, and whether quantization changes the trading decisions produced by a model.

## Research direction

The initial study uses BTC/USDT spot-market data at a 4-hour interval. The first forecasting model is an LSTM, with ARIMA and simple naive forecasts as baselines. The primary comparison is FP32 versus post-training quantization (starting with INT8). Lower precision experiments (such as INT4 and INT2) will be attempted only where the chosen implementation supports them reliably.

A candidate research question is:

> How do quantization precision and calibration-window choices affect forecast quality, trading-decision consistency, and CPU inference efficiency under changing cryptocurrency market conditions?

This is a working question, not a claim of novelty. A literature and code review will be used to refine it before any publication claim is made.

## Initial scope

- Market: Binance Spot BTC/USDT
- Candle interval: 4 hours
- Initial data source: Binance public historical market data
- Forecast target: next-candle log return
- Lookback: 30 completed candles
- Initial model: LSTM
- Baselines: naive forecast and ARIMA
- Initial deployment target: CPU inference
- Quantization: FP32 baseline, then INT8 PTQ; further formats subject to backend support
- Trading evaluation: backtesting only; no live orders

## Research principles

1. Keep raw and processed data separate.
2. Use chronological splits and prevent look-ahead leakage.
3. Fit preprocessing transforms on training data only.
4. Freeze model and experiment settings before evaluating the held-out test period.
5. Include fees and slippage in trading simulations.
6. Report negative and inconclusive results as well as positive results.
7. Measure latency and memory on the same hardware and under repeatable conditions.
8. Do not treat predictive accuracy as proof of trading profitability.

## Repository layout

```text
config/       Experiment configuration
data/         Data documentation; downloaded data is not committed
docs/         Research question, methodology, literature review and experiment log
notebooks/    Exploration and analysis notebooks
src/          Data, features, models, quantization, inference and evaluation code
tests/        Automated tests
results/      Generated experiment outputs (large files excluded from Git)
```

## Getting started

Use Python 3.11 in a virtual environment.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux/macOS:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Current status

**Stage 0 — repository and research setup.** No model results or trading performance claims have been produced yet. The next milestone is reproducible historical-data ingestion, timestamp normalization, data-quality validation and exploratory analysis.

See [the research direction](docs/research_direction.md) and [data notes](data/README.md).

## Disclaimer

This repository is for research and educational purposes. It is not financial advice or an investment recommendation. Backtest results, if produced, do not guarantee future performance.
