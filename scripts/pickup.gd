## Energia-felvehető: jutifali vagy egér.
extends Area2D

signal collected(key: String)

const DU := preload("res://scripts/draw_util.gd")
const ENERGY := {"treat": 14.0, "mouse": 30.0}

var kind := "treat"
var key := ""
var _t := 0.0


func setup(k: String, id: String) -> void:
	kind = k
	key = id


func _ready() -> void:
	_t = randf() * TAU
	var shape := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 20.0
	shape.shape = circle
	add_child(shape)
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node) -> void:
	if body.is_in_group("cat") and body.alive:
		body.add_energy(ENERGY[kind])
		collected.emit(key)
		queue_free()


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	if kind == "treat":
		var bob := sin(_t * 3.0) * 4.0
		draw_set_transform(Vector2(0, bob), sin(_t * 2.0) * 0.15, Vector2.ONE)
		# Hal alakú jutifali
		DU.tri(self, Vector2(-10, 0), Vector2(-22, -9), Vector2(-22, 9), DU.OUTLINE)
		DU.tri(self, Vector2(-11, 0), Vector2(-19.5, -6), Vector2(-19.5, 6), Color("e0913a"))
		DU.ellipse(self, Vector2(2, 0), Vector2(14, 9), Color("e0913a"), 2.5)
		draw_arc(Vector2(-2, 0), 6.0, -1.0, 1.0, 6, Color("b5681f"), 2.0)
		DU.circle(self, Vector2(9, -2), 2.0, DU.OUTLINE)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		# csillogás
		var sp := 0.5 + 0.5 * sin(_t * 5.0)
		draw_line(Vector2(14, -16), Vector2(14, -10), Color(1, 1, 1, sp), 2.0)
		draw_line(Vector2(11, -13), Vector2(17, -13), Color(1, 1, 1, sp), 2.0)
	else:
		# Egér: ide-oda tipeg
		var side := sin(_t * 1.5) * 10.0
		var face := 1.0 if cos(_t * 1.5) >= 0.0 else -1.0
		draw_set_transform(Vector2(side, 6), 0.0, Vector2(face, 1))
		var tail := PackedVector2Array()
		for i in 7:
			var t := i / 6.0
			tail.append(Vector2(-12 - t * 14, -2 + sin(_t * 8.0 + t * 4.0) * 3.0))
		draw_polyline(tail, Color("e58aa0"), 2.5, true)
		DU.ellipse(self, Vector2(0, -6), Vector2(13, 8), Color("a3a3ad"), 2.5)
		DU.circle(self, Vector2(4, -14), 5.5, Color("a3a3ad"), 2.0)
		DU.circle(self, Vector2(4, -14), 3.0, Color("f2a7b8"))
		DU.circle(self, Vector2(10, -7), 1.8, DU.OUTLINE)
		DU.circle(self, Vector2(14, -4), 2.0, Color("e58aa0"))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
