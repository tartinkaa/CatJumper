## Zónák (szintek) leírása magasság szerint.
## Új zóna (pl. tető, szivárványföld, macskamennyország, repülők, űr) hozzáadása:
## csak egy új szótárt kell a listához fűzni nagyobb "from_floor" értékkel.
extends RefCounted

const ROW_HEIGHT := 170.0      # két platformsor közti függőleges távolság (px)
const ROWS_PER_FLOOR := 6      # ennyi platformsor egy panelházi emelet
const FLOOR_HEIGHT := ROW_HEIGHT * ROWS_PER_FLOOR

static var _list: Array = []

static func all() -> Array:
	if _list.is_empty():
		_list = [
			{
				"id": "interior",
				"name": "Panelház",
				"from_floor": 0,
				"wall": Color("efe0bd"),
				"wall_stripe": Color("e4d0a5"),
				"slab": Color("9a958c"),
				"platform_chance": 0.42,   # egy cellában lesz-e kaparófa
				"treat_chance": 0.30,     # jutifali esélye platformonként
				"mouse_chance": 0.08,     # egér esélye platformonként
				"dog_chance": 0.16,       # kutya esélye (széles platformon)
			},
			# Példa a következő zónára (később):
			# { "id": "roof", "name": "Panelház teteje", "from_floor": 10, ... },
		]
	return _list

static func for_floor(floor_index: int) -> Dictionary:
	var result: Dictionary = all()[0]
	for z in all():
		if floor_index >= int(z["from_floor"]):
			result = z
	return result

static func floor_of_row(row: int) -> int:
	return floori(float(row) / ROWS_PER_FLOOR)

static func for_row(row: int) -> Dictionary:
	return for_floor(floor_of_row(row))
