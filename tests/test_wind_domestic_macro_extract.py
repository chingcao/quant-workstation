from pathlib import Path

import pandas as pd

ROOT = Path("/Users/caoqingqing/Documents/公司路演材料/quant-workstation")


def test_wind_domestic_macro_parquet_exists() -> None:
    target = ROOT / "data" / "processed" / "wind_domestic_macro.parquet"
    assert target.exists()


def test_wind_domestic_macro_schema() -> None:
    target = ROOT / "data" / "processed" / "wind_domestic_macro.parquet"
    df = pd.read_parquet(target)
    assert df.columns.tolist() == [
        "source",
        "sheet_name",
        "series_name",
        "date",
        "value",
    ]
    assert len(df) >= 1
    assert "GDP同比" in df["sheet_name"].unique()
