from pathlib import Path

import pandas as pd

ROOT = Path("/Users/caoqingqing/Documents/公司路演材料/quant-workstation")


def test_parallels_risk_parity_parquet_exists() -> None:
    target = ROOT / "data" / "processed" / "parallels_risk_parity_history.parquet"
    assert target.exists()


def test_parallels_risk_parity_schema() -> None:
    target = ROOT / "data" / "processed" / "parallels_risk_parity_history.parquet"
    df = pd.read_parquet(target)
    assert df.columns.tolist() == [
        "source",
        "symbol",
        "display_name",
        "date",
        "value",
    ]
    assert len(df) >= 1
    assert "000300.SH" in df["symbol"].unique()
