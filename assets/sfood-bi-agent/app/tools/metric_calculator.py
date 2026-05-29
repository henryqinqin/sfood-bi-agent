"""Metric Calculator Tool — derived metric computation for restaurant chain analytics."""

from langchain_core.tools import tool


@tool
def metric_calculator(operation: str, values: dict) -> dict:
    """Compute derived analytical metrics for restaurant chain data.

    Supported operations:
    - gross_margin_pct: Requires 'revenue' (float) and 'cost' (float).
      Returns gross margin as percentage.
    - turnover_rate: Requires 'exits' (int) and 'total_employees' (int).
      Returns annualised turnover rate as percentage.
    - waste_rate: Requires 'waste_qty' (float) and 'inbound_qty' (float).
      Returns waste rate as percentage of inbound.

    Args:
        operation: One of 'gross_margin_pct', 'turnover_rate', 'waste_rate'.
        values: Dict with required numeric inputs for the operation.

    Returns:
        Dict with 'metric', 'value', 'unit', and 'inputs' keys.

    Raises:
        ValueError: If operation is unknown or required inputs are missing.
    """
    if operation == "gross_margin_pct":
        revenue = float(values.get("revenue", 0))
        cost = float(values.get("cost", 0))
        if revenue == 0:
            result = 0.0
        else:
            result = round((revenue - cost) / revenue * 100, 2)
        return {"metric": "gross_margin_pct", "value": result, "unit": "%", "inputs": values}

    elif operation == "turnover_rate":
        exits = float(values.get("exits", 0))
        total = float(values.get("total_employees", 1))
        if total == 0:
            result = 0.0
        else:
            result = round(exits / total * 100, 2)
        return {"metric": "turnover_rate", "value": result, "unit": "%", "inputs": values}

    elif operation == "waste_rate":
        waste = float(values.get("waste_qty", 0))
        inbound = float(values.get("inbound_qty", 1))
        if inbound == 0:
            result = 0.0
        else:
            result = round(waste / inbound * 100, 2)
        return {"metric": "waste_rate", "value": result, "unit": "%", "inputs": values}

    else:
        raise ValueError(
            f"Unknown operation '{operation}'. "
            "Supported: 'gross_margin_pct', 'turnover_rate', 'waste_rate'."
        )
