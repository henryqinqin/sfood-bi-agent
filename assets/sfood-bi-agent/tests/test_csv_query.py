"""Unit tests for csv_query tool."""

import os
import pytest

os.environ["DATA_DIR"] = os.path.join(os.path.dirname(__file__), "..", "data", "csv")


def test_filter_by_store_id():
    from tools.csv_query import csv_query
    result = csv_query.invoke({"filename": "stores.csv", "filters": {"region": "East"}})
    assert isinstance(result, list)
    assert len(result) > 0
    for row in result:
        assert row["region"] == "East"
        assert row["_source"] == "stores.csv"


def test_group_by_region_sum():
    from tools.csv_query import csv_query
    result = csv_query.invoke({
        "filename": "daily_revenue.csv",
        "group_by": ["store_id"],
        "aggregations": {"revenue": "sum"},
        "limit": 10,
    })
    assert isinstance(result, list)
    assert len(result) > 0
    assert "revenue" in result[0]


def test_invalid_filename_raises():
    from tools.csv_query import csv_query
    with pytest.raises(ValueError, match="Invalid filename"):
        csv_query.invoke({"filename": "nonexistent.csv"})
