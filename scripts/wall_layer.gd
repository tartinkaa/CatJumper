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

## Két egyforma háttértárgy (pl. két hűtő, két fotel, két ugyanolyan kép)
## legalább ennyi képernyőpixelre legyen egymástól (a tömbök közepe között
## mérve). Egy faltömb 192 px széles és 256 px magas, a képernyő 720 px széles.
## 0 = nincs korlát. Nagyobb szám = ritkábban ismétlődő, de üresebb fal.
const MIN_SAME_DISTANCE := 400.0

var depth: Node
var seed_value := 0
var _chunk: Vector2                  # tömbméret a réteg egységeiben
var _u := 1.0                        # egy rajzpixel a fal rétegének egységeiben
var _chunks := {}
var _textures := {}
var _plans := {}                     # a tömbök végleges tervei (gyorsítótár)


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


## Egy tömb első tervezete, csak a magból és a tömb helyéből számolva
## (nem függ attól, milyen sorrendben töltődnek be a tömbök).
## "item": a tárgy képfájlja a témán belül (pl. "furn0", "pic2", "decor1"),
## vagy "" ha a tömbben nincs tárgy. "kind": furn / pic / decor / hang.
func _base_plan(cx: int, cy: int) -> Dictionary:
	var h := absi(hash([seed_value, cx, cy]))
	var story := cy / ROWS_PER_FLOOR
	var row := cy % ROWS_PER_FLOOR                                   # 0 = az emelet alja
	var theme: Dictionary = Zones.theme(story)
	var plan := {
		"h": h, "story": story, "row": row, "theme": theme, "id": theme["id"],
		"is_window": row == 1 and posmod(cx, 2) == 0 and h % 7 != 0,
		"has_sign": row == 0 and posmod(cx, 3) == 1,
		"kind": "", "item": "",
	}
	var pick := h % 10
	if row == 0:
		if pick < 6:
			plan["kind"] = "furn"
			plan["item"] = "furn%d" % posmod(cx + story, int(theme["furniture"]))
		elif not plan["has_sign"]:
			plan["kind"] = "pic"
			plan["item"] = "pic%d" % posmod(cx + 2 * cy, int(theme["pictures"]))
	elif not plan["is_window"]:
		var hang: Array = theme["hang"]
		var decor_i := h / 7 % int(theme["decor"])
		if row == ROWS_PER_FLOOR - 1 and pick < 3 and decor_i in hang:
			plan["kind"] = "hang"
			plan["item"] = "decor%d" % decor_i
		elif pick < 5:
			plan["kind"] = "pic"
			plan["item"] = "pic%d" % posmod(cx + 2 * cy, int(theme["pictures"]))
		elif pick < 8 and not decor_i in hang:
			plan["kind"] = "decor"
			plan["item"] = "decor%d" % decor_i
	return plan


## A tömb végleges terve: ha a közeli korábbi tömbök első tervezetében már
## szerepel ugyanez a tárgy, akkor ugyanabból a fajtából (bútor, kép, dísz)
## egy másikat választ, amelyik még nincs a közelben. Így kevesebb tárgy esik
## ki a távolsági szabály miatt, és tarkább lesz a fal.
func _plan(cx: int, cy: int) -> Dictionary:
	var key := Vector2i(cx, cy)
	if _plans.has(key):
		return _plans[key]
	var plan := _base_plan(cx, cy)
	var kind: String = plan["kind"]
	if kind in ["furn", "pic", "decor"] and MIN_SAME_DISTANCE > 0.0:
		var theme: Dictionary = plan["theme"]
		var nearby := {}
		for other in _earlier_near(cx, cy):
			var o := _base_plan(other.x, other.y)
			if o["id"] == plan["id"]:
				nearby[o["item"]] = true
		var options: Array = []
		match kind:
			"furn":
				for i in int(theme["furniture"]):
					options.append("furn%d" % i)
			"pic":
				for i in int(theme["pictures"]):
					options.append("pic%d" % i)
			"decor":
				for i in int(theme["decor"]):
					if not i in theme["hang"]:
						options.append("decor%d" % i)
		var start := maxi(0, options.find(plan["item"]))
		for i in options.size():
			var cand: String = options[(start + i) % options.size()]
			if not nearby.has(cand):
				plan["item"] = cand
				break
	if _plans.size() > 20000:
		_plans.clear()
	_plans[key] = plan
	return plan


