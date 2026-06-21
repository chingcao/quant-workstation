# Macro Factor Smoke Design

## Goal

Build a small, deterministic macro factor backtest example that proves the local
research environment can run a realistic quant workflow end to end.

The example should validate:

- Python entrypoint execution from the project-local virtualenv
- `numpy`, `pandas`, and `matplotlib` imports and runtime behavior
- Backtest logic with an explicit one-period signal lag
- File output for tables and charts under `outputs/`
- Pytest coverage for the core behavior

## Scope

This first version stays intentionally small:

- Generate synthetic monthly macro and asset-return data in code
- Convert the macro series into a simple timing signal
- Run a long-risky or long-defensive allocation backtest with no leverage
- Export summary metrics, an equity-curve table, and a PNG chart
- Add focused tests that verify the signal timing and output shape

It does not read external Excel files, connect to Wind, or optimize parameters.

## Components

### Backtest Module

Add `src/backtests/macro_factor_smoke.py` with a small public surface:

- `build_sample_data(periods: int = 120, seed: int = 7) -> pd.DataFrame`
- `run_backtest(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]`
- `write_outputs(metrics: pd.DataFrame, equity_curve: pd.DataFrame) -> Path`
- `main() -> None`

`build_sample_data` will create a deterministic monthly dataset with:

- `date`
- `macro_factor`
- `signal`
- `signal_lagged`
- `risky_return`
- `defensive_return`

The generated returns should preserve a weak but visible relationship between the
lagged macro factor and the next-period risky return so the backtest is not flat
noise.

### Strategy Logic

The strategy rule is intentionally simple:

- If `signal_lagged > 0`, allocate 100% to the risky asset
- Otherwise allocate 100% to the defensive asset

The implementation must lag the signal by one period before applying returns so
the example demonstrates no lookahead bias.

The backtest output should include:

- `strategy_return`
- `benchmark_return`
- `strategy_equity`
- `benchmark_equity`

The benchmark will be buy-and-hold risky asset returns over the same sample.

### Output Artifacts

Write artifacts to `outputs/macro_factor_smoke/`:

- `metrics.csv`
- `equity_curve.csv`
- `equity_curve.png`

`metrics.csv` should contain one row for `strategy` and one row for `benchmark`.
Each row should expose:

- `annual_return`
- `annual_volatility`
- `sharpe`
- `max_drawdown`
- `total_return`

The chart should plot both equity curves on one figure and be written with a
non-interactive Matplotlib backend so it works in the local terminal runtime.

## Testing

Add `tests/test_macro_factor_smoke.py`.

Tests should cover:

- The generated dataset has the expected columns and monthly length
- The first live allocation uses the lagged signal rather than the same-period
  signal
- The backtest returns both metrics and equity-curve tables with stable labels
- `write_outputs` creates the expected files in a temporary output directory

The implementation should be developed with a red-green TDD loop:

1. Write the failing tests
2. Run the targeted pytest command and confirm the expected failure
3. Implement the minimum code to pass
4. Re-run the targeted pytest command

## Verification

Successful completion will be demonstrated by:

- A targeted pytest run for `tests/test_macro_factor_smoke.py`
- A direct module execution via `./.venv/bin/python -m src.backtests.macro_factor_smoke`
- Fresh output files under `outputs/macro_factor_smoke/`

## Assumptions

- The local project virtualenv at `.venv` is the intended Python runtime
- The user wants a smoke-test example first, not a real macro research pipeline
- Writing new files under `src/backtests/`, `tests/`, and `outputs/` is safe
