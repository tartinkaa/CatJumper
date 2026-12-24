## A paszuly egy járható levele (a háztetőn és fölötte, a kaparófák helyett).
##
## A járószint a levél főere, ez egyenes; az előtte lévő fél a néző felé hajlik,
## a mögötte lévő fél mélységi szeletekből áll (lásd depth.gd), amelyek hátrafelé
## egyre följebb vannak, így a levél felülről-oldalról nézve kereknek látszik.
## Egy levél egy, két vagy három levélkéből áll, többféle formában és színben.
## Képek: assets/bean/ (tools/art/bean_pads.py).
##
## Ha Cini ráugrik, a levél rugózik egyet. Ez csak látvány: az ütközőteste nem
## mozdul, Cini képe viszont együtt süllyed a levéllel (cat.gd ground_dip).
extends StaticBody2D

const FRONT := preload("res://assets/bean/leaf_front.png")
const BACK := preload("res://assets/bean/leaf_back.png")
const PETIOLE := preload("res://assets/bean/petiole.png")
const EXTRA := preload("res://assets/bean/leaf_extra.png")

const WIDTHS_ART := [110, 130, 150, 180, 220]     # rajzpixel; a bean_plan.gd LEAF_WIDTHS fele
const COLORS := 4                    # zöld, sárgászöld, kékeszöld, lila erű
const SHAPES := 3                    # szélességenként három forma (kerek, szív, több levélke, megrágott)
const EXTRAS := 5                    # katica, hüvely, virág, csiga, hernyó
const CELL_W := 224
const FRONT_H := 34
const SURFACE := 2                   # a homlokkép ennyiedik sora a járószint
const BACK_H := 10
const BACK_SLICES := 7
const BACK_STEP := 0.011             # két hátsó szelet mélységkülönbsége
const BACK_TILT := 2.0               # egy hátsó szelet ennyi rajzpixellel van följebb az előtte lévőnél
const PETIOLE_STEP := 0.02           # a levélnyél ennyivel van a homlokkép mögött
const PETIOLE_ROOT := Vector2(4, 23) # a levélnyél töve a képen: ez kerül a szár közepére
const EXTRA_CELL := 22.0
const EXTRA_DROP := [6.0, 22.0, 22.0, -30.0, -30.0]   # a díszek helye a járószinthez képest (a csiga és a hernyó a levélen ül)

const SPRING := 220.0
const DAMPING := 9.0
const MAX_DIP := 14.0

var depth: Node
var leaf: Dictionary                 # a bean_plan.gd leaves() egy eleme
var front_s := 1.0                   # a homlokkép mélysége (ugyanott, ahol a kaparófák homloklapja)
var color := 0
var form := 0                        # a levél formája (SHAPES féle)
var extra := -1                      # dísz a levélen (EXTRAS féle), -1 = nincs
var _parts: Array[Sprite2D] = []
var _rest: PackedFloat32Array = []   # a képek nyugalmi y-ja
var _dip := 0.0
var _speed := 0.0
var _rider: Node2D = null


func _ready() -> void:
	var w: float = leaf["w"]
	var wi: int = leaf["wi"]
	var side: int = leaf["side"]
	position = Vector2(leaf["x"], leaf["y"])
	add_to_group("oneway")
	add_to_group("bean_leaf")
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(w - 8.0, 20)
	shape.shape = rect
	shape.position = Vector2(0, 10)
	shape.one_way_collision = true
	shape.one_way_collision_margin = 32.0
	add_child(shape)

	# hátulról előre: a hátsó szeletek, a levélnyél, a homlokkép, a dísz
	var art_w: int = WIDTHS_ART[wi]
	var row := (color * SHAPES + form) * WIDTHS_ART.size() + wi
	for j in range(BACK_SLICES - 1, -1, -1):
		var region := Rect2(j * CELL_W, row * BACK_H, art_w, BACK_H)
		var back: Sprite2D = depth.sprite(BACK, front_s - BACK_STEP * (j + 1), position, region)
		back.offset.y = -1.0 - BACK_TILT * (j + 1)
		var shade := lerpf(1.0, 0.9, float(j) / (BACK_SLICES - 1))
		back.modulate = Color(shade, shade, shade)
		_add(back, side)
	var stalk: Sprite2D = depth.sprite(PETIOLE, front_s - PETIOLE_STEP, Vector2(leaf["stem"], position.y))
	stalk.offset = Vector2(-PETIOLE_ROOT.x if side > 0 else PETIOLE_ROOT.x - PETIOLE.get_width(), 0.0)
	_add(stalk, side)
	var front: Sprite2D = depth.sprite(FRONT, front_s, position, Rect2(0, row * FRONT_H, art_w, FRONT_H))
	front.offset.y = -SURFACE
	_add(front, side)
	if extra >= 0:
		var pos := position + Vector2(side * w * 0.12, EXTRA_DROP[extra])
		_add(depth.sprite(EXTRA, front_s, pos, Rect2(extra * EXTRA_CELL, 0, EXTRA_CELL, EXTRA_CELL)), side)
	set_physics_process(false)


func _add(sp: Sprite2D, side: int) -> void:
	sp.flip_h = side < 0
	sp.z_index = -2
	_parts.append(sp)
	_rest.append(sp.position.y)


func _exit_tree() -> void:
	_release()
	for sp in _parts:
		if is_instance_valid(sp):
			sp.queue_free()


## Cini ráérkezett (cat.gd hívja), impact = az esés sebessége.
func land(cat: Node2D, impact: float) -> void:
	_rider = cat
	_speed += clampf(impact * 0.22, 40.0, 190.0)
	set_physics_process(true)


func _release() -> void:
	if is_instance_valid(_rider) and _rider.ground == self:
		_rider.ground_dip = 0.0
	_rider = null


func _physics_process(delta: float) -> void:
	_speed += (-SPRING * _dip - DAMPING * _speed) * delta
	_dip = clampf(_dip + _speed * delta, -MAX_DIP * 0.5, MAX_DIP)
	if absf(_dip) < 0.4 and absf(_speed) < 6.0:
		_dip = 0.0
		_speed = 0.0
		set_physics_process(false)
	# egész rajzpixelenként mozdul, hogy a pixelgrafika éles maradjon
	var step: float = roundf(_dip / depth.PX) * depth.PX
	for i in _parts.size():
		_parts[i].position.y = _rest[i] + step
	if is_instance_valid(_rider):
		if _rider.ground == self:
			_rider.ground_dip = step
		else:
			_rider = null
