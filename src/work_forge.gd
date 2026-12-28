class_name WorkForge
extends WorkGame
## 0.88.0: gear made at the Crafting Table the way that kind of thing is really made. Every kind has its own steps:
##   a blade is heated to orange and hammered out to its outline, quenched at cherry red, ground along both edges, and has its guard set and grip wrapped;
##   a crossbow's stock is planed to the line with the grain, its bow mounted and strung onto the nut, and its trigger set against the nut;
##   leather is cut along the pattern, punched at the marks and stitched hole by hole;
##   plate is hammered down over a form, riveted at the marked points, and strapped;
##   a charm's stone is set and its rim pushed over, its bail soldered, and the piece polished;
##   tool heads are forged like a blade, then hafted and wedged flush.
## opts: {"kind": "blade" | "armor" | "tool", "type": the weapon kind, "slot": the gear slot, "grade": 1 to 6}.

const PLANS := {
	"blade": [["forge", "Hammer out the blade"], ["quench", "Cool the blade"], ["grind", "Grind both edges"], ["hilt", "Add the guard and grip"]],
	"crossbow": [["plane", "Plane the wood"], ["string", "String the bow"], ["trigger", "Set the trigger"]],
	"leather": [["cut", "Cut out the pattern"], ["punch", "Punch the stitch holes"], ["stitch", "Stitch the seam"]],
	"plate": [["shape", "Shape the plate"], ["rivet", "Rivet the plates"], ["strap", "Fasten the straps"]],
	"charm": [["set", "Set the stone"], ["solder", "Solder the loop"], ["polish", "Polish the piece"]],
	"tool": [["forge", "Hammer out the heads"], ["wedge", "Attach the handles"]],
	"bow": [["plane", "Plane the wood"], ["brace", "String the bow"]],      # 1.12.0: the five new kinds
	"axes": [["forge", "Hammer out an axe head"], ["wedge", "Attach both handles"]],
	"cannon": [["plane", "Plane the stock"], ["bands", "Hammer on the bands"]],
	"staff": [["plane", "Plane the wood"], ["set", "Set the crystal"], ["polish", "Polish the crystal"]],
}
const METAL := [Color("a6a8b6"), Color("a6a8b6"), Color("b6bec8"), Color("8ea4c0"), Color("98e0e6"), Color("68c898"), Color("c2a6f6")]
const STONE := [Color("e05a4a"), Color("58c060"), Color("e05a4a"), Color("4a7ae0"), Color("bff4ff"), Color("3ad88a"), Color("b07af0")]
const LEATHER := Color("b07c48")
const SURF := 226.0                      # the bench top, seen from the side
const CY := 154.0                        # the middle of the piece on the anvil
const FAST := 260.0                      # faster than this and a stone, knife or cloth skips
const WATER := 172.0                     # the top of the water in the trough

var make := "blade"             # which plan: blade, crossbow, leather, plate, charm, tool
var wtype := "sword"
var slot := "body"
var grade := 2
var sid := ""                   # the step in hand
var ph := 0                     # a step's own phases
var t_ph := 0.0                 # how long this phase has been going
var run := 0.0                  # how far the hand went this frame, and how fast it is going
var pace := 0.0
var skip_t := 0.0
var sparks := []                # [pos, vel, age, color]

# ---- the hammer, shared by every step that strikes something
var power := 0.0
var raising := false
var swing := 0.0
var last_p := 0.0
var hx := 200.0
var hy := 150.0
var aim := -1
var spots := []                 # what is to be struck in this step
var misses := 0
var ring_t := 0.0
var green := Vector2(-1, 0)     # 1.24.0: the green on the hammer's gauge: how hard the blow should be, and how far off is still in it. It stays put while the hammer comes down

# ---- a blade or tool head: its shape, and how each struck spot came out
var shape := "sword"            # sword, greatsword, dagger, axe, pick
var pieces := {}                # shape -> {"L", "bx", "S", "spots"}
var heat := 0.0
var grip_len := 40.0

# ---- a line to follow (an edge, a pattern, a rim, a seam)
var path := PackedVector2Array()
var plen: Array = []
var pend := 0.0                 # where the line ends
var ps := 0.0                   # how far along it the hand has come
var tracing := false
var off := 0.0
var seen := 0.0
var fast := 0.0
var pass_sc: Array = []
var trail: Array = []           # where the tool went off the line

# ---- the rest of the steps' own state
var drag := -1                  # something picked up and carried
var grab_off := Vector2.ZERO
var obj := Vector2.ZERO         # where the carried thing is
var val := 0.0                  # the one number a step turns on: a heat, a pull, an angle, a depth
var vals: Array = []
var marks2: Array = []          # what was left behind: bands, holes, stitches, shavings
var cols: Array = []            # the stock's top, column by column
var gouge := 0.0
var tear := 0
var on_t := 0.0
var hold_t := 0.0
var done_t := -1.0              # the finished piece shown for a moment, and what it does
var holes: Array = []           # where the stitch holes were punched
var riv: Array = []             # the rivets as they were set

func begin() -> void:
	var k := String(opts.get("kind", "blade")); wtype = String(opts.get("type", "sword")); slot = String(opts.get("slot", "body")); grade = clampi(int(opts.get("grade", 2)), 1, 6)
	match k:
		"blade": make = {"crossbow": "crossbow", "bow": "bow", "axes": "axes", "cannon": "cannon", "staff": "staff", "wand": "staff"}.get(wtype, "blade")
		"armor": make = "charm" if slot == "charm" else ("leather" if grade <= 1 else "plate")
		"tool": make = "tool"
		_: make = k if PLANS.has(k) else "blade"
	if make == "blade" and not ["sword", "greatsword", "dagger"].has(wtype): wtype = "sword"
	if not DB.GEAR_SLOTS.has(slot): slot = "body"
	steps = []
	for s in PLANS[make]: steps.append(String(s[1]))
	tool_note = {"blade": "Hammer it when it is orange. Cool it when it is cherry red.", "crossbow": "Work with the grain, never against it.", "leather": "A sharp knife and a steady hand make a clean edge.",
		"plate": "Only hit the spots where the plate is raised.", "charm": "Use small, gentle movements.", "tool": "A wedge driven in flat keeps the head on its handle.",
		"bow": "Bend the bow slowly. The string goes in the notches.", "axes": "Both axes should weigh the same.", "cannon": "Tight bands keep the barrel from splitting.", "staff": "Handle the crystal gently."}[make]
	_start()

func _start() -> void:
	sid = String(PLANS[make][step][0]); ph = 0; t_ph = 0.0; spots = []; aim = -1; misses = 0; drag = -1; val = 0.0; vals = []; marks2 = []; tracing = false; raising = false; power = 0.0
	view = "top" if sid in ["grind", "hilt", "string", "cut", "punch", "stitch", "rivet", "strap", "set", "solder", "polish"] else "side"
	call("_begin_" + sid)

func _advance() -> void:
	## On to the next step, or the work is done.
	if step + 1 >= steps.size(): done_t = 0.0; say("Done."); wrap_up(1.2); return
	next_step(""); _start(); stepped.emit()

func _phase(new_hint: String) -> void: ph += 1; t_ph = 0.0; say(new_hint)
func _hammer_step() -> bool: return (sid == "forge" and ph == 1) or sid in ["shape", "rivet", "wedge", "bands"]

# ------------------------------------------------------------------ the hand
func press(p: Vector2) -> void:
	run = 0.0; pace = 0.0                                                                                  # how fast the hand came to the spot does not count against the stroke
	if _hammer_step():
		if swing <= 0.0: raising = true; power = 0.0
		return
	if has_method("_press_" + sid): call("_press_" + sid, p)
func release(p: Vector2) -> void:
	tracing = false
	if _hammer_step():
		if not raising: return
		raising = false
		if power < 0.08: power = 0.0; return                                                              # a touch, not a blow
		swing = 1.0; last_p = power; ring_t = 0.25; thump(1.5 + 3.0 * power); Sfx.play("anvil", 0.25 + 0.5 * power)
		for k in int(3 + 8 * power): sparks.append([Vector2(hx + rng.randf_range(-6, 6), hy - 2), Vector2(rng.randf_range(-70, 70), -rng.randf_range(30, 110)) * (0.5 + power), 0.0, _glow(1.0) if sid == "forge" else Color("ffe8a0")])
		call("_strike_" + sid, power); power = 0.0
		return
	if has_method("_release_" + sid): call("_release_" + sid, p)
func moved(p: Vector2, rel: Vector2) -> void:
	run += rel.length()
	if _hammer_step():
		if not raising and swing <= 0.0: call("_aim_" + sid, p)
		return
	if has_method("_moved_" + sid): call("_moved_" + sid, p, rel)

func tick(dt: float) -> void:
	t_ph += dt; skip_t = maxf(0.0, skip_t - dt); pace = lerpf(pace, run / maxf(0.001, dt), 0.4); run = 0.0
	if raising and held: power = minf(1.0, power + dt * 0.7)
	swing = maxf(0.0, swing - dt * 7.0); ring_t = maxf(0.0, ring_t - dt)
	for s in sparks.duplicate():
		s[2] += dt; s[1].y += 300.0 * dt; s[0] += s[1] * dt
		if s[2] > 0.55: sparks.erase(s)
	if done_t >= 0.0: done_t += dt
	if has_method("_tick_" + sid): call("_tick_" + sid, dt)

# ------------------------------------------------------------------ heat
static func _glow(h: float) -> Color:
	## The color of hot steel: dull red, cherry, orange, yellow, white. 0.92.0: one palette step to each heat, so hot metal glows in clean
	## bands rather than a smear of in-between colors.
	if h <= 0.08: return P("iron", 1)
	if h < 0.28: return P("ember", 1)
	if h < 0.45: return P("fire", 1)
	if h < 0.6: return P("ember", 2)
	if h < 0.74: return P("ember", 3)
	if h < 0.9: return P("fire", 4)
	return P("fire", 5)
func _heat_strip(x: float, y: float, h: float, v: float, want: float, tol: float, _name: String) -> void:
	## An upright strip of the colors steel goes through, coolest at the bottom, with the band to aim for and where it is now.
	## 0.92.0: in a brass case, with no label: its colors are the heats themselves.
	blk(x - 2, y - 2, 18, h + 4, "brass", 3); R(x, y, 14, h, P("ink", 0))
	for i in int(h - 2):
		R(x + 1, y + h - 2 - i, 12, 1, _glow(float(i) / (h - 3) * 1.1))
	var y0 := roundf(y + h - 2 - (want + tol) / 1.1 * (h - 3)); var y1 := roundf(y + h - 2 - (want - tol) / 1.1 * (h - 3)); var g := P("leaf", 5)
	R(x - 4, y0 - 2, 22, 2, g); R(x - 4, y1 + 1, 22, 2, g); R(x - 4, y0 - 2, 2, y1 - y0 + 5, g); R(x + 16, y0 - 2, 2, y1 - y0 + 5, g)
	var ny := roundf(clampf(y + h - 2 - v / 1.1 * (h - 3), y, y + h - 2)); var c := g if absf(v - want) <= tol else P("gold", 4)
	R(x - 7, ny - 1, 28, 3, P("ink", 0)); R(x - 6, ny, 26, 1, c)
	poly(PackedVector2Array([Vector2(x - 12, ny - 4), Vector2(x - 7, ny), Vector2(x - 12, ny + 4)]), c)

# ------------------------------------------------------------------ a blade or a tool head: its outline, and how wide it has been spread
func _new_piece(sh: String) -> void:
	shape = sh
	var L: float = {"dagger": 120.0, "sword": 186.0, "greatsword": 228.0, "axe": 92.0, "pick": 150.0}[sh]
	var ts: Array = {"dagger": [0.1, 0.34, 0.58, 0.8], "sword": [0.08, 0.27, 0.46, 0.65, 0.84], "greatsword": [0.07, 0.23, 0.39, 0.55, 0.71, 0.86], "axe": [0.5, 0.66, 0.82, 0.97], "pick": [0.2, 0.35, 0.65, 0.8]}[sh]
	var lo: float = {"axe": 3.2, "pick": 2.0}.get(sh, 2.0); var sp := []; var top := 0.0
	for t in ts:
		var w0 := lo + rng.randf_range(0.0, 1.2); sp.append({"t": float(t), "w0": w0, "w": w0, "want": 0.0, "done": false, "sc": 0.0}); top = maxf(top, _tgt(float(t), sh) - w0)
	var S := top / 0.88
	for s in sp:
		var tg := _tgt(float(s.t), sh); s.want = (tg - float(s.w0)) / S
		if float(s.want) < 0.24: s.want = 0.24; s.w0 = tg - 0.24 * S; s.w = s.w0                             # nothing so slight that any tap would do
	grip_len = {"dagger": 30.0, "sword": 40.0, "greatsword": 56.0}.get(sh, 0.0)
	var bx := 196.0 - (grip_len + L) / 2.0 + grip_len
	pieces[sh] = {"L": L, "bx": roundf(bx), "S": S, "spots": sp}
	spots = sp

func _tgt(t: float, sh := "") -> float:
	## The outline the piece is forged to: its half width at a point along it, 0 at the shoulder (or the poll) to 1 at the point (or the bit).
	if sh == "": sh = shape
	match sh:
		"dagger": return 0.6 + 6.0 * (1.0 + 0.3 * sin(t * PI * 1.4)) * (1.0 if t < 0.55 else pow(maxf(0.0, 1.0 - (t - 0.55) / 0.45), 0.8))
		"greatsword": return 0.6 + 10.0 * (1.0 - 0.1 * t) * (1.0 if t < 0.8 else pow(maxf(0.0, 1.0 - (t - 0.8) / 0.2), 0.85))
		"axe": return 7.0 if t < 0.3 else (5.5 if t < 0.45 else 5.5 + 10.5 * pow((t - 0.45) / 0.55, 1.6))
		"pick":
			var d := absf(t - 0.5); return 6.0 if d < 0.08 else 6.0 - 5.0 * pow((d - 0.08) / 0.42, 0.8)
	return 0.6 + 7.5 * (1.0 - 0.12 * t) * (1.0 if t < 0.76 else pow(maxf(0.0, 1.0 - (t - 0.76) / 0.24), 0.85))

func _hw(t: float, sh := "") -> float:
	## How wide the piece is now. Where it has been struck it follows the outline, off by as much as the blow was off; where it has not, it is still the bar.
	if sh == "": sh = shape
	var sp: Array = pieces[sh].spots; var pts := []                                                        # [t, the bar's width, how far off the outline, how far struck]
	for s in sp: pts.append([float(s.t), float(s.w0), float(s.w) - _tgt(float(s.t), sh) if s.done else 0.0, 1.0 if s.done else 0.0])
	match sh:
		"axe": pts.append([0.0, 7.0, 0.0, 1.0]); pts.append([0.36, 6.0, 0.0, 1.0])                         # the eye is forged around the haft hole from the start
		"pick": pts.append([0.5, 6.0, 0.0, 1.0])
	pts.sort_custom(func(a, b): return float(a[0]) < float(b[0]))
	var q: Array = pts[0]
	if t >= float(pts[-1][0]): q = pts[-1]
	elif t > float(pts[0][0]):
		for i in pts.size() - 1:
			if t <= float(pts[i + 1][0]):
				var u := (t - float(pts[i][0])) / maxf(0.001, float(pts[i + 1][0]) - float(pts[i][0])); q = []
				for k in 4: q.append(lerpf(float(pts[i][k]), float(pts[i + 1][k]), u))
				break
	return maxf(0.0, lerpf(float(q[1]), _tgt(t, sh) + float(q[2]), float(q[3])))

