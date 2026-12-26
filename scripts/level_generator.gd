## Véletlen, de determinisztikus pályagenerátor.
##
## A világ 960 px széles szakaszokra és 1024 px magas emeletekre oszlik. Egy
## (szakasz, emelet) páros tartalma csak a (seed, szakasz, emelet) hármastól
## függ, így ugyanoda visszatérve ugyanaz a pálya fogad, és oldalra, felfelé
## végtelen.
##
## A háztetőtől fölfelé nincs több kaparófa: ott a paszuly járható leveleit
## építi meg (a terv: bean_plan.gd, egy levél: bean_leaf.gd).
##
## Egy szakaszban "macskabútorok" épülnek az emelet padlójáról felfelé:
## - az alsó két sor lapjainak oszlopa leérhet a padlóig,
## - a magasabb lapok oszlopa mindig egy alattuk lévő lapról indul,
## - minden szakaszban van egy főtorony, amely a padlótól a legfelső sorig ér,
##   így mindig fel lehet jutni a következő emeletre.
##
## A lapok közrefogják a játéksíkot (1.0, lásd depth.gd): elöl a részletes
## homloklap, mögötte a tető, az alj és az oldal szeletei. Cini, az ellenségek
## és a jutifalik a játéksíkon vannak, vagyis a homlokélnél két szelettel
## beljebb állnak a lapon. Ugrás közben Cini mindennek az elejére kerül (cat.gd).
extends Node

const Zones := preload("res://scripts/zones.gd")
const Pickup := preload("res://scripts/pickup.gd")
const Enemy := preload("res://scripts/enemy.gd")
const DiscoPad := preload("res://scripts/disco_pad.gd")
const BeanPlan := preload("res://scripts/bean_plan.gd")
const BeanLeaf := preload("res://scripts/bean_leaf.gd")
const BeanShoot := preload("res://scripts/bean_shoot.gd")
const FloorLayer := preload("res://scripts/floor_layer.gd")
const SHOOT_BASE := preload("res://assets/bean/shoot_base.png")
const CLOUD_HOLE := preload("res://assets/bean/cloud_hole_small.png")
const CLOUD_HOLE_DROP := 5.0                      # a felszakadt felhő képe ennyi rajzpixellel lóg a járószint alá
## A paszuly indái a kaparófákon (a 8. emelettől a 10-ig, lásd Zones.overgrowth).
const VINE_WRAP := preload("res://assets/bean/wrap.png")        # az oszlopra tekeredő inda (ismétlődik)
const VINE_DRAPE := preload("res://assets/bean/drape.png")      # a lapról lelógó indák, 3 változat
const VINE_DRAPE_CELL := Vector2(24, 22)

## Minden szintnek saját, a témájához illő kaparófa-készlete van
## (assets/posts/<téma-id>/, lásd tools/art/posts.py): lapok, oszlop,
## oszlopfej, talp és lógó játékok. Az elrendezésük minden témában azonos.
## Ami egy témából hiányzik (pl. oszlopfej), az ott nem rajzolódik ki; ahol
## nincs pads.png (diszkó), ott a lap a padló mintájára készül (disco_pad.gd).
const SKIN_FILES := ["pads", "post_body", "post_top", "post_base", "toys"]
const DISCO_TILE := 32.0                          # ekkora egy csempe a diszkólapon (rajzpixel)

const SECTION_W := 960.0
const SECTION_MARGIN := 30.0
const ROWS := Zones.ROWS_PER_FLOOR - 1            # 5 lapsor emeletenként
const ROW_H := Zones.ROW_HEIGHT
const MIN_GAP := 110.0                            # egy sorban két lap között legalább ennyi hely
const MIN_OVERLAP := 96.0                         # egy lap és a tartója legalább ennyit fedjen át
const LOW_ROWS := 2                               # eddig a sorig érhet le oszlop a padlóra
const MAX_POST_ROWS := 2                          # egy oszlop legfeljebb ennyi sort hidal át

