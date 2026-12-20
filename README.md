# Azure Banking & ERP Medallion Data Platform

An end-to-end, metadata-driven Azure Data Engineering platform demonstrating incremental ingestion, Medallion architecture (**Bronze -> Silver -> Gold**), Slowly Changing Dimensions (**SCD Type 2**), automated DataOps testing, and cold-start resilience across **Azure SQL**, **Azure Data Factory (ADF)**, **Azure Data Lake Storage Gen2 (ADLS)**, and **Azure Databricks (PySpark + Delta Lake)**.

---

## Architecture Overview

```text
+-----------------------+       +------------------------------------------+
|   Azure SQL Database  |       |           Azure Data Factory             |
| (OLTP Source & Ctrl)  |       |      (pl_Master_Medallion_Orchestrator)  |
|                       |       |                                          |
| - BankingTransactions |<----->| 1. Lookup_Active_Tables (Control DB)     |
| - ErpOrders           |       | 2. ForEach_Table -> Child Pipeline       |
| - PipelineControlMeta |       |    - Lookup_New_Row_Count                |
| - PipelineExecutionLog|       |    - If_Has_New_Records (> 0 rows)       |
+-----------------------+       |    - Copy_To_Bronze -> ADLS Gen2 Parquet |
                                |    - usp_UpdateWatermarkAndLog (Atomic)  |
                                +--------------------+---------------------+
                                                     |
                                                     v
+--------------------------------------------------------------------------+
|                      Azure Data Lake Storage Gen2 (ADLS)                 |
|                                                                          |
|  [ BRONZE LAYER ]               [ SILVER LAYER ]        [ GOLD LAYER ]   |
|  Raw Parquet Files   ------->   Delta Lake Tables  -->  Star Schema      |
|  (Date-Partitioned)             (Cleaned & Deduped)     (Delta Lake)     |
|  YYYY/MM/DD/*.parquet           Idempotent MERGE        - dim_account    |
|                                 Window Deduplication      (SCD Type 2)   |
|                                                         - fact_daily_txn |
+-----------------------------------------+--------------------------------+
                                          ^
                                          |
                       +------------------+------------------+
                       |          Azure Databricks           |
                       |      (PySpark + Delta Lake)         |
                       |                                     |
                       | - 01_bronze_to_silver_transactions  |
                       | - 02_silver_to_gold_analytics       |
                       | - PyTest Unit Test Suite            |
                       +-------------------------------------+
