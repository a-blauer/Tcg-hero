class_name WorkGame
extends Control
## One piece of hand work at a station, done with the mouse. Each kind of work (a sheet of paper, a pot of ink, a pressed card...)
## is a subclass: it draws its own bench in whole pixels, reads the hand, and marks each step from 0 to 1.
## Nothing here is timed against the player: the skill is in a steady hand, not a fast one.

signal finished(q: float)       # the work is done; q is how well, 0 to 1
signal stepped                  # the step or the hint changed

const W := 392                  # the bench itself: everything a piece of work is drawn and measured in
const H := 262
const SW := 640                 # the whole screen, which the task has to itself
const SH := 360
const O := Vector2(40, 64)      # where the bench sits on the screen
const INK := Color("241a16")
const PAPER := Color("f3e7c9")
const WOOD := Color("8a5a34")
const WOOD_D := Color("5e3a22")
const WOOD_L := Color("b07a48")
const IRON := Color("5f5b68")
const IRON_D := Color("403c48")
const IRON_L := Color("9a96a6")
const WALL := Color("3b3140")
const WALL_D := Color("2e2633")
const BENCH := Color("7a4e2c")
const GOLD := Color("e8b230")
const GREEN := Color("7ad06a")
const RED := Color("e0584a")

var steps: Array = []           # what the steps are called, in order
var scores: Array = []          # [name, 0..1] for each thing that was judged
var step := 0
var hint := ""                  # one plain line: what to do right now
var over := false
var ease := 1.0                 # how wide the green bands are
var tool_note := ""             # what this machine does for you, in a line
var batch := 1                  # how many runs' worth this piece of work turns out: the station model's measure
var opts := {}                  # what kind of stuff is on the bench
var tier := 1                   # which equipment model stands here: the bench is drawn as that machine
var mouse := Vector2(W / 2.0, H / 2.0)
var held := false
var age := 0.0
var rng := RandomNumberGenerator.new()
var pops := []                  # short words that float up from where something happened
var ending := -1.0              # counts down from the last touch to the result
var result_q := 0.0
var carried := false           # 1.7.1: the button was already down when this piece began (see hold_on): its letting go is caught in _input, as the bench it was pressed on is gone
var float_at := Vector2(30, 258)       # 1.7.1: where what a piece made rises from: clear of anything the hand is still working at
var runs_on := false           # 1.7.1: a machine that never stops between pieces: the next run comes straight on, with no shadow over the bench
var last_piece := {}           # 0.95.0: what the last piece at this bench left for this one: the fire still hot, the press still turning (see leave())
var view := "side"              # how the bench is seen: from the side (a wall, the bench along the bottom) or from above (the bench top)
static var _meta := {}          # where each sprite lies in the atlas

func _init() -> void:
	custom_minimum_size = Vector2(SW, SH); mouse_filter = Control.MOUSE_FILTER_STOP; clip_contents = true; rng.randomize(); texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if _meta.is_empty():
		_meta = JSON.parse_string(FileAccess.get_file_as_string("res://data/bench.json"))
		if FileAccess.file_exists("res://data/bench2.json"):                              # 0.92.9: the second atlas (art_src/art96_work.py): [x, y, w, h, ox, oy], drawn ox, oy from where it is asked for
			var m2 = JSON.parse_string(FileAccess.get_file_as_string("res://data/bench2.json"))
			for k in m2: _meta[k] = [m2[k][0], m2[k][1], m2[k][2], m2[k][3], 2, m2[k][4], m2[k][5]]
		var m3 = JSON.parse_string(FileAccess.get_file_as_string("res://data/bench3.json"))      # 1.7.2: the third (art_src/art172_bench3.py): worktops, what lies on them and what hangs over them
		for k in m3: _meta[k] = [m3[k][0], m3[k][1], m3[k][2], m3[k][3], 3]
	process_mode = Node.PROCESS_MODE_ALWAYS; mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND; size_flags_vertical = Control.SIZE_SHRINK_CENTER
func _ready() -> void: begin(); stepped.emit()

# ------------------------------------------------------------------ what a kind of work fills in
func begin() -> void: pass
func tick(_dt: float) -> void: pass
func paint() -> void: pass
func press(_p: Vector2) -> void: pass
func release(_p: Vector2) -> void: pass
func moved(_p: Vector2, _rel: Vector2) -> void: pass
func leave(_c: Dictionary) -> void: pass       # 0.95.0: a piece is done and the next follows straight on: note in c what carries over (read back from `last_piece` in begin())

# ------------------------------------------------------------------ the hand
static var unsteady := 0.0         # 1.7.2: the tests give the hand a tremble of this many pixels, to see that a bench is fair to a real one
var _wob := Vector2.ZERO
func at(p: Vector2) -> void:
	if unsteady > 0.0: var w := (_wob * 0.8 + Vector2(randfn(0.0, 1.0), randfn(0.0, 1.0)) * unsteady * 0.6); p += w - _wob; _wob = w
	var rel := p - mouse; mouse = p
	if not over and ending < 0.0: moved(p, rel)
func down(p: Vector2) -> void:
	at(p); held = true
	if not over and ending < 0.0: press(p)
func up() -> void:
	held = false
	if not over and ending < 0.0: release(mouse)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion: at(e.position - O)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed: down(e.position - O)
		else: at(e.position - O); up()

func hold_on(c: Dictionary) -> void:
	## Takes the hand over from the piece before, button down and all: a machine that never stops is not let go of between two runs.
	mouse = c.get("mouse", mouse); held = bool(c.get("held", false)); carried = held
func _input(e: InputEvent) -> void:
	if carried and e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and not e.pressed: carried = false; up()

func _process(dt: float) -> void:
	dt = minf(dt, 0.05); age += dt
	for k in faces.keys():                                            # 0.95.0: a card picture not drawn lately is let go
		if age - float(faces[k].used) > 4.0: (faces[k].vp as SubViewport).queue_free(); faces.erase(k)
	if not over: tick(dt)
	_thump = move_toward(_thump, 0.0, dt * 14.0); _tick_motes(dt)
	for p in pops.duplicate():
		p.t += dt
		if p.t > 1.1: pops.erase(p)
	if ending >= 0.0:
		ending -= dt
		if ending < 0.0 and not over: over = true; finished.emit(result_q)
	queue_redraw()

static var show_cursor := false   # 1.5.0: the tests' pictures mark the pointer with a red cross
static var draw_us := 0         # 0.92.0: time spent drawing benches, all told, in microseconds: the tests keep an eye on what a frame of a bench costs
static var draws := 0
func _draw() -> void:
	var t0 := Time.get_ticks_usec(); _draw_bench(); draw_us += Time.get_ticks_usec() - t0; draws += 1
func _draw_bench() -> void:
	_glows.clear()
	if view == "side": room_side()
	else: room_top()
	_kick = Vector2(roundf(sin(age * 71.0) * _thump), roundf(cos(age * 93.0) * _thump)) if _thump > 0.4 and bool(G.settings.get("shake", true)) else Vector2.ZERO
	if view == "side":
		draw_set_transform(O)
		for q in setting()[2]: spr(String(q[0]), q[1], q[2])
	draw_set_transform(O + _kick)                                     # from here on, everything is in the bench's own measure (1.7.2: a heavy blow jolts it)
	paint()
	_draw_motes(); _draw_prize()
	if show_cursor:                                                   # for pictures: where the pointer is, so the tool can be seen to sit on it
		draw_rect(Rect2(mouse.x - 3, mouse.y, 7, 1), Color(1, 0, 0, 0.9)); draw_rect(Rect2(mouse.x, mouse.y - 3, 1, 7), Color(1, 0, 0, 0.9))
	if ending >= 0.0: _draw_shine()
	draw_set_transform(Vector2.ZERO)
	_light()                                                          # 0.92.0: the lamp's light over it all, the dark at the edges, and the glow of what is hot
	draw_set_transform(O)
	for p in pops:
		var a := clampf(1.6 - float(p.t) * 1.5, 0.0, 1.0); var y := float(p.p.y) - float(p.t) * 16.0
		if p.has("k"): _badge(Vector2(float(p.p.x), y), int(p.k), a, float(p.t))      # 0.92.0: how a step went is shown, not said
		else: _pop_draw(p, a, y)
	draw_set_transform(Vector2.ZERO)
	_hint_plate()