const PAD_WIDTHS_ART := [110, 130, 150, 180, 220] # rajzpixel; a világban a kétszerese (220–440 px)
const PAD_H_ART := 12
const PAD_CELL_W := 224
const PAD_COLORS := 3
const PAD_SLICES := [0.948, 0.961, 0.974, 0.987, 1.0, 1.013, 1.026]   # a játéksík (1.0) előtt két szelet
const PAD_FRONT := 1.026                          # a homloklap mélysége; a lapról lógó dolgok is itt vannak
const POST_S := 0.987                             # az oszlopok a lap mélységének közepén állnak
const PIGEON_RANGE := 230.0                       # a galamb ennyit repül jobbra-balra a helyétől
const PIGEON_DROP := 34.0                         # a két lapsor közti sáv közepéhez képest ennyivel lejjebb repül
const SPAWN_SAFE_X := 520.0                       # a kezdőhely körül nincs ellenség
# a paszuly levelein (a háztetőtől fölfelé):
const LEAF_ENEMY_SHARE := 0.5                     # a lapokhoz képest ennyiszer olyan gyakori az ellenség
const LEAF_ENEMY_MIN_W := 300.0                   # ennél rövidebb levélen nincs ellenség
const LEAF_SAFE := 110.0                          # a szár mellett ennyi helyre nem jön be az ellenség
const LEAF_EXTRA_CHANCE := 0.45                   # katica, hüvely vagy virág a levélen

var seed_value := 0
var depth: Node
var bean_plan: BeanPlan
var _sections := {}       # Vector2i(szakasz, emelet) -> Array[Node]
var _collected := {}      # felvett jutifalik kulcsai
var _skins := {}          # téma-id -> {"pads": Texture2D, ...}
var _blink_time := 0.0    # a diszkólapok villogása (a padlóval egy ütemben, lásd floor_layer.gd)
var _blink := 0


func _rng(section: int, story: int, salt := 0) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.seed = hash([seed_value, section, story, salt])
	return r


func update_around(center: Vector2, view: Vector2) -> void:
	var c0 := floori((center.x - view.x * 0.5) / SECTION_W) - 1
	var c1 := floori((center.x + view.x * 0.5) / SECTION_W) + 1
	var f0 := maxi(0, floori(-(center.y + view.y) / Zones.FLOOR_HEIGHT))
	var f1 := maxi(0, floori(-(center.y - view.y) / Zones.FLOOR_HEIGHT))
	for f in range(f0, f1 + 1):
		for c in range(c0, c1 + 1):
			var k := Vector2i(c, f)
			if not _sections.has(k):
				_sections[k] = _build_section(c, f)
	for k in _sections.keys():
		if k.x < c0 - 1 or k.x > c1 + 1 or k.y < f0 - 1 or k.y > f1 + 1:
			for n in _sections[k]:
				if is_instance_valid(n):
					n.queue_free()
			_sections.erase(k)


func _process(delta: float) -> void:
	_blink_time += delta
	var b := int(_blink_time * 2.0)
	if b != _blink:
		_blink = b
		get_tree().call_group("disco_pad", "set_blink", b)


## A szint kaparófa-készlete (a textúrák témánként egyszer töltődnek be).
func skin(story: int) -> Dictionary:
	var theme: Dictionary = Zones.zone_theme(story)
	var id: String = theme["id"]
	if not _skins.has(id):
		var d := {"floor": theme["floor"]}
		for f in SKIN_FILES:
			var path := "res://assets/posts/%s/%s.png" % [id, f]
			d[f] = load(path) if ResourceLoader.exists(path) else null
		_skins[id] = d
	return _skins[id]


# ---------------------------------------------------------------- tervezés

