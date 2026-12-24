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
## Az árnyékképek (tools/art/shadows.py PAD) ennyi képponttal nagyobbak a tárgynál.
const SHADOW_PAD := 16.0
## A szoba árnyékszínének (zones.gd "shadow") átlátszóságát ennyivel szorozzuk:
## nagyobb szám = sötétebb árnyék a falon.
const SHADOW_STRENGTH := 2.2
const SIGN_Y := 0.1                  # az emelettábla magassága a tömbben (fent, hogy a bútorok elférjenek alatta)
## A paszuly indái a falon (a 8. emelettől, lásd Zones.overgrowth): 0 = a
## mennyezetről lelógó, 1 = a padlóról felkúszó, 2 = keresztben futó, 3 = levélcsomó.
const CREEPERS := 4
const BOARD_PERIOD := 4              # ennyi faltömbönként jön egy nagy falitábla (ahol van a témában)

var depth: Node
var seed_value := 0
var _chunk: Vector2                  # tömbméret a réteg egységeiben
var _u := 1.0                        # egy rajzpixel a fal rétegének egységeiben
var _chunks := {}
var _textures := {}
var _picks := {}                     # a tömbök végleges tárgyai (gyorsítótár)


func build() -> void:
	_u = depth.PX / S
	_chunk = CHUNK_ART * _u


func _tex(theme_id: String, file: String) -> Texture2D:
	return _load("res://assets/themes/%s/%s.png" % [theme_id, file])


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


## Egy tömb tárgyának terve (az ütközésvizsgálat nélkül), csak a hash-ből
## számolva, így a szomszéd tömbök is ki tudják számolni egymás tárgyát.
## A tárgyak egy része szélesebb a tömbnél, ezért a _make_chunk ellenőrzi,
## hogy ne lógjanak bele a szomszéd tárgyába, ablakába vagy emelettáblájába.
## Visszaad: {} (nincs tárgy) vagy {"kind", "tex", "pos", "anchor", "rect"};
## a rect a tárgy helye a fal rétegének egységeiben.
func _plan(cx: int, cy: int, furn_shift := 0) -> Dictionary:
	var origin := Vector2(cx * _chunk.x, -(cy + 1) * _chunk.y)
	var h := absi(hash([seed_value, cx, cy]))
	var story := cy / ROWS_PER_FLOOR
	var row := cy % ROWS_PER_FLOOR
	var theme: Dictionary = Zones.theme(story)
	var id: String = theme["id"]
	var jitter := Vector2((h / 16 % 21 - 10) * _u, (h / 512 % 17 - 8) * _u)
	var mid := origin + _chunk * 0.5
	var pick := h % 10
	if _is_window(cx, cy):
		return {"kind": "window", "rect": Rect2(origin, _chunk)}
	if _in_board(cx, cy):
		return _board(cx, story, id, mid)
	var item := {}
	if row == 0:
		if pick < 6:
			var n := int(theme["furniture"])
			item = {"kind": "furn", "tex": _tex(id, "furn%d" % posmod(cx + story + furn_shift, n)),
				"pos": Vector2(mid.x + jitter.x, origin.y + _chunk.y), "anchor": Vector2(0.5, 1.0)}
		elif not _has_sign(cx, cy):
			item = {"kind": "pic", "tex": _tex(id, "pic%d" % posmod(cx + 2 * cy, int(theme["pictures"]))),
				"pos": mid + jitter + Vector2(0, -12 * _u), "anchor": Vector2(0.5, 0.5)}
	else:
		var hang: Array = theme["hang"]
		var decor_i := h / 7 % int(theme["decor"])
		if row == ROWS_PER_FLOOR - 1 and pick < 3 and decor_i in hang:
			# mennyezetről lógó dísz (pl. tükörgömb): a födém aljától indul
			item = {"kind": "hang", "tex": _tex(id, "decor%d" % decor_i),
				"pos": Vector2(mid.x + jitter.x, origin.y + SLAB - 2.0), "anchor": Vector2(0.5, 0.0)}
		elif pick < 5:
			item = {"kind": "pic", "tex": _tex(id, "pic%d" % posmod(cx + 2 * cy, int(theme["pictures"]))),
				"pos": mid + jitter, "anchor": Vector2(0.5, 0.5)}
		elif pick < 8 and not decor_i in hang:
			item = {"kind": "decor", "tex": _tex(id, "decor%d" % decor_i), "pos": mid + jitter, "anchor": Vector2(0.5, 0.5)}
	if item.is_empty():
		return item
	var size: Vector2 = item["tex"].get_size() * _u
	var pos: Vector2 = item["pos"]
	# a fali tárgyak ne lógjanak ki a tömb tetején/alján (a nagy képek se érjenek az ablakba)
	if item["kind"] == "pic" or item["kind"] == "decor":
		var lo := origin.y + size.y * 0.5 + 2.0 * _u
		var hi := origin.y + _chunk.y - size.y * 0.5 - 2.0 * _u
		pos.y = clampf(pos.y, lo, maxf(lo, hi))
	# ha a tárgy keskenyebb a tömbnél, a tömbön belül marad
	var room := maxf(0.0, (_chunk.x - size.x) * 0.5 - 2.0 * _u)
	pos.x = clampf(pos.x, mid.x - room, mid.x + room) if size.x < _chunk.x else mid.x
	item["pos"] = pos
	var anchor: Vector2 = item["anchor"]
	item["rect"] = Rect2(pos - size * anchor, size)
	return item