func _pop_draw(p: Dictionary, a: float, y: float) -> void:
	## 0.92.0: a word that floats up from where something happened, cut down to what words are needed for: a good thing is a green tick, a
	## knock or a crack is a ring that spreads, a mistake is a red cross with its few words under it, and only a nudge (what to do instead)
	## is said in words alone.
	var c: Color = p.c; var x := float(p.p.x); var t := float(p.t)
	if c.is_equal_approx(GREEN): _badge(Vector2(x, y), 2, a, t); return
	if c.is_equal_approx(PAPER): ring(x, y - 8.0, 3.0 + t * 12.0, 1.0, Color(P("ui_paper", 4), a * 0.8)); return      # a knock: a ring that spreads and fades
	if c.is_equal_approx(RED): _badge(Vector2(x, y - 14.0), 0, a, t)
	var wd := ceilf((DB.fonts["Jersey10-Regular"] as Font).get_string_size(String(p.s), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x) + 2.0      # 2.1.2: as wide as its words are, and never past the edge of the bench ("Uncommon Honey Beetle" lost its last letter)
	text(String(p.s), clampf(x - wd / 2.0, 0.0, maxf(0.0, W - wd)), y, Color(c, a), int(wd), HORIZONTAL_ALIGNMENT_CENTER)

func _hint_plate() -> void:
	## What to do now, on a dark glass plate in a brass rim over the bench, and which step it is on a brass tag at its left. (0.92.0: drawn in the palette's own steps)
	var r := Rect2(O.x - 4, 33, W + 8, 23)
	draw_rect(r, P("ink", 0)); draw_rect(r.grow(-1), P("brass", 1)); draw_rect(Rect2(r.position.x + 1, r.position.y + 1, r.size.x - 2, 1), P("brass", 3)); draw_rect(r.grow(-2), Color(P("ink", 1), 0.96))
	draw_rect(Rect2(r.position.x + 2, r.position.y + 2, r.size.x - 4, 1), Color(P("ink", 3), 0.9))
	var f: Font = DB.fonts["Jersey10-Regular"]
	if step < steps.size():
		var t := Rect2(O.x, 37, 28, 15)
		draw_rect(t, P("brass", 0)); draw_rect(t.grow(-1), P("brass", 3)); draw_rect(Rect2(t.position.x + 1, t.position.y + 1, t.size.x - 2, 1), P("brass", 5)); draw_rect(Rect2(t.position.x + 1, t.end.y - 2, t.size.x - 2, 1), P("brass", 2))
		draw_string(f, Vector2(O.x, 49), "%d/%d" % [step + 1, steps.size()], HORIZONTAL_ALIGNMENT_CENTER, 28, 16, P("ink", 0))
		draw_string(f, Vector2(O.x + 30, 49), hint, HORIZONTAL_ALIGNMENT_CENTER, W - 30, 16, P("ui_paper", 3))
	else: draw_string(f, Vector2(O.x, 49), hint, HORIZONTAL_ALIGNMENT_CENTER, W, 16, P("ui_paper", 3))

# ------------------------------------------------------------------ keeping score
func next_step(new_hint: String) -> void:
	step += 1; hint = new_hint; stepped.emit()
func say(new_hint: String) -> void:
	if hint != new_hint: hint = new_hint; stepped.emit()
func mark(name: String, v: float) -> void: scores.append([name, clampf(v, 0.0, 1.0)])
func pop(s: String, p: Vector2, c := PAPER) -> void: pops.append({"s": s, "p": p, "t": 0.0, "c": c})
func word(v: float, good: String, fair: String, poor: String, p: Vector2) -> void:
	## Shows how a step went, where it happened: a green tick, a gold mark or a red cross that rises and fades (0.92.0: no words; the
	## three words are kept in the pop for anything that reads them).
	var k := 2 if v >= 0.85 else (1 if v >= 0.5 else 0)
	pops.append({"s": [poor, fair, good][k], "p": p, "t": 0.0, "c": [RED, GOLD, GREEN][k], "k": k})
	if k == 2: Sfx.play("beat_perfect", 0.6)
	elif k == 1: Sfx.play("beat_good", 0.6)
	else: Sfx.play("fumble", 0.5)
static func near(v: float, target: float, tol: float, fall: float) -> float:
	## 1 on the target, 0.8 at the edge of the green (`tol` away), falling to 0 over the next `fall`. 1.10.1: anywhere in the green used to
	## count as perfect, so ok work came out at 98%.
	var d := absf(v - target)
	if d <= tol: return 1.0 - 0.2 * pow(d / maxf(0.001, tol), 1.5)
	return 0.8 * clampf(1.0 - (d - tol) / maxf(0.001, fall), 0.0, 1.0)
static func held_in(t_in: float, t_all: float) -> float:
	## The mark for keeping something in the green: the share of the time it was, and a little harder on what was not.
	return pow(clampf(t_in / maxf(0.01, t_all), 0.0, 1.0), 1.5)
func given(name: String) -> void: scores.append([name, 1.0, true])      # a step the machine does for you: it shows as done and counts for nothing
func wrap_up(delay := 0.8) -> void:
	## Every step is marked. The result leans on the worst of them (a third of it) as well as their average, so one careless step tells.
	result_q = sum_up(); ending = delay; end_len = delay; step = steps.size(); stepped.emit()
func sum_up() -> float:
	var sum := 0.0; var n := 0; var worst := 1.0
	for s in scores:
		if s.size() < 3: sum += float(s[1]); n += 1; worst = minf(worst, float(s[1]))
	return 0.67 * sum / float(n) + 0.33 * worst if n > 0 else 1.0
func settle(q: float) -> void:
	## Ends the work at a given standard, for a test or for staff standing in.
	scores = [["Hand", clampf(q, 0.0, 1.0)]]; result_q = clampf(q, 0.0, 1.0); step = steps.size(); over = true; ending = -1.0; finished.emit(result_q)

# ------------------------------------------------------------------ 0.92.0: the art guide's palette (data/palette.json). Every colour drawn on the bench is one of its steps
static var PAL := {}            # ramp name -> its colours, dark to light
static var _lab := []           # [colour, L, a, b] for every colour of the palette, to match others against
static var _snap := {}          # colours already matched: a 15-bit key -> the palette colour nearest it
static var _of := {}            # a palette colour (rgba32) -> [ramp, step]
static var _gl: GradientTexture2D       # a soft round light, full in the middle and gone at its edge
static var _vg: GradientTexture2D       # the dark that gathers at the edges of the room
var _glows: Array = []          # what gives off light on the bench this frame: [where, how far, colour, how strong], gathered by glow() as the bench is drawn

static func _pal() -> Dictionary:
	if PAL.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
		for k in d.ramps:
			var a: Array = []
			for h in d.ramps[k]: a.append(Color(String(h)))
			PAL[String(k)] = a
		for k in PAL:
			for s in (PAL[k] as Array).size():
				var c: Color = PAL[k][s]; var l := _oklab(c); _lab.append([c, l.x, l.y, l.z])
				if not _of.has(c.to_rgba32()): _of[c.to_rgba32()] = [String(k), s]
	return PAL
static func _lin(v: float) -> float: return v / 12.92 if v <= 0.04045 else pow((v + 0.055) / 1.055, 2.4)
static func _oklab(c: Color) -> Vector3:
	var r := _lin(c.r); var g := _lin(c.g); var b := _lin(c.b)
	var l := pow(maxf(0.0, 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b), 1.0 / 3.0)
	var m := pow(maxf(0.0, 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b), 1.0 / 3.0)
	var s := pow(maxf(0.0, 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b), 1.0 / 3.0)
	return Vector3(0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)
static func P(ramp: String, s: int) -> Color:
	## Step s of one of the palette's ramps, dark to light; a negative step counts back from the lightest.
	var pal := _pal(); var r: Array = pal[ramp] if pal.has(ramp) else pal["neutral"]; return r[clampi(s if s >= 0 else r.size() + s, 0, r.size() - 1)]
static func top_step(ramp: String) -> int:
	var pal := _pal(); return (pal[ramp] if pal.has(ramp) else pal["neutral"]).size() - 1
static func snap(c: Color) -> Color:
	## The palette's colour nearest to c (in OKLab, as the kit matches them), keeping c's own alpha.
	_pal(); var key := ((c.r8 >> 3) << 10) | ((c.g8 >> 3) << 5) | (c.b8 >> 3); var hit = _snap.get(key)
	if hit == null:
		var l := _oklab(c); var best := 1e9
		for e in _lab:
			var d: float = (l.x - float(e[1])) * (l.x - float(e[1])) + (l.y - float(e[2])) * (l.y - float(e[2])) + (l.z - float(e[3])) * (l.z - float(e[3]))
			if d < best: best = d; hit = e[0]
		_snap[key] = hit
	var o: Color = hit; o.a = c.a; return o
static func step_of(c: Color) -> Array:
	## Which ramp and step of the palette a colour is (after matching it to the palette): [ramp, step].
	var o := snap(c); o.a = 1.0; return _of.get(o.to_rgba32(), ["neutral", 3])
static func edge_of(c: Color) -> Color:
	## The outline for something of this colour: the darkest step of its own ramp, or the ink colour if it is already that dark.
	var rs := step_of(c); return P("ink", 0) if int(rs[1]) <= 1 else P(String(rs[0]), 0)
static func tone(c: Color, k: int) -> Color:
	## A colour k steps lighter (or, k below 0, darker) along its own ramp: shade shifts toward blue-violet and light toward gold, as the ramps do.
	var rs := step_of(c); var o := P(String(rs[0]), clampi(int(rs[1]) + k, 0, top_step(String(rs[0])))); o.a = c.a; return o

# ------------------------------------------------------------------ drawing, all of it in whole pixels
func R(x: float, y: float, w: float, h: float, c: Color) -> void:
	_px(Rect2(roundf(x), roundf(y), roundf(w), roundf(h)), c)
func _px(r: Rect2, c: Color) -> void:
	## Every pixel goes through here, and none lands off the bench. 0.92.0: and every colour is the palette's.
	var q := r.intersection(Rect2(-O.x, -O.y, SW, SH))
	if q.size.x > 0.0 and q.size.y > 0.0 and c.a > 0.0: draw_rect(q, snap(c))
func box(x: float, y: float, w: float, h: float, fill: Color, edge := INK) -> void:
	## A flat thing with an edge. 0.92.0: left to itself the edge is a dark step of the fill's own colour, never black.
	R(x, y, w, h, edge_of(fill) if edge == INK else edge); R(x + 1, y + 1, w - 2, h - 2, fill)
func slab(x: float, y: float, w: float, h: float, fill: Color) -> void:
	## A solid thing: an edge in a dark step of its own colour, lit along its top, in shade along its foot (0.92.0: the steps of its own ramp).
	box(x, y, w, h, fill); R(x + 1, y + 1, w - 2, 1, tone(fill, 1)); R(x + 1, y + h - 2, w - 2, 1, tone(fill, -1))
static func _hwi(r: int, dy: int) -> int: return int(sqrt(float(r * r - dy * dy)) + 0.35)
func disc(cx: float, cy: float, r: float, c: Color) -> void:
	var ri := int(roundf(r)); var x0 := roundf(cx); var y0 := roundf(cy)
	for dy in range(-ri, ri + 1):
		var hw := _hwi(ri, dy)
		_px(Rect2(x0 - hw, y0 + dy, hw * 2 + 1, 1), c)
func ring(cx: float, cy: float, r: float, wd: float, c: Color) -> void:
	_ringc(cx, cy, r, wd, c, 0, 0.0)
func _ringc(cx: float, cy: float, r: float, wd: float, c: Color, side: int, k: float) -> void:
	## A ring, or only the part of it to one side of a line running from its upper right to its lower left: side -1 the upper left (x + y < k
	## from its middle), 1 the lower right (x + y > k). A whole disc when wd reaches its middle.
	var ri := int(roundf(r)); var ii := int(roundf(r - wd)); var x0 := roundf(cx); var y0 := roundf(cy)
	for dy in range(-ri, ri + 1):
		var hw := _hwi(ri, dy); var spans: Array = []
		if ii < 0 or absi(dy) > ii: spans = [[-hw, hw]]
		else:
			var iw := _hwi(ii, dy)
			if hw > iw: spans = [[-hw, -iw - 1], [iw + 1, hw]]
		for sp in spans:
			var a := float(sp[0]); var b := float(sp[1])
			if side < 0: b = minf(b, floorf(k - dy - 0.01))
			elif side > 0: a = maxf(a, ceilf(k - dy + 0.01))
			if b >= a: _px(Rect2(x0 + a, y0 + dy, b - a + 1.0, 1), c)
func _cap(cx: float, cy: float, r: float, ox: float, oy: float, orr: float, c: Color) -> void:
	## The part of one disc that lies inside another: the lit cap of a ball.
	var ri := int(roundf(r)); var x0 := roundf(cx); var y0 := roundf(cy)
	for dy in range(-ri, ri + 1):
		var y := y0 + dy; var d2 := y - oy
		if absf(d2) > orr: continue
		var hw := _hwi(ri, dy); var h2 := sqrt(orr * orr - d2 * d2); var a := maxf(x0 - hw, roundf(ox - h2)); var b := minf(x0 + hw, roundf(ox + h2))
		if b >= a: _px(Rect2(a, y, b - a + 1.0, 1), c)
func line(a: Vector2, b: Vector2, wd: float, c: Color) -> void:
	var n := int(maxf(absf(b.x - a.x), absf(b.y - a.y))) + 1; var o := floorf(wd / 2.0)
	for i in n + 1:
		var p := a.lerp(b, float(i) / float(n)); _px(Rect2(roundf(p.x) - o, roundf(p.y) - o, wd, wd), c)
func poly(pts: PackedVector2Array, c: Color) -> void:
	## A filled shape with straight sides and no dents, a row of pixels at a time: it may be turned to any angle and still be made of whole pixels.
	var y0 := 99999.0; var y1 := -99999.0
	for p in pts: y0 = minf(y0, p.y); y1 = maxf(y1, p.y)
	for y in range(int(ceilf(y0)), int(floorf(y1)) + 1):
		var xa := 99999.0; var xb := -99999.0; var yy := float(y)
		for i in pts.size():
			var p := pts[i]; var q := pts[(i + 1) % pts.size()]
			if (p.y <= yy and q.y >= yy) or (q.y <= yy and p.y >= yy):
				var x := p.x if absf(q.y - p.y) < 0.001 else p.x + (q.x - p.x) * (yy - p.y) / (q.y - p.y)
				xa = minf(xa, x); xb = maxf(xb, x)
				if absf(q.y - p.y) < 0.001: xa = minf(xa, q.x); xb = maxf(xb, q.x)
		if xb >= xa: _px(Rect2(roundf(xa), yy, maxf(1.0, roundf(xb) - roundf(xa)), 1), c)
func text(s: String, x: float, y: float, c := PAPER, wd := -1, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	var f: Font = DB.fonts["Jersey10-Regular"]; var col := snap(c)
	draw_string_outline(f, Vector2(roundf(x), roundf(y)), s, align, wd, 16, 3, Color(P("ink", 0), c.a)); draw_string(f, Vector2(roundf(x), roundf(y)), s, align, wd, 16, col)

func plain(s: String, x: float, y: float, c := INK, wd := -1, align := HORIZONTAL_ALIGNMENT_CENTER) -> void:
	draw_string(DB.fonts["Jersey10-Regular"], Vector2(roundf(x), roundf(y)), s, align, wd, 16, snap(c))

# ------------------------------------------------------------------ 0.92.0: things made of one material, lit from the top left, outlined in a dark step of their own colour
func fillp(x: float, y: float, w: float, h: float, ramp: String, s: int) -> void: R(x, y, w, h, P(ramp, s))
func blk(x: float, y: float, w: float, h: float, ramp: String, s := 3, rnd := false) -> void:
	## A solid block of one material: its outline a dark step of its own colour (a step lighter along the lit top and left), the face, a lit
	## line inside its top and left, a shaded one inside its foot and right. `rnd` takes the corners off.
	x = roundf(x); y = roundf(y); w = roundf(w); h = roundf(h)
	if w < 1.0 or h < 1.0: return
	var n := top_step(ramp); s = clampi(s, 1, n)
	if w < 3.0 or h < 3.0: R(x, y, w, h, P(ramp, s)); return
	var c := 1.0 if rnd else 0.0
	R(x + c, y, w - 2.0 * c, 1, P(ramp, 1)); R(x, y + c, 1, h - 2.0 * c, P(ramp, 1)); R(x + c, y + h - 1, w - 2.0 * c, 1, P(ramp, 0)); R(x + w - 1, y + c, 1, h - 2.0 * c, P(ramp, 0))
	R(x + 1, y + 1, w - 2, h - 2, P(ramp, s))
	if h > 3.0: R(x + 1, y + 1, w - 2, 1, P(ramp, mini(s + 1, n)))
	if w > 3.0 and h > 4.0: R(x + 1, y + 2, 1, h - 3, P(ramp, mini(s + 1, n)))
	if h > 4.0: R(x + 2, y + h - 2, w - 3, 1, P(ramp, maxi(s - 1, 1)))
	if w > 4.0 and h > 4.0: R(x + w - 2, y + 2, 1, h - 4, P(ramp, maxi(s - 1, 1)))
	if rnd: for q in [Vector2(x + 1, y + 1), Vector2(x + w - 2, y + 1), Vector2(x + 1, y + h - 2), Vector2(x + w - 2, y + h - 2)]: R(q.x, q.y, 1, 1, P(ramp, 0 if q.y > y + 1 or q.x > x + 1 else 1))
func plate(x: float, y: float, w: float, h: float, ramp: String, s := 3, rivets := true) -> void:
	## A plate of metal (or a board of wood), bevelled, with a rivet at each corner.
	blk(x, y, w, h, ramp, s)
	if rivets and w >= 10.0 and h >= 10.0:
		for q in [Vector2(x + 3, y + 3), Vector2(x + w - 5, y + 3), Vector2(x + 3, y + h - 5), Vector2(x + w - 5, y + h - 5)]: rivet(q.x, q.y, ramp)
func rivet(x: float, y: float, ramp := "iron") -> void:
	## A rivet or a bolt head, 2 by 2: lit on its upper left, in shade on its lower right.
	R(x, y, 2, 2, P(ramp, 2)); R(x, y, 1, 1, P(ramp, -1)); R(x + 1, y + 1, 1, 1, P(ramp, 1))
func cylv(x: float, y: float, w: float, h: float, ramp: String, s := 3, out := true) -> void:
	## Something round standing up, seen from the side (a post, a pipe, a roller on its end): lit down its left, a bright line a
	## fifth of the way across, in shade down its right.
	x = roundf(x); y = roundf(y); w = roundf(w); h = roundf(h)
	if w < 1.0 or h < 1.0: return
	var n := top_step(ramp); s = clampi(s, 1, n); var o := 1.0 if out and w >= 3.0 else 0.0
	if o > 0.0: R(x, y, w, h, P(ramp, 0)); R(x, y, 1, h, P(ramp, 1))
	var ix := x + o; var iy := y + (o if h >= 3.0 and out else 0.0); var iw := w - 2.0 * o; var ih := h - (2.0 * o if h >= 3.0 and out else 0.0)
	if iw <= 0.0 or ih <= 0.0: return
	if iw <= 2.0:
		R(ix, iy, 1, ih, P(ramp, mini(s + 1, n)))
		if iw == 2.0: R(ix + 1, iy, 1, ih, P(ramp, maxi(s - 1, 1)))
		return
	var a := maxf(1.0, roundf(iw * 0.32)); var b := maxf(a + 1.0, roundf(iw * 0.7))
	R(ix, iy, a, ih, P(ramp, mini(s + 1, n))); R(ix + a, iy, b - a, ih, P(ramp, s)); R(ix + b, iy, iw - b, ih, P(ramp, maxi(s - 1, 1)))
	if iw >= 6.0: R(ix + roundf(iw * 0.18), iy, 1, ih, P(ramp, mini(s + 2, n)))
func cylh(x: float, y: float, w: float, h: float, ramp: String, s := 3, out := true) -> void:
	## Something round lying along (a shaft, a roller, a pipe): lit along its top, a bright line a fifth of the way down, in shade along its foot.
	x = roundf(x); y = roundf(y); w = roundf(w); h = roundf(h)
	if w < 1.0 or h < 1.0: return
	var n := top_step(ramp); s = clampi(s, 1, n); var o := 1.0 if out and h >= 3.0 else 0.0
	if o > 0.0: R(x, y, w, h, P(ramp, 0)); R(x, y, w, 1, P(ramp, 1))
	var ix := x + (o if w >= 3.0 and out else 0.0); var iy := y + o; var iw := w - (2.0 * o if w >= 3.0 and out else 0.0); var ih := h - 2.0 * o
	if iw <= 0.0 or ih <= 0.0: return
	if ih <= 2.0:
		R(ix, iy, iw, 1, P(ramp, mini(s + 1, n)))
		if ih == 2.0: R(ix, iy + 1, iw, 1, P(ramp, maxi(s - 1, 1)))
		return
	var a := maxf(1.0, roundf(ih * 0.32)); var b := maxf(a + 1.0, roundf(ih * 0.7))
	R(ix, iy, iw, a, P(ramp, mini(s + 1, n))); R(ix, iy + a, iw, b - a, P(ramp, s)); R(ix, iy + b, iw, ih - b, P(ramp, maxi(s - 1, 1)))
	if ih >= 6.0: R(ix, iy + roundf(ih * 0.18), iw, 1, P(ramp, mini(s + 2, n)))
func ballm(cx: float, cy: float, r: float, ramp: String, s := 3) -> void:
	## A ball or a round knob of one material: its outline, the body in shade, a lit cap to the upper left, a glint.
	var n := top_step(ramp); s = clampi(s, 1, n)
	disc(cx, cy, r, P(ramp, 0))
	if r < 1.5: return
	disc(cx, cy, r - 1.0, P(ramp, maxi(s - 1, 1)))
	_cap(cx, cy, r - 1.0, cx - r * 0.28, cy - r * 0.28, r * 0.9, P(ramp, s))
	if r >= 3.0: _cap(cx, cy, r - 1.0, cx - r * 0.4, cy - r * 0.4, r * 0.42, P(ramp, mini(s + 1, n)))
	if r >= 4.5: R(roundf(cx - r * 0.42), roundf(cy - r * 0.42), 1, 1, P(ramp, mini(s + 2, n)))
func discm(cx: float, cy: float, r: float, ramp: String, s := 3) -> void:
	## The flat round face of something (a drum's end, a dial, a lid): outlined, a lit crescent on its upper left, a shaded one on its lower right.
	var n := top_step(ramp); s = clampi(s, 1, n)
	disc(cx, cy, r, P(ramp, 0))
	if r < 2.0: return
	disc(cx, cy, r - 1.0, P(ramp, s))
	_ringc(cx, cy, r - 1.0, r, P(ramp, mini(s + 1, n)), -1, -r * 0.62)
	_ringc(cx, cy, r - 1.0, r, P(ramp, maxi(s - 1, 1)), 1, r * 0.62)
func ringm(cx: float, cy: float, r: float, wd: float, ramp: String, s := 3) -> void:
	## A ring of one material (a wheel's rim, a pot's lip, a gauge's bezel): outlined inside and out, lit on its upper left, in shade on its lower right.
	var n := top_step(ramp); s = clampi(s, 1, n)
	ring(cx, cy, r, wd, P(ramp, 0))
	if wd < 3.0: return
	_ringc(cx, cy, r - 1.0, wd - 2.0, P(ramp, s), 0, 0.0)
	_ringc(cx, cy, r - 1.0, wd - 2.0, P(ramp, mini(s + 1, n)), -1, -r * 0.3)
	_ringc(cx, cy, r - 1.0, wd - 2.0, P(ramp, maxi(s - 1, 1)), 1, r * 0.3)
func barm(a: Vector2, b: Vector2, wd: float, ramp: String, s := 3) -> void:
	## A straight bar of one material from a to b (a lever, a rod, a spoke): outlined, with a lit line down its upper side. It is as long
	## as it is drawn: a lever drawn with this turns about its pivot and never stretches.
	var n := top_step(ramp); s = clampi(s, 1, n)
	line(a, b, wd + 2.0, P(ramp, 0)); line(a, b, wd, P(ramp, s))
	if wd >= 3.0:
		var d := (b - a).normalized(); var nr := Vector2(d.y, -d.x)
		if nr.x + nr.y > 0.0: nr = -nr
		var off := (nr * floorf((wd - 1.0) / 2.0)).round(); line(a + off, b + off, 1, P(ramp, mini(s + 1, n)))
func lever_arm(a: Vector2, b: Vector2, w0: float, w1: float, ramp: String, s := 3) -> void:
	## 0.92.9: a forged lever from its pivot a to its grip b, thick at the pivot and slimmer toward the grip: outlined in a dark step of its
	## own colour, its face, a lit line along its upper side and a shaded one along its under side. Drawn afresh at any angle.
	var n := top_step(ramp); s = clampi(s, 1, n); var d := (b - a).normalized(); var t := Vector2(-d.y, d.x)
	if t.y > 0.0: t = -t                                                  # t points up (toward the light)
	var h0 := w0 / 2.0; var h1 := w1 / 2.0
	poly(PackedVector2Array([a + t * (h0 + 1.0) - d, b + t * (h1 + 1.0) + d, b - t * (h1 + 1.0) + d, a - t * (h0 + 1.0) - d]), P(ramp, 0))
	poly(PackedVector2Array([a + t * h0, b + t * h1, b - t * h1, a - t * h0]), P(ramp, s))
	if w0 >= 4.0:
		poly(PackedVector2Array([a - t * (h0 - 1.0), b - t * (h1 - 1.0), b - t * h1, a - t * h0]), P(ramp, maxi(s - 1, 1)))
		line(a + t * (h0 - 1.0), b + t * maxf(0.0, h1 - 1.0), 1, P(ramp, mini(s + 2, n)))
func wheelm(c: Vector2, r: float, rim: float, spokes: int, ang: float, ramp: String, s := 3, hub := 4.0, hub_ramp := "") -> void:
	## A spoked wheel turned to `ang`, drawn afresh each frame in whole pixels: it turns without being a turned picture.
	for k in spokes:
		var d := Vector2.RIGHT.rotated(ang + k * TAU / float(spokes)); barm(c + d * (hub - 1.0), c + d * (r - rim + 1.0), 2, ramp, s)
	ringm(c.x, c.y, r, rim, ramp, s)
	ballm(c.x, c.y, hub, hub_ramp if hub_ramp != "" else ramp, s + 1)
func gearm(c: Vector2, r: float, teeth: int, ang: float, ramp: String, s := 3) -> void:
	## A toothed wheel turned to `ang`: square teeth round a shaded face, and its boss.
	var n := top_step(ramp); var w := maxf(1.2, r * PI / float(teeth) * 0.5)
	for k in teeth:
		var d := Vector2.RIGHT.rotated(ang + k * TAU / float(teeth)); var t := Vector2(-d.y, d.x)
		poly(PackedVector2Array([c + d * (r - 2.0) - t * (w + 1.0), c + d * (r + 3.0) - t * (w + 0.5), c + d * (r + 3.0) + t * (w + 0.5), c + d * (r - 2.0) + t * (w + 1.0)]), P(ramp, 0))
		poly(PackedVector2Array([c + d * (r - 1.0) - t * w, c + d * (r + 2.0) - t * (w - 0.5), c + d * (r + 2.0) + t * (w - 0.5), c + d * (r - 1.0) + t * w]), P(ramp, mini(s + (1 if d.x + d.y < 0.0 else 0), n)))
	discm(c.x, c.y, r, ramp, s); ballm(c.x, c.y, maxf(2.0, r * 0.32), ramp, mini(s + 1, n))
func shadow_r(x: float, y: float, w: float, h: float, a := 0.36) -> void:
	## Where something stands on or over the bench, the bench is in its shade: the guide's shadow colour, one alpha.
	R(x, y, w, h, Color(P("shadow", 0), a))
func shadow_e(cx: float, cy: float, rx: float, ry: float) -> void:
	## A contact shadow: an oval as wide as the foot, the guide's shadow colour at one alpha, its rim at half that.
	var y0 := int(roundf(cy - ry)); var y1 := int(roundf(cy + ry))
	for y in range(y0, y1 + 1):
		var t := (float(y) - cy) / maxf(0.5, ry); var hw := rx * sqrt(maxf(0.0, 1.0 - t * t)); var a := roundf(cx - hw); var b := roundf(cx + hw)
		if b < a: continue
		if y == y0 or y == y1 or b - a < 2.0: R(a, y, b - a + 1.0, 1, Color(P("shadow", 0), 0.18)); continue
		R(a, y, 1, 1, Color(P("shadow", 0), 0.18)); R(b, y, 1, 1, Color(P("shadow", 0), 0.18)); R(a + 1.0, y, b - a - 1.0, 1, Color(P("shadow", 0), 0.36))
func paperm(x: float, y: float, w: float, h: float, s := 3) -> void:
	## A sheet of paper lying flat: its edge a step darker, its face, the edge that catches the lamp a step lighter.
	R(x, y, w, h, P("ui_paper", 0)); R(x + 1, y + 1, w - 2, h - 2, P("ui_paper", s))
	if w > 4.0 and h > 4.0: R(x + 1, y + 1, w - 2, 1, P("ui_paper", mini(s + 1, 4))); R(x + 1, y + h - 2, w - 2, 1, P("ui_paper", maxi(s - 1, 1)))
func pulp_box(x: float, y: float, w: float, h: float, a := 1.0) -> void:
	## 0.92.0: pulp standing in a vat, cut through: a pale line where its top catches the lamp, the body, darker toward the floor.
	if w <= 0.0 or h <= 0.0: return
	R(x, y, w, h, Color(P("ui_paper", 1), a)); R(x, y, w, 1, Color(P("ui_paper", 3), a)); R(x, y + 1, w, minf(2.0, h - 1.0), Color(P("ui_paper", 2), a))
	if h > 30.0: R(x, y + h - 12.0, w, 12, Color(P("ui_paper", 0), a))
func drip(x: float, y: float, c: Color) -> void:
	## 0.92.0: a falling drop: a bright head and a short tail.
	R(x, y, 1, 3, c); R(x, y + 2, 1, 1, tone(c, 1))
func shade_gauge(x: float, y: float, w: float, v: float, want: float, band: float, pale: Color, dark: Color) -> void:
	## 0.92.0: a sight glass for a colour: swatches in a brass case from pale to dark, a green frame round the shade wanted, a pointer on the
	## shade there is now (green inside the frame, gold outside it).
	blk(x - 2, y - 2, w + 4, 20, "brass", 3); R(x, y, w, 16, P("ink", 0))
	var n := 10; var sw := (w - 2.0) / float(n)
	for i in n:
		var c := pale.lerp(dark, (float(i) + 0.5) / float(n)); var sx := x + 1.0 + roundf(i * sw); var sx2 := x + 1.0 + roundf((i + 1) * sw)
		R(sx, y + 1, sx2 - sx, 14, c); R(sx, y + 1, sx2 - sx, 1, tone(c, 1))
	var gx := x + 1.0 + (w - 2.0) * clampf(want - band, 0.0, 1.0); var gw := maxf(3.0, (w - 2.0) * band * 2.0)
	R(gx - 1, y - 1, gw + 2, 2, P("leaf", 5)); R(gx - 1, y + 15, gw + 2, 2, P("leaf", 5)); R(gx - 1, y - 1, 2, 18, P("leaf", 5)); R(gx + gw - 1, y - 1, 2, 18, P("leaf", 5))
	var nx := x + 1.0 + (w - 3.0) * clampf(v, 0.0, 1.0); var ok := absf(v - want) <= band
	R(nx - 1, y - 5, 3, 26, P("ink", 0)); R(nx, y - 4, 1, 24, P("leaf", 5) if ok else P("gold", 4))
	poly(PackedVector2Array([Vector2(nx - 3, y - 7), Vector2(nx + 3, y - 7), Vector2(nx, y - 4)]), P("leaf", 5) if ok else P("gold", 4))
func glass_v(x: float, y: float, w: float, h: float) -> void:
	## 0.92.0: the walls of an upright glass (a jar, a vessel) seen from the side, drawn over what is in it: pale edges, a bright line down
	## its left, a thick foot.
	## 0.92.9: an outline round it, a rolled lip, a heavy foot with rounded corners, two long highlights.
	R(x, y, 1, h - 1, P("ice", 1)); R(x + 1, y, 1, h - 2, P("ice", 3)); R(x + w - 1, y, 1, h - 1, P("ice", 0)); R(x + w - 2, y, 1, h - 2, P("ice", 2))
	R(x + 1, y + h - 4, w - 2, 3, P("ice", 2)); R(x + 2, y + h - 4, w - 4, 1, P("ice", 3)); R(x + 1, y + h - 1, w - 2, 1, P("ice", 0))
	R(x - 1, y, w + 2, 3, P("ice", 3)); R(x - 1, y, w + 2, 1, P("ice", 4)); R(x - 1, y + 2, w + 2, 1, P("ice", 1)); R(x - 1, y, 1, 3, P("ice", 1)); R(x + w, y, 1, 3, P("ice", 0))
	R(x + 3, y + 6, 1, h - 13, P("foam", 1)); R(x + 5, y + 6, 1, maxf(0.0, h * 0.25), P("ice", 4)); R(x + w - 5, y + 8, 1, maxf(0.0, h * 0.3), P("ice", 3))
func dial(c: Vector2, r: float, v: float, lo: float, hi: float, bezel := "brass") -> void:
	## 0.92.0: a round gauge: a bezel, a cream face with its scale round three quarters of it, the green arc where the needle should stand,
	## the needle (green inside the arc, red outside it) and its boss.
	ringm(c.x, c.y, r, 5, bezel, 3); disc(c.x, c.y, r - 5.0, P("ui_paper", 3)); _ringc(c.x, c.y, r - 5.0, 3, P("ui_paper", 2), 1, 5.0)
	var n := int(r * 1.6)
	for k in n + 1:
		var t := float(k) / float(n); var d := Vector2.RIGHT.rotated(lerpf(0.75 * PI, 2.25 * PI, t))
		if t >= lo and t <= hi: R(c.x + d.x * (r - 10.0) - 1.0, c.y + d.y * (r - 10.0) - 1.0, 3, 3, P("leaf", 3))
		elif k % 5 == 0: R(c.x + d.x * (r - 8.0), c.y + d.y * (r - 8.0), 1, 1, P("ink", 2))
	var nd := Vector2.RIGHT.rotated(lerpf(0.75 * PI, 2.25 * PI, clampf(v, 0.0, 1.0))); var ok := v >= lo and v <= hi
	line(c - nd * 4.0, c + nd * (r - 10.0), 2, P("leaf", 1) if ok else P("cloth_red", 2)); ballm(c.x, c.y, 2.5, bezel, 3)
func roll_end(c: Vector2, r: float, turn: float, ramp := "steel", coat := Color(0, 0, 0, 0)) -> void:
	## 0.92.0: a polished roll seen end on: a bright rim, its end face lit on the upper left, marks that go round as it turns, the
	## film of ink it carries round its edge, and its spindle.
	discm(c.x, c.y, r, ramp, 3); ringm(c.x, c.y, r - 1.0, 3, ramp, 4)
	if coat.a > 0.0: ring(c.x, c.y, r - 1.0, 3, coat)
	for k in 5: var d := Vector2.RIGHT.rotated(turn + k * TAU / 5.0); R(c.x + d.x * (r - 8.0) - 1.0, c.y + d.y * (r - 8.0) - 1.0, 2, 2, P(ramp, 1))
	ballm(c.x, c.y, 6, ramp, 2); ballm(c.x, c.y, 2.5, "brass", 3)
func jar_glass(r: Rect2, fill: float, c: Color) -> void:
	## 0.92.0: a glass jar standing on the bench, seen from the side, filled to `fill` with something of colour c.
	R(r.position.x, r.position.y, r.size.x, r.size.y, Color(P("slate", 0), 0.55))
	if fill > 0.0:
		var hh := roundf((r.size.y - 3.0) * clampf(fill, 0.0, 1.0)); R(r.position.x + 2, r.end.y - 1.0 - hh, r.size.x - 4, hh, c); R(r.position.x + 2, r.end.y - 1.0 - hh, r.size.x - 4, 1, tone(c, 2))
	glass_v(r.position.x, r.position.y, r.size.x, r.size.y)
func handwheel(c: Vector2, r: float, ang: float, ramp := "cloth_red") -> void:
	## 0.92.0: a handwheel: an enamelled rim on four spokes, its boss.
	for k in 4: var sd := Vector2.RIGHT.rotated(ang + k * PI / 2.0); barm(c + sd * 5.0, c + sd * (r - 4.0), 2, ramp, 2)
	ringm(c.x, c.y, r, 5, ramp, 3); ballm(c.x, c.y, 6, "iron", 3)
func grip_ball(h: Vector2, r: float, hot: bool) -> void:
	## 0.92.0: the turned wooden knob on a crank or a handwheel, lit as it is held, with its shadow on whatever is behind it.
	shadow_e(h.x + 1, h.y + 4, r - 1.0, 3); ballm(h.x, h.y, r, "wood", 4 if hot else 3)
func inset_room(x := 260.0, w := 136.0) -> float:
	## 0.92.0: a window on to the same bench seen from the side, framed in walnut: the back room's wall, its dado, the bench under it. Gives
	## back the height of the bench top.
	var top := float(H - 36)
	tile("wall", Rect2(x + 3, -2, w - 6, top - 60.0)); tile("dado", Rect2(x + 3, top - 62.0, w - 6, 62)); tile("benchside", Rect2(x + 3, top, w - 6, H + 2.0 - top))
	R(x + 3, top - 3, w - 6, 3, Color(P("shadow", 0), 0.36))
	blk(x, -2, 4, H + 4, "wood_dark", 3); blk(x + w - 4, -2, 4, H + 4, "wood_dark", 2); R(x + 4, -2, 1, H + 4, Color(P("shadow", 0), 0.5))
	return top
func creature_crop(card: Dictionary, dst: Rect2, mod := Color.WHITE) -> void:
	## 0.92.0: a card's creature at its own size, centred in `dst` and cut off at its edges: never shrunk or blown up to fit.
	if not G.is_spell(card) and CardPic.has(String(card.get("sp", ""))): CardPic.draw_crop(self, String(card.sp), int(card.v), dst, mod); return      # 0.92.0: the card's own picture, round its face
	var ca: Array = G.card_art(card); var tex: Texture2D = ca[0]; var src: Rect2 = ca[2]
	var w := minf(src.size.x, dst.size.x); var h := minf(src.size.y, dst.size.y)
	var s2 := Rect2(src.position + Vector2(floorf((src.size.x - w) / 2.0), floorf((src.size.y - h) / 2.0)), Vector2(w, h))
	draw_texture_rect_region(tex, Rect2(roundf(dst.position.x + (dst.size.x - w) / 2.0), roundf(dst.end.y - h), w, h), s2, mod)
func shop_mark(c: Vector2, r := 13.0) -> void:
	## 0.92.0: the shop's own mark in a gold medallion, the mark at its own 16 pixels (never blown up).
	var mk := Logo.of(G.state); var bk: Array = Logo.BACKS[clampi(int(mk.get("back", 0)), 0, Logo.BACKS.size() - 1)]
	ringm(c.x, c.y, r, 3, "gold", 3); disc(c.x, c.y, r - 3.0, snap(bk[0]))
	draw_texture_rect(Logo.texture(mk), Rect2(roundf(c.x) - 8.0, roundf(c.y) - 8.0, 16, 16), false)
func card_back(r: Rect2) -> void:
	## The back of one of your cards. 1.27.0: the same back as everywhere else, in the color you chose, with the shop's mark in its medallion (the benches still had
	## one of their own from before, a dotted one).
	Logo.draw_back(self, r, Logo.of(G.state), true)
func glow(p: Vector2, r: float, c: Color, a := 0.5) -> void:
	## Something on the bench gives off light (a fire, hot iron, a lamp): a soft glow is laid over it after the bench is drawn.
	_glows.append([p, r, c, a])
func cue_ring(p: Vector2, r := 11.0) -> void:
	## Where the hand should go next: a gold ring that breathes (0.92.0: in place of words such as Pull and Push). 2.1.4: none once the work is done.
	if over or ending >= 0.0: return
	var k := absf(sin(age * 4.0)); ring(p.x, p.y, r + 2.0 * k, 2, Color(P("gold", 4), 0.55 + 0.45 * k)); ring(p.x, p.y, r + 2.0 * k - 2.0, 1, Color(P("gold", 2), 0.4 + 0.3 * k))
func arrow(from: Vector2, to: Vector2) -> void:
	## A gold arrow, bobbing along the way something is to be moved: a shaft and a head, outlined. 2.1.4: none once the work is done ("its misleading since when theres one card left its technically complete").
	if over or ending >= 0.0: return
	var d := (to - from).normalized(); var b := 3.0 * sin(age * 5.0); var a := from + d * b; var e := to + d * b; var t := Vector2(-d.y, d.x)
	var head := PackedVector2Array([e + d * 2.0, e - d * 7.0 + t * 6.0, e - d * 7.0 - t * 6.0])
	line(a, e - d * 5.0, 5, P("gold", 0)); poly(PackedVector2Array([e + d * 3.0, e - d * 8.0 + t * 7.0, e - d * 8.0 - t * 7.0]), P("gold", 0))
	line(a, e - d * 5.0, 3, P("gold", 4)); poly(head, P("gold", 4)); line(a + t * -1.0, e - d * 6.0 + t * -1.0, 1, P("gold", 5))

# ------------------------------------------------------------------ 1.7.2: a place for every trade
## By script: [the worktop, what lies on it (in screen measure, round the edges where no work is done), what hangs on the wall when the bench is seen from the side (in the bench's measure)].
const INK_TOP := ["top_slate", [["jar_cyan", 8, 74], ["jar_yellow", 4, 104], ["jar_magenta", 12, 132], ["brush", -6, 196], ["rag", 2, 262], ["note", 470, 318], ["jar_black", 540, 326]], [["shelf_ink", -36, 8]]]
const PAPER_TOP := ["top_stone", [["bucket", -14, 84], ["rag", 2, 176], ["scraps", 0, 262], ["note", 480, 316]], [["shelf_paper", -36, 26]]]
const PRESS_TOP := ["top_walnut", [["jar_black", 6, 84], ["jar_cyan", 10, 114], ["brush", -8, 160], ["ruler", -44, 250], ["scraps", 2, 296], ["note", 490, 318], ["pencil", 548, 330]], [["typecase", -38, 16]]]
const CUT_TOP := ["top_walnut", [["cards", 0, 84], ["scissors", 4, 168], ["ruler", -46, 240], ["scraps", 2, 286], ["pencil", 480, 334], ["mug", 560, 318]], []]
const PACK_TOP := ["top_maple", [["cards", 0, 72], ["scissors", 4, 296], ["scraps", 60, 316], ["mug", 500, 318], ["note", 560, 316]], []]
const FILM_TOP := ["top_zinc", [["cards", 0, 72], ["scissors", 2, 268], ["ruler", -40, 326], ["scraps", 480, 322], ["pencil", 556, 334]], []]
const BIND_TOP := ["planks", [["swatches", -10, 76], ["spool_red", 4, 128], ["spool_white", 8, 160], ["scissors", 2, 210], ["swatches", 500, 316], ["pencil", 566, 336]], []]
const LOOM_TOP := ["top_floor", [["yarn", -6, 72], ["spool_blue", 6, 130], ["spool_red", 2, 160], ["scissors", 4, 250], ["yarn", 500, 312], ["spool_white", 560, 322]], []]
const TAN_TOP := ["top_stone", [["salt_bowl", 0, 76], ["bucket", -10, 132], ["rag", 0, 210], ["hide_roll", -20, 280], ["hide_roll", 500, 312]], []]
const FORGE_TOP := ["top_scorched", [["coal", -6, 74], ["tongs", -14, 130], ["weights", 4, 200], ["rag", 0, 262], ["tool_cup", 500, 316], ["tongs", 552, 324]], [["pegboard", -36, 6]]]
const LEATHER_TOP := ["planks", [["swatches", -10, 80], ["spool_white", 6, 140], ["tool_cup", 0, 200], ["scissors", 4, 256], ["hide_roll", 500, 312]], [["pegboard", -36, 6]]]
const CHARM_TOP := ["top_velvet", [["gem_tray", -16, 76], ["candle", 8, 140], ["tool_cup", 2, 190], ["rag", 0, 256], ["gem_tray", 500, 314]], [["pegboard", -36, 6]]]
const RESTORE_TOP := ["top_baize", [["candle", 8, 76], ["pencil", -6, 130], ["note", -4, 200], ["mug", 4, 262], ["cards", 500, 306], ["note", 556, 316]], []]
const COOK_TOP := ["top_tile", [], []]
const POTION_WALL := ["planks", [], [["shelf_potions", -36, 14]]]
const PLACES := {"WorkStir": INK_TOP, "WorkStirMuller": INK_TOP, "WorkStirMill": ["planks", [], [["shelf_ink", -36, 14], ["apron", 40, 62]]], "WorkStirRoller": INK_TOP, "WorkStirTriple": ["planks", [], [["shelf_ink", 274, 2]]],
	"WorkSheet": PAPER_TOP, "WorkSheetRig": ["planks", [], [["shelf_paper", -40, 40]]], "WorkSheetStamper": ["planks", [], []], "WorkSheetBeater": PAPER_TOP, "WorkSheetWire": ["planks", [], [["clock", -20, 10]]],
	"WorkPress": PRESS_TOP, "WorkPressHand": ["planks", [], []], "WorkPressPlaten": PRESS_TOP, "WorkPressAuto": PRESS_TOP, "WorkPressRotary": ["planks", [], [["license", -36, 6]]],
	"WorkCut": CUT_TOP, "WorkCutShear": CUT_TOP, "WorkCutLever": CUT_TOP, "WorkCutIron": CUT_TOP, "WorkCutDie": CUT_TOP,
	"WorkPour": ["planks", [], [["shelf_potions", -36, 14], ["license", 346, -2]]], "WorkPourPump": ["planks", [], [["shelf_potions", 214, 2]]], "WorkPourTaps": ["planks", [], [["shelf_potions", 288, 22]]],
	"WorkCrimp": PACK_TOP, "WorkCrimpBelt": PACK_TOP, "WorkCrimpPocket": PACK_TOP, "WorkFilmBar": FILM_TOP, "WorkFilmPress": FILM_TOP, "WorkFilmRoll": FILM_TOP,
	"WorkBindHand": BIND_TOP, "WorkBindWheel": BIND_TOP, "WorkBindTreadle": BIND_TOP, "WorkMatHand": LOOM_TOP, "WorkMatPedal": LOOM_TOP, "WorkMatCards": LOOM_TOP, "WorkWeave": LOOM_TOP, "WorkTan": TAN_TOP,
	"WorkSmelt": FORGE_TOP, "WorkForge": FORGE_TOP, "WorkRestore": RESTORE_TOP, "WorkCook": COOK_TOP}
func setting() -> Array: return PLACES.get(String((get_script() as Script).get_global_name()), ["planks", [], []])

# ------------------------------------------------------------------ 1.7.2: weight: a jolt, and what a blow throws up
var _thump := 0.0               # how hard the bench is being jolted, in pixels
var _kick := Vector2.ZERO
var _motes := []                # dust, scraps, sparks, steam: {p, v, t, life, k, c}
func thump(px := 2.0) -> void: _thump = maxf(_thump, px)
func dust(p: Vector2, n := 6, spread := 16.0, ramp := "ui_paper") -> void:
	## A puff of dust driven out along the ground from under something heavy.
	for i in n: var s := -1.0 if i % 2 == 0 else 1.0; _motes.append({"p": p + Vector2(s * rng.randf_range(0.0, spread * 0.5), 0), "v": Vector2(s * rng.randf_range(18.0, 60.0), rng.randf_range(-22.0, -4.0)), "t": 0.0, "life": rng.randf_range(0.3, 0.6), "k": "dust", "c": P(ramp, 3), "r": rng.randf_range(2.0, 4.0)})
func offcuts(p: Vector2, n := 6, ramp := "ui_paper", s := 3, up := 1.0) -> void:
	## Trimmings that jump and flutter down.
	for i in n: _motes.append({"p": p + Vector2(rng.randf_range(-10, 10), 0), "v": Vector2(rng.randf_range(-46, 46), rng.randf_range(-90, -30) * up), "t": 0.0, "life": rng.randf_range(0.5, 0.9), "k": "scrap", "c": P(ramp, s - (i % 2)), "r": 2.0 + float(i % 3)})
func spark_burst(p: Vector2, n := 8, ramp := "fire") -> void:
	for i in n: _motes.append({"p": p, "v": Vector2(rng.randf_range(-90, 90), rng.randf_range(-110, -20)), "t": 0.0, "life": rng.randf_range(0.25, 0.5), "k": "spark", "c": P(ramp, 4 + i % 2), "r": 1.0})
func _tick_motes(dt: float) -> void:
	for m in _motes.duplicate():
		m.t += dt
		if float(m.t) >= float(m.life): _motes.erase(m); continue
		m.v = (m.v as Vector2) * (1.0 - 3.5 * dt) if m.k == "dust" else m.v + Vector2(0, (260.0 if m.k == "scrap" else 300.0) * dt)
		if m.k == "scrap": m.v.x *= 1.0 - 2.0 * dt; m.v.y = minf(m.v.y, 60.0)
		m.p += (m.v as Vector2) * dt
func _draw_motes() -> void:
	for m in _motes:
		var a := 1.0 - float(m.t) / float(m.life); var p: Vector2 = m.p
		match String(m.k):
			"dust": disc(p.x, p.y, float(m.r) + (1.0 - a) * 3.0, Color(m.c, 0.34 * a))
			"scrap": var w := maxf(1.0, absf(sin(float(m.t) * 14.0 + p.x)) * float(m.r)); R(p.x, p.y, w + 1.0, 2, Color(m.c, minf(1.0, a * 2.0))); R(p.x, p.y + 1, w + 1.0, 1, Color(tone(m.c, -1), minf(1.0, a * 2.0)))
			_: var d: Vector2 = (m.v as Vector2).normalized() * 2.0; line(p, p - d, 1, Color(m.c, a)); R(p.x, p.y, 1, 1, Color(P("fire", 5), a))

static func ease_out_quad(t: float) -> float: return 1.0 - pow(1.0 - clampf(t, 0.0, 1.0), 2.0)

# ------------------------------------------------------------------ 1.7.2: the finished piece has its moment
var end_len := 1.0              # how long the finish lasts
var end_t: float:
	get: return end_len - ending
func prize(_c: Vector2) -> Vector2: return Vector2.ZERO      # draws what was made, its middle at c, and gives back half its size: (0, 0) if this bench shows it some other way
var _prize_at := Vector2(196, 128)
func _draw_prize() -> void:
	## What was made comes up off the bench into the light: rays behind it, a gleam over it, and sparkles if it was great work. 2.1.4: with nothing left to work on it stays there (the bench used to come back as it was left).
	if (ending < 0.0 and not over) or runs_on: return
	var t := end_t; var up := ease_out_quad(t / 0.22); var c := _prize_at + Vector2(0, (1.0 - up) * 46.0); var great := result_q >= 0.9
	if not has_prize() or not has_method("prize"): return
	draw_rect(Rect2(-O.x - 8, -O.y - 8, SW + 16, SH + 16), Color(P("ink", 0), 0.58 * up))
	if result_q >= 0.72:
		for i in 10:                                                       # rays, turning slowly
			var a0 := i * TAU / 10.0 + age * 0.5; var col := Color(P("gold", 4 if great else 3), (0.12 if great else 0.06) * up)
			draw_colored_polygon(PackedVector2Array([c, c + Vector2.RIGHT.rotated(a0) * 520.0, c + Vector2.RIGHT.rotated(a0 + 0.3) * 520.0]), col)
	shadow_e(c.x + 4, _prize_at.y + 74, 46.0 * up, 5); var hs := prize(c.round())
	if hs != Vector2.ZERO:
		_gleam(Rect2(c - hs, hs * 2.0), (t - 0.2) / 0.4)
		if great:
			for i in 7: var a1 := i * TAU / 7.0 + 0.4; var tt := clampf((t - 0.12 - i * 0.03) / 0.5, 0.0, 1.0); if tt > 0.0 and tt < 1.0: _star(c + Vector2(cos(a1) * (hs.x + 12.0), sin(a1) * (hs.y + 9.0)) * (0.8 + 0.35 * tt), 3.0 * sin(tt * PI))
var shows_prize := true         # a bench that has no prize() of its own turns this off by not being in the list
const PRIZED := ["WorkSheet", "WorkSheetRig", "WorkSheetBeater", "WorkStir", "WorkStirMuller", "WorkStirMill", "WorkStirRoller", "WorkPress", "WorkPressHand", "WorkPressPlaten", "WorkPressAuto", "WorkCutShear", "WorkCutLever", "WorkCutIron", "WorkCutDie", "WorkPour", "WorkPourPump", "WorkPourTaps", "WorkCrimp", "WorkCrimpBelt", "WorkFilmBar", "WorkFilmPress", "WorkBindHand", "WorkBindWheel", "WorkMatHand", "WorkMatPedal", "WorkSmelt", "WorkTan", "WorkWeave", "WorkSheetStamper", "WorkSheetWire", "WorkForge"]
func has_prize() -> bool: return shows_prize and String((get_script() as Script).get_global_name()) in PRIZED
func _gleam(r: Rect2, t: float) -> void:
	if t <= 0.0 or t >= 1.0: return
	for y in int(r.size.y):
		var x := r.position.x + (r.size.x + r.size.y * 0.5 + 12.0) * t - (r.size.y - y) * 0.5 - 6.0; var x0 := maxf(x, r.position.x); var x1 := minf(x + 9.0, r.end.x)
		if x1 > x0: draw_rect(Rect2(roundf(x0), r.position.y + y, roundf(x1 - x0), 1), Color(1, 1, 1, 0.34))
func _star(p: Vector2, r: float) -> void:
	if r < 0.8: R(p.x, p.y, 1, 1, P("gold", 5)); return
	var ri := roundf(r); R(p.x - ri, p.y, ri * 2.0 + 1.0, 1, P("gold", 5)); R(p.x, p.y - ri, 1, ri * 2.0 + 1.0, P("gold", 5)); R(p.x - 1, p.y - 1, 3, 3, P("foam", 2))
func _draw_shine() -> void: pass
# what the benches make, as it is held up
func show_paper(c: Vector2, n := 1) -> Vector2:
	for i in clampi(n, 1, 6):
		var o := Vector2(-4 + i * 2, 5 - i * 3); var r := Rect2(c.x - 56 + o.x, c.y - 38 + o.y, 112, 76); paperm(r.position.x, r.position.y, r.size.x, r.size.y, 3)
		for k in 14: R(r.position.x + 3 + k * 8, r.position.y - (k * 5) % 2, 5, 1, P("ui_paper", 4)); R(r.position.x + 5 + k * 8, r.end.y - 1 + (k * 7) % 2, 4, 1, P("ui_paper", 1))      # the ragged edge of a sheet made by hand
	for k in 9: R(c.x - 40 + (k * 37) % 88, c.y - 28 + (k * 23) % 52, 4 + k % 3, 1, P("ui_paper", 2))      # and the fibers in it
	return Vector2(58, 40)
func show_ink(c: Vector2, col: Color, n := 1) -> Vector2:
	n = clampi(n, 1, 5); var w := 34.0
	for i in n:
		var x := c.x - (n * w) / 2.0 + i * w + 2.0; var y := c.y - 26.0; jar_glass(Rect2(x, y + 10, w - 5, 46), 0.86, col); blk(x + 8, y + 2, w - 21, 9, "wood_light", 3); blk(x + 6, y, w - 17, 4, "wood_light", 4)
		paperm(x + 5, y + 28, w - 15, 15, 3); R(x + 8, y + 32, w - 21, 7, snap(col)); R(x + 8, y + 32, w - 21, 1, tone(col, 2))
	return Vector2(n * w / 2.0, 30)
func show_cards(c: Vector2, cards: Array) -> Vector2:
	var n := clampi(cards.size(), 1, 9); var step_x := 30.0 if n <= 6 else 21.0; var w := (n - 1) * step_x + 48.0
	for i in n:
		var r := Rect2(c.x - w / 2.0 + i * step_x, c.y - 40.0 + absf(i - (n - 1) / 2.0) * 2.0, 48, 80); shadow_r(r.position.x + 3, r.position.y + 3, 48, 80, 0.3)
		if i < cards.size(): real_card(r, cards[i])
		else: paperm(r.position.x, r.position.y, 48, 80, 3)
	return Vector2(w / 2.0, 40)
func show_sheet(c: Vector2, cards: Array) -> Vector2:
	var r := Rect2(c.x - 80, c.y - 52, 160, 104); paperm(r.position.x, r.position.y, r.size.x, r.size.y, 3); var pl := card_places(r.grow(-3.0), cards.size())
	for i in cards.size(): real_card(pl[i], cards[i])
	return Vector2(80, 52)
func show_potion(c: Vector2) -> Vector2:
	var red := "cloth_red"; ballm(c.x, c.y + 10, 25, "ice", 2); disc(c.x, c.y + 10, 22, P(red, 1)); disc(c.x, c.y + 10, 21, P(red, 2)); _cap(c.x, c.y + 10, 21, c.x - 6, c.y + 4, 16, P(red, 3)); R(c.x - 21, c.y - 8, 43, 6, Color(P("ice", 2), 0.6)); R(c.x - 17, c.y - 2, 35, 1, P(red, 4))
	blk(c.x - 8, c.y - 26, 17, 14, "ice", 3); blk(c.x - 10, c.y - 28, 21, 5, "brass", 3); blk(c.x - 6, c.y - 38, 13, 11, "wood_light", 3)
	for k in 5: var by := c.y + 24 - fmod(age * 16.0 + k * 9.0, 28.0); R(c.x - 12 + (k * 7) % 24, by, 2, 2, P(red, 4))
	R(c.x - 14, c.y, 3, 9, P("foam", 2)); R(c.x - 12, c.y - 4, 5, 2, P("foam", 1)); paperm(c.x - 11, c.y + 8, 22, 13, 3); R(c.x - 1, c.y + 10, 3, 9, P(red, 2)); R(c.x - 4, c.y + 13, 9, 3, P(red, 2)); return Vector2(27, 38)
func show_binder(c: Vector2, ramp: String) -> Vector2:
	shadow_r(c.x - 34, c.y - 40, 78, 90, 0.3); blk(c.x - 38, c.y - 44, 76, 88, ramp, 2, true); cylv(c.x - 38, c.y - 44, 14, 88, ramp, 2); R(c.x + 34, c.y - 40, 3, 80, P("ui_paper", 3)); R(c.x + 35, c.y - 40, 1, 80, P("ui_paper", 1))
	for k in 3: ringm(c.x - 32, c.y - 28 + k * 28, 6, 3, "steel", 4)
	for i in 17: R(c.x - 20 + (i % 2), c.y - 38 + i * 4.6, 1, 3, P("cloth_white", 4)); R(c.x + 31, c.y - 38 + i * 4.6, 1, 3, P("cloth_white", 4))
	for q in [[1, -1], [1, 1]]: var p := c + Vector2(37 * q[0], 43 * q[1]); poly(PackedVector2Array([p, p - Vector2(13 * q[0], 0), p - Vector2(0, 13 * q[1])]), P("brass", 3))
	shop_mark(c + Vector2(6, 0), 17.0); return Vector2(38, 44)
func show_pack(c: Vector2, col: Color, n := 1) -> Vector2:
	var fc := snap(col); var fr := String(step_of(fc)[0]); n = clampi(n, 1, 3); var w := 54.0 + (n - 1) * 34.0
	for i in n:
		var x := c.x - w / 2.0 + i * 34.0; var y := c.y - 40.0 + (i % 2) * 3.0; shadow_r(x + 3, y + 4, 54, 80, 0.3); R(x, y, 54, 80, P(fr, 0)); R(x + 1, y + 1, 52, 78, fc); R(x + 1, y + 1, 3, 78, tone(fc, 1)); R(x + 49, y + 1, 4, 78, tone(fc, -1))
		for e in [y + 1.0, y + 72.0]:
			R(x + 1, e, 52, 7, tone(fc, -1))
			for j in 13: R(x + 2 + j * 4, e + (j % 2) * 3, 3, 3, P("gold", 4))
		blk(x + 8, y + 16, 38, 48, fr, maxi(1, int(step_of(fc)[1]) - 1)); shop_mark(Vector2(x + 27, y + 36), 13.0)
		for k in 5: ballm(x + 13 + k * 7, y + 57, 2, "gold", 3)
	return Vector2(w / 2.0, 40)
func show_sleeves(c: Vector2, n := 3) -> Vector2:
	for i in n:
		var x := c.x - n * 21.0 + i * 42.0; var y := c.y - 32.0; shadow_r(x + 3, y + 4, 40, 64, 0.3); card_back(Rect2(x + 3, y + 5, 34, 56)); R(x, y, 40, 64, Color(P("ice", 3), 0.32)); R(x, y, 40, 1, P("ice", 4)); R(x, y, 1, 64, P("ice", 4)); R(x + 39, y, 1, 64, P("ice", 2)); R(x, y + 63, 40, 1, P("ice", 2))
		for k in 22: R(x + 7 + k * 0.4, y + 8 + k, 3, 1, Color(P("foam", 2), 0.4))
	return Vector2(n * 21.0, 32)
func show_bars(c: Vector2, ramp: String, n := 3) -> Vector2:
	var spots := [Vector2(-54, 8), Vector2(2, 8), Vector2(-26, -12), Vector2(-54, -32), Vector2(2, -32)]
	for i in clampi(n, 1, 5):
		var p: Vector2 = c + spots[i]; poly(PackedVector2Array([p + Vector2(8, 0), p + Vector2(44, 0), p + Vector2(52, 19), p + Vector2(0, 19)]), P(ramp, 0)); poly(PackedVector2Array([p + Vector2(9, 1), p + Vector2(43, 1), p + Vector2(45, 7), p + Vector2(7, 7)]), P(ramp, 4)); poly(PackedVector2Array([p + Vector2(7, 8), p + Vector2(45, 8), p + Vector2(50, 18), p + Vector2(2, 18)]), P(ramp, 3)); R(p.x + 4, p.y + 17, 45, 1, P(ramp, 2)); R(p.x + 12, p.y + 2, 16, 1, P("foam", 2))
	return Vector2(54, 26)
func show_leather(c: Vector2, ramp: String) -> Vector2:
	## Finished leather, folded and tied, the top hide's raw edge hanging over the front.
	var n := top_step(ramp); shadow_r(c.x - 58, c.y - 20, 126, 62, 0.3)
	for i in 3:
		var y := c.y + 22 - i * 17.0; var x := c.x - 60.0 + i * 2.0; var w := 120.0 - i * 4.0
		blk(x, y, w, 17, ramp, mini(n - 1, 2 + i % 2), true); R(x + 3, y + 8, w - 12, 1, P(ramp, 0)); R(x + 3, y + 9, w - 14, 1, P(ramp, mini(n, 4)))      # the fold down its edge
		disc(x + w - 5, y + 8, 5, P(ramp, mini(n, 3)))
	poly(PackedVector2Array([c + Vector2(-55, -34), c + Vector2(48, -36), c + Vector2(58, -14), c + Vector2(-58, -11)]), P(ramp, 0)); poly(PackedVector2Array([c + Vector2(-54, -33), c + Vector2(47, -35), c + Vector2(56, -15), c + Vector2(-56, -12)]), P(ramp, mini(n, 4)))
	var pts := PackedVector2Array([c + Vector2(-58, -13)])
	for i in 13: pts.append(c + Vector2(-58 + i * 9.6, 6.0 + [0, 5, 3, 9, 4, 12, 7, 2, 8, 5, 10, 3, 0][i]))
	pts.append(c + Vector2(58, -15)); poly(pts, P(ramp, 0)); var pt2 := PackedVector2Array()
	for q in pts: pt2.append(q + Vector2(signf(c.x - q.x), -1 if q.y > c.y else 1))
	poly(pt2, P(ramp, 3)); R(c.x - 50, c.y - 12, 98, 2, P(ramp, mini(n, 5)))
	for k in 16: R(c.x - 50 + (k * 37) % 100, c.y - 6 + (k * 11) % 12, 3, 1, P(ramp, 2))
	for x in [c.x - 30, c.x + 26]: R(x, c.y - 36, 4, 74, P("cloth_white", 1)); R(x, c.y - 36, 3, 74, P("cloth_white", 3)); R(x - 3, c.y - 25, 10, 5, P("cloth_white", 4)); R(x - 3, c.y - 21, 10, 1, P("cloth_white", 1))
	return Vector2(60, 40)

func has_spr(name: String) -> bool: return _meta.has(name)
func model(name: String) -> String:
	## The drawing of a piece for the model fitted here: "vat_front@3" for the third, falling back to the nearest lesser one that was drawn.
	for l in range(tier, 1, -1):
		if _meta.has("%s@%d" % [name, l]): return "%s@%d" % [name, l]
	return name
func spr_size(name: String) -> Vector2: return Vector2(_meta[model(name)][2], _meta[model(name)][3])
static func _atlas(m: Array) -> Texture2D: return DB.t("ui/bench") if m.size() < 5 else DB.t("ui/bench%d" % int(m[4]))
static func _off(m: Array) -> Vector2: return Vector2(m[5], m[6]) if m.size() > 6 else Vector2.ZERO
func spr(name: String, x: float, y: float, mod := Color.WHITE) -> void:
	## One drawn piece from the bench atlas, its top left corner at (x, y). 1.7.2: a lever's red knob has the hand on it while it is held.
	var m: Array = _meta[model(name)]; var o := _off(m); draw_texture_rect_region(_atlas(m), Rect2(roundf(x) + o.x, roundf(y) + o.y, m[2], m[3]), Rect2(m[0], m[1], m[2], m[3]), mod)
func spr_c(name: String, c: Vector2, mod := Color.WHITE) -> void:
	## 0.92.9: a piece centred on c (whole pixels).
	var m: Array = _meta[model(name)]; spr(name, roundf(c.x - float(m[2]) / 2.0), roundf(c.y - float(m[3]) / 2.0), mod)
func spr_part(name: String, x: float, y: float, w: float, h: float, mod := Color.WHITE) -> void:
	## The top left w by h of a piece: for a thing that shows more or less of itself, like the screw of a press.
	var m: Array = _meta[model(name)]; w = minf(w, m[2]); h = minf(h, m[3]); var o := _off(m)
	if w > 0.0 and h > 0.0: draw_texture_rect_region(_atlas(m), Rect2(roundf(x) + o.x, roundf(y) + o.y, w, h), Rect2(m[0], m[1], w, h), mod)
func spr_rect(name: String) -> Rect2i:
	## 0.92.9: where a piece lies in its atlas.
	var m: Array = _meta[model(name)]; return Rect2i(int(m[0]), int(m[1]), int(m[2]), int(m[3]))
func spr_tex(name: String) -> Texture2D: return _atlas(_meta[model(name)])
func tile(name: String, r: Rect2) -> void:
	## A piece laid side by side and row under row to cover a rectangle, cut off where the rectangle ends.
	var m: Array = _meta[name]; var y := r.position.y
	while y < r.end.y:
		var x := r.position.x; var hh := minf(m[3], r.end.y - y)
		while x < r.end.x:
			var ww := minf(m[2], r.end.x - x); draw_texture_rect_region(_atlas(m), Rect2(x, y, ww, hh), Rect2(m[0], m[1], ww, hh)); x += m[2]
		y += m[3]
var round_bg := Color("2e2a36")   # 0.92.0: what shows through the nipped corners of a die-cut card: the bed it lies on
func card(x: float, y: float, inst: Dictionary, sc := 1.0, veil := 0.0, round := false) -> void:
	## A finished card on the bench, in a place 40 x 52 with (x, y) its top left corner.
	## `veil` lays that much bare paper back over it, for a print that is still coming up. `round` nips the corners, for a die-cut card.
	## 0.95.0: the real card, whole (CardView, as the Cards page and the hand show it), as tall as its place and centered in it; a blank
	## place is card stock of the same shape. A card asked for at twice the size is the large one (card_big).
	if sc >= 1.5: card_big(x, y, inst, veil); return
	var r := card_in(Rect2(x, y, 40, 52))
	if inst.is_empty(): paperm(r.position.x, r.position.y, r.size.x, roundf(r.size.y), 3); R(r.position.x + 3, r.position.y + 4, r.size.x - 6, r.size.y - 8, Color(P("ui_paper", 1), 0.35)); return
	real_card(r, inst)
	if veil > 0.0: R(r.position.x, r.position.y, r.size.x, r.size.y, Color(P("ui_paper", 3), clampf(veil, 0.0, 1.0)))
	if round:                                                         # the die takes a pixel off each corner: what lies under it shows there
		var e := r.end - Vector2.ONE
		for c2 in [r.position, Vector2(e.x, r.position.y), Vector2(r.position.x, e.y), e]: R(c2.x, c2.y, 1, 1, round_bg)
func _falling(r: Rect2, inst: Dictionary, a: float) -> void:
	## 1.7.2: a cut card on its way into the tray, seen through as it goes (it used to turn into blank paper).
	R(r.position.x, r.position.y, r.size.x, r.size.y, Color(P("ui_paper", 3), a)); var q := card_in(Rect2(r.position + Vector2(2, 2), Vector2(40, 52)))
	if not inst.is_empty() and a > 0.05: draw_texture_rect(face_tex(inst, q.size.x), q, false, Color(1, 1, 1, a))
func card_big(x: float, y: float, inst: Dictionary, veil := 0.0) -> void:
	## A card in a place twice the size of the small one (80 x 104). 0.95.0: the real card, whole, as tall as its place.
	var r := card_in(Rect2(x, y, 80, 104))
	if inst.is_empty(): paperm(r.position.x, r.position.y, r.size.x, roundf(r.size.y), 3); R(r.position.x + 5, r.position.y + 7, r.size.x - 10, r.size.y - 14, Color(P("ui_paper", 1), 0.35)); return
	real_card(r, inst)
	if veil > 0.0: R(r.position.x, r.position.y, r.size.x, r.size.y, Color(P("ui_paper", 3), clampf(veil, 0.0, 1.0)))
func card_in(slot: Rect2) -> Rect2:
	## 0.95.0: the card's own shape (CardView, 136 x 226) at the largest whole width that fits `slot`, centered in it, on whole pixels.
	var w := floorf(minf(slot.size.x, slot.size.y * float(CardView.W) / float(CardView.H))); var h := w * float(CardView.H) / float(CardView.W)
	return Rect2((slot.position + (slot.size - Vector2(w, h)) / 2.0).floor(), Vector2(w, h))
func card_places(r: Rect2, n: int, gap := 3.0) -> Array:
	## 0.95.0: where n cards lie on a sheet `r`, whole cards in their own shape: one row of up to three, then a second row.
	n = maxi(n, 1); var per := mini(n, 3); var rows := int(ceil(float(n) / 3.0)); var out := []
	var slot := Vector2((r.size.x - gap * (per + 1)) / per, (r.size.y - gap * (rows + 1)) / rows)
	for k in n:
		var at := r.position + Vector2(gap + (k % per) * (slot.x + gap), gap + (k / per) * (slot.y + gap))
		out.append(card_in(Rect2(at, slot)))
	return out
var faces := {}                 # 0.95.0: the real card, painted by CardView into a picture of its own, by card and size: key -> {vp, used}
func real_card(r: Rect2, inst: Dictionary, mod := Color.WHITE) -> void:
	## 0.95.0: the card exactly as CardView draws it everywhere else, made `r.size.x` wide, tinted by `mod`.
	draw_texture_rect(face_tex(inst, r.size.x), r, false, mod)
func face_tex(inst: Dictionary, w: float) -> Texture2D:
	var dev: float = clampf(get_viewport().get_final_transform().get_scale().x if is_inside_tree() else 2.0, 1.0, 4.0)
	var key := "%s|%d|%d" % [var_to_str(inst).sha1_text(), int(w), int(dev * 10.0)]
	if not faces.has(key):
		var vp := SubViewport.new(); vp.size = Vector2i(roundi(w * dev), roundi(w * CardView.H / CardView.W * dev)); vp.size_2d_override = Vector2i(CardView.W, CardView.H)
		vp.size_2d_override_stretch = true; vp.transparent_bg = true; vp.disable_3d = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST if w >= CardView.W else Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR
		var cv := CardView.new(); cv.hints = false; var cc := inst.duplicate(); if not cc.has("mods"): cc["mods"] = []
		vp.add_child(cv); cv.show_card(cc); add_child(vp); faces[key] = {"vp": vp, "used": age}
	faces[key].used = age
	return (faces[key].vp as SubViewport).get_texture()
func card_at(cards: Array, k: int) -> Dictionary: return cards[k] if k >= 0 and k < cards.size() else {}
func sheet_cards(r: Rect2, cards: Array, shown := 1.0, per_row := 3) -> void:
	## A printed sheet's cards, laid out in rows inside `r` the way they will be cut apart.
	var rows := int(ceil(float(maxi(1, cards.size())) / float(per_row))); var x0 := r.position.x + (r.size.x - per_row * 44.0) / 2.0 + 2.0; var y0 := r.position.y + (r.size.y - rows * 56.0) / 2.0 + 2.0
	for k in rows * per_row:
		var x := x0 + (k % per_row) * 44.0; var y := y0 + (k / per_row) * 56.0
		if k < cards.size(): card(x, y, cards[k], 1.0, 1.0 - shown)
		elif shown > 0.5: var er := card_in(Rect2(x, y, 40, 52)); R(er.position.x + 2, er.position.y + 2, er.size.x - 4, er.size.y - 4, Color(P("ui_paper", 1), 0.3))
func frame_of(fps: float, n: int) -> int: return int(age * fps) % n

# ------------------------------------------------------------------ the room round the bench, and its light
func room_side() -> void:   # (what hangs on the wall is laid over it in _draw_bench)
	## The whole screen, seen from the side: the back room's wall of dressed stone over a panelled dado, and the workbench along the bottom.
	## 0.92.0: redrawn to the art guide. The lamps hang above the frame: their warm light is laid over all of it in _light. (The shelf and
	## the lamps that were drawn here are gone: the title, the plate and the job ticket covered them, and the shelf showed through the ticket.)
	var top := O.y + H - 36.0; var dado := top - 62.0
	tile("wall", Rect2(0, 0, SW, dado)); tile("dado", Rect2(0, dado, SW, top - dado))
	draw_rect(Rect2(0, top - 3, SW, 3), Color(P("shadow", 0), 0.36)); tile("benchside", Rect2(0, top, SW, SH - top))
func room_top() -> void:
	## The whole screen, seen from above: the bench top, oak boards running across it. (0.92.0: its edges fall into shade in _light)
	## 1.7.2: every trade has a worktop of its own, and its own things lying about round the edges of it (TOPS).
	var t := setting(); tile(String(t[0]), Rect2(0, 0, SW, SH))
	for q in t[1]:
		if String(q[0]) != "cards": spr(String(q[0]), q[1], q[2]); continue
		for k in 3: var r := Rect2(float(q[1]) - 9.0 + k * 5.0, float(q[2]) + k * 3.0, 34, 52); shadow_r(r.position.x + 2, r.position.y + 3, 34, 52, 0.3); card_back(r)      # 1.27.0: a few of your own cards, back up
func side_room() -> void: pass                                        # the room is drawn before the bench now: these are kept so older benches still run
func top_bench() -> void: pass
static func _soft() -> GradientTexture2D:
	if _gl == null:
		var gr := Gradient.new(); gr.offsets = PackedFloat32Array([0.0, 0.3, 0.7, 1.0]); gr.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.62), Color(1, 1, 1, 0.16), Color(1, 1, 1, 0)])
		_gl = GradientTexture2D.new(); _gl.gradient = gr; _gl.fill = GradientTexture2D.FILL_RADIAL; _gl.fill_from = Vector2(0.5, 0.5); _gl.fill_to = Vector2(1.0, 0.5); _gl.width = 128; _gl.height = 128
	return _gl
