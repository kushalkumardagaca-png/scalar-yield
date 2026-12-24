#!/usr/bin/env bash
# Single approved publication entrypoint, called by the ordered GitHub workflow.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "${GITHUB_ACTIONS:-}" != "true" ]]; then
  echo 'Remote deployment uses GitHub Actions and its saved repository secrets.' >&2
  exit 2
fi
python3 tools/deploy_selected.py