func _piece_draw(sh: String, x0: float, cy: float, hot: float, ground := [0.0, 0.0], tang := true, zs := 1.0) -> void:
	## The piece seen from above, a column at a time, `zs` times life size: hot and glowing, or bright metal with a fuller down its middle and
	## its edges ground. 0.92.0: in the steps of its own metal (_mat), outlined in the darkest of them, lit along the edge toward the lamp;
	## hot metal in the steps of the fire.
	var pc: Dictionary = pieces[sh]; var L := float(pc.L) * zs; var m := _mat(); var s := _ms(); var n := top_step(m)
	if tang and grip_len > 0.0:                                                                            # the tang the hilt goes over
		var tl := grip_len * zs; var th := roundf(2.5 * zs)
		if hot > 0.0: R(x0 - tl - 2, cy - th, tl + 3, th * 2.0, P("ember", 0)); R(x0 - tl - 1, cy - th + 1, tl + 1, th * 2.0 - 2.0, _glow(hot * 0.8))
		else: cylh(x0 - tl - 2, cy - th, tl + 3, th * 2.0, m, maxi(1, s - 1))
	for i in int(L) + 1:
		var t := float(i) / L; var w := roundf(_hw(t, sh) * zs); var x := x0 + i
		if w < 0.5: continue
		if hot > 0.0:
			var hh := hot * (0.96 + 0.04 * sin(t * 4.0 + age * 2.0))                                       # 0.92.9: hot metal lit like cold: its top a heat brighter, its foot a heat duller
			R(x, cy - w - 1, 1, 2 * w + 2, P("ember", 0)); R(x, cy - w, 1, 2 * w, _glow(hh))
			if w >= 2.0: R(x, cy - w, 1, maxf(1.0, roundf(w * 0.6)), _glow(minf(1.1, hh + 0.2))); R(x, cy + w - maxf(1.0, roundf(w * 0.4)), 1, maxf(1.0, roundf(w * 0.4)), _glow(maxf(0.1, hh - 0.18)))
			else: R(x, cy - w, 1, 1, _glow(minf(1.1, hh + 0.25)))
			if sh in ["sword", "greatsword"] and t > 0.03 and t < 0.7 and w >= 3.0: R(x, cy, 1, 1, _glow(maxf(0.1, hh - 0.18)))      # the fuller, a shade cooler
			continue
		R(x, cy - w - 1, 1, 2 * w + 2, P(m, 0)); R(x, cy - w, 1, 2 * w, P(m, s))
		R(x, cy - w, 1, maxf(1.0, w - 1), P(m, mini(s + 1, n))); R(x, cy + w - 1, 1, 1, P(m, maxi(s - 1, 1)))
		if sh in ["sword", "greatsword"] and t > 0.03 and t < 0.7: R(x, cy - 1, 1, 1, P(m, maxi(s - 1, 1))); R(x, cy, 1, 1, P(m, mini(s + 2, n)))      # the fuller
		if sh == "dagger" and t < 0.85: R(x, cy, 1, 1, P(m, maxi(s - 1, 1)))                                    # a dagger's ridge
		if sh == "axe" and t > 0.08 and t < 0.24: R(x, cy - roundf(3 * zs), 1, roundf(6 * zs), P("ink", 0))      # the eye the haft goes through
		if sh == "pick" and absf(t - 0.5) < 0.04: R(x, cy - roundf(3 * zs), 1, roundf(6 * zs), P("ink", 0))
		var bev := maxf(2.0, roundf(1.5 * zs))
		if t <= float(ground[0]) and w > bev: R(x, cy + w - bev - 1, 1, bev, _mat_hi())                     # a ground edge catches the light
		if t <= float(ground[1]) and w > bev: R(x, cy - w + 1, 1, bev, _mat_hi())
		_fleck(i, x, cy, w)
func _fleck(i: int, x: float, cy: float, w: float) -> void:
	## 0.92.0: what tells the metals apart up close: rust freckling iron, a glint running on steel and mithril, green crystal catching the
	## light in adamant, star points in starglass. A few pixels, always in the same places.
	if w < 2.0: return
	match grade:
		0, 1, 2:
			if (i * 37) % 31 == 0: R(x, cy + w - 2, 1, 1, P("rust", 1))
			if (i * 53) % 43 == 0: R(x, cy - w + 2, 1, 1, P("rust", 2))
		3, 4:
			if (i + int(age * 40.0)) % 97 < 2: R(x, cy - w + 1, 1, maxf(1.0, w - 2.0), P("foam", 1 if grade == 3 else 2))
		5:
			if (i * 41) % 23 == 0: R(x, cy - w + 1 + float((i * 7) % int(maxf(1.0, w))), 1, 1, P("magic_green", 3))
		6:
			if (i * 31) % 29 == 0 and (i + int(age * 3.0)) % 4 != 0: R(x, cy - roundf(w * 0.4), 1, 1, P("foam", 2))

func _outline_draw(sh: String, x0: float, cy: float) -> void:
	## The outline to forge to, dotted in gold.
	var L := float(pieces[sh].L)
	for i in range(0, int(L) + 1, 3):
		var w := roundf(_tgt(float(i) / L, sh)); R(x0 + i, cy - w - 2, 2, 1, P("gold", 4)); R(x0 + i, cy + w + 1, 2, 1, P("gold", 4))

# ------------------------------------------------------------------ the blade and the tool heads: heat, then hammer
func _begin_forge() -> void:
	_new_piece("axe" if make in ["tool", "axes"] else wtype); heat = 0.0; heads = 0
	say("Hold to keep the bar in the coals. Let go when it is orange.")
func _press_forge(_p: Vector2) -> void:
	if ph == 0: Sfx.play("grab", 0.4)
func _tick_forge(dt: float) -> void:
	if ph == 0:
		if held: heat = minf(1.15, heat + dt * 0.42)
		else: heat = maxf(0.0, heat - dt * 0.2)
		if held and int(age * 10.0) % 3 == 0 and rng.randf() < 0.5: sparks.append([Vector2(rng.randf_range(90, 170), 140), Vector2(rng.randf_range(-20, 20), -rng.randf_range(40, 90)), 0.0, Color("ffb040")])
func _release_forge(_p: Vector2) -> void:
	if ph != 0: return
	if heat < 0.3: return                                                                                  # barely warm: back in it
	var sc := near(heat, 0.7, 0.05 * ease, 0.22); mark("Heat", sc); Sfx.play("clack", 0.4)
	word(sc, "Orange heat", "A little cool" if heat < 0.7 else "A little hot", "Too cold to work" if heat < 0.7 else "Burnt", Vector2(150, 110))
	_phase("Hold and let go to spread each glowing mark to the outline.")
	heat = 0.72; hx = float(pieces[shape].bx) + 40.0; hy = CY
func _aim_forge(p: Vector2) -> void:
	var pc: Dictionary = pieces[shape]; hx = clampf(p.x, float(pc.bx), float(pc.bx) + float(pc.L)); hy = CY; aim = -1
	var best := 9.0
	for i in spots.size():
		var sx := float(pc.bx) + float(spots[i].t) * float(pc.L)
		if not spots[i].done and absf(sx - hx) < best: best = absf(sx - hx); aim = i
func _strike_forge(p: float) -> void:
	if aim < 0: misses += 1; pop("Missed the mark", Vector2(hx, CY - 24), RED); return
	var s: Dictionary = spots[aim]; var pc: Dictionary = pieces[shape]
	s.w = float(s.w0) + p * float(pc.S); s.sc = near(p, float(s.want), 0.06 * ease, 0.3); s.done = true
	word(float(s.sc), "On the line", "A little narrow" if p < float(s.want) else "A little wide", "Too narrow" if p < float(s.want) else "Spread too far", Vector2(hx, CY - 26)); aim = -1
	for k in spots:
		if not k.done: return
	var sum := 0.0
	for k in spots: sum += float(k.sc)
	var nm := "Hammering" if make not in ["tool", "axes"] else ("Axe head" if shape == "axe" else "Pick head")
	mark(nm, sum / float(spots.size()) - 0.08 * misses); misses = 0
	if make == "tool" and shape == "axe": _new_piece("pick"); say("Now the pick head. Spread each mark to the outline."); return
	_advance()

# ------------------------------------------------------------------ quench: plunge it straight down at cherry red
func _begin_quench() -> void:
	heat = 0.98; val = 90.0; obj = Vector2.ZERO; vals = [0.0, 0.0, -1.0]                                  # how high the blade is held; [drift, entry x, heat on entry]
	say("Hold the blade. Push it straight down when it is cherry red.")
func _press_quench(p: Vector2) -> void:
	if ph != 0: return
	var pc: Dictionary = pieces[shape]
	if p.x > float(pc.bx) - grip_len - 20 and p.x < float(pc.bx) + float(pc.L) + 10 and absf(p.y - val) < 30: drag = 0; grab_off = Vector2(p.x, p.y - val); Sfx.play("grab", 0.4)
func _moved_quench(p: Vector2, _rel: Vector2) -> void:
	if drag < 0 or not held: return
	var nv := clampf(p.y - grab_off.y, 60.0, 214.0); obj.x = clampf(p.x - grab_off.x, -30.0, 30.0)
	var bw := _tgt(0.1) + 1.0
	if float(vals[2]) < 0.0 and nv + bw >= WATER: vals[2] = heat; vals[1] = obj.x; Sfx.play("water", 0.6); _steam(14)
	if float(vals[2]) >= 0.0: vals[0] = maxf(float(vals[0]), absf(obj.x - float(vals[1])))
	if float(vals[2]) < 0.0: nv = maxf(nv, 60.0)
	val = nv
	if float(vals[2]) >= 0.0 and val - bw > WATER + 6.0: _quenched()
func _release_quench(_p: Vector2) -> void:
	if drag < 0: return
	drag = -1
	if float(vals[2]) >= 0.0: _quenched(); return
	heat = 0.98; val = 90.0; obj = Vector2.ZERO; say("Back in the fire. Push it down again at cherry red.")
func _tick_quench(dt: float) -> void:
	if drag >= 0 and float(vals[2]) < 0.0:
		heat = maxf(0.0, heat - dt * 0.26)
		if heat < 0.3: drag = -1; heat = 0.98; val = 90.0; obj = Vector2.ZERO; say("It cooled too much. Back in the fire, then try again.")
	elif float(vals[2]) >= 0.0: heat = maxf(0.0, heat - dt * 1.6)
	if float(vals[2]) >= 0.0 and rng.randf() < 0.3: _steam(1)
	if ph == 1 and t_ph > 0.9: _advance()                                                                  # a moment to see it hiss, then on
func _quenched() -> void:
	if ph > 0: return
	ph = 1; drag = -1; var tm := near(float(vals[2]), 0.55, 0.05 * ease, 0.2); var st := near(float(vals[0]), 0.0, 2.0 * ease, 14.0)
	var sc := 0.65 * tm + 0.35 * st; mark("Cooling", sc)
	var pc: Dictionary = pieces[shape]
	word(sc, "Hard and straight", "Too hot" if float(vals[2]) > 0.55 and tm < 0.85 else ("Too cool" if tm < 0.85 else "A little bent"), "Cracked" if float(vals[2]) > 0.55 else "Too soft", Vector2(float(pc.bx) + float(pc.L) / 2.0, WATER - 30))
	val = WATER + 22.0; _steam(20); t_ph = 0.0
func _steam(n: int) -> void:
	var pc: Dictionary = pieces[shape]
	for k in n: sparks.append([Vector2(float(pc.bx) + rng.randf() * float(pc.L) + obj.x, WATER - 2), Vector2(rng.randf_range(-12, 12), -rng.randf_range(20, 60)), 0.0, Color(0.9, 0.92, 0.95, 0.8)])

# ------------------------------------------------------------------ a line to follow, shared by the edges, the pattern, the rim and the seam
func _path_set(pts: PackedVector2Array, closed := false) -> void:
	## A closed line (a pattern, a rim) runs on a little past where it began, so a hand that closes the shape a touch off the line still finishes it.
	path = pts.duplicate(); plen = [0.0]; ps = 0.0; off = 0.0; seen = 0.0; fast = 0.0; trail = []
	for i in range(1, pts.size()): plen.append(float(plen[-1]) + pts[i - 1].distance_to(pts[i]))
	pend = float(plen[-1])
	if closed:
		for i in range(1, pts.size()):
			path.append(pts[i]); plen.append(float(plen[-1]) + pts[i - 1].distance_to(pts[i]))
			if float(plen[-1]) > pend + 24.0: break
func _path_total() -> float: return pend
func _path_at(s: float) -> Vector2:
	for i in range(1, path.size()):
		if s <= float(plen[i]): return path[i - 1].lerp(path[i], (s - float(plen[i - 1])) / maxf(0.001, float(plen[i]) - float(plen[i - 1])))
	return path[-1]
func _path_near(p: Vector2, s0: float, s1: float) -> Array:
	## The nearest point on the line to p between s0 and s1: [how far along, how far off].
	var best := [s0, 99999.0]
	for i in range(1, path.size()):
		if float(plen[i]) < s0 or float(plen[i - 1]) > s1: continue
		var a := path[i - 1]; var b := path[i]; var ab := b - a; var t := clampf((p - a).dot(ab) / maxf(0.001, ab.length_squared()), 0.0, 1.0)
		var s := clampf(float(plen[i - 1]) + t * ab.length(), s0, s1); var q := _path_at(s); var d := p.distance_to(q)
		if d < float(best[1]): best = [s, d]
	return best
func _trace(p: Vector2, tol: float, reach := 18.0) -> bool:
	## Carries the tool along the line as far as the hand has come, judging how far off it was. True when the end is reached.
	if pace > FAST * ease:
		if skip_t <= 0.0: Sfx.play("fumble", 0.25); fast += 1.0
		skip_t = 0.5; return false
	var hit := _path_near(p, ps, minf(ps + reach, float(plen[-1])))
	if float(hit[1]) > 16.0 or float(hit[0]) <= ps: return false
	var d := float(hit[0]) - ps; var out := maxf(0.0, float(hit[1]) - tol * ease)
	seen += d; off += minf(out, 10.0) * d; ps = float(hit[0])
	if out > 0.0 and (trail.is_empty() or (trail[-1] as Vector2).distance_to(p) > 5.0): trail.append(p)
	if ps < _path_total() - 3.0: return false
	ps = _path_total(); return true                                                                        # the last pixels are as good as there: an end is hard to land exactly
func _trace_score() -> float: return clampf(1.0 - (off / maxf(1.0, seen)) / 4.0 - 0.05 * fast, 0.0, 1.0)
func _path_draw(done_c: Color, todo_c: Color, dash := true) -> void:
	var s := 0.0; var tot := _path_total()
	while s <= tot:
		var q := _path_at(s)
		if s <= ps: R(q.x - 1, q.y - 1, 2, 2, done_c)
		elif not dash or int(s / 3.0) % 2 == 0: R(q.x, q.y + 1, 2, 1, Color(P("shadow", 0), 0.5)); R(q.x, q.y, 2, 1, todo_c)
		s += 1.5
	for t in trail: R((t as Vector2).x - 1, (t as Vector2).y - 1, 2, 2, P("cloth_red", 2))
	if ps < tot:
		var h := _path_at(ps)
		if tracing and held: ring(h.x, h.y, 5.0, 2.0, P("leaf", 5))
		else: cue_ring(h, 6.0)

# ------------------------------------------------------------------ grind: the stone along each edge, slow and steady
const BY := 132.0               # where the blade lies on the bench, seen from above
func _zs() -> float: return minf(1.5, 330.0 / (float(pieces[shape].L) + grip_len + 8.0))      # close up: as large as the bench allows
func _zbx() -> float: return roundf(196.0 - (float(pieces[shape].L) + grip_len) * _zs() / 2.0 + grip_len * _zs())
func _begin_grind() -> void:
	vals = [0.0, 0.0]; _grind_path(); say("Drag the stone along the edge, slow and steady.")
func _grind_path() -> void:
	var L := float(pieces[shape].L); var z := _zs(); var pts := PackedVector2Array(); var sg := 1.0 if ph == 0 else -1.0
	for i in range(0, 93):
		var t := float(i) / 92.0 * 0.96; pts.append(Vector2(_zbx() + t * L * z, BY + sg * (_hw(t) * z - 2.0)))
	_path_set(pts)
func _press_grind(p: Vector2) -> void:
	if ph < 2 and p.distance_to(_path_at(ps)) < 18.0: tracing = true; Sfx.play("grind", 0.3)
func _moved_grind(p: Vector2, _rel: Vector2) -> void:
	if not tracing or not held or ph >= 2: return
	var end := _trace(p, 2.0, 14.0); vals[ph] = ps / _path_total() * 0.96
	if skip_t > 0.0: say("Too fast. The stone is skipping. Use slow, steady strokes.")
	elif int(age * 8.0) % 4 == 0 and rng.randf() < 0.4: Sfx.play("grind", 0.15)
	if end:
		tracing = false; var sc := _trace_score(); pass_sc.append(sc); vals[ph] = 1.0
		word(sc, "Keen", "Slightly uneven", "Wavy edge", _path_at(_path_total()) + Vector2(-30, -22 if ph == 1 else 30))
		if ph == 0: _phase("Now the other edge, the same way."); _grind_path()
		else:
			ph = 2; mark("Edges", (float(pass_sc[0]) + float(pass_sc[1])) / 2.0); pass_sc = []; _advance()

# ------------------------------------------------------------------ the hilt: the guard onto the shoulder, then the grip wrapped
func _seat() -> Vector2: return Vector2(_zbx() - 2.0, BY)
func _guard_h() -> float: return roundf(_tgt(0.0) * _zs()) + 9.0
func _begin_hilt() -> void:
	obj = Vector2(_zbx() + 50.0, 214.0); say("Drag the guard down onto the base of the blade.")
func _press_hilt(p: Vector2) -> void:
	if ph == 0 and absf(p.x - obj.x) < 16.0 and absf(p.y - obj.y) < _guard_h() + 6.0: drag = 0; grab_off = p - obj; Sfx.play("grab", 0.4)
	elif ph == 1: tracing = true; val = signf(p.y - BY) if absf(p.y - BY) > 8.0 else 0.0
