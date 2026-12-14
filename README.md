# CatJumper

Mobiljáték (Android + iOS, álló képernyő) Godot 4-ben. Egy fehér arcú vörös cica
mászik felfelé egy végtelen, véletlenszerűen generált kaparófa-pályán.
Pszeudo-3D-s 2D platformer, részletes pixelgrafikával.

## Játszható prototípus

- A cica magától sétál. Koppintás: **1. ugrás, 2. fordulás**, aztán megint ugrás, és így tovább.
- Ugrani és fordulni a levegőben is lehet, de az többe kerül.
- **Energia:** magától lassan fogy, ugráskor többet, forduláskor kevesebbet. Energia nélkül a cica
  sétál tovább, de nem tud ugrani és fordulni. Jutifali: +14, egér: +30.
- **9 élet:** kutyához érve egy szív elfogy. Leesés nem büntet, csak lejjebb kerülsz.
- **Pálya:** oldalra végtelen, felfelé végtelen, a kezdőszám (seed) minden játéknál új.
- Zóna: panelházi lakások (földszint és emeletek).

Asztali gépen egérkattintással vagy a Szóköz billentyűvel lehet koppintani.

## Futtatás

1. Töltsd le a Godot 4.7-et (Standard változat): https://godotengine.org/download
2. Indítsd el, a Projektkezelőben **Import** → válaszd ki a `project.godot` fájlt → **Import & Edit**.
3. Jobb felül a ▶ (Play, F5) gombbal indul a játék.

## Pszeudo-3D

A Godot 2D-s motorjának rétegtrükkjére épül
([cikk](https://godotengine.org/article/godot-32-will-get-pseudo-3d-support-2d-engine/)):
minden mélységhez egy `CanvasLayer` tartozik, amely követi a kamerát, de saját
méretaránnyal (`follow_viewport_scale`). A kisebb arányú rétegek távolabbinak
látszanak, a képernyő közepe az enyészpont.

| Mélység (arány) | Mi van ott |
|---|---|
| 0.12 | távoli panelházak |
| 0.25 | felhők |
| 0.75 | hátsó fal: tapéta, ablakok (átlátszó üveggel), képek, emelettáblák |
| 0.80 | fali polcok |
| 0.75 – 1.30 | a földszint padlója 23 szeletben (perspektivikus parketta) |
| 0.96 – 1.04 | a kaparófák lapjai 7 szeletben (látszik a tetejük, aljuk, oldaluk) |
| 1.00 | játéksík: cica, kutyák, jutifalik, egerek, oszlopok |

A sprite-okat a réteg arányával visszaosztjuk (`depth.gd`), így a képernyőn minden
rajzpixel egyforma méretű: 1 rajzpixel = 2 képernyőpixel a 720 széles alapnál.

## Grafika

Minden kép pixelgrafika, és kódból készül: a `tools/art/` Python-szkriptjei
(formák, tónusskálás árnyalás, körvonal) generálják az `assets/` mappa PNG-it.
Újragenerálás a projekt gyökeréből (Python 3, `numpy`, `Pillow` kell hozzá):

```
python3 tools/art/make_art.py
```

| Fájl | Mit rajzol |
|---|---|
| `tools/art/px.py` | a pixelgrafika-eszköztár |
| `tools/art/cat.py` | a cica 16 képkockája (járás, ugrás, esés; éber és fáradt) |
| `tools/art/critters.py` | kutya, egér, jutifali |
| `tools/art/env.py` | kaparófák, fal, ablak, képek, polc, radiátor, város, felhők |
| `tools/art/hud.py` | szívek, panelek, ikonok |

Betűtípus: Press Start 2P (OFL), lásd `fonts/README.md`.

## Kód

| Fájl | Mit csinál |
|---|---|
| `scripts/main.gd` | összerakja a jelenetet, kamera, koppintások |
| `scripts/depth.gd` | mélységi rétegek kezelése |
| `scripts/cat.gd` | cica: mozgás, energia, életek, animáció |
| `scripts/level_generator.gd` | végtelen pálya cellákból, determinisztikus véletlennel |
| `scripts/zones.gd` | zónák magasság szerint (ide jönnek: tető, szivárványföld, űr…) |
| `scripts/wall_layer.gd` | hátsó fal és díszei |
| `scripts/floor_layer.gd`, `floor_slice.gd` | a földszint padlója |
| `scripts/sky_layer.gd` | égbolt, távoli város, felhők |
| `scripts/pickup.gd` | jutifali és egér |
| `scripts/dog.gd` | kutya ellenség |
| `scripts/hud.gd` | szívek, energiacsík, következő koppintás jelző |

A játékérzet számai (ugrásmagasság, energiaárak, sűrűség) a `cat.gd` és `zones.gd` elején vannak.