## Egy szakasz lapjainak terve: szótárak listája (x, y, w, wi, row, support).
## A support a tartó lap indexe a listában, vagy -1, ha a padlóról indul.
## A háztetőtől fölfelé a szakaszban álló babszárak levelei (bean_plan.gd leaves()).
func plan_section(section: int, story: int) -> Array:
	if Zones.is_roof_zone(story):
		var all: Array = []
		for plant in _plants(section, story):
			all.append_array(bean_plan.leaves(plant, story))
		return all
	var rng := _rng(section, story)
	var left := section * SECTION_W + SECTION_MARGIN
	var right := (section + 1) * SECTION_W - SECTION_MARGIN
	var base_y := Zones.floor_y(story)
	var pads: Array = []

	# 1) főtorony: a padlótól a legfelső sorig, cikcakkban
	var x := rng.randf_range(left + 240.0, right - 240.0)
	_grow_tower(pads, rng, x, 1, ROWS, left, right, base_y)

	# 2) melléktorony a szakasz másik felében, alacsonyabb
	if rng.randf() < 0.8:
		var mid := (left + right) * 0.5
		var x2 := rng.randf_range(left + 130.0, mid - 60.0) if x > mid else rng.randf_range(mid + 60.0, right - 130.0)
		_grow_tower(pads, rng, x2, 1, rng.randi_range(2, 4), left, right, base_y)

	# 3) néhány ág: egy meglévő lapról kinövő újabb lap
	for i in rng.randi_range(0, 2):
		if pads.is_empty():
			break
		var from: int = rng.randi_range(0, pads.size() - 1)
		var row: int = pads[from]["row"] + 1
		if row > ROWS:
			continue
		_try_add(pads, rng, from, row, 1.0 if rng.randf() < 0.5 else -1.0, left, right, base_y)
	return pads


func _grow_tower(pads: Array, rng: RandomNumberGenerator, x: float, first_row: int, last_row: int, left: float, right: float, base_y: float) -> void:
	var dir := 1.0 if rng.randf() < 0.5 else -1.0
	var prev := -1
	for row in range(first_row, last_row + 1):
		var idx := -1
		if prev < 0:
			idx = _place(pads, rng, x, row, -1, left, right, base_y)
		else:
			idx = _try_add(pads, rng, prev, row, dir, left, right, base_y)
			if idx < 0:
				idx = _try_add(pads, rng, prev, row, -dir, left, right, base_y)
		if idx < 0:
			return
		prev = idx
		if rng.randf() < 0.65:
			dir = -dir


## Új lap egy tartó lap fölé, oldalra eltolva, de átfedésben vele.
func _try_add(pads: Array, rng: RandomNumberGenerator, support: int, row: int, dir: float, left: float, right: float, base_y: float) -> int:
	var sup: Dictionary = pads[support]
	for attempt in 4:
		var wi := rng.randi_range(0, PAD_WIDTHS_ART.size() - 1)
		var w: float = PAD_WIDTHS_ART[wi] * 2.0
		var max_shift: float = (sup["w"] + w) * 0.5 - MIN_OVERLAP
		var cx: float = sup["x"] + dir * rng.randf_range(0.3, 1.0) * max_shift
		var idx := _place(pads, rng, cx, row, support, left, right, base_y, wi)
		if idx >= 0:
			return idx
	return -1


## Lap elhelyezése, ha belefér a szakaszba és nem ér hozzá a sor más lapjaihoz.
func _place(pads: Array, rng: RandomNumberGenerator, cx: float, row: int, support: int, left: float, right: float, base_y: float, wi := -1) -> int:
	if wi < 0:
		wi = rng.randi_range(0, PAD_WIDTHS_ART.size() - 1)
	var w: float = PAD_WIDTHS_ART[wi] * 2.0
	cx = clampf(cx, left + w * 0.5, right - w * 0.5)
	cx = roundf(cx * 0.5) * 2.0
	for p in pads:
		if p["row"] == row and absf(p["x"] - cx) < (p["w"] + w) * 0.5 + MIN_GAP:
			return -1
	if support >= 0:
		var sup: Dictionary = pads[support]
		var overlap: float = minf(sup["x"] + sup["w"] * 0.5, cx + w * 0.5) - maxf(sup["x"] - sup["w"] * 0.5, cx - w * 0.5)
		if overlap < MIN_OVERLAP:
			return -1
	var y := base_y - row * ROW_H + rng.randf_range(-8.0, 8.0)
	y = roundf(y * 0.5) * 2.0
	pads.append({"x": cx, "y": y, "w": w, "wi": wi, "row": row, "support": support})
	return pads.size() - 1