func _moved_hilt(p: Vector2, _rel: Vector2) -> void:
	if ph == 0 and drag >= 0 and held: obj = p - grab_off
	elif ph == 1 and tracing and held:
		var side := 0.0
		if p.y < BY - 8.0: side = -1.0
		elif p.y > BY + 8.0: side = 1.0
		if side == 0.0 or side == val: return
		if val == 0.0: val = side; return
		val = side; var g0 := _grip0(); var g1 := _grip1()
		var prev: float = float(marks2[-1][0]) if not marks2.is_empty() else g0 - 2.0
		if p.x < g0 - 4.0 or p.x > g1 + 4.0: return
		if p.x < prev + 2.0: say("Wrap toward the guard, with one band at each mark."); return
		var k := marks2.size(); var want := _band_x(k); var sc := near(absf(p.x - want), 0.0, 1.2 * ease, 5.0)
		marks2.append([clampf(p.x, g0, g1), sc]); Sfx.play("rustle", 0.35)
		if sc < 0.5: pop("Uneven", Vector2(p.x, BY - 22), RED)
		if marks2.size() >= _bands():
			var sum := 0.0
			for m in marks2: sum += float(m[1])
			var gs := sum / float(marks2.size()); mark("Hilt", (gs + float(vals[0])) / 2.0)
			word(gs, "Tight and even", "Slightly uneven", "Loose and lumpy", Vector2((g0 + g1) / 2.0, BY - 30)); tracing = false; ph = 2; _advance()
func _release_hilt(_p: Vector2) -> void:
	if ph != 0 or drag < 0: return
	drag = -1; var d := obj.distance_to(_seat())
	if d > 26.0: return                                                                                   # put down somewhere else: pick it up again
	var sc := near(d, 0.0, 1.5 * ease, 10.0); vals = [sc]; obj = _seat(); Sfx.play("clack", 0.5)
	word(sc, "Seated", "Slightly crooked", "Crooked", _seat() + Vector2(0, -_guard_h() - 12))
	_phase("Hold and drag across the grip, one band at each mark.")
func _grip0() -> float: return _zbx() - grip_len * _zs() + 8.0
func _grip1() -> float: return _zbx() - 6.0
func _bands() -> int: return int((_grip1() - _grip0()) / 8.0)
func _band_x(k: int) -> float: return _grip0() + (float(k) + 0.5) * (_grip1() - _grip0()) / float(_bands())

# ------------------------------------------------------------------ the crossbow: plane the stock, string the bow, set the trigger
const LINE := 120.0             # the pencil line along the top of the stock
const ST0 := 112.0              # the stock's flat top runs from here to the bow
const ST1 := 340.0
func _begin_plane() -> void:
	cols = []
	for x in int(ST1 - ST0): cols.append(LINE)
	var at := ST0 + 10.0
	for k in 3:                                                                                            # three high spots, each a pass, two or three passes proud
		var w := rng.randf_range(34.0, 52.0); var h := float([2, 4, 6][(k + rng.randi()) % 3]); var x0 := at + rng.randf_range(0.0, 14.0)
		for i in int(w):
			var xi := int(x0 - ST0) + i
			if xi >= 0 and xi < cols.size(): cols[xi] = LINE - h * clampf(minf(float(i), w - float(i)) / 5.0, 0.35, 1.0)
		at = x0 + w + 18.0
	vals = []                                                                                              # the pass that last shaved each column
	for x in cols.size(): vals.append(-1)
	gouge = 0.0; tear = 0; val = 0.0; say("Plane the high spots down to the line, along the grain.")
func _press_plane(p: Vector2) -> void:
	if p.x > ST0 - 30 and p.x < ST1 + 20 and p.y > LINE - 40 and p.y < LINE + 30: tracing = true; val += 1.0; obj = Vector2(0, 0); Sfx.play("grab", 0.3)
func _moved_plane(p: Vector2, rel: Vector2) -> void:
	if not tracing or not held: return
	if pace > 340.0 * ease: skip_t = 0.4; say("Too fast. The blade is shaking. Use slow, even strokes."); return
	var x0 := int(p.x - rel.x - ST0); var x1 := int(p.x - ST0)
	if rel.x < -0.5:                                                                                       # against the grain: it tears instead of cutting
		for x in range(maxi(0, x1), mini(cols.size(), x0 + 1)):
			if float(cols[x]) < LINE - 0.5 and int(age * 20.0) % 5 == 0 and marks2.size() < 60: marks2.append(["tear", float(x) + ST0, float(cols[x])]); tear += 1; Sfx.play("fumble", 0.2); say("Going against the grain tears the wood. Plane left to right.")
		return
	for x in range(maxi(0, x0 + 1), mini(cols.size(), x1 + 1)):
		if int(vals[x]) == int(val): continue
		vals[x] = int(val)
		if float(cols[x]) < LINE - 0.5:
			cols[x] = minf(LINE, float(cols[x]) + 2.0); obj.x = 0.0
			if x % 4 == 0: sparks.append([Vector2(float(x) + ST0, float(cols[x]) - 2), Vector2(rng.randf_range(-30, 10), -rng.randf_range(20, 60)), 0.0, Color("e8c088")])
			if x % 9 == 0: Sfx.play("rustle", 0.15)
		else:
			obj.x += 1.0
			if obj.x > 8.0 * ease: cols[x] = minf(LINE + 2.0, float(cols[x]) + 1.0); gouge += 1.0                  # past the lead-in, bare wood is cut below the line
	if skip_t <= 0.0: say("Plane the high spots down to the line, along the grain.")
	var left := false
	for c in cols: left = left or float(c) < LINE - 0.5
	if not left:
		tracing = false; var sc := clampf(1.0 - gouge / 50.0 - 0.06 * tear, 0.0, 1.0); mark("Planing", sc)
		word(sc, "Flat and smooth", "Slightly dented", "Dented", Vector2(220, LINE - 30)); _advance()

const NUT := Vector2(206, 150)
func _bow_rest() -> float: return 328.0
func _begin_string() -> void:
	obj = Vector2(22, 150); val = 0.0; say("Drag the bow onto the front of the crossbow.")
func _press_string(p: Vector2) -> void:
	if ph == 0 and absf(p.x - obj.x) < 24 and absf(p.y - obj.y) < 64: drag = 0; grab_off = p - obj; Sfx.play("grab", 0.4)
	elif ph == 1 and absf(p.x - (_bow_rest() - val)) < 16 and absf(p.y - 150.0) < 22: drag = 1; Sfx.play("grab", 0.4)
func _moved_string(p: Vector2, _rel: Vector2) -> void:
	if drag == 0 and held: obj = p - grab_off
	elif drag == 1 and held: val = clampf(_bow_rest() - p.x, 0.0, 150.0)
func _release_string(_p: Vector2) -> void:
	if drag == 0:
		drag = -1
		var seat := Vector2(_bow_rest() + 4.0, 150.0)
		if obj.distance_to(seat) > 40.0: return
		var sc := near(obj.distance_to(seat), 0.0, 2.0 * ease, 12.0); vals = [sc]; obj = seat; Sfx.play("clack", 0.5)
		word(sc, "Straight", "Slightly crooked", "Crooked", seat + Vector2(-20, -70)); _phase("Drag the string back and let go when it is on the catch.")
	elif drag == 1:
		drag = -1
		if val < 30.0: val = 0.0; return
		var miss := (_bow_rest() - val) - NUT.x; var sc := near(absf(miss), 0.0, 2.0 * ease, 12.0)
		mark("Bow and string", (float(vals[0]) + sc) / 2.0); Sfx.play("ratchet", 0.5)
		word(sc, "On the catch", "Past the catch" if miss < 0.0 else "Short of the catch", "Slipped off" if miss < 0.0 else "Loose", NUT + Vector2(0, -40))
		val = _bow_rest() - NUT.x; _advance()

const NUTC := Vector2(176, 112)
const SEAR := 50.0              # where the trigger's tip meets the nut, in degrees from straight right, turning down
const TRIG := Vector2(170, 186)   # the end of the trigger lever, under the stock
func _begin_trigger() -> void:
	val = SEAR + float([-1, 1][rng.randi() % 2]) * rng.randf_range(70.0, 130.0); vals = [0.0]
	say("Turn the catch until its notch meets the trigger, then let go.")
func _press_trigger(p: Vector2) -> void:
	if ph == 0 and p.distance_to(NUTC) < 44.0: drag = 0; vals[0] = rad_to_deg((p - NUTC).angle()); Sfx.play("grab", 0.4)
	elif ph == 1 and done_t < 0.0 and p.distance_to(TRIG + Vector2(6, -14)) < 28.0: _fire()
func _moved_trigger(p: Vector2, _rel: Vector2) -> void:
	if drag != 0 or not held or p.distance_to(NUTC) < 6.0: return
	var a := rad_to_deg((p - NUTC).angle()); val += wrapf(a - float(vals[0]), -180.0, 180.0); vals[0] = a
	if int(absf(val)) % 12 == 0: Sfx.play("ratchet", 0.12)
func _release_trigger(_p: Vector2) -> void:
	if drag != 0: return
	drag = -1; var diff := absf(wrapf(val - SEAR, -180.0, 180.0))
	if diff > 40.0: return
	var sc := near(diff, 0.0, 3.0 * ease, 22.0); mark("Trigger", sc); val = SEAR; Sfx.play("clack", 0.6)
	word(sc, "Smooth", "Slightly rough", "It sticks", NUTC + Vector2(0, -48))
	_phase("Click the trigger to test it.")
func _fire() -> void:
	done_t = 0.0; Sfx.play("shoot", 0.6); say("Done."); wrap_up(1.2)

# ------------------------------------------------------------------ leather: cut the pattern, punch the holes, stitch the seam
const PATTERN := {
	"body": [[10, 8], [36, 0], [50, 24], [64, 0], [90, 8], [87, 24], [80, 34], [86, 40], [88, 100], [12, 100], [14, 40], [20, 34], [13, 24]],
	"head": [[10, 70], [12, 52], [20, 34], [33, 20], [50, 14], [67, 20], [80, 34], [88, 52], [90, 70], [100, 78], [96, 86], [8, 86], [4, 78]],
	"hands": [[28, 100], [72, 100], [76, 52], [80, 30], [76, 25], [71, 28], [69, 46], [67, 16], [62, 12], [57, 15], [56, 44], [54, 8], [49, 4], [44, 7], [44, 44], [42, 15], [37, 11], [33, 14], [34, 52], [24, 40], [16, 44], [16, 52], [27, 66]],
	"feet": [[28, 0], [62, 0], [62, 56], [72, 66], [92, 74], [100, 86], [98, 96], [24, 96], [20, 88], [24, 60]],
}
const SEAM := {"body": [[50, 34], [50, 96]], "head": [[12, 72], [50, 76], [88, 72]], "hands": [[29, 86], [50, 87], [71, 86]], "feet": [[56, 6], [56, 56], [68, 70], [90, 80]]}
func _pat(p: Array) -> Vector2: return Vector2(126.0 + float(p[0]) * 1.4, 64.0 + float(p[1]) * 1.4)
func _begin_cut() -> void:
	var pts := PackedVector2Array()
	for p in PATTERN[slot]: pts.append(_pat(p))
	pts.append(pts[0]); _path_set(pts, true); say("Cut along the pattern from the gold ring, on the line.")
func _press_cut(p: Vector2) -> void:
	if p.distance_to(_path_at(ps)) < 18.0: tracing = true; Sfx.play("snip", 0.3)
func _moved_cut(p: Vector2, _rel: Vector2) -> void:
	if not tracing or not held: return
	var end := _trace(p, 2.0, 16.0)
	if skip_t > 0.0: say("Too fast. The knife is slipping. Go slow and steady.")
	elif int(age * 6.0) % 5 == 0 and rng.randf() < 0.3: Sfx.play("snip", 0.12)
	if end:
		tracing = false; var sc := _trace_score(); mark("Cut", sc); word(sc, "Clean cut", "Slightly rough", "Rough", Vector2(196, 50)); _advance()
func _seam_pts() -> PackedVector2Array:
	## The seam line, smoothed: a gentle curve through its points.
	var src: Array = SEAM[slot]; var out := PackedVector2Array()
	for i in src.size() - 1:
		for k in 12: out.append(_pat(src[i]).lerp(_pat(src[i + 1]), float(k) / 12.0))
	out.append(_pat(src[-1])); return out
func _begin_punch() -> void:
	_path_set(_seam_pts()); var n := clampi(int(_path_total() / 12.0), 5, 8); spots = []
	for i in n: spots.append({"p": _path_at(_path_total() * (float(i) + 0.5) / float(n)), "done": false, "at": Vector2.ZERO, "sc": 0.0})
	say("Click each mark to punch a stitch hole through it.")
func _press_punch(p: Vector2) -> void:
	var best := -1; var bd := 10.0
	for i in spots.size():
		if not spots[i].done and p.distance_to(spots[i].p) < bd: bd = p.distance_to(spots[i].p); best = i
	if best < 0: pop("Punch on a mark", p + Vector2(0, -12), GOLD); return
	var s: Dictionary = spots[best]; s.done = true; s.at = p; s.sc = near(bd, 0.0, 1.0 * ease, 5.0); Sfx.play("thud", 0.4)
	if float(s.sc) < 0.85: pop("Off target" if float(s.sc) < 0.5 else "Close", p + Vector2(0, -12), RED if float(s.sc) < 0.5 else GOLD)
	for k in spots:
		if not k.done: return
	var sum := 0.0
	for k in spots: sum += float(k.sc)
	var sc := sum / float(spots.size()); mark("Holes", sc); word(sc, "Even holes", "Slightly uneven", "Uneven", Vector2(196, 50))
	holes = []
	for k in spots: holes.append(k.at)
	_advance()
func _begin_stitch() -> void:
	vals = holes.duplicate(); marks2 = []; val = 0.0; obj = holes[0]; drag = -1; off = 0.0; seen = 0.0
	say("Hold and drag the needle through each hole in turn.")
func _press_stitch(p: Vector2) -> void:
	if p.distance_to(obj) < 18.0: tracing = true; Sfx.play("grab", 0.3)
func _moved_stitch(p: Vector2, rel: Vector2) -> void:
	if not tracing or not held: return
	var k := marks2.size() + 1
	if k >= vals.size(): return
	var a: Vector2 = vals[k - 1]; var b: Vector2 = vals[k]; var ab := b - a
	var t := clampf((p - a).dot(ab) / maxf(0.001, ab.length_squared()), 0.0, 1.0); var d := p.distance_to(a + ab * t)
	seen += rel.length(); off += minf(maxf(0.0, d - 3.0 * ease), 10.0) * rel.length()
	if d > 5.0 * ease and (trail.is_empty() or (trail[-1] as Vector2).distance_to(p) > 5.0): trail.append(p)
	obj = p
	if p.distance_to(b) < 4.0 * ease + 1.0:
		var sc := clampf(1.0 - (off / maxf(1.0, seen)) / 4.0, 0.0, 1.0); marks2.append(sc); off = 0.0; seen = 0.0; obj = b; Sfx.play("snip", 0.3)
		if sc < 0.6: pop("Crooked", b + Vector2(0, -12), RED)
		if marks2.size() >= vals.size() - 1:
			tracing = false; var sum := 0.0
			for m in marks2: sum += float(m)
			var st := sum / float(marks2.size()); mark("Stitches", st)
			word(st, "Neat stitches", "Slightly uneven", "Crooked stitches", Vector2(196, 50)); _advance()

# ------------------------------------------------------------------ plate: hammer it over the form, rivet it, strap it
const FORM_C := 196.0
const FORM_R := 120.0
const FORM_TOP := 118.0
func _form_e() -> float: return {"head": 1.7, "body": 1.25, "hands": 2.1, "feet": 1.5}.get(slot, 1.5)
func _form_g() -> float: return {"head": 40.0, "body": 30.0, "hands": 34.0, "feet": 36.0}.get(slot, 36.0)
func _form_y(x: float) -> float: return FORM_TOP + _form_g() * pow(minf(1.0, absf(x - FORM_C) / FORM_R), _form_e())
func _begin_shape() -> void:
	spots = []
	for f in [-0.93, -0.68, -0.42, 0.42, 0.68, 0.93]:
		var x := FORM_C + float(f) * FORM_R; var gap := _form_y(x) - FORM_TOP
		spots.append({"x": x, "gap": gap, "want": gap / (_form_g() / 0.9), "drop": 0.0, "done": false, "sc": 0.0})
	say("Hammer each mark down until the plate touches the form.")
