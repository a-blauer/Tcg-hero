class_name StationView
extends Control
## The hands-on part of a workstation: a small scene you operate with the mouse.
## Every station has its own scene, moving to the pace of the staff who work it. There is nothing to click on the beat:
## stations run themselves.

signal pressed_card(card: Dictionary)

const SW := 320.0             # the work scene itself
const SH := 132.0
const W := 344.0              # the whole panel: recipe strip, scene, progress bar, and a line saying what to do
const H := 182.0
const OFF := Vector2(12, 20)
var hud
var b := {}
var mode := ""
var t := 0.0
var work := 0.0
var held := false
var last := Vector2.ZERO
var pops := []
var seen := {}
var mouse := Vector2(160, 70)   # tracked from input events, so real and injected input behave the same
var parts := []            # tiny particles: [pos, vel, life, colour]
var note := ""
var note_t := 0.0
var active_t := 0.0
var target := Vector2(160, 70)
var ring := 1.0
var plots := []
var fill := 0.0
var lever := 0.0
var sel := {}
var sel_creature := false
var strikes := -1
var good := 0
var walkers := []

func _init(h, building: Dictionary, m: String) -> void:
	hud = h; b = building; mode = m; custom_minimum_size = Vector2(W, H); clip_contents = true
	for i in 8: plots.append(randf())

var kick := 0.0            # 1 at each stroke of the work, falling to 0: drives the scene's motion
var pulse := 0.0           # time since the staff's last stroke
var hone_t := 0.0          # the grindstone is turning
var pressing := {}         # the creature lending its mark right now
var leaving := {}          # the one that has just finished, on its way out: {sp, v, t}
var press_t := 0.0

func working() -> bool:
	## Is someone on the staff at work here right now? Stations run themselves; there is nothing to do by hand.
	return DB.BUILDINGS[b.type].kind in ["prod", "recipe", "press"] and b.get("on", true) and G.staffed.has(int(b.uid)) and (mode == "press" or blocked() == "")

func _process(dt: float) -> void:
	t += dt; note_t -= dt; hone_t = max(0.0, hone_t - dt); kick = max(0.0, kick - dt * 3.2)
	if working() and mode != "press":                    # the scene moves to the staff's own steady pace
		pulse += dt
		if pulse >= 1.1:
			pulse = 0.0; kick = 1.0; work = fmod(work + 0.25, 1.0)
			if mode == "pick": target = Vector2(randf_range(110, 210), randf_range(52, 84))
	for p in parts: p[0] += p[1] * dt; p[1].y += 220.0 * dt; p[2] -= dt
	parts = parts.filter(func(p): return p[2] > 0.0)
	for p in pops: p[1] += dt
	pops = pops.filter(func(p): return p[1] < 1.4)
	for k in _recipe()[1]:
		if seen.has(k) and G.count(k) > int(seen[k]): pops.append(["+%d %s" % [G.count(k) - int(seen[k]), String(DB.ITEMS[k][0]).to_lower()], 0.0])
		seen[k] = G.count(k)
	if mode == "dip": fill = kick
	if mode == "plots":
		for i in plots.size(): plots[i] = min(1.0, plots[i] + dt * (0.07 + 0.012 * i))
		if kick > 0.9:
			for i in plots.size():
				if plots[i] >= 1.0: plots[i] = 0.0; break
	if not leaving.is_empty():
		leaving.t = float(leaving.t) + dt
		if float(leaving.t) > 1.3: leaving = {}
	var m := mouse
	match mode:
		"counter":
			if walkers.size() < 2 and randf() < dt * 0.45 and G.state.cards.any(func(c): return c.get("stall", false)):
				walkers.append({"x": -20.0, "stop": randf_range(90, 230), "wait": 3.5, "skin": ["a", "b", "c", "d"][randi() % 4]})
			for w in walkers:
				if w.x < w.stop: w.x += 46.0 * dt
				elif w.wait > 0.0: w.wait -= dt
				else: w.x += 46.0 * dt
			walkers = walkers.filter(func(w): return w.x < SW + 30.0)
	queue_redraw()

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouse: mouse = e.position - OFF

