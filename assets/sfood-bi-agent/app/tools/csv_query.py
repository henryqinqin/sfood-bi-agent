"""CSV Query Tool — pandas-based tool for filtering, grouping, and aggregating CSV data files."""

import logging
import os
from typing import Any

import pandas as pd
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

VALID_FILES = {
    "stores.csv",
    "daily_revenue.csv",
    "sales_detail.csv",
    "menu_items.csv",
    "purchase_orders.csv",
    "suppliers.csv",
    "inventory_flow.csv",
    "employees.csv",
    "customer_reviews.csv",
    "marketing_campaigns.csv",
}

_DATA_DIR = os.environ.get("DATA_DIR", os.path.join(os.path.dirname(__file__), "..", "..", "data", "csv"))
_cache: dict[str, pd.DataFrame] = {}


def _load_csv(filename: str) -> pd.DataFrame:
    if filename not in VALID_FILES:
        raise ValueError(f"Invalid filename '{filename}'. Must be one of: {sorted(VALID_FILES)}")
    if filename not in _cache:
        path = os.path.join(_DATA_DIR, filename)
        _cache[filename] = pd.read_csv(path)
        logger.info("Loaded CSV file: %s (%d rows)", filename, len(_cache[filename]))
    return _cache[filename]


def load_all_csvs() -> dict[str, int]:
    """Load all CSV files and return a dict of filename -> row count."""
    results = {}
    for fname in VALID_FILES:
        try:
            df = _load_csv(fname)
            results[fname] = len(df)
        except Exception as exc:
            logger.warning("Could not load %s: %s", fname, exc)
    return results


@tool
def csv_query(
    filename: str,
    filters: dict | None = None,
    group_by: list[str] | None = None,
    aggregations: dict[str, str] | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    """Query a CSV data file with optional filtering, grouping, and aggregation.

    Args:
        filename: One of the 10 data files (e.g. 'stores.csv', 'daily_revenue.csv').
        filters: Dict of column -> value (or list of values) to filter rows.
                 Example: {"region": "East"} or {"store_id": ["SH-001", "SH-002"]}
        group_by: List of columns to group by for aggregation.
        aggregations: Dict of column -> aggregation function ('sum', 'mean', 'count', 'min', 'max').
                      Example: {"revenue": "sum", "traffic": "mean"}
        limit: Maximum number of rows to return (default 100).

    Returns:
        List of records as dicts, with source file cited.
    """
    df = _load_csv(filename)

    if filters:
        for col, val in filters.items():
            if col not in df.columns:
                continue
            if isinstance(val, list):
                df = df[df[col].isin(val)]
            else:
                df = df[df[col] == val]

    if group_by and aggregations:
        valid_group = [c for c in group_by if c in df.columns]
        valid_agg = {c: fn for c, fn in aggregations.items() if c in df.columns}
        if valid_group and valid_agg:
            df = df.groupby(valid_group).agg(valid_agg).reset_index()

    df = df.head(limit)
    records = df.where(pd.notnull(df), None).to_dict(orient="records")
    for r in records:
        r["_source"] = filename
    return records
