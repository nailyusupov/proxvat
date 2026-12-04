#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash production/backup.sh
git pull --ff-only
docker compose -f compose.prod.yaml --profile telegram up -d --build --wait
