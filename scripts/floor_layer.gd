## A földszint padlója: a faltól (0.75) a néző felé (1.30) sorakozó szeletek.
extends Node

const FloorSlice := preload("res://scripts/floor_slice.gd")

const S_BACK := 0.75
const S_FRONT := 1.30
const STEP := 0.025

var depth: Node
var _slices: Array = []


func build() -> void:
	var n := roundi((S_FRONT - S_BACK) / STEP)
	for i in n + 1:
		var s := S_BACK + i * STEP
		var sl := FloorSlice.new()
		sl.s = s
		sl.index = i
		sl.last = i == n
		sl.shade = lerpf(0.70, 1.0, clampf((s - S_BACK) / 0.25, 0.0, 1.0))
		sl.z_index = -5
		depth.layer(s).add_child(sl)
		_slices.append(sl)


func update_around(center: Vector2, view: Vector2) -> void:
	for sl in _slices:
		# a padló képernyő-magassága ebben a rétegben
		var screen_y: float = view.y * 0.5 + sl.s * (0.0 - center.y)
		sl.visible = screen_y < view.y + 60.0
		if sl.visible:
			sl.set_view(center.x, view.x * 0.5)