func _plate_y(x: float) -> float:
	## The underside of the plate: flat across the top of the form at first, and down onto it wherever it has been struck.
	var pts := [[FORM_C, 0.0]]
	for s in spots: pts.append([float(s.x), float(s.drop)])
	pts.sort_custom(func(a, b): return float(a[0]) < float(b[0]))
	var d := 0.0
	if x <= float(pts[0][0]): d = float(pts[0][1]) * (1.0 + (float(pts[0][0]) - x) / 30.0)
	elif x >= float(pts[-1][0]): d = float(pts[-1][1]) * (1.0 + (x - float(pts[-1][0])) / 30.0)
	else:
		for i in pts.size() - 1:
			if x <= float(pts[i + 1][0]): d = lerpf(float(pts[i][1]), float(pts[i + 1][1]), (x - float(pts[i][0])) / (float(pts[i + 1][0]) - float(pts[i][0]))); break
	return minf(FORM_TOP + d, _form_y(x) if absf(x - FORM_C) <= FORM_R else 999.0)
func _aim_shape(p: Vector2) -> void:
	hx = clampf(p.x, FORM_C - FORM_R - 8, FORM_C + FORM_R + 8); hy = _plate_y(hx) - 4.0; aim = -1; var best := 10.0
	for i in spots.size():
		if not spots[i].done and absf(float(spots[i].x) - hx) < best: best = absf(float(spots[i].x) - hx); aim = i
func _strike_shape(p: float) -> void:
	if aim < 0: misses += 1; pop("Missed the mark", Vector2(hx, hy - 24), RED); return
	var s: Dictionary = spots[aim]; var D := _form_g() / 0.9; s.drop = minf(p * D, float(s.gap)); s.done = true; s.sc = near(p, float(s.want), 0.06 * ease, 0.3)
	if p * D > float(s.gap) + 3.0: marks2.append([float(s.x), _form_y(float(s.x))])                        # struck too hard: a dent on the form
	word(float(s.sc), "Perfect", "Not quite down" if p < float(s.want) else "Slightly too hard", "Not down yet" if p < float(s.want) else "Dented", Vector2(hx, hy - 28)); aim = -1
	for k in spots:
		if not k.done: return
	var sum := 0.0
	for k in spots: sum += float(k.sc)
	mark("Shaping", sum / float(spots.size()) - 0.08 * misses); _advance()

func _rivets() -> Array:
	## Where the rivets go on each piece, and how big each one is (a big one wants a heavier blow).
	match slot:
		"head": return [[142, 133, 1], [168, 133, 0], [224, 133, 0], [250, 133, 1], [196, 168, 0]]
		"hands": return [[150, 118, 1], [150, 146, 1], [204, 112, 0], [206, 131, 0], [204, 150, 0]]
		"feet": return [[176, 62, 1], [216, 62, 1], [180, 165, 0], [184, 177, 0], [188, 189, 0]]
	return [[152, 66, 1], [240, 66, 1], [150, 176, 0], [242, 176, 0], [196, 190, 0]]
func _begin_rivet() -> void:
	spots = []
	for r in _rivets(): spots.append({"p": Vector2(float(r[0]), float(r[1])), "big": int(r[2]), "want": 0.62 if int(r[2]) == 1 else 0.36, "done": false, "sc": 0.0, "pw": 0.0})
	hx = 196; hy = 130; say("Hammer each rivet: hold and let go. Be gentle on small ones.")
func _aim_rivet(p: Vector2) -> void:
	hx = p.x; hy = p.y; aim = -1; var best := 12.0
	for i in spots.size():
		if not spots[i].done and p.distance_to(spots[i].p) < best: best = p.distance_to(spots[i].p); aim = i
func _strike_rivet(p: float) -> void:
	if aim < 0: misses += 1; pop("Missed the rivet", Vector2(hx, hy - 30), RED); return
	var s: Dictionary = spots[aim]; var dd := Vector2(hx, hy).distance_to(s.p)
	s.sc = near(p, float(s.want), 0.07 * ease, 0.3) * (0.7 + 0.3 * near(dd, 0.0, 2.0 * ease, 8.0)); s.done = true; s.pw = p
	word(float(s.sc), "Tight", "Slightly loose" if p < float(s.want) else "Slightly flat", "Loose" if p < float(s.want) else "Split", s.p + Vector2(0, -30)); aim = -1
	for k in spots:
		if not k.done: return
	var sum := 0.0
	for k in spots: sum += float(k.sc)
	mark("Rivets", sum / float(spots.size()) - 0.08 * misses); riv = spots.duplicate(true); _advance()

func _straps() -> Array:
	## Each strap: the buckle, the way its tail runs, and which hole is right.
	match slot:
		"head": return [[Vector2(220, 204), Vector2(1, 0), 70.0]]
		"hands": return [[Vector2(132, 150), Vector2(0, 1), 56.0]]
		"feet": return [[Vector2(212, 96), Vector2(1, 0), 58.0], [Vector2(212, 140), Vector2(1, 0), 58.0]]
	return [[Vector2(124, 150), Vector2(-1, 0), 44.0], [Vector2(268, 150), Vector2(1, 0), 44.0]]        # a cuirass is strapped at each side
func _begin_strap() -> void:
	spots = []
	for s in _straps(): spots.append({"b": s[0], "d": s[1], "an": s[2], "pull": 0.0, "want": float(rng.randi_range(1, 3)), "done": false, "sc": 0.0})
	say("Pull each strap through its buckle to the gold hole.")
func _hole_at(s: Dictionary, k: int) -> Vector2: return (s.b as Vector2) + (s.d as Vector2) * (float(s.pull) - 8.0 - 9.0 * float(k))
func _tail(s: Dictionary) -> Vector2: return (s.b as Vector2) + (s.d as Vector2) * (float(s.pull) + 22.0)
func _press_strap(p: Vector2) -> void:
	for i in spots.size():
		if not spots[i].done and p.distance_to(_tail(spots[i])) < 18.0: drag = i; grab_off = p - _tail(spots[i]); Sfx.play("grab", 0.4); return
func _moved_strap(p: Vector2, _rel: Vector2) -> void:
	if drag < 0 or not held: return
	var s: Dictionary = spots[drag]; s.pull = clampf((p - grab_off - (s.b as Vector2)).dot(s.d) - 22.0, 0.0, 44.0)
func _release_strap(_p: Vector2) -> void:
	if drag < 0: return
	var s: Dictionary = spots[drag]; drag = -1
	if float(s.pull) < 4.0: s.pull = 0.0; return
	var want := 8.0 + 9.0 * float(s.want); var miss := float(s.pull) - want; s.sc = near(absf(miss), 0.0, 1.5 * ease, 6.0); s.done = true; Sfx.play("clack", 0.4)
	word(float(s.sc), "Tight", "Slightly loose" if miss < 0.0 else "Slightly tight", "Loose" if miss < 0.0 else "Too tight", (s.b as Vector2) + Vector2(0, -20))
	for k in spots:
		if not k.done: return
	var sum := 0.0
	for k in spots: sum += float(k.sc)
	mark("Straps", sum / float(spots.size())); _advance()

# ------------------------------------------------------------------ the charm: set the stone, solder the bail, polish it
const CC := Vector2(196, 122)
func _rad() -> float: return [44.0, 44.0, 56.0, 46.0, 52.0, 50.0, 54.0][grade]               # 0.88.0: drawn close up, as a jeweler sees it
func _stone_r() -> float: return [16.0, 17.0, 20.0, 20.0, 26.0, 19.0, 20.0][grade]
func _begin_set() -> void:
	obj = Vector2(330, 200); say("Drag the stone into the setting.")
func _press_set(p: Vector2) -> void:
	if ph == 0 and p.distance_to(obj) < 18.0: drag = 0; grab_off = p - obj; Sfx.play("grab", 0.4)
	elif ph == 1 and p.distance_to(_path_at(ps)) < 16.0: tracing = true; Sfx.play("grab", 0.3)
func _moved_set(p: Vector2, _rel: Vector2) -> void:
	if ph == 0 and drag >= 0 and held: obj = p - grab_off
	elif ph == 1 and tracing and held:
		if _trace(p, 1.5, 14.0):
			tracing = false; var sc := _trace_score(); mark("Setting", (sc + float(vals[0])) / 2.0)
			word(sc, "Set firmly", "Slightly uneven", "Loose", CC + Vector2(0, -50)); ph = 2; _advance()
		elif skip_t > 0.0: say("Too fast. The tool is slipping. Use small, steady movements.")
func _release_set(_p: Vector2) -> void:
	if ph != 0 or drag < 0: return
	drag = -1; var d := obj.distance_to(CC)
	if d > 24.0: return
	var sc := near(d, 0.0, 1.0 * ease, 6.0); vals = [sc]; obj = CC; Sfx.play("clack", 0.4)
	if sc < 0.85: pop("A little off center" if sc >= 0.5 else "Off center", CC + Vector2(0, -40), GOLD if sc >= 0.5 else RED)
	var pts := PackedVector2Array(); var r := _stone_r() + 2.0
	for i in 61: var a := -PI / 2.0 + TAU * float(i) / 60.0; pts.append(CC + Vector2(cos(a), sin(a)) * r)
	_path_set(pts, true); _phase("Push the rim down all the way around the stone.")
func _joint() -> Vector2: return CC + Vector2(0, -_rad() - 3.0)
func _begin_solder() -> void:
	val = 0.0; on_t = 0.0; hold_t = 0.0; obj = Vector2(300, 90); say("Hold the iron on the joint. Let go when the solder melts.")
func _press_solder(_p: Vector2) -> void: drag = 0; Sfx.play("grab", 0.3)
func _moved_solder(p: Vector2, _rel: Vector2) -> void:
	if drag == 0 and held: obj = p
func _tick_solder(dt: float) -> void:
	if drag == 0 and held:
		hold_t += dt
		if obj.distance_to(_joint()) < 5.0 * ease + 1.0: val += dt * 0.42; on_t += dt
		else: val = maxf(0.0, val - dt * 0.25)
		if val > 0.75 and rng.randf() < 0.3: sparks.append([_joint() + Vector2(rng.randf_range(-3, 3), -2), Vector2(rng.randf_range(-10, 10), -rng.randf_range(20, 40)), 0.0, Color(0.9, 0.9, 0.9, 0.6)])
		if val > 1.25: _soldered()
	elif drag < 0: val = maxf(0.0, val - dt * 0.25)
func _release_solder(_p: Vector2) -> void:
	if drag != 0: return
	drag = -1
	if val >= 0.45: _soldered()
func _soldered() -> void:
	drag = -1; var steady := on_t / maxf(0.001, hold_t); var sc := near(val, 0.9, 0.08 * ease, 0.3) * (0.7 + 0.3 * steady); mark("Solder", sc); vals = [val]
	word(sc, "Clean joint", "Slightly thin" if val < 0.9 else "Slightly burned", "Weak joint" if val < 0.9 else "Scorched", _joint() + Vector2(0, -24)); Sfx.play("seal", 0.4); _advance()
func _begin_polish() -> void:
	cols = []; var r := _rad() - 2.0
	for y in range(-int(r), int(r) + 1, 5):
		for x in range(-int(r), int(r) + 1, 5):
			if Vector2(x, y).length() <= r: cols.append([Vector2(x, y), 1.0])
	gouge = 0.0; say("Hold and rub in small circles until it all shines.")
func _press_polish(_p: Vector2) -> void: tracing = true
func _moved_polish(p: Vector2, rel: Vector2) -> void:
	if not tracing or not held: return
	if pace > 420.0 * ease:
		if skip_t <= 0.0 and p.distance_to(CC) < _rad(): gouge += 1.0; marks2.append([p - CC, rng.randf() * TAU]); Sfx.play("fumble", 0.2)      # only a slip on the piece scratches it
		skip_t = 0.4; say("Too fast. You are scratching it. Use small, gentle circles."); return
	if skip_t <= 0.0: say("Hold and rub in small circles until it all shines.")
	for c in cols:
		if (CC + (c[0] as Vector2)).distance_to(p) < 12.0: c[1] = maxf(0.0, float(c[1]) - rel.length() / 16.0)
	var left := 0.0
	for c in cols: left += float(c[1])
	val = 1.0 - left / float(cols.size())
	if int(age * 10.0) % 3 == 0 and rng.randf() < 0.2: Sfx.play("rustle", 0.12)
	if val >= 0.97:
		tracing = false
		for c in cols: c[1] = 0.0
		var sc := clampf(1.0 - 0.12 * gouge, 0.0, 1.0); mark("Polish", sc); word(sc, "Shiny", "A few scratches", "Scratched", CC + Vector2(0, -52)); _advance()

# ------------------------------------------------------------------ 1.12.0: a bow bent and strung, and a cannon's barrel banded
var heads := 0                  # the axe heads fitted so far
const BOW_C := Vector2(196, 126)
func big_arm(kd: String, c: Vector2) -> void:
	## The weapon as it will be, large (assets/ui/arms_big.png, art_src/art220_icons.py).
	var i := ["bow", "axes", "cannon", "staff", "wand"].find(kd); if i < 0: return
	draw_texture_rect_region(DB.t("ui/arms_big"), Rect2((c - Vector2(95, 75)).round(), Vector2(190, 150)), Rect2((grade - 1) * 190, i * 150, 190, 150))
func _bow_notch(low: bool, bent: float) -> Vector2: return BOW_C + Vector2(-20.0 - 16.0 * bent, (62.0 - 7.0 * bent) * (1.0 if low else -1.0))
func _begin_brace() -> void: obj = Vector2(96, 40); val = 0.0; vals = []; say("Drag the loop onto the notch at the top.")
func _press_brace(p: Vector2) -> void:
	if ph == 0 and p.distance_to(obj) < 20.0: drag = 0; grab_off = p - obj; Sfx.play("grab", 0.4)
	elif ph == 1 and p.distance_to(obj) < 22.0: drag = 1; grab_off = p - obj; Sfx.play("grab", 0.4)
	elif ph == 2 and absf(p.x - (_bow_notch(false, 1.0).x)) < 26.0 and absf(p.y - BOW_C.y) < 60.0 and done_t < 0.0: Sfx.play("bow", 0.7); thump(2.0); done_t = 0.0; say("Done."); wrap_up(1.2)
func _moved_brace(p: Vector2, _rel: Vector2) -> void:
	if drag < 0 or not held: return
	obj = p - grab_off
	if drag == 1:                                                                                          # the bow bends as the loop is brought up to it
		var was := val; val = clampf((60.0 - (obj.y - BOW_C.y - 20.0)) / 34.0, 0.0, 1.0)
		if int(was * 8.0) != int(val * 8.0): Sfx.play("draw", 0.25)
func _release_brace(_p: Vector2) -> void:
	var d := drag; drag = -1
	if d < 0: return
	var at := _bow_notch(d == 1, val if d == 1 else 0.0); var off_by := obj.distance_to(at)
	if off_by > 26.0:
		if d == 1: obj = BOW_C + Vector2(-34, 84); val = 0.0
		return
	var sc := near(off_by, 0.0, 3.0 * ease, 16.0); vals.append(sc); obj = at; Sfx.play("clack", 0.5); word(sc, "In the notch", "Almost centered", "Barely on", at + Vector2(-40, 0))
	if d == 0: _phase("Bend the bow: drag the other loop up to the lower notch."); obj = BOW_C + Vector2(-34, 84)
	else: mark("Stringing", (float(vals[0]) + sc) / 2.0); val = 1.0; _phase("Click the string to test it.")
func _paint_brace() -> void:
	shadow_r(60, SURF - 3, 270, 3, 0.3); var top := _bow_notch(false, val); var low := _bow_notch(true, val); var m := {1: "wood", 2: "wood_dark", 3: "leather", 4: "mithril", 5: "leaf_dark", 6: "adamant"}[grade] as String
	for sd in [-1.0, 1.0]:                                                                                  # the stave: thick at the grip, thinner toward each tip
		var prev := BOW_C; var tip := top if sd < 0.0 else low
		for w in [[12.0, 0], [8.0, 3], [3.0, 5]]:
			prev = BOW_C
			for i in range(1, 15): var a := i / 14.0; var q := Vector2(lerpf(BOW_C.x, tip.x, a * a), lerpf(BOW_C.y, tip.y, a)); line(prev, q, float(w[0]) * (1.0 - 0.45 * a), P(m, int(w[1]))); prev = q
		ballm(tip.x, tip.y, 4, "iron", 3)
	blk(BOW_C.x - 7, BOW_C.y - 15, 14, 30, "leather", 3)
	for k in 5: R(BOW_C.x - 7, BOW_C.y - 13 + k * 6, 14, 1, P("leather", 1))
	var sc2 := P("cloth_white", 4); var a0 := top if ph > 0 else obj; var a1 := obj if ph == 1 else (low if ph == 2 else obj + Vector2(8, 96))
	if ph == 2 and done_t >= 0.0: var j := sin(done_t * 90.0) * 5.0 * maxf(0.0, 1.0 - done_t * 2.0); line(a0, Vector2((a0.x + a1.x) / 2.0 + j, BOW_C.y), 1, sc2); line(Vector2((a0.x + a1.x) / 2.0 + j, BOW_C.y), a1, 1, sc2)
	else: line(a0, a1, 1, sc2)
	ring(a0.x, a0.y, 4.0, 1.5, sc2); ring(a1.x, a1.y, 4.0, 1.5, sc2)
	if ph < 2:
		var want := top if ph == 0 else low; ring(want.x, want.y, 10.0 + sin(age * 5.0), 1.0, P("leaf", 5))
		if drag < 0: cue_ring(obj, 12); arrow(obj.lerp(want, 0.2), obj.lerp(want, 0.75))
	elif done_t < 0.0: cue_ring(Vector2(top.x, BOW_C.y), 12)

