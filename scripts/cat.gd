## A játékos: Cinóber (Cini), a fehér arcú vörös cica.
## Magától sétál; a koppintások felváltva ugrást, majd irányváltást jelentenek.
extends CharacterBody2D

signal died
signal action_failed(kind: String)
signal hurt_taken

const SHEET := preload("res://assets/cat.png")
const ICONS := preload("res://assets/icons.png")

# --- Mozgás ---
const WALK_SPEED := 230.0
const GRAVITY := 2000.0
const JUMP_VELOCITY := 980.0    # ~240 px magas ugrás
const MAX_FALL_SPEED := 1300.0
const LEDGE_HELP := 30.0        # ha az ugrás tetején ennyi hiányzik egy lap tetejéig, Cini felkapaszkodik rá

# --- Energia ---
const MAX_ENERGY := 100.0
const DRAIN_PER_SEC := 0.4      # magától, lassan fogy
const JUMP_COST := 5.0          # ugrás a földről
const AIR_JUMP_COST := 9.0      # ugrás a levegőben (drágább)
const TURN_COST := 2.0          # irányváltás a földön
const AIR_TURN_COST := 3.0      # irányváltás a levegőben

## Teszt mód: az energia nem fogy. Statikus, hogy az újrakezdés után is megmaradjon.
static var infinite_energy := false

# --- Életek ---
const MAX_HEARTS := 9
const HURT_INVULN := 1.6

# --- Rajz: 8 oszlop (6 járás, emelkedés, esés) x 2 sor (éber, fáradt) ---
const FRAME_SIZE := Vector2(48, 40)
const FEET_ROW := 38
const WALK_FRAMES := 6
const FRAME_RISE := 6
const FRAME_FALL := 7

# --- Rétegek (lásd depth.gd): a játéksík a 0., a lapok és padlók homlokéle a 26. ---
const LAYER_STANDING := 1       # az ellenségek előtt, de a lap két elülső szelete mögött
const LAYER_ON_LEAF := 28       # a paszuly levelén a homlokkép és a levélen álló ellenségek előtt (depth.gd leaf_actors)
const LAYER_AIRBORNE := 500     # minden platform és padló előtt (a kijelző a 3000.)

var dir := 1
var energy := MAX_ENERGY
var hearts := MAX_HEARTS
var next_is_jump := true
var invuln := 0.0
var alive := true
var walk_phase := 0.0
var launched := false           # az ugratós levél dobta föl, és még emelkedik
var _layer: CanvasLayer         # Cini rajza saját rétegen van, hogy ugráskor előre kerülhessen
var _visual: Node2D
var _sprite: Sprite2D
var _zzz: Sprite2D
var _shape: CollisionShape2D
var ground: Object = null       # amin éppen áll (levegőben null)
var ground_dip := 0.0           # a paszuly rugózó levele ennyivel süllyedt meg alatta (csak a rajzhoz)
var _on_leaf := false           # a paszuly egy levelén áll
var _was_rising := false


func _ready() -> void:
	add_to_group("cat")
	floor_snap_length = 6.0
	_shape = CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(52, 48)
	_shape.shape = rect
	_shape.position = Vector2(0, -24)
	add_child(_shape)

	_layer = CanvasLayer.new()
	_layer.layer = LAYER_STANDING
	_layer.follow_viewport_enabled = true
	add_child(_layer)
	_visual = Node2D.new()
	_visual.position = global_position
	_layer.add_child(_visual)

	_sprite = Sprite2D.new()
	_sprite.texture = SHEET
	_sprite.hframes = 8
	_sprite.vframes = 2
	_sprite.centered = false
	_sprite.offset = Vector2(-FRAME_SIZE.x * 0.5, -FEET_ROW)
	_sprite.scale = Vector2(2, 2)
	_visual.add_child(_sprite)

	_zzz = Sprite2D.new()
	_zzz.texture = ICONS
	_zzz.region_enabled = true
	_zzz.region_rect = Rect2(35, 3, 12, 6)
	_zzz.scale = Vector2(2, 2)
	_zzz.visible = false
	_visual.add_child(_zzz)


func tap() -> void:
	if not alive:
		return
	var on_floor := is_on_floor()
	if next_is_jump:
		if velocity.y < -JUMP_VELOCITY:
			return      # az ugratós levél gyorsabban viszi föl: egy ugrás most csak fékezné
		var cost := JUMP_COST if on_floor else AIR_JUMP_COST
		if energy < cost:
			action_failed.emit("jump")
			return
		_spend(cost)
		velocity.y = -JUMP_VELOCITY
		launched = false
	else:
		var cost := TURN_COST if on_floor else AIR_TURN_COST
		if energy < cost:
			action_failed.emit("turn")
			return
		_spend(cost)
		dir = -dir
	next_is_jump = not next_is_jump


