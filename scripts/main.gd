## Fő jelenet: összerakja a mélységi rétegeket, a pályát, a cicát, a kamerát
## és a kijelzőt, és kezeli a koppintásokat.
extends Node2D

const Cat := preload("res://scripts/cat.gd")
const Depth := preload("res://scripts/depth.gd")
const LevelGenerator := preload("res://scripts/level_generator.gd")
const WallLayer := preload("res://scripts/wall_layer.gd")
const FloorLayer := preload("res://scripts/floor_layer.gd")
const SkyLayer := preload("res://scripts/sky_layer.gd")
const CityLayer := preload("res://scripts/city_layer.gd")
const RoofLayer := preload("res://scripts/roof_layer.gd")
const BeanPlan := preload("res://scripts/bean_plan.gd")
const BeanLayer := preload("res://scripts/bean_layer.gd")
const Hud := preload("res://scripts/hud.gd")
const Zones := preload("res://scripts/zones.gd")

const CAMERA_LOOK_UP := 180.0     # a cica a képernyő alsó felében legyen

var depth: Node
var world: Node2D
var level: Node
var wall: Node
var floor_layer: Node
var bean: Node
var sky: Node
var city: Node
var roof: Node
var cat: CharacterBody2D
var camera: Camera2D
var hud: Control
var started := false
var game_over := false
var best_height_m := 0


func _ready() -> void:
	randomize()
	var seed_value := randi()

	world = Node2D.new()
	add_child(world)
	depth = Depth.new()
	depth.world = world
	add_child(depth)

	sky = SkyLayer.new()
	sky.depth = depth
	add_child(sky)
	sky.build()

	wall = WallLayer.new()
	wall.depth = depth
	wall.seed_value = seed_value
	add_child(wall)
	wall.build()

	city = CityLayer.new()
	city.depth = depth
	add_child(city)
	city.build()

	roof = RoofLayer.new()
	roof.depth = depth
	roof.seed_value = seed_value
	add_child(roof)
	roof.build()

	var bean_plan := BeanPlan.new(seed_value)
	bean = BeanLayer.new()
	bean.bean_plan = bean_plan
	bean.depth = depth
	bean.seed_value = seed_value
	add_child(bean)
	bean.build()

	floor_layer = FloorLayer.new()
	floor_layer.depth = depth
	add_child(floor_layer)

	level = LevelGenerator.new()
	level.depth = depth
	level.seed_value = seed_value
	level.bean_plan = bean_plan
	add_child(level)

	cat = Cat.new()
	cat.position = Vector2(0, -2)
	cat.died.connect(_on_cat_died)
	cat.action_failed.connect(_on_action_failed)
	world.add_child(cat)
	cat.set_physics_process(false)

	camera = Camera2D.new()
	camera.position = _camera_target()
	add_child(camera)
	camera.make_current()

	var layer := CanvasLayer.new()
	layer.layer = 3000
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
	var c := camera.get_screen_center_position()
	var v := _view_size()
	sky.update_around(c, v)
	wall.update_around(c, v)
	city.update_around(c, v)
	roof.update_around(c, v)
	bean.update_around(c, v)
	floor_layer.update_around(c, v)
	level.update_around(c, v)


func _physics_process(_delta: float) -> void:
	floor_layer.follow(cat.position.x)


func _process(delta: float) -> void:
	camera.position = camera.position.lerp(_camera_target(), 1.0 - exp(-6.0 * delta))
	_update_view()
	var h := int(maxf(0.0, -cat.position.y) / 100.0)
	best_height_m = maxi(best_height_m, h)
	hud.best_height_m = best_height_m
	hud.current_floor = Zones.floor_of_y(cat.position.y - 4.0)
	hud.theme_name = Zones.zone_theme(hud.current_floor)["name"]


func _unhandled_input(event: InputEvent) -> void:
	var pressed := false
	if event is InputEventScreenTouch and event.pressed:
		pressed = true
	elif event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_SPACE, KEY_UP, KEY_W]:
		pressed = true
	if not pressed:
		return
	get_viewport().set_input_as_handled()
	if event is InputEventScreenTouch and hud.test_button_hit(event.position):
		Cat.infinite_energy = not Cat.infinite_energy
		return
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