## Egy nagy falitábla (theme["boards"]) három tömb széles helyet foglal az
## emelet középső sorában, két ablak között: a BOARD_PERIOD-onként ismétlődő
## négy tömbből az 1., 2. és 3. az övé, a 0. az ablaké.
func _in_board(cx: int, cy: int) -> bool:
	return cy % ROWS_PER_FLOOR == 1 and posmod(cx, BOARD_PERIOD) != 0 and Zones.theme(cy / ROWS_PER_FLOOR).has("boards")


## A falitábla terve: a hely középső tömbjéhez tartozik, a két szélső üres.
## Oldalra haladva sorban jönnek a táblák, hogy mindegyiket látni lehessen.
func _board(cx: int, story: int, id: String, mid: Vector2) -> Dictionary:
	if posmod(cx, BOARD_PERIOD) != 2:
		return {}
	var n := int(Zones.theme(story)["boards"])
	var tex := _tex(id, "board%d" % posmod(floori(float(cx) / BOARD_PERIOD) + absi(hash([seed_value, story])), n))
	var size: Vector2 = tex.get_size() * _u
	return {"kind": "pic", "tex": tex, "pos": mid, "anchor": Vector2(0.5, 0.5), "rect": Rect2(mid - size * 0.5, size)}


func _is_window(cx: int, cy: int) -> bool:
	if _in_board(cx, cy):
		return false
	return cy % ROWS_PER_FLOOR == 1 and posmod(cx, 2) == 0 and absi(hash([seed_value, cx, cy])) % 7 != 0


func _has_sign(cx: int, cy: int) -> bool:
	return cy % ROWS_PER_FLOOR == 0 and posmod(cx, 4) == 1


## Az emelettábla helye (a tábla egy egész tömb széles).
func _sign_rect(cx: int, cy: int) -> Rect2:
	var origin := Vector2(cx * _chunk.x, -(cy + 1) * _chunk.y)
	var c := origin + Vector2(_chunk.x * 0.5, _chunk.y * SIGN_Y)
	var sz := SIGN.get_size() * _u
	return Rect2(c - sz * 0.5, sz)


