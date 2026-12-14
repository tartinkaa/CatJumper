## A hátsó fal (0.75 mélység): tapéta, ablakok, képek, polcok, emelet-párkány.
## Az ablakok üvege átlátszó, mögötte látszik a távoli város (sky_layer.gd).
## 96x128 rajzpixeles tömbökből áll; három tömb magas egy emelet.
extends Node

const Zones := preload("res://scripts/zones.gd")

const WALL := preload("res://assets/wall.png")
const WINDOW := preload("res://assets/window.png")
const PICTURES := [preload("res://assets/picture0.png"), preload("res://assets/picture1.png"), preload("res://assets/picture2.png")]
const SHELF := preload("res://assets/shelf.png")
const RADIATOR := preload("res://assets/radiator.png")
const TRIM := preload("res://assets/trim.png")
const BASEBOARD := preload("res://assets/baseboard.png")
const SIGN := preload("res://assets/sign.png")

const S := 0.75
const S_SHELF := 0.80
const CHUNK_ART := Vector2(96, 128)
const ROWS_PER_FLOOR := 3

var depth: Node
var seed_value := 0
var _chunk: Vector2            # tömbméret a réteg egységeiben
var _u := 1.0                  # egy rajzpixel a réteg egységeiben
var _chunks := {}


func build() -> void:
	_u = depth.PX / S
	_chunk = CHUNK_ART * _u


func update_around(center: Vector2, view: Vector2) -> void:
	var half := view * 0.5 / S
	var x0 := floori((center.x - half.x) / _chunk.x) - 1
	var x1 := floori((center.x + half.x) / _chunk.x) + 1
	var r0 := maxi(0, floori(-(center.y + half.y) / _chunk.y) - 1)
	var r1 := floori(-(center.y - half.y) / _chunk.y) + 1
	for cy in range(r0, r1 + 1):
		for cx in range(x0, x1 + 1):
			var k := Vector2i(cx, cy)
			if not _chunks.has(k):
				_chunks[k] = _make_chunk(cx, cy)
	for k in _chunks.keys():
		if k.x < x0 - 1 or k.x > x1 + 1 or k.y < r0 - 1 or k.y > r1 + 1:
			for n in _chunks[k]:
				n.queue_free()
			_chunks.erase(k)


func _make_chunk(cx: int, cy: int) -> Array:
	var nodes: Array = []
	var origin := Vector2(cx * _chunk.x, -(cy + 1) * _chunk.y)       # bal felső sarok
	var h := absi(hash([seed_value, cx, cy]))
	var row_in_floor := cy % ROWS_PER_FLOOR
	var is_window := row_in_floor == 1 and posmod(cx, 2) == 0 and h % 7 != 0

	if is_window:
		nodes.append(depth.sprite(WINDOW, S, origin, Rect2(), Vector2.ZERO))
	else:
		var wall: Sprite2D = depth.sprite(WALL, S, origin, Rect2(Vector2.ZERO, CHUNK_ART), Vector2.ZERO)
		wall.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		nodes.append(wall)
		# dísz a falon
		var pick := h % 10
		var center := origin + _chunk * 0.5 + Vector2((h / 16 % 21 - 10) * _u, (h / 512 % 21 - 10) * _u)
		if row_in_floor != 0 or cy > 0:
			if pick < 3:
				var pic: Texture2D = PICTURES[pick]
				var shadow: Sprite2D = depth.sprite(pic, S, center + Vector2(2, 3) * _u, Rect2(), Vector2(0.5, 0.5))
				shadow.modulate = Color(0.25, 0.15, 0.05, 0.22)
				shadow.z_index = 1
				nodes.append(shadow)
				var pic_sp: Sprite2D = depth.sprite(pic, S, center, Rect2(), Vector2(0.5, 0.5))
				pic_sp.z_index = 2
				nodes.append(pic_sp)
			elif pick == 3 or pick == 4:
				var shadow2: Sprite2D = depth.sprite(SHELF, S, center + Vector2(5, 7) * _u, Rect2(), Vector2(0.5, 0.5))
				shadow2.modulate = Color(0.25, 0.15, 0.05, 0.22)
				shadow2.z_index = 1
				nodes.append(shadow2)
				# a polc kicsit kiáll a falból: közelebbi rétegre kerül
				nodes.append(depth.sprite(SHELF, S_SHELF, center, Rect2(), Vector2(0.5, 0.5)))

	if cy == 0:
		# lábazat és (az ablakok alatt) radiátor a földszinten
		var bb: Sprite2D = depth.sprite(BASEBOARD, S, origin + Vector2(0, _chunk.y), Rect2(0, 0, CHUNK_ART.x, 12), Vector2(0, 1))
		bb.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		bb.z_index = 1
		nodes.append(bb)
		if posmod(cx, 2) == 0:
			var rad: Sprite2D = depth.sprite(RADIATOR, S, origin + Vector2(_chunk.x * 0.5, _chunk.y - 14 * _u), Rect2(), Vector2(0.5, 1))
			rad.z_index = 2
			nodes.append(rad)
		if posmod(cx, 3) == 1:
			_add_sign(nodes, origin + Vector2(_chunk.x * 0.5, _chunk.y * 0.25), "Földszint")
	elif row_in_floor == 0:
		# emeletelválasztó párkány a tömb alján + emelettábla
		var tr: Sprite2D = depth.sprite(TRIM, S, origin + Vector2(0, _chunk.y + 5 * _u), Rect2(0, 0, CHUNK_ART.x, 14), Vector2(0, 1))
		tr.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		tr.z_index = 1
		nodes.append(tr)
		if posmod(cx, 3) == 1:
			_add_sign(nodes, origin + Vector2(_chunk.x * 0.5, _chunk.y - 22 * _u), "%d. emelet" % (cy / ROWS_PER_FLOOR))
	return nodes


func _add_sign(nodes: Array, pos: Vector2, text: String) -> void:
	var plate: Sprite2D = depth.sprite(SIGN, S, pos, Rect2(), Vector2(0.5, 0.5))
	plate.z_index = 2
	nodes.append(plate)
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", 8)
	label.add_theme_color_override("font_color", Color("f4f1e6"))
	var text_size := ThemeDB.fallback_font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8)
	label.scale = depth.art_scale(S)
	label.position = pos + Vector2(-roundf(text_size.x * 0.5), -4.0) * _u
	label.z_index = 3
	depth.layer(S).add_child(label)
	nodes.append(label)
