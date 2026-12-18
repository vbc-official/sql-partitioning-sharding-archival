#!/usr/bin/env python3
"""Python runner and input validator for sql-partitioning-sharding-archival."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "058",
  "slug": "sql-partitioning-sharding-archival",
  "title": "Table Partitioning, Retention Archival, and Sharding Readiness",
  "description": "Designs declarative PostgreSQL table partitioning, automated partition lifecycle retention, and sharding-ready keys for multi-hundred-gigabyte tables.",
  "category": "Database & SQL Engineering",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Table Schema & Growth Rate",
      "detail": "Current row count, daily/monthly GB growth, and retention window."
    },
    {
      "field": "Query Filter Patterns",
      "detail": "Whether queries consistently filter by time (created_at) or tenant (tenant_id)."
    },
    {
      "field": "Archival Destination",
      "detail": "Cold object storage (Parquet on S3/GCS) vs instant drop."
    },
    {
      "field": "Engine & Extensions",
      "detail": "PostgreSQL version, pg_partman availability, or Citus/Vitess target."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Select Partitioning Strategy and Granularity",
      "actions": [
        "Choose RANGE partitioning (by day, week, or month) for time-series/events, or HASH/LIST for balanced tenant/region isolation.",
        "Target 10-50 GB or 10M-50M rows per partition; avoid creating thousands of tiny partitions that inflate planning time."
      ]
    },
    {
      "stepTitle": "Align Primary Keys, Unique Constraints, and Foreign Keys",
      "actions": [
        "Include the partition key in PRIMARY KEY and UNIQUE constraints (e.g., PRIMARY KEY (id, created_at)).",
        "Verify foreign key references to/from the partitioned table are supported by your PostgreSQL version (PG 12+ supports FKs referencing partitioned tables)."
      ]
    },
    {
      "stepTitle": "Automate Partition Pre-Creation and Retention",
      "actions": [
        "Configure pg_partman (or a scheduled job) to pre-create future partitions 2-4 periods ahead plus a DEFAULT partition safety net.",
        "Use ALTER TABLE parent DETACH PARTITION child CONCURRENTLY before exporting to Parquet/S3 and dropping the old partition."
      ]
    },
    {
      "stepTitle": "Verify Partition Pruning",
      "actions": [
        "Confirm enable_partition_pruning = on and inspect EXPLAIN (ANALYZE) to verify only target partitions are scanned.",
        "Ensure query predicates use the exact partition key type without wrapping it in non-immutable functions."
      ]
    },
    {
      "stepTitle": "Establish Sharding Readiness (If Needed)",
      "actions": [
        "Identify the distribution/shard key (typically tenant_id or organization_id) for co-located joins.",
        "Eliminate cross-tenant joins and global sequence bottlenecks in favor of tenant-scoped queries."
      ]
    }
  ],
  "rules": [
    "Partition Count Bound: Keep active partitions per table under ~1,000 in PostgreSQL to avoid excessive planning overhead and lock acquisition.",
    "Unique Key Rule: Every UNIQUE/PK constraint on a partitioned table MUST contain all partition key columns.",
    "Archival Pattern: DETACH PARTITION CONCURRENTLY -> pg_dump/COPY to Parquet -> DROP TABLE (zero vacuum bloat)."
  ],
  "pitfalls": [
    "Partitioning a 5M-row table into 365 daily partitions, making planning slower than scanning an unpartitioned table.",
    "Forgetting to include the partition key in WHERE clauses, causing PostgreSQL to scan all partitions.",
    "Letting all new rows land in the DEFAULT partition because future partitions were not pre-created, making later partition splitting painful."
  ],
  "checklist": [
    "Declarative PARTITION BY DDL with aligned PK/UNIQUE keys and local indexes.",
    "Automated partition pre-creation and CONCURRENTLY detach/archive runbook.",
    "EXPLAIN output confirming partition pruning on core queries.",
    "Sharding key alignment checklist (if horizontal scale is planned)."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
