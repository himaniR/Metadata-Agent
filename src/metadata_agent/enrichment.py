"""Core enrichment logic - samples a table and asks LLM to describe it."""
import json
from typing import Optional
from pyspark.sql import SparkSession
from .llm_client import LLMClient


PROMPT_TEMPLATE = """You are analyzing a data table to generate catalog metadata.

Table: {table_fqn}
Schema (column -> dtype):
{schema_json}

Sample rows (first 5):
{sample_json}

Return ONLY a valid JSON object with this exact structure:
{{
  "description": "1-2 sentence business purpose of this table",
  "columns": {{
    "<column_name>": "Plain-English description of this column"
  }},
  "pii": {{
    "<column_name>": "NONE|EMAIL|PHONE|SSN|NAME|ADDRESS|DOB|FINANCIAL"
  }},
  "glossary_terms": ["term1", "term2", "term3"]
}}

Rules:
- Include ALL columns in both "columns" and "pii".
- Use NONE for non-PII columns.
- Keep descriptions under 200 chars.
- Do not include markdown, only raw JSON.
"""


def enrich_table_metadata(
    spark: SparkSession,
    catalog: str,
    schema: str,
    table: str,
    llm: LLMClient,
    sample_size: int = 100,
) -> dict:
    """Sample a table and produce enriched metadata via LLM."""
    table_fqn = f"`{catalog}`.`{schema}`.`{table}`"
    sdf = spark.sql(f"SELECT * FROM {table_fqn} LIMIT {sample_size}")
    pdf = sdf.toPandas()

    schema_dict = {f.name: str(f.dataType.simpleString()) for f in sdf.schema.fields}
    sample_json = pdf.head(5).to_json(orient="records", default_handler=str)

    prompt = PROMPT_TEMPLATE.format(
        table_fqn=table_fqn,
        schema_json=json.dumps(schema_dict, indent=2),
        sample_json=sample_json,
    )

    metadata = llm.invoke_json(prompt)

    # Validate keys
    for required in ("description", "columns", "pii"):
        if required not in metadata:
            raise ValueError(f"Missing key '{required}' in LLM response: {metadata}")

    metadata["_table_fqn"] = f"{catalog}.{schema}.{table}"
    return metadata