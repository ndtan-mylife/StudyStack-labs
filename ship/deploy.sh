#!/usr/bin/env bash
# deploy.sh <release folder>     puts a release live, or refuses it. Yours to finish.
# A release folder holds:  app.tgz          the program
#                          build.json       who built it: {"digest": sha256 of app.tgz, "repo": …, "workflow": …, "commit": …}
#                          build.json.sig   the build service's signature on build.json
# signers holds the public key of the build service, under the name ci@me. Exit 0 = live, anything else = refused.
set -euo pipefail
cd "$(dirname "$0")"
release=$1

rm -rf live && mkdir live
tar -xzf "$release/app.tgz" -C live
echo "live: $release"