## Mi van egy lap alatt az adott x-en: a legfelső alatta lévő lap indexe,
## vagy -1, ha csak a padló.
func _below(pads: Array, index: int, px: float) -> int:
	var best := -1
	for i in pads.size():
		if i == index:
			continue
		var p: Dictionary = pads[i]
		if p["row"] < pads[index]["row"] and absf(p["x"] - px) < p["w"] * 0.5 - 14.0:
			if best < 0 or p["row"] > pads[best]["row"]:
				best = i
	return best


## Egy lap oszlopai: [{x, bottom}] – csak ahol van mire támaszkodni.
func plan_posts(pads: Array, index: int, base_y: float) -> Array:
	var p: Dictionary = pads[index]
	var posts: Array = []
	for px in [p["x"] - p["w"] * 0.30, p["x"] + p["w"] * 0.30]:
		var b := _below(pads, index, px)
		if b >= 0:
			if p["row"] - pads[b]["row"] <= MAX_POST_ROWS:
				posts.append({"x": px, "bottom": pads[b]["y"]})
		elif p["row"] <= LOW_ROWS:
			posts.append({"x": px, "bottom": base_y})
	if posts.is_empty() and p["support"] >= 0:
		# egyik szokásos hely sem jó: az oszlop a tartó lappal közös rész közepére kerül
		var sup: Dictionary = pads[p["support"]]
		var a := maxf(sup["x"] - sup["w"] * 0.5, p["x"] - p["w"] * 0.5)
		var b2 := minf(sup["x"] + sup["w"] * 0.5, p["x"] + p["w"] * 0.5)
		posts.append({"x": (a + b2) * 0.5, "bottom": sup["y"]})
	return posts


# ---------------------------------------------------------------- építés

func _build_section(section: int, story: int) -> Array:
	var nodes: Array = []
	var rules: Dictionary = Zones.rules(story)
	var rng := _rng(section, story, 99)
	var base_y := Zones.floor_y(story)
	var bean := Zones.is_roof_zone(story)
	if bean:
		_build_bean(nodes, section, story, rules, rng)
	var pads: Array = [] if bean else plan_section(section, story)

	for i in pads.size():
		var p: Dictionary = pads[i]
		_add_platform(nodes, p, plan_posts(pads, i, base_y), skin(story), rng.randi_range(0, PAD_COLORS - 1), rng.randi_range(0, 2), Zones.overgrowth(story))
		var safe: bool = story == 0 and absf(p["x"]) < SPAWN_SAFE_X and p["row"] <= 2
		var roll := rng.randf()
		if not safe and p["w"] >= 260.0 and roll < float(rules["enemy_on_platform"]):
			var kind := _enemy_kind(rules, rng)
			nodes.append(_add_enemy(kind, p["x"], p["y"], p["x"] - p["w"] * 0.5 + 40.0, p["x"] + p["w"] * 0.5 - 40.0))
		elif rng.randf() < float(rules["mouse_chance"]):
			_add_pickup(nodes, "mouse", Vector2(p["x"] + rng.randf_range(-0.25, 0.25) * p["w"], p["y"]), "%d:%d:%d" % [section, story, i])
		elif rng.randf() < float(rules["treat_chance"]):
			var tx: float = p["x"] + rng.randf_range(-0.3, 0.3) * p["w"]
			_add_pickup(nodes, "treat", Vector2(tx, p["y"] - 36.0), "%d:%d:%d" % [section, story, i])
			if p["w"] >= 360.0 and rng.randf() < 0.5:
				_add_pickup(nodes, "treat", Vector2(tx + (70.0 if tx < p["x"] else -70.0), p["y"] - 36.0), "%d:%d:%db" % [section, story, i])

	# a padlón: szakaszonként két hely ellenségnek vagy jutifalinak
	for slot in 2:
		var sx := section * SECTION_W + SECTION_W * (0.25 + 0.5 * slot)
		var safe2 := story == 0 and absf(sx) < SPAWN_SAFE_X + 200.0
		var roll2 := rng.randf()
		if not safe2 and roll2 < float(rules["enemy_on_floor"]):
			var kind2 := _enemy_kind(rules, rng)
			nodes.append(_add_enemy(kind2, sx, base_y, sx - 200.0, sx + 200.0))
		elif roll2 > 0.7:
			_add_pickup(nodes, "treat", Vector2(sx + rng.randf_range(-150.0, 150.0), base_y - 32.0), "%d:%d:f%d" % [section, story, slot])

	# a háztetőn és fölötte: galambok repkednek két lapsor között
	if bean:
		var prng := _rng(section, story, 7)
		var count := prng.randi_range(0, 1) if story == Zones.ROOF_STORY else prng.randi_range(0, 2)
		for i in count:
			var row := prng.randi_range(1, ROWS - 1)
			var px := section * SECTION_W + prng.randf_range(200.0, SECTION_W - 200.0)
			var py := base_y - (row + 0.5) * ROW_H + PIGEON_DROP
			nodes.append(_add_enemy("pigeon", px, py, px - PIGEON_RANGE, px + PIGEON_RANGE))
	return nodes


