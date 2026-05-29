# Product Requirements Document (PRD)

**Title:** S.Food Group Restaurant Chain BI AI Agent  
**Date:** 2026-05-28  
**Owner:** S.Food Group Technology Team  
**Solution Category:** AI Agent

## Product Purpose & Value Proposition

**Elevator Pitch:**  
S.Food Group's profit dropped 12% and no executive can explain why. This solution delivers three AI agents — one per domain executive (CFO, COO, CPO) — that analyze the company's own structured and unstructured data in real time to surface root causes and actionable recommendations within a 2-minute response window.

**Business Need:**  
Executives face a quarterly profit crisis with no unified view across financials, operations, and procurement. Existing reports are siloed; cross-domain correlation is manual and slow. The agents must ingest custom flat-file data (CSV + Markdown), perform multi-step calculations, and respond to live questions during a high-pressure demo setting.

**Product Objectives (Prioritized):**
1. Deliver accurate, evidence-backed answers to domain-specific questions within 2 minutes
2. Surface cross-source root causes by correlating structured data with unstructured internal communications
3. Enable three distinct executive personas to query their domain independently using natural language

## Requirements

### Must-Have Requirements

**R1: Domain-Scoped Data Analysis**

- **User Story**: As an executive (CFO / COO / CPO), I need to ask natural-language questions about my domain and receive calculated, evidence-backed answers so that I can identify root causes of the profit decline.
- **Acceptance Criteria**:
  - Given a question referencing any CSV dataset, when the agent processes it, then the response includes exact figures derived from the data with column-level citations.
- **Priority Rank**: 1

**R2: Cross-Table Correlation**

- **User Story**: As a CFO, I need the agent to correlate sales margins with cost structures and procurement data so that I can identify which product lines are truly unprofitable.
- **Acceptance Criteria**:
  - Given a margin question, when the agent responds, then the answer joins at least two CSV sources (e.g., sales_detail + purchase_orders) with a traceable calculation chain.
- **Priority Rank**: 2

**R3: Unstructured Document Reasoning**

- **User Story**: As any executive, I need the agent to incorporate insights from internal reports, emails, and memos so that I can correlate operational events with data anomalies.
- **Acceptance Criteria**:
  - Given a question about a trend, when the agent identifies a supporting or contradicting document excerpt, then it cites the document name and relevant passage.
- **Priority Rank**: 3

**R4: Real-Time Response Within 2 Minutes**

- **User Story**: As a demo presenter, I need each question answered within 2 minutes so that the scoring criteria on response speed is met.
- **Acceptance Criteria**:
  - Given any question, when the agent is invoked, then a complete structured response is returned within 120 seconds.
- **Priority Rank**: 4

**R5: Three Distinct Agent Personas**

- **User Story**: As a challenge participant, I need each agent to operate with domain-specific focus (CFO = finance, COO = operations, CPO = procurement) so that the agent's tool priorities and reasoning match the executive's scope.
- **Acceptance Criteria**:
  - Each agent exposes a domain-specific system prompt and prioritized tool set; cross-domain queries are answered with appropriate caveats.
- **Priority Rank**: 5

## Solution Architecture

**Architecture Overview:**  
Three Python-based A2A agents deployed on SAP BTP AI Core. Each agent shares a common data-access layer but applies domain-specific reasoning prompts and tool priorities. All CSV files and Markdown documents are bundled as runtime resources.

**Key Components:**

- **Data Access Layer**: pandas-based CSV query tools + document retrieval (keyword + semantic search over Markdown docs)
- **CFO Agent**: tools for margin calculation, cost breakdown by store/product, revenue trend analysis
- **COO Agent**: tools for store performance ranking, staff turnover correlation, customer review sentiment aggregation
- **CPO Agent**: tools for procurement cost analysis, supplier performance scoring, inventory waste calculation
- **Shared Reasoning Engine**: multi-step chain-of-thought with evidence citation and source traceability

**Integration Points:**

- Input: Local flat-file data pack (csv/ and docs/ directories co-located with agent runtime)
- Output: Structured natural-language responses with numerical evidence chains

