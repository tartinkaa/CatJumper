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

# Frissítés-figyelő: a fájlok ujjlenyomata bekerül az oldalba és a verzio.json-ba.
python3 - "$out" .github/web/frissites.js <<'PY'
import hashlib, json, pathlib, sys

out, script = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]).read_text(encoding="utf-8")
html = (out / "index.html").read_text(encoding="utf-8")
files = {n: hashlib.sha256((out / n).read_bytes()).hexdigest()[:12]
         for n in ("index.js", "index.wasm", "index.pck")}
files["verzio"] = hashlib.sha256((html + script + json.dumps(files)).encode()).hexdigest()[:12]

js_tag = '<script src="index.js"></script>'
if html.count("<head>") != 1 or html.count(js_tag) != 1:
    sys.exit("Az index.html felépítése megváltozott, a frissítés-figyelő nem illeszthető be.")
html = html.replace(js_tag, f'<script src="index.js?v={files["index.js"]}"></script>')
html = html.replace("<head>", "<head>\n<script>\n" + script.replace("__FAJLOK__", json.dumps(files)) + "</script>")
(out / "index.html").write_text(html, encoding="utf-8")
(out / "verzio.json").write_text(json.dumps({"verzio": files["verzio"]}) + "\n", encoding="utf-8")
PY
