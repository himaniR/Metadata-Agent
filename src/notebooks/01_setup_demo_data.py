# Databricks notebook source
# MAGIC %md
# MAGIC # Setup Demo Data
# MAGIC Creates 3 sample tables we will enrich.

# COMMAND ----------
dbutils.widgets.text("catalog", "hj_ai_de")
dbutils.widgets.text("schema", "metadata_agent_demo")

catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema")

# COMMAND ----------
#spark.sql(f"CREATE CATALOG IF NOT EXISTS {catalog}")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{schema}")
spark.sql(f"USE {catalog}.{schema}")

# COMMAND ----------
# Customers
spark.sql("DROP TABLE IF EXISTS customers")
spark.sql("""
CREATE TABLE customers (
  customer_id BIGINT,
  full_name STRING,
  email STRING,
  phone STRING,
  address STRING,
  signup_date DATE,
  lifetime_value DOUBLE
) USING DELTA
""")
spark.sql("""
INSERT INTO customers VALUES
  (1, 'Alice Johnson', 'alice@example.com', '555-0101', '123 Main St', DATE'2023-01-15', 1240.50),
  (2, 'Bob Smith', 'bob@example.com', '555-0102', '456 Oak Ave', DATE'2023-02-20', 890.00),
  (3, 'Carol Davis', 'carol@example.com', '555-0103', '789 Pine Rd', DATE'2023-03-10', 2150.75),
  (4, 'David Wilson', 'david@example.com', '555-0104', '321 Elm St', DATE'2023-04-05', 450.25),
  (5, 'Eve Martin', 'eve@example.com', '555-0105', '654 Maple Dr',DATE'2023-05-12', 3200.00)
""")

# Orders
spark.sql("DROP TABLE IF EXISTS orders")
spark.sql("""
CREATE TABLE orders (
  order_id BIGINT,
  customer_id BIGINT,
  order_date TIMESTAMP,
  total_amount DOUBLE,
  status STRING
) USING DELTA
""")
spark.sql("""
INSERT INTO orders VALUES
  (1001, 1, TIMESTAMP'2024-01-15 10:30:00', 125.50, 'COMPLETED'),
  (1002, 2, TIMESTAMP'2024-01-16 14:22:00', 89.00, 'COMPLETED'),
  (1003, 1, TIMESTAMP'2024-02-01 09:15:00', 215.75, 'SHIPPED'),
  (1004, 3, TIMESTAMP'2024-02-10 16:45:00', 45.25, 'PENDING'),
  (1005, 5, TIMESTAMP'2024-02-20 11:00:00', 320.00, 'COMPLETED')
""")

# Products
spark.sql("DROP TABLE IF EXISTS products")
spark.sql("""
CREATE TABLE products (
  product_id BIGINT,
  sku STRING,
  product_name STRING,
  category STRING,
  unit_price DOUBLE,
  in_stock BOOLEAN
) USING DELTA
""")
spark.sql("""
INSERT INTO products VALUES
  (1, 'SKU-001', 'Wireless Headphones', 'Electronics', 79.99, true),
  (2, 'SKU-002', 'Cotton T-Shirt', 'Apparel', 19.99, true),
  (3, 'SKU-003', 'Coffee Maker', 'Home', 129.00, false),
  (4, 'SKU-004', 'Yoga Mat', 'Fitness', 35.50, true),
  (5, 'SKU-005', 'Desk Lamp', 'Home', 45.00, true)
""")

print(f"✓ Created 3 demo tables in {catalog}.{schema}")
display(spark.sql(f"SHOW TABLES IN {catalog}.{schema}"))