const BAND_X := [150.0, 214.0, 278.0]
const BAND_GIVE := [0.74, 0.60, 0.49]      # 1.24.0: how far a full blow drives each band: the barrel widens, so each is tighter than the one before
func _even(give: float) -> float:
	## 1.24.0: how hard this blow should be: what is left to go, shared out over the blows that are left. (Bands and wedges showed no green at all.)
	return clampf((1.0 - val) / float(maxi(1, 3 - int(vals[0]))) / give, 0.05, 0.96)
func _blow_word(p: float, give: float, tol: float, at: Vector2) -> void:
	var want := _even(give); word(near(p, want, tol / give, 0.3), "Good hit", "Slightly soft" if p < want else "Slightly hard", "Too soft" if p < want else "Too hard", at)
func _begin_bands() -> void: heads = 0; vals = [0]; val = 0.0; hx = 84.0; hy = 96.0; say("Hold and let go in the green. Three hits for each band.")
func _band_now() -> float: return lerpf(84.0, float(BAND_X[heads]), val)
func _aim_bands(p: Vector2) -> void: hx = clampf(p.x, 60.0, 320.0); hy = 96.0; aim = 0 if absf(hx - _band_now()) < 12.0 else -1
func _strike_bands(p: float) -> void:
	if aim < 0: misses += 1; pop("Missed the band", Vector2(hx, 64), RED); return
	var give: float = BAND_GIVE[heads]; var last := int(vals[0]) >= 2 or absf(val + p * give - 1.0) <= 0.05 * ease or val + p * give > 1.0
	if not last: _blow_word(p, give, 0.05 * ease, Vector2(_band_now(), 64))
	val += p * give; vals[0] = int(vals[0]) + 1; Sfx.play("anvil", 0.3)
	if last:
		var sc := clampf(near(val, 1.0, 0.05 * ease, 0.34) - 0.06 * misses, 0.0, 1.0); mark("Band %d" % (heads + 1), sc); word(sc, "On the mark", "Close to the mark", "Past the mark" if val > 1.0 else "Too loose", Vector2(_band_now(), 64))
		vals.append(val); val = 0.0; vals[0] = 0; misses = 0; heads += 1
		if heads >= 3: heads = 2; val = float(vals[3]); vals[0] = 3; _advance()
		else: say("The barrel is wider here, so hit harder.")
func _paint_bands() -> void:
	shadow_r(54, SURF - 3, 290, 3, 0.36); var m := _mat(); var s := _ms()
	blk(92, 158, 24, SURF - 158 + 1, "wood", 2); blk(286, 158, 24, SURF - 158 + 1, "wood", 2)                # the cradle it lies in
	cylh(60, 112, 262, 48, m, s); cylh(318, 106, 22, 60, m, s); cylh(52, 118, 12, 36, m, maxi(1, s - 1))        # the barrel, its flared mouth, its breech
	for i in 3: R(float(BAND_X[i]) + 5, 104, 1, 64, P("leaf", 5) if i == heads else P("gold", 4))             # the marks
	for i in heads: var bx := lerpf(84.0, float(BAND_X[i]), float(vals[i + 1])); cylh(bx - 5, 108, 11, 56, "brass", 3)
	if heads < 3 and (vals.size() <= 3): cylh(_band_now() - 5, 108, 11, 56, "brass", 4)
	_hammer(hx, 108.0, true, _even(BAND_GIVE[heads]), 0.05 / float(BAND_GIVE[heads]))
	for k in 3: ballm(355 + k * 12, 145, 5, "gold" if k < int(vals[0]) else "iron", 3 if k < int(vals[0]) else 1)
	if int(vals[0]) == 0 and heads == 0 and not raising: cue_ring(Vector2(_band_now(), 76), 15)

# ------------------------------------------------------------------ tools: the heads onto their hafts, and a wedge driven flush in each
func _begin_wedge() -> void:
	shape = "axe"; val = 0.0; vals = [0]; hx = HX; hy = 90; say("Hold and let go in the green. Three hits drive the wedge in.")
const WEDGE_GIVE := [0.58, 0.47]                       # 1.24.0: the second one goes in tighter
func _wedge_give() -> float: return WEDGE_GIVE[1 if shape == "pick" or heads == 1 else 0]
func _wedge_top() -> float: return 84.0 - 16.0 * (1.0 - val)
func _aim_wedge(p: Vector2) -> void: hx = clampf(p.x, HX - 40.0, HX + 40.0); hy = _wedge_top(); aim = 0 if absf(hx - HX) < 9.0 else -1
func _strike_wedge(p: float) -> void:
	if aim < 0: misses += 1; pop("Missed the wedge", Vector2(hx, hy - 30), RED); return
	var give := _wedge_give(); var over := val + p * give > 1.1; var last := over or int(vals[0]) >= 2 or absf(val + p * give - 1.0) <= 0.04 * ease
	if not last: _blow_word(p, give, 0.04 * ease, Vector2(HX, 44))
	val += p * give; vals[0] = int(vals[0]) + 1; Sfx.play("thud", 0.5)
	var nm := ("Axe wedge" if shape == "axe" else "Pick wedge") if make != "axes" else ("First axe" if heads == 0 else "Second axe")
	if val > 1.0 + 0.1:
		mark(nm, 0.15); val = 1.12; pop("The handle split", Vector2(HX, 44), RED); Sfx.play("fumble", 0.5); _next_wedge(); return
	if last:
		var sc := clampf(near(val, 1.0, 0.04 * ease, 0.3) - 0.06 * misses, 0.0, 1.0); mark(nm, sc); word(sc, "Flat and tight", "Almost flat", "Sticking out", Vector2(HX, 44)); _next_wedge()
func _next_wedge() -> void:
	misses = 0
	if make == "axes":
		if heads == 0: heads = 1; val = 0.0; vals = [0]; say("Now the second axe. This one is tighter, so hit harder."); return
		_advance(); return
	if shape == "axe": shape = "pick"; val = 0.0; vals = [0]; say("Now the pick. Its wedge is tighter, so hit harder."); return
	_advance()

# ------------------------------------------------------------------ drawing
func fill(pts: PackedVector2Array, c: Color) -> void:
	## A filled shape of any outline, dents and all, a row of pixels at a time.
	var y0 := 99999.0; var y1 := -99999.0
	for p in pts: y0 = minf(y0, p.y); y1 = maxf(y1, p.y)
	for y in range(int(floorf(y0)), int(ceilf(y1)) + 1):
		var yy := float(y) + 0.5; var xs: Array = []
		for i in pts.size():
			var a := pts[i]; var b := pts[(i + 1) % pts.size()]
			if (a.y <= yy and b.y > yy) or (b.y <= yy and a.y > yy): xs.append(a.x + (b.x - a.x) * (yy - a.y) / (b.y - a.y))
		xs.sort()
		for k in range(0, xs.size() - 1, 2):
			var xa := roundf(float(xs[k])); var xb := roundf(float(xs[k + 1]))
			if xb > xa: _px(Rect2(xa, float(y), xb - xa, 1), c)
func edge(pts: PackedVector2Array, c: Color, wd := 1.0) -> void:
	for i in pts.size(): line(pts[i], pts[(i + 1) % pts.size()], wd, c)
func shade(pts: PackedVector2Array, c: Color) -> void:
	## A filled shape with an edge. 0.92.0: the edge a dark step of its own color, never black.
	fill(pts, c); edge(pts, edge_of(c))

## 0.92.0: the metal a grade is made of, as one of the palette's ramps, by the binding material colors: iron dull grey (with rust), steel bright
## blue-grey, mithril pale cyan, adamant dark green (the greens: never the violet ramp that is named adamant), starglass violet.
func _mat() -> String: return ["iron", "iron", "iron", "steel", "mithril", "leaf_dark", "adamant"][clampi(grade, 0, 6)]
func _ms() -> int: return 2 if grade == 5 else 3                                                       # adamant's body sits low, near black
func _mat_hi() -> Color: return [P("iron", 5), P("iron", 5), P("iron", 5), P("foam", 2), P("foam", 2), P("magic_green", 3), P("crystal_violet", 4)][clampi(grade, 0, 6)]
func _stone_ramp() -> String: return ["leaf", "leaf", "petal_red", "petal_blue", "ice", "magic_green", "crystal_violet"][clampi(grade, 0, 6)]
func _frame_ramp() -> String: return "gold" if grade <= 1 else _mat()
func _tri(p: Vector2, d: Vector2, c: Color, sz := 4.0) -> void:
	## A small pointer with its tip at p, pointing along d, outlined.
	var t := Vector2(-d.y, d.x)
	poly(PackedVector2Array([p + d, p - d * (sz + 2.0) + t * (sz + 1.0), p - d * (sz + 2.0) - t * (sz + 1.0)]), P("ink", 0))
	poly(PackedVector2Array([p, p - d * (sz + 1.0) + t * sz, p - d * (sz + 1.0) - t * sz]), c)
func _too_fast(p: Vector2) -> void:
	## The tool went too fast and skipped: a red ring that shivers round it, in place of the words.
	if skip_t <= 0.0: return
	var j := roundf(sin(age * 40.0)); ring(p.x + j, p.y, 14.0, 2.0, P("cloth_red", 2)); ring(p.x + j, p.y, 12.0, 1.0, P("cloth_red", 0))

func paint() -> void:
	call("_paint_" + sid)
	for s in sparks: R(s[0].x, s[0].y, 2, 2, Color(snap(s[3]), (s[3] as Color).a * clampf(1.0 - float(s[2]) / 0.55, 0.0, 1.0)))

func _hammer(x: float, y: float, gauge: bool, want := -1.0, tol := 0.06) -> void:
	## The hammer over the spot: up as far as it has been raised, down on the blow. Its face meets (x, y). 0.92.0: a forged head with a face
	## polished by work, on a hickory handle drawn from the head, so it never stretches.
	var lift := 20.0
	if raising: lift = 16.0 + 66.0 * power
	elif swing > 0.0: lift = (16.0 + 66.0 * last_p) * swing * 0.5
	var fy := roundf(y - lift)
	if lift > 4.0: shadow_e(x, y + 1, 10.0 - minf(4.0, lift / 24.0), 1.5)                                  # its shadow on the work
	spr("hammer96", x - 12, fy - 39)                                                                        # 0.92.9: a forged head on a hickory handle, its face meeting (x, y)
	if swing <= 0.0: green = Vector2(want, tol * ease)
	if gauge: meter_v(360, 24, 110, power if raising else (last_p if swing > 0.0 else 0.0), maxf(0.0, green.x - green.y), green.x + green.y if green.x >= 0.0 else 0.0, "")

func _anvil() -> void:
	## The anvil on its stump, its face seen a little from above: the horn to the left, the heel with its two holes to the right.
	## 0.92.0: cast iron, its face polished bright by work, on an oak stump bound with an iron hoop.
	shadow_r(126, SURF - 3, 140, 3, 0.4)
	spr("anvil96", 0, 0)                                                                                    # 0.92.9: drawn whole: horn, polished face, waist, feet, stump
func _tongs(x: float, y: float, to: Vector2) -> void:
	## Tongs gripping the work at (x, y), their handles running off to `to`. 0.92.0: forged iron arms on a riveted pivot.
	var piv := Vector2(x - 14.0 * signf(x - to.x), y)
	for d in [1.0, -1.0]:                                                                                  # 0.92.9: the far rein first, the near one over it
		var j := Vector2(x, y + d * 3.0); lever_arm(piv, j, 5, 4, "iron", 3 if d < 0.0 else 2); lever_arm(piv, to + Vector2(0, d * 8.0), 5, 3, "iron", 3 if d < 0.0 else 2)
	ballm(piv.x, piv.y, 4, "iron", 4); R(piv.x - 1, piv.y - 1, 1, 1, P("iron", 5))

func _coal(x: float, y: float, w: float, h: float, e: float) -> void:
	## A lump of coal, black or glowing as hot as `e` from its top.
	var c := P("coal", 2)
	if e > 0.7: c = P("fire", 3)
	elif e > 0.45: c = P("ember", 3)
	elif e > 0.25: c = P("ember", 2)
	elif e > 0.1: c = P("ember", 1)
	R(x, y, w, h, P("coal", 0)); R(x + 1, y, w - 2, h - 1, c); R(x + 1, y, w - 2, 1, tone(c, 1))

func _paint_forge() -> void:
	var pc: Dictionary = pieces[shape]
	if ph == 0:                                                                                            # the hearth: bricks, a hood, coals that glow when the bellows blow
		var glw := 0.35 + 0.65 * float(held) + 0.12 * sin(age * 9.0)
		blk(108, -40, 44, 82, "iron", 2); R(112, -40, 2, 80, P("iron", 3))                                # the chimney, up through the roof
		for k in 4: R(109, -28 + k * 18, 42, 1, P("iron", 1))
		var hood := PackedVector2Array([Vector2(56, 40), Vector2(204, 40), Vector2(224, 92), Vector2(36, 92)])
		fill(hood, P("iron", 2)); fill(PackedVector2Array([Vector2(56, 40), Vector2(86, 40), Vector2(70, 92), Vector2(36, 92)]), P("iron", 3)); edge(hood, P("iron", 0))
		for sx in [0.36, 0.64]: line(Vector2(56 + 148 * sx, 41), Vector2(36 + 188 * sx, 85), 1, P("iron", 1))      # the seams of its sheets
		fill(PackedVector2Array([Vector2(40, 80), Vector2(220, 80), Vector2(224, 86), Vector2(36, 86)]), P("iron", 1))      # soot along its lip
		blk(35, 86, 191, 7, "iron", 3)
		for k in 6: rivet(47 + k * 33, 88, "iron")
		blk(30, 150, 200, SURF - 150 + 1, "clay", 2)                                                         # the brick hearth
		for row in 4:
			for k in 7: R(32 + k * 28 + (14 if row % 2 == 1 else 0), 156 + row * 17, 1, 16, P("clay", 0))
			R(31, 167 + row * 17, 198, 1, P("clay", 0)); R(31, 168 + row * 17, 198, 1, P("clay", 3))
		R(46, 134, 168, 18, P("coal", 0)); R(47, 135, 166, 16, P("coal", 1))                                    # the fire pit
		for k in 30:
			var cx := 50.0 + float(k * 37 % 158); var cy := 137.0 + float(k * 13 % 12); var f := 0.5 + 0.5 * sin(age * 6.0 + k)
			_coal(cx, cy, 6, 4, glw * f * 0.85)
		var sq := 7.0 * float(held) * (0.5 + 0.5 * sin(age * 9.0))                                           # the bellows at the left: two boards and the leather between them
		var bl := PackedVector2Array([Vector2(0, 150 + sq), Vector2(26, 162), Vector2(26, 172), Vector2(0, 196 - sq)])
		fill(bl, P("leather", 2)); edge(bl, P("leather", 0))
		for k in 3: line(Vector2(2, 156 + sq * 0.8 + k * 4), Vector2(2, 190 - sq * 0.8 - k * 4), 1, P("leather", 1))
		barm(Vector2(0, 150 + sq), Vector2(26, 162), 2, "wood_dark", 3); barm(Vector2(0, 196 - sq), Vector2(26, 172), 2, "wood_dark", 2)
		cylh(24, 164, 8, 6, "iron", 2)
		var tip := 96.0; var bar_y := 140.0                                                                  # the bar in the coals, held by the tongs from the right
		R(tip - 1, bar_y - 1, 154, 9, P("ink", 0))
		for i in 152:
			var h := heat * clampf(1.0 - (float(i) - 34.0) / 110.0, 0.0, 1.0)
			R(tip + i, bar_y, 1, 7, _glow(h) if h > 0.08 else P(_mat(), _ms())); R(tip + i, bar_y, 1, 1, _glow(minf(1.1, h + 0.2)) if h > 0.08 else P(_mat(), _ms() + 2))
		for k in 9: _coal(50 + k * 18, 135 + (k % 2) * 2, 10, 3, glw * 0.5)                                  # coals heaped over it
		glow(Vector2(130, 140), 80.0 + 30.0 * glw, P("fire", 3), 0.18 + 0.3 * glw)
		if heat > 0.3: glow(Vector2(tip + 40, bar_y + 3), 30.0 + 40.0 * heat, _glow(heat), 0.25 * heat)
		_tongs(244, bar_y + 3, Vector2(340, 150))
		_heat_strip(360, 24, 110, heat, 0.7, 0.05 * ease, "")
		if not held and heat <= 0.0: cue_ring(Vector2(13, 173), 16)                                         # hold: the bellows blow
		return
	_anvil()
	var bx := float(pc.bx)
	if make == "tool": _tongs(bx + 4, CY, Vector2(-6, 214))
	else: _tongs(bx - grip_len + 4, CY, Vector2(-6, 214))
	_piece_draw(shape, bx, CY, heat, [0.0, 0.0], make != "tool"); _outline_draw(shape, bx, CY)
	glow(Vector2(bx + float(pc.L) / 2.0, CY), float(pc.L) * 0.55, P("fire", 3), 0.2)
	for i in spots.size():
		var s: Dictionary = spots[i]; var sx := bx + float(s.t) * float(pc.L); var tw := roundf(_tgt(float(s.t))) + 4.0
		if not s.done:
			var c := P("leaf", 5) if i == aim else P("gold", 4)
			_tri(Vector2(sx, CY - tw - 2), Vector2(0, 1), c); _tri(Vector2(sx, CY + tw + 2), Vector2(0, -1), c)
		else: ballm(sx, CY + tw + 4, 2.5, "leaf" if float(s.sc) >= 0.85 else ("gold" if float(s.sc) >= 0.5 else "cloth_red"), 3)
	_hammer(hx, CY - 2, true, float(spots[aim].want) if aim >= 0 else -1.0)
	if (scores.size() == 1 or (make == "tool" and shape == "pick" and scores.size() == 2)) and not raising and swing <= 0.0 and spots.all(func(s): return not s.done): cue_ring(Vector2(hx, CY - 33), 15)

