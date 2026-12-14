## Véletlen, de determinisztikus pályagenerátor.
## A világ cellákra van osztva (oszlop = cx, platformsor = row). Minden cella
## tartalma a (seed, cx, row) hármasból jön, így ugyanoda visszatérve ugyanaz a
## pálya fogad. Oldalra végtelen, felfelé végtelen; a cellák csak a kamera
## közelében léteznek. A zóna-beállításokat a sor magassága alapján olvassa.
extends Node2D

const Zones := preload("res://scripts/zones.gd")
const Platform := preload("res://scripts/platform.gd")
const Pickup := preload("res://scripts/pickup.gd")
const Dog := preload("res://scripts/dog.gd")

const CELL_W := 240.0
const ROW_H := Zones.ROW_HEIGHT
const SPAWN_SAFE_CELLS := 1      # a kezdőhely körül nincs kutya

var seed_value := 0
var _cells := {}          # Vector2i -> Node2D
var _collected := {}      # felvett jutifalik kulcsai


func _rng(cx: int, row: int, salt := 0) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.seed = hash([seed_value, cx, row, salt])
	return r


static func row_y(row: int) -> float:
	return -row * ROW_H


func update_around(center: Vector2, view: Vector2) -> void:
	var x0 := floori((center.x - view.x * 0.5) / CELL_W) - 2
	var x1 := floori((center.x + view.x * 0.5) / CELL_W) + 2
	var r0 := maxi(0, floori(-(center.y + view.y * 0.5) / ROW_H) - 2)
	var r1 := floori(-(center.y - view.y * 0.5) / ROW_H) + 3
	for row in range(r0, r1 + 1):
		for cx in range(x0, x1 + 1):
			var k := Vector2i(cx, row)
			if not _cells.has(k):
				_cells[k] = _make_cell(cx, row)
	# távoli cellák törlése
	for k in _cells.keys():
		if k.x < x0 - 2 or k.x > x1 + 2 or k.y < r0 - 2 or k.y > r1 + 2:
			_cells[k].queue_free()
			_cells.erase(k)


func _make_cell(cx: int, row: int) -> Node2D:
	var node := Node2D.new()
	add_child(node)
	var zone: Dictionary = Zones.for_row(row)
	var rng := _rng(cx, row)
	var near_spawn := absi(cx) <= SPAWN_SAFE_CELLS and row <= 1

	if row == 0:
		# A padló maga végtelen (lásd main.gd); itt csak tárgyak és kutyák jönnek.
		var gx := cx * CELL_W + CELL_W * 0.5
		if not near_spawn and rng.randf() < float(zone["dog_chance"]) * 0.8:
			_add_dog(node, gx, 0.0, cx * CELL_W + 20.0, (cx + 1) * CELL_W - 20.0)
		elif rng.randf() < float(zone["treat_chance"]) * 0.7:
			_add_pickup(node, "treat", Vector2(gx, -34), cx, row)
		return node

	# Minden 3 cellás csoportban legalább egy kaparófa legyen, hogy mindig legyen hova ugrani.
	var group := floori(cx / 3.0)
	var forced_idx := _rng(group, row, 7).randi_range(0, 2)
	var forced := posmod(cx, 3) == forced_idx
	if not forced and rng.randf() >= float(zone["platform_chance"]):
		return node

	var w := rng.randf_range(120.0, 220.0)
	var x := cx * CELL_W + rng.randf_range(w * 0.5 - 10.0, CELL_W - w * 0.5 + 10.0)
	var y := row_y(row) + rng.randf_range(-14.0, 14.0)
	var p := Platform.new()
	p.setup(w)
	p.position = Vector2(x, y)
	node.add_child(p)

	if not near_spawn and row >= 2 and w >= 160.0 and rng.randf() < float(zone["dog_chance"]):
		_add_dog(node, x, y, x - w * 0.5 + 26.0, x + w * 0.5 - 26.0)
	elif rng.randf() < float(zone["mouse_chance"]):
		_add_pickup(node, "mouse", Vector2(x + rng.randf_range(-w * 0.3, w * 0.3), y - 22), cx, row)
	elif rng.randf() < float(zone["treat_chance"]):
		_add_pickup(node, "treat", Vector2(x + rng.randf_range(-w * 0.3, w * 0.3), y - 40), cx, row)
	return node


func _add_dog(parent: Node2D, x: float, y: float, lx: float, rx: float) -> void:
	var d := Dog.new()
	d.setup(lx, rx)
	d.position = Vector2(x, y)
	parent.add_child(d)


func _add_pickup(parent: Node2D, kind: String, pos: Vector2, cx: int, row: int) -> void:
	var key := "%d:%d" % [cx, row]
	if _collected.has(key):
		return
	var p := Pickup.new()
	p.setup(kind, key)
	p.position = pos
	p.collected.connect(func(k: String) -> void: _collected[k] = true)
	parent.add_child(p)
