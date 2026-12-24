## A paszuly egyik vékony, kanyargó hajtásának egy darabja (egy szintnyi).
## A hajtás vonalát a bean_plan.gd plant_x() adja, a darabok ezért a szintek
## határán pontosan összeérnek. A szár képe rajzpixel-soronként tolódik oldalra.
## A hajtás a laborból indul (bean_layer.gd rajzolja a háztetőig, a vastag
## szárak mélységében), a háztetőtől fölfelé a level_generator.gd rajzolja a
## járható levelek között.
extends Node2D

const TEX := preload("res://assets/bean/shoot.png")

var plan: RefCounted                 # bean_plan.gd
var plant := 1
var y_bottom := 0.0                  # a darab alja és teteje (világ-y)
var y_top := -1024.0
var root_y := 0.0                    # innen számolódik a fonat mintája, hogy a darabok összeilljenek
var s := 0.961                       # mélység
var px := 2.0                        # egy rajzpixel mérete a képernyőn


func _ready() -> void:
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED


func _draw() -> void:
	var u := px / s
	var tw := float(TEX.get_width())
	var th := float(TEX.get_height())
	var r0 := ceili((root_y - y_bottom) / u)
	var r1 := ceili((root_y - y_top) / u)
	var run := r0
	var shift := _shift(root_y - (r0 + 0.5) * u, u)
	for r in range(r0 + 1, r1 + 1):
		var next := _shift(root_y - (r + 0.5) * u, u) if r < r1 else shift + 1
		if next == shift:
			continue
		# az azonos eltolású sorok egyetlen darabként rajzolódnak ki
		var rows := r - run
		var v := th - fposmod(float(r), th)
		draw_texture_rect_region(TEX, Rect2((shift - tw * 0.5) * u, root_y - r * u, tw * u, rows * u), Rect2(0, v, tw, rows))
		run = r
		shift = next


func _shift(y: float, u: float) -> int:
	return roundi(plan.plant_x(plant, y) / u)
