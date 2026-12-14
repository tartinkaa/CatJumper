## Pszeudo-3D mélységi rétegek.
##
## A Godot 2D-s trükkje: minden mélységhez egy CanvasLayer tartozik, amely
## követi a kamerát ("follow viewport"), de saját méretaránnyal. Az 1.0-nál
## kisebb arányú rétegek távolabbinak, a nagyobbak közelebbinek látszanak;
## a képernyő közepe az enyészpont. Ugyanaz a világkoordináta minden rétegben
## ugyanazt az (x, y) helyet jelenti, csak más mélységben.
##
## A sprite-okat a réteg arányával visszaosztjuk, így a képernyőn minden
## rajzpixel egyforma méretű marad (éles pixelgrafika minden mélységben).
extends Node

const PX := 2.0            # egy rajzpixel ennyi képernyőpixel (720 széles alapnál)

var world: Node2D          # az 1.0 mélységű játéksík (a gyökér-vászon)
var _layers := {}


func layer(s: float) -> Node:
	var key := roundi(s * 1000.0)
	if key == 1000:
		return world
	if not _layers.has(key):
		var cl := CanvasLayer.new()
		cl.layer = key - 1000
		cl.follow_viewport_enabled = true
		cl.follow_viewport_scale = key / 1000.0
		add_child(cl)
		_layers[key] = cl
	return _layers[key]


static func art_scale(s: float) -> Vector2:
	return Vector2.ONE * (PX / s)


## Sprite elhelyezése egy mélységi rétegen. Az anchor a kép azon pontja
## (0..1), amely a megadott pozícióra kerül.
func sprite(tex: Texture2D, s: float, pos: Vector2, region := Rect2(), anchor := Vector2(0.5, 0.0)) -> Sprite2D:
	var sp := Sprite2D.new()
	sp.texture = tex
	var size := tex.get_size()
	if region.size != Vector2.ZERO:
		sp.region_enabled = true
		sp.region_rect = region
		size = region.size
	sp.centered = false
	sp.offset = -(size * anchor).round()
	sp.scale = art_scale(s)
	sp.position = pos
	layer(s).add_child(sp)
	return sp
