## A hátsó fal (0.75 mélység), emeletenként más szobatémával: tapéta vagy
## csempe, ablak, képek, fali díszek és a padlón álló bútorok.
## Az ablakok üvege átlátszó, mögötte látszik a távoli város (sky_layer.gd).
## A fal 96x128 rajzpixeles tömbökből áll; három tömb magas egy emelet.
## A téma képei: assets/themes/<id>/ (lásd zones.gd és tools/art/themes.py).
extends Node

const Zones := preload("res://scripts/zones.gd")
const SIGN := preload("res://assets/sign.png")

const S := 0.75                      # a fal mélysége
const S_FURN := 0.78                 # a bútorok kicsit a fal előtt állnak
const S_DECOR := 0.80                # a fali díszek kiállnak a falból
const CHUNK_ART := Vector2(96, 128)
const ROWS_PER_FLOOR := 3
const SLAB := 36.0                   # a födém vastagsága (floor_slice.gd)

var depth: Node
var seed_value := 0
var _chunk: Vector2                  # tömbméret a réteg egységeiben
var _u := 1.0                        # egy rajzpixel a fal rétegének egységeiben
var _chunks := {}
var _textures := {}


func build() -> void:
	_u = depth.PX / S
	_chunk = CHUNK_ART * _u


func _tex(theme_id: String, file: String) -> Texture2D:
	var path := "res://assets/themes/%s/%s.png" % [theme_id, file]
	if not _textures.has(path):
		_textures[path] = load(path)
	return _textures[path]


func update_around(center: Vector2, view: Vector2) -> void:
	var half := view * 0.5 / S
	var x0 := floori((center.x - half.x) / _chunk.x) - 1
	var x1 := floori((center.x + half.x) / _chunk.x) + 1
	var r0 := maxi(0, floori(-(center.y + half.y) / _chunk.y) - 1)
	var r1 := floori(-(center.y - half.y) / _chunk.y) + 1
	r1 = mini(r1, Zones.ROOF_STORY * ROWS_PER_FLOOR - 1)             # a háztető fölött nincs fal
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
	var story := cy / ROWS_PER_FLOOR
	var row := cy % ROWS_PER_FLOOR                                   # 0 = az emelet alja
	var theme: Dictionary = Zones.theme(story)
	var id: String = theme["id"]
	var shadow: Color = theme["shadow"]
	var jitter := Vector2((h / 16 % 21 - 10) * _u, (h / 512 % 17 - 8) * _u)
	var mid := origin + _chunk * 0.5
	# a képek sorban váltakoznak, hogy ne kerüljön egymás mellé két egyforma

	var is_window := row == 1 and posmod(cx, 2) == 0 and h % 7 != 0
	if is_window:
		nodes.append(depth.sprite(_tex(id, "window"), S, origin, Rect2(), Vector2.ZERO))
	else:
		# a minta a tömbök határán is folytatódik
		var wall_tex := _tex(id, "wall")
		var ts := wall_tex.get_size()
		var region := Rect2(posmod(cx * int(CHUNK_ART.x), int(ts.x)), posmod(-(cy + 1) * int(CHUNK_ART.y), int(ts.y)), CHUNK_ART.x, CHUNK_ART.y)
		var wall: Sprite2D = depth.sprite(wall_tex, S, origin, region, Vector2.ZERO)
		wall.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		nodes.append(wall)

	var pick := h % 10
	if row == 0:
		# lábazat, emelettábla, bútorok
		var bb: Sprite2D = depth.sprite(_tex(id, "baseboard"), S, origin + Vector2(0, _chunk.y), Rect2(0, 0, CHUNK_ART.x, 12), Vector2(0, 1))
		bb.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		bb.z_index = 1
		nodes.append(bb)
		var has_sign := posmod(cx, 3) == 1
		if has_sign:
			_add_sign(nodes, origin + Vector2(_chunk.x * 0.5, _chunk.y * 0.22), "Földszint" if story == 0 else "%d. emelet" % story)
		if pick < 6:
			var furn := _tex(id, "furn%d" % posmod(cx + story, int(theme["furniture"])))
			var pos := Vector2(mid.x + jitter.x, origin.y + _chunk.y)
			var sh: Sprite2D = depth.sprite(furn, S, pos + Vector2(4, 0) * _u, Rect2(), Vector2(0.5, 1.0))
			sh.modulate = shadow
			sh.z_index = 2
			nodes.append(sh)
			nodes.append(depth.sprite(furn, S_FURN, pos, Rect2(), Vector2(0.5, 1.0)))
		elif not has_sign:
			_add_picture(nodes, _tex(id, "pic%d" % posmod(cx + 2 * cy, int(theme["pictures"]))), mid + jitter + Vector2(0, -12 * _u), shadow)
	elif not is_window:
		var hang: Array = theme["hang"]
		var decor_i := h / 7 % int(theme["decor"])
		if row == ROWS_PER_FLOOR - 1 and pick < 3 and decor_i in hang:
			# mennyezetről lógó dísz (pl. tükörgömb): a födém aljától indul
			nodes.append(depth.sprite(_tex(id, "decor%d" % decor_i), S_DECOR, Vector2(mid.x + jitter.x, origin.y + SLAB - 2.0), Rect2(), Vector2(0.5, 0.0)))
		elif pick < 5:
			_add_picture(nodes, _tex(id, "pic%d" % posmod(cx + 2 * cy, int(theme["pictures"]))), mid + jitter, shadow)
		elif pick < 8 and not decor_i in hang:
			var decor := _tex(id, "decor%d" % decor_i)
			var sh2: Sprite2D = depth.sprite(decor, S, mid + jitter + Vector2(5, 7) * _u, Rect2(), Vector2(0.5, 0.5))
			sh2.modulate = shadow
			sh2.z_index = 1
			nodes.append(sh2)
			nodes.append(depth.sprite(decor, S_DECOR, mid + jitter, Rect2(), Vector2(0.5, 0.5)))
	return nodes


func _add_picture(nodes: Array, tex: Texture2D, pos: Vector2, shadow: Color) -> void:
	var sh: Sprite2D = depth.sprite(tex, S, pos + Vector2(2, 3) * _u, Rect2(), Vector2(0.5, 0.5))
	sh.modulate = shadow
	sh.z_index = 1
	nodes.append(sh)
	var sp: Sprite2D = depth.sprite(tex, S, pos, Rect2(), Vector2(0.5, 0.5))
	sp.z_index = 2
	nodes.append(sp)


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
