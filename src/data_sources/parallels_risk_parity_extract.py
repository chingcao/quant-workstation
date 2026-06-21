from pathlib import Path

import pandas as pd

ROOT = Path("/Users/caoqingqing/Documents/公司路演材料/quant-workstation")
SOURCE_WORKBOOK = Path(
    "/Users/caoqingqing/Documents/parallels share/全天候自动化代码1119/自动化代码/Risk_Parity.xlsm"
)
OUTPUT = ROOT / "data" / "processed" / "parallels_risk_parity_history.parquet"


def _load_symbol_map(workbook_path: Path) -> pd.DataFrame:
    params = pd.read_excel(workbook_path, sheet_name="参数", header=None)
    codes = params.iloc[0, 1:].tolist()
    names = params.iloc[1, 1:].tolist()
    mapping = pd.DataFrame({"symbol": codes, "display_name": names})
    return mapping.dropna(subset=["symbol", "display_name"]).reset_index(drop=True)


def _load_history(workbook_path: Path) -> pd.DataFrame:
    history = pd.read_excel(workbook_path, sheet_name="历史数据", header=0)
    history = history.iloc[1:].copy()
    history["日期"] = pd.to_datetime(history["日期"], errors="coerce")
    history = history.dropna(subset=["日期"])
    return history


def main() -> None:
    symbol_map = _load_symbol_map(SOURCE_WORKBOOK)
    history = _load_history(SOURCE_WORKBOOK)

    long_df = history.melt(
        id_vars=["日期"], var_name="display_name", value_name="value"
    ).rename(columns={"日期": "date"})
    long_df = long_df.dropna(subset=["value"])
    long_df["value"] = pd.to_numeric(long_df["value"], errors="coerce")
    long_df = long_df.dropna(subset=["value"])
    long_df["source"] = "parallels_risk_parity_xlsm"

    normalized = (
        long_df.merge(symbol_map, on="display_name", how="left")
        .dropna(subset=["symbol"])
        .loc[:, ["source", "symbol", "display_name", "date", "value"]]
        .sort_values(["symbol", "date"])
        .reset_index(drop=True)
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    normalized.to_parquet(OUTPUT, index=False)
    print(OUTPUT)
    print(normalized.head(5).to_dict(orient="records"))


if __name__ == "__main__":
    main()
