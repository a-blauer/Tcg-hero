class_name DigLift
extends GameWindow
## The lift under the shop: the ground cut open (assets/ui/desk_lift.png), a band for each layer. Point at one and the board at the right says what it is, how much of it you have seen, or what has to
## happen before the lift goes there: its lord's death upstairs of it, and the travel tool somebody at the Gilded Hand plays for. Then the ride (Ride): the next layer is worked out while you go down.
const BY := 45.0; const BH := 20.0; const BX := 62.0; const BW := 328.0
var at := 0; var over := -1
func cover() -> String: return "green"
func _init(h) -> void: hud = h; at = Dig.lv; frame("The Lift", 609, 330); rebuild()

# ------------------------------------------------------------------ where it goes
static func lord_of(l: int) -> String: return DigThemes.zone(l) + "_3"
static func why_not(l: int) -> Array:
	## What is still missing before the lift goes to a layer: ["lord", its name], ["tool", the zone whose tool it takes], or nothing. 2.0.0: a shop from before goes as deep as its hero had come north
	## (G.state.lift), whoever of the lords is still alive; but the bottom opens to nobody before all twelve are beaten.
	if l <= 0: return []
	if l >= DigThemes.LAST: for k in DigThemes.LAST: if not Plans.beaten(lord_of(k)): return ["lord", k]
	for k in range(int(G.state.get("lift", 0)) + 1, l + 1):
		if not Plans.beaten(lord_of(k - 1)): return ["lord", k - 1]
		if k < DigThemes.LAST and not Travel.mine(DigThemes.zone(k)): return ["tool", k]
	return []
static func deepest() -> int:
	var l := 0
	while l < DigThemes.LAST and why_not(l + 1).is_empty(): l += 1
	return l
static func next_step() -> String:
	## What there is to do before the lift goes one layer farther, for the note at the left.
	var l := deepest() + 1
	if l > DigThemes.LAST: return "Take the lift to the bottom"
	if not been(l - 1): return "Take the lift down to %s" % DigThemes.in_text(l - 1)
	var w := why_not(l)
	if w[0] == "lord": return "Beat %s in %s" % [String(BossBook.ALL[lord_of(int(w[1]))].name).replace("The ", "the "), DigThemes.in_text(int(w[1]))]
	var z := DigThemes.zone(int(w[1])); return "Win the %s from %s" % [Travel.name_of(z), ToolDuel.who(z)]
static func been(l: int) -> bool: return l == 0 or (G.state.get("dig", {}).get("layers", {}) as Dictionary).has(str(l))
static func bosses(l: int) -> int: return [1, 2, 3].filter(func(k): return Plans.beaten("%s_%d" % [DigThemes.zone(l), k])).size() if l < DigThemes.LAST else int(G.state.get("ended", false))

