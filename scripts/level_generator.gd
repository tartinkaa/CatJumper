## Véletlen, de determinisztikus pályagenerátor.
## A világ cellákra van osztva (oszlop = cx, platformsor = row). Minden cella
## tartalma a (seed, cx, row) hármasból jön, így ugyanoda visszatérve ugyanaz a
## pálya fogad. Oldalra és felfelé végtelen; a cellák csak a kamera közelében
## léteznek. A zóna-beállításokat a sor magassága alapján olvassa.
##
## Egy kaparófa lapja 7 mélységi szeletből áll (lásd depth.gd), ettől látszik
## térbelinek: felülről a teteje, alulról az alja, oldalról az éle is látható.
extends Node

const Zones := preload("res://scripts/zones.gd")
const Pickup := preload("res://scripts/pickup.gd")
const Dog := preload("res://scripts/dog.gd")

const PADS := preload("res://assets/pads.png")
const POST := preload("res://assets/post.png")
const TOYS := preload("res://assets/toys.png")

const CELL_W := 240.0
const ROW_H := Zones.ROW_HEIGHT
const SPAWN_SAFE_CELLS := 1      # a kezdőhely körül nincs kutya

const PAD_WIDTHS_ART := [60, 70, 80, 90, 100, 110]    # rajzpixelben; a világban ennek kétszerese
const PAD_H_ART := 12
const PAD_CELL_W := 112
const PAD_COLORS := 3
const PAD_SLICES := [0.961, 0.974, 0.987, 1.0, 1.013, 1.026, 1.039]

var seed_value := 0
var depth: Node
var _cells := {}          # Vector2i -> Array[Node]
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
			for n in _cells[k]:
				if is_instance_valid(n):
					n.queue_free()
			_cells.erase(k)


func _make_cell(cx: int, row: int) -> Array:
	var nodes: Array = []
	var zone: Dictionary = Zones.for_row(row)
	var rng := _rng(cx, row)
	var near_spawn := absi(cx) <= SPAWN_SAFE_CELLS and row <= 1

	if row == 0:
		# A padló maga végtelen (lásd floor_layer.gd); itt csak tárgyak és kutyák jönnek.
		var gx := cx * CELL_W + CELL_W * 0.5
		if not near_spawn and rng.randf() < float(zone["dog_chance"]) * 0.8:
			nodes.append(_add_dog(gx, 0.0, cx * CELL_W + 30.0, (cx + 1) * CELL_W - 30.0))
		elif rng.randf() < float(zone["treat_chance"]) * 0.7:
			_add_pickup(nodes, "treat", Vector2(gx, -30), cx, row)
		return nodes

	# Minden 3 cellás csoportban legalább egy kaparófa legyen, hogy mindig legyen hova ugrani.
	var group := floori(cx / 3.0)
	var forced_idx := _rng(group, row, 7).randi_range(0, 2)
	var forced := posmod(cx, 3) == forced_idx
	if not forced and rng.randf() >= float(zone["platform_chance"]):
		return nodes

	var wi := rng.randi_range(0, PAD_WIDTHS_ART.size() - 1)
	var w: float = PAD_WIDTHS_ART[wi] * depth.PX
	var x := cx * CELL_W + rng.randf_range(w * 0.5 - 10.0, CELL_W - w * 0.5 + 10.0)
	var y := row_y(row) + rng.randf_range(-14.0, 14.0)
	x = roundf(x * 0.5) * 2.0
	y = roundf(y * 0.5) * 2.0
	_add_platform(nodes, x, y, wi, rng.randi_range(0, PAD_COLORS - 1), rng.randi_range(0, 2))

	if not near_spawn and row >= 2 and w >= 160.0 and rng.randf() < float(zone["dog_chance"]):
		nodes.append(_add_dog(x, y, x - w * 0.5 + 34.0, x + w * 0.5 - 34.0))
	elif rng.randf() < float(zone["mouse_chance"]):
		_add_pickup(nodes, "mouse", Vector2(x + rng.randf_range(-w * 0.25, w * 0.25), y), cx, row)
	elif rng.randf() < float(zone["treat_chance"]):
		_add_pickup(nodes, "treat", Vector2(x + rng.randf_range(-w * 0.3, w * 0.3), y - 34), cx, row)
	return nodes


func _add_platform(nodes: Array, x: float, y: float, wi: int, color: int, toy: int) -> void:
	var w_art: int = PAD_WIDTHS_ART[wi]
	var w: float = w_art * depth.PX

	# Ütközés: csak a játéksíkon, alulról átugorható.
	var body := StaticBody2D.new()
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(w - 8.0, 12)
	shape.shape = rect
	shape.position = Vector2(0, 6)
	shape.one_way_collision = true
	shape.one_way_collision_margin = 8.0
	body.add_child(shape)
	body.position = Vector2(x, y)
	depth.world.add_child(body)
	nodes.append(body)

	# Oszlop(ok) a lap közepe alatt, a játéksíkon.
	var posts: Array = [0.0] if w < 190.0 else [-w * 0.27, w * 0.27]
	for px in posts:
		var post_sp: Sprite2D = depth.sprite(POST, 1.0, Vector2(x + px, y + (PAD_H_ART - 2) * depth.PX))
		post_sp.z_index = -3
		nodes.append(post_sp)

	# A lap szeletei hátulról előre; a leghátsó sötétebb, a legelső a részletes előlap.
	var row_y_px := (color * PAD_WIDTHS_ART.size() + wi) * PAD_H_ART
	var n := PAD_SLICES.size()
	for i in n:
		var s: float = PAD_SLICES[i]
		var kind := 2 + (i % 2)
		if i == 0:
			kind = 1
		elif i == n - 1:
			kind = 0
		var region := Rect2(kind * PAD_CELL_W, row_y_px, w_art, PAD_H_ART)
		var sp: Sprite2D = depth.sprite(PADS, s, Vector2(x, y), region)
		sp.z_index = -2
		var shade := lerpf(0.80, 1.0, float(i) / (n - 1))
		sp.modulate = Color(shade, shade, shade)
		nodes.append(sp)

	# Lógó játék a lap elején.
	var s_front: float = PAD_SLICES[n - 1]
	var toy_sp: Sprite2D = depth.sprite(TOYS, s_front, Vector2(x + w * 0.5 - 18.0, y + (PAD_H_ART - 1) * depth.PX / s_front), Rect2(toy * 11, 0, 11, 22))
	nodes.append(toy_sp)


func _add_dog(x: float, y: float, lx: float, rx: float) -> Node:
	var d := Dog.new()
	d.setup(lx, rx)
	d.position = Vector2(x, y)
	depth.world.add_child(d)
	return d


func _add_pickup(nodes: Array, kind: String, pos: Vector2, cx: int, row: int) -> void:
	var key := "%d:%d" % [cx, row]
	if _collected.has(key):
		return
	var p := Pickup.new()
	p.setup(kind, key)
	p.position = pos
	p.collected.connect(func(k: String) -> void: _collected[k] = true)
	depth.world.add_child(p)
	nodes.append(p)
