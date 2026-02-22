#!/usr/bin/env bash
# Syncs victoria_3_tourism_mod to the local Paradox Interactive mods folder.
# Run from anywhere; paths are resolved relative to this script's location.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_DIR="$(dirname "$SCRIPT_DIR")"   # victoria_3_modding_resources/..
SRC="$(dirname "$WORKSPACE_DIR")/victoria_3_tourism_mod"
DEST="$HOME/Documents/Paradox Interactive/Victoria 3/mod/victoria_3_tourism_mod"

if [[ ! -d "$SRC" ]]; then
    echo "ERROR: Source mod not found at: $SRC" >&2
    exit 1
fi

mkdir -p "$DEST"

rsync -av --delete \
    --exclude='.git' \
    --exclude='.DS_Store' \
    --exclude='.metadata' \
    --exclude='docs' \
    "$SRC/" "$DEST/"

echo ""
echo "Synced: $SRC"
echo "    ->  $DEST"
