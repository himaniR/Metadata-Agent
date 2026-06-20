# Databricks notebook source
# MAGIC %md
# MAGIC # Run Metadata & Documentation Agent
# MAGIC Iterates every table in the schema, asks the LLM for descriptions,
# MAGIC and applies comments + PII tags via Unity Catalog.

# COMMAND ----------
# MAGIC %pip install databricks-sdk --upgrade -q
# MAGIC dbutils.library.restartPython()

# COMMAND ----------
import sys, os
# Add the bundle's source root so we can import metadata_agent
notebook_path = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()
bundle_src = "/Workspace" + notebook_path.rsplit("/src/notebooks", 1)[0] + "/src"
if bundle_src not in sys.path:
    sys.path.insert(0, bundle_src)

# COMMAND ----------
dbutils.widgets.text("catalog", "main")
dbutils.widgets.text("schema", "metadata_agent_demo")
dbutils.widgets.text("llm_endpoint", "databricks-meta-llama-3-3-70b-instruct")

catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema")
llm_endpoint = dbutils.widgets.get("llm_endpoint")

# COMMAND ----------
from metadata_agent.orchestrator import run

results = run(spark, catalog, schema, llm_endpoint)

# COMMAND ----------
import json
print(json.dumps(results, indent=2, default=str))

# COMMAND ----------
# Persist the run log as a Delta table for audit
import datetime as dt
log_rows = [
    {
        "run_ts": dt.datetime.utcnow(),
        "table": r.get("table"),
        "status": r.get("status"),
        "applied_count": len(r.get("applied", [])),
        "error_count": len(r.get("errors", [])),
        "details": json.dumps(r, default=str),
    }
    for r in results
]
log_df = spark.createDataFrame(log_rows)
(log_df.write
   .mode("append")
   .option("mergeSchema", "true")
   .saveAsTable(f"{catalog}.{schema}._metadata_agent_runs"))

print(f"✓ Logged {len(results)} table runs to {catalog}.{schema}._metadata_agent_runs")
