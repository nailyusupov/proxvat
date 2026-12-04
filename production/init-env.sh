#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
if [[ -e .env ]]; then echo '.env already exists; not overwritten'; exit 1; fi
printf 'DB_PASSWORD=%s\nSECRET_KEY=%s\nTELEGRAM_BOT_TOKEN=\nTELEGRAM_MANAGER_CHAT_ID=\nENABLE_INDEXING=0\n' "$(openssl rand -hex 32)" "$(openssl rand -hex 48)" > .env
