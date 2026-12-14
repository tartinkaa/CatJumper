## Zónák (szintek) leírása magasság szerint.
## Új zóna (pl. tető, szivárványföld, macskamennyország, repülők, űr) hozzáadása:
## csak egy új szótárt kell a listához fűzni nagyobb "from_floor" értékkel.
extends RefCounted

const ROW_HEIGHT := 170.0      # két platformsor közti függőleges távolság (px)
const FLOOR_HEIGHT := 1024.0   # egy emelet magassága (a fal 3 csempetömbje)

static var _list: Array = []

static func all() -> Array:
	if _list.is_empty():
		_list = [
			{
				"id": "interior",
				"name": "Panelház",
				"from_floor": 0,
				"platform_chance": 0.42,  # egy cellában lesz-e kaparófa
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

static func floor_of_y(y: float) -> int:
	return maxi(0, floori(-y / FLOOR_HEIGHT))

static func for_row(row: int) -> Dictionary:
	return for_floor(floor_of_y(-row * ROW_HEIGHT))
