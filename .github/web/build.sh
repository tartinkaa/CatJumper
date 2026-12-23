#!/usr/bin/env bash
# Webes változat készítése a build/web mappába. A projekt másolatán dolgozik,
# így a saját Godot-beállításaidhoz (project.godot, export_presets.cfg) nem nyúl.
# Használat: .github/web/build.sh <godot program>
set -euo pipefail

godot="$1"
root="$(cd "$(dirname "$0")/../.." && pwd)"
out="$root/build/web"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

cd "$root"
git ls-files -z -- . ':!addons' ':!.github' | tar --null -T - -c | tar -x -C "$work"
cp .github/web/web_preset.cfg "$work/export_presets.cfg"

# A Godot AI bővítmény csak a szerkesztőhöz kell, a játékba nem kerül bele.
sed -i -e '/^_mcp_game_helper=/d' -e '/^enabled=PackedStringArray("res:\/\/addons\//d' "$work/project.godot"

mkdir -p "$out"
"$godot" --headless --path "$work" --import
"$godot" --headless --path "$work" --export-release Web "$out/index.html"
cp .github/web/manifest.webmanifest "$out/"
cp icon.png "$out/ikon.png"
test -s "$out/index.wasm" && test -s "$out/index.pck"
