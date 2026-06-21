from pathlib import Path

from src.backtests.macro_factor_smoke import build_sample_data, run_backtest, write_outputs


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
    assert list(equity.columns) == [
        "date",
        "signal_lagged",
        "risky_return",
        "defensive_return",
        "strategy_return",
        "benchmark_return",
        "strategy_equity",
        "benchmark_equity",
    ]
    assert len(metrics) == 2
    assert equity["strategy_equity"].iloc[0] == 1.0
    assert equity["benchmark_equity"].iloc[0] == 1.0


def test_write_outputs_creates_metrics_curve_and_chart(tmp_path: Path) -> None:
    metrics, equity = run_backtest(build_sample_data(periods=18, seed=3))
    output_dir = write_outputs(metrics, equity, output_dir=tmp_path)

    assert (output_dir / "metrics.csv").exists()
    assert (output_dir / "equity_curve.csv").exists()
    assert (output_dir / "equity_curve.png").exists()