func hone() -> void:
	## The stone turns for a moment and the edge is done.
	hone_t = 1.4; kick = 1.0; note = "Honed"; note_t = 1.4; Sfx.play("mine", 0.6, 0.08)

# ------------------------------------------------------------------ drawing
func _bevel(r: Rect2, c: Color) -> void:
	draw_rect(r, c); draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), c.lightened(0.25)); draw_rect(Rect2(r.position, Vector2(1, r.size.y)), c.lightened(0.15))
	draw_rect(Rect2(r.position.x, r.end.y - 1, r.size.x, 1), c.darkened(0.3)); draw_rect(Rect2(r.end.x - 1, r.position.y, 1, r.size.y), c.darkened(0.25))

func _planks(r: Rect2, c: Color) -> void:
	_bevel(r, c)
	for x in range(int(r.position.x) + 12, int(r.end.x), 12): draw_rect(Rect2(x, r.position.y + 1, 1, r.size.y - 2), c.darkened(0.2))

func _gauge(x: float, value: float, lo: float, hi: float) -> void:
	_bevel(Rect2(x, 16, 12, 100), Color("2a2028")); draw_rect(Rect2(x + 2, 114 - hi * 96, 8, (hi - lo) * 96), Color("4aa03c"))
	draw_rect(Rect2(x - 2, 113 - clampf(value, 0, 1) * 96, 16, 2), Color("fff6d0"))

func _sprite(tex: Texture2D, region: Rect2, pos: Vector2, flip := false, scale_ := 1.0) -> void:
	var size := region.size * scale_
	draw_texture_rect_region(tex, Rect2(pos - Vector2(size.x / 2, size.y) + (Vector2(size.x, 0) if flip else Vector2.ZERO), Vector2(-size.x if flip else size.x, size.y)), region)

func _backdrop() -> void:
	## Where the work happens: the back room, with boarded walls and a window. Only the trap line is out under open sky.
	var horizon: float = -1.0
	if horizon > 0.0:
		draw_rect(Rect2(1, 1, SW - 2, horizon), Color("8ec8e8")); draw_rect(Rect2(1, horizon - 16, SW - 2, 16), Color("b8e0f0"))
		for i in 9:
			var x := 10.0 + i * 38.0 + (i % 3) * 5.0; var hgt: float = min(horizon - 4.0, 26.0 + (i * 7 % 5) * 5.0)
			draw_colored_polygon(PackedVector2Array([Vector2(x - 14, horizon), Vector2(x, horizon - hgt), Vector2(x + 14, horizon)]), Color("3f7a46"))
			draw_colored_polygon(PackedVector2Array([Vector2(x - 9, horizon - hgt * 0.45), Vector2(x, horizon - hgt - 5.0), Vector2(x + 9, horizon - hgt * 0.45)]), Color("4f9058"))
		draw_rect(Rect2(1, horizon, SW - 2, SH - horizon - 1), Color("6cb04e")); draw_rect(Rect2(1, max(horizon + 8.0, 96.0), SW - 2, SH - max(horizon + 8.0, 96.0) - 1), Color("8a6a48") if mode in ["saw", "pick", "plots"] else Color("5fa046"))
		for i in 12: draw_rect(Rect2(8 + i * 27 + (i * 13 % 7), 102 + (i * 5 % 22), 6, 2), Color(0, 0, 0, 0.12))
		return
	draw_rect(Rect2(1, 1, SW - 2, 95), Color("4a3c44"))
	for x in range(1, int(SW), 20): draw_rect(Rect2(x, 1, 1, 95), Color("3e3238")); draw_rect(Rect2(x + 1, 1, 1, 95), Color("56464e"))
	draw_rect(Rect2(1, 91, SW - 2, 5), Color("2e2428"))
	var wx: float = {"press": -1.0, "counter": -1.0, "plots": -1.0, "dip": 14.0, "stir": 14.0, "pump": 14.0, "hammer": 262.0, "saw": 270.0, "pick": 270.0}.get(mode, 14.0)
	if wx >= 0.0:
		_bevel(Rect2(wx, 8, 36, 30), Color("5a4030")); draw_rect(Rect2(wx + 3, 11, 30, 24), Color("a8d8f0")); draw_rect(Rect2(wx + 3, 25, 30, 10), Color("8ecf80")); draw_rect(Rect2(wx + 17, 11, 2, 24), Color("5a4030")); draw_rect(Rect2(wx + 3, 22, 30, 2), Color("5a4030"))
		draw_colored_polygon(PackedVector2Array([Vector2(wx + 3, 36), Vector2(wx + 33, 36), Vector2(wx + 70, 96), Vector2(wx + 22, 96)]), Color(1, 1, 0.85, 0.06))
	draw_rect(Rect2(1, 96, SW - 2, SH - 97), Color("6a5440"))
	for y in [106, 118]: draw_rect(Rect2(1, y, SW - 2, 1), Color("54402e"))
	for i in 7: draw_rect(Rect2(20 + i * 46 + (i % 2) * 14, 96 + (i % 3) * 11, 1, 10), Color("54402e"))

