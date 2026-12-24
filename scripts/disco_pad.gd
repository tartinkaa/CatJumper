## A diszkó kaparófalapjának egy mélységi szelete: ugyanolyan villogó, színes
## táncparkett, mint a szint padlója (lásd floor_slice.gd), csak lap méretben.
##
## A lapot a level_generator.gd rakja össze ilyen szeletekből a kész képek
## helyett. Rajzpixelben rajzolunk (a csomópont méretaránya a réteg szerinti
## PX / s), a (0, 0) a lap felső élének közepe.
extends Node2D

const H := 12.0                      # a lap vastagsága (rajzpixel)

var w := 110.0                       # a lap szélessége (rajzpixel)
var tiles := 4                       # ennyi csempe fér el a lapon egymás mellett
var row := 0                         # a csempesor sorszáma a lap mélységében
var joint := false                   # ebben a szeletben kezdődik új csempesor
var front := false                   # a homloklap (a legközelebbi szelet)
var back := false                    # a leghátsó szelet (körvonallal)
var shade := 1.0
var pad_seed := 0                    # laponként más színminta
var style: Dictionary = {}           # a szint padlóstílusa (Zones … "floor")
var blink := 0


func set_blink(b: int) -> void:
	if b != blink:
		blink = b
		queue_redraw()


func _tone(tones: Array, t: int, r: int) -> Color:
	return tones[absi(hash([pad_seed, t, r, blink])) % tones.size()]


func _draw() -> void:
	var tones: Array = style["tones"]
	var seam: Color = style["seam"]
	var face: Color = style["face"]
	var sh := Color(shade, shade, shade)
	var x0 := -w * 0.5
	var tw := w / tiles
	var half := H * 0.5

	if front:
		# homloklap: felül a padló világos éle, alatta a világító csempék
		# oldala (az első csempesor színeivel), legalul a lap sötét alja
		draw_rect(Rect2(x0, 0, w, H), face.darkened(0.35))
		for t in tiles:
			var xa := roundf(x0 + t * tw)
			var xb := roundf(x0 + (t + 1) * tw)
			var tone := _tone(tones, t, row)
			draw_rect(Rect2(xa + 1, 2, xb - xa - 1, H - 4), tone)
			draw_rect(Rect2(xa + 1, 2, xb - xa - 1, 1), tone.lightened(0.35))
			draw_rect(Rect2(xa + 1, H - 4, xb - xa - 1, 2), tone.darkened(0.25))
		draw_rect(Rect2(x0, 0, w, 2), style["edge"])
		draw_rect(Rect2(x0, 0, 1, H), face.darkened(0.35))
		draw_rect(Rect2(x0 + w - 1, 0, 1, H), face.darkened(0.35))
		return

	# felső fél: a villogó csempék felülről; alsó fél: ugyanazok alulról,
	# halványabban (átvilágít rajtuk a fény)
	for t in tiles:
		var xa := roundf(x0 + t * tw)
		var xb := roundf(x0 + (t + 1) * tw)
		var tone: Color = _tone(tones, t, row) * sh
		tone.a = 1.0
		draw_rect(Rect2(xa, 0, xb - xa, half), tone)
		draw_rect(Rect2(xa + 3, 2, xb - xa - 6, 1), tone.lightened(0.35))
		draw_rect(Rect2(xa, half, xb - xa, half), tone.darkened(0.55))
		if joint:
			draw_rect(Rect2(xa, 0, xb - xa, 1), seam * sh)
			draw_rect(Rect2(xa, H - 1, xb - xa, 1), seam * sh)
		draw_rect(Rect2(xa, 0, 1, H), seam * sh)
	if back:
		var line := seam.darkened(0.3)
		draw_rect(Rect2(x0, 0, w, 1), line)
		draw_rect(Rect2(x0, H - 1, w, 1), line)
		draw_rect(Rect2(x0, 0, 1, H), line)
		draw_rect(Rect2(x0 + w - 1, 0, 1, H), line)
