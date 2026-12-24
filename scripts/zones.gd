## Emeletek (szintek) és szobatémák.
##
## Egy emelet 1024 px magas: alul padló, fölötte 5 sor kaparófa. Minden emelet
## más témájú szoba: a földszinttől a 10. emeletig tizenegy különböző, egyik
## sem ismétlődik. Új téma hozzáadása: egy új szótár a THEMES listába, a hozzá
## tartozó képek az assets/themes/<id>/ mappába (tools/art/themes.py és
## themes_upper.py), a kaparófái az assets/posts/<id>/ mappába (posts.py).
##
## A 8. emeleti laborban félresikerült egy kísérlet: onnan nő ki az égig érő
## paszuly (bean_layer.gd), ami a 9. és a 10. emeletet, a háztetőt és a
## felhőket is benövi (lásd overgrowth()).
extends RefCounted

const FLOOR_HEIGHT := 1024.0
const ROWS_PER_FLOOR := 6                       # a 0. sor maga a padló
const ROW_HEIGHT := FLOOR_HEIGHT / ROWS_PER_FLOOR

## "hang": a mennyezetről lógó díszek sorszámai; "shadow": a falra vetett árnyék színe.
## "boards": ennyi nagy falitábla váltakozik az ablakok között (a Cicaiskolában
## játéktippek krétával, lásd tools/art/chalk.py); ha nincs megadva, nincs tábla.
## Padlóstílusok: "planks" = hosszanti deszkák, "tiles" = sakktábla-csempe,
## "disco" = villogó színes táncparkett. A "moss" (0..1) mohát és leveleket
## szór a padlóra (a paszuly által benőtt emeleteken).
const THEMES := [
	{
		"id": "nagyi", "name": "Nagyi nappalija",
		"pictures": 3, "decor": 2, "furniture": 2, "hang": [], "shadow": Color(0.25, 0.15, 0.05, 0.22),
		"floor": {"style": "planks", "size": 96.0, "tones": [Color("b9814a"), Color("c48d55"), Color("ad7440"), Color("cf9a62")], "seam": Color("7a4f2a"), "face": Color("6e4626"), "edge": Color("e0b077")},
		"ceiling": Color("d8cdb6"),
	},
	{
		"id": "konyha", "name": "Halas konyha",
		"pictures": 3, "decor": 2, "furniture": 2, "hang": [], "shadow": Color(0.1, 0.2, 0.3, 0.2),
		"floor": {"style": "tiles", "size": 64.0, "tones": [Color("f2f0e8"), Color("3d6fa8")], "seam": Color("9aa7b5"), "face": Color("58606e"), "edge": Color("ffffff")},
		"ceiling": Color("dfe6ea"),
	},
	{
		"id": "disco", "name": "Macskadiszkó",
		"pictures": 3, "decor": 2, "furniture": 2, "hang": [0], "shadow": Color(0.0, 0.0, 0.05, 0.4),
		"floor": {"style": "disco", "size": 64.0, "tones": [Color("ff4fa3"), Color("35d0ff"), Color("ffd23f"), Color("8a5cff"), Color("3df28b"), Color("2a1a4a")], "seam": Color("160c2e"), "face": Color("24143f"), "edge": Color("ff8fd0")},
		"ceiling": Color("2b1c4d"),
	},
	{
		"id": "galeria", "name": "Cicagaléria",
		"pictures": 3, "decor": 2, "furniture": 2, "hang": [0], "shadow": Color(0.2, 0.18, 0.15, 0.2),
		"floor": {"style": "planks", "size": 64.0, "tones": [Color("d9c4a0"), Color("e3d0ae"), Color("cfb78f"), Color("ead9bb")], "seam": Color("a08a66"), "face": Color("7d6a4c"), "edge": Color("f6ecd6")},
		"ceiling": Color("e9e7e1"),
	},
	{
		"id": "rendelo", "name": "Állatorvosi rendelő",
		"pictures": 3, "decor": 2, "furniture": 2, "hang": [], "shadow": Color(0.05, 0.25, 0.2, 0.2),
		"floor": {"style": "tiles", "size": 80.0, "tones": [Color("cfeee2"), Color("a5dcc8")], "seam": Color("7fb8a4"), "face": Color("4f8a78"), "edge": Color("f2fffa")},
		"ceiling": Color("e4f1ed"),
	},
	{
		"id": "kondi", "name": "Cica-konditerem",
		"pictures": 3, "decor": 2, "furniture": 2, "hang": [1], "shadow": Color(0.1, 0.12, 0.2, 0.22),
		"floor": {"style": "tiles", "size": 64.0, "tones": [Color("465266"), Color("3f4a5c")], "seam": Color("2c3442"), "face": Color("20252e"), "edge": Color("f59a3c")},
		"ceiling": Color("dfe3e8"),
	},
	{
		"id": "iskola", "name": "Cicaiskola", "boards": 8,
		"pictures": 3, "decor": 2, "furniture": 2, "hang": [], "shadow": Color(0.25, 0.2, 0.08, 0.2),
		"floor": {"style": "planks", "size": 48.0, "tones": [Color("c9a064"), Color("d4ac70"), Color("be9458"), Color("dcb67c")], "seam": Color("8a6a3a"), "face": Color("6e5230"), "edge": Color("ecd09a")},
		"ceiling": Color("efe9d8"),
	},
	{
		"id": "patkany", "name": "Kísérleti patkánynevelde",
		"pictures": 3, "decor": 2, "furniture": 2, "hang": [], "shadow": Color(0.3, 0.2, 0.05, 0.2),
		"floor": {"style": "tiles", "size": 64.0, "tones": [Color("f6f6f2"), Color("f9c3cf")], "seam": Color("c9a0ac"), "face": Color("8a6f78"), "edge": Color("ffffff")},
		"ceiling": Color("f6efd8"),
	},
	{
		"id": "labor", "name": "Kísérleti labor",
		"pictures": 3, "decor": 2, "furniture": 2, "hang": [], "shadow": Color(0.05, 0.15, 0.2, 0.22),
		"floor": {"style": "tiles", "size": 96.0, "tones": [Color("b5bfc8"), Color("a8b3bd")], "seam": Color("5c6670"), "face": Color("3d6f78"), "edge": Color("f2c230"), "moss": 0.12},
		"ceiling": Color("dfe6ea"),
	},
	{
		"id": "jatszohaz", "name": "Romos játszóház",
		"pictures": 3, "decor": 2, "furniture": 2, "hang": [0], "shadow": Color(0.1, 0.15, 0.2, 0.25),
		"floor": {"style": "planks", "size": 64.0, "tones": [Color("9a8a6a"), Color("a8987a"), Color("8c7c5e"), Color("b3a486")], "seam": Color("4f4532"), "face": Color("4a4030"), "edge": Color("c9bd9c"), "moss": 0.45},
		"ceiling": Color("c9cfc4"),
	},
	{
		"id": "babos", "name": "Babbal benőtt lakás",
		"pictures": 3, "decor": 2, "furniture": 2, "hang": [0], "shadow": Color(0.15, 0.2, 0.05, 0.25),
		"floor": {"style": "planks", "size": 80.0, "tones": [Color("735030"), Color("7d5a38"), Color("694828"), Color("876242")], "seam": Color("3a2416"), "face": Color("3a2416"), "edge": Color("4db55c"), "moss": 0.8},
		"ceiling": Color("e6dcc8"),
	},
]

