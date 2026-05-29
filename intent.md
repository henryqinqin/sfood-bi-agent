# S.Food Group Restaurant Chain BI AI Agent

AI-powered decision-support agents for executive roles (CFO, COO, CPO) at S.Food Group to diagnose a 12% profit decline across 60 restaurant stores in China using structured CSV data and unstructured documents.

## Business challenge

S.Food Group (鲜味集团) is a 60-store restaurant chain operating across East, South, and North China regions. The CEO has received a quarterly report showing a 12% overall profit drop with no clear root-cause explanation. Three domain executives need AI-driven decision support to analyze multi-source data — structured CSVs (revenue, sales detail, procurement, inventory, employees, reviews) and unstructured markdown documents (regional reports, internal emails, memos) — and identify actionable root causes within tight time constraints (2-minute response windows per question).

## Key Milestones

1. **Data ingestion** — All CSV files and markdown documents are loaded, indexed, and queryable by the agent
2. **Domain query intake** — Agent receives a natural-language question from the assigned executive role (CFO / COO / CPO)
3. **Multi-source analysis** — Agent performs cross-table joins and calculations across relevant structured and unstructured sources
4. **Evidence-chain construction** — Agent traces each finding back to specific rows/documents supporting the conclusion
5. **Recommendation delivery** — Agent presents actionable recommendations with quantified impact within the 2-minute SLA

## Business Architecture (RBA)

### End-to-End Process

Source to Pay (primary), augmented by Recruit to Retire and Finance

### Process Hierarchy

```
Source to Pay
└── Plan to Optimize Sourcing and Procurement
    └── Develop spend strategy and plans (BPS-324)
        └── Analyze organization's spend profile
└── Manage Suppliers and Collaboration
    └── Manage suppliers and networked collaboration (BPS-332)
        └── Evaluate supplier performance
    └── Manage supply chain data and operations (BPS-342)
        └── Manage inventory and warehouse operations
└── Source to Contract
    └── Manage procurement contracts (BPS-328)
        └── Manage procurement contracts
```

### Summary

The challenge maps primarily to Source to Pay (spend analysis, supplier performance, inventory waste, procurement contracts) with cross-domain coverage of Recruit to Retire (staff turnover impact on store operations) and Finance (margin/cost reporting), all synthesized into an executive BI decision-support layer.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | Gap? | Notes / assumptions |
| ---------------------- | ----------------------- | ---------- | ----------------- | ---- | ------------------- |
| Spend & procurement cost analysis (CFO/CPO) | SAP Ariba Sourcing — Spend Visibility (SC407), Procurement Analytics (SC400) | `sap.s4:apiResource:CE_PURCHASEORDER_0001:v1` | — | Yes | Data is custom CSV; no SAP Ariba instance. Agent must analyze purchase_orders.csv directly. |
| Supplier performance evaluation (CPO) | SAP Ariba Supplier Lifecycle & Performance — Supplier Performance Mgmt (SC5660 / SC351) | `sap.s4:apiResource:A_SUPPLIEROPLSCORESAV_CDS:v1` | — | Yes | No S/4HANA backend; agent reads suppliers.csv + purchase_orders.csv |
| Inventory waste / spoilage tracking (CPO) | SAP S/4HANA Cloud — Inventory Analytics and Control (SC5474 / SC765) | `sap.s4:apiResource:API_MATERIAL_STOCK_SRV:v1` | — | Yes | Agent reads inventory_flow.csv for waste/spoilage columns |
| Store financial performance & margin (CFO) | SAP Analytics Cloud — Procurement Analytics | `sap.s4:apiResource:API_FINPLANNINGDATA_SRV:v1` | — | Yes | Agent calculates margin from daily_revenue.csv + sales_detail.csv |
| Employee turnover & operational impact (COO) | SAP SuccessFactors Employee Central | `sap.sf:apiResource:EmployeeCentralEC:v1` | — | Yes | No SF instance; agent reads employees.csv |
| Customer satisfaction monitoring (COO) | No standard SAP product found | — | — | Yes | Agent reads customer_reviews.csv; no SAP Customer Feedback product in scope |
| Cross-source root-cause reasoning + NL response | No standard SAP product covers autonomous reasoning over flat files | — | — | Yes | Core gap — requires custom AI Agent with file-based tool calls |
| Unstructured document analysis (reports, emails, memos) | No standard SAP product | — | — | Yes | Agent must parse and reason over markdown docs in docs/ folder |

### Key findings

- All data is provided as custom flat files (CSV + Markdown), meaning no SAP backend APIs are directly consumable at runtime — the agent must operate as a local-data analyst.
- Standard SAP products (Ariba, S/4HANA, SuccessFactors, SAP AC) would cover the analytical requirements if an SAP landscape existed, but the challenge explicitly uses pre-generated CSV/doc data.
- The highest-value gap is autonomous multi-step reasoning over heterogeneous data sources, which no standard SAP product addresses — this must be custom-built.
- Three distinct agent personas (CFO, COO, CPO) share the same underlying data layer but apply domain-specific analytical focus and tool priorities.
- Cross-referencing structured data with internal communications (emails, memos) is a key differentiator that standard BI tools do not support natively.
- Response time is a hard constraint (2 minutes per question), requiring pre-indexed data and efficient retrieval strategies.

## Recommendations

### Three-Domain Restaurant BI AI Agent

#### Executive Summary

Pro-code Python A2A agent with domain-scoped tools and shared CSV+doc data layer

#### Recommended Solution

Build three domain-specialized AI agents (CFO Agent, COO Agent, CPO Agent) as Python-based A2A agents running on SAP BTP AI Core. Each agent exposes:
- A shared **data access tool layer** that loads and queries CSV files (pandas-based), computes derived metrics, and retrieves relevant document excerpts
- **Domain-specific tool sets**: CFO tools focus on margin/cost calculations; COO tools on store performance and staff metrics; CPO tools on procurement cost trends and inventory waste
- A **reasoning loop** that performs multi-step cross-table analysis, constructs traceable evidence chains, and returns structured recommendations with source citations
- All CSV files and markdown documents are packaged as part of the agent runtime resources

No SAP backend integration is required for this challenge — the agent reads from the provided data pack. SAP BTP AI Core (A2A protocol) provides the runtime and observability layer.

#### Recommended solution category

AI Agent

#### Intent fit
85%
