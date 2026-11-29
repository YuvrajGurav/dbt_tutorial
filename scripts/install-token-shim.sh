#!/usr/bin/env bash
# Installs the Databricks token shim into the project venv so that every
# Python process started with the venv interpreter (the dbt Power User
# extension's Python bridge, python -c model runs, terminal dbt) gets a
# fresh DATABRICKS_TOKEN at startup when one is not already in the env.
#
# Run this after recreating the venv:
#   bash scripts/install-token-shim.sh
set -euo pipefail

cd "$(dirname "$0")/.."
SITE_DIR="$(.venv/bin/python -c 'import site; print(site.getsitepackages()[0])')"

cp scripts/databricks_token_shim.py "$SITE_DIR/databricks_token_shim.py"
printf 'import databricks_token_shim\n' > "$SITE_DIR/databricks_token.pth"

echo "Installed into $SITE_DIR"
.venv/bin/python -c 'import os; print("token auto-set at startup:", bool(os.environ.get("DATABRICKS_TOKEN")))'
