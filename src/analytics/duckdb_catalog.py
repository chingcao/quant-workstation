from pathlib import Path

import duckdb

ROOT = Path("/Users/caoqingqing/Documents/公司路演材料/quant-workstation")
DEFAULT_DOMESTIC_PARQUET = ROOT / "data" / "processed" / "wind_domestic_macro.parquet"
DEFAULT_OVERSEAS_PARQUET = ROOT / "data" / "processed" / "wind_overseas_macro.parquet"
DEFAULT_RISK_PARITY_PARQUET = (
    ROOT / "data" / "processed" / "parallels_risk_parity_history.parquet"
)
DEFAULT_OUTPUT = ROOT / "data" / "processed" / "quant_workspace.duckdb"


def _ensure_inputs_exist(paths: list[Path]) -> None:
    missing = [path for path in paths if not path.exists()]
    if missing:
        missing_text = ", ".join(str(path) for path in missing)
        raise FileNotFoundError(f"Missing input parquet files: {missing_text}")


def build_catalog(
    output_path: Path = DEFAULT_OUTPUT,
    domestic_path: Path = DEFAULT_DOMESTIC_PARQUET,
    overseas_path: Path = DEFAULT_OVERSEAS_PARQUET,
    risk_parity_path: Path = DEFAULT_RISK_PARITY_PARQUET,
) -> Path:
    _ensure_inputs_exist([domestic_path, overseas_path, risk_parity_path])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(output_path)) as conn:
        conn.execute(f"""
            CREATE OR REPLACE TABLE wind_domestic_macro_raw AS
            SELECT * FROM read_parquet('{domestic_path.as_posix()}')
            """)
        conn.execute(f"""
            CREATE OR REPLACE TABLE wind_overseas_macro_raw AS
            SELECT * FROM read_parquet('{overseas_path.as_posix()}')
            """)
        conn.execute(f"""
            CREATE OR REPLACE TABLE parallels_risk_parity_raw AS
            SELECT * FROM read_parquet('{risk_parity_path.as_posix()}')
            """)

        conn.execute("""
            CREATE OR REPLACE VIEW macro_series AS
            SELECT
              'domestic' AS region,
              source,
              sheet_name,
              series_name,
              date,
              value
            FROM wind_domestic_macro_raw
            UNION ALL
            SELECT
              'overseas' AS region,
              source,
              sheet_name,
              series_name,
              date,
              value
            FROM wind_overseas_macro_raw
            """)
        conn.execute("""
            CREATE OR REPLACE VIEW risk_parity_history AS
            SELECT
              CASE
                WHEN symbol LIKE '%.SH' OR symbol LIKE '%.SZ' OR symbol LIKE '%.GI' THEN 'equity'
                WHEN symbol LIKE '%.CFE' OR lower(display_name) LIKE '%国债%' THEN 'bond'
                WHEN lower(display_name) LIKE '%gold%' OR display_name LIKE '%黄金%' THEN 'commodity'
                ELSE 'other'
              END AS asset_bucket,
              source,
              symbol,
              display_name,
              date,
              value
            FROM parallels_risk_parity_raw
            """)
        conn.execute("""
            CREATE OR REPLACE VIEW all_series AS
            SELECT
              'macro' AS dataset,
              source,
              region || ':' || series_name AS series_key,
              sheet_name || ' / ' || series_name AS series_label,
              date,
              value
            FROM macro_series
            UNION ALL
            SELECT
              'risk_parity' AS dataset,
              source,
              symbol AS series_key,
              display_name AS series_label,
              date,
              value
            FROM risk_parity_history
            """)

        conn.execute("SELECT COUNT(*) FROM all_series").fetchone()

    return output_path


def main() -> None:
    output = build_catalog()
    print(output)


if __name__ == "__main__":
    main()
