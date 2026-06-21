from pathlib import Path

import duckdb

from src.analytics.duckdb_catalog import build_catalog

ROOT = Path("/Users/caoqingqing/Documents/公司路演材料/quant-workstation")


def test_build_catalog_creates_expected_views(tmp_path: Path) -> None:
    output = tmp_path / "quant_workspace.duckdb"

    result = build_catalog(output_path=output)

    assert result == output
    assert output.exists()

    with duckdb.connect(str(output)) as conn:
        views = {row[0] for row in conn.execute("""
                SELECT table_name
                FROM information_schema.views
                WHERE table_schema = 'main'
                """).fetchall()}
        assert {"macro_series", "risk_parity_history", "all_series"} <= views


def test_macro_and_risk_parity_views_expose_expected_data(tmp_path: Path) -> None:
    output = tmp_path / "quant_workspace.duckdb"
    build_catalog(output_path=output)

    with duckdb.connect(str(output)) as conn:
        regions = {
            row[0]
            for row in conn.execute(
                "SELECT DISTINCT region FROM macro_series ORDER BY region"
            ).fetchall()
        }
        assert regions == {"domestic", "overseas"}

        symbols = {row[0] for row in conn.execute("""
                SELECT DISTINCT symbol
                FROM risk_parity_history
                ORDER BY symbol
                LIMIT 20
                """).fetchall()}
        assert "000300.SH" in symbols

        all_series_columns = [
            row[1] for row in conn.execute("PRAGMA table_info('all_series')").fetchall()
        ]
        assert all_series_columns == [
            "dataset",
            "source",
            "series_key",
            "series_label",
            "date",
            "value",
        ]
