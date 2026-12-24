#!/usr/bin/env bash
# Copy the power desk's fingerprinted files into power/, byte for byte, and list their SHA-256.
#
#   scripts/sync-power.sh DESK_FOLDER
#
# Takes every *.py file at the top of the folder, RULES.md, masks.json (which weather cells belong to
# which price zone) and, once they exist, FROZEN.json and SEALED.json (the sealed test's result:
# without it no live day is allowed). A file the desk no longer has is removed here too. power/README.md and
# power/requirements.txt are ours and stay. Never edit a copied file in power/: change it in the
# desk folder and run this again. The daily job refuses to lock when a copy differs from
# power/SHA256SUMS (grimstrade.power_trail.check_code).
set -euo pipefail
export LC_ALL=C

FROM="$(cd "${1:?usage: scripts/sync-power.sh DESK_FOLDER}" && pwd)"
TO="$(cd "$(dirname "$0")/.." && pwd)/power"
[ -f "$FROM/live.py" ] || { echo "no live.py in $FROM: not the desk folder" >&2; exit 1; }

names=()
for path in "$FROM"/*.py "$FROM/RULES.md" "$FROM/masks.json" "$FROM/FROZEN.json" "$FROM/SEALED.json"; do
  [ -f "$path" ] && names+=("$(basename "$path")")
done

mkdir -p "$TO"
rm -f "$TO"/*.py "$TO"/*.npz "$TO/RULES.md" "$TO/FROZEN.json" "$TO/SEALED.json" "$TO/SHA256SUMS"
for name in "${names[@]}"; do cp "$FROM/$name" "$TO/$name"; done
(cd "$FROM" && sha256sum -- "${names[@]}") >"$TO/SHA256SUMS"
(cd "$TO" && sha256sum --quiet -c SHA256SUMS)
echo "copied ${#names[@]} files, all SHA-256 equal"
for name in FROZEN.json SEALED.json; do
  [ -f "$TO/$name" ] || echo "no $name yet: the daily job will refuse to lock"
done
