## Energia-felvehető: jutifali (hal alakú keksz) vagy egér.
extends Area2D

signal collected(key: String)

const TREAT := preload("res://assets/treat.png")
const MOUSE := preload("res://assets/mouse.png")
const ENERGY := {"treat": 14.0, "mouse": 30.0}

var kind := "treat"
var key := ""
var _t := 0.0
var _sprite: Sprite2D


func setup(k: String, id: String) -> void:
	kind = k
	key = id


func _ready() -> void:
	_t = randf() * TAU
	var shape := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 22.0
	shape.shape = circle
	shape.position = Vector2(0, -14 if kind == "mouse" else 0)
	add_child(shape)
	body_entered.connect(_on_body_entered)

	_sprite = Sprite2D.new()
	_sprite.scale = Vector2(2, 2)
	if kind == "treat":
		_sprite.texture = TREAT
		_sprite.hframes = 4
	else:
		_sprite.texture = MOUSE
		_sprite.hframes = 2
		_sprite.centered = false
		_sprite.offset = Vector2(-12, -15)
	add_child(_sprite)


func _on_body_entered(body: Node) -> void:
	if body.is_in_group("cat") and body.alive:
		body.add_energy(ENERGY[kind])
		collected.emit(key)
		queue_free()


func _process(delta: float) -> void:
	_t += delta
	if kind == "treat":
		# lebeg és csillan
		_sprite.position.y = roundf(sin(_t * 3.0) * 3.0) * 2.0
		_sprite.frame = int(_t * 5.0) % 4
	else:
		# az egér ide-oda tipeg a platformon
		_sprite.position.x = roundf(sin(_t * 1.5) * 7.0) * 2.0
		_sprite.flip_h = cos(_t * 1.5) < 0.0
		_sprite.frame = int(_t * 10.0) % 2