func _paint_quench() -> void:
	## The quench trough, cut away to show the water: oak staves and a floor, iron hoops round its ends, the water lighter where the lamp
	## catches its top and darker toward the floor. 0.92.0.
	var pc: Dictionary = pieces[shape]; var bx := float(pc.bx) + obj.x; var L := float(pc.L)
	shadow_r(26, SURF - 3, 340, 3, 0.4)
	blk(30, 160, 332, SURF - 160 + 1, "wood", 2)                                                           # the far wall, seen over the water
	for k in 11: R(31 + 30 * k, 161, 1, 10, P("wood", 1))
	R(38, WATER, 316, SURF - WATER - 8, P("water", 2)); R(38, WATER + 8, 316, 12, P("water", 3)); R(38, WATER + 34, 316, SURF - WATER - 42, P("water", 1))      # the water: lit near its top, dark at the floor
	R(38, WATER, 316, 1, P("water", 6)); R(38, WATER + 1, 316, 1, P("water", 4))
	for k in 6: R(48 + k * 52 + int(age * 8.0) % 12, WATER + 10 + (k % 3) * 9, 16, 2, P("water", 4))     # light moving on the water
	var cy := val
	_tongs(bx - grip_len + 4, cy, Vector2(bx - grip_len - 64, cy - 50))                                    # held in the tongs by the tang
	_piece_draw(shape, bx, cy, heat if heat > 0.05 else 0.0)
	if heat > 0.2 and val < WATER: glow(Vector2(bx + L / 2.0, cy), L * 0.55, _glow(heat), 0.28 * heat)
	if val + 6.0 > WATER: R(38, WATER, 316, SURF - WATER - 8, Color(P("water", 1), 0.55)); R(38, WATER, 316, 1, P("water", 6))      # under the water now
	for wx in [30.0, 354.0]:                                                                               # the trough's end walls and floor, in front of everything in it
		blk(wx, 158, 8, SURF - 158 + 1, "wood", 3)
		for hy in [168.0, 200.0]: blk(wx - 1, hy, 10, 5, "iron", 2); rivet(wx + 3, hy + 1, "iron")
	blk(30, SURF - 8, 332, 9, "wood", 2); R(31, SURF - 8, 330, 1, P("wood", 4))
	_heat_strip(360, 24, 110, heat, 0.55, 0.05 * ease, "")
	if drag < 0 and ph == 0: cue_ring(Vector2(bx + L / 2.0, cy), 14); arrow(Vector2(bx + L / 2.0, cy + 20), Vector2(bx + L / 2.0, cy + 48))

func _blade_bench(show_hilt: float) -> void:
	## The blade lying on the bench close up, seen from above: its ground edges, and its hilt as far as it is made.
	var z := _zs(); var bx := _zbx(); var L := float(pieces[shape].L) * z
	shadow_r(bx + 4, BY - roundf(_tgt(0.1) * z) + 5, L * 0.86, roundf(_tgt(0.1) * z) * 2.0, 0.26); shadow_r(bx - grip_len * z + 2, BY - 2, grip_len * z, 9, 0.26)      # its shadow on the bench, right under it (1.7.2: it lay apart, as if the blade floated)
	var gr: Array = [float(vals[0]), float(vals[1])] if sid == "grind" else [1.0, 1.0]
	_piece_draw(shape, bx, BY, 0.0, gr, true, z)
	var fr := "brass" if grade <= 2 else _mat()
	if show_hilt > 1.0:                                                                                    # the grip over the tang, and the pommel on its end
		var g0 := _grip0() - 4.0; var g1 := _grip1() + 4.0
		cylh(g0, BY - 5, g1 - g0, 10, "wood", 2)
		var pr := 7.0; ballm(g0 - pr + 2, BY, pr + 1, fr, 3); R(g0 - 1, BY - 3, 3, 6, P(fr, 1))
		var cord := "leather" if grade <= 2 else "cloth_navy"
		for m in marks2:
			var mx := float(m[0]); barm(Vector2(mx - 3, BY - 5), Vector2(mx + 3, BY + 5), 2, cord, 3)
	if show_hilt > 0.0:                                                                                    # the guard: a cross bar with a round end each side
		var gh := _guard_h(); var g := _seat()
		if sid == "hilt" and ph == 0: g = obj; shadow_e(g.x + 2, g.y + gh + 3, 6, 2)
		cylv(g.x - 3, g.y - gh, 7, gh * 2.0, fr, 3)
		ballm(g.x, g.y - gh, 4, fr, 3); ballm(g.x, g.y + gh, 4, fr, 3)
		R(g.x - 1, g.y - 2, 3, 4, P("ink", 0) if sid == "hilt" and ph == 0 else P(fr, 1))

func _paint_grind() -> void:
	_blade_bench(0.0)
	_path_draw(Color(0, 0, 0, 0), P("gold", 4))
	var on := tracing and held                                                                             # the stone in the hand
	if on or ps <= 0.0 or mouse.distance_to(_path_at(ps)) < 60.0:
		var m := mouse if on else _path_at(ps) + Vector2(0, 10 if ph == 0 else -10)
		shadow_e(m.x + 1, m.y + 5, 12, 2); spr("whetstone", m.x - 13, m.y - 5)
		if on and rng.randf() < 0.5: R(m.x - 13 - rng.randf() * 4, m.y + rng.randf_range(-3, 3), 1, 1, P("foam", 1))
	if not on and ps <= 0.0:
		var a0 := _path_at(0.0) + Vector2(12, 16 if ph == 0 else -16); arrow(a0, a0 + Vector2(36, 0))
	_too_fast(mouse)

func _paint_hilt() -> void:
	_blade_bench(1.0 if ph == 0 else 2.0)
	if ph == 0:
		var st := _seat(); var gh := _guard_h(); var g5 := P("leaf", 5)
		for k in 3: R(st.x - 1, st.y - gh + k * gh, 3, 2, Color(g5, 0.5 + 0.3 * sin(age * 5.0)))
		ring(st.x, st.y, 10.0 + sin(age * 5.0), 1.0, g5)
		if drag < 0: arrow(obj.lerp(st, 0.25), obj.lerp(st, 0.72))
	elif ph == 1:
		for k in _bands():
			var bx := _band_x(k); var c := P("gold", 4) if k == marks2.size() else Color(P("gold", 4), 0.45)
			if k < marks2.size(): c = P("leaf", 5) if float(marks2[k][1]) >= 0.85 else (P("gold", 4) if float(marks2[k][1]) >= 0.5 else P("cloth_red", 2))
			R(bx - 1, BY - 14, 3, 5, c); R(bx - 1, BY + 10, 3, 5, c)
		if marks2.is_empty() and not tracing:
			var cx := _band_x(0); arrow(Vector2(cx - 12, BY + 16), Vector2(cx - 12, BY - 14)); arrow(Vector2(cx + 12, BY - 16), Vector2(cx + 12, BY + 14))

# ---- the crossbow
func _stock_side(top: Callable) -> void:
	## The stock seen from the side, lying on two trestles: the butt sweeping down at the left, the flat fore-stock the bolt runs along.
	shadow_r(54, SURF - 3, 234, 3, 0.36)
	blk(58, 172, 22, SURF - 172 + 1, "wood", 2); blk(262, 146, 22, SURF - 146 + 1, "wood", 2)     # the trestles it rests on
	if make == "crossbow": spr("xstock_side", 0, 0)                                                        # 0.92.9: a carved tiller and butt with an iron butt plate
	elif make == "cannon":                                                                                 # 1.12.0: a short stock with a heavy butt
		cylh(ST0 - 8, LINE, ST1 - ST0 + 12, 24, "wood", 3); cylh(52, LINE - 4, 58, 40, "wood", 3); blk(44, LINE - 6, 10, 44, _mat(), _ms())
		for k in 5: R(ST0 + 12 + k * 44, LINE + 9, 22, 1, P("wood", 2))
	else:                                                                                                  # a bow's stave or a staff: one long piece, rounded underneath
		cylh(ST0 - 44, LINE, ST1 - ST0 + 80, 17 if make == "bow" else 20, "wood", 3)
		for k in 6: R(ST0 - 30 + k * 48, LINE + 8, 26, 1, P("wood", 2))
		blk(ST0 - 48, LINE + 1, 5, 15, "wood_light", 3); blk(ST1 + 34, LINE + 1, 5, 15, "wood_light", 3)
	for x in range(int(ST0), int(ST1)):
		var ty: float = top.call(float(x))
		if ty < LINE: R(x, ty, 1, LINE - ty, P("wood_light", 3)); R(x, ty, 1, 1, P("wood_light", 4))          # raw wood still standing proud of the line
		if ty > LINE: R(x, LINE, 1, ty - LINE + 1, P("wood_dark", 0))                                         # cut below it: a gouge

func _paint_plane() -> void:
	_stock_side(func(x: float) -> float: var i := int(x - ST0); return float(cols[i]) if i >= 0 and i < cols.size() else LINE)
	for x in range(int(ST0), int(ST1)): R(x, LINE, 1, 1, P("ink", 2) if x % 6 < 4 else P("wood_dark", 1))      # the pencil line
	for m in marks2: R(float(m[1]), float(m[2]) - 3, 1, 4, P("wood_light", 4)); R(float(m[1]) + 1, float(m[2]) - 5, 1, 3, P("wood_light", 4))      # torn fibres
	for k in 3:                                                                                            # the way the grain runs
		var ax := 172.0 + k * 54.0; R(ax, 70, 20, 1, Color(P("gold", 4), 0.7)); poly(PackedVector2Array([Vector2(ax + 20, 67), Vector2(ax + 25, 70), Vector2(ax + 20, 73)]), Color(P("gold", 4), 0.7))
	var m2 := mouse; var on := tracing and held; var ty := float(cols[clampi(int(m2.x - ST0), 0, cols.size() - 1)])  # the plane, riding on the wood
	var py := ty if on else minf(m2.y, ty)
	if m2.x > ST0 - 40 and m2.x < ST1 + 40:
		shadow_r(m2.x - 22, py, 36, 1, 0.3)
		spr("plane96", m2.x - 26, py - 27)
	if not on and marks2.is_empty() and gouge == 0.0 and val == 0.0: cue_ring(Vector2(ST0 + 14, LINE - 8), 12); arrow(Vector2(ST0 + 34, LINE - 26), Vector2(ST0 + 96, LINE - 26))
	_too_fast(Vector2(m2.x - 4, py - 10))

func _bow_tips(pull: float) -> Array:
	## Where the ends of the bow are, drawn back as far as the string is pulled.
	var bend := pull / 150.0
	return [Vector2(obj.x - 10.0 - 18.0 * bend, 150.0 - 60.0 + 7.0 * bend), Vector2(obj.x - 10.0 - 18.0 * bend, 150.0 + 60.0 - 7.0 * bend)]
func _stock_top() -> void:
	## The crossbow seen from above: the stock with its broad butt, the groove the bolt runs in, the nut, the stirrup at the front.
	shadow_r(40, 158, _bow_rest() - 30, 4, 0.22)
	spr("xstock_top", 0, 0)                                                                                # 0.92.9: rounded across its width, the groove the bolt runs in
	edge(PackedVector2Array([Vector2(_bow_rest() + 6, 143), Vector2(_bow_rest() + 22, 141), Vector2(_bow_rest() + 22, 159), Vector2(_bow_rest() + 6, 157)]), P("iron", 1), 2.0)      # the stirrup
	ballm(NUT.x, NUT.y, 7, "fur_cream", 2); R(NUT.x - 1, NUT.y - 6, 2, 12, P("fur_cream", 0))
func _bow_draw(pull: float) -> void:
	## The bow: thick at the middle, thinner toward each tip, with a notch at each end for the string. 0.92.0: in its metal's steps.
	var m := _mat(); var s := _ms(); var tp := _bow_tips(pull); var mid := Vector2(obj.x, obj.y)
	for side in [0, 1]:
		var tip: Vector2 = tp[side]; var n := 16; var prev := mid
		for i in range(1, n + 1):
			var a := float(i) / n; var q := Vector2(lerpf(mid.x, tip.x, a * a), lerpf(mid.y, tip.y + (mid.y - 150.0), a)); line(prev, q, 8.0 - 3.0 * a, P(m, 0)); prev = q
		prev = mid
		for i in range(1, n + 1):
			var a2 := float(i) / n; var q2 := Vector2(lerpf(mid.x, tip.x, a2 * a2), lerpf(mid.y, tip.y + (mid.y - 150.0), a2))
			line(prev, q2, 4.0 - 2.0 * a2, P(m, s)); line(prev, prev.lerp(q2, 0.5), 1, P(m, s + 2)); prev = q2
		ballm(tip.x, tip.y + (mid.y - 150.0), 2.5, "iron", 2)
	blk(mid.x - 5, mid.y - 7, 10, 14, "iron", 2)
func _paint_string() -> void:
	_stock_top()
	if ph == 0:
		var seat := Vector2(_bow_rest() + 4.0, 150.0)
		if drag < 0: ring(seat.x, seat.y, 10.0 + sin(age * 5.0), 1.0, P("leaf", 5)); arrow(obj.lerp(seat, 0.2) + Vector2(0, -74), obj.lerp(seat, 0.75) + Vector2(0, -74))
		_bow_draw(0.0); return
	_bow_draw(val)
	var tp := _bow_tips(val); var sx := _bow_rest() - val; var sc := P("cloth_white", 3)
	line(tp[0], Vector2(sx, 150), 1, sc); line(tp[1], Vector2(sx, 150), 1, sc)
	var ok := absf(sx - NUT.x) <= 2.0 * ease; var kc := P("leaf", 5) if ok else (P("gold", 4) if sx > NUT.x else P("cloth_red", 2))
	R(NUT.x - 2 * ease - 1, 128, 4 * ease + 2, 44, Color(P("leaf", 5), 0.25 + 0.1 * sin(age * 5.0))); R(NUT.x, 126, 1, 48, P("leaf", 5))
	if drag == 1: ballm(sx, 150, 4, "leaf" if ok else ("gold" if sx > NUT.x else "cloth_red"), 3)        # the knot in the hand: green on the nut
	else: ballm(sx, 150, 2.5, "cloth_white", 3)
	if drag == 1 and not ok: R(sx - 1, 160, 3, 3, kc)
	if drag < 0 and val <= 0.0: cue_ring(Vector2(sx, 150), 10); arrow(Vector2(sx - 14, 132), Vector2(sx - 70, 132))