func _scene() -> void:
	draw_rect(Rect2(0, 0, SW, SH), Color("241a16")); _backdrop()
	var f: Font = DB.fonts["Jersey10-Regular"]
	match mode:
		"saw":
			# a bench, a delivery crate on it, boards stacked beside, and a crowbar under the lid
			_planks(Rect2(50, 96, 190, 8), Color("7a5636")); draw_rect(Rect2(64, 104, 6, 24), Color("5a4030")); draw_rect(Rect2(220, 104, 6, 24), Color("5a4030"))
			var lift := work * 22.0 + kick * 6.0
			_bevel(Rect2(96, 52, 96, 44), Color("c8a468"))
			for k in 4: draw_rect(Rect2(96, 52 + k * 11, 96, 1), Color("9a7444"))
			for k in [108, 178]: draw_rect(Rect2(k, 52, 3, 44), Color("8a6a3a"))
			draw_rect(Rect2(126, 64, 36, 16), Color("f6f0e0")); draw_rect(Rect2(130, 68, 12, 8), Color("c0392b")); draw_rect(Rect2(146, 68, 12, 8), Color("3a6ad0"))       # the supplier's stencil: two cards
			draw_colored_polygon(PackedVector2Array([Vector2(92, 52), Vector2(196, 52 - lift), Vector2(196, 46 - lift), Vector2(92, 46)]), Color("d8b478"))               # the lid, coming up at one end
			draw_colored_polygon(PackedVector2Array([Vector2(92, 46), Vector2(196, 46 - lift), Vector2(196, 44 - lift), Vector2(92, 44)]), Color("f0d098"))
			var tip := Vector2(196, 50 - lift * 0.5); var hand := tip + Vector2(46, -20 + sin(kick * 9.0) * 14.0 * kick + 10.0 * kick)
			draw_line(tip, hand, Color("2a2028"), 5.0); draw_line(tip, hand, Color("8a96a8"), 3.0); draw_line(tip, tip + Vector2(-7, 3), Color("8a96a8"), 3.0)
			for k in int(1 + G.count("wood") % 5): _bevel(Rect2(234, 88 - k * 7, 60, 7), Color("e0c08a"))
		"pick":
			# a sorting table heaped with blimp ballast; a tray for stone, a tin for the ore that turns up
			_planks(Rect2(20, 92, 280, 8), Color("7a5636")); draw_rect(Rect2(34, 100, 6, 28), Color("5a4030")); draw_rect(Rect2(280, 100, 6, 28), Color("5a4030"))
			for r in [[36, 44, 84, 48], [112, 30, 104, 62], [208, 48, 78, 44]]: _bevel(Rect2(r[0], r[1], r[2], r[3]), Color("8a8a92"))
			for r in [[48, 56, 30, 3], [140, 60, 40, 3], [226, 70, 34, 3], [70, 78, 24, 3], [150, 44, 20, 2]]: draw_rect(Rect2(r[0], r[1], r[2], r[3]), Color("6a6a72"))
			for k in 6: draw_circle(Vector2(44 + k * 46 + (k % 2) * 9, 90), 4.0 + (k % 3), Color("7a7a84"))
			draw_circle(Vector2(196, 88), 3.0, Color("c88a48")); draw_circle(Vector2(195, 87), 1.0, Color("ffd8a0"))
			draw_line(target + Vector2(-7, -5), target + Vector2(0, 2), Color("2a2028"), 2.0); draw_line(target + Vector2(0, 2), target + Vector2(6, -3), Color("2a2028"), 2.0); draw_line(target + Vector2(0, 2), target + Vector2(-2, 9), Color("2a2028"), 2.0)
		"pump":
			draw_rect(Rect2(1, 96, SW - 2, SH - 97), Color("4a4048"))
			_bevel(Rect2(124, 86, 72, 14), Color("4a4a52")); draw_circle(Vector2(160, 66), 34, Color("3a3a44")); draw_circle(Vector2(160, 62), 28, Color("5a4a8a") if b.type == "alchemist" else (Color("c88a4a") if b.type == "kitchen" else Color("8a7a5a")))
			for i in 5: draw_circle(Vector2(142 + i * 9, 58 + sin(t * 3.0 + i) * 4.0), 2.0 + fmod(t + i * 0.3, 1.0) * 2.0, Color(1, 1, 1, 0.35))
			pass
			for i in 3: draw_rect(Rect2(150 + i * 8, 100 + (int(t * 8.0 + i) % 3), 4, 8), Color("ff8a2a"))
		"plots":
			draw_rect(Rect2(60, 2, 200, 12), Color("a8d8f0")); draw_rect(Rect2(60, 2, 200, 1), Color("5a4030")); draw_rect(Rect2(60, 13, 200, 1), Color("5a4030"))       # the skylight
			for k in 5: draw_rect(Rect2(60 + k * 50, 2, 2, 12), Color("5a4030"))
			draw_colored_polygon(PackedVector2Array([Vector2(60, 14), Vector2(260, 14), Vector2(310, 130), Vector2(10, 130)]), Color(1, 1, 0.85, 0.07))
			for i in 8:
				var px := 20.0 + (i % 4) * 70.0; var py := 22.0 + (i / 4) * 52.0; var g: float = plots[i]
				_bevel(Rect2(px, py, 62, 46), Color("6e4c34"))
				for r in 3: draw_rect(Rect2(px + 4, py + 10 + r * 12, 54, 2), Color("52382a"))
				for k in 4:
					var cx := px + 10 + k * 14.0; var hgt := 4.0 + g * 22.0
					draw_rect(Rect2(cx, py + 40 - hgt, 2, hgt), Color("5aa048"))
					if g > 0.4: draw_rect(Rect2(cx - 3, py + 40 - hgt * 0.7, 8, 2), Color("4a8a3e"))
					if g >= 1.0: draw_rect(Rect2(cx - 2, py + 36 - hgt, 6, 6), Color("f0c040") if int(t * 3.0 + k) % 4 else Color("fff0a8"))
		"dip":
			_bevel(Rect2(60, 70, 170, 46), Color("7a5636")); draw_rect(Rect2(66, 74, 158, 16), Color("d8d0b8")); draw_rect(Rect2(66, 74 + sin(t * 2.0) * 1.0, 158, 2), Color("f0e8d0"))
			var fy = 30.0 + min(fill, 1.0) * 44.0
			draw_rect(Rect2(143, 8, 4, fy - 8), Color("5a4030")); _bevel(Rect2(96, fy, 98, 12), Color("a8824e")); draw_rect(Rect2(100, fy + 3, 90, 6), Color("f6f0e0") if fill > 0.35 else Color("3a3240"))
		"stir":
			draw_circle(Vector2(160, 70), 58, Color("5a4030")); draw_circle(Vector2(160, 70), 52, Color("7a5636")); draw_circle(Vector2(160, 70), 46, Color("3a2a6a"))
			for i in 4: draw_arc(Vector2(160, 70), 12.0 + i * 9.0, t * (1.5 + i * 0.3) + work * TAU, t * (1.5 + i * 0.3) + work * TAU + 2.2, 16, Color("6a5ab0"), 2.0)
			var a := t * 1.4 + work * TAU + kick * 2.0
			draw_line(Vector2(160, 70) + Vector2.RIGHT.rotated(a) * 8.0, Vector2(160, 70) + Vector2.RIGHT.rotated(a) * 66.0, Color("c8a868"), 4.0)
			draw_arc(Vector2(160, 70), 64, -PI / 2, -PI / 2 + work * TAU, 40, Color("4aa03c"), 3.0)
		"press":
			_bevel(Rect2(40, 104, 150, 14), Color("5a4030")); _bevel(Rect2(54, 92, 122, 12), Color("6a6a72"))
			draw_rect(Rect2(48, 18, 8, 86), Color("4a4a52")); draw_rect(Rect2(174, 18, 8, 86), Color("4a4a52")); _bevel(Rect2(44, 12, 142, 10), Color("6a6a72"))
			var py := 24.0 + lever * 44.0
			draw_rect(Rect2(110, 22, 10, py - 22), Color("8a8a92")); _bevel(Rect2(66, py, 98, 12), Color("9a9aa2"))
			if not sel.is_empty() or not pressing.is_empty(): _bevel(Rect2(88, 82, 54, 10), Color("f6f0e0"))         # the blank card on the bed
			# the guest stands beside the press with a paw on the paper; only the paper goes under the plate
			if not sel.is_empty(): DB.draw_creature(self, sel.sp, int(sel.v), 0, Rect2(2, 84 + sin(t * 5.0) * 1.0, 44, 42), Color.WHITE, false, 2)
			if not leaving.is_empty():
				var lt := float(leaving.t); DB.draw_creature(self, leaving.sp, int(leaving.v), 0, Rect2(2 - lt * 46.0, 84 - absf(sin(lt * 9.0)) * 5.0, 44, 42), Color(1, 1, 1, clampf(1.4 - lt * 1.2, 0.0, 1.0)), true, 2)
			# a flywheel that turns while the press is working, and the stack of blanks waiting beside it
			var wa := t * (7.0 if not pressing.is_empty() else 0.6); var wc := Vector2(236, 66)
			draw_circle(wc, 19.0, Color("2a2028")); draw_circle(wc, 17.0, Color("7a5636")); draw_circle(wc, 12.0, Color("3a3038")); draw_circle(wc, 4.0, Color("c8a050"))
			for i in 4: draw_line(wc, wc + Vector2.RIGHT.rotated(wa + i * PI / 2.0) * 16.0, Color("c8a050"), 2.0)
			draw_line(Vector2(182, 40), wc + Vector2(-17, -6), Color("4a4a52"), 2.0); draw_line(Vector2(182, 52), wc + Vector2(-17, 6), Color("4a4a52"), 2.0)
			var nb: int = min(8, G.count("blank_card"))
			for i in nb: _bevel(Rect2(270, 100 - i * 3, 30, 4), Color("f6f0e0"))
			draw_string(f, Vector2(250, 126), "%d blank" % G.count("blank_card"), HORIZONTAL_ALIGNMENT_CENTER, 70, 16, Color("fff6d0"))
		"hammer":
			# a treadle grindstone with a blade laid across it, and the rack of weapons behind
			for k in 4:
				var rx := 40.0 + k * 22.0; draw_rect(Rect2(rx, 40, 3, 36), Color("c8d0d8")); draw_rect(Rect2(rx - 3, 76, 9, 2), Color("e8b230")); draw_rect(Rect2(rx, 78, 3, 8), [Color("8a5a34"), Color("c0392b"), Color("3a6ad0"), Color("3a6a48")][k])
			draw_rect(Rect2(30, 36, 100, 3), Color("5a4030"))
			draw_rect(Rect2(138, 74, 6, 52), Color("7a5636")); draw_rect(Rect2(196, 74, 6, 52), Color("7a5636")); draw_rect(Rect2(130, 122, 80, 5), Color("5a4030"))
			draw_circle(Vector2(170, 78), 30, Color("2a2028")); draw_circle(Vector2(170, 78), 28, Color("9a9aa2")); draw_circle(Vector2(170, 78), 22, Color("8a8a92")); draw_circle(Vector2(170, 78), 4, Color("4a4a52"))
			for k in 6: draw_line(Vector2(170, 78) + Vector2.RIGHT.rotated(t * (6.0 if hone_t > 0.0 else 0.6) + k * TAU / 6.0) * 8.0, Vector2(170, 78) + Vector2.RIGHT.rotated(t * (6.0 if hone_t > 0.0 else 0.6) + k * TAU / 6.0) * 20.0, Color("7a7a84"), 1.0)
			draw_colored_polygon(PackedVector2Array([Vector2(150, 46), Vector2(254, 34), Vector2(262, 37), Vector2(152, 52)]), Color("c8d4e0") if hone_t <= 0.0 else Color("e8f0f8")); draw_rect(Rect2(252, 30, 5, 14), Color("e8b230")); draw_rect(Rect2(257, 33, 20, 6), Color("8a5a34"))
			if hone_t > 0.0:
				for k in 5: draw_rect(Rect2(150 - k * 6 - fmod(t * 60.0 + k * 9.0, 22.0), 50 + fmod(t * 40.0 + k * 7.0, 16.0), 2, 2), Color("ffe08a") if k % 2 == 0 else Color("ff8a2a"))
		"counter":
			for w in walkers: _sprite(DB.t("actors/villager_" + w.skin), Rect2(((2 + int(t * 9.0) % 6) if (w.x < w.stop or w.wait <= 0.0) else 0) * 32, 0, 32, 40), Vector2(w.x, 99))
			_planks(Rect2(20, 98, 280, 26), Color("a8824e")); _bevel(Rect2(16, 94, 288, 6), Color("c8a868"))
			var n := 0
			for c in G.state.cards:
				if c.get("stall", false) and n < 9:
					var z := int(DB.species[c.sp].size)
					_bevel(Rect2(28 + n * 30, 102, 22, 20), DB.RARITY_COL[c.v]); DB.draw_creature(self, c.sp, int(c.v), 0, Rect2(30 + n * 30, 103, 18, 18), Color.WHITE, false, 1); n += 1
			for i in 10: draw_rect(Rect2(10 + i * 30, 6, 30, 12), Color("c0392b") if i % 2 == 0 else Color("f0e8d8"))
		"hall":
			draw_rect(Rect2(1, 1, SW - 2, SH - 2), Color("f0e2c0")); draw_rect(Rect2(159, 6, 1, SH - 12), Color("d8c49c"))
			draw_string(DB.fonts["Jersey20-Regular"], Vector2(12, 24), G.state.town_name, HORIZONTAL_ALIGNMENT_LEFT, 140, 20, UIKit.INK)
			draw_string(f, Vector2(12, 38), "%s, level %d" % [G.tier_name(), G.state.hall_level], HORIZONTAL_ALIGNMENT_LEFT, 140, 16, UIKit.INK_SOFT)
			var rows := [["Staff", "%d of %d" % [G.hands(), G.pop_cap()]], ["Sign", "Open" if G.state.get("shop_open", false) else "Closed"], ["Posts filled", "%d of %d" % [G.staffed.size() + (1 if G.clerk() else 0), G.jobs() + 1]], ["Appeal", "%d" % G.prosperity()], ["Food", "%d%s" % [G.count("food"), "  hungry" if G.hungry else ""]], ["Buildings", "%d" % G.state.buildings.size()], ["Floor tiles", "%d" % G.state.roads.size()]]
			for i in rows.size():
				draw_string(f, Vector2(12, 56 + i * 12), rows[i][0], HORIZONTAL_ALIGNMENT_LEFT, 80, 16, UIKit.INK_SOFT); draw_string(f, Vector2(12, 56 + i * 12), rows[i][1], HORIZONTAL_ALIGNMENT_RIGHT, 138, 16, UIKit.INK)
			draw_string(f, Vector2(168, 20), "Shop at a glance", HORIZONTAL_ALIGNMENT_LEFT, 140, 16, UIKit.INK_SOFT)
			var kinds := {}
			for bb in G.state.buildings: kinds[bb.type] = int(kinds.get(bb.type, 0)) + 1
			var i := 0
			for k in kinds:
				if i >= 16: break
				var tex := DB.building_tex(k); var cell := Rect2(168 + (i % 4) * 36, 26 + (i / 4) * 26, 32, 22)
				draw_texture_rect(tex, Rect2(cell.position + Vector2(4, 0), Vector2(22.0 * tex.get_width() / max(1.0, tex.get_height()), 22).min(Vector2(30, 22))), false)
				draw_string(f, cell.position + Vector2(22, 22), str(kinds[k]), HORIZONTAL_ALIGNMENT_LEFT, 20, 16, UIKit.INK); i += 1
	for p in parts: draw_rect(Rect2(p[0], Vector2(2, 2)), Color(p[3], clampf(p[2] * 2.0, 0.0, 1.0)))

