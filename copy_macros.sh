#!/bin/bash

set -euo pipefail

FORCE=0
while getopts ":f" opt; do
    case "$opt" in
        f) FORCE=1 ;;
        *) echo "Usage: $0 [-f]   (-f: force copy every file, skipping the rsync change check)" >&2; exit 2 ;;
    esac
done

if (( ! FORCE )) && ! command -v rsync >/dev/null 2>&1; then
    echo "rsync not found. Install it, or pass -f to force copy with cp." >&2
    exit 1
fi

COPIED=0
sync_file() {
    local src="$1"
    if (( FORCE )); then
        cp "$src" "$DEST/"
        echo "Copied: $(basename "$src")"
        COPIED=$((COPIED + 1))
        return
    fi
    local out
    out="$(rsync -t --out-format='Copied: %n' "$src" "$DEST/")"
    if [[ -n "$out" ]]; then
        echo "$out"
        COPIED=$((COPIED + 1))
    fi
}

DESTS=(
    "$HOME/.local/share/FreeCAD/v26-3/Macro"
    "$HOME/Library/Application Support/FreeCAD/v26-3/Macro"
)

DEST=""
for dir in "${DESTS[@]}"; do
    if [[ -d "$dir" ]]; then
        DEST="$dir"
        break
    fi
done

if [[ -z "$DEST" ]]; then
    echo "No FreeCAD macro directory found. Nothing was copied."
    exit 0
fi

cd "$(dirname "$0")"

shopt -s nullglob
files=( *.py )

if (( ${#files[@]} == 0 )); then
    echo "No Python files (*.py) found."
    exit 0
fi

echo "Copying to: $DEST"

STEPS=(
    92125A128.step
    94459A140.step
    NF-A4x20_Public-CAD.stp
)
for step in "${STEPS[@]}"; do
    if [[ ! -f "$step" ]]; then
        echo "WARNING: no $step. The script will leave that part out or show a plain shape."
        continue
    fi
    sync_file "$step"
done

for file in "${files[@]}"; do
    sync_file "$file"
done

echo "Done. $COPIED file(s) copied."