## A MIN_SAME_DISTANCE-nél közelebbi "korábbi" tömbök: balrább lévők, vagy
## ugyanabban az oszlopban lejjebb lévők.
func _earlier_near(cx: int, cy: int) -> Array:
	var out: Array = []
	var step: Vector2 = CHUNK_ART * depth.PX                         # egy tömb képernyőpixelben
	var nx := ceili(MIN_SAME_DISTANCE / step.x)
	var ny := ceili(MIN_SAME_DISTANCE / step.y)
	for dx in range(-nx, 1):
		for dy in range(-ny, ny + 1):
			if dx == 0 and dy >= 0:
				continue
			if cy + dy < 0 or Vector2(dx * step.x, dy * step.y).length() >= MIN_SAME_DISTANCE:
				continue
			out.append(Vector2i(cx + dx, cy + dy))
	return out


## Igaz, ha egy korábbi (balrább, vagy ugyanabban az oszlopban lejjebb lévő)
## tömb ugyanezt a tárgyat tervezi MIN_SAME_DISTANCE-nél közelebb.
## Ilyenkor ez a tömb üresen marad. Mivel mindig csak a korábbi tömböt
## tartjuk meg, két egyforma tárgy sosem lesz egymáshoz túl közel.
func _too_close_to_same(cx: int, cy: int, plan: Dictionary) -> bool:
	if plan["item"] == "" or MIN_SAME_DISTANCE <= 0.0:
		return false
	for other in _earlier_near(cx, cy):
		var o := _plan(other.x, other.y)
		if o["id"] == plan["id"] and o["item"] == plan["item"]:
			return true
	return false


func _make_chunk(cx: int, cy: int) -> Array:
	var nodes: Array = []
	var origin := Vector2(cx * _chunk.x, -(cy + 1) * _chunk.y)       # bal felső sarok
	var plan := _plan(cx, cy)
	var h: int = plan["h"]
	var story: int = plan["story"]
	var row: int = plan["row"]
	var id: String = plan["id"]
	var shadow: Color = plan["theme"]["shadow"]
	var jitter := Vector2((h / 16 % 21 - 10) * _u, (h / 512 % 17 - 8) * _u)
	var mid := origin + _chunk * 0.5
	var item: String = plan["item"]
	if _too_close_to_same(cx, cy, plan):
		item = ""

	if plan["is_window"]:
		nodes.append(depth.sprite(_tex(id, "window"), S, origin, Rect2(), Vector2.ZERO))
	else:
		# a minta a tömbök határán is folytatódik
		var wall_tex := _tex(id, "wall")
		var ts := wall_tex.get_size()
		var region := Rect2(posmod(cx * int(CHUNK_ART.x), int(ts.x)), posmod(-(cy + 1) * int(CHUNK_ART.y), int(ts.y)), CHUNK_ART.x, CHUNK_ART.y)
		var wall: Sprite2D = depth.sprite(wall_tex, S, origin, region, Vector2.ZERO)
		wall.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		nodes.append(wall)

	if row == 0:
		# lábazat, emelettábla
		var bb: Sprite2D = depth.sprite(_tex(id, "baseboard"), S, origin + Vector2(0, _chunk.y), Rect2(0, 0, CHUNK_ART.x, 12), Vector2(0, 1))
		bb.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		bb.z_index = 1
		nodes.append(bb)
		if plan["has_sign"]:
			_add_sign(nodes, origin + Vector2(_chunk.x * 0.5, _chunk.y * 0.22), "Földszint" if story == 0 else "%d. emelet" % story)
	if item == "":
		return nodes
	match plan["kind"]:
		"furn":
			var furn := _tex(id, item)
			var pos := Vector2(mid.x + jitter.x, origin.y + _chunk.y)
			var sh: Sprite2D = depth.sprite(furn, S, pos + Vector2(4, 0) * _u, Rect2(), Vector2(0.5, 1.0))
			sh.modulate = shadow
			sh.z_index = 2
			nodes.append(sh)
			nodes.append(depth.sprite(furn, S_FURN, pos, Rect2(), Vector2(0.5, 1.0)))
		"pic":
			var lift := Vector2(0, -12 * _u) if row == 0 else Vector2.ZERO
			_add_picture(nodes, _tex(id, item), mid + jitter + lift, shadow)
		"hang":
			# mennyezetről lógó dísz (pl. tükörgömb): a födém aljától indul
			nodes.append(depth.sprite(_tex(id, item), S_DECOR, Vector2(mid.x + jitter.x, origin.y + SLAB - 2.0), Rect2(), Vector2(0.5, 0.0)))
		"decor":
			var decor := _tex(id, item)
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
