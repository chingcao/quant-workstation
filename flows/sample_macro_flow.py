from pathlib import Path

import pandas as pd
from prefect import flow, task
from prefect.testing.utilities import prefect_test_harness

ROOT = Path("/Users/caoqingqing/Documents/公司路演材料/quant-workstation")
RAW = ROOT / "data" / "raw" / "sample_macro.csv"
OUTPUT = ROOT / "outputs" / "sample_macro_summary.csv"


@task
def read_macro() -> pd.DataFrame:
    return pd.read_csv(RAW, parse_dates=["date"])


@task
def summarize(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("series", as_index=False)
        .agg(avg_value=("value", "mean"), latest_date=("date", "max"))
        .sort_values("series")
    )


@task
def write_summary(df: pd.DataFrame) -> Path:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT, index=False)
    return OUTPUT


@flow(name="sample-macro-flow")
def sample_macro_flow() -> str:
    df = read_macro()
    summary = summarize(df)
    output_path = write_summary(summary)
    return str(output_path)


if __name__ == "__main__":
    with prefect_test_harness():
        print(sample_macro_flow())
