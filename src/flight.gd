class_name Flight
extends Control
## The ride in the airship. 1.10.0: it rises out of the country you are leaving, crosses above the clouds, and comes down into the country you are going to,
## with you at the rail. The views are painted, one to a zone, in four layers that slide past one another (art200_vistas.py). A press ends it early.

var hud
var dest := ""
var si := 0                     # 1.5.0: which of the zone's stations
var t := 0.0
var done := false
var from := "home"; var to := "home"; var night := false
var LEN := 6.4
var ship: Sprite2D; var fig: Node2D; var face: Control; var birds: Array = []
const UP := 270.0                  # how far the land falls away
const TINT := Color(0.44, 0.48, 0.80)

static func brisk() -> bool: return OS.get_cmdline_user_args().has("--smoke") or (OS.get_cmdline_user_args().has("--peek") and not OS.get_cmdline_user_args().has("--what=flight"))      # the tests ride twice as fast

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); process_mode = Node.PROCESS_MODE_ALWAYS; mouse_filter = Control.MOUSE_FILTER_STOP
	if brisk(): LEN = 3.2
	from = _view(hud.world.isle_at(hud.world.player.position) if hud.world.zone.is_empty() else "home"); to = _view(dest); night = G.is_night()
	var w := [0, 0, 0]; var i := 0
	for sl in ["body", "head", "feet"]: var gid := G.worn(sl); w[i] = DB.gear_art(int(gid.split("_")[1])) if gid != "" and int(gid.split("_")[1]) >= 100 else (int(gid.split("_")[1]) if gid != "" else 0); i += 1
	fig = Looks.figure(Looks.fix(G.state.player.get("look", {})), w, true); add_child(fig); Looks.pose(fig, 0)
	ship = Sprite2D.new(); ship.texture = DB.t("ui/airship"); ship.hframes = 4; ship.centered = false; add_child(ship)
	face = Control.new(); face.set_anchors_preset(Control.PRESET_FULL_RECT); face.mouse_filter = Control.MOUSE_FILTER_IGNORE; face.draw.connect(_draw_front); add_child(face)
	for q in 7: birds.append([randf_range(-40.0, 40.0), randf_range(-22.0, 22.0), randf() * TAU])
	if night: fig.modulate = TINT.lightened(0.25); ship.modulate = TINT.lightened(0.25)
	get_tree().paused = true; Sfx.play("blimp"); _pose()

static func _view(nm: String) -> String:
	if nm in ["city", "", "arena"]: nm = "home"
	return nm if ResourceLoader.exists("res://assets/ui/vista/%s.png" % nm) else "home"

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed: _skip()
func _unhandled_input(e: InputEvent) -> void:
	if e.is_pressed() and not e.is_echo() and (e is InputEventKey or e is InputEventJoypadButton): _skip(); get_viewport().set_input_as_handled()
func _skip() -> void:
	if t > 0.4 and t < LEN * 0.80: t = LEN * 0.80; _land()

func _land() -> void:
	if not done: done = true; hud.world.arrive(dest, si)

func _process(dt: float) -> void:
	t += minf(dt, 0.05)                                               # (the land being laid out below holds a frame up: the ride waits for it)
	if t >= LEN * 0.5: _land()
	if t >= LEN: get_tree().paused = false; queue_free(); return
	_pose(); queue_redraw(); face.queue_redraw()

func _at() -> float: return t / LEN
func _lift() -> float:
	## 0 on the ground, 1 above the clouds.
	var k := _at(); return smoothstep(0.05, 0.36, k) * (1.0 - smoothstep(0.62, 0.93, k))
func _swap() -> float: return smoothstep(0.42, 0.56, _at())        # from the one country's sky to the other's
func _run() -> float: var k := _at(); return 130.0 * smoothstep(0.0, 1.0, k) + 40.0 * k      # how far along