static func _vig() -> GradientTexture2D:
	if _vg == null:
		var c := Color("1a1424"); var gr := Gradient.new(); gr.offsets = PackedFloat32Array([0.0, 0.5, 0.8, 1.0]); gr.colors = PackedColorArray([Color(c, 0.0), Color(c, 0.0), Color(c, 0.26), Color(c, 0.52)])
		_vg = GradientTexture2D.new(); _vg.gradient = gr; _vg.fill = GradientTexture2D.FILL_RADIAL; _vg.fill_from = Vector2(0.5, 0.5); _vg.fill_to = Vector2(1.0, 0.5); _vg.width = 256; _vg.height = 256
	return _vg
func _light() -> void:
	## 0.92.0: the light of the back room, laid over the bench: a warm pool under each lamp, the dark gathering in the corners of the room, and
	## a glow over whatever on the bench gives off light (glow()). Smooth, as the light in the world is; in screen measure.
	var t := _soft(); var warm := P("light_warm", 1)
	if view == "side":
		for lx in [118.0, 372.0]: draw_texture_rect(t, Rect2(lx - 260.0, -140.0, 520, 470), false, Color(warm, 0.17))
	else: draw_texture_rect(t, Rect2(O.x + W / 2.0 - 340.0, O.y + H / 2.0 - 260.0, 680, 520), false, Color(warm, 0.13))
	draw_texture_rect(_vig(), Rect2(-50, -40, SW + 100, SH + 80), false)
	for gl in _glows:
		var p: Vector2 = (gl[0] as Vector2) + O; var r: float = gl[1]; draw_texture_rect(t, Rect2(p.x - r, p.y - r, r * 2.0, r * 2.0), false, Color(gl[2] as Color, float(gl[3])))

