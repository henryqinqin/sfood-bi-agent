import logging
import re
import time
from dataclasses import dataclass
from typing import AsyncGenerator, Literal, Sequence

from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain_core.messages import HumanMessage
from langchain_core.tools import BaseTool
from langchain_litellm import ChatLiteLLM
from langgraph.checkpoint.memory import InMemorySaver
from opentelemetry import trace
from sap_cloud_sdk.agent_decorators import agent_config, agent_model, prompt_section

from prompts import get_domain_prompt
from tools import ALL_TOOLS, load_all_csvs

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

THREAD_TTL_SECONDS = 3600


@agent_model(
    key="config.model",
    label="LLM Model",
    description="The language model powering this agent",
)
def get_model_name() -> str:
    return "sap/anthropic--claude-4.5-sonnet"


@agent_config(
    key="config.temperature",
    label="LLM Temperature",
    description="Controls randomness of responses (0.0 = deterministic, 1.0 = creative)",
)
def get_temperature() -> float:
    return 0.0


@prompt_section(
    key="prompts.system",
    label="System Prompt",
    description="Base instructions; the domain prompt (CFO/COO/CPO) is injected at runtime.",
    validation={"format": "markdown", "max_length": 5000},
)
def get_system_prompt() -> str:
    return (
        "You are a restaurant chain business intelligence analyst for S.Food Group. "
        "Your domain-specific instructions are provided at runtime based on the executive role. "
        "Always cite your data sources and never fabricate values."
    )


@dataclass
class AgentResponse:
    status: Literal["input_required", "completed", "error"]
    message: str


def _parse_role(query: str) -> tuple[str, str]:
    """Extract optional ROLE:<value> prefix from query.

    Returns (role, cleaned_query).
    """
    match = re.match(r"^ROLE:\s*(\w+)\s*\n?(.*)", query, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).lower(), match.group(2).strip()
    return "cfo", query


class SampleAgent:
    SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

    def __init__(self):
        self.llm = ChatLiteLLM(model=get_model_name(), temperature=get_temperature())
        self._checkpointer = InMemorySaver()
        self._last_active: dict[str, float] = {}
        self._summarization_middleware = SummarizationMiddleware(
            model=self.llm,
            trigger=("tokens", 100_000),
        )
        self._data_loaded = False

    def _touch(self, thread_id: str) -> None:
        now = time.monotonic()
        expired = [tid for tid, ts in list(self._last_active.items()) if now - ts > THREAD_TTL_SECONDS]
        for tid in expired:
            self._checkpointer.delete_thread(tid)
            del self._last_active[tid]
            logger.info("Evicted inactive thread: %s", tid)
        self._last_active[thread_id] = now

    def _ensure_data_loaded(self) -> None:
        """M1: Data ingestion — load and validate all CSV files."""
        if self._data_loaded:
            return
        with tracer.start_as_current_span("sfood.m1.data_ingestion"):
            try:
                counts = load_all_csvs()
                loaded = len(counts)
                logger.info("M1.achieved: data ingestion complete — %d CSV files indexed: %s", loaded, counts)
                self._data_loaded = True
            except Exception as exc:
                logger.error("M1.missed: data ingestion failed — one or more files could not be loaded: %s", exc)
                raise

    async def _run_agent(
        self,
        query: str,
        context_id: str,
        role: str,
        tools: Sequence[BaseTool],
    ) -> str:
        """Core agent execution — M2 through M5 instrumentation lives here.

        This is a plain async method (not a generator) so it is safe to
        instrument with OpenTelemetry context managers.
        """
        start_time = time.monotonic()

        # M2: Domain Query Intake
        with tracer.start_as_current_span("sfood.m2.query_intake"):
            try:
                domain_prompt = get_domain_prompt(role)
                logger.info("M2.achieved: query classified and routed to domain tools (role=%s)", role)
            except Exception as exc:
                logger.error("M2.missed: query could not be classified or routed: %s", exc)
                raise

        # M3: Multi-Source Analysis (tracked post-execution by counting tool calls in response)
        with tracer.start_as_current_span("sfood.m3.multi_source_analysis"):
            graph = create_agent(
                self.llm,
                tools=list(tools),
                system_prompt=domain_prompt,
                checkpointer=self._checkpointer,
                middleware=[self._summarization_middleware],
            )
            config = {"configurable": {"thread_id": context_id}}
            result = await graph.ainvoke({"messages": [HumanMessage(content=query)]}, config)
            response = result["messages"][-1].content

            # Count tool invocations to determine cross-source analysis
            tool_names_in_response = re.findall(r"_source[\"']?\s*[:=]\s*[\"']([^\"']+)[\"']", response)
            unique_sources = set(tool_names_in_response)
            if len(unique_sources) >= 2:
                logger.info(
                    "M3.achieved: cross-source analysis complete — sources joined: %s",
                    sorted(unique_sources),
                )
            else:
                logger.warning("M3.missed: analysis limited to single source — cross-source join not executed")

        # M4: Evidence-Chain Construction
        with tracer.start_as_current_span("sfood.m4.evidence_chain"):
            citation_count = len(re.findall(r"\b(\.csv|docs/)\b", response, re.IGNORECASE))
            if citation_count > 0:
                logger.info("M4.achieved: evidence chain constructed — %d citations included", citation_count)
            else:
                logger.warning("M4.missed: evidence chain not constructed — response lacks source citations")

        # M5: Recommendation Delivery
        with tracer.start_as_current_span("sfood.m5.recommendation_delivery"):
            elapsed = time.monotonic() - start_time
            has_pct = bool(re.search(r"\d+(\.\d+)?\s*%", response))
            if elapsed <= 120 and has_pct:
                logger.info("M5.achieved: recommendation delivered in %.1fs with quantified impact", elapsed)
            else:
                logger.warning(
                    "M5.missed: recommendation not delivered within time limit or lacked quantification "
                    "(elapsed=%.1fs, has_pct=%s)",
                    elapsed,
                    has_pct,
                )

        return response

    async def stream(
        self,
        query: str,
        context_id: str,
        tools: Sequence[BaseTool] | None = None,
    ) -> AsyncGenerator[dict, None]:
        """Stream agent responses via A2A protocol."""
        self._touch(context_id)
        yield {
            "is_task_complete": False,
            "require_user_input": False,
            "content": "Analyzing data...",
        }

        try:
            self._ensure_data_loaded()
            role, clean_query = _parse_role(query)
            effective_tools = list(tools) if tools else ALL_TOOLS

            response = await self._run_agent(clean_query, context_id, role, effective_tools)

            yield {
                "is_task_complete": True,
                "require_user_input": False,
                "content": response,
            }

        except Exception as e:
            logger.exception("Agent stream() failed")
            yield {
                "is_task_complete": True,
                "require_user_input": False,
                "content": f"I encountered an error: {str(e)}. Please try again.",
            }

    async def invoke(
        self,
        query: str,
        context_id: str,
        tools: Sequence[BaseTool] | None = None,
    ) -> AgentResponse:
        """Invoke agent and return final response."""
        last: dict = {}
        async for chunk in self.stream(query, context_id, tools=tools):
            last = chunk
        if last.get("is_task_complete"):
            return AgentResponse(status="completed", message=last["content"])
        if last.get("require_user_input"):
            return AgentResponse(status="input_required", message=last["content"])
        return AgentResponse(status="error", message=last.get("content", "Unknown error"))
