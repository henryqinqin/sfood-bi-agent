"""Integration test — end-to-end agent flow with mocked LLM."""

import asyncio
import logging
import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from langchain_core.messages import AIMessage

os.environ["DATA_DIR"] = os.path.join(os.path.dirname(__file__), "..", "data", "csv")
os.environ["DOCS_DIR"] = os.path.join(os.path.dirname(__file__), "..", "data", "docs")
os.environ["IBD_TESTING"] = "true"

CANNED_RESPONSE = """
**Finding**: Gross margin dropped 14.2% in East region due to negative-margin menu items and supplier cost increases.

**Evidence**:
| Source File | Column | Value | Notes |
|---|---|---|---|
| sales_detail.csv | unit_cost | CNY 18.40 | Item M012 cost exceeds price |
| purchase_orders.csv | unit_price | CNY 48.50/kg | SUP-019 price above contract |

**Root Cause**: Five menu items (M012, M025, M037, M048, M063) are priced below their actual costs following Q3 raw material price increases. Combined loss: approximately CNY 840,000, contributing ~16% of the 12% profit decline.

**Recommendation**: Immediately suspend or reprice M012 and M025. Expected margin recovery: ~5% within 30 days.
"""


@pytest.mark.asyncio
async def test_cfo_question_returns_structured_response(caplog):
    """Full agent flow: CFO margin question → structured Finding/Evidence/Recommendation response."""
    with (
        patch("agent.ChatLiteLLM") as mock_llm_cls,
        patch("agent.create_agent") as mock_create_agent,
    ):
        # Mock LLM
        mock_llm = MagicMock()
        mock_llm_cls.return_value = mock_llm

        # Mock graph
        mock_graph = AsyncMock()
        mock_graph.ainvoke.return_value = {
            "messages": [AIMessage(content=CANNED_RESPONSE)]
        }
        mock_create_agent.return_value = mock_graph

        from agent import SampleAgent

        agent = SampleAgent()

        with caplog.at_level(logging.INFO):
            response = await agent.invoke(
                "ROLE:cfo\nWhich product lines are driving the margin loss?",
                context_id="test-ctx-001",
            )

        assert response.status == "completed"
        assert "Finding" in response.message
        assert "Evidence" in response.message
        assert "Recommendation" in response.message

        # Verify at least one milestone log was emitted
        milestone_logs = [r for r in caplog.records if "M1." in r.message or "M2." in r.message]
        assert len(milestone_logs) >= 1, "Expected at least one milestone log (M1 or M2)"