func _paint_trigger() -> void:
	# the whole crossbow from the side, the lock shown large: the nut turning in its seat, the trigger hung on a pin below it
	var fl := done_t >= 0.0; var m := _mat()
	shadow_r(54, SURF - 3, 234, 3, 0.36)
	blk(58, 176, 22, SURF - 176 + 1, "wood", 2); blk(262, 138, 22, SURF - 138 + 1, "wood", 2)
	spr("xstock_lock", 0, 0)
	disc(NUTC.x, NUTC.y, 23, P("ink", 0)); disc(NUTC.x, NUTC.y, 22, P("ink", 2))               # the seat cut for the nut
	var piv := Vector2(208, 130); var tip := NUTC + Vector2.from_angle(deg_to_rad(SEAR)) * 20.0; var pull := 5.0 if fl else 0.0      # the trigger
	barm(tip, piv, 3, "iron", 3); barm(piv, TRIG + Vector2(-pull, 0), 3, "iron", 3)
	ballm(piv.x, piv.y, 3, "iron", 4)
	var a := deg_to_rad(val)                                                                                # the nut, turned by hand
	ballm(NUTC.x, NUTC.y, 19, "fur_cream", 2)
	for f in [-1.0, 1.0]:
		var fa: float = a + PI + f * 0.5; barm(NUTC + Vector2.from_angle(fa) * 14.0, NUTC + Vector2.from_angle(fa) * 25.0, 5, "fur_cream", 2)
	var notch := PackedVector2Array([NUTC + Vector2.from_angle(a) * 19.0 + Vector2.from_angle(a + PI / 2.0) * 5.0, NUTC + Vector2.from_angle(a) * 19.0 - Vector2.from_angle(a + PI / 2.0) * 5.0, NUTC + Vector2.from_angle(a) * 11.0])
	fill(notch, P("ink", 2)); edge(notch, P("fur_cream", 0))                                          # the notch the trigger catches in
	ballm(NUTC.x, NUTC.y, 3, "iron", 3)
	blk(330, 90, 8, 44, m, _ms()); edge(PackedVector2Array([Vector2(338, 104), Vector2(358, 100), Vector2(358, 128), Vector2(338, 124)]), P("iron", 1), 2.0)      # the bow end on, and the stirrup
	var fingers := NUTC + Vector2.from_angle(a + PI - 0.5) * 25.0
	if fingers.y > NUTC.y - 8.0: fingers = NUTC + Vector2(0, -16)
	var bolt_x := NUTC.x + 12.0 if not fl else NUTC.x + 12.0 + minf(1.0, done_t * 3.0) * 400.0
	if not fl: line(Vector2(332, 112), fingers, 1, P("cloth_white", 3))                                    # the string drawn back to the nut
	else: var t := minf(1.0, done_t * 3.0); line(Vector2(332, 112), Vector2(332 - 6.0 * (1.0 - t), 112), 1, P("cloth_white", 3))
	cylh(bolt_x, 106, 136, 3, "wood", 2); blk(bolt_x + 136, 104, 8, 7, m, _ms())                            # the bolt in the groove, and its fletching
	R(bolt_x - 4, 104, 8, 2, P("cloth_red", 2)); R(bolt_x - 4, 109, 8, 2, P("cloth_red", 2))
	if ph == 0:
		var ok := absf(wrapf(val - SEAR, -180.0, 180.0)) <= 3.0 * ease
		ring(tip.x, tip.y, 6.0 + sin(age * 5.0), 1.5, P("leaf", 5) if ok else P("gold", 4))
		for k in 24: var ta := TAU * k / 24.0; R(NUTC.x + cos(ta) * 34 - 1, NUTC.y + sin(ta) * 34 - 1, 2, 2, Color(P("gold", 4), 0.3 + 0.3 * float(k == int(age * 8.0) % 24)))
		if drag < 0 and scores.size() == 2: _tri(NUTC + Vector2(34, -3), Vector2(0, 1), P("gold", 4)); _tri(NUTC + Vector2(-34, 3), Vector2(0, -1), P("gold", 4))
		if drag == 0 and ok: ring(NUTC.x, NUTC.y, 30.0, 2.0, P("leaf", 5))
	elif not fl: cue_ring(Vector2(TRIG.x + 3, TRIG.y - 12), 12)

# ---- leather
func _board() -> void:
	## The cutting board: a green mat ruled in a grid.
	shadow_r(66, 248, 260, 4, 0.3); blk(70, 28, 252, 222, "cloth_teal", 1)
	for k in 9: R(71, 40 + k * 24, 250, 1, P("cloth_teal", 2))
	for k in 10: R(80 + k * 24, 29, 1, 220, P("cloth_teal", 2))
func _hide_draw() -> void:
	## The cutting board, and the hide laid on it.
	_board()
	var hide := PackedVector2Array([Vector2(96, 44), Vector2(150, 36), Vector2(250, 40), Vector2(300, 52), Vector2(306, 120), Vector2(298, 210), Vector2(240, 230), Vector2(150, 226), Vector2(94, 214), Vector2(86, 130)])
	spr("hide96", 0, 0)                                                                                     # 0.92.9: soft leather, its edges rolled over
func _piece_pts() -> PackedVector2Array:
	var pts := PackedVector2Array()
	for p in PATTERN[slot]: pts.append(_pat(p))
	return pts
func _paint_cut() -> void:
	_hide_draw()
	if done_t >= 0.0 or ps >= _path_total() - 0.5: spr("lpiece_%s" % slot, 0, 0)
	_path_draw(P("leather", 0), P("cloth_white", 3))
	var k := mouse                                                                                          # the knife
	barm(k, k + Vector2(10, -16), 1, "steel", 4); barm(k + Vector2(10, -16), k + Vector2(20, -32), 3, "wood_dark", 3)
	_too_fast(k + Vector2(6, -10))
func _leather_piece() -> void:
	## The cut piece on the board: its outline, and the seam line pricked along it.
	_board()
	spr("lpiece_%s" % slot, 0, 0)                                                                         # 0.92.9: the cut piece, its edges rolled over
	var sp := _seam_pts()
	for i in sp.size() - 1:
		if i % 2 == 0: line(sp[i], sp[i + 1], 1, P("leather", 1))
func _paint_punch() -> void:
	_leather_piece()
	var first := true
	for s in spots:
		var p: Vector2 = s.p
		if s.done: disc((s.at as Vector2).x, (s.at as Vector2).y, 2, P("ink", 0)); R((s.at as Vector2).x - 1, (s.at as Vector2).y + 2, 3, 1, P("leather", 4))
		else:
			R(p.x - 3, p.y, 7, 1, P("gold", 4)); R(p.x, p.y - 3, 1, 7, P("gold", 4))
			if first and spots.all(func(q): return not q.done): cue_ring(p, 7)
			first = false
	var m := mouse                                                                                          # the punch
	shadow_e(m.x + 2, m.y + 1, 3, 1); cylv(m.x - 1, m.y - 18, 3, 16, "steel", 3); blk(m.x - 3, m.y - 23, 7, 6, "steel", 2); R(m.x, m.y - 2, 1, 2, P("steel", 0))
func _paint_stitch() -> void:
	_leather_piece()
	for i in vals.size(): var h: Vector2 = vals[i]; disc(h.x, h.y, 2, P("ink", 0))
	var thr := "cloth_white" if grade <= 1 else "straw"
	for i in marks2.size():
		var a: Vector2 = vals[i]; var b: Vector2 = vals[i + 1]; line(a + (b - a) * 0.15, b - (b - a) * 0.15, 2, P(thr, 3)); R(a.x + (b.x - a.x) * 0.5, a.y + (b.y - a.y) * 0.5 - 1, 1, 1, P(thr, 1))
	for t in trail: R((t as Vector2).x - 1, (t as Vector2).y - 1, 2, 2, Color(P("cloth_red", 2), 0.7))
	var k := marks2.size() + 1
	if k < vals.size():
		var nx: Vector2 = vals[k]; cue_ring(nx, 5.0)
		if tracing and held: line(vals[k - 1], obj, 1, P(thr, 3))
	var n := obj if (tracing and held) else (vals[mini(k - 1, vals.size() - 1)] as Vector2)               # the needle
	barm(n, n + Vector2(12, -12), 1, "steel", 4); R(n.x + 11, n.y - 13, 2, 2, P("steel", 5))
	if marks2.is_empty() and not tracing and vals.size() > 1: arrow((vals[0] as Vector2) + Vector2(0, 16), (vals[1] as Vector2) + Vector2(0, 16))

# ---- plate
func _paint_shape() -> void:
	# the form: a rounded stake head on its post, set in a stump
	var m := _mat(); var s := _ms(); var n := top_step(m)
	shadow_r(162, SURF - 3, 68, 3, 0.4)
	blk(166, 196, 60, SURF - 196 + 1, "bark", 3); cylv(188, 150, 16, 46, "iron", 2)
	var fp := PackedVector2Array()
	for i in 41: var x := FORM_C - FORM_R + 2.0 * FORM_R * i / 40.0; fp.append(Vector2(x, _form_y(x)))
	fp.append(Vector2(FORM_C + FORM_R, _form_y(FORM_C + FORM_R) + 8)); fp.append(Vector2(FORM_C - FORM_R, _form_y(FORM_C - FORM_R) + 8))
	fill(fp, P("iron", 2)); edge(fp, P("iron", 0))
	for x3 in range(int(FORM_C - FORM_R) + 1, int(FORM_C + FORM_R)):                                         # 0.92.9: its crown polished bright, rounding into shade
		var fy3 := roundf(_form_y(float(x3))); var lit3 := 1.0 - absf(float(x3) - (FORM_C - 24.0)) / FORM_R
		R(x3, fy3 + 1, 1, 2, P("iron", 5 if lit3 > 0.55 else 4)); R(x3, fy3 + 3, 1, 3, P("iron", 4 if lit3 > 0.3 else 3))
	for mk in marks2: R(float(mk[0]) - 3, float(mk[1]) - 1, 6, 2, P("cloth_red", 2))
	for x in range(int(FORM_C - FORM_R - 6), int(FORM_C + FORM_R + 7)):                                     # the plate, laid over it and struck down onto it
		var y := _plate_y(float(x)); R(x, y - 5, 1, 6, P(m, 0)); R(x, y - 4, 1, 4, P(m, s)); R(x, y - 4, 1, 1, P(m, mini(s + 2, n))); R(x, y - 1, 1, 1, P(m, maxi(s - 1, 1)))
		_fleck(x, float(x), y - 2.0, 2.0)
	for i in spots.size():
		var sp: Dictionary = spots[i]; var sx := float(sp.x); var py := _plate_y(sx)
		if not sp.done:
			var c := P("leaf", 5) if i == aim else P("gold", 4); _tri(Vector2(sx, py - 8), Vector2(0, 1), c)
			for y2 in range(int(py) + 2, int(_form_y(sx)), 3): R(sx, y2, 1, 2, Color(c, 0.7))                  # the gap still to close
		else: ballm(sx, py - 11, 2.5, "leaf" if float(sp.sc) >= 0.85 else ("gold" if float(sp.sc) >= 0.5 else "cloth_red"), 3)
	_hammer(hx, _plate_y(hx) - 5.0, true, float(spots[aim].want) if aim >= 0 else -1.0)
	if spots.all(func(q): return not q.done) and not raising: cue_ring(Vector2(hx, _plate_y(hx) - 36.0), 15)

func _round(pts: PackedVector2Array, s: int) -> void:
	## A curved plate: brightest toward the upper left where it bulges toward the lamp, darker toward its edges. 0.92.9: the tones are the
	## outline shrunk toward that bright spot, so they follow the plate's own shape instead of running in upright stripes.
	var m := _mat(); var n := top_step(m); var lo := Vector2(INF, INF); var hi := Vector2(-INF, -INF)
	for q in pts: lo = Vector2(minf(lo.x, q.x), minf(lo.y, q.y)); hi = Vector2(maxf(hi.x, q.x), maxf(hi.y, q.y))
	var c := lo.lerp(hi, 0.5) + (hi - lo) * Vector2(-0.16, -0.18)
	fill(pts, P(m, maxi(1, s - 1)))
	for k in [[0.86, s], [0.52, s + 1], [0.2, s + 2]]:
		var inner := PackedVector2Array()
		for q in pts: inner.append((c + (q - c) * float(k[0])).round())
		for part in Geometry2D.intersect_polygons(inner, pts): fill(part, P(m, clampi(int(k[1]), 1, n)))         # kept inside the outline, notches and all
	edge(pts, P(m, 0))
func _plate_piece() -> void:
	## The piece itself, seen from the front, in its metal: a helm, a cuirass, a gauntlet or a greave.
	var m := _mat(); var s := _ms(); var n := top_step(m); var dk := P(m, maxi(1, s - 1)); var lt := P(m, mini(n, s + 2))
	shadow_e(200, 204, 78, 9)
	match slot:
		"head":
			var dome := PackedVector2Array()
			for i in 25: dome.append(Vector2(196 + cos(PI + PI * i / 24.0) * 62, 136 + sin(PI + PI * i / 24.0) * 76))
			for q in [Vector2(258, 190), Vector2(232, 202), Vector2(214, 176), Vector2(178, 176), Vector2(160, 202), Vector2(134, 190)]: dome.append(q)
			_round(dome, s)
			R(195, 62, 2, 64, lt)                                                                            # the ridge over the crown
			blk(132, 126, 128, 14, m, maxi(1, s - 1)); R(133, 127, 126, 2, P(m, s))                          # the brow band
			for ex in [150.0, 206.0]: R(ex, 148, 36, 6, P("ink", 0)); R(ex, 153, 36, 1, P("ink", 2))        # the eye slits
			blk(190, 138, 12, 36, m, s); R(191, 139, 3, 34, lt)                                              # the nasal
		"hands":
			_round(PackedVector2Array([Vector2(104, 96), Vector2(158, 108), Vector2(158, 156), Vector2(104, 168)]), s)          # the flared cuff
			R(106, 100, 50, 2, lt)
			_round(PackedVector2Array([Vector2(156, 108), Vector2(208, 102), Vector2(214, 160), Vector2(156, 156)]), s)         # the back of the hand
			for k in 4:
				var x := 212.0 + k * 19.0; _round(PackedVector2Array([Vector2(x, 102 + k * 3), Vector2(x + 18, 103 + k * 3), Vector2(x + 18, 159 - k * 3), Vector2(x, 160 - k * 3)]), s - (1 if k >= 2 else 0))
			_round(PackedVector2Array([Vector2(166, 156), Vector2(194, 160), Vector2(200, 190), Vector2(178, 196)]), s)          # the thumb
		"feet":
			_round(PackedVector2Array([Vector2(168, 44), Vector2(224, 44), Vector2(232, 66), Vector2(224, 158), Vector2(174, 158), Vector2(162, 66)]), s)      # the greave
			R(190, 48, 12, 6, dk); R(168, 64, 60, 1, dk)
			for k in 3:
				var y := 158.0 + k * 12.0; _round(PackedVector2Array([Vector2(172 + k * 4, y), Vector2(228 + k * 10, y), Vector2(236 + k * 12, y + 14), Vector2(172 + k * 4, y + 14)]), s - (1 if k >= 1 else 0))
			_round(PackedVector2Array([Vector2(182, 194), Vector2(262, 194), Vector2(276, 210), Vector2(182, 210)]), s - 1)
		_:
			var cu := PackedVector2Array([Vector2(140, 58), Vector2(170, 52), Vector2(196, 66), Vector2(222, 52), Vector2(252, 58), Vector2(258, 96), Vector2(246, 110), Vector2(250, 168), Vector2(196, 180), Vector2(142, 168), Vector2(146, 110), Vector2(134, 96)])
			_round(cu, s); line(Vector2(196, 68), Vector2(196, 178), 1, lt)                                   # the ridge down the front
			line(Vector2(170, 53), Vector2(196, 67), 2, lt); line(Vector2(222, 53), Vector2(196, 67), 2, lt)     # the rolled neck edge
			for k in 2: _round(PackedVector2Array([Vector2(144 + k * 2, 168 + k * 14), Vector2(248 - k * 2, 168 + k * 14), Vector2(248 - k * 2, 184 + k * 14), Vector2(144 + k * 2, 184 + k * 14)]), s - 1)
	if sid != "rivet":                                                                                     # the rivets set in the step before
		for r in riv: _rivet_draw(r)
func _rivet_draw(sp: Dictionary) -> void:
	var p: Vector2 = sp.p; var r := 4.0 if int(sp.big) == 1 else 3.0; var m := _mat()
	if not sp.done: ballm(p.x, p.y, r + 1.0, m, _ms() + 1); return
	var flat := clampf(float(sp.pw) / float(sp.want), 0.3, 1.8); var rr := roundf(r + flat * 1.2)
	ballm(p.x, p.y, rr + 1.0, m, _ms()); R(p.x - rr + 2, p.y - 1, rr, 1, P(m, mini(top_step(m), _ms() + 2)))
	if float(sp.pw) > float(sp.want) + 0.2: line(p + Vector2(-2, -2), p + Vector2(2, 2), 1, P("ink", 0))      # split
func _paint_rivet() -> void:
	_plate_piece()
	for i in spots.size():
		_rivet_draw(spots[i])
		if not spots[i].done: ring((spots[i].p as Vector2).x, (spots[i].p as Vector2).y, 8.0 + sin(age * 5.0 + i), 1.0, P("leaf", 5) if i == aim else Color(P("gold", 4), 0.8))
	_hammer(hx, hy - 2.0, true, float(spots[aim].want) if aim >= 0 else -1.0, 0.07)
