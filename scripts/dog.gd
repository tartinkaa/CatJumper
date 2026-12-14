## Ellenség: kutya, amely egy platformon (vagy a padlón) járőrözik.
extends Area2D

const SHEET := preload("res://assets/dog.png")
const FRAME_SIZE := Vector2(50, 38)
const FEET_ROW := 36

var left_x := -60.0
var right_x := 60.0
var speed := 85.0
var dir := 1
var _phase := 0.0
var _sprite: Sprite2D


func setup(lx: float, rx: float) -> void:
	left_x = lx
	right_x = rx


func _ready() -> void:
	dir = 1 if randf() < 0.5 else -1
	speed = randf_range(70.0, 110.0)
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(60, 40)
	shape.shape = rect
	shape.position = Vector2(0, -22)
	add_child(shape)

	_sprite = Sprite2D.new()
	_sprite.texture = SHEET
	_sprite.hframes = 6
	_sprite.centered = false
	_sprite.offset = Vector2(-FRAME_SIZE.x * 0.5, -FEET_ROW)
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
	_phase += delta * speed * 0.11
	_sprite.frame = int(_phase) % 6
	_sprite.flip_h = dir < 0
	for b in get_overlapping_bodies():
		if b.is_in_group("cat"):
			b.hurt()
