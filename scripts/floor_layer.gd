## Emeleti padlók: minden emelet alján egy födém, a faltól (0.75) a kaparófák
## homlokéléig (1.026) sorakozó szeletekből. A játéksík (1.0) előtt két szelet
## van, így a szereplők itt sem a padló legszélén járnak. A födémre rá lehet állni; a földszint fölötti
## emeleteken alulról át lehet ugrani rajta, ahogy a kaparófákon is.
extends Node

const Zones := preload("res://scripts/zones.gd")
const FloorSlice := preload("res://scripts/floor_slice.gd")

const S_BACK := 0.75
const STEP := 0.02
const S_FRONT := 1.026                # a homloklap (egy síkban a kaparófákéval)
const SLICES := 14                    # 0.75 … 1.01, plusz a homloklap
const KEEP_RANGE := 1700.0            # ennél távolabbi emeletek padlója nem létezik

var depth: Node
var _floors := {}                     # emelet -> {"body": StaticBody2D, "slices": Array}
var _blink_time := 0.0
var _blink := 0


func update_around(center: Vector2, view: Vector2) -> void:
	var f0 := maxi(0, floori(-(center.y + KEEP_RANGE) / Zones.FLOOR_HEIGHT))
	var f1 := maxi(0, floori(-(center.y - KEEP_RANGE) / Zones.FLOOR_HEIGHT))
	for f in range(f0, f1 + 1):
		if not _floors.has(f):
			_floors[f] = _make_floor(f)
	for f in _floors.keys():
		if f < f0 or f > f1:
			_floors[f]["body"].queue_free()
			for sl in _floors[f]["slices"]:
				sl.queue_free()
			_floors.erase(f)
	for f in _floors:
		var y := Zones.floor_y(f)
		for sl in _floors[f]["slices"]:
			var screen_y: float = view.y * 0.5 + sl.s * (y - center.y)
			sl.visible = screen_y > -80.0 and screen_y < view.y + 80.0
			if sl.visible:
				sl.set_view(center.x, view.x * 0.5)
				sl.set_blink(_blink)


func _process(delta: float) -> void:
	_blink_time += delta
	_blink = int(_blink_time * 2.0)


## A padlók ütközőteste vízszintesen követi a cicát, így a padló végtelen.
func follow(x: float) -> void:
	for f in _floors:
		_floors[f]["body"].position.x = x


func _make_floor(f: int) -> Dictionary:
	var y := Zones.floor_y(f)
	var theme: Dictionary = Zones.zone_theme(f)
	var below: Dictionary = Zones.zone_theme(f - 1)

	var body := StaticBody2D.new()
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(4000, FloorSlice.THICKNESS)
	shape.shape = rect
	shape.position = Vector2(0, FloorSlice.THICKNESS * 0.5)
	if f > 0:
		shape.one_way_collision = true
		shape.one_way_collision_margin = 32.0
		body.add_to_group("oneway")
	body.add_child(shape)
	body.position = Vector2(0, y)
	depth.world.add_child(body)

	var slices: Array = []
	for i in SLICES + 1:
		var s := S_BACK + i * STEP if i < SLICES else S_FRONT
		var sl := FloorSlice.new()
		sl.s = s
		sl.index = i
		sl.front = i == SLICES
		sl.ground = f == 0
		sl.style = theme["floor"]
		sl.ceiling = below["ceiling"]
		sl.shade = lerpf(0.72, 1.0, clampf((s - S_BACK) / 0.25, 0.0, 1.0))
		sl.position = Vector2(0, y)
		sl.z_index = -5 if i == SLICES else 5
		depth.layer(s).add_child(sl)
		slices.append(sl)
	return {"body": body, "slices": slices}
