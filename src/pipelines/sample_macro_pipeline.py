from pathlib import Path

import pandas as pd

ROOT = Path("/Users/caoqingqing/Documents/公司路演材料/quant-workstation")
RAW = ROOT / "data" / "raw" / "sample_macro.csv"
PROCESSED = ROOT / "data" / "processed" / "sample_macro.parquet"


def main() -> None:
    df = pd.read_csv(RAW, parse_dates=["date"])
    df = df.sort_values(["series", "date"]).reset_index(drop=True)
    PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(PROCESSED, index=False)
    print(PROCESSED)


if __name__ == "__main__":
    main()