## Elfér-e a tárgy: nem ér bele a bal szomszéd tárgyába, a szomszédos
## ablakokba és az emelettáblákba (a jobb szomszéd a mi tárgyunkhoz igazodik).
func _fits(item: Dictionary, cx: int, cy: int) -> bool:
	var r: Rect2 = item["rect"]
	var gap := 3.0 * _u
	var left := _plan(cx - 1, cy)
	if not left.is_empty() and (left["rect"] as Rect2).grow(gap).intersects(r):
		return false
	if not left.is_empty() and left["kind"] == "furn":
		# a bal szomszéd a téma másik bútorát is választhatta
		if (_plan(cx - 1, cy, 1)["rect"] as Rect2).grow(gap).intersects(r):
			return false
	for dx in [-1, 0, 1]:
		# ablakok ugyanebben a sorban és (a magas bútoroknál) a fölötte lévőben
		for dy in [0, 1]:
			if _is_window(cx + dx, cy + dy) and _plan(cx + dx, cy + dy)["rect"].grow(gap).intersects(r):
				return false
		if _has_sign(cx + dx, cy) and _sign_rect(cx + dx, cy).grow(gap).intersects(r):
			return false
	return true


## A tömb tárgya, ha elfér (lásd _fits), különben {}. Ha a bútor nem fér el
## (pl. magas hűtő ablak alatt), a téma másik bútorával próbálkozik.
func _pick(cx: int, cy: int) -> Dictionary:
	var key := Vector2i(cx, cy)
	if _picks.has(key):
		return _picks[key]
	var item := {}
	if not _is_window(cx, cy):
		item = _plan(cx, cy)
		if not item.is_empty() and item["kind"] == "furn" and not _fits(item, cx, cy):
			item = _plan(cx, cy, 1)
		if not item.is_empty() and not _fits(item, cx, cy):
			item = {}
	if _picks.size() > 20000:
		_picks.clear()
	_picks[key] = item
	return item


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
## tömb ugyanezt a tárgyat választja MIN_SAME_DISTANCE-nél közelebb.
## Ilyenkor ez a tömb üresen marad. Mivel mindig csak a korábbi tömböt
## tartjuk meg, két egyforma tárgy sosem lesz egymáshoz túl közel.
func _too_close_to_same(cx: int, cy: int, item: Dictionary) -> bool:
	if MIN_SAME_DISTANCE <= 0.0:
		return false
	for other in _earlier_near(cx, cy):
		var o := _pick(other.x, other.y)
		if not o.is_empty() and o["tex"] == item["tex"]:
			return true
	return false


## A paszuly indái a faltömbön: a mennyezetről lógnak, a padlóról kúsznak fel,
## vagy a fal közepén futnak. A tárgyak és az ablakkeretek elé kerülnek.
func _add_creepers(nodes: Array, cx: int, cy: int, story: int, row: int, origin: Vector2, is_window: bool) -> void:
	var grow := Zones.overgrowth(story)
	if grow <= 0.0 or story >= Zones.ROOF_STORY:
		return
	for n in 2:
		var h := absi(hash([seed_value, cx, cy, n, 4242]))
		if float(h % 1000) / 1000.0 >= grow * (0.8 if n == 0 else 0.45):
			continue
		var kind := 2 + h / 1000 % 2
		var anchor := Vector2(0.5, 0.5)
		var pos := origin + Vector2(_chunk.x * (0.2 + 0.6 * float(h / 4000 % 100) / 100.0), _chunk.y * (0.25 + 0.5 * float(h / 400000 % 100) / 100.0))
		if row == ROWS_PER_FLOOR - 1 and n == 0:
			kind = 0                                 # a mennyezetről lóg
			anchor = Vector2(0.5, 0.0)
			pos.y = origin.y + SLAB * 0.5 / S
		elif row == 0 and n == 0 and not is_window:
			kind = 1                                 # a padlóról kúszik fel
			anchor = Vector2(0.5, 1.0)
			pos.y = origin.y + _chunk.y
		elif is_window:
			continue
		var sp: Sprite2D = depth.sprite(_load("res://assets/bean/creeper%d.png" % kind), S, pos.round(), Rect2(), anchor)
		sp.flip_h = h / 7 % 2 == 0
		sp.z_index = 3
		nodes.append(sp)


