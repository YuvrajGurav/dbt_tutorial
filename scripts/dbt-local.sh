#!/usr/bin/env bash
set -euo pipefail

cd /home/yuvraj/projects/dbt_tutorial

token_json="$(databricks auth token dbt-dev)"
export DATABRICKS_TOKEN="$(
  printf '%s' "$token_json" |
    python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])'
)"
unset token_json

exec /home/yuvraj/projects/dbt_tutorial/.venv/bin/dbt "$@"
