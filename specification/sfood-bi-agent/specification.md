# Specification: sfood-bi-agent

> **Guidelines**: Read [guidelines.md](../guidelines.md) and [guidelines-agent.md](../guidelines-agent.md) before executing ANY tasks below. Follow all constraints described there throughout execution.

## Basic Setup

- [x] Read `product-requirements-document.md` and `intent.md` for full context
- [x] Bootstrap agent code in `assets/sfood-bi-agent/` using skill `sap-agent-bootstrap` (invoke from inside `assets/sfood-bi-agent/`, use copy commands — do NOT create files manually)
- [x] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

## Data Layer — CSV & Document Tools

- [x] Create `assets/sfood-bi-agent/app/tools/csv_query.py` — pandas-based tool that accepts a filename (from the predefined list), filter conditions (dict), group-by columns (list), aggregation columns and functions (dict), and returns a JSON-serializable list of records. Valid filenames: `stores.csv`, `daily_revenue.csv`, `sales_detail.csv`, `menu_items.csv`, `purchase_orders.csv`, `suppliers.csv`, `inventory_flow.csv`, `employees.csv`, `customer_reviews.csv`, `marketing_campaigns.csv`. CSV files must be loaded from an env-configurable data directory (default: `data/csv/`).
- [x] Create `assets/sfood-bi-agent/app/tools/doc_search.py` — keyword-based retrieval tool that accepts a search query string and an optional folder filter (`reports`, `emails`, `memos`, or `all`). Searches Markdown files under `data/docs/` (recursively), returns matching file names and the relevant passage (up to 300 chars) per match. Returns top-5 matches sorted by relevance.
- [x] Create `assets/sfood-bi-agent/app/tools/metric_calculator.py` — derived metric computation tool exposing three operations: (1) `gross_margin_pct` given revenue and cost arrays, (2) `turnover_rate` given employee count and exits count, (3) `waste_rate` given inbound and waste quantities. Returns a dict with the computed metric name and value.
- [x] Place sample data files under `assets/sfood-bi-agent/data/csv/` (10 CSV files) and `assets/sfood-bi-agent/data/docs/{reports,emails,memos}/` (18 Markdown documents) — generate realistic synthetic data matching the schema in the PRD data dictionary (stores: 60 rows; daily_revenue: 21,900 rows; sales_detail: ~84,572 rows; menu_items: 80 rows; purchase_orders: 5,112 rows; suppliers: 25 rows; inventory_flow: 4,880 rows; employees: 449 rows; customer_reviews: 7,385 rows; marketing_campaigns: 30 rows; docs: 7 reports + 8 emails + 3 memos). Embed a clear 12% profit decline signal that is traceable across the data (e.g. rising raw material costs from specific suppliers + high staff turnover in 8 underperforming stores + a new menu item with negative margin).
- [x] Register all three tools in `assets/sfood-bi-agent/app/tools/__init__.py` and expose them for agent wiring

## Domain Agent Personas

- [x] Create `assets/sfood-bi-agent/app/prompts/cfo_prompt.py` — CFO system prompt. Scope: revenue trends, cost structure, gross margin by store and product line, hidden losses. Must instruct agent to always cite source file and column for every figure. Must explicitly state that the agent must never fabricate data values.
- [x] Create `assets/sfood-bi-agent/app/prompts/coo_prompt.py` — COO system prompt. Scope: store performance ranking (revenue, customer satisfaction, wait time), staff stability (turnover rate, performance scores, exit reasons), correlation between staff events and revenue dips. Same citation and no-hallucination constraints.
- [x] Create `assets/sfood-bi-agent/app/prompts/cpo_prompt.py` — CPO system prompt. Scope: procurement cost analysis by supplier/material, supplier performance scoring, inventory waste/spoilage rate by store and material, cost anomaly detection. Same citation and no-hallucination constraints.
- [x] Expose a `get_domain_prompt(role: str) -> str` function in `assets/sfood-bi-agent/app/prompts/__init__.py` that returns the correct prompt for `"cfo"`, `"coo"`, or `"cpo"` roles (case-insensitive). Default to CFO if role is unrecognised.

## Agent Core

