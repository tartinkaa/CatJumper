## Képernyő-kijelző pixelgrafikával: 9 szív, energiacsík, a következő koppintás
## jelzése, magasság, valamint a kezdő- és a vége-képernyő.
extends Control

const HEARTS := preload("res://assets/hearts.png")
const PANELS := preload("res://assets/panels.png")
const BAR_FILL := preload("res://assets/bar_fill.png")
const ICONS := preload("res://assets/icons.png")
const TREAT := preload("res://assets/treat.png")
const Zones := preload("res://scripts/zones.gd")

const INK := Color("2b1b1f")
const CREAM := Color("fff3dc")
const SC := 2.0                      # rajzpixel -> képernyőpixel

# panelek a panels.png-ben
const P_CREAM := 0
const P_YELLOW := 1
const P_BLUE := 2
const P_GREY := 3
const P_DARK := 4

var cat: Node
var best_height_m := 0
var current_floor := 0
var theme_name := ""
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
	var w := size.x

	if _hurt_flash > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(1, 0.1, 0.1, _hurt_flash * 0.5))

	# sötét sáv a felső kijelző mögött, hogy a pálya fölött is olvasható legyen
	draw_rect(Rect2(0, 0, w, 96), Color(0.1, 0.05, 0.08, 0.38))
	draw_rect(Rect2(0, 96, w, 4), Color(0.1, 0.05, 0.08, 0.2))

	# Szívek
	for i in 9:
		var src := Rect2(0 if i < cat.hearts else 13, 0, 13, 12)
		draw_texture_rect_region(HEARTS, Rect2(20 + i * 28, 20, 26, 24), src)

	# Energiacsík: hal-ikon + keret + csempézett töltet
	draw_texture_rect_region(TREAT, Rect2(14, 50, 44, 32), Rect2(66, 0, 22, 16))
	var bar := Rect2(62, 52, 212, 28)
	_nine(P_DARK, bar)
	var ratio: float = cat.energy / cat.MAX_ENERGY
	var inner := Rect2(bar.position + Vector2(6, 6), bar.size - Vector2(12, 12))
	var fill_w := roundf(inner.size.x * ratio / SC) * SC
	var col := 0 if ratio > 0.35 else (1 if ratio > 0.15 else 2)
	var x := 0.0
	while x < fill_w:
		var tw := minf(16.0, fill_w - x)
		draw_texture_rect_region(BAR_FILL, Rect2(inner.position.x + x, inner.position.y, tw, inner.size.y), Rect2(col * 8, 0, tw / SC, 8))
		x += 16.0

	if cat.infinite_energy:
		_text(Vector2(bar.position.x, bar.position.y + 23), "végtelen", 16, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, bar.size.x)

	# Magasság és emelet
	var floor_label: String = Zones.floor_label(current_floor)
	_text(Vector2(w - 20 - 300, 52), "%d m" % best_height_m, 32, Color.WHITE, HORIZONTAL_ALIGNMENT_RIGHT, 300)
	_text(Vector2(w - 20 - 300, 80), floor_label, 16, CREAM, HORIZONTAL_ALIGNMENT_RIGHT, 300)
	# a szoba neve a sáv alatt, középen
	if theme_name != "" and started and not game_over:
		_text(Vector2(0, 126), theme_name, 16, Color("ffe9a8"), HORIZONTAL_ALIGNMENT_CENTER, w)

	# Következő koppintás jelző (alul középen)
	var next_jump: bool = cat.next_is_jump
	var tired: bool = cat.is_tired()
	var badge := Rect2(roundf(w * 0.5) - 160, size.y - 124, 320, 76)
	_nine(P_GREY if tired else (P_YELLOW if next_jump else P_BLUE), badge)
	_text(Vector2(badge.position.x, badge.position.y - 10), "következő koppintás", 16, CREAM, HORIZONTAL_ALIGNMENT_CENTER, badge.size.x)
	if tired:
		_text(Vector2(badge.position.x, badge.position.y + 36), "Fáradt...", 16, INK, HORIZONTAL_ALIGNMENT_CENTER, badge.size.x, false)
		_text(Vector2(badge.position.x, badge.position.y + 58), "egyél!", 16, INK, HORIZONTAL_ALIGNMENT_CENTER, badge.size.x, false)
	elif next_jump:
		draw_texture_rect_region(ICONS, Rect2(badge.position + Vector2(44, 14), Vector2(56, 48)), Rect2(0, 0, 14, 12))
		_text(Vector2(badge.position.x + 116, badge.position.y + 50), "Ugrás", 24, INK, HORIZONTAL_ALIGNMENT_LEFT, -1, false)
	else:
		draw_texture_rect_region(ICONS, Rect2(badge.position + Vector2(24, 26), Vector2(60, 24)), Rect2(14, 2, 20, 8))
		_text(Vector2(badge.position.x + 100, badge.position.y + 50), "Fordulás", 24, INK, HORIZONTAL_ALIGNMENT_LEFT, -1, false)

	if _flash > 0.0:
		var a := minf(1.0, _flash * 2.0)
		_text(Vector2(0, roundf(size.y * 0.32)), _flash_text, 16, Color(1.0, 0.45, 0.4, a), HORIZONTAL_ALIGNMENT_CENTER, w)

	if not started:
		_panel("CatJumper", ["Koppints: 1. ugrás,", "2. fordulás, és így", "tovább felváltva.", "", "Egyél jutifalit és egeret,", "kerüld a kutyát és a porszívót!", "", "Koppints az induláshoz"])
	elif game_over:
		_panel("Vége!", ["Elfogyott mind a 9 élet.", "", "Legmagasabb: %d m" % best_height_m, "", "Koppints az újrakezdéshez"])
	if _test_button_visible():
		var btn := _test_button_rect()
		var on: bool = cat.infinite_energy
		_nine(P_YELLOW if on else P_GREY, btn)
		_text(Vector2(btn.position.x, btn.position.y + 36), "Teszt mód: " + ("be" if on else "ki"), 16, INK, HORIZONTAL_ALIGNMENT_CENTER, btn.size.x, false)
		_text(Vector2(btn.position.x, btn.position.y + 62), "végtelen energia", 16, INK, HORIZONTAL_ALIGNMENT_CENTER, btn.size.x, false)


