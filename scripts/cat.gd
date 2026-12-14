## A játékos: fehér arcú vörös cica.
## Magától sétál; a koppintások felváltva ugrást, majd irányváltást jelentenek.
extends CharacterBody2D

signal died
signal action_failed(kind: String)
signal hurt_taken

const DU := preload("res://scripts/draw_util.gd")

# --- Mozgás ---
const WALK_SPEED := 230.0
const GRAVITY := 2000.0
const JUMP_VELOCITY := 980.0    # ~240 px magas ugrás
const MAX_FALL_SPEED := 1500.0

# --- Energia ---
const MAX_ENERGY := 100.0
const DRAIN_PER_SEC := 0.8      # magától, lassan fogy
const JUMP_COST := 7.0          # ugrás a földről
const AIR_JUMP_COST := 12.0     # ugrás a levegőben (drágább)
const TURN_COST := 2.5          # irányváltás a földön
const AIR_TURN_COST := 4.0      # irányváltás a levegőben

# --- Életek ---
const MAX_HEARTS := 9
const HURT_INVULN := 1.6

const ORANGE := Color("f08a24")
const ORANGE_DARK := Color("c8611a")
const WHITE := Color("fffaf2")
const PINK := Color("f28fa5")
const ART_SCALE := 1.3          # a rajz nagyítása

var dir := 1
var energy := MAX_ENERGY
var hearts := MAX_HEARTS
var next_is_jump := true
var invuln := 0.0
var alive := true
var walk_phase := 0.0
var squash := 0.0
var _was_on_floor := true


func _ready() -> void:
	add_to_group("cat")
	floor_snap_length = 6.0
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(50, 46)
	shape.shape = rect
	shape.position = Vector2(0, -23)
	add_child(shape)


func tap() -> void:
	if not alive:
		return
	var on_floor := is_on_floor()
	if next_is_jump:
		var cost := JUMP_COST if on_floor else AIR_JUMP_COST
		if energy < cost:
			action_failed.emit("jump")
			return
		energy -= cost
		velocity.y = -JUMP_VELOCITY
		squash = -0.25
	else:
		var cost := TURN_COST if on_floor else AIR_TURN_COST
		if energy < cost:
			action_failed.emit("turn")
			return
		energy -= cost
		dir = -dir
	next_is_jump = not next_is_jump


func add_energy(amount: float) -> void:
	energy = minf(MAX_ENERGY, energy + amount)


func hurt() -> void:
	if invuln > 0.0 or not alive:
		return
	hearts -= 1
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
		move_and_slide()
		queue_redraw()
		return
	energy = maxf(0.0, energy - DRAIN_PER_SEC * delta)
	invuln = maxf(0.0, invuln - delta)
	velocity.y = minf(velocity.y + GRAVITY * delta, MAX_FALL_SPEED)
	velocity.x = dir * WALK_SPEED
	move_and_slide()
	var on_floor := is_on_floor()
	if on_floor and not _was_on_floor:
		squash = 0.3
	_was_on_floor = on_floor
	if on_floor:
		walk_phase += delta * 14.0
	squash = move_toward(squash, 0.0, delta * 2.5)
	queue_redraw()


