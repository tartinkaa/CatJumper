## A háztetőről látszó város: három réteg épület a mellvéd mögött
## (tools/art/city.py). Hátul hatalmas, halvány tornyok, középen közepes házak,
## elöl a legkisebb, legrészletesebb házsor.
##
## A város messze van, ezért alig mozdul: egy teljes ugrás alatt a hátsó réteg
## kb. 4, a középső 8, az első 14 képpontot (SPEEDS). A házakat a tető vonala
## takarja ki, tehát a szobák ablakaiban nem jelennek meg. Ahogy Cini a felhők
## közé ér, a város belevész az ég színébe.
extends Node

const Zones := preload("res://scripts/zones.gd")
const SKY := preload("res://assets/sky.png")
const CLOUDS := preload("res://assets/clouds.png")
const TEXTURES := [
	preload("res://assets/roof/city_far.png"),
	preload("res://assets/roof/city_mid.png"),
	preload("res://assets/roof/city_near.png"),
]

## Ennyit mozdulnak a rétegek a kamera egy képpontjára: hátsó, középső, első.
## (1 = együtt mozog a tetővel, 0 = áll.)
const SPEEDS := [0.018, 0.035, 0.06]
const CLOUD_SPEED := 0.01            # a város fölötti távoli felhők
const HORIZON := 190.0               # a képeknek ez a sora van a mellvéd aljánál (city.py HORIZON)
const HAZE := Color("b5d3ea")        # a képek alja erre a párára fut ki (city.py HAZE)
const LAYER := -900                  # a szobák fala (-250) és a közeli felhők (-750) mögött
const PARAPET_DEPTH := 0.75          # a mellvéd mélysége (roof_layer.gd S)
const PARAPET_COVER := 24.0          # a város ennyivel a mellvéd alja fölött ér véget (a 52 px magas fal takarja)
const CAMERA_REST := 180.0           # a tetőn álló Cini fölött ennyivel van a kamera (main.gd CAMERA_LOOK_UP)
## Ennyivel a tetőn álló kamera fölött kezd, illetve végez a város az eltűnéssel.
const FADE_FROM := 900.0
const FADE_TO := 2700.0
const FAR_CLOUDS := 9
const CLOUD_SPAN := 2100.0           # ennyi képpontonként ismétlődnek a távoli felhők

var depth: Node
var _rest_y := 0.0                   # a kamera magassága, amikor Cini a tetőn áll
var _layer: CanvasLayer
var _clip: Control
var _haze: ColorRect
var _veil: TextureRect
var _rows: Array[Sprite2D] = []
var _clouds: Array[Sprite2D] = []


## 0..1: mennyire vegyék át a helyet a közeli felhők (sky_layer.gd). A tetőn 0,
## mert ott a város mögött csak távoli, lassú felhők vannak.
static func near_clouds(camera_y: float) -> float:
	var up := _rest_height() - camera_y
	if up < 0.0:
		return smoothstep(250.0, 650.0, -up)
	return smoothstep(FADE_FROM, FADE_TO, up)


static func _rest_height() -> float:
	return Zones.floor_y(Zones.ROOF_STORY) - CAMERA_REST


func build() -> void:
	_rest_y = _rest_height()
	_layer = CanvasLayer.new()
	_layer.layer = LAYER
	add_child(_layer)
	_clip = Control.new()
	_clip.clip_contents = true
	_clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.add_child(_clip)

	for i in FAR_CLOUDS:
		var h := absi(hash([i, 311]))
		var cl := _sprite(CLOUDS)
		cl.region_rect = Rect2(h % 3 * 72, 0, 72, 24)
		cl.set_meta("home", Vector2(CLOUD_SPAN / FAR_CLOUDS * i + h / 8 % 90, -760.0 + 610.0 * (i * 4 % FAR_CLOUDS) / FAR_CLOUDS + h / 1024 % 50))
		_clouds.append(cl)
	_haze = ColorRect.new()
	_haze.color = HAZE
	_haze.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_clip.add_child(_haze)
	for tex: Texture2D in TEXTURES:
		var row := _sprite(tex)
		row.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		_rows.append(row)

	# az ég színe a város előtt: ezzel tűnik el a magasban
	_veil = TextureRect.new()
	_veil.texture = SKY
	_veil.stretch_mode = TextureRect.STRETCH_SCALE
	_veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	_veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.add_child(_veil)
	_layer.visible = false


func _sprite(tex: Texture2D) -> Sprite2D:
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.centered = false
	sp.region_enabled = true
	sp.scale = Vector2.ONE * depth.PX
	_clip.add_child(sp)
	return sp


func update_around(center: Vector2, view: Vector2) -> void:
	var up := _rest_y - center.y                 # a kamera ennyivel van a tetőn megszokott helye fölött
	var mid := view * 0.5
	var roof_line := mid.y + (Zones.floor_y(Zones.ROOF_STORY) - center.y) * PARAPET_DEPTH - PARAPET_COVER
	_layer.visible = roof_line > 0.0 and up < FADE_TO
	if not _layer.visible:
		return
	_clip.size = Vector2(view.x, minf(roof_line, view.y))
	_veil.modulate.a = smoothstep(FADE_FROM, FADE_TO, up)

	# a képek HORIZON sora a tetőn álló Cininél pont a mellvéd aljára esik
	var horizon := mid.y + CAMERA_REST * PARAPET_DEPTH
	for i in _rows.size():
		var size: Vector2 = TEXTURES[i].get_size()
		var tile: float = size.x * depth.PX
		_rows[i].region_rect = Rect2(0, 0, size.x * (ceilf(view.x / tile) + 1.0), size.y)
		_rows[i].position = Vector2(-fposmod(center.x * SPEEDS[i] - mid.x, tile), horizon - HORIZON * depth.PX + up * SPEEDS[i])
	_haze.position = Vector2(0, _rows[0].position.y + TEXTURES[0].get_height() * depth.PX - 2.0)
	_haze.size = Vector2(view.x, view.y)

	var span := maxf(CLOUD_SPAN, view.x + 200.0)
	for cl in _clouds:
		var home: Vector2 = cl.get_meta("home")
		cl.position = Vector2(fposmod(home.x - center.x * CLOUD_SPEED, span) - 150.0, mid.y + home.y + up * CLOUD_SPEED)