## A teszt mód gombja csak a kezdő- és a vége-képernyőn látszik, a panel alatt.
func _test_button_visible() -> bool:
	return not started or game_over


func _test_button_rect() -> Rect2:
	return Rect2(roundf(size.x * 0.5) - 180, roundf(size.y * 0.5) + 214, 360, 80)


func test_button_hit(pos: Vector2) -> bool:
	return _test_button_visible() and _test_button_rect().has_point(pos)


func _panel(title: String, lines: Array) -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.1, 0.05, 0.08, 0.45))
	var r := Rect2(roundf(size.x * 0.5) - 310, roundf(size.y * 0.5) - 250, 620, 440)
	_nine(P_CREAM, r)
	_text(Vector2(r.position.x, r.position.y + 96), title, 48, Color("f08c2e"), HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
	for i in lines.size():
		_text(Vector2(r.position.x, r.position.y + 160 + i * 32), lines[i], 16, INK, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, false)


## Szöveg pixeles körvonallal (a betűtípus 8-as rácsú: 16, 24, 32, 48 px éles).
func _text(pos: Vector2, text: String, font_size: int, color: Color, align := HORIZONTAL_ALIGNMENT_LEFT, width := -1.0, outline := true) -> void:
	var font := ThemeDB.fallback_font
	if outline:
		var o := font_size / 8.0
		var oc := Color(INK, color.a)
		for d in [Vector2(-o, 0), Vector2(o, 0), Vector2(0, -o), Vector2(0, o), Vector2(-o, -o), Vector2(o, -o), Vector2(-o, o), Vector2(o, o), Vector2(0, 2 * o), Vector2(o, 2 * o), Vector2(-o, 2 * o)]:
			draw_string(font, pos + d, text, align, width, font_size, oc)
	draw_string(font, pos, text, align, width, font_size, color)


## 9-részes panel rajzolása a panels.png egy 24x24-es cellájából.
func _nine(idx: int, r: Rect2) -> void:
	var m := 6.0
	var sx := [0.0, m, 24.0 - m, 24.0]
	var dx := [r.position.x, r.position.x + m * SC, r.end.x - m * SC, r.end.x]
	var dy := [r.position.y, r.position.y + m * SC, r.end.y - m * SC, r.end.y]
	for j in 3:
		for i in 3:
			var dst := Rect2(dx[i], dy[j], dx[i + 1] - dx[i], dy[j + 1] - dy[j])
			var src := Rect2(idx * 24 + sx[i], sx[j], sx[i + 1] - sx[i], sx[j + 1] - sx[j])
			draw_texture_rect_region(PANELS, dst, src)
