#!/usr/bin/env bash
# Installs what the checks need. On GitHub this takes a few seconds; the lab machine already has it.
set -euo pipefail
command -v pip-audit >/dev/null && command -v pytest >/dev/null || pip install -q pytest pip-audit
command -v gitleaks >/dev/null || {
  curl -fsSL https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz | sudo tar -xz -C /usr/local/bin gitleaks
}
