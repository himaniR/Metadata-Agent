"""Orchestrator - iterate every table in a schema and enrich it."""
import logging
from pyspark.sql import SparkSession
from .llm_client import LLMClient
from .enrichment import enrich_table_metadata
from .apply_metadata import apply_metadata

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def run(
    spark: SparkSession,
    catalog: str,
    schema: str,
    llm_endpoint: str,
    table_filter: list = None,
) -> list:
    """Enrich all tables in a schema. Returns list of result dicts."""
    llm = LLMClient(endpoint_name=llm_endpoint)

    rows = spark.sql(f"SHOW TABLES IN `{catalog}`.`{schema}`").collect()
    tables = [r.tableName for r in rows if not r.isTemporary]
    if table_filter:
        tables = [t for t in tables if t in table_filter]

    logger.info(f"Found {len(tables)} tables to enrich in {catalog}.{schema}")

    all_results = []
    for tbl in tables:
        logger.info(f"--- Processing {catalog}.{schema}.{tbl} ---")
        try:
            metadata = enrich_table_metadata(spark, catalog, schema, tbl, llm)
            logger.info(f"LLM returned: {metadata.get('description','')[:80]}")
            result = apply_metadata(spark, metadata)
            result["status"] = "success" if not result["errors"] else "partial"
            all_results.append(result)
        except Exception as e:
            logger.exception(f"Failed on {tbl}")
            all_results.append({"table": tbl, "status": "failed", "error": str(e)})

    return all_results
