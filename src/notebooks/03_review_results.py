# Databricks notebook source
# MAGIC %md
# MAGIC # Review Enriched Metadata
# MAGIC See what the AI agent generated for each table and column.

# COMMAND ----------
dbutils.widgets.text("catalog", "hj_ai_de")
dbutils.widgets.text("schema", "metadata_agent_dev")

catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema")

print(f"Reviewing metadata in: {catalog}.{schema}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Table-Level Comments
# MAGIC AI-generated descriptions for each table.

# COMMAND ----------
display(spark.sql(f"""
  SELECT table_name, comment
  FROM system.information_schema.tables
  WHERE table_catalog = '{catalog}'
    AND table_schema = '{schema}'
    AND NOT startswith(table_name, '_')
  ORDER BY table_name
"""))

# COMMAND ----------
# MAGIC %md
# MAGIC ## Column-Level Comments
# MAGIC AI-generated descriptions for each column.

# COMMAND ----------
display(spark.sql(f"""
  SELECT
    table_name,
    column_name,
    data_type,
    comment
  FROM system.information_schema.columns
  WHERE table_catalog = '{catalog}'
    AND table_schema = '{schema}'
    AND NOT startswith(table_name, '_')
  ORDER BY table_name, ordinal_position
"""))

# COMMAND ----------
# MAGIC %md
# MAGIC ## Tags Applied
# MAGIC AI-suggested classification tags.

# COMMAND ----------
display(spark.sql(f"""
  SELECT
    catalog_name,
    schema_name,
    table_name,
    tag_name,
    tag_value
  FROM system.information_schema.table_tags
  WHERE catalog_name = '{catalog}'
    AND schema_name = '{schema}'
  ORDER BY table_name, tag_name
"""))

print("✓ Review complete!")