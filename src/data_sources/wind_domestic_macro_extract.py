from pathlib import Path

import pandas as pd

ROOT = Path("/Users/caoqingqing/Documents/公司路演材料/quant-workstation")
SOURCE_WORKBOOK = Path(
    "/Users/caoqingqing/Documents/parallels share/宏观 - 国内市场.xlsx"
)
OUTPUT = ROOT / "data" / "processed" / "wind_domestic_macro.parquet"


def extract_sheet(workbook_path: Path, sheet_name: str) -> pd.DataFrame:
    raw = pd.read_excel(workbook_path, sheet_name=sheet_name, header=None)
    if raw.empty or len(raw) < 3:
        return pd.DataFrame(
            columns=["source", "sheet_name", "series_name", "date", "value"]
        )

    header = raw.iloc[1].tolist()
    data = raw.iloc[2:].copy()
    data.columns = header
    if "日期" not in data.columns:
        return pd.DataFrame(
            columns=["source", "sheet_name", "series_name", "date", "value"]
        )

    data["日期"] = pd.to_datetime(data["日期"], errors="coerce")
    data = data.dropna(subset=["日期"])

    long_df = data.melt(
        id_vars=["日期"], var_name="series_name", value_name="value"
    ).rename(columns={"日期": "date"})
    long_df = long_df.dropna(subset=["value"])
    long_df["value"] = pd.to_numeric(long_df["value"], errors="coerce")
    long_df = long_df.dropna(subset=["value"])
    long_df["source"] = "wind_domestic_macro_xlsx"
    long_df["sheet_name"] = sheet_name
    return long_df.loc[:, ["source", "sheet_name", "series_name", "date", "value"]]


def main() -> None:
    workbook = pd.ExcelFile(SOURCE_WORKBOOK)
    frames = [extract_sheet(SOURCE_WORKBOOK, sheet) for sheet in workbook.sheet_names]
    normalized = (
        pd.concat(frames, ignore_index=True)
        .sort_values(["sheet_name", "series_name", "date"])
        .reset_index(drop=True)
    )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    normalized.to_parquet(OUTPUT, index=False)
    print(OUTPUT)
    print(normalized.head(5).to_dict(orient="records"))


if __name__ == "__main__":
    main()
