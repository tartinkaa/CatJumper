## A padló egy mélységi szelete: parketta-deszkák felülnézetben.
## A deszkák illesztései minden szeletben ugyanazon a világ-x-en vannak, ezért
## a rétegek eltérő aránya miatt az enyészpont felé futnak össze.
extends Node2D

const PLANK := 96.0
const SEG := 6                       # ennyi szeletenként van deszkavég
const TONES := [Color("b9814a"), Color("c48d55"), Color("ad7440"), Color("cf9a62")]
const SEAM := Color("7a4f2a")
const GRAIN := Color("9c6a3a")
const FACE := Color("3d2616")
const FACE_EDGE := Color("e0b077")

var s := 1.0
var index := 0
var last := false
var shade := 1.0
var _k0 := 1
var _k1 := 0


func set_view(cam_x: float, half_w: float) -> void:
	var k0 := floori((cam_x - half_w / s) / PLANK) - 1
	var k1 := floori((cam_x + half_w / s) / PLANK) + 1
	if k0 < _k0 or k1 > _k1:
		_k0 = k0 - 6
		_k1 = k1 + 6
		queue_redraw()


func _draw() -> void:
	var u := 2.0 / s                 # egy rajzpixel ebben a rétegben
	var h := 14.0 * u
	var sh := Color(shade, shade, shade)
	for k in range(_k0, _k1 + 1):
		var x := k * PLANK
		var off := absi(hash(k * 7919)) % SEG
		var seg := floori(float(index + off) / SEG)
		var tone: Color = TONES[absi(hash([k, seg])) % TONES.size()] * sh
		tone.a = 1.0
		draw_rect(Rect2(x, 0, PLANK, h), tone)
		var hsh := absi(hash([k, index]))
		if hsh % 3 == 0:
			draw_rect(Rect2(x + (10 + hsh % 20) * u, 2 * u, 9 * u, u), GRAIN * sh)
		if hsh % 5 == 1:
			draw_rect(Rect2(x + (4 + hsh % 30) * u, 4 * u, 5 * u, u), tone.lightened(0.12))
		if floori(float(index - 1 + off) / SEG) != seg:
			draw_rect(Rect2(x, 0, PLANK, u), SEAM * sh)
		draw_rect(Rect2(x, 0, u, h), SEAM * sh)
		draw_rect(Rect2(x + u, 0, u, h), tone.lightened(0.10))
	if last:
		var x0 := _k0 * PLANK
		var wdt := (_k1 - _k0 + 1) * PLANK
		draw_rect(Rect2(x0, 6 * u, wdt, 2 * u), FACE_EDGE)
		draw_rect(Rect2(x0, 8 * u, wdt, 900.0), FACE)
		draw_rect(Rect2(x0, 8 * u, wdt, 2 * u), Color("5a3a20"))
