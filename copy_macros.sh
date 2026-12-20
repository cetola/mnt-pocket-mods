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

# Every place FreeCAD may keep its data. Versioned folders look like v26-3.
ROOTS=(
    "${XDG_DATA_HOME:-$HOME/.local/share}/FreeCAD"
    "$HOME/Library/Application Support/FreeCAD"
    "$HOME/.var/app/org.freecad.FreeCAD/data/FreeCAD"
)

# One "version<TAB>path" line per install, newest version first. A folder
# from before versioned folders counts as the oldest.
find_dests() {
    local root dir
    for root in "${ROOTS[@]}"; do
        for dir in "$root"/v[0-9]*-[0-9]*; do
            if [[ -d "$dir" ]]; then
                printf '%s\t%s\n' "${dir##*/}" "$dir/Macro"
            fi
        done
        if [[ -d "$root/Macro" ]]; then
            printf 'v0\t%s\n' "$root/Macro"
        fi
    done | sort -t "$(printf '\t')" -k1,1Vr
}

DESTS=()
while IFS=$'\t' read -r _ path; do
    DESTS+=("$path")
done < <(find_dests)

if (( ${#DESTS[@]} == 0 )); then
    echo "No FreeCAD folder found. Start FreeCAD once, then run this again." >&2
    echo "Looked in:" >&2
    printf '  %s\n' "${ROOTS[@]}" >&2
    exit 1
fi

note() {
    if [[ ! -d "$1" ]]; then
        echo " (will be created)"
    fi
}

if (( ${#DESTS[@]} == 1 )); then
    DEST="${DESTS[0]}"
    read -r -p "Copy to $DEST$(note "$DEST")? [y/N] " answer || answer=""
    if [[ "$answer" != [yY]* ]]; then
        echo "Nothing was copied."
        exit 0
    fi
else
    echo "FreeCAD macro folders, newest first:"
    for i in "${!DESTS[@]}"; do
        echo "  $((i + 1))) ${DESTS[$i]}$(note "${DESTS[$i]}")"
    done
    read -r -p "Copy to which one? [1-${#DESTS[@]}, Enter to cancel] " answer || answer=""
    if ! [[ "$answer" =~ ^[1-9][0-9]*$ ]] || (( answer > ${#DESTS[@]} )); then
        echo "Nothing was copied."
        exit 0
    fi
    DEST="${DESTS[$((answer - 1))]}"
fi

cd "$(dirname "$0")"

shopt -s nullglob
files=( *.py )

if (( ${#files[@]} == 0 )); then
    echo "No Python files (*.py) found."
    exit 0
fi

mkdir -p "$DEST"
echo "Copying to: $DEST"

STEPS=(
    92125A128.step
    94459A140.step
    NF-A4x20_Public-CAD.stp
    NF-A4x20_Public-CAD.brep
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
