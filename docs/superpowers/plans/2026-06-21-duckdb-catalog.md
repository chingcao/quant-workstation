# DuckDB Catalog Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a persistent DuckDB catalog file that unifies the three current bridge outputs behind stable local views.

**Architecture:** Add one focused Python builder module that materializes raw tables from parquet files and publishes a small set of views for macro and market queries. Keep the schema thin so later notebooks and pipelines can query one database file without re-encoding source-specific cleanup rules.

**Tech Stack:** Python, DuckDB, pytest, parquet

---

### Task 1: Define the catalog contract with tests

**Files:**
- Create: `tests/test_duckdb_catalog.py`

- [ ] **Step 1: Write the failing test**

```python
def test_build_catalog_creates_expected_views(tmp_path: Path) -> None:
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_duckdb_catalog.py -q`
Expected: FAIL with missing module or missing builder function.

- [ ] **Step 3: Write minimal implementation**

```python
def build_catalog(...) -> Path:
    ...
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_duckdb_catalog.py -q`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add tests/test_duckdb_catalog.py src/analytics/duckdb_catalog.py
git commit -m "feat: add duckdb unified query catalog"
```

### Task 2: Document and expose the builder

**Files:**
- Create: `docs/duckdb-catalog.md`
- Create: `sql/duckdb_catalog_example.sql`

- [ ] **Step 1: Write the failing documentation expectation**

```text
Need one doc page and one example query file that point to the persistent catalog.
```

- [ ] **Step 2: Add the minimal docs**

```text
Show how to rebuild the database and query the three views.
```

- [ ] **Step 3: Verify the example matches the built schema**

Run: `duckdb data/processed/quant_workspace.duckdb < sql/duckdb_catalog_example.sql`
Expected: query returns rows from the persistent catalog.

- [ ] **Step 4: Commit**

```bash
git add docs/duckdb-catalog.md sql/duckdb_catalog_example.sql
git commit -m "docs: add duckdb catalog usage guide"
```
