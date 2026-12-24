## Egy emelet padlójának egy mélységi szelete.
## A födém felső fele a padló mintája (felülről látszik), az alsó fele az
## alatta lévő szoba mennyezete (alulról látszik). A legelső szelet a
## födém homloklapja. A burkolat illesztései minden szeletben ugyanazon a
## világ-x-en vannak, ezért az enyészpont felé futnak össze.
extends Node2D

const THICKNESS := 36.0              # a födém vastagsága (világ-px)
const CLOUD := preload("res://assets/roof/cloud_floor.png")
const CLOUD_SURFACE := 8.0           # a felhőkép ennyiedik sora a járószint (rajzpixel)
const CLOUD_FRONT_SURFACE := 3.0     # a szereplők előtti szeleteken; így csak a talpuk süpped a felhőbe
## Moha és levelek színei a benőtt padlókon (a stílus "moss" értéke adja a sűrűséget).
const MOSS_TONES := [Color("3f5a2a"), Color("587a36"), Color("779a48"), Color("4db55c"), Color("2f8f47")]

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
	var moss: float = style.get("moss", 0.0)
	var cells := maxi(4, int(size / u))          # egy burkolatelem szélessége rajzpixelben
	var x0 := _k0 * size
	var wdt := (_k1 - _k0 + 1) * size
	var half := THICKNESS * 0.5

	if kind == "cloud":
		# felhőszint: minden szelet ugyanaz a gomolygó sáv, szeletenként eltolva;
		# a hátsók kékesebbek, így a felhőnek mélysége van
		texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		var cw := float(CLOUD.get_width())
		var ch := float(CLOUD.get_height())
		var shift := float((index * 37) % int(cw))
		var n := ceilf(wdt / (cw * u)) + 1.0
		var tint := Color(0.78, 0.87, 0.97).lerp(Color.WHITE, clampf((shade - 0.72) / 0.28, 0.0, 1.0))
		var surface := CLOUD_SURFACE if s < 1.0 else CLOUD_FRONT_SURFACE
		draw_texture_rect_region(CLOUD, Rect2(x0, -surface * u, n * cw * u, ch * u), Rect2(shift, 0, n * cw, ch), tint)
		return

	if front:
		# homloklap: világos él, alatta a födém oldala
		var face: Color = style["face"]
		draw_rect(Rect2(x0, 0, wdt, THICKNESS), face)
		draw_rect(Rect2(x0, 0, wdt, 2 * u), style["edge"])
		draw_rect(Rect2(x0, 2 * u, wdt, 2 * u), face.lightened(0.18))
		draw_rect(Rect2(x0, THICKNESS - 2 * u, wdt, 2 * u), face.darkened(0.35))
		for k in range(_k0, _k1 + 1):
			draw_rect(Rect2(k * size, 4 * u, u, THICKNESS - 6 * u), face.darkened(0.18))
		if moss > 0.0:
			# a födém élére kiülő moha és a homloklapon lelógó indák
			for k in range(_k0, _k1 + 1):
				for j in 3:
					var mh := absi(hash([k, j, 311]))
					if float(mh % 1000) / 1000.0 >= moss:
						continue
					var mx := k * size + (mh / 1000 % cells) * u
					var mc: Color = MOSS_TONES[mh / 7 % MOSS_TONES.size()]
					draw_rect(Rect2(mx, 0, (3 + mh / 13 % 6) * u, 2 * u), mc)
					if mh / 3 % 3 == 0:
						var ln := (3 + mh / 29 % 8) * u
						draw_rect(Rect2(mx + u, 2 * u, u, ln), mc.darkened(0.15))
						draw_rect(Rect2(mx, 2 * u + ln, 3 * u, 2 * u), mc.lightened(0.1))
		if ground:
			draw_rect(Rect2(x0, THICKNESS, wdt, 900.0), Color("2a1a14"))
		return

	# felső fél: a padló burkolata
	for k in range(_k0, _k1 + 1):
		var x := k * size
		var tone: Color
		var joint := false
		if kind == "roof":
			# tetőcserép: soronként fél cseréppel eltolva, alul árnyékos éllel
			var stagger := size * 0.5 if index % 2 == 1 else 0.0
			var rt: Color = tones[absi(hash([k, index, 5])) % tones.size()] * sh
			rt.a = 1.0
			draw_rect(Rect2(x + stagger, 0, size, half), rt)
			draw_rect(Rect2(x + stagger, 0, size, u), rt.lightened(0.22))
			draw_rect(Rect2(x + stagger, half - 2 * u, size, 2 * u), seam * sh)
			draw_rect(Rect2(x + stagger, 0, u, half), seam * sh)
			draw_rect(Rect2(x + stagger + u, u, u, half - 3 * u), rt.lightened(0.10))
			if absi(hash([k, index, 9])) % 11 == 0:
				draw_rect(Rect2(x + stagger + 6 * u, 2 * u, 4 * u, 2 * u), Color("5f8a4a") * sh)
			continue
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
		if moss > 0.0:
			# mohafoltok és lehullott levelek a burkolaton
			var mh := absi(hash([k, index, 77]))
			if float(mh % 1000) / 1000.0 < moss:
				var mc: Color = MOSS_TONES[mh / 7 % MOSS_TONES.size()] * sh
				mc.a = 1.0
				var mx := x + (mh / 1000 % maxi(1, cells - 8)) * u
				draw_rect(Rect2(mx, (1 + mh / 11 % 3) * u, (3 + mh / 13 % 6) * u, 2 * u), mc)
				draw_rect(Rect2(mx + u, (1 + mh / 11 % 3) * u, 2 * u, u), mc.lightened(0.18))

	# alsó fél: az alsó szoba mennyezete
	if not ground:
		var c := ceiling * sh
		c.a = 1.0
		draw_rect(Rect2(x0, half, wdt, half), c)
