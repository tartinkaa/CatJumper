## Ellenség: kutya, amely egy platformon (vagy a padlón) járőrözik.
extends Area2D

const DU := preload("res://scripts/draw_util.gd")
const BROWN := Color("a8743f")
const BROWN_DARK := Color("6e4522")

var left_x := -60.0
var right_x := 60.0
var speed := 85.0
var dir := 1
var _phase := 0.0


func setup(lx: float, rx: float) -> void:
	left_x = lx
	right_x = rx


func _ready() -> void:
	dir = 1 if randf() < 0.5 else -1
	speed = randf_range(70.0, 110.0)
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(52, 34)
	shape.shape = rect
	shape.position = Vector2(0, -19)
	add_child(shape)


func _physics_process(delta: float) -> void:
	position.x += dir * speed * delta
	if position.x > right_x:
		position.x = right_x
		dir = -1
	elif position.x < left_x:
		position.x = left_x
		dir = 1
	_phase += delta * 12.0
	for b in get_overlapping_bodies():
		if b.is_in_group("cat"):
			b.hurt()
	queue_redraw()


func _draw() -> void:
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(dir, 1))
	var leg := sin(_phase) * 4.0
	# farok
	draw_line(Vector2(-24, -28), Vector2(-34, -40 + sin(_phase * 1.5) * 4.0), DU.OUTLINE, 7.0, true)
	draw_line(Vector2(-24, -28), Vector2(-34, -40 + sin(_phase * 1.5) * 4.0), BROWN, 3.5, true)
	# lábak
	for p in [[-16.0, leg], [14.0, -leg]]:
		var x: float = p[0]
		var off: float = p[1]
		DU.rounded_rect_outlined(self, Rect2(x - 5 + off * 0.5, -16, 10, 16), 3, BROWN, 2.5)
	# test
	DU.ellipse(self, Vector2(0, -24), Vector2(27, 13), BROWN, 3.0)
	DU.ellipse(self, Vector2(-8, -28), Vector2(8, 6), BROWN_DARK)
	# fej
	DU.circle(self, Vector2(24, -38), 14.0, BROWN, 3.0)
	DU.ellipse(self, Vector2(36, -33), Vector2(9, 6.5), Color("d9b08a"), 2.5)
	DU.circle(self, Vector2(43, -35), 3.5, DU.OUTLINE)
	# lógó fül
	DU.ellipse(self, Vector2(15, -38), Vector2(6, 12), BROWN_DARK, 2.0)
	# mérges szem + szemöldök
	DU.circle(self, Vector2(27, -42), 3.5, Color.WHITE, 1.5)
	DU.circle(self, Vector2(28, -42), 1.8, DU.OUTLINE)
	draw_line(Vector2(22, -49), Vector2(32, -46), DU.OUTLINE, 3.0, true)
	# fogak
	DU.tri(self, Vector2(33, -28), Vector2(36, -28), Vector2(34.5, -24), Color.WHITE)
	# nyakörv
	draw_line(Vector2(14, -30), Vector2(18, -24), Color("d93a3a"), 5.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
