# Research Direction

## Working title

Resource-Efficient Cryptocurrency Prediction and Trading Using Quantized Machine Learning

## Motivation

Quantization can reduce model storage and potentially improve inference efficiency, but lower numerical precision may alter forecasts. In a trading pipeline, even a small forecast change can change a discrete Buy, Sell or Hold decision. Financial time series also evolve over time, so calibration choices made on an earlier market period may not remain suitable later.

The project will test these effects empirically rather than assume that quantization improves deployment or preserves decisions.

## Candidate research question

How do quantization precision and calibration-window choices affect forecast quality, trading-decision consistency and CPU inference efficiency across changing BTC market conditions?

This question is provisional. It must be checked against the closest existing papers, preprints and public implementations before being treated as a research contribution.

## Initial hypotheses to test

- Quantization may reduce model size, but latency gains on the target CPU are backend- and operator-dependent.
- Forecast metrics may remain similar while a subset of trading signals changes.
- Calibration-window age or market-regime mismatch may influence low-precision model behaviour.
- The relationship between numerical error and trading outcomes may differ across market periods.

These are hypotheses only. No outcomes are assumed.

## Experimental outline

1. Build and validate a reproducible BTCUSDT 4-hour dataset.
2. Establish naive, ARIMA and FP32 LSTM baselines.
3. Define chronological validation and held-out test periods.
4. Compare FP32 with supported quantized variants, beginning with INT8 PTQ.
5. Vary calibration data windows in a controlled way.
6. Evaluate prediction error, directional performance and signal changes.
7. Backtest signals with explicit fees, slippage and execution assumptions.
8. Benchmark model size, memory use and CPU inference latency under repeatable conditions.
9. Use walk-forward evaluation to examine temporal stability.

## Guardrails

- No random train/test split for time-series evaluation.
- No fitting scalers or calibration parameters using future test observations.
- Do not tune on the final held-out test period.
- Do not infer profitability from directional accuracy.
- Do not claim real-time trading readiness from offline backtests.
- Report unsupported quantization formats rather than simulating their availability.
- Compare with prior work before making novelty claims.

## Open decisions

- Exact chronological split and walk-forward schedule.
- LSTM architecture and training protocol.
- ARIMA specification and selection procedure.
- Quantization backend and supported operator coverage.
- Calibration-window definitions.
- Trading thresholds, fee schedule and slippage model.
- Market-regime definitions and how they will be determined without look-ahead.

These decisions will be recorded in the methodology and experiment log before test evaluation.