### Agent Extensibility & Instrumentation

**Agent Extensibility:**
- Each agent exposes a tool registry that can be extended with new data sources or calculation tools without modifying core agent logic
- Domain system prompts are externalized as configuration files to allow prompt tuning without code changes
- New document types can be added to the docs/ folder and picked up automatically at agent startup

**Business Step Instrumentation:**
- All five milestone steps must emit structured log entries for observability
- Log pattern: `[MILESTONE_ID].[achieved|missed]: [description]`
- Instrumentation enables production monitoring and debugging of agent behavior

### Automation & Agent Behaviour

**Automation Level:** Autonomous agent

**Actions the system performs without human approval:**
- Load and index all CSV and document data at startup
- Execute multi-step SQL/pandas calculations across data sources
- Generate evidence chains and recommendations

**Actions that require human review or approval:**
- None during demo; all outputs are advisory (read-only analysis)

**Model or engine used:** GPT-4o via SAP Generative AI Hub

**Knowledge & data sources accessed:**

- stores.csv — store master data (region, type, rent, manager)
- daily_revenue.csv — daily revenue, traffic, delivery ratio per store
- sales_detail.csv — item-level sales with cost and price
- menu_items.csv — menu catalog with standard cost/price
- purchase_orders.csv — procurement records with supplier and unit price
- suppliers.csv — supplier master with rating and cooperation years
- inventory_flow.csv — inventory movements including waste/spoilage
- employees.csv — employee records with status, salary, performance, exit reason
- customer_reviews.csv — platform reviews with rating, text, wait time
- marketing_campaigns.csv — campaign spend and target stores
- docs/reports/, docs/emails/, docs/memos/ — 18 unstructured Markdown documents

**Tools or connectors invoked:**

- csv_query: pandas-based tool for filtering, grouping, and aggregating any CSV file (read-only)
- doc_search: keyword and semantic retrieval over Markdown document corpus (read-only)
- metric_calculator: derived metric computation (margin %, waste rate, turnover rate, CSAT score)

**Guardrails & fail-safes:**

- All operations are read-only; no data modification is permitted
- If a calculation returns no rows, the agent must state the empty result explicitly rather than estimating
- Confidence is communicated explicitly when derived from small sample sizes (<5 records)

## Milestones

### M1: Data Ingestion

- **Description**: All CSV files and Markdown documents are loaded and indexed
- **Achieved when**: All 10 CSV files and 18 documents are accessible via the tool layer without errors
- **Log on achievement**: `M1.achieved: data ingestion complete — 10 CSV files and 18 documents indexed`
- **Log on miss**: `M1.missed: data ingestion failed — one or more files could not be loaded`

### M2: Domain Query Intake

- **Description**: Agent receives and classifies a natural-language question from the assigned executive role
- **Achieved when**: The agent correctly routes the question to the relevant domain tools
- **Log on achievement**: `M2.achieved: query classified and routed to domain tools`
- **Log on miss**: `M2.missed: query could not be classified or routed`

### M3: Multi-Source Analysis

- **Description**: Agent executes cross-table joins and calculations across relevant data sources
- **Achieved when**: At least one multi-source derivation (joining ≥2 CSV files or one CSV + one document) is performed
- **Log on achievement**: `M3.achieved: cross-source analysis complete — sources joined: [list]`
- **Log on miss**: `M3.missed: analysis limited to single source — cross-source join not executed`

### M4: Evidence-Chain Construction

- **Description**: Agent traces each finding back to specific data rows or document passages
- **Achieved when**: Response includes at least one citation with source file name and relevant value or passage
- **Log on achievement**: `M4.achieved: evidence chain constructed — [N] citations included`
- **Log on miss**: `M4.missed: evidence chain not constructed — response lacks source citations`

### M5: Recommendation Delivery

- **Description**: Agent presents actionable recommendations with quantified impact
- **Achieved when**: Response is returned within 120 seconds and includes at least one quantified recommendation
- **Log on achievement**: `M5.achieved: recommendation delivered in [T]s with quantified impact`
- **Log on miss**: `M5.missed: recommendation not delivered within time limit or lacked quantification`
