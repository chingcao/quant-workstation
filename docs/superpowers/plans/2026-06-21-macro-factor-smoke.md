# Macro Factor Smoke Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a deterministic macro factor backtest smoke test that proves the local quant environment can run data generation, signal lagging, backtest computation, chart export, and pytest verification end to end.

**Architecture:** Add one focused backtest module under `src/backtests/` that generates synthetic monthly data, computes a lagged binary allocation signal, produces summary metrics plus an equity curve, and writes CSV/PNG artifacts to `outputs/macro_factor_smoke/`. Keep the surface area intentionally small so the tests exercise core research-runtime behavior without introducing any external data dependency.

**Tech Stack:** Python, numpy, pandas, matplotlib, pytest

---

### Task 1: Define the sample-data and backtest contract with failing tests

**Files:**
- Create: `tests/test_macro_factor_smoke.py`
- Create: `src/backtests/__init__.py`
- Test: `tests/test_macro_factor_smoke.py`

- [ ] **Step 1: Write the failing test for dataset generation and lagged allocation**

```python
from src.backtests.macro_factor_smoke import build_sample_data, run_backtest


def test_build_sample_data_has_expected_columns_and_length() -> None:
    data = build_sample_data(periods=24, seed=7)

    assert list(data.columns) == [
        "date",
        "macro_factor",
        "signal",
        "signal_lagged",
        "risky_return",
        "defensive_return",
    ]
    assert len(data) == 24
    assert data["date"].is_monotonic_increasing


def test_run_backtest_uses_lagged_signal_for_first_live_allocation() -> None:
    data = build_sample_data(periods=12, seed=7)
    metrics, equity = run_backtest(data)

    first_live_row = equity.loc[equity["signal_lagged"].notna()].iloc[0]
    expected_return = (
        first_live_row["risky_return"]
        if first_live_row["signal_lagged"] > 0
        else first_live_row["defensive_return"]
    )

    assert first_live_row["strategy_return"] == expected_return
    assert set(metrics["portfolio"]) == {"strategy", "benchmark"}
```

- [ ] **Step 2: Run the targeted test to verify it fails**

Run: `./.venv/bin/python -m pytest tests/test_macro_factor_smoke.py -q`
Expected: FAIL with `ModuleNotFoundError` or missing `build_sample_data` / `run_backtest`.

- [ ] **Step 3: Add the minimal package marker**

```python
# src/backtests/__init__.py
"""Backtest examples and reusable strategy entrypoints."""
```

- [ ] **Step 4: Re-run the targeted test to confirm it still fails for the missing module implementation**

Run: `./.venv/bin/python -m pytest tests/test_macro_factor_smoke.py -q`
Expected: FAIL with missing `src.backtests.macro_factor_smoke` module or missing exported functions.

- [ ] **Step 5: Commit the red test state**

```bash
git add tests/test_macro_factor_smoke.py src/backtests/__init__.py
git commit -m "test: define macro factor smoke contract"
```

### Task 2: Implement the backtest module until the core tests pass

**Files:**
- Create: `src/backtests/macro_factor_smoke.py`
- Modify: `tests/test_macro_factor_smoke.py`
- Test: `tests/test_macro_factor_smoke.py`

- [ ] **Step 1: Write the failing test for output shape and benchmark columns**

```python
from src.backtests.macro_factor_smoke import build_sample_data, run_backtest


def test_run_backtest_returns_metrics_and_equity_curve_tables() -> None:
    data = build_sample_data(periods=36, seed=11)
    metrics, equity = run_backtest(data)

    assert list(metrics.columns) == [
        "portfolio",
        "annual_return",
        "annual_volatility",
        "sharpe",
        "max_drawdown",
        "total_return",
    ]
    assert [
        "date",
        "signal_lagged",
        "risky_return",
        "defensive_return",
        "strategy_return",
        "benchmark_return",
        "strategy_equity",
        "benchmark_equity",
    ] == list(equity.columns)
    assert len(metrics) == 2
    assert equity["strategy_equity"].iloc[0] == 1.0
    assert equity["benchmark_equity"].iloc[0] == 1.0
```

- [ ] **Step 2: Run the targeted test to verify it fails**

Run: `./.venv/bin/python -m pytest tests/test_macro_factor_smoke.py -q`
Expected: FAIL because `macro_factor_smoke.py` does not exist yet or because `run_backtest` does not yet return the required tables.

- [ ] **Step 3: Write the minimal backtest implementation**

