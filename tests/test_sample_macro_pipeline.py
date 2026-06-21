from pathlib import Path

import pandas as pd

ROOT = Path("/Users/caoqingqing/Documents/公司路演材料/quant-workstation")


def test_sample_macro_parquet_exists() -> None:
    target = ROOT / "data" / "processed" / "sample_macro.parquet"
    assert target.exists()


def test_sample_macro_parquet_shape() -> None:
    target = ROOT / "data" / "processed" / "sample_macro.parquet"
    df = pd.read_parquet(target)
    assert df.shape == (6, 3)
    assert sorted(df["series"].unique()) == ["cpi_yoy", "pmi"]
