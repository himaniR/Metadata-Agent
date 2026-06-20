"""Apply enriched metadata back to Unity Catalog as comments and tags."""
from pyspark.sql import SparkSession


def _escape(s: str) -> str:
    """Escape single quotes for SQL string literals."""
    return s.replace("'", "''")


def apply_metadata(spark: SparkSession, metadata: dict) -> dict:
    """Apply description, column comments, and PII tags to a UC table."""
    table_fqn = metadata["_table_fqn"]
    catalog, schema, table = table_fqn.split(".")
    quoted_fqn = f"`{catalog}`.`{schema}`.`{table}`"

    results = {"table": table_fqn, "applied": [], "errors": []}

    # 1. Table-level comment
    try:
        desc = _escape(metadata["description"])
        spark.sql(f"COMMENT ON TABLE {quoted_fqn} IS '{desc}'")
        results["applied"].append("table_comment")
    except Exception as e:
        results["errors"].append(f"table_comment: {e}")

    # 2. Column comments
    for col, col_desc in metadata.get("columns", {}).items():
        try:
            safe_desc = _escape(col_desc)
            spark.sql(
                f"ALTER TABLE {quoted_fqn} ALTER COLUMN `{col}` COMMENT '{safe_desc}'"
            )
            results["applied"].append(f"col_comment:{col}")
        except Exception as e:
            results["errors"].append(f"col_comment:{col}: {e}")

    # 3. PII tags (table-level tags identifying which columns are PII)
    for col, pii_type in metadata.get("pii", {}).items():
        if pii_type and pii_type.upper() != "NONE":
            try:
                spark.sql(
                    f"ALTER TABLE {quoted_fqn} "
                    f"SET TAGS ('pii_{col}' = '{pii_type.upper()}')"
                )
                results["applied"].append(f"pii_tag:{col}={pii_type}")
            except Exception as e:
                results["errors"].append(f"pii_tag:{col}: {e}")

    # 4. Glossary tags
    for term in metadata.get("glossary_terms", []):
        try:
            safe_term = _escape(str(term))
            spark.sql(
                f"ALTER TABLE {quoted_fqn} SET TAGS ('glossary' = '{safe_term}')"
            )
            results["applied"].append(f"glossary:{term}")
        except Exception as e:
            results["errors"].append(f"glossary:{term}: {e}")

    return results
