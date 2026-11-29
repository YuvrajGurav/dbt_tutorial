"""Custom dbt runner for the Altimate dbt Power User VS Code extension.

The Databricks profile in ~/.dbt/profiles.yml reads its access token from
the DATABRICKS_TOKEN environment variable. The extension spawns dbt in a
fresh `python -c` process that does not inherit tokens exported in a
terminal, so dbt fails with:

    Env var required but not provided: 'DATABRICKS_TOKEN'

This module is imported first by the extension (via the
`dbt.dbtCustomRunnerImport` setting) and fetches a fresh OAuth token from
the Databricks CLI before dbt parses the profile.

Configure in .vscode/settings.json:

    "dbt.dbtCustomRunnerImport": "from dbt_runner import dbtRunner"

Requires the `databricks` CLI to be installed and authenticated
(`databricks auth login`).
"""

import json
import os
import shutil
import subprocess

from dbt.cli.main import dbtRunner  # noqa: F401  (imported by the extension)

_CLI_PROFILE = "dbt-dev"


def _fetch_token() -> str:
    if shutil.which("databricks") is None:
        raise RuntimeError(
            "dbt_runner: the `databricks` CLI is not on PATH; "
            "cannot fetch a Databricks OAuth token."
        )
    try:
        out = subprocess.run(
            ["databricks", "auth", "token", _CLI_PROFILE],
            capture_output=True,
            text=True,
            check=True,
            timeout=60,
        ).stdout
    except subprocess.CalledProcessError as e:
        raise RuntimeError(
            f"dbt_runner: `databricks auth token {_CLI_PROFILE}` failed: "
            f"{(e.stderr or e.stdout).strip()} — run `databricks auth login` "
            "to re-authenticate."
        ) from e
    token = json.loads(out).get("access_token")
    if not token:
        raise RuntimeError(f"dbt_runner: no access_token in CLI output: {out[:200]}")
    return token


# Respect a token already present in the environment (e.g. exported by
# scripts/dbt-local.sh); otherwise fetch a fresh one.
if not os.environ.get("DATABRICKS_TOKEN"):
    os.environ["DATABRICKS_TOKEN"] = _fetch_token()
