## Az égig érő paszuly.
##
## A 8. emeleti Kísérleti labor padlóján (zones.gd BEAN_STORY) szétrepedt
## kísérleti tartályokból vastag, fonott szárak nőnek ki, köztük egy-egy
## vékonyabb, kanyargó hajtás is. Áttörik a 9. és a 10. emelet födémét meg a
## háztetőt, és a felhők fölé, a végtelenbe nyúlnak; minden áttört szinten
## törmelék (a felhőkön feltolt pamacsok) veszi körül őket.
## A szárakról nagy levelek és babhüvelyek ágaznak ki.
##
## A szárak a fal és a bútorok előtt, de a kaparófák mögött állnak (0.86-os
## mélység), így Cinit soha nem takarják. A képek: assets/bean/ (tools/art/bean.py).
##
## A háztetőtől fölfelé a szárak járható leveleit a level_generator.gd építi
## (bean_plan.gd terve szerint); itt ott már csak hüvelyek nőnek a száron, hogy
## díszlevelet ne lehessen járható levélnek nézni.
extends Node

const Zones := preload("res://scripts/zones.gd")
const BeanPlan := preload("res://scripts/bean_plan.gd")
const TRUNK := preload("res://assets/bean/trunk.png")
const BASE := preload("res://assets/bean/base.png")
const HOLE := preload("res://assets/bean/hole.png")
const SHOOT_TANK := preload("res://assets/bean/shoot_tank.png")
const SHOOT_HOLE := preload("res://assets/bean/shoot_hole.png")
const CLOUD_HOLE := preload("res://assets/bean/cloud_hole.png")
const BeanShoot := preload("res://scripts/bean_shoot.gd")
const PODS := preload("res://assets/bean/pods.png")
const LEAVES := [
	preload("res://assets/bean/leaf0.png"),
	preload("res://assets/bean/leaf1.png"),
	preload("res://assets/bean/leaf2.png"),
]

const S := 0.86                      # a szár mélysége (a födém szeletei között)
const S_HOLE := 0.87                 # a feltört födém törmeléke közvetlenül a szár előtt
const PART_STEP := 150.0             # ilyen sűrűn nőhet levél vagy hüvely a száron (világ-px)
const LEAF_INSET := 16.0             # a levél szára ennyi rajzpixellel a szár széle mögül indul
const ROOF_CLEAR := 120.0            # a háztető padlója alatt ennyivel már nincs díszlevél
const CLOUD_HOLE_DROP := 5.0         # a felszakadt felhő képe ennyi rajzpixellel lóg a járószint alá
const KEEP_MARGIN := 300.0           # a képernyőn túl ennyivel előre elkészül

var depth: Node
var seed_value := 0
var bean_plan: BeanPlan              # a szárak helye
var _u := 1.0                        # egy rajzpixel a szár rétegének egységeiben
var _base_y := 0.0                   # a labor padlója
var _trunk_bottom := 0.0             # a szár alja: a tartályból kilépő szár teteje
var _tile := 1.0                     # a szár ismétlődő darabjának magassága (világ-px)
var _stalks := {}                    # szár sorszáma -> {"trunk": Sprite2D, "nodes": Array, "rows": Vector2i}
var _parts := {}                     # Vector2i(szár, hely) -> Array[Node]
var _holes := {}                     # Vector2i(szár, emelet) -> Node
var _shoots := {}                    # Vector2i(szár, emelet) -> Array[Node]: a szár melletti hajtás darabjai


func build() -> void:
	_u = depth.PX / S
	_base_y = Zones.floor_y(Zones.BEAN_STORY)
	_trunk_bottom = _base_y - BASE.get_height() * _u
	_tile = TRUNK.get_height() * _u


func stalk_x(i: int) -> float:
	return bean_plan.trunk_x(i)


