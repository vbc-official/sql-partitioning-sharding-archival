#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="058"
SKILL_SLUG="sql-partitioning-sharding-archival"
REPO_URL="https://github.com/vbc-official/sql-partitioning-sharding-archival.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Table Schema & Growth Rate" "Current row count, daily/monthly GB growth, and retention window."
  printf '  - %s: %s\n' "Query Filter Patterns" "Whether queries consistently filter by time (created_at) or tenant (tenant_id)."
  printf '  - %s: %s\n' "Archival Destination" "Cold object storage (Parquet on S3/GCS) vs instant drop."
  printf '  - %s: %s\n' "Engine & Extensions" "PostgreSQL version, pg_partman availability, or Citus/Vitess target."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Declarative PARTITION BY DDL with aligned PK/UNIQUE keys and local indexes."
  printf '%s\n' "2. [ ] Automated partition pre-creation and CONCURRENTLY detach/archive runbook."
  printf '%s\n' "3. [ ] EXPLAIN output confirming partition pruning on core queries."
  printf '%s\n' "4. [ ] Sharding key alignment checklist (if horizontal scale is planned)."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