# ------------------------------------------------------------------ the panel around the scene
func _recipe() -> Array:
	## What this station uses and what it makes, as [uses, makes].
	var d: Dictionary = DB.BUILDINGS[b.type]
	match String(d.kind):
		"prod":
			var uses := {}
			if d.has("in"): uses = d["in"]
			elif d.has("in_any"):
				uses = d.in_any[0]
				for o in d.in_any:
					if G.can_pay(o): uses = o; break
			return [uses, d.out]
		"recipe":
			var rc: Dictionary = d.recipes[clampi(int(b.get("recipe", 0)), 0, d.recipes.size() - 1)]; return [rc["in"], rc.out]
		"press": return [{"paper": 1, "ink": 1}, {"blank_card": 1}]
	return [{}, {}]

func blocked() -> String:
	## Why nothing is coming out, in plain words, or "" if all is well.
	var r := _recipe(); var cap := G.item_cap()
	for k in r[1]:
		if G.count(k) >= cap: return "Storage is full: %d of %d %s. Add Stock Shelves." % [G.count(k), cap, String(DB.ITEMS[k][0]).to_lower()]
	for k in r[0]:
		if G.count(k) < int(r[0][k]): return "Needs %d %s. You have %d." % [r[0][k], String(DB.ITEMS[k][0]).to_lower(), G.count(k)]
	return ""

