## Közös rajzoló segédfüggvények a kódból rajzolt (ideiglenes) grafikához.
extends RefCounted

const OUTLINE := Color("3a2416")

static func ellipse_points(c: Vector2, r: Vector2, seg := 28) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in seg:
		var a := TAU * i / seg
		pts.append(c + Vector2(cos(a) * r.x, sin(a) * r.y))
	return pts

static func ellipse(ci: CanvasItem, c: Vector2, r: Vector2, col: Color, outline := 0.0) -> void:
	if outline > 0.0:
		ci.draw_colored_polygon(ellipse_points(c, r + Vector2(outline, outline)), OUTLINE)
	ci.draw_colored_polygon(ellipse_points(c, r), col)

static func circle(ci: CanvasItem, c: Vector2, r: float, col: Color, outline := 0.0) -> void:
	if outline > 0.0:
		ci.draw_circle(c, r + outline, OUTLINE)
	ci.draw_circle(c, r, col)

static func tri(ci: CanvasItem, a: Vector2, b: Vector2, c: Vector2, col: Color) -> void:
	ci.draw_colored_polygon(PackedVector2Array([a, b, c]), col)

static func rounded_rect(ci: CanvasItem, rect: Rect2, radius: float, col: Color) -> void:
	var sb := StyleBoxFlat.new()
	sb.bg_color = col
	sb.set_corner_radius_all(int(radius))
	ci.draw_style_box(sb, rect)

static func rounded_rect_outlined(ci: CanvasItem, rect: Rect2, radius: float, col: Color, border := 3.0) -> void:
	var sb := StyleBoxFlat.new()
	sb.bg_color = col
	sb.set_corner_radius_all(int(radius))
	sb.border_color = OUTLINE
	sb.set_border_width_all(int(border))
	ci.draw_style_box(sb, rect)
