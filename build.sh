#!/bin/sh
# ./build.sh  ->  texture_test.sculta -> parts/texture_test.stl + preview.png (6-face sheet)
set -e
cd "$(dirname "$0")"
S="npx -y sculta-3d"
CHK="$HOME/.hermes/skills/hardware/headless-cad-modeling/scripts/check_stl.py"
mkdir -p parts
python3 gen.py
$S eval --scene --strict --out parts/texture_test.stl --render preview_iso.png --view quad texture_test.sculta | tail -3
python3 render.py || echo "render skipped (needs PIL)"
if [ -f "$CHK" ]; then python3 "$CHK" parts/texture_test.stl; fi