```python
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_DIR = ROOT / "outputs" / "macro_factor_smoke"


def build_sample_data(periods: int = 120, seed: int = 7) -> pd.DataFrame:
    dates = pd.date_range("2014-01-31", periods=periods, freq="M")
    rng = np.random.default_rng(seed)
    macro = np.zeros(periods)
    shocks = rng.normal(0.0, 0.45, periods)
    for idx in range(1, periods):
        macro[idx] = 0.65 * macro[idx - 1] + shocks[idx]
    signal = np.where(macro > 0, 1.0, -1.0)
    signal_lagged = pd.Series(signal).shift(1)
    risky = 0.006 + 0.01 * pd.Series(macro).shift(1).fillna(0.0) + rng.normal(0.0, 0.025, periods)
    defensive = 0.0015 + rng.normal(0.0, 0.004, periods)
    return pd.DataFrame(
        {
            "date": dates,
            "macro_factor": macro,
            "signal": signal,
            "signal_lagged": signal_lagged,
            "risky_return": risky,
            "defensive_return": defensive,
        }
    )


def run_backtest(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    equity = data.loc[:, ["date", "signal_lagged", "risky_return", "defensive_return"]].copy()
    equity["strategy_return"] = np.where(
        equity["signal_lagged"].fillna(0.0) > 0,
        equity["risky_return"],
        equity["defensive_return"],
    )
    equity["benchmark_return"] = equity["risky_return"]
    equity["strategy_equity"] = (1.0 + equity["strategy_return"]).cumprod()
    equity["benchmark_equity"] = (1.0 + equity["benchmark_return"]).cumprod()
    equity.loc[equity.index[0], ["strategy_equity", "benchmark_equity"]] = 1.0
    return build_metrics(equity), equity
```

- [ ] **Step 4: Fill in the metrics helper and CLI entrypoint**

```python
def summarize_portfolio(name: str, returns: pd.Series) -> dict[str, float]:
    clean_returns = returns.fillna(0.0)
    equity = (1.0 + clean_returns).cumprod()
    running_peak = equity.cummax()
    drawdown = equity / running_peak - 1.0
    volatility = clean_returns.std(ddof=0) * np.sqrt(12)
    sharpe = 0.0 if volatility == 0 else clean_returns.mean() * 12 / volatility
    return {
        "portfolio": name,
        "annual_return": equity.iloc[-1] ** (12 / len(clean_returns)) - 1.0,
        "annual_volatility": volatility,
        "sharpe": sharpe,
        "max_drawdown": drawdown.min(),
        "total_return": equity.iloc[-1] - 1.0,
    }


def build_metrics(equity: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        [
            summarize_portfolio("strategy", equity["strategy_return"]),
            summarize_portfolio("benchmark", equity["benchmark_return"]),
        ]
    )


def main() -> None:
    metrics, equity = run_backtest(build_sample_data())
    write_outputs(metrics, equity)
```

- [ ] **Step 5: Run the targeted tests to verify they pass**

Run: `./.venv/bin/python -m pytest tests/test_macro_factor_smoke.py -q`
Expected: PASS for the dataset and backtest contract tests.

- [ ] **Step 6: Commit the green core implementation**

```bash
git add src/backtests/macro_factor_smoke.py tests/test_macro_factor_smoke.py src/backtests/__init__.py
git commit -m "feat: add macro factor smoke backtest"
```

### Task 3: Add output-writing tests, artifact generation, and runtime verification

**Files:**
- Modify: `src/backtests/macro_factor_smoke.py`
- Modify: `tests/test_macro_factor_smoke.py`
- Test: `tests/test_macro_factor_smoke.py`

- [ ] **Step 1: Write the failing test for artifact creation**

```python
from pathlib import Path

from src.backtests.macro_factor_smoke import build_sample_data, run_backtest, write_outputs


def test_write_outputs_creates_metrics_curve_and_chart(tmp_path: Path) -> None:
    metrics, equity = run_backtest(build_sample_data(periods=18, seed=3))
    output_dir = write_outputs(metrics, equity, output_dir=tmp_path)

    assert (output_dir / "metrics.csv").exists()
    assert (output_dir / "equity_curve.csv").exists()
    assert (output_dir / "equity_curve.png").exists()
```

- [ ] **Step 2: Run the targeted test to verify it fails**

Run: `./.venv/bin/python -m pytest tests/test_macro_factor_smoke.py -q`
Expected: FAIL because `write_outputs(..., output_dir=tmp_path)` is not yet implemented with file creation.

- [ ] **Step 3: Implement artifact writing and chart export**

```python
def write_outputs(
    metrics: pd.DataFrame,
    equity_curve: pd.DataFrame,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(output_dir / "metrics.csv", index=False)
    equity_curve.to_csv(output_dir / "equity_curve.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(equity_curve["date"], equity_curve["strategy_equity"], label="Strategy")
    ax.plot(equity_curve["date"], equity_curve["benchmark_equity"], label="Benchmark")
    ax.set_title("Macro Factor Smoke Backtest")
    ax.set_ylabel("Equity")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "equity_curve.png", dpi=150)
    plt.close(fig)
    return output_dir
```

- [ ] **Step 4: Update the CLI to print the output directory**

```python
def main() -> None:
    metrics, equity = run_backtest(build_sample_data())
    output_dir = write_outputs(metrics, equity)
    print(output_dir)
```

- [ ] **Step 5: Run the targeted tests to verify they pass**

Run: `./.venv/bin/python -m pytest tests/test_macro_factor_smoke.py -q`
Expected: PASS with all macro smoke tests green.

- [ ] **Step 6: Run the module as an end-to-end smoke test**

Run: `./.venv/bin/python -m src.backtests.macro_factor_smoke`
Expected: prints `outputs/macro_factor_smoke` path and creates fresh `metrics.csv`, `equity_curve.csv`, and `equity_curve.png`.

- [ ] **Step 7: Commit the output artifact support**

```bash
git add src/backtests/macro_factor_smoke.py tests/test_macro_factor_smoke.py outputs/macro_factor_smoke
git commit -m "test: verify macro factor smoke artifacts"
```
