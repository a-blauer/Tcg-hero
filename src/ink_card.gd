class_name InkCard
extends Control
## 1.29.0: how to get more ink, on the screen while it is being learned ("We also need a tutorial on screen that explains how to make and get more ink"). At the top, what each plant
## gives and how much of each ink there is; under it the steps, one line each: ticked off as they are done, with a gold arrow at the one to do now. It stands at the left under the
## goal, from the moment ink is the goal (or the press first runs short) until the first ink is made. Its cross puts it away; the Journal and the Card Press bring it back (show_again).
const W := 172.0
const LINE := 12.0
var hud; var t := 0.0; var rows := []; var was := ""; var cross: Button; var bye := 0.0; var just := {}

func _init(h) -> void:
	hud = h; name = "InkCard"; mouse_filter = Control.MOUSE_FILTER_IGNORE; size = Vector2(W, 100); visible = false
	cross = UIKit.button("", func(): put_away(), "CloseButton"); cross.icon = RingWindow.close_icon(); cross.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER; cross.tooltip_text = "Put this away. The Journal (J) brings it back."; cross.focus_mode = Control.FOCUS_NONE; add_child(cross); cross.size = Vector2(14, 14); cross.position = Vector2(W - 17, 4)

static func state() -> String: return String(G.state.get("ink_card", ""))
static func show_again() -> void: G.state["ink_card"] = "on"
static func put_away() -> void: G.state["ink_card"] = "shut"; Sfx.play("ui_close", 0.5)
static func learned() -> bool: return int(G.state.get("stats", {}).get("ground", 0)) > 0
static func pigments() -> Array: return ["woad", "berries", "marigold", "coal"]
static func has_all(owned: Callable) -> bool:
	## Whether there is one plant or mineral for each of the four inks, counted by `owned`.
	return DB.INKS.all(func(k): return DB.PIGMENT.keys().any(func(p): return String(DB.PIGMENT[p][0]) == k and int(owned.call(p)) > 0))
static func steps() -> Array:
	## [what to do, whether it is done], in order. Test 2: seeds from the square, a garden in the basement, coal out of the ground.
	var made := learned(); var dg: Dictionary = G.state.get("dig", {}); var beds: Array = (dg.get("beds", {}) as Dictionary).values(); var sown: bool = beds.any(func(b): return String(b.k) in ["woad", "berries", "marigold"])
	var got: bool = ["woad", "berries", "marigold"].any(func(k): return G.have(k) > 0)
	return [["Buy seeds on the square", made or sown or DeskSeeds.kinds() >= 3], ["Build garden beds below (%s)" % G.key_name("build"), made or not beds.is_empty()], ["Plant the seeds in them", made or sown],
		["Pick the plants a day later", made or got], ["Dig up coal for black ink", made or G.have("coal") > 0], ["Build an Ink Mill in the back (%s)" % G.key_name("build"), made or G.has_building("ink_vat")], ["Grind it all at the Ink Mill (%s)" % G.key_name("work"), made]]
static func due() -> bool:
	## Whether it is time for it: ink is the goal.
	var i := int(G.state.journal); return i < DB.JOURNAL.size() and String(DB.JOURNAL[i][0]) in ["seeds", "bed", "blank"]

func _process(dt: float) -> void:
	if G.state.is_empty() or hud.world == null or hud.world.player == null: visible = false; return
	t -= dt; bye = maxf(0.0, bye - dt)
	if t <= 0.0:
		t = 0.3
		if state() == "" and (due() or _short()) and not learned(): G.state["ink_card"] = "on"
		_look()
	visible = (state() == "on" or (state() == "done" and bye > 0.0)) and hud.window == null and hud.decor == null and not hud.boss_box.visible and not hud.paused
	if visible: var k: float = hud.quest_panel.scale.x; scale = Vector2(k, k); position = hud.quest_panel.position + Vector2(0, (hud.quest_panel.size.y + 4.0) * k) if hud.quest_panel.visible else hud.quest_panel.position
	for q in just.keys(): just[q] = float(just[q]) - dt; queue_redraw(); if float(just[q]) <= 0.0: just.erase(q)
static func _short() -> bool:
	## The press has a card waiting that it has no ink for.
	return G.state.buildings.any(func(b): return String(b.type) == "card_press" and not G.short_ink(b).is_empty())
func _look() -> void:
	if state() != "on": return
	var had: Array = rows; rows = steps(); var key := str([rows, DB.INKS.map(func(k): return G.count(k)), pigments().map(func(p): return G.have(String(p)))])
	if key == was: return
	was = key
	for i in rows.size(): if i < had.size() and rows[i][1] and not had[i][1]: just[i] = 1.2; Sfx.play("work_good", 0.35)
	if learned() and not had.is_empty() and not had[-1][1]: G.state["ink_card"] = "done"; bye = 7.0      # the first ink: it stays a moment longer, all ticked
	size = Vector2(W, 66.0 + rows.size() * LINE); queue_redraw()

func _draw() -> void:
	var f: Font = DB.fonts["Jersey10-Regular"]; draw_style_box(UIKit.piece("hud_task", 8, 5, 14, 6, 6, 1, 13, 4), Rect2(Vector2.ZERO, size)); draw_texture(DB.icon("ink_c"), Vector2(7, 3)); draw_string(DB.fonts["Jersey15-Regular"], Vector2(25, 15), "Getting more ink", HORIZONTAL_ALIGNMENT_LEFT, -1, 15, UIKit.INK)
	for i in 4:                                                        # what gives which ink, and how much of it there is
		var p := String(pigments()[i]); var k := String(DB.INKS[i]); var at := Vector2(10 + (i % 2) * 78, 21 + (i / 2) * 18); var n := G.count(k); draw_texture(DB.icon(p), at); draw_texture(DB.icon(k), at + Vector2(26, 0))
		for q in 4: draw_rect(Rect2(at + Vector2(18 + q, 4 + q), Vector2(1, 7 - q * 2)), Color(UIKit.INK, 0.55))
		draw_string(f, at + Vector2(44, 12), str(n), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("9c1f2b") if n < 4 else UIKit.INK)
	for x in range(9, int(W) - 9, 4): draw_rect(Rect2(x, 58, 1, 1), Color(UIKit.INK, 0.35))
	var now := true
	for i in rows.size():
		var y := 61.0 + i * LINE; var done: bool = rows[i][1]; var at := Vector2(10, y)
		if just.has(i) and fmod(float(just[i]), 0.3) > 0.15: draw_rect(Rect2(7, y, W - 14, LINE), Color("ffe08a"))
		if done: for q in [[0, 4], [1, 5], [2, 6], [3, 5], [4, 4], [5, 3], [6, 2]]: draw_rect(Rect2(at + Vector2(q[0], q[1]), Vector2(1, 2)), Color("2f6b2c"))
		elif now: for q in 4: draw_rect(Rect2(at + Vector2(1 + q, 2 + q), Vector2(1, 8 - q * 2)), Color("b46a10"))
		else: draw_rect(Rect2(at + Vector2(2, 5), Vector2(2, 2)), Color(UIKit.INK, 0.4))
		draw_string(f, Vector2(21, y + 10), String(rows[i][0]), HORIZONTAL_ALIGNMENT_LEFT, W - 26.0, 13, Color(UIKit.INK, 0.55) if done else (UIKit.INK if now else Color(UIKit.INK, 0.75)))
		if not done: now = false
