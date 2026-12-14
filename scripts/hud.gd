## Képernyő-kijelző: 9 szív, energiacsík, a következő koppintás jelzése,
## magasság, és a játék vége képernyő.
extends Control

const DU := preload("res://scripts/draw_util.gd")

var cat: Node
var best_height_m := 0
var current_floor := 0
var game_over := false
var started := false
var _flash := 0.0
var _flash_text := ""
var _hurt_flash := 0.0


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func flash(text: String) -> void:
	_flash_text = text
	_flash = 1.2


func hurt_flash() -> void:
	_hurt_flash = 0.35


func _process(delta: float) -> void:
	size = get_viewport_rect().size
	_flash = maxf(0.0, _flash - delta)
	_hurt_flash = maxf(0.0, _hurt_flash - delta)
	queue_redraw()


func _draw() -> void:
	if cat == null:
		return
	var font := ThemeDB.fallback_font
	var w := size.x
	var top := 24.0

	if _hurt_flash > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(1, 0, 0, _hurt_flash * 0.5))

	# Szívek
	for i in 9:
		var p := Vector2(30 + i * 40, top + 22)
		_heart(p, 15.0, i < cat.hearts)

	# Energia
	var bar := Rect2(24, top + 56, 340, 26)
	DU.rounded_rect_outlined(self, bar, 12, Color("fff6e6"), 3)
	var ratio: float = cat.energy / cat.MAX_ENERGY
	if ratio > 0.0:
		var col := Color("5cc85c") if ratio > 0.35 else (Color("f2b632") if ratio > 0.15 else Color("e0493a"))
		DU.rounded_rect(self, Rect2(bar.position + Vector2(4, 4), Vector2((bar.size.x - 8) * ratio, bar.size.y - 8)), 9, col)
	draw_string(font, bar.position + Vector2(10, 20), "ENERGIA", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, DU.OUTLINE)

	# Magasság
	var floor_label := "Földszint" if current_floor == 0 else "%d. emelet" % current_floor
	draw_string(font, Vector2(w - 24 - 220, top + 30), "%d m" % best_height_m, HORIZONTAL_ALIGNMENT_RIGHT, 220, 34, DU.OUTLINE)
	draw_string(font, Vector2(w - 24 - 220, top + 62), floor_label, HORIZONTAL_ALIGNMENT_RIGHT, 220, 22, DU.OUTLINE)

	# Következő koppintás jelző (alul középen)
	var next_jump: bool = cat.next_is_jump
	var badge := Rect2(w * 0.5 - 130, size.y - 120, 260, 70)
	var bcol := Color("ffd166") if next_jump else Color("7ec8e3")
	if cat.is_tired():
		bcol = Color("bdbdbd")
	DU.rounded_rect_outlined(self, badge, 20, bcol, 4)
	var txt := "UGRÁS ⬆" if next_jump else "FORDULÁS ⇄"
	if cat.is_tired():
		txt = "Fáradt… egyél!"
	draw_string(font, badge.position + Vector2(0, 46), txt, HORIZONTAL_ALIGNMENT_CENTER, badge.size.x, 30, DU.OUTLINE)
	draw_string(font, badge.position + Vector2(0, -10), "következő koppintás", HORIZONTAL_ALIGNMENT_CENTER, badge.size.x, 18, Color(0.23, 0.14, 0.09, 0.7))

	if _flash > 0.0:
		var a := minf(1.0, _flash * 2.0)
		draw_string(font, Vector2(0, size.y * 0.32), _flash_text, HORIZONTAL_ALIGNMENT_CENTER, w, 34, Color(0.85, 0.2, 0.15, a))

	if not started:
		_panel("CatJumper", ["Koppints: 1. ugrás, 2. fordulás,", "és így tovább felváltva.", "Egyél jutifalit és egeret,", "kerüld a kutyákat!", "", "Koppints az induláshoz"])
	elif game_over:
		_panel("Vége!", ["Elfogyott mind a 9 élet.", "", "Legmagasabb: %d m" % best_height_m, "", "Koppints az újrakezdéshez"])


func _panel(title: String, lines: Array) -> void:
	var font := ThemeDB.fallback_font
	draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 0.35))
	var r := Rect2(size.x * 0.5 - 300, size.y * 0.5 - 230, 600, 400)
	DU.rounded_rect_outlined(self, r, 28, Color("fff6e6"), 5)
	draw_string(font, r.position + Vector2(0, 80), title, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 56, Color("c8611a"))
	for i in lines.size():
		draw_string(font, r.position + Vector2(0, 140 + i * 40), lines[i], HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 28, DU.OUTLINE)


func _heart(c: Vector2, s: float, full: bool) -> void:
	var col := Color("e8424f") if full else Color("d8c8bc")
	var pts := PackedVector2Array()
	for i in 32:
		var t := TAU * i / 32.0
		var x := 16.0 * pow(sin(t), 3)
		var y := -(13.0 * cos(t) - 5.0 * cos(2 * t) - 2.0 * cos(3 * t) - cos(4 * t))
		pts.append(c + Vector2(x, y) * (s / 16.0))
	var outline := PackedVector2Array()
	for p in pts:
		outline.append(c + (p - c) * 1.18)
	draw_colored_polygon(outline, DU.OUTLINE)
	draw_colored_polygon(pts, col)
	if full:
		draw_circle(c + Vector2(-s * 0.4, -s * 0.35), s * 0.18, Color(1, 1, 1, 0.7))