func _spend(amount: float) -> void:
	if not infinite_energy:
		energy = maxf(0.0, energy - amount)


## Az ugratós levél (bean_leaf.gd) fölhajítja Cinit az adott magasságig. Ingyen
## van, és amíg emelkedik, az ellenségek nem bántják.
func launch(top_y: float) -> void:
	if not alive:
		return
	velocity.y = -sqrt(2.0 * GRAVITY * maxf(0.0, global_position.y - top_y))
	launched = true


func add_energy(amount: float) -> void:
	energy = minf(MAX_ENERGY, energy + amount)


func hurt(amount := 1) -> void:
	if invuln > 0.0 or launched or not alive:
		return
	hearts -= amount
	invuln = HURT_INVULN
	velocity.y = -520.0
	hurt_taken.emit()
	if hearts <= 0:
		hearts = 0
		alive = false
		died.emit()


func is_tired() -> bool:
	return energy < TURN_COST


func _physics_process(delta: float) -> void:
	if not alive:
		velocity.x = 0.0
		velocity.y = minf(velocity.y + GRAVITY * delta, MAX_FALL_SPEED)
		var drop_speed := velocity.y
		move_and_slide()
		_update_ground(drop_speed)
		_update_sprite()
		return
	_spend(DRAIN_PER_SEC * delta)
	invuln = maxf(0.0, invuln - delta)
	velocity.y = minf(velocity.y + GRAVITY * delta, MAX_FALL_SPEED)
	velocity.x = dir * WALK_SPEED
	var fall_speed := velocity.y
	move_and_slide()
	_update_ground(fall_speed)
	if _was_rising and velocity.y >= 0.0 and not is_on_floor():
		_ledge_help()
	_was_rising = velocity.y < 0.0
	launched = launched and _was_rising
	if is_on_floor():
		walk_phase += delta * 11.0
	_update_sprite()


## Megjegyzi, min áll Cini, és szól a paszuly levelének, ha most érkezett rá.
func _update_ground(fall_speed: float) -> void:
	var now: Object = null
	if is_on_floor():
		now = ground
		for i in get_slide_collision_count():
			var hit := get_slide_collision(i)
			if hit.get_normal().y < -0.5:
				now = hit.get_collider()
	if now == ground:
		return
	ground = now
	ground_dip = 0.0
	_on_leaf = now is Node and now.is_in_group("bean_leaf")
	if _on_leaf:
		now.land(self, fall_speed)


## Az ugrás tetőpontján: ha Cini már belelóg egy lapba vagy padlóba, és csak
## kevés hiányzik a tetejéig, felhúzza magát rá (nem esik vissza rajta át).
func _ledge_help() -> void:
	var q := PhysicsShapeQueryParameters2D.new()
	q.shape = _shape.shape
	q.transform = Transform2D(0.0, global_position + _shape.position)
	q.exclude = [get_rid()]
	for hit in get_world_2d().direct_space_state.intersect_shape(q, 8):
		var body: Object = hit["collider"]
		if body is Node2D and body.is_in_group("oneway"):
			var gap: float = global_position.y - body.global_position.y
			if gap > 0.0 and gap <= LEDGE_HELP:
				global_position.y = body.global_position.y
				velocity.y = 0.0
				return


func _update_sprite() -> void:
	# a levegőben mindennek az elején, talajt fogva a lap széle mögött,
	# a paszuly levelén viszont a levél előtt, hogy a lába is látsszon
	if not is_on_floor():
		_layer.layer = LAYER_AIRBORNE
	else:
		_layer.layer = LAYER_ON_LEAF if _on_leaf else LAYER_STANDING
	_visual.position = global_position
	var tired := is_tired() or not alive
	var col := int(walk_phase) % WALK_FRAMES
	if not is_on_floor():
		col = FRAME_RISE if velocity.y < 60.0 else FRAME_FALL
	elif not alive:
		col = 0
	_sprite.frame_coords = Vector2i(col, 1 if tired else 0)
	_sprite.flip_h = dir < 0
	_sprite.position.y = ground_dip
	_sprite.visible = not (invuln > 0.0 and int(invuln * 12.0) % 2 == 0)
	_zzz.visible = tired and alive
	if _zzz.visible:
		var t := Time.get_ticks_msec() / 1000.0
		_zzz.position = Vector2(dir * 26.0 + roundf(sin(t * 2.0) * 2.0) * 2.0, -84.0 - roundf(fmod(t * 6.0, 6.0)) * 2.0)