func refresh() -> void:
	var st := Desk.page(self, "lift"); var deep := deepest()
	for l in DigThemes.LAST + 1:
		var open_ := why_not(l).is_empty(); var y := BY + l * BH; var tall := BH if l < DigThemes.LAST else 18.0
		Desk.hot(st, Vector2(BX, y), Vector2(BW, tall), func(b: Control):
			var on: bool = l == at; var lit: bool = b.is_hovered()
			if not open_: b.draw_rect(Rect2(0, 1, BW, tall - 1), Color(0.05, 0.03, 0.08, 0.66 if not lit else 0.50))
			elif lit: b.draw_rect(Rect2(0, 1, BW, tall - 1), Color(1, 0.95, 0.8, 0.10))
			if on: b.draw_rect(Rect2(0.5, 1.5, BW - 1, tall - 2), Color("ffd866"), false, 1.0)
			var nm := DigThemes.name_of(l) if open_ or l <= deep + 1 else "?"; var w := Desk.wide(nm, "", 15); b.draw_rect(Rect2(8, 3, w + 26, 15), Color(0.09, 0.06, 0.12, 0.78)); Desk.draw_words(b, str(l + 1), Vector2(12, 3), 16.0, 15, Color("ffd866") if open_ else Color("a89ab4")); Desk.draw_words(b, nm, Vector2(28, 3), 220.0, 15, Color("fff3d6") if open_ else Color("a89ab4"))
			if l < DigThemes.LAST and (open_ or bosses(l) > 0):
				for k in 3: var c := Vector2(BW - 46 + k * 13, 10); b.draw_circle(c, 5.0, Color("1a1220")); b.draw_circle(c, 4.0, Color("ffcf4a") if Plans.beaten("%s_%d" % [DigThemes.zone(l), k + 1]) else Color("4a3f54"))
			if l == Dig.lv and Dig.below: b.draw_texture(DB.icon("pick_%d" % G.tool_grade()), Vector2(BW - 74, 2)),
			func(): at = l; rebuild(), "")
	# ---- the board
	var o := Desk.sheet(st, "note", Vector2(402, 8), Vector2(198, 256), "red"); var ok := why_not(at); var nm := DigThemes.name_of(at); var known: bool = ok.is_empty() or at <= deep + 1
	Desk.words(o, "Layer %d" % (at + 1) if at < DigThemes.LAST else "The end of the shaft", Vector2(14, 8), 170, "Soft", 14); Desk.words(o, nm if known else "Nobody knows", Vector2(14, 21), 172, "Strong", 19)
	Desk.paint(o, Vector2(14, 45), Vector2(170, 84), func(ci: Control):          # what it looks like there: out of the picture the lift goes down on. Dark until the lift goes there
		var d := CutView.info(); var src := Rect2(52, float(d.floors[at]) - 78.0, 168, 82) if at < DigThemes.LAST else Rect2(70, float(d.flow) + 70.0, 168, 82)
		ci.draw_rect(Rect2(0, 0, 170, 84), Color("2a1c22")); ci.draw_texture_rect_region(DB.t("ui/cut"), Rect2(1, 1, 168, 82), src, Color.WHITE if ok.is_empty() else (Color(0.20, 0.18, 0.26) if known else Color(0.05, 0.04, 0.08))))
	Desk.text(o, String(DigThemes.of(at).say) if known else "You can hear water dripping down there, and that's all.", Vector2(14, 133), 170, "", 14, 3)
	if ok.is_empty():
		var y := 182.0
		if at < DigThemes.LAST:
			for q in _facts(at): Desk.words(o, String(q[0]), Vector2(14, y), 104, "Soft", 14); Desk.words(o, String(q[1]), Vector2(110, y), 72, "Strong", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 15.0
		var danger := DigThemes.danger_word(at)
		if danger != "": Desk.words(o, "Watch out for", Vector2(14, y), 92, "Soft", 14); Desk.words(o, danger, Vector2(78, y), 104, "Warn", 14, HORIZONTAL_ALIGNMENT_RIGHT)
	else:
		var y := 178.0
		if ok[0] == "lord":
			var id := lord_of(int(ok[1])); Desk.words(o, "To get there", Vector2(14, y), 170, "Soft", 14); Desk.text(o, "Beat %s. The lift shaft goes on under that chamber." % (String(BossBook.ALL[id].name) if int(ok[1]) <= deep + 1 else "the lord of the layer above"), Vector2(14, y + 14), 170, "Strong", 14, 4)
		else:
			var z := DigThemes.zone(int(ok[1])); Desk.words(o, "To get there", Vector2(14, y), 170, "Soft", 14); Desk.pic(o, Travel.icon(z, 24), Vector2(12, y + 17)); Desk.text(o, "Win the %s. %s plays for it at the Gilded Hand." % [Travel.name_of(z), ToolDuel.who(z)], Vector2(42, y + 14), 144, "Strong", 14, 4)
	var here: bool = at == Dig.lv and Dig.below; var why := "" if ok.is_empty() and not here else ("You are here." if here else "The lift doesn't go there yet.")
	Desk.key(st, "You are here" if here else ("Go down" if at > Dig.lv or not Dig.below else "Go up"), func(): _go(at), Vector2(402, 271), Vector2(126, 28), "GoldButton", why)
	if Dig.below: Desk.key(st, "Shop", func(): var hh = hud; hh.close_window(false); DoorFade.go(hh.world, hh.world.dig.go_up), Vector2(534, 271), Vector2(66, 28), "", "", "Go straight up to your shop.")
static func _facts(l: int) -> Array:
	var all: Dictionary = Dig.st_of(l) if been(l) else {}; var dug := 0; var out := []
	out.append(["For level", "%d and up" % G.rec_level(DigThemes.level(l))]); out.append(["Bosses beaten", "%d of 3" % bosses(l)])
	dug = (all.get("caves", []) as Array).size(); out.append(["Caverns found", str(dug) if dug > 0 else "none yet"])
	return out
func _go(l: int) -> void:
	var hh = hud; hh.close_window(false); var r := Ride.new(); r.hud = hh; r.to = l; hh.add_child(r)

class Ride extends Control:
	## The way down, or up, on the ground cut open (CutView): the cage goes by one layer after another. The layer you are going to is worked out on the side while it lasts; the cage waits for it.
	var hud; var to := 0; var from := 0; var t := 0.0; var job := -1; var at := 0.0; var speed := 0.0; var stage := 0; var v: CutView; var nm: Label
	func _ready() -> void:
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); process_mode = Node.PROCESS_MODE_ALWAYS; mouse_filter = Control.MOUSE_FILTER_STOP; theme = DB.theme; from = Dig.lv; modulate.a = 0.0; get_tree().paused = not Net.on; hud.world.player.hands_off = true; Sfx.play("ratchet", 0.9); z_index = 10
		v = CutView.new(); v.day = 0.0 if G.is_night() else 1.0; v.king = not bool(G.state.get("ended", false)); add_child(v); v.ride(CutView.hero()); at = CutView.stop_at(from); _place()
		nm = UIKit.label("", "TitleLight"); nm.add_theme_font_size_override("font_size", 30); nm.add_theme_color_override("font_color", Color("ffe6a8")); nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; nm.position = Vector2(0, 306); nm.size = Vector2(640, 36); var bd := Control.new(); bd.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(bd); bd.draw.connect(func(): for y in 14: bd.draw_rect(Rect2(0, 360 - (y + 1) * 5, 640, 5), Color(0.03, 0.02, 0.06, 0.8 * (1.0 - y / 14.0)))); nm.add_theme_constant_override("outline_size", 6); add_child(nm); _name()
	func _place() -> void: v.cage = at + (sin(t * 21.0) * 0.45 if stage == 1 else 0.0); v.cam = clampf(at - 206.0, 0.0, float(CutView.info().h) - 360.0)
	func _name() -> void:
		var l := 0
		for q in DigThemes.LAST + 1: if absf(CutView.stop_at(q) - at) < absf(CutView.stop_at(l) - at): l = q
		nm.text = DigThemes.name_of(l)
	func _process(dt: float) -> void:
		t += dt
		if stage == 0:
			modulate.a = minf(1.0, t / 0.35)
			if t >= 0.4:
				stage = 1; var dg: Dig = hud.world.dig; dg.leave(); Dig.st_of(to); dg.away = true
				if Net.on: dg.prepare(to); job = -2                       # (playing together the save is shared, and may change at any moment: so it is done in one go, in the dark at the start of the way)
				else: job = WorkerThreadPool.add_task(dg.prepare.bind(to), true)
		elif stage == 1:
			var goal := CutView.stop_at(to); var way := signf(goal - at); var top := clampf(absf(goal - CutView.stop_at(from)) / 2.0, 120.0, 420.0); speed = minf(speed + dt * 300.0, minf(top, maxf(22.0, absf(goal - at) * 2.6))); at = move_toward(at, goal - way * 20.0 if not _ready_() else goal, speed * dt)
			if int(t * 5.0) != int((t - dt) * 5.0): Sfx.play("ratchet", 0.25)
			if _ready_() and absf(goal - at) < 0.6 and t > 1.5:
				if job >= 0: WorkerThreadPool.wait_for_task_completion(job)
				at = goal; stage = 2; t = 0.0; Sfx.play("thud", 0.7); var dg: Dig = hud.world.dig; dg.settle(); dg.away = false; dg.arrive(); hud.world.player.hands_off = false
		else:
			modulate.a = 1.0 - clampf((t - 0.35) / 0.4, 0.0, 1.0)
			if t > 0.8: get_tree().paused = false; queue_free(); return
		_place(); _name()
	func _input(e: InputEvent) -> void:
		if not e is InputEventMouseMotion: get_viewport().set_input_as_handled()      # (nothing else can be done on the way)
	func _ready_() -> bool: return job == -2 or (job >= 0 and WorkerThreadPool.is_task_completed(job))