func _pose() -> void:
	var k := _at(); var l := _lift(); var going := smoothstep(0.02, 0.30, k) * (1.0 - smoothstep(0.70, 0.96, k)); var s := t * (6.4 / LEN)
	var x := lerpf(196.0, 236.0, smoothstep(0.0, 0.5, k)) - 22.0 * smoothstep(0.55, 1.0, k); var y := lerpf(176.0, 92.0, l) + sin(s * 1.9) * (1.0 + 3.0 * l)
	ship.position = Vector2(x, y).round(); ship.frame = int(s * (6.0 + 16.0 * going)) % 4
	fig.position = ship.position + Vector2(113, 104); Looks.pose(fig, int(s * 1.6) % 2)
	modulate.a = clampf(minf(t, LEN - t) / (0.30 * LEN / 6.4), 0.0, 1.0)

func _layer(nm: String, i: int, dx: float, dy: float, a: float) -> void:
	var c := (TINT if night else Color.WHITE); c.a = a; draw_texture_rect_region(DB.t("ui/vista/" + nm), Rect2(0, roundf(dy), 640, 360), Rect2(roundf(dx), i * 360, 640, 360), c)

func _draw() -> void:
	var l := _lift(); var sw := _swap(); var run := _run(); var nm := from if sw < 0.5 else to; var c := TINT if night else Color.WHITE; var s := t * (6.4 / LEN)
	_layer(from, 0, 40.0 + run * 0.10, 0.0, 1.0)
	if sw > 0.0: _layer(to, 0, 40.0 + run * 0.10, 0.0, sw)
	if night:
		for i in 60: var h := hash(i * 91 + 7); draw_rect(Rect2(h % 640, (h / 640) % 190, 1, 1), Color(0.9, 0.94, 1.0, 0.35 + 0.5 * absf(sin(s * 0.8 + i))))
	for i in 5:                                                       # high thin cloud, slow
		var cx := fposmod(620.0 - s * (12.0 + i * 5.0) - i * 151.0, 800.0) - 140.0; _cloud(i % 2, Vector2(cx, 26.0 + (i * 53) % 96 + l * 10.0), Color(c, 0.55 * maxf(l, 0.35)))
	_layer(nm, 1, 40.0 + run * 0.35, UP * 0.52 * l, 1.0); _layer(nm, 2, 20.0 + run * 0.80, UP * 0.80 * l, 1.0)
	if l > 0.15:                                                      # the floor of cloud the ship comes up through
		var y := 372.0 - 122.0 * smoothstep(0.15, 1.0, l); var x := fposmod(s * 34.0, 640.0)
		for q in 2: draw_texture_rect_region(DB.t("ui/vista/clouds"), Rect2(roundf(q * 640 - x), roundf(y), 640, 120), Rect2(0, 108, 640, 120), Color(c.darkened(0.10) if not night else c, 1.0))
	if l > 0.5:                                                       # a skein of birds going the same way
		var a := smoothstep(0.5, 0.9, l); var bx := 470.0 + sin(s * 0.7) * 16.0 + (_at() - 0.5) * 180.0
		for b in birds: var p := Vector2(bx + b[0], 74.0 + b[1] + sin(s * 2.0 + b[2]) * 2.0).round(); var up: bool = sin(s * 9.0 + b[2]) > 0.0; var bc := Color(Color("2a2438") if not night else Color("a9b4e0"), a); draw_rect(Rect2(p, Vector2(2, 1)), bc); draw_rect(Rect2(p + Vector2(-3, -1 if up else 1), Vector2(3, 1)), bc); draw_rect(Rect2(p + Vector2(2, -1 if up else 1), Vector2(3, 1)), bc)
	var gr := 1.0 - smoothstep(0.0, 0.30, l)                          # its shadow on the ground, while it is near it
	if gr > 0.0: draw_set_transform(Vector2(ship.position.x + 100.0, 330.0), 0.0, Vector2(1.0, 0.16)); draw_circle(Vector2.ZERO, 74.0, Color(0.05, 0.03, 0.10, 0.34 * gr)); draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

func _cloud(i: int, at: Vector2, col: Color) -> void:
	var r: Rect2 = [Rect2(2, 40, 62, 32), Rect2(74, 30, 90, 42), Rect2(172, 24, 122, 48), Rect2(298, 14, 152, 58)][i]
	face.draw_texture_rect_region(DB.t("ui/vista/clouds"), Rect2(at.round(), r.size), r, col) if _front else draw_texture_rect_region(DB.t("ui/vista/clouds"), Rect2(at.round(), r.size), r, col)
