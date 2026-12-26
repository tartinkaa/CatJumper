## Kilátás az ablakokon át: égbolt, távoli panelházak (0.12) és felhők (0.25).
## Minél távolabbi egy réteg, annál lassabban mozdul a kamerával.
## Felhő csak olyan magasan van, ahol a képernyőn már soha nem kerülhet a
## háztetők vonala alá (kb. a 3. emelettől látszanak, fent az égen). A háztetőn
## eltűnnek: ott a város fölött külön, távoli felhők vannak (city_layer.gd).
extends Node

const CityLayer := preload("res://scripts/city_layer.gd")
const SKY := preload("res://assets/sky.png")
const SKYLINE := preload("res://assets/skyline.png")
const CLOUDS := preload("res://assets/clouds.png")

const S_CITY := 0.12
const S_CLOUD := 0.25
const CITY_TOP := -1640.0          # a város teteje a réteg egységeiben
const CLOUD_CELL := Vector2(1300, 1000)
const CLOUD_TOP_ROW := -6            # e cellasor (y < -5000) alatt nincs felhő

var depth: Node
var _city: Sprite2D
var _haze: Polygon2D
var _city_tile_w := 1.0
var _clouds := {}


func build() -> void:
	# égbolt: a legeslegalsó réteg, nem mozog
	var back := CanvasLayer.new()
	back.layer = -3000
	add_child(back)
	var sky := TextureRect.new()
	sky.texture = SKY
	sky.stretch_mode = TextureRect.STRETCH_SCALE
	sky.set_anchors_preset(Control.PRESET_FULL_RECT)
	sky.mouse_filter = Control.MOUSE_FILTER_IGNORE
	back.add_child(sky)

	var tiles := 6
	var size := SKYLINE.get_size()
	_city_tile_w = size.x * depth.PX / S_CITY
	_city = depth.sprite(SKYLINE, S_CITY, Vector2(0, CITY_TOP), Rect2(0, 0, size.x * tiles, size.y), Vector2.ZERO)
	_city.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_haze = Polygon2D.new()
	_haze.color = Color("7fa4c4")
	var base_y: float = CITY_TOP + size.y * depth.PX / S_CITY - 1.0
	var wdt := _city_tile_w * tiles
	_haze.polygon = PackedVector2Array([Vector2(0, base_y), Vector2(wdt, base_y), Vector2(wdt, base_y + 60000.0), Vector2(0, base_y + 60000.0)])
	depth.layer(S_CITY).add_child(_haze)


func update_around(center: Vector2, view: Vector2) -> void:
	# a város csempéje a kamerával együtt lépked
	var x := (floorf(center.x / _city_tile_w) - 3.0) * _city_tile_w
	_city.position.x = x
	_haze.position.x = x

	var half := view * 0.5 / S_CLOUD
	var x0 := floori((center.x - half.x) / CLOUD_CELL.x) - 1
	var x1 := floori((center.x + half.x) / CLOUD_CELL.x) + 1
	var y0 := floori((center.y - half.y) / CLOUD_CELL.y) - 1
	var y1 := mini(CLOUD_TOP_ROW, floori((center.y + half.y) / CLOUD_CELL.y) + 1)
	for cy in range(y0, y1 + 1):
		for cx in range(x0, x1 + 1):
			var k := Vector2i(cx, cy)
			if _clouds.has(k):
				continue
			var h := absi(hash([cx, cy, 77]))
			var node: Node = null
			if h % 10 < 7:
				var pos := Vector2(cx, cy) * CLOUD_CELL + Vector2(h / 16 % 900, h / 4096 % 700)
				node = depth.sprite(CLOUDS, S_CLOUD, pos, Rect2((h / 3 % 3) * 72, 0, 72, 24), Vector2.ZERO)
			_clouds[k] = node
	var alpha := CityLayer.near_clouds(center.y)
	for k in _clouds.keys():
		if k.x < x0 - 1 or k.x > x1 + 1 or k.y < y0 - 1 or k.y > y1 + 1:
			if _clouds[k] != null:
				_clouds[k].queue_free()
			_clouds.erase(k)
		elif _clouds[k] != null:
			_clouds[k].modulate.a = alpha
