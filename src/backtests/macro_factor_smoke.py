import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MPL_CONFIG_DIR = ROOT / ".runtime" / "matplotlib"
MPL_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPL_CONFIG_DIR))

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt

OUTPUT_DIR = ROOT / "outputs" / "macro_factor_smoke"
PERIODS_PER_YEAR = 12


def build_sample_data(periods: int = 120, seed: int = 7) -> pd.DataFrame:
    if periods < 2:
        raise ValueError("periods must be at least 2")

    rng = np.random.default_rng(seed)
    macro_factor = np.empty(periods)
    macro_factor[0] = rng.normal()
    for index in range(1, periods):
        macro_factor[index] = 0.75 * macro_factor[index - 1] + rng.normal(scale=0.7)

    signal = np.where(macro_factor > 0, 1.0, -1.0)
    signal_lagged = pd.Series(signal).shift(1).to_numpy()
    predictive_signal = np.nan_to_num(signal_lagged)

    return pd.DataFrame(
        {
            "date": pd.date_range("2016-01-31", periods=periods, freq="ME"),
            "macro_factor": macro_factor,
            "signal": signal,
            "signal_lagged": signal_lagged,
            "risky_return": (
                0.006 + 0.012 * predictive_signal + rng.normal(0, 0.04, periods)
            ),
            "defensive_return": rng.normal(0.0025, 0.006, periods),
        }
    )


def run_backtest(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    equity_curve = data.loc[
        :, ["date", "signal_lagged", "risky_return", "defensive_return"]
    ].copy()
    equity_curve["strategy_return"] = np.where(
        equity_curve["signal_lagged"] > 0,
        equity_curve["risky_return"],
        equity_curve["defensive_return"],
    )
    equity_curve["benchmark_return"] = equity_curve["risky_return"]
    equity_curve.loc[equity_curve.index[0], ["strategy_return", "benchmark_return"]] = 0.0
    equity_curve["strategy_equity"] = (1 + equity_curve["strategy_return"]).cumprod()
    equity_curve["benchmark_equity"] = (1 + equity_curve["benchmark_return"]).cumprod()
    equity_curve.loc[equity_curve.index[0], ["strategy_equity", "benchmark_equity"]] = 1.0

    metrics = pd.DataFrame(
        [
            _calculate_metrics("strategy", equity_curve["strategy_return"]),
            _calculate_metrics("benchmark", equity_curve["benchmark_return"]),
        ]
    )
    return metrics, equity_curve.reset_index(drop=True)


def write_outputs(
    metrics: pd.DataFrame,
    equity_curve: pd.DataFrame,
    output_dir: Path = OUTPUT_DIR,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(output_dir / "metrics.csv", index=False)
    equity_curve.to_csv(output_dir / "equity_curve.csv", index=False)

    figure, axis = plt.subplots(figsize=(10, 5.5))
    axis.plot(
        equity_curve["date"], equity_curve["strategy_equity"], label="Macro strategy"
    )
    axis.plot(
        equity_curve["date"],
        equity_curve["benchmark_equity"],
        label="Risky benchmark",
        alpha=0.8,
    )
    axis.set(title="Macro Factor Smoke Backtest", ylabel="Growth of 1.0")
    axis.grid(alpha=0.25)
    axis.legend()
    figure.tight_layout()
    figure.savefig(output_dir / "equity_curve.png", dpi=160)
    plt.close(figure)
    return output_dir


def main() -> None:
    metrics, equity_curve = run_backtest(build_sample_data())
    output_dir = write_outputs(metrics, equity_curve)
    print(output_dir)


def _calculate_metrics(portfolio: str, returns: pd.Series) -> dict[str, float | str]:
    equity = (1 + returns).cumprod()
    years = len(returns) / PERIODS_PER_YEAR
    annual_return = equity.iloc[-1] ** (1 / years) - 1
    annual_volatility = returns.std(ddof=0) * np.sqrt(PERIODS_PER_YEAR)
    sharpe = (
        returns.mean() / returns.std(ddof=0) * np.sqrt(PERIODS_PER_YEAR)
        if annual_volatility > 0
        else np.nan
    )
    drawdown = equity / equity.cummax() - 1
    return {
        "portfolio": portfolio,
        "annual_return": annual_return,
        "annual_volatility": annual_volatility,
        "sharpe": sharpe,
        "max_drawdown": drawdown.min(),
        "total_return": equity.iloc[-1] - 1,
    }


if __name__ == "__main__":
    main()
