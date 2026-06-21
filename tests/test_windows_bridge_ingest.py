from pathlib import Path

import pandas as pd

ROOT = Path("/Users/caoqingqing/Documents/公司路演材料/quant-workstation")


def test_windows_bridge_parquet_exists() -> None:
    target = ROOT / "data" / "processed" / "windows_bridge_sample.parquet"
    assert target.exists()


def test_windows_bridge_columns() -> None:
    target = ROOT / "data" / "processed" / "windows_bridge_sample.parquet"
    df = pd.read_parquet(target)
    assert df.columns.tolist() == ["source", "symbol", "field", "date", "value"]
    assert len(df) >= 1