func _worker() -> Array:
	var d: Dictionary = DB.BUILDINGS[b.type]
	if not (d.kind in ["prod", "press", "stall", "recipe"]): return []
	if not b.get("on", true): return ["Switched off", Color("8a8090")]
	if not G.staffed.has(int(b.uid)): return ["No staff", Color("c8a060")]
	return ["Hungry: half speed", Color("e8a040")] if G.hungry else ["Staffed", Color("7ad06a")]

func coach() -> String:
	## One line saying what is going on here. Nothing at a station needs doing by hand.
	var bl := blocked(); var d: Dictionary = DB.BUILDINGS[b.type]
	match mode:
		"press":
			if G.state.get("packs", []).is_empty(): return "No sealed essence. Enemies on the islands carry it."
			if G.count("blank_card") < 1: return "No blank cards. Use Press a blank, below."
			return "Open a sealed essence below."
		"hammer": return "Choose a weapon below to buy it or hone it."
		"counter":
			if not G.state.cards.any(func(c): return c.get("stall", false)): return "Stock cards below. With the sign on OPEN, customers bring them to the counter."
			return "Customers pick from this case and queue at the counter to pay."
	if d.kind in ["prod", "recipe"]:
		if not b.get("on", true): return "Switched off."
		if not G.staffed.has(int(b.uid)): return "Nobody is posted here. Choose someone on the Staff screen."
		if bl != "": return bl
		return "Your staff are at work here."
	return ""

