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


static func floor_of_y(y: float) -> int:
	return maxi(0, floori(-y / FLOOR_HEIGHT))


static func floor_y(floor_index: int) -> float:
	return -floor_index * FLOOR_HEIGHT


static func theme(floor_index: int) -> Dictionary:
	return THEMES[posmod(floor_index, THEMES.size())]


## Játékmenet-esélyek emeletenként.
## Ellenségek emeletenként (a játékos kérése, 2026-12-15):
##   földszint (0): egyáltalán nincs ellenség
##   1. emelet: csak robotporszívó
##   2. emelet: csak kutya
##   3. emelet: kutya és porszívó, de kevés
##   4. emelettől: kutya és porszívó, több (feljebb lassan még több)
static func rules(floor_index: int) -> Dictionary:
	var f := maxi(0, floor_index)
	var on_platform := 0.0   # ellenség esélye egy hosszú lapon
	var on_floor := 0.0      # ellenség esélye a padló egy szakaszán
	var dog_share := 0.0     # az ellenségek ekkora része kutya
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
	return {
		"enemy_on_platform": on_platform,
		"enemy_on_floor": on_floor,
		"dog_share": dog_share,
		"treat_chance": 0.42,
		"mouse_chance": 0.10,
	}