func update_around(center: Vector2, view: Vector2) -> void:
	var half := view * 0.5 / S
	var top := center.y - half.y - KEEP_MARGIN
	var bottom := center.y + half.y + KEEP_MARGIN
	if top > _base_y:
		# a labor padlója alatt nincs paszuly
		_clear()
		return
	var i0 := floori((center.x - half.x - KEEP_MARGIN) / BeanPlan.TRUNK_SPACING) - 1
	var i1 := floori((center.x + half.x + KEEP_MARGIN) / BeanPlan.TRUNK_SPACING) + 1
	for i in range(i0, i1 + 1):
		if not _stalks.has(i):
			_stalks[i] = _make_stalk(i)
		_update_trunk(i, top, bottom)
		_update_parts(i, top, bottom)
		_update_holes(i, top, bottom)
		_update_shoots(i, top, bottom)
	for i in _stalks.keys():
		if i < i0 or i > i1:
			_free_stalk(i)


func _clear() -> void:
	for i in _stalks.keys():
		_free_stalk(i)


func _free_stalk(i: int) -> void:
	for n in _stalks[i]["nodes"]:
		if is_instance_valid(n):
			n.queue_free()
	_stalks.erase(i)
	for k in _parts.keys():
		if k.x == i:
			_free_nodes(_parts[k])
			_parts.erase(k)
	for k in _holes.keys():
		if k.x == i:
			_holes[k].queue_free()
			_holes.erase(k)
	for k in _shoots.keys():
		if k.x == i:
			_free_nodes(_shoots[k])
			_shoots.erase(k)


func _free_nodes(nodes: Array) -> void:
	for n in nodes:
		if is_instance_valid(n):
			n.queue_free()


## A szár töve (a szétrepedt tartály) és maga a szár; a szár hosszát az
## _update_trunk állítja be ahhoz, ami éppen látszik.
func _make_stalk(i: int) -> Dictionary:
	var x := stalk_x(i)
	var base: Sprite2D = depth.sprite(BASE, S, Vector2(x, _base_y), Rect2(), Vector2(0.5, 1.0))
	base.z_index = 2
	var trunk: Sprite2D = depth.sprite(TRUNK, S, Vector2(x, _trunk_bottom), Rect2(0, 0, TRUNK.get_width(), TRUNK.get_height()), Vector2(0.5, 1.0))
	trunk.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	trunk.z_index = 1
	return {"trunk": trunk, "nodes": [base, trunk], "rows": Vector2i(-1, -1)}


## A szárból csak a látható rész létezik: egész ismétlődő darabokban nő és
## fogy, így a fonat mintája mindig a tartályból kilépő szárhoz illeszkedik.
func _update_trunk(i: int, top: float, bottom: float) -> void:
	var st: Dictionary = _stalks[i]
	var trunk: Sprite2D = st["trunk"]
	var t0 := maxi(0, floori((_trunk_bottom - bottom) / _tile))
	var t1 := maxi(t0 + 1, ceili((_trunk_bottom - top) / _tile))
	var rows := Vector2i(t0, t1)
	if rows == st["rows"]:
		return
	st["rows"] = rows
	var h := (t1 - t0) * TRUNK.get_height()
	trunk.region_rect = Rect2(0, 0, TRUNK.get_width(), h)
	trunk.offset = Vector2(-roundf(TRUNK.get_width() * 0.5), -h)
	trunk.position.y = _trunk_bottom - t0 * _tile


## Levelek és hüvelyek a szár két oldalán, helyenként véletlenül.
func _update_parts(i: int, top: float, bottom: float) -> void:
	var j0 := maxi(1, floori((_trunk_bottom - bottom) / PART_STEP))
	var j1 := floori((_trunk_bottom - top) / PART_STEP)
	for j in range(j0, j1 + 1):
		var k := Vector2i(i, j)
		if not _parts.has(k):
			_parts[k] = _make_part(i, j)
	for k in _parts.keys():
		if k.x == i and (k.y < j0 - 1 or k.y > j1 + 1):
			_free_nodes(_parts[k])
			_parts.erase(k)


