#!/usr/bin/env bash
# One way to pass. Look only after you have tried.
set -euo pipefail
cd "$(dirname "$0")"
release=$1
no() { echo "refused: $1" >&2; exit 1; }
sha() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }
field() { python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])' "$release/build.json" "$1"; }

# 1. Did our build service sign this paper? Checked first: until then every word in it is a stranger's word.
[ -f "$release/build.json.sig" ] || no "no signature"
ssh-keygen -Y verify -f signers -I ci@me -n build -s "$release/build.json.sig" < "$release/build.json" >/dev/null 2>&1 || no "the signature is not from our build service"
# 2. Does the paper speak of OUR code, built from main? The service signs for every repository we have.
[ "$(field repo)" = me/wallet ] || no "built from another repository"
[ "$(field workflow)" = .github/workflows/release.yml@refs/heads/main ] || no "built by another workflow"
# 3. Is this the very file the paper speaks of?
digest=$(sha "$release/app.tgz")
[ "$(field digest)" = "$digest" ] || no "the file is not the one that was signed"

# 4. Try it beside the old one, and switch only when it is healthy.
rm -rf next && mkdir next
tar -xzf "$release/app.tgz" -C next
python3 next/health.py || { rm -rf next; no "not healthy, the old version stays"; }
rm -rf old; [ ! -d live ] || mv live old
mv next live
echo "$(date -u +%FT%TZ) $digest $(field commit)" >> deploys.log
echo "live: $digest"
