#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export PATH="${HOME}/.local/bin:${PATH}"
exec uv run --locked --group notebook python scripts/start_notebook.py
