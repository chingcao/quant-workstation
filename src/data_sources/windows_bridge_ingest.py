from pathlib import Path

import pandas as pd

ROOT = Path("/Users/caoqingqing/Documents/公司路演材料/quant-workstation")
INPUT = ROOT / "data" / "external" / "windows_bridge_sample.csv"
OUTPUT = ROOT / "data" / "processed" / "windows_bridge_sample.parquet"
REQUIRED_COLUMNS = ["source", "symbol", "field", "date", "value"]


def main() -> None:
    df = pd.read_csv(INPUT)
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    df["date"] = pd.to_datetime(df["date"])
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUTPUT, index=False)
    print(OUTPUT)


if __name__ == "__main__":
    main()