func _plants(section: int, story: int) -> Array:
	return bean_plan.plants_between(section * SECTION_W, (section + 1) * SECTION_W, story)


## A paszuly egy szakasza: a hajtások szára és minden tő levelei, rajtuk
## jutifalik, egerek és ellenségek.
func _build_bean(nodes: Array, section: int, story: int, rules: Dictionary, rng: RandomNumberGenerator) -> void:
	for plant in _plants(section, story):
		if BeanPlan.is_shoot(plant):
			var floor_y := Zones.floor_y(story)
			var root := Vector2(bean_plan.plant_x(plant, floor_y), floor_y)
			var shoot := BeanShoot.new()
			shoot.plan = bean_plan
			shoot.plant = plant
			shoot.y_bottom = floor_y
			shoot.y_top = Zones.floor_y(story + 1)
			shoot.root_y = Zones.floor_y(Zones.ROOF_STORY)
			shoot.s = POST_S
			shoot.px = depth.PX
			shoot.z_index = -3
			depth.layer(POST_S).add_child(shoot)
			nodes.append(shoot)
			if story == Zones.ROOF_STORY:
				# a laborból felnőtt hajtás itt töri át a háztetőt
				nodes.append(depth.sprite(SHOOT_BASE, POST_S, root, Rect2(), Vector2(0.5, 1.0)))
			else:
				# a felhőt is áttöri: a szelete elé kerülnek a feltolt pamacsok
				var cs := FloorLayer.S_BACK + ceilf((POST_S - FloorLayer.S_BACK) / FloorLayer.STEP - 0.001) * FloorLayer.STEP
				var puff: Sprite2D = depth.sprite(CLOUD_HOLE, cs, root + Vector2(0, CLOUD_HOLE_DROP * depth.PX / cs), Rect2(), Vector2(0.5, 1.0))
				puff.z_index = 6
				nodes.append(puff)
		var leaves := bean_plan.leaves(plant, story)
		var enemy_row := -9
		var color := 0
		var shape := 0
		for i in leaves.size():
			var l: Dictionary = leaves[i]
			var leaf := BeanLeaf.new()
			leaf.depth = depth
			leaf.leaf = l
			leaf.front_s = PAD_SLICES[-1]
			if not l["pair"]:
				color = rng.randi_range(0, BeanLeaf.COLORS - 1)      # egy levélpár két fele egyforma
				shape = rng.randi_range(0, BeanLeaf.SHAPES - 1)
			leaf.color = color
			leaf.form = shape
			leaf.extra = rng.randi_range(0, BeanLeaf.EXTRAS - 1) if rng.randf() < LEAF_EXTRA_CHANCE else -1
			if l["spring"]:
				leaf.extra = -1
			depth.world.add_child(leaf)
			nodes.append(leaf)
			if l["spring"]:
				continue      # az ugratós levélen nincs se ellenség, se jutifali

			var x: float = l["x"]
			var y: float = l["y"]
			var w: float = l["w"]
			var side: int = l["side"]
			var key := "%d:%d:b%d" % [plant, story, i]
			# két egymás utáni csomón nincs ellenség, és a szár melletti rész mindig szabad
			if w >= LEAF_ENEMY_MIN_W and l["row"] > enemy_row + 1 and rng.randf() < float(rules["enemy_on_platform"]) * LEAF_ENEMY_SHARE:
				enemy_row = l["row"]
				var near: float = l["stem"] + side * LEAF_SAFE
				var far: float = x + side * (w * 0.5 - 40.0)
				nodes.append(_add_enemy(_enemy_kind(rules, rng), (near + far) * 0.5, y, minf(near, far), maxf(near, far), true))
			elif rng.randf() < float(rules["mouse_chance"]):
				_add_pickup(nodes, "mouse", Vector2(x + side * rng.randf_range(-0.1, 0.25) * w, y), key, true)
			elif rng.randf() < float(rules["treat_chance"]):
				_add_pickup(nodes, "treat", Vector2(x + side * rng.randf_range(-0.2, 0.3) * w, y - 36.0), key, true)


