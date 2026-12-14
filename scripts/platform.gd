## Kaparófa platform. Alulról át lehet ugrani rajta (egyirányú ütközés).
## Az origó a platform tetejének közepén van.
extends StaticBody2D

const DU := preload("res://scripts/draw_util.gd")
const CARPET := Color("b9a3d6")
const CARPET_DARK := Color("8e74b5")
const SISAL := Color("d9b778")
const SISAL_DARK := Color("a8834a")

var width := 160.0
var post_height := 80.0


func setup(w: float) -> void:
	width = w


func _ready() -> void:
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(width, 12)
	shape.shape = rect
	shape.position = Vector2(0, 6)
	shape.one_way_collision = true
	shape.one_way_collision_margin = 8.0
	add_child(shape)
	z_index = -1


func _draw() -> void:
	# Szizál oszlopok (egy vagy kettő, a szélességtől függően)
	var posts: Array = [0.0] if width < 190.0 else [-width * 0.28, width * 0.28]
	for px in posts:
		var r := Rect2(px - 12, 12, 24, post_height)
		draw_rect(r.grow(3), DU.OUTLINE)
		draw_rect(r, SISAL)
		var y := 16.0
		while y < 12 + post_height:
			draw_line(Vector2(px - 12, y), Vector2(px + 12, y + 4), SISAL_DARK, 2.0)
			y += 7.0
	# Plüss tetőlap
	DU.rounded_rect_outlined(self, Rect2(-width * 0.5, -2, width, 18), 8, CARPET, 3)
	draw_line(Vector2(-width * 0.5 + 8, 11), Vector2(width * 0.5 - 8, 11), CARPET_DARK, 3.0)
	# Lógó plüss labda az egyik szélen
	var bx := width * 0.5 - 14.0
	draw_line(Vector2(bx, 16), Vector2(bx, 34), DU.OUTLINE, 2.0)
	DU.circle(self, Vector2(bx, 38), 6.0, Color("ff6b6b"), 2.0)
