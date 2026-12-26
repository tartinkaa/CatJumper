# CatJumper

Mobiljáték (Android + iOS, álló képernyő) Godot 4-ben. Egy fehér arcú vörös cica
mászik felfelé egy végtelen, véletlenszerűen generált kaparófa-pályán.
Pszeudo-3D-s 2D platformer, részletes pixelgrafikával.

## Játszható prototípus

- A cica (Cinóber, becenevén Cini) magától sétál. Koppintás: **1. ugrás, 2. fordulás**, aztán megint
  ugrás, és így tovább.
- Ugrani és fordulni a levegőben is lehet, de az többe kerül.
- **Energia:** magától lassan fogy, ugráskor többet, forduláskor kevesebbet. Energia nélkül a cica
  sétál tovább, de nem tud ugrani és fordulni. Jutifali: +14, egér: +30.
- **Teszt mód:** a kezdő- és a vége-képernyőn a „Teszt mód” gombbal kapcsolható be és ki. Bekapcsolva
  az energia nem fogy, a szívek viszont igen. Újrakezdés után is bekapcsolva marad, a játék újraindításakor kikapcsol.
- **9 élet:** a kutya és a laboráns 2 szívet, a robotporszívó, a tolvaj cica, a patkány és a galamb
  1 szívet sebez. Leesés nem büntet, csak lejjebb kerülsz.
- **Pálya:** oldalra végtelen, felfelé végtelen, a kezdőszám (seed) minden játéknál új.
- **Kaparófák:** hosszú lapok (220–440 px), az oszlopaik összefüggő macskabútort alkotnak: az alsók
  a padlón állnak, a magasabbak egy másik lapról indulnak.
- **Emeletek:** minden emeletnek saját padlója van (alulról át lehet ugrani rajta, felülről megtart),
  és minden emelet más szoba, egyik sem ismétlődik: Nagyi nappalija (földszint), Halas konyha,
  Macskadiszkó, Cicagaléria, Állatorvosi rendelő, Cica-konditerem (5.), Cicaiskola (6.), Kísérleti
  patkánynevelde (7., patkányokkal), Kísérleti labor (8., laboránsokkal), Romos játszóház (9.) és
  Babbal benőtt lakás (10.); az utolsó kettőben nincs ellenség. A kaparófák minden szinten a szoba
  témájához illenek (`assets/posts/<id>/`).
- **Játéktippek a Cicaiskolában:** az ablakok közötti nagy táblákon krétával írt tippek vannak (8 féle,
  oldalra haladva sorban jönnek), a kis táblán pedig az, hogy egy egér két jutifalit ér. A szövegek a
  `tools/art/chalk.py` `TIPS` listájában vannak; új tipp után `make_art.py`, és a `zones.gd` `boards` száma.
- **Égig érő paszuly:** a 8. emeleti laborban félresikerült egy kísérlet: a szétrepedt tartályokból
  vastag babszárak nőnek ki, áttörik a födémeket és a háztetőt, és a felhők fölé nyúlnak. A vastag
  szárak közti vékony hajtások is a laborban indulnak (kis törött tartályból), ugyanúgy áttörnek minden
  födémet, és a tető fölött ezeken nőnek a járható levelek; a felhőszinteken a felhő is felszakad
  körülöttük. A 8–10. emelet falát egyetlen összefüggő indaháló növi be: emeletenként négy futóinda megy
  végig a falon, ezeket függőleges indák kötik össze, és ebből nő ki minden más (levélcsomók,
  indafüggönyök, az ablakokon átnövő szárak, a bútorokból és képekből kinőtt hajtások). Hol kezdődik
  és mennyire nő be egy szintet: `zones.gd` `BEAN_STORY`, `overgrowth()`; a háló számai a
  `wall_layer.gd` elején (`VINE_PORTS`: melyik tárgyból hol nő ki hajtás).
- **Bablevelek kaparófák helyett:** a háztetőtől fölfelé a paszuly levelein kell ugrálni. A vastag
  szárak között vékony, kanyargó hajtások is nőnek; mindegyikből felváltva jobbra és balra nőnek a
  levelek (220–440 px), néha kettő szemben. A levelek kerekek, háromféle formájuk (szív alakú, páros,
  hármas) és négyféle színük van, néhányon katica, csiga, hernyó, virág vagy hüvely. A mászás ritmusa:
  a szár felé sétálva ugrás, a túloldali levélen fordulás. A levél rugózik, ha Cini ráérkezik.
  Ellenség csak hosszú levélen jár, és a szár melletti részre nem megy be. A számok: `bean_plan.gd`
  eleje és `level_generator.gd` `LEAF_…`.
