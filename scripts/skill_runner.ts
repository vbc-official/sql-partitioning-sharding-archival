import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
