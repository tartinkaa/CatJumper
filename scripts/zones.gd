## Emeletek (szintek) és szobatémák.
##
## Egy emelet 1024 px magas: alul padló, fölötte 5 sor kaparófa. Minden emelet
## más témájú szoba; a témák körbeforognak. Új téma hozzáadása: egy új szótár
## a THEMES listába, és a hozzá tartozó képek az assets/themes/<id>/ mappába
## (lásd tools/art/themes.py).
extends RefCounted

const FLOOR_HEIGHT := 1024.0
const ROWS_PER_FLOOR := 6                       # a 0. sor maga a padló
const ROW_HEIGHT := FLOOR_HEIGHT / ROWS_PER_FLOOR

## "hang": a mennyezetről lógó díszek sorszámai; "shadow": a falra vetett árnyék színe.
## Padlóstílusok: "planks" = hosszanti deszkák, "tiles" = sakktábla-csempe,
## "disco" = villogó színes táncparkett.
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


## Melyik témában járhat robotporszívó: csak ahol tényleg takarítanak vele
## (lakás, konyha, múzeum). A diszkóban, a rendelőben, a háztetőn és a
## felhőkben nincs porszívó, a helyét kutya veszi át.
const VACUUM_THEMES := ["nagyi", "konyha", "galeria"]


## Játékmenet-esélyek emeletenként.
## Ellenségek emeletenként (a játékos kérése, 2026-12-15 és 2026-12-21):
##   földszint (0): egyáltalán nincs ellenség
##   1. emelet: csak robotporszívó
##   2. emelet: csak kutya
##   3. emelettől: kutya és porszívó fele-fele, a 3. emeleten kevés, feljebb több
##   a múzeumban (Cicagaléria) kutya helyett maszkos tolvaj cica jár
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
	var dog_kind := "thief" if theme_id == "galeria" else "dog"
	return {
		"enemy_on_platform": on_platform,
		"enemy_on_floor": on_floor,
		"dog_share": dog_share,
		"dog_kind": dog_kind,
		"treat_chance": 0.42,
		"mouse_chance": 0.10,
	}
