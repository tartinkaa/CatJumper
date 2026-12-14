# CatJumper

Mobiljáték (Android + iOS, álló képernyő) Godot 4-ben. Egy fehér arcú vörös cica
mászik felfelé egy végtelen, véletlenszerűen generált kaparófa-pályán.

## Első játszható prototípus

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

## Felépítés

| Fájl | Mit csinál |
|---|---|
| `scripts/main.gd` | összerakja a jelenetet, kamera, koppintások |
| `scripts/cat.gd` | cica: mozgás, energia, életek, rajz |
| `scripts/level_generator.gd` | végtelen pálya cellákból, determinisztikus véletlennel |
| `scripts/zones.gd` | zónák magasság szerint (ide jönnek: tető, szivárványföld, űr…) |
| `scripts/platform.gd` | kaparófa platform (alulról átugorható) |
| `scripts/pickup.gd` | jutifali és egér |
| `scripts/dog.gd` | kutya ellenség |
| `scripts/background.gd` | panelházi háttér, emeletek |
| `scripts/hud.gd` | szívek, energiacsík, következő koppintás jelző |

A grafika egyelőre kódból rajzolt helykitöltő; később rajzolt sprite-okra cserélhető.
A játékérzet számai (ugrásmagasság, energiaárak, sűrűség) a `cat.gd` és `zones.gd` elején vannak.