## A szobák fölött: a ROOF_STORY. szint a háztető (a 10. emelet fölött),
## efölött felhőszintek jönnek, amíg nincsenek újabb zónák.
const ROOF_STORY := 11
const ROOF_THEME := {
	"id": "teto", "name": "Háztető",
	"floor": {"style": "roof", "size": 48.0, "tones": [Color("c65d3f"), Color("b9533a"), Color("d06a48"), Color("a4432f"), Color("cf7350")], "seam": Color("6e2a1e"), "face": Color("5f7884"), "edge": Color("c9dbe2")},
	"ceiling": Color("d8cdb6"),
}
const CLOUD_THEME := {
	"id": "felho", "name": "Felhők között",
	"floor": {"style": "cloud", "size": 192.0, "tones": [Color("ffffff")], "seam": Color("a9c9e2"), "face": Color("ecf5fb"), "edge": Color("ffffff")},
	"ceiling": Color("cfe3f2"),
}


## Igaz a háztetőn és fölötte (ott már nincs szoba, se fal).
static func is_roof_zone(floor_index: int) -> bool:
	return floor_index >= ROOF_STORY


## A szint témája: szoba, háztető vagy felhőszint.
static func zone_theme(floor_index: int) -> Dictionary:
	if floor_index == ROOF_STORY:
		return ROOF_THEME
	if floor_index > ROOF_STORY:
		return CLOUD_THEME
	return theme(floor_index)