func _paint_strap() -> void:
	_plate_piece()
	for i in spots.size():
		var s: Dictionary = spots[i]; var b: Vector2 = s.b; var d: Vector2 = s.d; var n := d.orthogonal()
		var start := b - d * float(s.an); var tail := _tail(s)
		var pts := PackedVector2Array([start + n * 5.0, tail + n * 5.0, tail - n * 5.0, start - n * 5.0]); fill(pts, P("leather", 2)); edge(pts, P("leather", 0))
		line(start + n * 3.0, tail + n * 3.0, 1, P("leather", 3))
		var want := 8.0 + 9.0 * float(s.want); var on := drag == i and absf(float(s.pull) - want) <= 1.5 * ease
		for k in 5:
			var hp := _hole_at(s, k)
			if (hp - b).dot(d) > -float(s.an) + 4.0 and (hp - b).dot(d) < float(s.pull) + 18.0: disc(hp.x, hp.y, 1, P("ink", 0))
			if k == int(s.want) and not s.done:
				var rc := P("gold", 4)
				if drag == i: rc = P("leaf", 5) if on else (P("gold", 4) if float(s.pull) < want else P("cloth_red", 2))
				ring(hp.x, hp.y, 4.0, 1.0, rc)
		ringm(b.x, b.y, 8, 3, "brass", 3); barm(b - d * 4.0, b + d * 3.0, 1, "brass", 4)                   # the buckle and its prong
		if not s.done and drag < 0: cue_ring(tail, 7.0)
	if drag < 0 and spots.all(func(q): return not q.done):
		var s0: Dictionary = spots[0]; var t0 := _tail(s0); arrow(t0 + (s0.d as Vector2) * 10.0 + (s0.d as Vector2).orthogonal() * 14.0, t0 + (s0.d as Vector2) * 32.0 + (s0.d as Vector2).orthogonal() * 14.0)

# ---- the charm
func _charm_draw(stone_at: Vector2, rim: float, pad := true) -> void:
	## The charm close up on the jeweler's pad: its frame in its metal, the bail it hangs from, the stone in its bezel.
	var fr := _frame_ramp(); var fs := 3 if fr != "leaf_dark" else 2; var fn := top_step(fr); var r := _rad(); var sr := _stone_r()
	if pad: blk(112, 22, 168, 222, "leather", 1); R(113, 23, 166, 2, P("leather", 2))                               # 0.92.9: the jeweler's pad, stitched round its edge
	for k in (26 if pad else 0): R(120 + k * 6, 29, 3, 1, P("leather", 3)); R(120 + k * 6, 236, 3, 1, P("leather", 2))
	for k in (34 if pad else 0): R(119, 32 + k * 6, 1, 3, P("leather", 3)); R(272, 32 + k * 6, 1, 3, P("leather", 2))
	if grade != 3 and pad: shadow_e(CC.x + 3, CC.y + r + 2, r * 0.8, 3)
	var bj := CC + Vector2(0, -r - 12)                                                                      # the bail
	ringm(bj.x, bj.y, 9, 4, fr, fs)
	match grade:
		3:                                                                                                   # a signet: the band below it
			ringm(CC.x, CC.y + r + 22, 26, 8, fr, fs)
		6:                                                                                                   # a compass: eight points around it
			for k in 8:
				var a := TAU * k / 8.0 + PI / 8.0; var pl := 16.0 if k % 2 == 0 else 9.0
				var pt := PackedVector2Array([CC + Vector2.from_angle(a) * (r + pl), CC + Vector2.from_angle(a + 0.16) * (r - 2), CC + Vector2.from_angle(a - 0.16) * (r - 2)])
				fill(pt, P(fr, fs + (1 if cos(a) + sin(a) < 0.0 else 0))); edge(pt, P(fr, 0))
	if grade == 5:                                                                                           # a locket: a rounded shield
		var lk := PackedVector2Array()
		for i in 33: var a2 := -PI / 2.0 + TAU * i / 32.0; lk.append(CC + Vector2(cos(a2) * r, sin(a2) * r * (1.0 if sin(a2) < 0.0 else 1.22)))
		fill(lk, P(fr, fs)); edge(lk, P(fr, 0))
	else: discm(CC.x, CC.y, r + 1, fr, fs)
	ring(CC.x, CC.y, r - 3, 2, P(fr, mini(fn, fs + 1))); ring(CC.x, CC.y, r - 6, 1, P(fr, maxi(1, fs - 1)))
	if grade == 2:                                                                                           # a token's milled edge
		for k in 36: R(CC.x + cos(TAU * k / 36.0) * (r - 1) - 1, CC.y + sin(TAU * k / 36.0) * (r - 1) - 1, 2, 2, P(fr, maxi(1, fs - 1)))
	if grade == 1:                                                                                           # leaves worked round the frame
		for k in 4: var la := TAU * k / 4.0 + PI / 4.0; ballm(CC.x + cos(la) * (r - 10), CC.y + sin(la) * (r - 10), 6, fr, fs)
	disc(CC.x, CC.y, sr + 5, P(fr, 0)); disc(CC.x, CC.y, sr + 4, P(fr, maxi(1, fs - 1)))                    # the bezel cup
	var st := _stone_ramp()
	if stone_at != Vector2.INF:
		if stone_at.distance_to(CC) > 4.0: shadow_e(stone_at.x + 2, stone_at.y + sr - 1, sr * 0.8, 2)
		ballm(stone_at.x, stone_at.y, sr + 1, st, 2)
		_ringc(stone_at.x, stone_at.y, sr - 2.0, 2, P(st, mini(top_step(st), 3)), 1, sr * 0.5)              # the light coming back up through the stone
		if grade == 1:                                                                                      # a four-leaf clover, carved in the stone
			for k in 4: disc(stone_at.x + cos(TAU * k / 4.0 + PI / 4.0) * 6.0, stone_at.y + sin(TAU * k / 4.0 + PI / 4.0) * 6.0, 5, P(st, 1))
		if grade == 6:                                                                                      # a star cut in the stone
			for k in 4: line(stone_at + Vector2.from_angle(TAU * k / 4.0) * (sr - 3), stone_at - Vector2.from_angle(TAU * k / 4.0) * (sr - 3), 1, P(st, 3))
		R(stone_at.x - sr * 0.45, stone_at.y - sr * 0.45, 2, 2, P("foam", 2))                              # its glint, flashing now and then
		if int(age * 2.0) % 5 == 0: R(stone_at.x - sr * 0.45 - 2, stone_at.y - sr * 0.45, 6, 1, P("foam", 1))
	if rim > 0.0:                                                                                          # the rim pushed down over the stone's edge
		var s := 0.0
		while s < rim:
			var a3 := -PI / 2.0 + TAU * s; R(CC.x + cos(a3) * (sr + 2) - 1, CC.y + sin(a3) * (sr + 2) - 1, 3, 3, P(fr, fn)); s += 0.005
func _paint_set() -> void:
	_charm_draw(obj if ph == 0 else CC, (ps / _path_total()) if ph >= 1 and _path_total() > 0.0 else 0.0)
	if ph == 0:
		if drag < 0: ring(CC.x, CC.y, _stone_r() + 8.0 + sin(age * 5.0), 1.0, P("leaf", 5)); arrow(obj.lerp(CC, 0.22), obj.lerp(CC, 0.6))
		else: R(CC.x - 5, CC.y, 11, 1, P("leaf", 5)); R(CC.x, CC.y - 5, 1, 11, P("leaf", 5))
		return
	_path_draw(Color(0, 0, 0, 0), P("gold", 4))
	if tracing and held: var m := mouse; barm(m, m + Vector2(16, -16), 2, "steel", 4); barm(m + Vector2(16, -16), m + Vector2(30, -30), 5, "wood_dark", 3)      # the pusher
	if not tracing and ps <= 0.0:
		var rr := _stone_r() + 14.0; arrow(CC + Vector2.from_angle(deg_to_rad(-82.0)) * rr, CC + Vector2.from_angle(deg_to_rad(-38.0)) * rr)
	_too_fast(mouse)
func _paint_solder() -> void:
	_charm_draw(CC, 1.0)
	var j := _joint(); var flow := clampf((val - 0.7) / 0.3, 0.0, 1.0)
	ballm(j.x, j.y, 3, "silver", 2 + int(flow * 2.0))                                                       # the bead of solder, running into the joint as it melts
	if flow > 0.0: R(j.x - 2 - 5 * flow, j.y - 1, 4 + 10 * flow, 3, P("silver", 4))
	if val > 1.0: disc(j.x, j.y + 4, 5, Color(P("ash", 1), clampf((val - 1.0) * 3.0, 0.0, 0.7)))          # scorched
	var on := drag == 0 and obj.distance_to(j) < 5.0 * ease + 1.0
	ring(j.x, j.y, 5.0 * ease + 2.0 + (0.0 if drag == 0 else sin(age * 5.0)), 1.0, P("leaf", 5) if on else P("gold", 4))
	var t := obj if drag == 0 else Vector2(300, 200)                                                       # the iron: a hot copper tip on a rod with a wooden handle
	barm(t, t + Vector2(10, -10), 2, "copper", 3); barm(t + Vector2(10, -10), t + Vector2(32, -32), 2, "steel", 3); barm(t + Vector2(32, -32), t + Vector2(56, -56), 5, "wood_dark", 3)
	if on: disc(t.x, t.y, 2, P("fire", 3)); glow(t, 16, P("fire", 3), 0.4)
	meter_v(360, 24, 110, val, 0.82 - 0.08 * (ease - 1.0), 0.98 + 0.08 * (ease - 1.0), "", 1.3)
	if drag < 0 and val <= 0.0: arrow(t + Vector2(-8, -8), t.lerp(j, 0.7))
func _paint_polish() -> void:
	_charm_draw(CC, 1.0)
	var fr := _frame_ramp(); var dull := P(fr, maxi(1, (2 if fr == "leaf_dark" else 3) - 1))
	for c in cols:                                                                                          # dull where it is still tarnished: a film of duller metal that shrinks as it is rubbed away
		var v := float(c[1])
		if v <= 0.15: continue
		var q := CC + (c[0] as Vector2); var rr := minf(4.0 if v > 0.5 else 2.0, _rad() - 1.0 - (c[0] as Vector2).length())
		if rr >= 1.0: disc(q.x, q.y, rr, dull)
	for m in marks2: var p2 := CC + (m[0] as Vector2); line(p2, p2 + Vector2(cos(float(m[1])), sin(float(m[1]))) * 9.0, 1, Color(P("ink", 1), 0.8))
	if val > 0.4:
		for k in 3:
			var a := age * 1.7 + k * 2.1; var g := CC + Vector2(cos(a) * _rad() * 0.7, sin(a * 1.3) * _rad() * 0.6); var gl := Color(P("foam", 2), val * 0.9)
			R(g.x - 3, g.y, 7, 1, gl); R(g.x, g.y - 3, 1, 7, gl)
	bar_h(296, 236, 80, val, P("leaf", 4))
	var m3 := mouse                                                                                         # the cloth
	if tracing and held: discm(m3.x, m3.y, 11, "petal_white", 2); R(m3.x - 4, m3.y - 2, 8, 1, P("petal_white", 1))
	if not tracing and val <= 0.0: cue_ring(CC, 14.0)
	_too_fast(m3)

# ---- tools
const HX := 150.0               # where the haft stands in the vise
func _eye(sh: String) -> float: return 0.16 if sh == "axe" else 0.5
func _hafted(sh: String, ex: float, top: float, hang: float) -> void:
	## A finished tool: its head across the top of the haft, the haft running down from the eye.
	cylv(ex - 6, top - 2, 12, hang, "wood_light", 3)
	for k in int(hang / 14.0): R(ex - 3, top + 8 + k * 14, 1, 8, P("wood_light", 2))
	_piece_draw(sh, ex - _eye(sh) * float(pieces[sh].L), top + 10, 0.0, [0.0, 0.0], false)
	R(ex - 2, top - 2, 4, 3, P("wood_dark", 1))
func _paint_wedge() -> void:
	# the haft standing in the vise, the head on it, the wedge in the slot cut down the haft's end
	shadow_r(HX - 26, SURF - 3, 52, 3, 0.4)
	spr("vise96", 0, 0)                                                                                     # 0.92.9: the vise: cast jaws faced with steel, its screw and T-bar
	cylv(HX - 7, 84, 14, 96, "wood_light", 3)
	for k in 6: R(HX - 3, 104 + k * 12, 1, 8, P("wood_light", 2))
	var hs := shape; var L := float(pieces[hs].L)
	_piece_draw(hs, HX - _eye(hs) * L, 96, 0.0, [0.0, 0.0], false)
	var wt := _wedge_top(); blk(HX - 3, wt, 7, 104 - wt, "wood_dark", 2); R(HX - 2, wt + 1, 1, 102 - wt, P("wood_dark", 4))      # the wedge
	R(HX - 26, 84, 52, 1, P("gold", 4)); _tri(Vector2(HX - 27, 84), Vector2(1, 0), P("gold", 4), 3.0); _tri(Vector2(HX + 27, 84), Vector2(-1, 0), P("gold", 4), 3.0)      # flush is here
	if val > 1.05: line(Vector2(HX, 106), Vector2(HX - 2, 170), 1, P("ink", 0)); line(Vector2(HX - 2, 170), Vector2(HX + 1, 178), 1, P("ink", 0))      # split
	blk(222, 40, 96, 10, "wood_dark", 3)                                                                    # the rack on the wall, and the other head: on the bench waiting, or hafted and hung up
	for k in 2: blk(246 + k * 32, 50, 4, 8, "iron", 3)
	if make == "axes" and heads == 1: _hafted("axe", 262, 58, 128)
	elif make == "axes": _piece_draw("axe", 226, SURF - 7, 0.0, [0.0, 0.0], false)
	elif hs == "axe": _piece_draw("pick", 226, SURF - 7, 0.0, [0.0, 0.0], false)
	else: _hafted("axe", 262, 58, 128)
	_hammer(hx, wt, true, _even(_wedge_give()), 0.04 / _wedge_give())
	for k in 3: ballm(355 + k * 12, 145, 5, "gold" if k < int(vals[0]) else "iron", 3 if k < int(vals[0]) else 1)      # the blows so far, out of three
	if int(vals[0]) == 0 and not raising: cue_ring(Vector2(hx, wt - 31), 15)

func prize(c: Vector2) -> Vector2:
	## 1.7.2: the finished piece, held up whole. It is drawn by the same hand that drew it on the bench, carried to the middle.
	var hs := Vector2(70, 44); var home_at := Vector2(196, 126)
	match make:
		"blade": home_at = Vector2(196, BY); hs = Vector2((float(pieces[shape].L) + grip_len) * _zs() / 2.0 - 20.0, 16)
		"crossbow": home_at = Vector2((40.0 + _bow_rest() + 22.0) / 2.0, 150); hs = Vector2((_bow_rest() - 18.0) / 2.0 - 16.0, 14)
		"plate": home_at = Vector2(196, 130); hs = Vector2(62, 60)
		"charm": home_at = CC; hs = Vector2(_rad() + 4.0, _rad())
		"tool": hs = Vector2(10, 60)
		"bow", "axes", "cannon", "staff": draw_set_transform(O); big_arm(wtype, c); draw_set_transform(O + _kick); return {"bow": Vector2(24, 70), "axes": Vector2(34, 54), "cannon": Vector2(78, 30), "staff": Vector2(92, 30) if wtype == "staff" else Vector2(72, 30)}[make]
	draw_set_transform(O + (c - home_at).round())
	match make:
		"blade": _blade_bench(2.0)
		"crossbow":
			obj = Vector2(_bow_rest(), 150); _stock_top(); _bow_draw(12.0); var tp := _bow_tips(12.0); var nx := _bow_rest() - 30.0
			for q in tp: line(q, Vector2(nx, 150), 1, P("cloth_white", 3))
		"leather":
			spr("lpiece_%s" % slot, 0, 0)
			for i in marks2.size():
				if i + 1 < vals.size() and vals[i] is Vector2: line((vals[i] as Vector2).lerp(vals[i + 1], 0.15), (vals[i] as Vector2).lerp(vals[i + 1], 0.85), 2, P("straw", 3))
		"plate": _plate_piece()
		"charm": _charm_draw(CC, 1.0, false)
		"tool": _hafted(shape, 196, 70, 122)
	draw_set_transform(O + _kick); return hs
func setting() -> Array: return LEATHER_TOP if make == "leather" else (CHARM_TOP if make == "charm" else FORGE_TOP)      # 1.7.2: leather on a plain bench, charms on velvet, iron on scorched oak