- **Ugratós levél:** minden második felhőszinten (2., 4., 6. … felhő) nő néhány ritka, pink levél arany
  szegéllyel, alatta rugóval. Ha Cini rálép, a levél lesüllyed, és egy egész szinttel feljebb dobja. Az
  ugrás ingyen van, és amíg Cini emelkedik, az ellenségek nem bántják. Négy egymás melletti tőből csak
  egyen van, azon is egyetlen (nagyjából 3000 px-enként egy). A ritkaság: `bean_plan.gd` `SPRING_…`, a
  dobás magassága: `bean_leaf.gd` `LAUNCH_HEIGHT`.
- **Háztető:** a 10. emelet fölött a háztető jön (cseréptető, kémények, antennák, víztartály,
  ruhaszárító). A mellvéd mögött a város látszik három rétegben: hátul hatalmas, halvány tornyok, középen
  közepes házak, elöl kis, részletes házsor. Messze vannak, ezért ugráskor alig mozdulnak (`city_layer.gd`
  `SPEEDS`: hátul a leglassabb, elöl a leggyorsabb), és feljebb, a felhők között belevesznek az égbe. A tető fölött felhőszintek következnek, amíg nincsenek
  újabb zónák. Itt új ellenség repked: a galamb (1 szívet sebez). A tető helye: `zones.gd` `ROOF_STORY`.
- Cini, az ellenségek és a jutifalik nem a lapok és padlók legszélén, hanem két réteggel beljebb állnak.
  Ugrás és esés közben Cini mindennek az elejére kerül, így a lapok előtt ugrik át. Ha az ugrás tetején már csak kevés hiányzik egy lap
  tetejéig, felkapaszkodik rá.

Asztali gépen egérkattintással vagy a Szóköz billentyűvel lehet koppintani.

## Futtatás

1. Töltsd le a Godot 4.8-at (Standard változat): https://godotengine.org/download
2. Indítsd el, a Projektkezelőben **Import** → válaszd ki a `project.godot` fájlt → **Import & Edit**.
3. Jobb felül a ▶ (Play, F5) gombbal indul a játék.

## Játék telefonon, böngészőben

A `main` ágról a GitHub minden változás után magától elkészíti a webes változatot, és kiteszi ide:
https://tartinkaa.github.io/CatJumper/ (a címben a nagybetű számít)

iPhone-on Safariban, Androidon Chrome-ban nyisd meg. Ha ikonként szeretnéd a kezdőképernyőn:
iPhone-on Megosztás → **Főképernyőhöz adás**, Androidon ⋮ → **Hozzáadás a kezdőképernyőhöz**.

Egyszeri beállítás a GitHubon: **Settings → Pages → Source: GitHub Actions**.

Az oldal induláskor megnézi, van-e újabb változat, és ha igen, azt tölti be. Ha a játék nyitva maradt egy
lapon, visszatéréskor egy „Új változat érhető el” gomb jelenik meg (`.github/web/frissites.js`).

A készítés lépései: `.github/workflows/web.yml` és `.github/web/build.sh`.

## Pszeudo-3D