func _make_part(i: int, j: int) -> Array:
	var nodes: Array = []
	var h := absi(hash([seed_value, i, j, 271]))
	if h % 4 == 0:
		return nodes                                   # itt csupasz a szár
	var x := stalk_x(i)
	var y := roundf(_trunk_bottom - j * PART_STEP - float(h / 16 % 60))
	var side := 1.0 if (j + h / 4) % 2 == 0 else -1.0
	var edge := (TRUNK.get_width() * 0.5 - LEAF_INSET) * _u
	if h / 1024 % 6 == 0:
		# babhüvelyek: a szár oldaláról lógnak le
		var pods: Sprite2D = depth.sprite(PODS, S, Vector2(x + side * (edge + 10.0 * _u), y), Rect2(), Vector2(0.5, 0.0))
		pods.z_index = 2
		nodes.append(pods)
		return nodes
	if y < Zones.floor_y(Zones.ROOF_STORY) + ROOF_CLEAR:
		return nodes
	var tex: Texture2D = LEAVES[h / 64 % LEAVES.size()]
	var leaf: Sprite2D = depth.sprite(tex, S, Vector2(x + side * edge, y), Rect2(), Vector2(0.0 if side > 0.0 else 1.0, 0.5))
	leaf.flip_h = side < 0.0
	leaf.z_index = 0                                   # a levél szára a fonat mögül bújik elő
	nodes.append(leaf)
	return nodes


## Ahol a szár áttör egy födémet (9. és 10. emelet, háztető), törmelék és
## felszakadt padlódeszkák veszik körül; a felhőszinteken feltolt pamacsok.
func _update_holes(i: int, top: float, bottom: float) -> void:
	var f0 := maxi(Zones.BEAN_STORY + 1, ceili(-bottom / Zones.FLOOR_HEIGHT))
	var f1 := floori(-top / Zones.FLOOR_HEIGHT)
	for f in range(f0, f1 + 1):
		var k := Vector2i(i, f)
		if _holes.has(k):
			continue
		var y := Zones.floor_y(f)
		var sp: Sprite2D
		if f <= Zones.ROOF_STORY:
			sp = depth.sprite(HOLE, S_HOLE, Vector2(stalk_x(i), y), Rect2(), Vector2(0.5, 1.0))
		else:
			sp = depth.sprite(CLOUD_HOLE, S_HOLE, Vector2(stalk_x(i), y + CLOUD_HOLE_DROP * depth.PX / S_HOLE), Rect2(), Vector2(0.5, 1.0))
		sp.z_index = 6                                 # a födém szelete fölött, a közelebbi szeletek mögött
		_holes[k] = sp
	for k in _holes.keys():
		if k.x == i and (k.y < f0 or k.y > f1):
			_holes[k].queue_free()
			_holes.erase(k)


## A szár melletti vékony hajtás a laborból a háztetőig (onnan fölfelé a
## level_generator.gd rajzolja a járható leveleivel): törött tartályból nő ki,
## és a födémeket ugyanúgy áttöri, mint a vastag szár.
func _update_shoots(i: int, top: float, bottom: float) -> void:
	var plant := 2 * i + 1
	var tank_top := _base_y - SHOOT_TANK.get_height() * _u
	for f in range(Zones.BEAN_STORY, Zones.ROOF_STORY):
		var k := Vector2i(i, f)
		var y0 := Zones.floor_y(f)
		var y1 := Zones.floor_y(f + 1)
		var seen := y1 < bottom and y0 > top
		if seen and not _shoots.has(k):
			var nodes: Array = []
			var shoot := BeanShoot.new()
			shoot.plan = bean_plan
			shoot.plant = plant
			shoot.y_bottom = tank_top if f == Zones.BEAN_STORY else y0
			shoot.y_top = y1
			shoot.root_y = tank_top
			shoot.s = S
			shoot.px = depth.PX
			shoot.z_index = 1
			depth.layer(S).add_child(shoot)
			nodes.append(shoot)
			if f == Zones.BEAN_STORY:
				var tank: Sprite2D = depth.sprite(SHOOT_TANK, S, Vector2(bean_plan.plant_x(plant, tank_top), _base_y), Rect2(), Vector2(0.5, 1.0))
				tank.z_index = 2
				nodes.append(tank)
			else:
				var hole: Sprite2D = depth.sprite(SHOOT_HOLE, S_HOLE, Vector2(bean_plan.plant_x(plant, y0), y0), Rect2(), Vector2(0.5, 1.0))
				hole.z_index = 6
				nodes.append(hole)
			_shoots[k] = nodes
		elif not seen and _shoots.has(k):
			_free_nodes(_shoots[k])
			_shoots.erase(k)
