## Egy emelet padlójának egy mélységi szelete.
## A födém felső fele a padló mintája (felülről látszik), az alsó fele az
## alatta lévő szoba mennyezete (alulról látszik). A legelső szelet (1.0) a
## födém homloklapja. A burkolat illesztései minden szeletben ugyanazon a
## világ-x-en vannak, ezért az enyészpont felé futnak össze.
extends Node2D

const THICKNESS := 36.0              # a födém vastagsága (világ-px)

var s := 1.0
var index := 0
var front := false
var ground := false                  # a földszint alatt nincs mennyezet, csak alapzat
var shade := 1.0
var style: Dictionary = {}
var ceiling := Color("d8cdb6")
var blink := 0                       # a diszkópadló villogási fázisa
var _k0 := 1
var _k1 := 0


func set_view(cam_x: float, half_w: float) -> void:
	var size: float = style["size"]
	var k0 := floori((cam_x - half_w / s) / size) - 1
	var k1 := floori((cam_x + half_w / s) / size) + 1
	if k0 < _k0 or k1 > _k1:
		_k0 = k0 - 6
		_k1 = k1 + 6
		queue_redraw()


func set_blink(b: int) -> void:
	if b != blink:
		blink = b
		queue_redraw()


func _draw() -> void:
	var u := 2.0 / s                 # egy rajzpixel ebben a rétegben
	var size: float = style["size"]
	var tones: Array = style["tones"]
	var seam: Color = style["seam"]
	var kind: String = style["style"]
	var sh := Color(shade, shade, shade)
	var x0 := _k0 * size
	var wdt := (_k1 - _k0 + 1) * size
	var half := THICKNESS * 0.5

	if front:
		# homloklap: világos él, alatta a födém oldala
		var face: Color = style["face"]
		draw_rect(Rect2(x0, 0, wdt, THICKNESS), face)
		draw_rect(Rect2(x0, 0, wdt, 2 * u), style["edge"])
		draw_rect(Rect2(x0, 2 * u, wdt, 2 * u), face.lightened(0.18))
		draw_rect(Rect2(x0, THICKNESS - 2 * u, wdt, 2 * u), face.darkened(0.35))
		for k in range(_k0, _k1 + 1):
			draw_rect(Rect2(k * size, 4 * u, u, THICKNESS - 6 * u), face.darkened(0.18))
		if ground:
			draw_rect(Rect2(x0, THICKNESS, wdt, 900.0), Color("2a1a14"))
		return

	# felső fél: a padló burkolata
	for k in range(_k0, _k1 + 1):
		var x := k * size
		var tone: Color
		var joint := false
		if kind == "planks":
			var off := absi(hash(k * 7919)) % 6
			var seg := floori(float(index + off) / 6.0)
			tone = tones[absi(hash([k, seg])) % tones.size()]
			joint = floori(float(index - 1 + off) / 6.0) != seg
		else:
			# négyzetes csempék: két szeletenként új sor
			var row := floori(index / 2.0)
			joint = index % 2 == 0
			if kind == "disco":
				tone = tones[absi(hash([k, row, blink])) % tones.size()]
			else:
				tone = tones[posmod(k + row, tones.size())]
		tone = tone * sh
		tone.a = 1.0
		draw_rect(Rect2(x, 0, size, half), tone)
		if kind == "planks":
			var hsh := absi(hash([k, index]))
			if hsh % 3 == 0:
				draw_rect(Rect2(x + (10 + hsh % 20) * u, 2 * u, 9 * u, u), tone.darkened(0.15))
			if hsh % 5 == 1:
				draw_rect(Rect2(x + (4 + hsh % 30) * u, 4 * u, 5 * u, u), tone.lightened(0.12))
		elif kind == "disco":
			draw_rect(Rect2(x + 3 * u, 2 * u, size - 6 * u, u), tone.lightened(0.35))
		if joint:
			draw_rect(Rect2(x, 0, size, u), seam * sh)
		draw_rect(Rect2(x, 0, u, half), seam * sh)
		if kind == "planks":
			draw_rect(Rect2(x + u, 0, u, half), tone.lightened(0.10))

	# alsó fél: az alsó szoba mennyezete
	if not ground:
		var c := ceiling * sh
		c.a = 1.0
		draw_rect(Rect2(x0, half, wdt, half), c)