func _cue(pos: Vector2, text: String, col := Color("fff6d0")) -> void:
	var f: Font = DB.fonts["Jersey10-Regular"]
	draw_string_outline(f, pos + Vector2(-80, 0), text, HORIZONTAL_ALIGNMENT_CENTER, 160, 16, 3, Color("1a1220")); draw_string(f, pos + Vector2(-80, 0), text, HORIZONTAL_ALIGNMENT_CENTER, 160, 16, col)

func _overlay() -> void:
	## What the press is about to make.
	var f: Font = DB.fonts["Jersey10-Regular"]; var big: Font = DB.fonts["Jersey15-Regular"]
	if mode == "press":
		if not sel.is_empty():
			var v := G.value_of(sel, "pedigree" if int(sel.get("gen", 0)) > 0 else "living")
			draw_rect(Rect2(196, 2, 122, 28), Color(0.1, 0.07, 0.12, 0.8))
			draw_string(f, Vector2(200, 13), G.inst_name(sel), HORIZONTAL_ALIGNMENT_LEFT, 116, 16, DB.RARITY_COL[int(sel.v)].lightened(0.3))
			draw_string(f, Vector2(200, 25), "about %d gold" % v, HORIZONTAL_ALIGNMENT_LEFT, 116, 16, Color("ffe08a"))
		return

