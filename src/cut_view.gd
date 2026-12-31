class_name CutView
extends Control
## The ground under the shop, cut open from the street to the bottom: one tall picture (assets/ui/cut.png, painted by art_src/art560_cut.py; where things are in it
## is data/cut.json). The opening and the endings (StoryCut), the way down in the lift (DigLift.Ride) and the loading screen are shown on it.
##   cam     how far down the picture the top of the screen is
##   k       how large it is drawn: 1 in the story, 2 in the lift
##   cage    where the floor of the lift cage is in the picture, below 0 when there is none; rider: who stands in it
##   day     0 at night, 1 as the sun comes up (only the street changes)
##   king    whether he is down there; rise: the light he took goes back up
##   still   another picture in its place ("ui/cut_hall")
var cam := 0.0; var k := 1.0; var cage := -1.0; var day := 0.0; var king := true; var rise := 0.0; var still := ""; var dim := 0.0
var rider: Node2D = null; var at_door: Node2D = null; var t := 0.0
var over: Node2D; var front: Node2D; var people: Node2D
static var _d := {}

static func info() -> Dictionary:
	if _d.is_empty(): _d = JSON.parse_string(FileAccess.get_file_as_string("res://data/cut.json"))
	return _d
static func stop_at(l: int) -> float:
	## Where the cage stands at a layer: 0 is the basement, 12 hangs under the roof of the last hall.
	var d := info(); return float(d.cellar) if l <= 0 else (float(d.floors[l]) if l < DigThemes.LAST else float(d.last))
static func strip(z: String, tall: float) -> Rect2:
	## A piece of the picture, 372 wide: the shaft and the cavern at its left in the layer of that zone.
	return Rect2(0, float(info().floors[clampi(DigThemes.at_zone(z), 0, 11)]) + 10.0 - tall, 372, tall)
static func hero() -> Node2D:
	## The player's own hero, as he is dressed.
	var w := [0, 0, 0]; var i := 0
	for sl in ["body", "head", "feet"]: var gid := G.worn(sl); w[i] = DB.gear_art(DB.gear_no(gid)) if gid != "" and DB.gear_no(gid) >= 100 else (DB.gear_no(gid) if gid != "" else 0); i += 1
	var f := Looks.figure(Looks.fix(G.state.player.get("look", {})), w, true); Looks.pose(f, 17); return f
static func granny() -> Node2D:
	## Your grandmother, with her lantern.
	var f := Node2D.new(); var s := Sprite2D.new(); s.texture = DB.t("actors/do/villager_m01"); s.hframes = 17; s.vframes = 9; s.offset = Vector2(0, -17); s.frame = 121; f.add_child(s); return f

func _init() -> void:
	custom_minimum_size = Vector2(640, 360); mouse_filter = Control.MOUSE_FILTER_IGNORE; clip_contents = true; process_mode = Node.PROCESS_MODE_ALWAYS
	people = Node2D.new(); add_child(people); front = Node2D.new(); add_child(front); front.draw.connect(_draw_front)
	over = Node2D.new(); var m := CanvasItemMaterial.new(); m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; over.material = m; add_child(over); over.draw.connect(_draw_light)
func ride(who: Node2D) -> void:
	if rider != null: rider.queue_free()
	rider = who
	if who != null: people.add_child(who)
func stand(who: Node2D) -> void:
	## Somebody in front of the shop's door.
	if at_door != null: at_door.queue_free()
	at_door = who
	if who != null: people.add_child(who)
func on(p: Vector2) -> Vector2: return ((p - Vector2(320.0 - 320.0 / k, roundf(cam))) * k).round()      # where a point of the picture is on the screen

func _process(dt: float) -> void:
	t += dt
	if rider != null: rider.visible = cage >= 0.0; rider.scale = Vector2(k, k); rider.position = on(Vector2(320, cage - 7.0))
	if at_door != null: at_door.visible = cam < 340.0 and still == ""; at_door.scale = Vector2(k, k); at_door.position = on(Vector2(320, float(info().street)))
	queue_redraw(); front.queue_redraw(); over.queue_redraw()