func _draw() -> void:
	if invuln > 0.0 and int(invuln * 12.0) % 2 == 0:
		return
	var sx := 1.0 + squash * 0.6
	var sy := 1.0 - squash * 0.6
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(dir * sx, sy) * ART_SCALE)
	var on_floor := is_on_floor()
	var leg := sin(walk_phase) * 5.0 if on_floor else 0.0
	var air_tuck := 0.0 if on_floor else -4.0

	# Farok
	var tail := PackedVector2Array()
	for i in 9:
		var t := i / 8.0
		tail.append(Vector2(-20 - t * 16, -22 - t * 26 + sin(walk_phase * 0.5 + t * 3.0) * 3.0 * t))
	draw_polyline(tail, DU.OUTLINE, 11.0, true)
	draw_polyline(tail, ORANGE, 7.0, true)
	DU.circle(self, tail[8], 4.0, WHITE)

	# Lábak (hátsó pár, majd első pár)
	for p in [[-14.0, leg], [12.0, -leg]]:
		var x: float = p[0]
		var off: float = p[1]
		DU.rounded_rect_outlined(self, Rect2(x - 5 + off * 0.5, -14 + air_tuck, 10, 14 - air_tuck * 0.5), 4, ORANGE, 2.5)
		DU.ellipse(self, Vector2(x + off * 0.5, -1 + air_tuck * 0.5), Vector2(6, 3.5), WHITE)

	# Test
	DU.ellipse(self, Vector2(0, -22), Vector2(24, 14), ORANGE, 3.0)
	DU.ellipse(self, Vector2(4, -15), Vector2(15, 6.5), WHITE)
	for sx2 in [-12.0, -4.0, 4.0]:
		draw_line(Vector2(sx2, -35), Vector2(sx2 - 3, -27), ORANGE_DARK, 3.0, true)

	# Fül
	DU.tri(self, Vector2(9, -42), Vector2(13, -62), Vector2(23, -47), DU.OUTLINE)
	DU.tri(self, Vector2(11.5, -44), Vector2(14, -57.5), Vector2(20.5, -47), ORANGE)
	DU.tri(self, Vector2(13.5, -46), Vector2(14.5, -53), Vector2(18.5, -47), PINK)
	DU.tri(self, Vector2(24, -48), Vector2(34, -62), Vector2(37, -42), DU.OUTLINE)
	DU.tri(self, Vector2(26, -47), Vector2(33.5, -57.5), Vector2(35, -44), ORANGE)

	# Fej, fehér pofi
	DU.circle(self, Vector2(23, -37), 15.0, ORANGE, 3.0)
	DU.ellipse(self, Vector2(25, -31), Vector2(11, 8), WHITE)
	DU.tri(self, Vector2(22, -48), Vector2(25, -48), Vector2(27, -31), WHITE)
	DU.tri(self, Vector2(23.5, -50), Vector2(19, -32), Vector2(30, -32), WHITE)
	for sx3 in [12.0, 34.0]:
		draw_line(Vector2(sx3, -40), Vector2(sx3 + (3.0 if sx3 < 20 else -3.0), -36), ORANGE_DARK, 2.0, true)

	# Szemek
	var tired := is_tired()
	for ex in [19.0, 29.0]:
		if tired or not alive:
			draw_line(Vector2(ex - 3.5, -39), Vector2(ex + 3.5, -39), DU.OUTLINE, 2.5, true)
		else:
			DU.ellipse(self, Vector2(ex, -39), Vector2(3.2, 4.6), DU.OUTLINE)
			DU.circle(self, Vector2(ex + 1.0, -40.5), 1.3, Color.WHITE)

	# Orr, száj, bajusz
	DU.tri(self, Vector2(23, -33), Vector2(27, -33), Vector2(25, -30.5), PINK)
	draw_arc(Vector2(23, -29.5), 2.2, 0.2, PI - 0.2, 8, DU.OUTLINE, 1.5, true)
	draw_arc(Vector2(27, -29.5), 2.2, 0.2, PI - 0.2, 8, DU.OUTLINE, 1.5, true)
	for wy in [-31.0, -28.0]:
		draw_line(Vector2(32, wy), Vector2(43, wy - 2 + (wy + 31) * 1.3), DU.OUTLINE, 1.2, true)
		draw_line(Vector2(18, wy), Vector2(8, wy - 2 + (wy + 31) * 1.3), DU.OUTLINE, 1.2, true)

	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if tired and alive:
		var t := Time.get_ticks_msec() / 1000.0
		var font := ThemeDB.fallback_font
		draw_string(font, Vector2(14 + sin(t * 2.0) * 4.0, -84 - fmod(t * 12.0, 12.0)), "z", HORIZONTAL_ALIGNMENT_LEFT, -1, 18, DU.OUTLINE)
		draw_string(font, Vector2(24 + sin(t * 2.0 + 1.0) * 4.0, -98 - fmod(t * 12.0, 12.0)), "Z", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, DU.OUTLINE)
