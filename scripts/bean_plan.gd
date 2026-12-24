## Hogyan nő a paszuly a háztetőtől fölfelé: a járható levelek terve.
##
## Itt már nincs kaparófa. A pályát maguk a növények adják, "tövenként":
## - minden vastag szár (bean_layer.gd) egy tő, és minden két szár között nő
##   egy vékony, kanyargó hajtás is; ezek végtelenül futnak fölfelé,
## - a tövön alulról fölfelé csomók ülnek, minden csomóból egy nagy levél nő,
##   többnyire felváltva jobbra és balra. Így a mászás ritmusa: a levélen a szár
##   felé sétálva ugrás, a túloldali levélen fordulás, vissza a szár felé, ugrás…
## - néhány csomóból két levél nő szemben: ezek a pihenőhelyek,
## - a levél olyan hosszú, amennyi hely a szomszéd tőig van; a szomszédos tövek
##   levelei más-más magasságban vannak, ezért oldalra is át lehet ugrani.
##
## Minden csak a (seed, tő, szint) hármastól függ, ezért visszatérve ugyanaz a
## növény fogad, és egy tő levelei a szomszédai ismerete nélkül is kiszámolhatók.
extends RefCounted

const Zones := preload("res://scripts/zones.gd")

const TRUNK_SPACING := 1500.0        # két vastag szár távolsága (világ-px)
const TRUNK_JITTER := 260.0          # ennyivel térhet el egy szár a rácstól
const SHOOT_WANDER := 90.0           # a hajtás szintenként ennyit kanyaroghat jobbra-balra
const SHOOT_WAVE := 16.0             # és közben ennyit hullámzik

const LEAF_WIDTHS := [220.0, 260.0, 300.0, 360.0, 440.0]
const STEM_OVERLAP := 30.0           # a levél töve ennyivel nyúlik túl a tő közepén
const TIP_OVERLAP := 20.0            # két szomszéd tő levele legfeljebb ennyivel ér a felezővonalon túl
const NODE_JITTER := 10.0
const TRUNK_NODES := [171.0, 341.0, 512.0, 683.0, 853.0]          # a szár csomóinak magassága a szint padlója fölött
const SHOOT_NODES := [120.0, 283.0, 446.0, 609.0, 772.0, 935.0]   # a hajtáséi: a szár csomói között
const SAME_SIDE_CHANCE := 0.2        # ekkora eséllyel nő két egymás fölötti levél ugyanarra az oldalra
const PAIR_CHANCE := 0.25            # ekkora eséllyel nő egy csomóból két levél

var seed_value := 0


func _init(s := 0) -> void:
	seed_value = s


## Az i-edik vastag szár helye.
func trunk_x(i: int) -> float:
	var h := absi(hash([seed_value, i, 8128]))
	return roundf((i + 0.5) * TRUNK_SPACING + (float(h % 2001) / 1000.0 - 1.0) * TRUNK_JITTER)


## A tövek sorszáma balról jobbra: páros = vastag szár, páratlan = hajtás.
static func is_shoot(plant: int) -> bool:
	return posmod(plant, 2) == 1


## Egy tő közepe az adott magasságban.
func plant_x(plant: int, y: float) -> float:
	var i := floori(plant / 2.0)
	if not is_shoot(plant):
		return trunk_x(i)
	var f := floori(-y / Zones.FLOOR_HEIGHT)
	var t := -y / Zones.FLOOR_HEIGHT - f
	var mid := (trunk_x(i) + trunk_x(i + 1)) * 0.5
	var x := lerpf(_wander(plant, f), _wander(plant, f + 1), smoothstep(0.0, 1.0, t))
	return mid + x * SHOOT_WANDER + sin(t * TAU * 2.0) * SHOOT_WAVE


func _wander(plant: int, story: int) -> float:
	return float(absi(hash([seed_value, plant, story, 613])) % 2001) / 1000.0 - 1.0


## Azok a tövek, amelyek a szint padlóján a [left, right) sávban állnak.
func plants_between(left: float, right: float, story: int) -> Array:
	var y := Zones.floor_y(story)
	var out: Array = []
	var p0 := 2 * (floori(left / TRUNK_SPACING) - 1)
	var p1 := 2 * (floori(right / TRUNK_SPACING) + 1)
	for plant in range(p0, p1 + 1):
		var x := plant_x(plant, y)
		if x >= left and x < right:
			out.append(plant)
	return out


## Egy tő levelei egy szinten, alulról fölfelé. Egy levél: x (a közepe), y (a
## járószint), w, wi (a szélesség sorszáma), row, side (1 = jobbra, -1 = balra
## nő), stem (a tő helye ebben a magasságban), pair (egy pár második levele-e).
func leaves(plant: int, story: int) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([seed_value, plant, story, 4242])
	var base_y := Zones.floor_y(story)
	var nodes: Array = SHOOT_NODES if is_shoot(plant) else TRUNK_NODES
	var side := 1 if rng.randf() < 0.5 else -1
	var out: Array = []
	for row in nodes.size():
		var y := roundf((base_y - nodes[row] + rng.randf_range(-NODE_JITTER, NODE_JITTER)) * 0.5) * 2.0
		out.append(_leaf(rng, plant, y, row, side, false))
		if rng.randf() < PAIR_CHANCE:
			out.append(_leaf(rng, plant, y, row, -side, true))
		if rng.randf() >= SAME_SIDE_CHANCE:
			side = -side
	return out


func _leaf(rng: RandomNumberGenerator, plant: int, y: float, row: int, side: int, pair: bool) -> Dictionary:
	var stem := roundf(plant_x(plant, y) * 0.5) * 2.0
	var room := absf(plant_x(plant + side, y) - stem) * 0.5 + TIP_OVERLAP + STEM_OVERLAP
	var longest := 0
	for i in LEAF_WIDTHS.size():
		if LEAF_WIDTHS[i] <= room:
			longest = i
	var wi := rng.randi_range(0, mini(longest, 1) if pair else longest)
	var w: float = LEAF_WIDTHS[wi]
	return {"x": stem + side * (w * 0.5 - STEM_OVERLAP), "y": y, "w": w, "wi": wi, "row": row, "side": side, "stem": stem, "pair": pair}
