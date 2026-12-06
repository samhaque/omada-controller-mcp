#!/usr/bin/env bash
# Regenerate the Omada SDK client from openapi/controller-spec.json.
# Re-fetch the spec first if the controller firmware changed:
#   curl -sk "https://your-controller.local:8043/v3/api-docs/00%20All" -o openapi/controller-spec.json
set -euo pipefail
cd "$(dirname "$0")/.."

# Pinned like the base image and the actions: a generator bump changes ~6,000 files.
generator="openapi-python-client@0.30.0"

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
gen="$work/omada_client"

# Generate first and swap after, so a failed run leaves the current SDK in place.
uvx "$generator" generate \
    --path openapi/controller-spec.json \
    --config openapi/generator-config.yml \
    --output-path "$gen" \
    --meta none
rm -rf "$gen/.ruff_cache"
test -f "$gen/client.py" || { echo "generator produced no client.py" >&2; exit 1; }

# The generator does not write py.typed, and the package ships type hints.
touch "$gen/py.typed"

rm -rf src/omada_client
mv "$gen" src/omada_client
echo "Regenerated src/omada_client"
