# Zycus Knowledge Base: DataBridge Pro Integration & ETL Guide

## Overview
DataBridge Pro is Zycus's enterprise data integration and ETL orchestration engine. It connects ERPs (SAP S/4HANA, Oracle ERP Cloud, NetSuite, Workday) and relational data stores to Zycus procurement workflows.

## Pipeline Architecture & Protocols
- **Connectors**: JDBC, ODBC, OData, SOAP Web Services, REST APIs, SFTP, and Kafka event streams.
- **Batch Processing**: Configurable micro-batching (1 min to 24 hr cycles) and continuous streaming pipelines.
- **Payload Limits**: Single payload max size is 50 MB for REST endpoints; bulk file ingest supports up to 10 GB via SFTP staging.

## Critical Troubleshooting & Known Issues
1. **`DBP-ETL-101: Connection Pool Socket Timeout / Broken Pipe`**:
   - **Symptom**: Nightly ETL pipeline fails mid-execution; error logs show `java.net.SocketTimeoutException: Read timed out` or `Connection reset by peer`.
   - **Root Cause**: Database firewall dropping idle TCP connections during large table scans, or backend database lock contention.
   - **Resolution**:
     - Increase socket keepalive timeout in DataBridge pipeline settings to 300 seconds.
     - Adjust fetch batch size from default 10,000 to 2,500 records.
     - Verify database index on primary key or incremental timestamp filter column.
2. **`DBP-SCHEMA-204: Transformation Mapping Type Mismatch`**:
   - **Symptom**: Field conversion error: `Cannot cast String value 'NULL' to Decimal(18,2)`.
   - **Resolution**: Add a default coalesce rule `COALESCE(field, '0.00')` in the DataBridge transformation mapper.
3. **`DBP-QUEUE-503: Kafka Offset Out of Bounds or Consumer Lag Spike`**:
   - **Symptom**: Streaming CDC pipeline stalls and fails to process new change records.
   - **Resolution**: Reset consumer offset to latest valid checkpoint and scale consumer worker replicas.

## Responder Team & Escalation
- Routine configuration, field mapping, and JDBC driver questions: **Tier 2 Integration Support**.
- Nightly batch failures blocking financial close, payroll runs, or order dispatch: **Data Engineering / Escalations (P1/P2)**.