func _make_chunk(cx: int, cy: int) -> Array:
	var nodes: Array = []
	var origin := Vector2(cx * _chunk.x, -(cy + 1) * _chunk.y)       # bal felső sarok
	var story := cy / ROWS_PER_FLOOR
	var row := cy % ROWS_PER_FLOOR                                   # 0 = az emelet alja
	var theme: Dictionary = Zones.theme(story)
	var id: String = theme["id"]
	var shadow: Color = theme["shadow"]

	var is_window := _is_window(cx, cy)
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

	if row == 0:
		# lábazat, emelettábla
		var bb: Sprite2D = depth.sprite(_tex(id, "baseboard"), S, origin + Vector2(0, _chunk.y), Rect2(0, 0, CHUNK_ART.x, 12), Vector2(0, 1))
		bb.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		bb.z_index = 1
		nodes.append(bb)
		if _has_sign(cx, cy):
			_add_sign(nodes, origin + Vector2(_chunk.x * 0.5, _chunk.y * SIGN_Y), "Földszint" if story == 0 else "%d. emelet" % story)
	_add_creepers(nodes, cx, cy, story, row, origin, is_window)
	if is_window:
		return nodes

	var item := _pick(cx, cy)
	if item.is_empty() or _too_close_to_same(cx, cy, item):
		return nodes
	var tex: Texture2D = item["tex"]
	var pos: Vector2 = item["pos"]
	var sh_tex := _shadow_tex(tex)
	match item["kind"]:
		"furn":
			_add_shadow(nodes, sh_tex, tex, S_FURN, pos, Vector2(0.5, 1.0), shadow)
			_add_object(nodes, tex, S_FURN, pos, Vector2(0.5, 1.0))
		"pic":
			_add_shadow(nodes, sh_tex, tex, S, pos, Vector2(0.5, 0.5), shadow)
			_add_object(nodes, tex, S, pos, Vector2(0.5, 0.5))
		"hang":
			_add_shadow(nodes, sh_tex, tex, S_DECOR, pos, Vector2(0.5, 0.0), shadow)
			_add_object(nodes, tex, S_DECOR, pos, Vector2(0.5, 0.0))
		"decor":
			_add_shadow(nodes, sh_tex, tex, S_DECOR, pos, Vector2(0.5, 0.5), shadow)
			_add_object(nodes, tex, S_DECOR, pos, Vector2(0.5, 0.5))
	return nodes


## A tárgy maga; mindig az árnyékok fölött (a szomszéd tárgy árnyéka sem takarja).
func _add_object(nodes: Array, tex: Texture2D, s: float, pos: Vector2, anchor: Vector2) -> void:
	var sp: Sprite2D = depth.sprite(tex, s, pos, Rect2(), anchor)
	sp.z_index = 2
	nodes.append(sp)


## A tárgy saját árnyékképe (<név>_sh.png, lásd tools/art/shadows.py).
func _shadow_tex(tex: Texture2D) -> Texture2D:
	return _load(tex.resource_path.get_basename() + "_sh.png")


func _load(path: String) -> Texture2D:
	if not _textures.has(path):
		_textures[path] = load(path)
	return _textures[path]


## Valósághű árnyék a tárgy mögé, ugyanarra a rétegre, hogy pontosan együtt
## mozogjon vele. Az árnyékkép minden oldalon SHADOW_PAD képponttal nagyobb,
## és a fény iránya, a faltól való távolság és a lágy szél már bele van rajzolva;
## itt csak a szoba árnyékszínét kapja meg.
func _add_shadow(nodes: Array, sh_tex: Texture2D, tex: Texture2D, s: float, pos: Vector2, anchor: Vector2, shadow: Color) -> void:
	if sh_tex == null:
		return
	var sh: Sprite2D = depth.sprite(sh_tex, s, pos, Rect2(), Vector2.ZERO)
	sh.offset = -(Vector2(SHADOW_PAD, SHADOW_PAD) + (tex.get_size() * anchor).round())
	sh.modulate = Color(shadow.r, shadow.g, shadow.b, clampf(shadow.a * SHADOW_STRENGTH, 0.0, 0.9))
	sh.z_index = 1
	nodes.append(sh)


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
