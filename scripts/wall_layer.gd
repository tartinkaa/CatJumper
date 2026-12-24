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
## A paszuly indái a falon (a 8. emelettől, lásd Zones.overgrowth) egyetlen
## összefüggő hálót alkotnak: emeletenként négy futóinda megy végig a falon (a
## padló mentén, az ablakok alatt és fölött, a mennyezet alatt), ezeket
## függőleges indák kötik össze, és ezekből nő ki minden más: a levélcsomók, a
## lelógó indafüggönyök, az ablakokon átnövő szárak és a bútorokból, képekből
## kinőtt hajtások. A futóindák a vastag szárak (bean_layer.gd) mögött haladnak
## el, így azok ágainak látszanak. Képek: assets/bean/ (tools/art/bean.py).
const RUNNERS := 3                   # runner0..2.png leveles; runner3.png gyér, gyökérszerű
const RISERS := 2
const RUNNER_CENTER := 26.0          # a futóinda középvonala a kép tetejétől (rajzpixel)
const RUNNER_AMP := 4.0              # ennyit hullámzik (rajzpixel) ...
const RUNNER_WAVE := 48.0            # ... ilyen hullámhosszal: a tömb szélén és 24 rajzpixelenként épp a vonalán van
const GROUND_LINE := 7.0             # a legalsó futóinda ennyivel a padló fölött megy (rajzpixel)
const CEILING_LINE := 18.0           # a legfelső ennyivel az emelet teteje alatt
const PORT_OVERSHOOT := 14.0         # a fal előtti tárgyak hajtása ennyivel nő túl a futóindán (rajzpixel)
const STEM_WIDTH := 16.0
const VINE_TINT := Color(0.84, 0.9, 0.88)   # a fal indái kicsit tompábbak, hogy a pálya elemei elváljanak tőlük
## Hol lép ki a tárgy képéből a belőle kinőtt hajtás: x, y a kép bal felső
## sarkától (rajzpixel), a harmadik szám az iránya (-1 = fölfelé, 1 = lefelé).
## Innen egy vékony inda köti a legközelebbi futóindához.
const VINE_PORTS := {
	"babos/pic0": Vector3(54, 92, 1),
	"babos/pic1": Vector3(64, 0, -1),
	"babos/pic2": Vector3(81, 0, -1),
	"babos/decor1": Vector3(58, 0, -1),
	"babos/furn0": Vector3(98, 0, -1),
	"labor/decor1": Vector3(75, 80, 1),
}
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


## A futóindák vonalai egy emeleten (világ-y), alulról fölfelé.
func _vine_lines(story: int) -> Array:
	var floor_y := -story * ROWS_PER_FLOOR * _chunk.y
	return [floor_y - GROUND_LINE * _u, floor_y - _chunk.y, floor_y - 2.0 * _chunk.y, floor_y - 3.0 * _chunk.y + CEILING_LINE * _u]


## Ennyivel tér el a futóinda a vonalától az adott x helyen (hullámzik).
func _runner_offset(x: float) -> float:
	return RUNNER_AMP * _u * sin(TAU * fposmod(x, _chunk.x) / _u / RUNNER_WAVE)


func _bean(file: String) -> Texture2D:
	return _load("res://assets/bean/%s.png" % file)


func _add_vine(nodes: Array, file: String, pos: Vector2, anchor: Vector2, flip := false) -> Sprite2D:
	var sp: Sprite2D = depth.sprite(_bean(file), S, pos.round(), Rect2(), anchor)
	sp.flip_h = flip
	sp.z_index = 3
	sp.modulate = VINE_TINT
	nodes.append(sp)
	return sp