# ------------------------------------------------------------------ gauges, and how a step went
func meter_v(x: float, y: float, h: float, v: float, lo: float, hi: float, name: String, top := 1.0) -> void:
	## An upright gauge: a glass in a brass case, a scale up its side, the green band where the needle should be, and the needle.
	## (0.92.0: a brass case and a dark glass, in the palette's steps)
	blk(x - 1, y - 1, 16, h + 2, "brass", 3); R(x + 2, y + 2, 10, h - 4, P("ink", 1)); R(x + 2, y + 2, 10, 1, P("ink", 3)); R(x + 2, y + 2, 1, h - 4, P("ink", 2))
	var span := h - 2.0
	for k in 11: R(x + 2, y + 1.0 + roundf(span * k / 10.0), 2 if k % 5 != 0 else 4, 1, Color(P("ui_paper", 1), 0.55))
	var gy := y + 1.0 + span * (1.0 - clampf(hi / top, 0.0, 1.0)); var gh := span * clampf((hi - lo) / top, 0.0, 1.0)
	R(x + 3, gy, 9, gh, Color(P("leaf", 3), 0.8)); R(x + 3, gy, 9, 1, P("leaf", 5)); R(x + 3, gy + gh - 1, 9, 1, P("leaf", 2))
	var ny := clampf(y + 1.0 + span * (1.0 - clampf(v / top, 0.0, 1.0)), y + 1.0, y + h - 2.0); var ok := v >= lo and v <= hi
	R(x - 3, ny - 1, 20, 3, P("ink", 0)); R(x - 2, ny, 18, 1, P("leaf", 5) if ok else P("gold", 4)); R(x + 16, ny - 2, 2, 5, P("ink", 0)); R(x + 16, ny - 1, 1, 3, P("leaf", 5) if ok else P("gold", 4))
	if name != "": text(name, x - 23, y + h + 13, PAPER, 60, HORIZONTAL_ALIGNMENT_CENTER)
