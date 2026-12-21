## A háztető díszlete (a 10. emelet fölött, lásd zones.gd ROOF_STORY):
## hátul a szomszéd házak teteje, előtte téglamellvéd, a tetőn pedig kémények,
## antennák, víztartály, ruhaszárító és más tárgyak (tools/art/roof.py).
##
## A tárgyak a fal mélysége (0.75) és a játéksík között állnak, így Cini és a
## kaparófák mindig előttük látszanak. A szomszéd házak a mellvéd mögött
## vannak; a kamerával lassabban mozdulnak, és ahogy Cini feljebb mászik,
## lesüllyednek a tető széle mögé, ettől távolinak látszanak.
extends Node

const Zones := preload("res://scripts/zones.gd")
const PARAPET := preload("res://assets/roof/parapet.png")
const ROOFTOPS := preload("res://assets/roof/rooftops.png")
const SMOKE := preload("res://assets/roof/smoke.png")

const S := 0.75                      # a mellvéd és a háttér mélysége (mint a szobák fala)
const OBJECT_DEPTHS := [0.78, 0.84, 0.90]
const SLOT_W := 620.0                # egy tárgyhely szélessége (világ-px); helyenként legfeljebb egy tárgy
const KEEP_RANGE := 2200.0           # ennél messzebbről (függőlegesen) a tető díszlete nem létezik
const TOPS_PARALLAX := 0.45          # a szomszéd házak ennyire "ragadnak" a kamerához (0 = a tetővel mozog)
const TOPS_SINK := 0.3               # ennyivel süllyednek, ahogy a kamera a tető fölé emelkedik
const SMOKE_FRAME_TIME := 0.32
## A tárgyak árnyéka a tetőn (az árnyékkép SHADOW_PAD képponttal nagyobb a tárgynál).
const SHADOW_PAD := 16.0
const SHADOW_COLOR := Color(0.22, 0.09, 0.07, 0.55)

## A tetőn álló tárgyak: obj<i>.png. "smoke": a füst helye a kép tetejéhez
## képest (rajzpixel), ha a tárgy füstöl.
const OBJECTS := [
	{"name": "kémény", "smoke": Vector2(0, 6)},
	{"name": "antenna"},
	{"name": "víztartály"},
	{"name": "parabola"},
	{"name": "ruhaszárító"},
	{"name": "lépcsőház"},
	{"name": "szellőző"},
	{"name": "galambdúc"},
	{"name": "tetőablak"},
	{"name": "virágláda"},
]

var depth: Node
var seed_value := 0
var _u := 1.0                        # egy rajzpixel a 0.75-ös réteg egységeiben
var _roof_y := 0.0
var _tops: Sprite2D
var _tops_tile_w := 1.0
var _parapet: Sprite2D
var _parapet_tile_w := 1.0
var _slots := {}                     # tárgyhely sorszáma -> Array[Node]
var _smokes: Array = []
var _textures := {}
var _time := 0.0


func build() -> void:
	_u = depth.PX / S
	_roof_y = Zones.floor_y(Zones.ROOF_STORY)

	var tiles := 8
	var ts := ROOFTOPS.get_size()
	_tops_tile_w = ts.x * _u
	_tops = depth.sprite(ROOFTOPS, S, Vector2(0, _roof_y), Rect2(0, 0, ts.x * tiles, ts.y), Vector2(0.0, 1.0))
	_tops.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_tops.z_index = -10              # a szobák fala és a mellvéd mögött

	var ps := PARAPET.get_size()
	_parapet_tile_w = ps.x * _u
	_parapet = depth.sprite(PARAPET, S, Vector2(0, _roof_y), Rect2(0, 0, ps.x * 24, ps.y), Vector2(0.0, 1.0))
	_parapet.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_parapet.z_index = 3
	_tops.visible = false
	_parapet.visible = false


func _tex(i: int) -> Texture2D:
	if not _textures.has(i):
		_textures[i] = load("res://assets/roof/obj%d.png" % i)
	return _textures[i]


func _sh_tex(i: int) -> Texture2D:
	var key := "sh%d" % i
	if not _textures.has(key):
		_textures[key] = load("res://assets/roof/obj%d_sh.png" % i)
	return _textures[key]