var _front := false

func _draw_front() -> void:
	## What passes between you and the ship: the near ground, cloud, the lamp's glow at night, and the name of the place.
	var l := _lift(); var run := _run(); var nm := from if _swap() < 0.5 else to; var c := TINT if night else Color.WHITE; var s := t * (6.4 / LEN); var a := modulate.a
	if night: for q in [[26.0, 0.10], [15.0, 0.16], [7.0, 0.30]]: face.draw_circle(ship.position + Vector2(136, 82), q[0], Color(1.0, 0.86, 0.52, q[1]))
	face.draw_texture_rect_region(DB.t("ui/vista/" + nm), Rect2(0, roundf(UP * 1.1 * l), 640, 360), Rect2(roundf(10.0 + run * 1.0), 1080, 640, 360), c)
	if l > 0.4:
		_front = true; var k := smoothstep(0.4, 0.9, l)
		for i in 4: var cx := fposmod(700.0 - s * (120.0 + i * 46.0) - i * 260.0, 900.0) - 200.0; _cloud(2 + i % 2, Vector2(cx, [262.0, 18.0, 300.0, 200.0][i]), Color(c, [0.92, 0.50, 0.95, 0.35][i] * k))
		for i in 9: var wx := fposmod(660.0 - s * (420.0 + (i * 61) % 160) - i * 97.0, 800.0) - 100.0; face.draw_rect(Rect2(roundf(wx), 30 + (i * 71) % 250, 26 + (i * 13) % 30, 1), Color(1, 1, 1, 0.26 * k))
		_front = false
	# the way there: two small pictures and a dotted line between them, the ship going along it
	var f: Font = DB.fonts["Jersey15-Regular"]; var f2: Font = DB.fonts["Jersey10-Regular"]; var m := smoothstep(0.14, 0.24, _at()) * (1.0 - smoothstep(0.66, 0.74, _at()))
	if m > 0.0 and from != to:
		for q in 2:
			var r := Rect2(212 if q == 0 else 376, 314 - 8 * m, 52, 33); face.draw_rect(r.grow(1), Color(UIKit.NIGHT, m)); face.draw_texture_rect_region(BlimpWindow.view(from if q == 0 else to), r, Rect2(0, 0, 168, 108), Color(1, 1, 1, m))
		for i in 15: face.draw_rect(Rect2(270 + i * 7, 329 - 8 * m, 3, 2), Color(Color("ffd04a") if i / 14.0 <= _at() * 1.25 - 0.1 else UIKit.CREAM, 0.95 * m)); 
		face.draw_texture_rect(DB.t("ui/blimp"), Rect2(roundf(264.0 + 92.0 * clampf(_at() * 1.25 - 0.1, 0.0, 1.0)), 312 - 8 * m, 28, 17), false, Color(1, 1, 1, m))
	var n := smoothstep(0.76, 0.84, _at())
	if n > 0.0:
		var title: String = G.state.town_name if dest == "home" else (String(DB.BIOME[dest].name) if DB.BIOMES.has(dest) else hud.world.isle_title(dest)); var sub := String(DB.CITY) if dest == "home" else (String(World.STATION_WORDS[si]) if DB.BIOMES.has(dest) else "")
		face.draw_rect(Rect2(0, 46, 640, 46), Color(UIKit.NIGHT, 0.46 * n)); face.draw_rect(Rect2(170, 48, 300, 1), Color(Color("c89a4a"), n)); face.draw_rect(Rect2(170, 89, 300, 1), Color(Color("c89a4a"), n))
		face.draw_string_outline(f, Vector2(0, 72), title, HORIZONTAL_ALIGNMENT_CENTER, 640, 26, 5, Color(UIKit.NIGHT, n)); face.draw_string(f, Vector2(0, 72), title, HORIZONTAL_ALIGNMENT_CENTER, 640, 26, Color(UIKit.CREAM, n)); face.draw_string(f2, Vector2(0, 85), sub, HORIZONTAL_ALIGNMENT_CENTER, 640, 14, Color(Color("f0c187"), n))