## A paszuly indahálójának ebbe a faltömbbe eső része. A tárgyak és az
## ablakkeretek elé kerül (a fal előtt álló bútorok és díszek mögé).
func _add_vines(nodes: Array, cx: int, cy: int, story: int, row: int, origin: Vector2, is_window: bool) -> void:
	var grow := Zones.overgrowth(story)
	if grow <= 0.0 or story >= Zones.ROOF_STORY:
		return
	var h := absi(hash([seed_value, cx, cy, 4242]))
	var lines := _vine_lines(story)
	var bottom: float = lines[row]

	# futóinda a tömb alján, a legfelső sorban a mennyezet alatt is
	var sparse := row == 0 or float(h % 100) / 100.0 > grow
	_add_vine(nodes, "runner3" if sparse else "runner%d" % (h / 100 % RUNNERS), Vector2(origin.x, bottom), Vector2.ZERO).offset = Vector2(0, -RUNNER_CENTER)
	if row == ROWS_PER_FLOOR - 1:
		_add_vine(nodes, "runner%d" % (h / 300 % RUNNERS), Vector2(origin.x, lines[3]), Vector2.ZERO).offset = Vector2(0, -RUNNER_CENTER)

	# függőleges inda a tömb bal szélén: összeköti az alatta és a fölötte futót
	if row > 0 and float(h / 1000 % 1000) / 1000.0 < grow * 0.5:
		_add_vine(nodes, "riser%d" % (h / 7 % RISERS), Vector2(origin.x, origin.y + _chunk.y), Vector2(0.5, 1.0), h / 11 % 2 == 0)

	var h2 := absi(hash([seed_value, cx, cy, 4243]))
	var x := origin.x + _chunk.x * (0.15 + 0.7 * float(h2 % 100) / 100.0)
	if row == 0:
		# a padlóról az első futóindáig felkúszó inda
		if float(h2 / 100 % 1000) / 1000.0 < grow * 0.55:
			_add_vine(nodes, "climber", Vector2(x, origin.y + _chunk.y), Vector2(0.5, 1.0), h2 / 7 % 2 == 0)
		return
	if row == ROWS_PER_FLOOR - 1 and float(h2 / 100 % 1000) / 1000.0 < grow * 0.6:
		# a mennyezet alatti futóindáról lelógó indafüggöny
		_add_vine(nodes, "curtain", Vector2(x, lines[3] - 4.0 * _u), Vector2(0.5, 0.0), h2 / 7 % 2 == 0)
	if not is_window and float(h2 / 100000 % 1000) / 1000.0 < grow * 0.35:
		# levélcsomó a tömb alján futó indán
		var cx2 := origin.x + _chunk.x * (0.2 + 0.6 * float(h2 / 13 % 100) / 100.0)
		_add_vine(nodes, "clump", Vector2(cx2, bottom + _runner_offset(cx2) + 2.0 * _u), Vector2(0.5, 1.0), h2 / 17 % 2 == 0)


## Ha a tárgyból hajtás nő ki (VINE_PORTS), vékony inda köti a legközelebbi
## futóindához. A falon lévő képeknél pontosan a futóindáig ér; a fal előtt
## álló bútoroknál és díszeknél (más mélység) kicsit túlnő rajta, és
## hajtáscsúcsban végződik, így bármerről nézve keresztezi.
func _add_port_vine(nodes: Array, tex: Texture2D, s: float, pos: Vector2, anchor: Vector2, story: int) -> void:
	var key := tex.resource_path.trim_prefix("res://assets/themes/").get_basename()
	if not VINE_PORTS.has(key):
		return
	var port: Vector3 = VINE_PORTS[key]
	var u: float = depth.PX / s
	var p := pos + (Vector2(port.x, port.y) - (tex.get_size() * anchor).round()) * u
	var target := INF
	for line: float in _vine_lines(story):
		var y := line + _runner_offset(p.x)
		if (y - p.y) * port.z > 0.0 and absf(y - p.y) < absf(target - p.y):
			target = y
	if target == INF:
		return
	var same_layer := is_equal_approx(s, S)
	var length := maxi(2, roundi(absf(target - p.y) / u + (0.0 if same_layer else PORT_OVERSHOOT)))
	var stem_tex := _bean("stem")
	var top := Vector2(p.x, p.y - length * u if port.z < 0.0 else p.y)
	var stem: Sprite2D = depth.sprite(stem_tex, s, top, Rect2(0, 0, STEM_WIDTH, length))
	stem.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	stem.z_index = 2
	if same_layer:
		stem.modulate = VINE_TINT
	nodes.append(stem)
	if not same_layer:
		var tip: Sprite2D = depth.sprite(_bean("tip"), s, Vector2(p.x, p.y + port.z * length * u), Rect2(), Vector2(0.5, 1.0 if port.z < 0.0 else 0.0))
		tip.flip_v = port.z > 0.0
		tip.z_index = 2
		nodes.append(tip)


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
	_add_vines(nodes, cx, cy, story, row, origin, is_window)
	if is_window:
		return nodes

	var item := _pick(cx, cy)
	if item.is_empty() or _too_close_to_same(cx, cy, item):
		return nodes
	var tex: Texture2D = item["tex"]
	var pos: Vector2 = item["pos"]
	var sh_tex := _shadow_tex(tex)
	var layer_s := S
	var anchor := Vector2(0.5, 0.5)
	match item["kind"]:
		"furn":
			layer_s = S_FURN
			anchor = Vector2(0.5, 1.0)
		"hang":
			layer_s = S_DECOR
			anchor = Vector2(0.5, 0.0)
		"decor":
			layer_s = S_DECOR
	_add_shadow(nodes, sh_tex, tex, layer_s, pos, anchor, shadow)
	_add_port_vine(nodes, tex, layer_s, pos, anchor, story)
	_add_object(nodes, tex, layer_s, pos, anchor)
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
	plate.z_index = 4                # az indák fölött, hogy olvasható maradjon
	nodes.append(plate)
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", 8)
	label.add_theme_color_override("font_color", Color("f4f1e6"))
	var text_size := ThemeDB.fallback_font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 8)
	label.scale = depth.art_scale(S)
	label.position = pos + Vector2(-roundf(text_size.x * 0.5), -4.0) * _u
	label.z_index = 5
	depth.layer(S).add_child(label)
	nodes.append(label)
