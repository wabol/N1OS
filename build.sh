#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
version=${1:-dev}
[[ $version =~ ^(dev|v[0-9]+\.[0-9]+\.[0-9]+(-[a-zA-Z0-9.]+)?|[0-9a-f]{7,40})$ ]] || { echo "Invalid version" >&2; exit 2; }
[[ ! -L dist ]] || exit 1
mkdir -p dist
out="$PWD/dist/$version"
mkdir "$out" || { echo "Use a fresh version or move the previous output." >&2; exit 1; }
trap 'rmdir "$out" 2>/dev/null || true' EXIT
docker build --platform linux/arm64 --build-arg REFRESH="$(date -u +%F)" -t n1os-public:"$version" .
docker run --rm --platform linux/arm64 --network none --security-opt=no-new-privileges \
  -v "$out:/out" n1os-public:"$version" "$version"
(cd "$out" && shasum -a 256 -c SHA256SUMS)
