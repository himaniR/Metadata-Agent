# AI Metadata & Documentation Agent (POC)

### The Problem: The #1 Bottleneck in Data Engineering
Every data team suffers from undocumented "tribal knowledge." Engineers inherit warehouses with hundreds of cryptic tables (`cust_mstr_v2`, `flg_x_07`), outdated Confluence pages from 2019, and missing context from departed staff. 

### The Solution: Autopilot Data Governance
This project is an AI-powered agent that acts like an untiring, low-cost intern. It automatically inspects your live data schemas, reviews actual sample rows, reasons through a Large Language Model (Llama 3 via Databricks Foundation Model APIs), and writes descriptions and PII tags **directly back into your data catalog** so the documentation lives with the data.

---

## Architecture & Component Blueprint

The project is structured modularly to separate environment configuration, orchestration, data inspection, and LLM reasoning.

```text
├── databricks.yml             # Master deployment configuration (Dev/Prod)
├── resources/
│   └── jobs.yml               # Workflow & orchestration pipeline definitions
├── 01_setup_demo_data.py      # Sandbox script to generate mock tables
├── orchestrator.py            # The "Manager & Eyes" (Inspects schemas & sample rows)
├── enrichment.py              # The "Brain" (Prompt engineering & JSON parsing)
├── llm_client.py              # The "Phone Line" to Databricks Llama 3 endpoints
├── apply_metadata.py          # The "Writer" (Applies COMMENT ON TABLE/COLUMN commands)
├── 02_run_agent.py            # Main runtime execution trigger notebook
└── 03_review_results.py        # Quality control and validation check queries
