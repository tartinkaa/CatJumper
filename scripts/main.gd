## Fő jelenet: összerakja a világot, a cicát, a kamerát és a kijelzőt,
## és kezeli a koppintásokat.
extends Node2D

const Cat := preload("res://scripts/cat.gd")
const LevelGenerator := preload("res://scripts/level_generator.gd")
const Background := preload("res://scripts/background.gd")
const Hud := preload("res://scripts/hud.gd")
const Zones := preload("res://scripts/zones.gd")

const CAMERA_LOOK_UP := 180.0     # a cica a képernyő alsó felében legyen

var world: Node2D
var cat: CharacterBody2D
var camera: Camera2D
var ground: StaticBody2D
var hud: Control
var background: Node2D
var started := false
var game_over := false
var best_height_m := 0


func _ready() -> void:
	randomize()

	background = Background.new()
	add_child(background)

	world = LevelGenerator.new()
	world.seed_value = randi()
	add_child(world)

	# Végtelen padló: egy széles test, amely vízszintesen követi a cicát.
	ground = StaticBody2D.new()
	var gshape := CollisionShape2D.new()
	var grect := RectangleShape2D.new()
	grect.size = Vector2(4000, 200)
	gshape.shape = grect
	gshape.position = Vector2(0, 100)
	ground.add_child(gshape)
	add_child(ground)

	cat = Cat.new()
	cat.position = Vector2(0, -2)
	cat.died.connect(_on_cat_died)
	cat.action_failed.connect(_on_action_failed)
	add_child(cat)
	cat.set_physics_process(false)

	camera = Camera2D.new()
	camera.position = _camera_target()
	add_child(camera)
	camera.make_current()
	background.camera = camera

	var layer := CanvasLayer.new()
	add_child(layer)
	hud = Hud.new()
	hud.cat = cat
	layer.add_child(hud)
	cat.hurt_taken.connect(hud.hurt_flash)

	_update_view()


func _view_size() -> Vector2:
	return get_viewport_rect().size


func _camera_target() -> Vector2:
	var t := cat.global_position + Vector2(0, -CAMERA_LOOK_UP)
	# a padló alá ne nézzen le a kamera
	t.y = minf(t.y, -_view_size().y * 0.5 + 170.0)
	return t


func _update_view() -> void:
	background.view_size = _view_size()
	world.update_around(camera.get_screen_center_position(), _view_size())


func _physics_process(_delta: float) -> void:
	ground.position.x = cat.position.x


func _process(delta: float) -> void:
	camera.position = camera.position.lerp(_camera_target(), 1.0 - exp(-6.0 * delta))
	_update_view()
	var h := int(maxf(0.0, -cat.position.y) / 100.0)
	best_height_m = maxi(best_height_m, h)
	hud.best_height_m = best_height_m
	hud.current_floor = maxi(0, floori(-cat.position.y / Zones.FLOOR_HEIGHT))


func _unhandled_input(event: InputEvent) -> void:
	var pressed := false
	if event is InputEventScreenTouch and event.pressed:
		pressed = true
	elif event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_SPACE, KEY_UP, KEY_W]:
		pressed = true
	if not pressed:
		return
	get_viewport().set_input_as_handled()
	if not started:
		started = true
		hud.started = true
		cat.set_physics_process(true)
	elif game_over:
		get_tree().reload_current_scene()
	else:
		cat.tap()


func _on_cat_died() -> void:
	game_over = true
	hud.game_over = true


func _on_action_failed(_kind: String) -> void:
	hud.flash("Nincs elég energia!")