func _draw() -> void:
	var f: Font = DB.fonts["Jersey10-Regular"]
	draw_rect(Rect2(0, 0, W, H), Color("1a1220")); draw_rect(Rect2(1, 1, W - 2, H - 2), Color("2a2030"))
	if mode == "hall":
		draw_set_transform(Vector2(12, 25)); _scene(); draw_set_transform(Vector2.ZERO); return
	# what goes in and what comes out, with what you have
	var r := _recipe(); var x := 6.0; var cap := G.item_cap()
	if not r[1].is_empty():
		if not r[0].is_empty():
			draw_string(f, Vector2(x, 14), "Uses", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("a898b8")); x += 28.0
			for k in r[0]:
				draw_texture_rect(DB.icon(k), Rect2(x, 3, 14, 14), false); var short: bool = G.count(k) < int(r[0][k]); var txt := ("%d (have %d)" if r[0].size() < 2 else "%d (%d)") % [r[0][k], G.count(k)]
				draw_string(f, Vector2(x + 15, 14), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("ff8070") if short else Color("fff0c0")); x += 19.0 + f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		draw_string(f, Vector2(x, 14), "Makes", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("a898b8")); x += 34.0
		for k in r[1]:
			draw_texture_rect(DB.icon(k), Rect2(x, 3, 14, 14), false); var full: bool = G.count(k) >= cap; var txt2 := "%d (have %d)" % [r[1][k], G.count(k)]
			draw_string(f, Vector2(x + 15, 14), txt2, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("ff8070") if full else Color("fff0c0")); x += 19.0 + f.get_string_size(txt2, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	else:
		var line: String = {"hammer": "Honing a weapon adds 18% damage.", "counter": "Stocked: %d cards.   Earned here: %d gold." % [G.state.cards.filter(func(c): return c.get("stall", false)).size(), int(b.get("sold", 0))]}.get(mode, "")
		draw_string(f, Vector2(6, 14), line, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("fff0c0"))
	draw_set_transform(OFF); _scene(); _overlay(); draw_set_transform(Vector2.ZERO)
	# progress toward the next batch
	var d: Dictionary = DB.BUILDINGS[b.type]; var by := OFF.y + SH + 2.0
	if d.kind in ["prod", "recipe", "press", "stall"]:
		var pr = clampf(float(b.get("prog", 0.0)), 0.0, 1.0); var bl := blocked()
		draw_rect(Rect2(6, by, W - 12, 11), Color("1a1220")); draw_rect(Rect2(7, by + 1, (W - 14) * pr, 9), Color("b85a3a") if (bl != "" and pr >= 1.0) else Color("4aa03c"))
		for i in range(1, 4): draw_rect(Rect2(6 + (W - 12) * i / 4.0, by, 1, 11), Color(0, 0, 0, 0.35))
		var label := "Next batch: %d%%" % int(pr * 100.0)
		if mode == "counter": label = "Next sale by the clerk: %d%%" % int(pr * 100.0)
		elif bl != "" and pr >= 1.0: label = "Ready, but held up"
		draw_string(f, Vector2(6, by + 10), label, HORIZONTAL_ALIGNMENT_CENTER, W - 12, 16, Color.WHITE)
	for p in pops:
		var a := clampf(1.4 - p[1], 0.0, 1.0)
		draw_string_outline(f, Vector2(0, by + 4 - p[1] * 26.0), p[0], HORIZONTAL_ALIGNMENT_CENTER, W, 16, 3, Color(0.1, 0.07, 0.12, a)); draw_string(f, Vector2(0, by + 4 - p[1] * 26.0), p[0], HORIZONTAL_ALIGNMENT_CENTER, W, 16, Color(0.6, 1.0, 0.5, a))
	# one line that always says what to do, or what just happened
	draw_rect(Rect2(1, H - 17, W - 2, 16), Color("120d18"))
	if note_t > 0.0: draw_string(f, Vector2(0, H - 5), note, HORIZONTAL_ALIGNMENT_CENTER, W, 16, Color("ffe08a"))
	else: draw_string(f, Vector2(4, H - 5), coach(), HORIZONTAL_ALIGNMENT_CENTER, W - 8, 16, Color("fff0c0"))