func meter_h(x: float, y: float, w: float, v: float, lo: float, hi: float, name: String, top := 1.0) -> void:
	## The same gauge lying along.
	blk(x - 1, y - 1, w + 2, 14, "brass", 3); R(x + 2, y + 2, w - 4, 8, P("ink", 1)); R(x + 2, y + 2, w - 4, 1, P("ink", 3))
	var span := w - 2.0
	for k in 11: R(x + 1.0 + roundf(span * k / 10.0), y + 8 if k % 5 != 0 else y + 6, 1, 2 if k % 5 != 0 else 4, Color(P("ui_paper", 1), 0.55))
	var gx := x + 1.0 + span * clampf(lo / top, 0.0, 1.0); var gw := span * clampf((hi - lo) / top, 0.0, 1.0)
	R(gx, y + 3, gw, 7, Color(P("leaf", 3), 0.8)); R(gx, y + 3, 1, 7, P("leaf", 5)); R(gx + gw - 1, y + 3, 1, 7, P("leaf", 2))
	var nx := clampf(x + 1.0 + span * clampf(v / top, 0.0, 1.0), x + 1.0, x + w - 2.0); var ok := v >= lo and v <= hi
	R(nx - 1, y - 3, 3, 18, P("ink", 0)); R(nx, y - 2, 1, 16, P("leaf", 5) if ok else P("gold", 4))
	if name != "": text(name, x, y - 4, PAPER)