- [x] In `assets/sfood-bi-agent/app/agent.py`, wire `csv_query`, `doc_search`, and `metric_calculator` tools into the agent graph. Tools must be loaded statically (no MCP — all tools are local Python functions). Do NOT use `get_mcp_tools()` for local tools.
- [x] Accept an optional `role` parameter from the incoming task context (A2A `metadata` field or first line of the query as `ROLE:<value>`). Use `get_domain_prompt(role)` to set the system prompt before invoking the LLM.
- [x] The agent must perform multi-step reasoning: (1) identify which data sources are relevant, (2) run csv_query/doc_search/metric_calculator calls, (3) synthesize results into a structured answer with an evidence chain, (4) produce a final recommendation with quantified impact.
- [x] Response format: Markdown with sections — **Finding**, **Evidence** (table or bullet list citing source file + specific values), **Root Cause**, **Recommendation** (with estimated impact in %). Streaming responses must yield complete sentences, not tokens.
- [x] Ensure the @prompt_section decorator exposes only the base instructions (domain prompt is injected at runtime). @agent_config exposes temperature only. @agent_model references the LLM model name.

## Business Step Instrumentation (Milestones)

- [x] Implement M (Data Ingestion): emit `M1.achieved: data ingestion complete — 10 CSV files and 18 documents indexed` on successful tool registration; emit `M1.missed: data ingestion failed — one or more files could not be loaded` if any file load raises an exception at startup. Add an OpenTelemetry span `sfood.m1.data_ingestion` wrapping the tool initialisation block.
- [x] Implement M (Domain Query Intake): emit `M2.achieved: query classified and routed to domain tools` after `get_domain_prompt(role)` resolves; emit `M2.missed: query could not be classified or routed` on exception. Span: `sfood.m2.query_intake`.
- [x] Implement M (Multi-Source Analysis): emit `M3.achieved: cross-source analysis complete — sources joined: [list]` after at least one cross-source tool call sequence completes; emit `M3.missed: analysis limited to single source` if only one tool is called. Span: `sfood.m3.multi_source_analysis`.
- [x] Implement M (Evidence-Chain Construction): emit `M4.achieved: evidence chain constructed — [N] citations included` where N = number of source citations in the response; emit `M4.missed: evidence chain not constructed — response lacks source citations` if citations count is 0. Span: `sfood.m4.evidence_chain`.
- [x] Implement M (Recommendation Delivery): emit `M5.achieved: recommendation delivered in [T]s with quantified impact` where T = elapsed seconds; emit `M5.missed: recommendation not delivered within time limit or lacked quantification` if T > 120 or no %-figure appears in the recommendation. Span: `sfood.m5.recommendation_delivery`.
- [x] Extract all business logic from `stream()` into `_run_agent()` (plain async method, not a generator) and instrument `_run_agent()` — never wrap `yield` inside a span context manager.
- [x] Verify `auto_instrument()` is called at top of `main.py` before any AI framework imports.

## Testing

- [x] `conftest.py` only sets `IBD_TESTING=true`
- [x] Write `tests/test_csv_query.py` — unit test for `csv_query` tool: (1) filter by store_id returns correct rows, (2) group-by region with sum aggregation returns correct totals, (3) invalid filename raises ValueError
- [x] Write `tests/test_doc_search.py` — unit test for `doc_search` tool: (1) keyword match returns passage, (2) folder filter restricts to correct subfolder, (3) no-match returns empty list
- [x] Write `tests/test_metric_calculator.py` — unit test for `metric_calculator` tool: (1) gross_margin_pct calculation, (2) turnover_rate calculation, (3) waste_rate calculation
- [x] Write `tests/test_integration.py` — one end-to-end test: mock LLM returns a canned structured response; invoke agent with a CFO question about margin; assert response contains **Finding**, **Evidence**, and **Recommendation** sections and that at least one M-milestone log was emitted. Mock all LLM calls; do not call AI Core.
- [x] Run `pytest` from `assets/sfood-bi-agent/` (no args) — fix any failures before continuing
- [x] Verify `grep -c "^@agent_model\|^@agent_config\|^@prompt_section" assets/sfood-bi-agent/app/agent.py` returns 3
- [x] Run `pytest` again from `assets/sfood-bi-agent/` to generate final `test_report.json`
- [x] Verify `test_report.json` exists in `assets/sfood-bi-agent/`
