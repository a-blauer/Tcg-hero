class_name WorkWindow
extends Control
## A station worked by hand. It has the whole screen: the bench, the room behind it, and a job ticket pinned at the side
## that says what you are making, the steps, and afterwards how it went. It is not part of the station's menu.
##
## A job is {"title": the station, "game": which bench, "uses": {}, "makes": {}, "opts": {}, and optionally
##   "note": what good and fine work earn, "can": Callable -> bool (is there enough to work with), "make": Callable(grade) -> String (does it, and says what came of it)}.

const GRADES := [["Rough work", "Red", 1], ["Good work", "Gold", 2], ["Great work", "Green", 3]]
var hud
var b: Dictionary
var job: Dictionary
var game: WorkGame
var side: VBoxContainer
var ticket: PanelContainer
var grade := -1
var made := ""
var runs := 0
var best_grade := -1            # the best work done at this sitting
var next_t := -1.0              # counting down to the next piece: the work goes on by itself until it is stopped or the stock runs out
var next_bar: ProgressBar
const NEXT_WAIT := 0.9      # 0.48.0: was 2.6

func _init(h, building: Dictionary, j: Dictionary) -> void:
	hud = h; b = building; job = j; custom_minimum_size = Vector2(640, 360); size = Vector2(640, 360); mouse_filter = Control.MOUSE_FILTER_STOP
	var plate := Control.new(); plate.mouse_filter = Control.MOUSE_FILTER_IGNORE; plate.set_anchors_preset(Control.PRESET_FULL_RECT); plate.z_index = 1
	plate.draw.connect(func():                                        # the name of the work on the same brass-edged band every window has, and how it is being done on a tag
		plate.draw_style_box(UIKit.band_box(), Rect2(36, 4, 400, 26))
		plate.draw_string(DB.fonts["Jersey20-Regular"], Vector2(46, 24), String(job.title), HORIZONTAL_ALIGNMENT_LEFT, 280, 20, WorkGame.P("ui_paper", 4))      # 0.92.0: the palette's own paper
		var f: Font = DB.fonts["Jersey10-Regular"]; var tag := ("Model %d of %d" % [G.tier(b), G.model_max(b)]) if b.has("type") and DB.BUILDINGS.has(String(b.type)) and String(DB.BUILDINGS[String(b.type)].kind) != "craft" else "By hand"; var tw: float = f.get_string_size(tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		plate.draw_style_box(UIKit.soft(WorkGame.P("ui_slate", 1), UIKit.BRASS_LO, 6, 0, 0), Rect2(428 - tw - 12, 9, tw + 12, 16)); plate.draw_string(f, Vector2(428 - tw - 6, 21), tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIKit.BRASS_HI))
	add_child(plate); rebuild()

static func grade_of(q: float) -> int: return 2 if q >= FINE else (1 if q >= GOOD else 0)
const FINE := 0.9                # fine work is every step done well; good work is most of them; anything less is rough
const GOOD := 0.72
static func bench(kind: String, st := {}) -> WorkGame:
	## The bench for a kind of work at a station. Every model of a station is a different machine, with work of its own.
	## The four stations of the line have five; the others three. A model whose bench is not built yet works like the one before it.
	var t := clampi(int(st.get("lvl", 1)), 1, 5)
	var set: Array = []
	match kind:
		"sheet": set = [WorkSheet, WorkSheetRig, WorkSheetStamper, WorkSheetBeater, WorkSheetWire]
		"stir": set = [WorkStir, WorkStirMuller, WorkStirMill, WorkStirRoller, WorkStirTriple]
		"press": set = [WorkPress, WorkPressHand, WorkPressPlaten, WorkPressAuto, WorkPressRotary]
		"cut": set = [WorkCut, WorkCutShear, WorkCutLever, WorkCutIron, WorkCutDie] if String(st.get("type", "card_cutter")) == "card_cutter" else [WorkCut, WorkCutShear, WorkCutLever]
		"pour": set = [WorkPour, WorkPourPump, WorkPourTaps]
		"smelt": set = [WorkSmelt]
		"tan": set = [WorkTan]
		"weave": set = [WorkWeave]
		"forge": set = [WorkForge]
		"cook": set = [WorkCook]                                       # 0.88.0: the kitchen cooks: one bench, steadier heat on a better model
		"restore": set = [WorkRestore]                                  # 0.88.0
		_: set = [WorkCrimp, WorkCrimpBelt, WorkCrimpPocket]
	var g: WorkGame = set[mini(t, set.size()) - 1].new(); g.batch = G.batch(st) if not st.is_empty() else 1
	return g

func can() -> bool:
	if job.has("can"): return bool(job.can.call())
	return G.can_pay(job.uses)

func rebuild() -> void:
	## A fresh bench for a fresh piece of work.
	if game != null and is_instance_valid(game): game.queue_free()
	if ticket != null and is_instance_valid(ticket): ticket.queue_free()
	game = bench(String(job.game), b); game.opts = job.get("opts", {}); game.tier = clampi(int(b.get("lvl", 1)), 1, 5); game.ease = G.bench_ease(String(job.game))
	game.stepped.connect(_side); game.finished.connect(_done); add_child(game); move_child(game, 0)
	ticket = PanelContainer.new(); ticket.theme_type_variation = "Dark"; ticket.position = Vector2(446, 34); ticket.custom_minimum_size = Vector2(186, 0); ticket.size = Vector2(186, 0); add_child(ticket)
	var pad := MarginContainer.new(); ticket.add_child(pad)
	for sd in ["left", "right", "top", "bottom"]: pad.add_theme_constant_override("margin_" + sd, 1)
	side = UIKit.vbox(3); pad.add_child(side); grade = -1; _side()

func _cap(text: String) -> Label:
	## A small brass heading on the dark ticket.
	var l := UIKit.label(text.to_upper(), "CaptionLight"); l.add_theme_color_override("font_color", UIKit.BRASS_HI); return l

func _rule() -> ColorRect:
	var r := ColorRect.new(); r.color = WorkGame.P("ui_slate", 2); r.custom_minimum_size = Vector2(0, 1); return r      # 0.92.0: a palette colour

func _side() -> void:
	if side == null or not is_instance_valid(side): return
	UIKit.clear(side)
	if grade >= 0: _result(); return
	var uses: Dictionary = job.uses; var makes: Dictionary = job.makes
	if not uses.is_empty() or not makes.is_empty():                       # what goes in and what comes out, as one line: this becomes that
		side.add_child(_cap("This job"))
		var few: bool = uses.size() + makes.size() <= 3 and not uses.is_empty() and not makes.is_empty()
		if few:
			var one := _pips("", uses, true); one.add_child(UIKit.arrow()); var two := _pips("", makes, false)
			for ch in two.get_children(): two.remove_child(ch); one.add_child(ch)
			two.queue_free(); side.add_child(one)
		else:
			if not uses.is_empty(): side.add_child(_pips("Uses", uses, true))
			if not makes.is_empty(): side.add_child(_pips("Makes", makes, false))
	side.add_child(UIKit.note(String(job.get("note", "Good work makes double from the same materials. Great work makes triple.")), "CaptionLight"))
	side.add_child(_rule()); side.add_child(_cap("Steps"))
	for i in game.steps.size():
		var now: bool = i == game.step
		var r := UIKit.hbox(4); var ic := UIKit.icon_rect("check" if i < game.step else "star"); ic.modulate.a = 1.0 if i <= game.step else 0.3; ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; r.add_child(ic)
		var l := UIKit.label(String(game.steps[i]), "LightStrong" if now else "Dim", true); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r.add_child(l)
		if now:                                                           # the step in hand stands on a lit row
			var row := PanelContainer.new(); row.add_theme_stylebox_override("panel", UIKit.soft(WorkGame.P("ui_slate", 1), UIKit.BRASS_LO, 3, 3, 1)); row.add_child(r); side.add_child(row)
		else:
			var pad := MarginContainer.new(); pad.add_theme_constant_override("margin_left", 3); pad.add_child(r); side.add_child(pad)
	if game.tool_note != "":                                              # what the machine now does for you
		var tr := UIKit.hbox(4); var ti := UIKit.icon_rect("hammer"); ti.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; tr.add_child(ti); tr.add_child(UIKit.note("" + game.tool_note, "CaptionLight")); side.add_child(tr)
	side.add_child(UIKit.spacer(0, 1)); side.add_child(UIKit.button("Leave", func(): hud.close_window(), "Ghost"))
	_fit_ticket()

func _pips(word: String, items: Dictionary, need: bool) -> HBoxContainer:
	## A short row of what goes in or comes out: a picture and a number for each, its name on the tooltip. Red where there is not enough.
	var row := UIKit.hbox(5)
	if word != "": row.add_child(UIKit.label(word, "Dim"))
	for k in items:
		var il := UIKit.icon_label(String(k), "%d" % int(items[k]), "LightBad" if need and (G.have(String(k)) if job.get("own", false) else G.count(String(k))) < int(items[k]) else "LightStrong"); il.tooltip_text = "%d %s" % [int(items[k]), String(DB.ITEMS[k][0]).to_lower()]; il.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(il)
	return row

func _fit_ticket() -> void:
	## The ticket is as tall as what is written on it, once the words have been laid out at its width.
	side.custom_minimum_size.x = 172; ticket.size = Vector2(186, 0)
	if not is_inside_tree(): return
	for i in 2:
		await get_tree().process_frame
		if not is_instance_valid(ticket): return
		ticket.size = Vector2(186, 0)

func _done(q: float) -> void:
	grade = grade_of(q); runs += 1
	if job.has("make"): made = String(job.make.call(grade))
	elif G.pay(job.uses):
		var n := int(GRADES[grade][2]); var out := {}
		for k in job.makes:
			out[k] = int(job.makes[k]) * n
			var kept: int = G.bag_add(String(k), int(out[k])) if DB.KEEP.has(String(k)) else 0      # potions you brew yourself go straight in your bag; what does not fit, and everything else, goes into stock
			if int(out[k]) - kept > 0: G.add(String(k), int(out[k]) - kept)
		made = G.cost_words(out)
	else: made = ""
	G.state.stats["handwork"] = int(G.state.stats.get("handwork", 0)) + 1
	if made != "" and DB.BENCH_PROF.has(String(job.game)): G.prof_gain(String(DB.BENCH_PROF[job.game]), int(DB.PROF_XP[grade]))      # the work teaches the hand that did it
	Sfx.play(["work_rough", "work_good", "work_great"][grade], 0.6); best_grade = maxi(best_grade, grade)
	next_t = NEXT_WAIT if not _next_job().is_empty() else -1.0; _side()

func _process(dt: float) -> void:
	if next_t < 0.0: return
	next_t -= dt
	if next_bar != null and is_instance_valid(next_bar): next_bar.value = 1.0 - clampf(next_t / NEXT_WAIT, 0.0, 1.0)
	if next_t < 0.0: _again()

func _result() -> void:
	## How it went: the grade large, what was made, each step's score on a bar, and the same work again one click away.
	side.add_child(_cap("Result"))
	side.add_child(UIKit.label(String(GRADES[grade][0]), "BigLight" if grade > 0 else "BigWarn"))
	side.add_child(UIKit.label("You made %s." % made if made != "" else "Nothing was made. You ran out of materials.", "Light" if made != "" else "LightBad", true))
	side.add_child(_rule())
	for s in game.scores:
		var pct := int(roundf(float(s[1]) * 100.0)); var row := UIKit.hbox(5)
		var nm := UIKit.label(String(s[0]), "Dim"); nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nm.clip_text = true; row.add_child(nm)
		var m := UIKit.meter(46, 6); m.value = float(s[1]); m.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		if pct < 82: m.add_theme_stylebox_override("fill", UIKit.soft(WorkGame.P("rarity_mythic", 2) if pct >= 50 else WorkGame.P("cloth_red", 3), Color(0, 0, 0, 0), 4, 0, 0))
		row.add_child(m); var pl := UIKit.label("%d%%" % pct, "LightGood" if pct >= 82 else ("LightWarn" if pct >= 50 else "LightBad")); pl.custom_minimum_size.x = 28; pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; row.add_child(pl); side.add_child(row)
	if grade < 2: side.add_child(UIKit.note("Great work needs a score of %d%% or more." % int(FINE * 100) if grade == 1 else "Good work needs a score of %d%% or more." % int(GOOD * 100), "CaptionLight"))
	side.add_child(UIKit.spacer(0, 1))
	if next_t >= 0.0:                                                     # more to do and the stock to do it: the next piece sets itself up
		side.add_child(UIKit.label("Next one coming up.", "Dim")); next_bar = UIKit.meter(172, 5); next_bar.value = 0.0; side.add_child(next_bar)
		side.add_child(UIKit.button("Stop here", func(): hud.close_window(), "Primary"))
	else:
		side.add_child(UIKit.note("You are out of materials for this." if not job.has("can") else "Nothing left to work on here.", "LightWarn"))
		side.add_child(UIKit.button("Done", func(): hud.close_window(), "Primary"))
	_fit_ticket()

func _next_job() -> Dictionary:
	## What the same work would be done on next: the next proofs for the press, the next sheets for the knife, the same recipe for the rest. {} when there is nothing.
	var fresh = Jobs.for_station(b) if not b.is_empty() and int(b.get("uid", -1)) >= 0 and DB.BUILDINGS.has(String(b.get("type", ""))) and String(job.game) in ["press", "cut", "restore"] else {}      # 0.88.0: and the next worn card
	if not fresh.is_empty() and not fresh.has("none") and Jobs.why_not(fresh) == "": return fresh
	return job if can() else {}

func _again() -> void:
	## The same work again, on whatever is next.
	next_t = -1.0; var nj := _next_job()
	if not nj.is_empty(): job = nj
	rebuild()
