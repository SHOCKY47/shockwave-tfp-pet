#!/usr/bin/env bash
# One-line installer for Codex Desktop (macOS / Linux)
# Installs all 3 Shockwave (Transformers: Prime) V3.6 Codex v2 pets (1536x2288, 360° optic gaze)
# into ~/.codex/pets/
set -euo pipefail

DEST="${CODEX_PETS_DIR:-$HOME/.codex/pets}"
BASE_URL="https://raw.githubusercontent.com/SHOCKY47/shockwave-tfp-pet/main/pets/codex-v2"
SLUGS=(
  "shockwave-tfp-06-deep-indigo"
  "shockwave-tfp-05-deep-navy"
  "shockwave-tfp-04-worn-metal"
)

if [[ $# -gt 0 ]]; then
  SLUGS=("$@")
fi

mkdir -p "$DEST"
for slug in "${SLUGS[@]}"; do
  echo "Installing $slug -> $DEST/$slug ..."
  mkdir -p "$DEST/$slug"
  curl -fsSL "$BASE_URL/$slug/pet.json" -o "$DEST/$slug/pet.json"
  curl -fsSL "$BASE_URL/$slug/spritesheet.webp" -o "$DEST/$slug/spritesheet.webp"
done

echo ""
echo "Done! Installed to $DEST"
echo "Restart or refresh Codex Desktop pet picker to select Shockwave (TFP)."
