class_name Flight
extends Control
## The blimp ride between islands: a few seconds of sky, then you step off somewhere else.

var hud
var dest := ""
var si := 0                     # 1.5.0: which of the zone's stations
var t := 0.0
var done := false
const LEN := 3.2

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); process_mode = Node.PROCESS_MODE_ALWAYS; mouse_filter = Control.MOUSE_FILTER_STOP
	get_tree().paused = true; Sfx.play("blimp")

func _process(dt: float) -> void:
	t += dt
	if t >= LEN * 0.5 and not done:
		done = true; hud.world.arrive(dest, si)
	if t >= LEN: get_tree().paused = false; queue_free(); return
	queue_redraw()

const DAY_SKY := ["5a7ee0", "6981c8", "8397f1", "94a1dc", "adb5fe", "b0d8fd", "d0deff"]      # 0.92.0: palette steps, top to bottom
const NIGHT_SKY := ["161438", "1a1c59", "232750", "2b3e83", "323e6c", "535a85", "797ca0"]

func _cloud(cx: float, cy: float, w: float, a: float, night: bool) -> void:
	## A cloud on whole pixels: a flat base, two humps on top, lit along the top.
	var lit := Color("f9f5fd") if not night else Color("797ca0"); var mid := Color("e8e4f0") if not night else Color("535a85"); var low := Color("adb5fe") if not night else Color("323e6c")
	var x := roundf(cx); var y := roundf(cy); var ww := roundf(w)
	draw_rect(Rect2(x, y, ww, 6), Color(mid, a)); draw_rect(Rect2(x + 2, y + 6, ww - 4, 2), Color(low, a))
	draw_rect(Rect2(x + roundf(ww * 0.15), y - 5, roundf(ww * 0.4), 5), Color(mid, a)); draw_rect(Rect2(x + roundf(ww * 0.45), y - 8, roundf(ww * 0.35), 8), Color(mid, a))
	draw_rect(Rect2(x + roundf(ww * 0.15) + 1, y - 5, roundf(ww * 0.4) - 2, 1), Color(lit, a)); draw_rect(Rect2(x + roundf(ww * 0.45) + 1, y - 8, roundf(ww * 0.35) - 2, 1), Color(lit, a))

func _draw() -> void:
	## 0.92.0: the sky in clean bands of palette colours (day or night), clouds on whole pixels passing at three speeds, and the blimp, drawn
	## at the size it is shown (it was the 72 px blimp stretched to twice its size).
	var a: float = clampf(min(t, LEN - t) / 0.35, 0.0, 1.0); var night := G.is_night(); var sky: Array = NIGHT_SKY if night else DAY_SKY
	for i in sky.size(): draw_rect(Rect2(0, i * 52, 640, 52), Color(Color(String(sky[i])), a))
	var f: Font = DB.fonts["Jersey15-Regular"]; var k := t / LEN
	for i in 7:
		var cx := fposmod(700.0 - (t * (30.0 + i * 14.0)) - i * 173.0, 760.0) - 60.0; var cy := 40.0 + (i * 97) % 280; var w := 50.0 + (i * 37) % 60
		_cloud(cx, cy, w, a * (0.75 if i % 2 else 0.95), night)
	var bx := roundf(lerpf(-150.0, 650.0, smoothstep(0.0, 1.0, k))); var by := roundf(146.0 + sin(t * 2.6) * 3.0)
	draw_texture(DB.t("ui/flight_blimp"), Vector2(bx, by), Color(1, 1, 1, a))
	var title: String = G.state.town_name if dest == "home" else (World.station_name(dest, si) if DB.BIOMES.has(dest) else hud.world.isle_title(dest))
	draw_string_outline(f, Vector2(0, 300), "Flying to " + title, HORIZONTAL_ALIGNMENT_CENTER, 640, 32, 4, Color(Color("201109"), a)); draw_string(f, Vector2(0, 300), "Flying to " + title, HORIZONTAL_ALIGNMENT_CENTER, 640, 32, Color(Color("fbf1df"), a))