## grow: mennyire nőtte be a paszuly a szintet (0..1): ekkora eséllyel
## tekeredik inda egy oszlopra, és lóg le inda a lap aljáról.
func _add_platform(nodes: Array, p: Dictionary, posts: Array, sk: Dictionary, color: int, toy: int, grow := 0.0) -> void:
	var x: float = p["x"]
	var y: float = p["y"]
	var w: float = p["w"]
	var wi: int = p["wi"]
	var w_art: int = PAD_WIDTHS_ART[wi]
	var px_size: float = depth.PX

	# Ütközés: csak a játéksíkon; alulról át lehet ugrani, felülről megtart.
	var body := StaticBody2D.new()
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(w - 8.0, 20)
	shape.shape = rect
	shape.position = Vector2(0, 10)
	shape.one_way_collision = true
	shape.one_way_collision_margin = 32.0
	body.add_child(shape)
	body.position = Vector2(x, y)
	body.add_to_group("oneway")
	depth.world.add_child(body)
	nodes.append(body)

	# Oszlopok: a lap aljától a tartó lap tetejéig vagy a padlóig; tetején
	# a téma oszlopfeje, alján a talpa.
	var u: float = px_size / POST_S
	var post_body: Texture2D = sk["post_body"]
	var post_base: Texture2D = sk["post_base"]
	for post in posts:
		var top: float = y + (PAD_H_ART - 2) * px_size
		var length: float = float(post["bottom"]) - top
		if length < 12.0:
			continue
		var art_len := maxi(4, roundi(length / u) - post_base.get_height() + 1)
		var body_sp: Sprite2D = depth.sprite(post_body, POST_S, Vector2(post["x"], top), Rect2(0, 0, post_body.get_width(), art_len))
		body_sp.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		nodes.append(body_sp)
		if grow > 0.0 and _chance([roundi(post["x"]), roundi(top), 91]) < grow:
			var vine: Sprite2D = depth.sprite(VINE_WRAP, POST_S, Vector2(post["x"], top), Rect2(0, 0, VINE_WRAP.get_width(), art_len))
			vine.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
			nodes.append(vine)
		if sk["post_top"] != null:
			nodes.append(depth.sprite(sk["post_top"], POST_S, Vector2(post["x"], top)))
		nodes.append(depth.sprite(post_base, POST_S, Vector2(post["x"], float(post["bottom"])), Rect2(), Vector2(0.5, 1.0)))

	# A lap szeletei hátulról előre; a leghátsó sötétebb, a legelső a részletes homloklap.
	var row_y_px := (color * PAD_WIDTHS_ART.size() + wi) * PAD_H_ART
	var n := PAD_SLICES.size()
	for i in n:
		var s: float = PAD_SLICES[i]
		var shade := lerpf(0.78, 1.0, float(i) / (n - 1))
		if sk["pads"] == null:
			# nincs kész kép: a lap a padló villogó csempéiből áll
			var dp := DiscoPad.new()
			dp.w = w_art
			dp.tiles = maxi(1, roundi(w_art / DISCO_TILE))
			dp.row = mini(floori(i / 3.0), 1)      # a homloklap az első csempesor oldala
			dp.joint = i % 3 == 0
			dp.front = i == n - 1
			dp.back = i == 0
			dp.shade = shade
			dp.pad_seed = hash([roundi(x), roundi(y)])
			dp.style = sk["floor"]
			dp.blink = _blink
			dp.scale = depth.art_scale(s)
			dp.position = Vector2(x, y)
			dp.z_index = -2
			dp.add_to_group("disco_pad")
			depth.layer(s).add_child(dp)
			nodes.append(dp)
			continue
		var kind := 2 + (i % 2)
		if i == 0:
			kind = 1
		elif i == n - 1:
			kind = 0
		var region := Rect2(kind * PAD_CELL_W, row_y_px, w_art, PAD_H_ART)
		var sp: Sprite2D = depth.sprite(sk["pads"], s, Vector2(x, y), region)
		sp.z_index = -2
		sp.modulate = Color(shade, shade, shade)
		nodes.append(sp)

	# A paszuly indái lelógnak a lap aljáról (a játék felőli végét szabadon hagyva).
	if grow > 0.0:
		var slots := maxi(1, floori((w - 120.0) / 90.0))
		for k in slots:
			if _chance([roundi(x), roundi(y), k, 57]) >= grow * 0.75:
				continue
			var dx := x - w * 0.5 + 34.0 + k * 90.0 + _chance([roundi(x), roundi(y), k, 58]) * 30.0
			var cell := absi(hash([roundi(x), roundi(y), k, 59])) % 3
			var dr: Sprite2D = depth.sprite(VINE_DRAPE, PAD_FRONT, Vector2(roundf(dx), y + (PAD_H_ART - 2) * px_size / PAD_FRONT), Rect2(cell * VINE_DRAPE_CELL.x, 0, VINE_DRAPE_CELL.x, VINE_DRAPE_CELL.y))
			dr.z_index = -1
			nodes.append(dr)

	# Lógó játék a homloklapon.
	var toy_sp: Sprite2D = depth.sprite(sk["toys"], PAD_FRONT, Vector2(x + w * 0.5 - 22.0, y + (PAD_H_ART - 1) * px_size / PAD_FRONT), Rect2(toy * 11, 0, 11, 22))
	toy_sp.z_index = -1
	nodes.append(toy_sp)