A Godot 2D-s motorjának rétegtrükkjére épül
([cikk](https://godotengine.org/article/godot-32-will-get-pseudo-3d-support-2d-engine/)):
minden mélységhez egy `CanvasLayer` tartozik, amely követi a kamerát, de saját
méretaránnyal (`follow_viewport_scale`). A kisebb arányú rétegek távolabbinak
látszanak, a képernyő közepe az enyészpont.

| Mélység (arány) | Mi van ott |
|---|---|
| 0.018 / 0.035 / 0.06 | a háztetőről látszó város hátsó, középső és első házsora (`city_layer.gd`) |
| 0.12 | távoli panelházak az alsó emeletek ablakaiban |
| 0.25 | felhők (csak magasan, hogy sose kerüljenek a háztetők alá); a háztetőn helyettük lassú, távoli felhők (0.01) |
| 0.75 | hátsó fal: tapéta vagy csempe, ablakok (átlátszó üveggel), képek, emelettáblák |
| 0.78 | padlón álló bútorok |
| 0.80 | fali polcok és díszek, mennyezetről lógó tükörgömb |
| 0.86 | az égig érő paszuly szárai (a 8. emelettől fölfelé) |
| 0.75 – 1.03 | az emeletek padlója 15 szeletben (felülről a burkolat, alulról a mennyezet látszik) |
| 0.95 – 1.03 | a kaparófák lapjai 7 szeletben (látszik a tetejük, aljuk, oldaluk) |
| 0.99 | a kaparófák oszlopai |
| 1.00 | játéksík: cica, ellenségek, jutifalik, egerek |

A lapok és a padlók két legelső szelete a játéksík előtt van, ezért a szereplők láthatóan beljebb állnak.
Cini rajza saját `CanvasLayer`-en van: talajon a játéksíkkal egy mélységben, a levegőben minden lap és
padló előtt (`cat.gd`, `LAYER_STANDING` és `LAYER_AIRBORNE`).

A sprite-okat a réteg arányával visszaosztjuk (`depth.gd`), így a képernyőn minden
rajzpixel egyforma méretű: 1 rajzpixel = 2 képernyőpixel a 720 széles alapnál.

A paszuly járható leveleinek homlokképe a kaparófa-lapok homloklapjával van egy mélységben, mögötte 7
hátrafelé futó szelet adja a levél tetejét és fonákját; a vékony hajtások az oszlopok mélységében állnak.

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
| `tools/art/critters.py` | kutya, robotporszívó, tolvaj cica, egér, jutifali |
| `tools/art/lab_critters.py` | a felső emeletek ellenségei: kísérleti patkány, laboráns |
| `tools/art/env.py` | a nagyi szobájának fala és ablaka, város, felhők |
| `tools/art/themes.py` | az első öt szoba: falak, ablakok, képek, díszek, bútorok (`assets/themes/<id>/`) |
| `tools/art/themes_upper.py` | az 5–10. emelet szobái (konditerem, iskola, patkánynevelde, labor, játszóház, babos lakás) |
| `tools/art/chalk.py` | a Cicaiskola táblái: krétabetűk, krétarajzok, a játéktippek szövege |
| `tools/art/posts.py`, `posts_upper.py` | a témához illő kaparófák szintenként (`assets/posts/<id>/`) |
| `tools/art/bean.py` | az égig érő paszuly: szár, levelek, hüvelyek, a törött tartály, a fal indahálójának darabjai (`assets/bean/`) |
| `tools/art/bean_pads.py` | a paszuly járható levelei, vékony hajtásai, ezek tartálya és áttörései (`assets/bean/`) |
| `tools/art/hud.py` | szívek, panelek, ikonok |
| `tools/art/roof.py` | a háztető: mellvéd, tetőtárgyak, felhőpadló, galamb (`assets/roof/`) |
| `tools/art/city.py` | a háztetőről látszó város három rétege (`assets/roof/city_*.png`) |

Betűtípus: Press Start 2P (OFL), lásd `fonts/README.md`.

## Kód

| Fájl | Mit csinál |
|---|---|
| `scripts/main.gd` | összerakja a jelenetet, kamera, koppintások |
| `scripts/depth.gd` | mélységi rétegek kezelése |
| `scripts/cat.gd` | cica: mozgás, energia, életek, animáció |
| `scripts/level_generator.gd` | végtelen pálya szakaszokból: összefüggő macskabútorok, ellenségek, jutifalik |
| `scripts/zones.gd` | emeletek és szobatémák táblázata, nehézségi esélyek |
| `scripts/wall_layer.gd` | hátsó fal, témánként más képekkel, díszekkel, bútorokkal; a 8–10. emeleten a paszuly indahálója |
| `scripts/floor_layer.gd`, `floor_slice.gd` | az emeletek padlója (parketta, csempe, villogó táncparkett, cseréptető, felhő) |
| `scripts/sky_layer.gd` | égbolt, távoli város, felhők |
| `scripts/roof_layer.gd` | a háztető díszlete: mellvéd, tetőtárgyak, kéményfüst |
| `scripts/city_layer.gd` | a háztetőről látszó, alig mozduló város három rétege és a távoli felhők |
| `scripts/bean_layer.gd` | az égig érő paszuly szárai és a hajtások szobákon átmenő része a 8. emelettől, az áttört födémekkel |
| `scripts/bean_plan.gd` | a háztetőtől fölfelé: hol nőnek a szárak, a hajtások és a járható levelek |
| `scripts/bean_leaf.gd`, `bean_shoot.gd` | egy járható, rugózó levél; egy hajtás szárának egy darabja |
| `scripts/pickup.gd` | jutifali és egér |
| `scripts/enemy.gd` | ellenségek táblázatból: kutya, robotporszívó, tolvaj cica, patkány, laboráns, galamb |
| `scripts/hud.gd` | szívek, energiacsík, következő koppintás jelző |

A játékérzet számai (ugrásmagasság, energiaárak, sűrűség) a `cat.gd` és `zones.gd` elején vannak.

Új szobatéma: egy új bejegyzés a `zones.gd` `THEMES` listájába, a képei a `tools/art/themes.py`-ba
(vagy a `themes_upper.py`-ba), a kaparófái a `tools/art/posts.py`-ba (vagy a `posts_upper.py`-ba).
Új ellenség: egy új sor az `enemy.gd` `TYPES` táblájába és egy sprite-lap.