func _process(delta: float) -> void:
	_time += delta
	var frame := int(_time / SMOKE_FRAME_TIME)
	for sm in _smokes:
		if is_instance_valid(sm):
			sm.frame = (frame + sm.get_meta("offset")) % sm.hframes


func update_around(center: Vector2, view: Vector2) -> void:
	var near := absf(center.y - _roof_y) < KEEP_RANGE
	_tops.visible = near
	_parapet.visible = near
	if not near:
		for k in _slots.keys():
			_free_slot(k)
		return

	# mellvéd: a kamerával együtt lépked (csempénként), így végtelen
	var half_w := view.x * 0.5 / S
	_parapet.position.x = (floorf((center.x - half_w) / _parapet_tile_w) - 2.0) * _parapet_tile_w

	# szomszéd házak: vízszintesen lassabban mozdulnak, függőlegesen lesüllyednek
	var shift := center.x * TOPS_PARALLAX
	var local := center.x - shift
	_tops.position.x = shift + (floorf((local - half_w) / _tops_tile_w) - 1.0) * _tops_tile_w
	var above := maxf(0.0, _roof_y - center.y)
	_tops.position.y = _roof_y + minf(above * TOPS_SINK, ROOFTOPS.get_height() * _u)

	# tárgyak
	var reach := view.x * 0.5 / OBJECT_DEPTHS[0] + SLOT_W
	var s0 := floori((center.x - reach) / SLOT_W)
	var s1 := floori((center.x + reach) / SLOT_W)
	for i in range(s0, s1 + 1):
		if not _slots.has(i):
			_slots[i] = _make_slot(i)
	for k in _slots.keys():
		if k < s0 - 1 or k > s1 + 1:
			_free_slot(k)


func _free_slot(k: int) -> void:
	for n in _slots[k]:
		if is_instance_valid(n):
			n.queue_free()
	_slots.erase(k)
	_smokes = _smokes.filter(func(sm: Variant) -> bool: return is_instance_valid(sm) and not sm.is_queued_for_deletion())


## Egy tárgyhely: a tárgyak sorban váltakoznak (ugyanaz a tárgy csak minden
## tizedik helyen ismétlődik), némelyik hely üres marad.
func _make_slot(i: int) -> Array:
	var nodes: Array = []
	var h := absi(hash([seed_value, i, 4711]))
	if h % 5 == 0:
		return nodes
	var kind := posmod(i * 3 + seed_value, OBJECTS.size())
	var tex := _tex(kind)
	var s: float = OBJECT_DEPTHS[h / 5 % OBJECT_DEPTHS.size()]
	var u: float = depth.PX / s
	var room := maxf(0.0, (SLOT_W - tex.get_width() * u) * 0.5 - 20.0)
	var x := (i + 0.5) * SLOT_W + (float(h / 64 % 201) / 100.0 - 1.0) * room
	var pos := Vector2(roundf(x), _roof_y)
	# árnyék a tetőn: a tárgy körvonala a padlóra vetítve, jobbra-hátra dőlve,
	# a talpnál éles, a csúcs felé lágyuló széllel (tools/art/shadows.py)
	var sh: Sprite2D = depth.sprite(_sh_tex(kind), s, pos, Rect2(), Vector2.ZERO)
	sh.offset = -(Vector2(SHADOW_PAD, SHADOW_PAD) + (tex.get_size() * Vector2(0.5, 1.0)).round())
	sh.modulate = SHADOW_COLOR
	sh.z_index = 1
	nodes.append(sh)
	var sp: Sprite2D = depth.sprite(tex, s, pos, Rect2(), Vector2(0.5, 1.0))
	sp.z_index = 2
	nodes.append(sp)
	var info: Dictionary = OBJECTS[kind]
	if info.has("smoke"):
		var off: Vector2 = info["smoke"]
		var fw := SMOKE.get_width() / 3.0
		var sm: Sprite2D = depth.sprite(SMOKE, s, pos + Vector2(off.x * u, -(tex.get_height() - off.y) * u), Rect2(), Vector2(0.5, 1.0))
		sm.hframes = 3
		sm.offset = Vector2(-roundf(fw * 0.5), -SMOKE.get_height())
		sm.scale *= 2.0
		sm.z_index = 2
		sm.set_meta("offset", h % 3)
		nodes.append(sm)
		_smokes.append(sm)
	return nodes