## 0 és 1 közötti, a megadott értékektől függő (mindig ugyanaz) véletlenszám.
func _chance(key: Array) -> float:
	return float(absi(hash([seed_value] + key)) % 10000) / 10000.0


## A szint szabályai szerint: kutya (vagy a szoba saját ellensége) vagy porszívó.
func _enemy_kind(rules: Dictionary, rng: RandomNumberGenerator) -> String:
	return String(rules["dog_kind"]) if rng.randf() < float(rules["dog_share"]) else "vacuum"


## on_leaf: a paszuly levelén áll, ezért a levél elé rajzolódik.
func _add_enemy(kind: String, x: float, y: float, lx: float, rx: float, on_leaf := false) -> Node:
	var e := Enemy.new()
	e.setup(kind, lx, rx)
	e.position = Vector2(x, y)
	(depth.leaf_actors() if on_leaf else depth.world).add_child(e)
	return e


func _add_pickup(nodes: Array, kind: String, pos: Vector2, key: String, on_leaf := false) -> void:
	if _collected.has(key):
		return
	var p := Pickup.new()
	p.setup(kind, key)
	p.position = pos
	p.collected.connect(func(k: String) -> void: _collected[k] = true)
	(depth.leaf_actors() if on_leaf else depth.world).add_child(p)
	nodes.append(p)