func bar_h(x: float, y: float, w: float, v: float, c: Color, name := "") -> void:
	## A plain bar that fills: how far along something is.
	blk(x - 1, y - 1, w + 2, 10, "brass", 2); R(x + 1, y + 1, w - 2, 6, P("ink", 1))
	var fw := roundf((w - 2.0) * clampf(v, 0.0, 1.0))
	if fw > 0.0: R(x + 1, y + 1, fw, 6, c); R(x + 1, y + 1, fw, 1, tone(c, 1)); R(x + 1, y + 6, fw, 1, tone(c, -1))
	if name != "": text(name, x, y - 3, PAPER)
func _badge(p: Vector2, k: int, a: float, t: float) -> void:
	## How a step went, as a mark rather than a word: a green tick in a ring for good work, a gold dot for fair, a red cross for poor.
	## It springs up and fades as it rises.
	var c := Vector2(roundf(p.x), roundf(p.y - 6.0)); var ramp: String = ["cloth_red", "gold", "leaf"][k]; var r := 7.0 if t > 0.08 else 8.0
	disc(c.x + 1, c.y + 2, r, Color(P("shadow", 0), 0.3 * a)); disc(c.x, c.y, r, Color(P(ramp, 0), a)); disc(c.x, c.y, r - 1.0, Color(P(ramp, 2), a)); _cap(c.x, c.y, r - 1.0, c.x - 2, c.y - 2, r - 1.5, Color(P(ramp, 3), a))
	var ink := Color(P("foam", 2), a)
	match k:
		2:
			for q in [Vector2(-3, 0), Vector2(-2, 1), Vector2(-1, 2), Vector2(0, 1), Vector2(1, 0), Vector2(2, -1), Vector2(3, -2)]: R(c.x + q.x, c.y + q.y, 1, 2, ink)
		1: R(c.x - 1, c.y - 1, 3, 3, ink)
		_:
			for i in 5: R(c.x - 2 + i, c.y - 2 + i, 1, 1, ink); R(c.x + 2 - i, c.y - 2 + i, 1, 1, ink)
	if t < 0.25:
		var sp := t / 0.25; var col := Color(P(ramp, 4), (1.0 - sp) * a)
		for d in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1), Vector2(0.7, 0.7), Vector2(-0.7, 0.7), Vector2(0.7, -0.7), Vector2(-0.7, -0.7)]: R(c.x + d.x * (r + 3.0 + sp * 6.0), c.y + d.y * (r + 3.0 + sp * 6.0), 1, 1, col)
