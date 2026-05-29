"""Unit tests for agent helper functions and role parsing."""

import sys
from pathlib import Path

# Ensure app/ is on path (conftest.py handles this, but explicit for clarity)
APP_DIR = str(Path(__file__).parent.parent / "app")
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)


def test_parse_role_with_prefix():
    from agent import _parse_role
    role, query = _parse_role("ROLE:cfo\nWhat is the margin breakdown?")
    assert role == "cfo"
    assert "margin breakdown" in query


def test_parse_role_without_prefix():
    from agent import _parse_role
    role, query = _parse_role("What is the margin breakdown?")
    assert role == "cfo"  # defaults to cfo
    assert "margin breakdown" in query


def test_parse_role_coo():
    from agent import _parse_role
    role, query = _parse_role("ROLE:COO\nWhich stores have the highest staff turnover?")
    assert role == "coo"
    assert "stores" in query


def test_parse_role_cpo():
    from agent import _parse_role
    role, query = _parse_role("ROLE:cpo\nList suppliers with price spikes.")
    assert role == "cpo"
    assert "suppliers" in query


def test_metric_calculator_zero_revenue():
    from tools.metric_calculator import metric_calculator
    result = metric_calculator.invoke({"operation": "gross_margin_pct", "values": {"revenue": 0, "cost": 100}})
    assert result["value"] == 0.0


def test_metric_calculator_zero_employees():
    from tools.metric_calculator import metric_calculator
    result = metric_calculator.invoke({"operation": "turnover_rate", "values": {"exits": 5, "total_employees": 0}})
    assert result["value"] == 0.0


def test_metric_calculator_zero_inbound():
    from tools.metric_calculator import metric_calculator
    result = metric_calculator.invoke({"operation": "waste_rate", "values": {"waste_qty": 10, "inbound_qty": 0}})
    assert result["value"] == 0.0
