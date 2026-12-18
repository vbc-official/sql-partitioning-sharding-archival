# Table Partitioning, Retention Archival, and Sharding Readiness (Phân vùng Bảng, Lưu trữ Dữ liệu Cũ và Sẵn sàng Sharding)

> **Category / Danh mục:** Database & SQL Engineering | **Repository:** `vbc-official/sql-partitioning-sharding-archival` | **License:** MIT

- **EN:** Designs declarative PostgreSQL table partitioning, automated partition lifecycle retention, and sharding-ready keys for multi-hundred-gigabyte tables.
- **VI:** **Phân vùng Bảng, Lưu trữ Dữ liệu Cũ và Sẵn sàng Sharding** - Thiết kế phân vùng bảng PostgreSQL khai báo, tự động vòng đời lưu trữ dữ liệu và khóa sẵn sàng sharding cho các bảng hàng trăm gigabyte.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Table Partitioning, Retention Archival, and Sharding Readiness** (**Phân vùng Bảng, Lưu trữ Dữ liệu Cũ và Sẵn sàng Sharding**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- A single table exceeds ~50-100 GB or 100M+ rows and index maintenance or vacuuming is degrading.
- Compliance or cost requires fast deletion of expired historical data (e.g., 90-day logs) without massive DELETE vacuum bloat.
- Preparing a multi-tenant schema for future horizontal sharding (Citus/Vitess) by aligning primary and unique keys.

**Sample Prompts (EN / VI):**
- *"Use `sql-partitioning-sharding-archival` to execute Table Partitioning, Retention Archival, and Sharding Readiness for my current project."*
- *"Áp dụng skill `sql-partitioning-sharding-archival` (Phân vùng Bảng, Lưu trữ Dữ liệu Cũ và Sẵn sàng Sharding) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Table Partitioning, Retention Archival, and Sharding Readiness."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Partitioning is primarily a data-lifecycle and maintenance tool (instant DROP/DETACH PARTITION), not an automatic speedup for every query.
- Every unique or primary key on a partitioned table must include the partition key.
- Design queries to include the partition key in WHERE clauses so partition pruning eliminates irrelevant partitions at plan and execution time.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Table Schema & Growth Rate** | Current row count, daily/monthly GB growth, and retention window. |
| **Query Filter Patterns** | Whether queries consistently filter by time (created_at) or tenant (tenant_id). |
| **Archival Destination** | Cold object storage (Parquet on S3/GCS) vs instant drop. |
| **Engine & Extensions** | PostgreSQL version, pg_partman availability, or Citus/Vitess target. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Table Schema & Growth Rate": "<Current row count, daily/monthly GB growth, and >",
  "Query Filter Patterns": "<Whether queries consistently filter by time (cre>",
  "Archival Destination": "<Cold object storage (Parquet on S3/GCS) vs insta>",
  "Engine & Extensions": "<PostgreSQL version, pg_partman availability, or >"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Select Partitioning Strategy and Granularity
  - Choose RANGE partitioning (by day, week, or month) for time-series/events, or HASH/LIST for balanced tenant/region isolation.
  - Target 10-50 GB or 10M-50M rows per partition; avoid creating thousands of tiny partitions that inflate planning time.

### Step 2: Align Primary Keys, Unique Constraints, and Foreign Keys
  - Include the partition key in PRIMARY KEY and UNIQUE constraints (e.g., PRIMARY KEY (id, created_at)).
  - Verify foreign key references to/from the partitioned table are supported by your PostgreSQL version (PG 12+ supports FKs referencing partitioned tables).

### Step 3: Automate Partition Pre-Creation and Retention
  - Configure pg_partman (or a scheduled job) to pre-create future partitions 2-4 periods ahead plus a DEFAULT partition safety net.
  - Use ALTER TABLE parent DETACH PARTITION child CONCURRENTLY before exporting to Parquet/S3 and dropping the old partition.

### Step 4: Verify Partition Pruning
  - Confirm enable_partition_pruning = on and inspect EXPLAIN (ANALYZE) to verify only target partitions are scanned.
  - Ensure query predicates use the exact partition key type without wrapping it in non-immutable functions.

### Step 5: Establish Sharding Readiness (If Needed)
  - Identify the distribution/shard key (typically tenant_id or organization_id) for co-located joins.
  - Eliminate cross-tenant joins and global sequence bottlenecks in favor of tenant-scoped queries.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Partition Count Bound: Keep active partitions per table under ~1,000 in PostgreSQL to avoid excessive planning overhead and lock acquisition.
- Unique Key Rule: Every UNIQUE/PK constraint on a partitioned table MUST contain all partition key columns.
- Archival Pattern: DETACH PARTITION CONCURRENTLY -> pg_dump/COPY to Parquet -> DROP TABLE (zero vacuum bloat).

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Partitioning a 5M-row table into 365 daily partitions, making planning slower than scanning an unpartitioned table.
- [!] Forgetting to include the partition key in WHERE clauses, causing PostgreSQL to scan all partitions.
- [!] Letting all new rows land in the DEFAULT partition because future partitions were not pre-created, making later partition splitting painful.

### Verification Checklist
- [ ] Declarative PARTITION BY DDL with aligned PK/UNIQUE keys and local indexes.
- [ ] Automated partition pre-creation and CONCURRENTLY detach/archive runbook.
- [ ] EXPLAIN output confirming partition pruning on core queries.
- [ ] Sharding key alignment checklist (if horizontal scale is planned).

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/sql-partitioning-sharding-archival.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\sql-partitioning-sharding-archival` (Windows) or `~/.gemini/config/plugins/sql-partitioning-sharding-archival` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/sql-partitioning-sharding-archival/` into `.agents/skills/sql-partitioning-sharding-archival` or `.claude/skills/sql-partitioning-sharding-archival`.

### Repository Layout / Cấu trúc tệp
```text
sql-partitioning-sharding-archival/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/sql-partitioning-sharding-archival/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
