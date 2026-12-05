"""Auto-executed by the Python site module at interpreter startup.

Loaded via `databricks_token.pth` in this same directory (site processes
`import ...` lines in .pth files during startup).

Why this exists:
    The dbt Power User VS Code extension runs its long-lived Python bridge
    (used by "Execute SQL", lineage, and manifest features) with the VS
    Code server's environment, which does not contain DATABRICKS_TOKEN.
    The dbt Databricks profile reads that env var, so those features fail
    with:

        Env var required but not provided: 'DATABRICKS_TOKEN'

    This shim fetches a fresh OAuth token from the Databricks CLI at
    interpreter startup (only when the variable is not already set) so
    dbt can authenticate.

Safety:
    Never raises — any failure is swallowed so starting Python can never
    break. If the Databricks CLI is not logged in, dbt will fail later
    with its normal "Env var required" error; fix with
    `databricks auth login`.

Canonical copy: scripts/databricks_token_shim.py in the project repo.
If the venv is recreated, reinstall with:

    bash scripts/install-token-shim.sh
"""

import os

if not os.environ.get("DATABRICKS_TOKEN"):
    try:
        import json
        import shutil
        import subprocess

        if shutil.which("databricks"):
            out = subprocess.run(
                ["databricks", "auth", "token", "dbt-dev"],
                capture_output=True,
                text=True,
                check=True,
                timeout=30,
            ).stdout
            token = json.loads(out).get("access_token")
            if token:
                os.environ["DATABRICKS_TOKEN"] = token
    except Exception:
        pass
