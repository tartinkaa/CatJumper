## A paszuly egyik vékony, kanyargó hajtásának egy szintnyi darabja.
## A hajtás vonalát a bean_plan.gd plant_x() adja, a darabok ezért a szintek
## határán pontosan összeérnek. A szár képe rajzpixel-soronként tolódik oldalra.
extends Node2D

const TEX := preload("res://assets/bean/shoot.png")
const Zones := preload("res://scripts/zones.gd")

var plan: RefCounted                 # bean_plan.gd
var plant := 1
var story := 0
var s := 0.961                       # mélység (mint a kaparófák oszlopai): a levelek között, a vastag szár előtt
var px := 2.0                        # egy rajzpixel mérete a képernyőn


func _ready() -> void:
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED


func _draw() -> void:
	var u := px / s
	var tw := float(TEX.get_width())
	var th := float(TEX.get_height())
	# a sorokat a hajtás aljától (a háztetőtől) számoljuk, így a minta folyamatos
	var root := Zones.floor_y(Zones.ROOF_STORY)
	var r0 := ceili((root - Zones.floor_y(story)) / u)
	var r1 := ceili((root - Zones.floor_y(story + 1)) / u)
	var run := r0
	var shift := _shift(root - (r0 + 0.5) * u, u)
	for r in range(r0 + 1, r1 + 1):
		var next := _shift(root - (r + 0.5) * u, u) if r < r1 else shift + 1
		if next == shift:
			continue
		# az azonos eltolású sorok egyetlen darabként rajzolódnak ki
		var rows := r - run
		var v := th - fposmod(float(r), th)
		draw_texture_rect_region(TEX, Rect2((shift - tw * 0.5) * u, root - r * u, tw * u, rows * u), Rect2(0, v, tw, rows))
		run = r
		shift = next


func _shift(y: float, u: float) -> int:
	return roundi(plan.plant_x(plant, y) / u)
