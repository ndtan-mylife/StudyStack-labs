# The machine that runs your workflow: like GitHub's, with the tools already in place
FROM ghcr.io/gitleaks/gitleaks:v8.30.1 AS leaks
FROM python:3.12-slim
RUN apt-get update -q && apt-get install -yq --no-install-recommends git && rm -rf /var/lib/apt/lists/* && pip install -q pytest pip-audit
COPY --from=leaks /usr/bin/gitleaks /usr/local/bin/
