## Háttér: panelházi lakás belseje (tapéta, ablakok, képek, födémek, padló).
## Világkoordinátában rajzol, mindig csak a kamera által látott részt.
extends Node2D

const Zones := preload("res://scripts/zones.gd")
const DU := preload("res://scripts/draw_util.gd")

var camera: Camera2D
var view_size := Vector2(720, 1280)


func _ready() -> void:
	z_index = -10


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	if camera == null:
		return
	var c := camera.get_screen_center_position()
	var half := view_size * 0.5 + Vector2(40, 40)
	var left := c.x - half.x
	var right := c.x + half.x
	var top := c.y - half.y
	var bottom := c.y + half.y
	var font := ThemeDB.fallback_font
	var fh := Zones.FLOOR_HEIGHT

	var f0 := maxi(0, floori(-bottom / fh))
	var f1 := floori(-top / fh)
	for f in range(f0, f1 + 1):
		var zone: Dictionary = Zones.for_floor(f)
		var base := -f * fh            # az emelet padlója
		var ceil_y := base - fh
		var y_top := maxf(ceil_y, top)
		var y_bot := minf(base, bottom)
		draw_rect(Rect2(left, y_top, right - left, y_bot - y_top), zone["wall"])
		# tapétacsíkok
		var sx := floorf(left / 60.0) * 60.0
		while sx < right:
			if int(sx / 60.0) % 2 == 0:
				draw_rect(Rect2(sx, y_top, 30, y_bot - y_top), zone["wall_stripe"])
			sx += 60.0
		# lábléc
		draw_rect(Rect2(left, base - 26, right - left, 26), Color("b08a5a"))
		# ablakok és képek, 480 px-enként
		var i0 := floori(left / 480.0) - 1
		var i1 := floori(right / 480.0) + 1
		for i in range(i0, i1 + 1):
			var h := absi(hash([f, i]))
			var wx := i * 480.0 + 90.0 + float(h % 120)
			var wy := base - fh * 0.62
			_window(Rect2(wx, wy, 170, 230))
			if h % 3 == 0:
				_picture(Vector2(wx + 300, base - fh * 0.45), h)
			if h % 4 == 1:
				_radiator(Vector2(wx + 10, base - 120))
		# födém az emelet tetején + emeletszám-tábla az emelet alján
		draw_rect(Rect2(left, ceil_y - 14, right - left, 28), zone["slab"])
		draw_rect(Rect2(left, ceil_y + 10, right - left, 4), Color(0, 0, 0, 0.15))
		var label := "Földszint" if f == 0 else "%d. emelet" % f
		var lx := floorf(c.x / 720.0) * 720.0 + 40.0
		for k in 3:
			var px := lx + (k - 1) * 720.0
			DU.rounded_rect_outlined(self, Rect2(px, base - 90, 150, 40), 6, Color("2f5d8a"), 2)
			draw_string(font, Vector2(px + 10, base - 62), label, HORIZONTAL_ALIGNMENT_LEFT, 130, 22, Color.WHITE)

	# padló (földszint alatt)
	if bottom > 0.0:
		draw_rect(Rect2(left, 0, right - left, bottom), Color("9c6b3c"))
		var px2 := floorf(left / 90.0) * 90.0
		while px2 < right:
			draw_line(Vector2(px2, 0), Vector2(px2, bottom), Color("85582e"), 3.0)
			px2 += 90.0
		draw_line(Vector2(left, 2), Vector2(right, 2), DU.OUTLINE, 4.0)


func _window(r: Rect2) -> void:
	draw_rect(r.grow(10), Color("f7f3ea"))
	draw_rect(r.grow(10), DU.OUTLINE, false, 3.0)
	draw_rect(r, Color("8fd3f4"))
	DU.ellipse(self, r.position + Vector2(55, 60), Vector2(30, 14), Color(1, 1, 1, 0.9))
	DU.ellipse(self, r.position + Vector2(80, 52), Vector2(22, 14), Color(1, 1, 1, 0.9))
	draw_line(r.position + Vector2(r.size.x * 0.5, 0), r.position + Vector2(r.size.x * 0.5, r.size.y), Color("f7f3ea"), 8.0)
	draw_line(r.position + Vector2(0, r.size.y * 0.45), r.position + Vector2(r.size.x, r.size.y * 0.45), Color("f7f3ea"), 8.0)
	# függöny
	draw_rect(Rect2(r.position + Vector2(-22, -18), Vector2(34, r.size.y + 30)), Color("d96a6a"))
	draw_rect(Rect2(r.position + Vector2(r.size.x - 12, -18), Vector2(34, r.size.y + 30)), Color("d96a6a"))
	draw_rect(Rect2(r.position + Vector2(-30, -26), Vector2(r.size.x + 60, 10)), Color("7a5230"))
	# ablakpárkány
	draw_rect(Rect2(r.position + Vector2(-20, r.size.y + 10), Vector2(r.size.x + 40, 12)), Color("e9e4d8"))


func _picture(p: Vector2, h: int) -> void:
	var r := Rect2(p, Vector2(110, 85))
	draw_rect(r.grow(8), Color("c79a4b"))
	draw_rect(r.grow(8), DU.OUTLINE, false, 3.0)
	draw_rect(r, Color("fbe7c6") if h % 2 == 0 else Color("cde8c4"))
	# egyszerű hal- vagy gombolyag-kép
	if h % 2 == 0:
		DU.ellipse(self, r.get_center(), Vector2(28, 16), Color("4f8fc0"))
		DU.tri(self, r.get_center() + Vector2(-24, 0), r.get_center() + Vector2(-42, -14), r.get_center() + Vector2(-42, 14), Color("4f8fc0"))
	else:
		DU.circle(self, r.get_center(), 22.0, Color("d95b8a"))
		draw_arc(r.get_center(), 14.0, 0.3, 4.0, 12, Color("a83a64"), 3.0)


func _radiator(p: Vector2) -> void:
	for k in 8:
		DU.rounded_rect(self, Rect2(p + Vector2(k * 18, 0), Vector2(14, 70)), 5, Color("e8e8e8"))
	draw_line(p + Vector2(-4, 8), p + Vector2(146, 8), Color("bdbdbd"), 4.0)
