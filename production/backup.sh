#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
mkdir -p backups
file="backups/proxvat-$(date -u +%Y%m%dT%H%M%SZ).sql.gz"
trap 'rm -f "$file.tmp"' EXIT
docker compose -f compose.prod.yaml exec -T db pg_dump -U proxvat -d proxvat | gzip > "$file.tmp"
gzip -t "$file.tmp"
mv "$file.tmp" "$file"
find backups -name 'proxvat-*.sql.gz' -type f -mtime +14 -delete