## A szint neve a kijelzőn.
static func floor_label(floor_index: int) -> String:
	if floor_index <= 0:
		return "Földszint"
	if floor_index == ROOF_STORY:
		return "Háztető"
	if floor_index > ROOF_STORY:
		return "%d. felhő" % (floor_index - ROOF_STORY)
	return "%d. emelet" % floor_index


static func floor_of_y(y: float) -> int:
	return maxi(0, floori(-y / FLOOR_HEIGHT))


static func floor_y(floor_index: int) -> float:
	return -floor_index * FLOOR_HEIGHT


static func theme(floor_index: int) -> Dictionary:
	return THEMES[posmod(floor_index, THEMES.size())]


## Az égig érő paszuly ezen az emeleten nő ki a padlóból (a Kísérleti labor).
const BEAN_STORY := 8


## Mennyire nőtte be a paszuly a szintet (0 = semennyire, 1 = teljesen):
## ekkora eséllyel tekeredik inda egy kaparófára, lóg le egy lapról, kúszik a
## falra. A laborból indul és ott már mindent behálóz, a 9. és 10. emeletet
## szinte teljesen beborítja, a háztetőn ritkul; a felhők között már maga a
## paszuly a kaparófa.
static func overgrowth(floor_index: int) -> float:
	match floor_index:
		8:
			return 0.6
		9:
			return 0.8
		10:
			return 0.95
		11:
			return 0.4
	return 0.0


## Melyik témában járhat robotporszívó: csak ahol tényleg takarítanak vele
## (lakás, konyha, múzeum). A diszkóban, a rendelőben, a háztetőn és a
## felhőkben nincs porszívó, a helyét kutya veszi át.
const VACUUM_THEMES := ["nagyi", "konyha", "galeria"]

## Ahol a kutya helyett a szoba saját ellensége jár (enemy.gd TYPES).
const THEME_ENEMY := {"galeria": "thief", "patkany": "rat", "labor": "labor"}

## Ezekben a szobákban egyáltalán nincs ellenség (a paszuly mindenkit elüldözött).
const NO_ENEMY_THEMES := ["jatszohaz", "babos"]


## Játékmenet-esélyek emeletenként.
## Ellenségek emeletenként (a játékos kérése, 2026-12-15 és 2026-12-21):
##   földszint (0): egyáltalán nincs ellenség
##   1. emelet: csak robotporszívó
##   2. emelet: csak kutya
##   3. emelettől: kutya és porszívó fele-fele, a 3. emeleten kevés, feljebb több
##   a múzeumban (Cicagaléria) kutya helyett maszkos tolvaj cica jár
##   a patkányneveldében (7.) csak patkány, a laborban (8.) csak laboráns
##   a romos játszóházban (9.) és a babos lakásban (10.) nincs ellenség
##   porszívó csak a VACUUM_THEMES szobákban, máshol a helyén is kutya
##   a háztetőn és fölötte ezen felül galambok (lásd level_generator.gd)
static func rules(floor_index: int) -> Dictionary:
	var f := maxi(0, floor_index)
	var on_platform := 0.0   # ellenség esélye egy hosszú lapon
	var on_floor := 0.0      # ellenség esélye a padló egy szakaszán
	var dog_share := 0.0     # az ellenségek ekkora része kutya, a többi porszívó
	match f:
		0:
			pass
		1:
			on_platform = 0.20
			on_floor = 0.28
			dog_share = 0.0
		2:
			on_platform = 0.20
			on_floor = 0.28
			dog_share = 1.0
		3:
			on_platform = 0.12
			on_floor = 0.16
			dog_share = 0.5
		_:
			on_platform = minf(0.28 + 0.02 * (f - 4), 0.45)
			on_floor = minf(0.38 + 0.02 * (f - 4), 0.55)
			dog_share = 0.5
	var theme_id: String = zone_theme(f)["id"]
	if not VACUUM_THEMES.has(theme_id):
		dog_share = 1.0
	var dog_kind: String = THEME_ENEMY.get(theme_id, "dog")
	if NO_ENEMY_THEMES.has(theme_id):
		on_platform = 0.0
		on_floor = 0.0
	return {
		"enemy_on_platform": on_platform,
		"enemy_on_floor": on_floor,
		"dog_share": dog_share,
		"dog_kind": dog_kind,
		"treat_chance": 0.42,
		"mouse_chance": 0.10,
	}