func _draw() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color.BLACK)
	if still != "": draw_texture(DB.t(still), Vector2.ZERO); return
	var d := info(); var o := Vector2(320.0 - 320.0 / k, roundf(cam)); var sz := Vector2(640, 360) / k; draw_texture_rect_region(DB.t("ui/cut"), Rect2(0, 0, 640, 360), Rect2(o, sz))
	var hd: float = float(d.top) + float(d.base)
	if day > 0.0 and o.y < hd: var h := minf(sz.y, hd - o.y); draw_texture_rect_region(DB.t("ui/cut_day"), Rect2(0, 0, 640, h * k), Rect2(o, Vector2(sz.x, h)), Color(1, 1, 1, day))
	if king and o.y + sz.y > float(d.flow): var kt := DB.t("ui/cut_king"); var bob := roundf(sin(t * 1.4)); draw_texture_rect(kt, Rect2(on(Vector2(float(d.king[0]) - kt.get_width() / 2.0, float(d.king[1]) - kt.get_height() + bob)), Vector2(kt.get_width(), kt.get_height()) * k), false)
	if cage >= 0.0:                                                       # the rope, the cage, and the lamp under its roof
		var c := on(Vector2(320, cage)); var top := maxf(-4.0, on(Vector2(0, float(d.cellar) - 82.0)).y); draw_rect(Rect2(c.x - k, top, 2.0 * k, maxf(0.0, c.y - 72.0 * k - top)), Color("8a6a44")); draw_rect(Rect2(c.x - k, top, k, maxf(0.0, c.y - 72.0 * k - top)), Color("c9a25e"))
		draw_texture_rect(DigThings.thing_tex("dg_cage"), Rect2(c.x - 30.0 * k, c.y - 72.0 * k, 60.0 * k, 72.0 * k), false)
func _draw_front() -> void:
	if dim > 0.0: front.draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.01, 0.04, dim))
func _glow(p: Vector2, r: float, c: Color) -> void: over.draw_texture_rect(DB.t("fx/light_soft"), Rect2(p - Vector2(r, r), Vector2(r, r) * 2.0), false, c)
func _draw_light() -> void:
	## Everything that glows flickers a little, and there is dust in the air.
	if still != "": return
	var d := info(); var bright := 1.0 - dim
	for q in d.lights:
		var p := on(Vector2(q[0], q[1])); var r: float = float(q[2]) * k * 0.7
		if p.y < -r or p.y > 360.0 + r: continue
		var f := 0.5 + 0.3 * sin(t * 7.0 + float(q[0])) + 0.2 * sin(t * 12.7 + float(q[1])); _glow(p, r, Color(float(q[3][0]), float(q[3][1]), float(q[3][2]), float(q[4]) * 0.75 * f * bright))
	if cage >= 0.0: _glow(on(Vector2(320, cage - 44.0)), 46.0 * k, Color(1.0, 0.8, 0.45, (0.20 + 0.03 * sin(t * 9.0)) * bright))
	if king and float(d.flow) < cam + 360.0 / k: over.draw_texture_rect_region(DB.t("ui/cut_flow"), Rect2(on(Vector2(320.0 - 320.0 / k, float(d.flow))), Vector2(640, 400.0 * k)), Rect2(320.0 - 320.0 / k, 0, 640.0 / k, 400), Color(1, 1, 1, (0.72 + 0.28 * sin(t * 2.3)) * (1.0 - dim * 0.4)))
	for i in 54:                                                          # dust, only below the street; and what he took, on its way up again
		var x := fposmod(float(i * 137) + sin(t * 0.4 + i) * 9.0, 640.0); var up: float = 6.0 + float(i % 5) * 3.0 + rise * (70.0 + float(i % 7) * 26.0); var y := fposmod(float(i * 211) - t * up - cam * k, 380.0) - 10.0
		if y / k + cam < float(d.top) + 14.0: continue
		var a := (0.16 + 0.12 * sin(t * 1.3 + i)) * bright; var c: Color = [Color("ffe6a8"), Color("8cf0a0"), Color("9cc8ff"), Color("e0b8ff")][i % 4] if rise > 0.0 else Color("ffe6c0"); var s: float = (2.0 if i % 3 == 0 else 1.0) * (1.0 + rise)
		over.draw_rect(Rect2(roundf(x), roundf(y), s, s * (1.0 + rise * 2.0)), Color(c, minf(1.0, a * (1.0 + rise * 2.5))))
		if rise > 0.0 and i % 3 == 0: _glow(Vector2(x, y), 14.0, Color(c, 0.35 * rise))
