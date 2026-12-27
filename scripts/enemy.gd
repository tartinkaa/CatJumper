## Ellenség, amely egy platformon vagy a padlón járőrözik.
## Típusok: kutya (2 szívet sebez), robotporszívó (1 szívet sebez),
## galamb (1 szívet sebez, a háztetőn és fölötte repked),
## tolvaj cica (1 szívet sebez, a múzeumban lopakodik egy festménnyel),
## kísérleti patkány (1 szívet sebez, gyors, a patkányneveldében),
## laboráns (2 szívet sebez, a kísérleti laborban siet a lombikjával).
## Új ellenség: egy új bejegyzés a TYPES táblába és egy sprite-lap.
extends Area2D

const TYPES := {
	"dog": {
		"sheet": preload("res://assets/dog.png"), "hframes": 6,
		"frame_size": Vector2(50, 38), "feet_row": 36,
		"speed_min": 70.0, "speed_max": 110.0, "anim": 0.11,
		"damage": 2, "box": Vector2(60, 40),
	},
	"vacuum": {
		"sheet": preload("res://assets/vacuum.png"), "hframes": 4,
		"frame_size": Vector2(44, 18), "feet_row": 17,
		"speed_min": 120.0, "speed_max": 160.0, "anim": 0.09,
		"damage": 1, "box": Vector2(66, 22),
	},
	# maszkos tolvaj cica: két lábon lopakodik, hóna alatt egy ellopott festmény
	"thief": {
		"sheet": preload("res://assets/thief.png"), "hframes": 6,
		"frame_size": Vector2(46, 50), "feet_row": 48,
		"speed_min": 80.0, "speed_max": 115.0, "anim": 0.10,
		"damage": 1, "box": Vector2(44, 62),
	},
	# fehér laborpatkány: kicsi és nagyon gyors
	"rat": {
		"sheet": preload("res://assets/rat.png"), "hframes": 6,
		"frame_size": Vector2(40, 24), "feet_row": 22,
		"speed_min": 130.0, "speed_max": 175.0, "anim": 0.10,
		"damage": 1, "box": Vector2(58, 26),
	},
	# zöld manó laboráns: hegyes fül, hosszú orr, tüskés kék haj, szürke védőszemüveg, fehér köpeny, kezében bugyborékoló lombik
	"labor": {
		"sheet": preload("res://assets/labor.png"), "hframes": 6,
		"frame_size": Vector2(60, 72), "feet_row": 70,
		"speed_min": 70.0, "speed_max": 100.0, "anim": 0.10,
		"damage": 2, "box": Vector2(50, 98),
	},
	# galamb: a háztető és a felhők ellensége; a levegőben repül ide-oda, hullámozva
	"pigeon": {
		"sheet": preload("res://assets/roof/pigeon.png"), "hframes": 4,
		"frame_size": Vector2(34, 28), "feet_row": 26,
		"speed_min": 110.0, "speed_max": 160.0, "anim": 0.07,
		"damage": 1, "box": Vector2(46, 26), "fly": true,
	},
}

const FLY_WAVE := 16.0               # a repülő ellenség ennyit hullámzik fel-le (px)

var kind := "dog"
var left_x := -60.0
var right_x := 60.0
var speed := 85.0
var dir := 1
var damage := 1
var _anim := 0.1
var _phase := 0.0
var _sprite: Sprite2D
var _fly := false
var _base_y := 0.0
var _time := 0.0


func setup(k: String, lx: float, rx: float) -> void:
	kind = k
	left_x = lx
	right_x = rx


func _ready() -> void:
	var t: Dictionary = TYPES[kind]
	dir = 1 if randf() < 0.5 else -1
	speed = randf_range(t["speed_min"], t["speed_max"])
	damage = t["damage"]
	_anim = t["anim"]
	_fly = t.get("fly", false)
	_base_y = position.y
	_time = randf() * TAU
	var box: Vector2 = t["box"]
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = box
	shape.shape = rect
	shape.position = Vector2(0, -box.y * 0.5 - 2.0)
	add_child(shape)

	var fs: Vector2 = t["frame_size"]
	_sprite = Sprite2D.new()
	_sprite.texture = t["sheet"]
	_sprite.hframes = t["hframes"]
	_sprite.centered = false
	_sprite.offset = Vector2(-fs.x * 0.5, -float(t["feet_row"]))
	_sprite.scale = Vector2(2, 2)
	add_child(_sprite)


func _physics_process(delta: float) -> void:
	position.x += dir * speed * delta
	if position.x > right_x:
		position.x = right_x
		dir = -1
	elif position.x < left_x:
		position.x = left_x
		dir = 1
	if _fly:
		_time += delta
		position.y = _base_y + sin(_time * 3.0) * FLY_WAVE
	_phase += delta * speed * _anim
	_sprite.frame = int(_phase) % _sprite.hframes
	_sprite.flip_h = dir < 0
	for b in get_overlapping_bodies():
		if b.is_in_group("cat"):
			b.hurt(damage)
