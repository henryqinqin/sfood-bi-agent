"""Unit tests for metric_calculator tool."""

import pytest


def test_gross_margin_pct():
    from tools.metric_calculator import metric_calculator
    result = metric_calculator.invoke({"operation": "gross_margin_pct", "values": {"revenue": 100.0, "cost": 70.0}})
    assert result["metric"] == "gross_margin_pct"
    assert abs(result["value"] - 30.0) < 0.01
    assert result["unit"] == "%"


def test_turnover_rate():
    from tools.metric_calculator import metric_calculator
    result = metric_calculator.invoke({"operation": "turnover_rate", "values": {"exits": 4, "total_employees": 10}})
    assert result["metric"] == "turnover_rate"
    assert abs(result["value"] - 40.0) < 0.01


def test_waste_rate():
    from tools.metric_calculator import metric_calculator
    result = metric_calculator.invoke({"operation": "waste_rate", "values": {"waste_qty": 25.0, "inbound_qty": 100.0}})
    assert result["metric"] == "waste_rate"
    assert abs(result["value"] - 25.0) < 0.01


def test_invalid_operation_raises():
    from tools.metric_calculator import metric_calculator
    with pytest.raises(ValueError, match="Unknown operation"):
        metric_calculator.invoke({"operation": "flying_pigs", "values": {}})
