class_name WorkWindow
extends Control
## A station worked by hand. It has the whole screen: the bench, the room behind it, and a job ticket pinned at the side
## that says what you are making, the steps, and afterwards how it went. It is not part of the station's menu.
##
## A job is {"title": the station, "game": which bench, "uses": {}, "makes": {}, "opts": {}, and optionally
##   "note": what good and fine work earn, "can": Callable -> bool (is there enough to work with), "make": Callable(grade) -> String (does it, and says what came of it),
##   "tiers": what rough, good and great work each give, when "makes" does not say it (see Jobs.tiers)}.
## 0.95.0: the work is continuous. A finished piece is banked at once, a tally of what it made rises off the bench, and the next piece
## follows straight on (the furnace still hot, the press still turning) until you stop it or the stock runs out. The ticket says
## plainly what each grade of work gives, lights the grade your work is on track for, and keeps count of what you have made.

const GRADES := [["Rough work", "Red", 1], ["Good work", "Gold", 2], ["Great work", "Green", 3]]
const SHORT := ["Rough", "Good", "Great"]
const SPAN := ["0-71%", "72-89%", "90-100%"]
const TONE := ["LightBad", "LightWarn", "LightGood"]
var hud
var b: Dictionary
var job: Dictionary
var game: WorkGame
var side: VBoxContainer
var ticket: PanelContainer
var grade := -1                 # how the last piece went (-1 before the first is done)
var made := ""                  # and what it made, in words
var runs := 0                   # pieces done at this sitting
var best_grade := -1            # the best work done at this sitting
var grades := []                # how each piece went, in order
var last_q := 0.0
var last_scores := []
var streak := 0                 # 1.7.1: great pieces in a row (a perfect one counts as two)
var bank := {}                  # the parts of extra things a streak has earned and not yet made whole: item -> amount
var perfect := false            # the last piece was as good as can be
var tally := {}                 # item -> how many made at this sitting
var said := []                  # what the pieces that make no stock made, in words, newest last
var next_t := -1.0              # counting down from a finished piece to the next one: the work goes on until it is stopped or the stock runs out
var out := false                # the stock ran out: the work has stopped by itself
var carry := {}                 # what one piece leaves the next (WorkGame.leave)
var fade_t := 0.0               # the shadow over the bench as one piece is cleared and the next set out
var floats := []                # what each piece made, rising off the bench: {items, word, k, t}
var layer: Control
var supply: SupplyBar            # 1.23.0: what is left in the station, along the foot of the bench
var cut := []                   # 1.24.0: the cards the last piece turned out, shown as pictures (it was a list of names, which ran off the screen)
var spare := []                 # what may be left off the ticket if it would not fit on the screen, first to go first
var fits := 0
const FOOT := 354.0             # the ticket ends above this, whatever is written on it
const NEXT_WAIT := 0.2          # 0.95.0: from a finished piece to the next (was 0.9, after a result to read; 2.6 before 0.48.0)
const FADE := 0.3               # how long the shadow takes to lift
const TURN := {"smelt": 0.1, "press": 0.15, "cut": 0.15, "crimp": 0.1}

func _init(h, building: Dictionary, j: Dictionary) -> void:
	hud = h; b = building; job = j; custom_minimum_size = Vector2(640, 360); size = Vector2(640, 360); mouse_filter = Control.MOUSE_FILTER_STOP
	var plate := Control.new(); plate.mouse_filter = Control.MOUSE_FILTER_IGNORE; plate.set_anchors_preset(Control.PRESET_FULL_RECT); plate.z_index = 1
	plate.draw.connect(func():                                        # the name of the work on the same brass-edged band every window has, and how it is being done on a tag
		plate.draw_style_box(UIKit.band_box(), Rect2(36, 4, 400, 26))
		plate.draw_string(DB.fonts["Jersey15-Regular"], Vector2(46, 24), String(job.title), HORIZONTAL_ALIGNMENT_LEFT, 280, 20, WorkGame.P("ui_paper", 4))      # 0.92.0: the palette's own paper
		var f: Font = DB.fonts["Jersey10-Regular"]; var tag := ("Model %d of %d" % [G.model_no(b), G.model_count(b)]) if b.has("type") and DB.BUILDINGS.has(String(b.type)) and String(DB.BUILDINGS[String(b.type)].kind) != "craft" else "By hand"; var tw: float = f.get_string_size(tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		plate.draw_style_box(UIKit.soft(WorkGame.P("ui_slate", 1), UIKit.BRASS_LO, 6, 0, 0), Rect2(428 - tw - 12, 9, tw + 12, 16)); plate.draw_string(f, Vector2(428 - tw - 6, 21), tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIKit.BRASS_HI))
	add_child(plate)
	layer = Control.new(); layer.mouse_filter = Control.MOUSE_FILTER_IGNORE; layer.set_anchors_preset(Control.PRESET_FULL_RECT); layer.z_index = 1; layer.draw.connect(_draw_floats); add_child(layer)
	ticket = PanelContainer.new(); ticket.theme_type_variation = "Dark"; ticket.position = Vector2(446, 34); ticket.custom_minimum_size = Vector2(186, 0); ticket.size = Vector2(186, 0); ticket.z_index = 2; add_child(ticket)
	var pad := MarginContainer.new(); ticket.add_child(pad)
	for sd in ["left", "right", "top", "bottom"]: pad.add_theme_constant_override("margin_" + sd, 1)
	side = UIKit.vbox(3); pad.add_child(side)
	rebuild(); supply = SupplyBar.new(self); add_child(supply)

static func grade_of(q: float) -> int: return 2 if q >= FINE else (1 if q >= GOOD else 0)
const FINE := 0.9                # fine work is every step done well; good work is most of them; anything less is rough
const GOOD := 0.72
static func bench(kind: String, st := {}) -> WorkGame:
	## The bench for a kind of work at a station. Every model of a station is a different machine, with work of its own.
	## The four stations of the line have five; the others three. A model whose bench is not built yet works like the one before it.
	var t: int = clampi(int(st.get("lvl", 1)), G.first_model(String(st.get("type", ""))) if kind == "cut" else 1, 5)      # 1.5.0: a card cutter is never the knife and rule
	var set: Array = []
	match kind:
		"sheet": set = [WorkSheet, WorkSheetRig, WorkSheetStamper, WorkSheetBeater, WorkSheetWire]
		"stir": set = [WorkStir, WorkStirMuller, WorkStirMill, WorkStirRoller, WorkStirTriple]
		"press": set = [WorkPress, WorkPressHand, WorkPressPlaten, WorkPressAuto, WorkPressRotary]
		"cut": set = [WorkCut, WorkCutShear, WorkCutLever, WorkCutIron, WorkCutDie] if String(st.get("type", "card_cutter")) == "card_cutter" else [WorkCut, WorkCutShear, WorkCutLever]
		"pour": set = [WorkPour, WorkPourPump, WorkPourTaps]
		"film": set = [WorkFilmBar, WorkFilmPress, WorkFilmRoll]      # 1.7.1: sleeves are welded, binders stitched and mats woven (they all used to be cut)
		"bind": set = [WorkBindHand, WorkBindWheel, WorkBindTreadle]
		"mat": set = [WorkMatHand, WorkMatPedal, WorkMatCards]
		"smelt": set = [WorkSmelt]
		"tan": set = [WorkTan]
		"weave": set = [WorkWeave]
		"forge": set = [WorkForge]
		"cook": set = [WorkCook]                                       # 0.88.0: the kitchen cooks: one bench, steadier heat on a better model
		"restore": set = [WorkRestore]                                  # 0.88.0
		_: set = [WorkCrimp, WorkCrimpBelt, WorkCrimpPocket]
	var g: WorkGame = set[mini(t, set.size()) - 1].new(); g.batch = G.batch(st) if not st.is_empty() else 1; g.tier = t
	return g

func can() -> bool:
	if job.has("can"): return bool(job.can.call())
	return Loads.can(b, job.uses)

func rebuild() -> void:
	## A fresh bench for the next piece of work. The piece before it, if there was one, fades out over it.
	if game != null and is_instance_valid(game):
		if game.over and runs > 0 and not game.runs_on: fade_t = FADE                         # the finished piece is cleared away under a moment's shadow, and the next is there as it lifts
		game.queue_free()
	game = bench(String(job.game), b); game.opts = job.get("opts", {}); game.tier = G.tier(b) if b.has("type") else clampi(int(b.get("lvl", 1)), 1, 5); game.ease = G.bench_ease(String(job.game)); game.last_piece = carry
	game.stepped.connect(_side); game.finished.connect(_done); add_child(game); move_child(game, 0)
	_side()

func _cap(text: String) -> Label:
	## A small brass heading on the dark ticket.
	var l := UIKit.label(text.to_upper(), "CaptionLight"); l.add_theme_color_override("font_color", UIKit.BRASS_HI); return l

func _rule() -> ColorRect:
	var r := ColorRect.new(); r.color = WorkGame.P("ui_slate", 2); r.custom_minimum_size = Vector2(0, 1); return r      # 0.92.0: a palette colour

func _lit(r: Control) -> PanelContainer:
	var row := PanelContainer.new(); row.add_theme_stylebox_override("panel", UIKit.soft(WorkGame.P("ui_slate", 1), UIKit.BRASS_LO, 3, 3, 1)); row.add_child(r); return row
func _plain(r: Control) -> MarginContainer:
	var pad := MarginContainer.new(); pad.add_theme_constant_override("margin_left", 3); pad.add_theme_constant_override("margin_right", 3); pad.add_child(r); return pad

func on_track() -> int:
	## The grade the piece in hand is heading for, from the steps marked so far: -1 before any is.
	if game == null or not is_instance_valid(game) or game.scores.is_empty(): return -1
	return grade_of(game.sum_up())

func _side() -> void:
	if side == null or not is_instance_valid(side): return
	UIKit.clear(side); spare = []
	if not out: _yields()                                                  # 1.24.0: once the work is over, only what came of it
	if not out and runs == 0:                                              # the steps, for the first piece; after that the tally takes their place, and the plate over the bench says the step
		side.add_child(_rule()); side.add_child(_cap("Steps"))
		for i in game.steps.size():
			var now: bool = i == game.step
			var r := UIKit.hbox(4); var ic := UIKit.icon_rect("check" if i < game.step else "star"); ic.modulate.a = 1.0 if i <= game.step else 0.3; ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; r.add_child(ic)
			var l := UIKit.label(String(game.steps[i]), "LightStrong" if now else "Dim", true); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r.add_child(l)
			side.add_child(_lit(r) if now else _plain(r))                 # the step in hand stands on a lit row
		if game.tool_note != "":                            # what the machine now does for you (said once, at the first piece)
			var tr := UIKit.hbox(4); var ti := UIKit.icon_rect("hammer"); ti.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; tr.add_child(ti); tr.add_child(UIKit.note("" + game.tool_note, "CaptionLight")); side.add_child(tr); spare.append(tr)
	if runs > 0: _so_far()
	side.add_child(UIKit.spacer(0, 1))
	if out:
		if game.runs_on and game.hint != "All done.": game.hint = "All done."; game.queue_redraw()      # 2.1.4: a machine that runs on went on saying what to do next with nothing left to do
		if not job.get("own", false): side.add_child(UIKit.note("You are out of materials." if not job.has("can") else "Nothing left to work on.", "LightWarn"))      # (a piece of gear is one job, and it is done)
		side.add_child(UIKit.button("Done", func(): hud.close_window(), "Primary"))
	else:
		var sb := UIKit.button("Stop here", stop, "Primary" if runs > 0 else "Ghost"); sb.tooltip_text = "You keep working, one piece after another, until you stop or run out of materials. If you stop halfway through a piece, it uses nothing."; side.add_child(sb)
	_fit_ticket()

func _yields() -> void:
	## What goes in, and what each grade of work gives back, the grade your work is on track for lit up.
	## 1.24.0: a line for each grade, never more: what a longer one had to say is on its tooltip ("more").
	var uses: Dictionary = (job.uses as Dictionary).duplicate()
	if int(job.get("gold", 0)) > 0: uses["gold"] = int(job.gold)
	side.add_child(_cap("This job" if uses.is_empty() else "This job uses"))
	if not uses.is_empty(): side.add_child(_pips("", uses, true))
	var ts := Jobs.tiers(job)
	if ts.is_empty():
		side.add_child(UIKit.note(String(job.get("note", "Good work makes twice as much from the same materials. Great work makes three times as much.")), "CaptionLight")); return
	side.add_child(UIKit.label(String(job.get("gives", "What you get")), "Dim"))
	var lit := on_track()
	for k in 3:
		var r := UIKit.hbox(3)
		var gl := UIKit.label(SHORT[k], TONE[k]); gl.custom_minimum_size.x = 30; r.add_child(gl)
		var sl := UIKit.label(SPAN[k], "Dim"); sl.custom_minimum_size.x = 38; r.add_child(sl)
		var t: Dictionary = ts[k]; var right := UIKit.hbox(2); right.size_flags_horizontal = Control.SIZE_EXPAND_FILL; right.alignment = BoxContainer.ALIGNMENT_END; r.add_child(right)
		for it in (t.get("items", {}) as Dictionary): var il := UIKit.icon_label(String(it), "%d" % int(t.items[it]), "LightStrong"); il.tooltip_text = "%d %s" % [int(t.items[it]), Jobs.plural(String(DB.ITEMS[it][0]).to_lower(), int(t.items[it]))]; il.mouse_filter = Control.MOUSE_FILTER_STOP; right.add_child(il)
		if String(t.get("s", "")) != "":
			var tl := UIKit.label(String(t.s), "Light" if (t.get("items", {}) as Dictionary).is_empty() else "Dim"); tl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; tl.tooltip_text = String(t.get("more", "")); tl.mouse_filter = Control.MOUSE_FILTER_STOP if t.has("more") else Control.MOUSE_FILTER_IGNORE
			right.add_child(tl)
		side.add_child(_lit(r) if k == lit else _plain(r))

func _so_far() -> void:
	## What this sitting has made so far, how each piece went, and the last one's score.
	if not out: side.add_child(_rule())
	side.add_child(_cap("Made so far" if not out else "Result"))
	var row := UIKit.hbox(6)
	if not tally.is_empty():
		for k in tally: var il := UIKit.icon_label(String(k), "%d" % int(tally[k]), "LightStrong"); il.tooltip_text = "%d %s" % [int(tally[k]), Jobs.plural(String(DB.ITEMS[k][0]).to_lower(), int(tally[k]))]; il.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(il)
	if not tally.is_empty(): side.add_child(row)      # 1.0.0: no "N pieces" beside it: the counts on the left already say how much was made
	if tally.is_empty() and not said.is_empty():
		var full := String(said[-1]).left(1).to_upper() + String(said[-1]).substr(1) + "."; var ml := UIKit.label(full, "Light", true); ml.max_lines_visible = 3; side.add_child(ml)
	if not cut.is_empty():
		var sheet := Control.new(); sheet.custom_minimum_size = Vector2(172, ceili(mini(cut.size(), 12) / 6.0) * 28.0); sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE; side.add_child(sheet)
		for ci in mini(cut.size(), 12): Desk.card_bit(sheet, Vector2((ci % 6) * 29, (ci / 6) * 28), cut[ci], "%s %s, worth %s gold" % [String(DB.QUALITY[clampi(int(cut[ci].get("q", 3)), 1, 5)]), G.inst_name(cut[ci]), Coin.s(G.worth(cut[ci]))])
	var pips := HBoxContainer.new(); pips.add_theme_constant_override("separation", 2)
	for gi in grades.slice(maxi(0, grades.size() - 18)):
		var d := ColorRect.new(); d.custom_minimum_size = Vector2(7, 5); d.color = [WorkGame.P("cloth_red", 3), WorkGame.P("brass", 4), WorkGame.P("leaf", 4)][int(gi)]; d.tooltip_text = String(GRADES[int(gi)][0]); d.mouse_filter = Control.MOUSE_FILTER_STOP; pips.add_child(d)
	side.add_child(pips)
	var lr := UIKit.hbox(5); var la := UIKit.label("Last piece", "Dim"); lr.add_child(la)
	var gw := UIKit.label(String(GRADES[grade][0]), TONE[grade]); gw.size_flags_horizontal = Control.SIZE_EXPAND_FILL; lr.add_child(gw)
	var pct := int(roundf(last_q * 100.0)); lr.add_child(UIKit.label("%d%%" % pct, TONE[grade])); side.add_child(lr)
	var m := UIKit.meter(172, 5); m.value = last_q; m.tooltip_text = "\n".join(last_scores.map(func(sc): return "%s: %d%%" % [String(sc[0]), int(roundf(float(sc[1]) * 100.0))])); m.mouse_filter = Control.MOUSE_FILTER_STOP; side.add_child(m)
	if has_streak():                                                    # 1.7.1: great work in a row, what it pays now and what it will pay next
		var sr := UIKit.hbox(4); var ic := UIKit.icon_rect("star"); ic.modulate.a = 1.0 if streak >= int(DB.STREAK[0][0]) else 0.35; sr.add_child(ic)
		var sw := UIKit.label("%d great in a row" % streak if streak > 0 else "Great work in a row", "LightStrong" if share(streak) > 0.0 else "Dim"); sw.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sr.add_child(sw)
		var to := ""
		for rung in DB.STREAK:
			if to == "" and streak < int(rung[0]): to = "%d: +%d%%" % [int(rung[0]), int(round(float(rung[1]) * 100.0))]
		sr.add_child(UIKit.label("+%d%%" % int(round(share(streak) * 100.0)) if share(streak) > 0.0 else to, "LightGood" if share(streak) > 0.0 else "Dim"))
		sr.tooltip_text = "Great pieces in a row give a bonus: 10% at 3, 20% at 6 and 30% at 10. A perfect piece (98% or better) counts as two and gives you twice as much experience."; sr.mouse_filter = Control.MOUSE_FILTER_STOP; side.add_child(sr)
	if out and grade < 2: side.add_child(UIKit.note("Great work needs %d%%." % int(FINE * 100) if grade == 1 else "Good work needs %d%%." % int(GOOD * 100), "CaptionLight"))

func _pips(word: String, items: Dictionary, need: bool) -> HFlowContainer:
	## A short row of what goes in or comes out: a picture and a number for each, its name on the tooltip. Red where there is not enough.
	var row := HFlowContainer.new(); row.add_theme_constant_override("h_separation", 6); row.add_theme_constant_override("v_separation", 0); row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if word != "": row.add_child(UIKit.label(word, "Dim"))
	for k in items:
		if String(k) == "gold": var gl := UIKit.icon_label("gold", Coin.s(int(items[k])), "LightBad" if need and G.funds() < int(items[k]) else "LightStrong"); gl.tooltip_text = "%s gold" % Coin.s(int(items[k])); gl.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(gl); continue
		var il := UIKit.icon_label(String(k), "%d" % int(items[k]), "LightBad" if need and (G.have(String(k)) if job.get("own", false) else G.count(String(k)) + Loads.n(b, String(k))) < int(items[k]) else "LightStrong"); il.tooltip_text = "%d %s" % [int(items[k]), String(DB.ITEMS[k][0]).to_lower()]; il.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(il)
	return row

func _fit_ticket() -> void:
	## The ticket is as tall as what is written on it, once the words have been laid out at its width.
	## 1.24.0: and never so tall that it leaves the screen (the button at its foot went with it): what matters least is left off.
	side.custom_minimum_size.x = 172; ticket.size = Vector2(186, 0); fits += 1; var me := fits
	if not is_inside_tree(): return
	for i in 3 + spare.size():
		await get_tree().process_frame
		if not is_instance_valid(ticket) or me != fits: return
		if i >= 2 and not spare.is_empty() and ticket.position.y + ticket.get_combined_minimum_size().y > FOOT:
			var s = spare.pop_front()
			if is_instance_valid(s): s.visible = false
		ticket.size = Vector2(186, 0)

func _done(q: float) -> void:
	## A piece is finished: what it made is banked at once and rises off the bench, and the next piece follows straight on.
	grade = grade_of(q); runs += 1; last_q = q; last_scores = game.scores.duplicate(); grades.append(grade)
	var got := {}
	if job.has("make"):
		var before := {}
		for k in job.makes: before[k] = G.count(String(k))
		made = String(job.make.call(grade))
		for k in job.makes: var dn: int = G.count(String(k)) - int(before[k]); if dn > 0: got[k] = dn
		if made != "": said.append(made); cut = (job.get("cards", []) as Array).duplicate()
	elif Loads.pay(b, job.uses):
		var n := int(GRADES[grade][2])
		for k in job.makes:
			got[k] = int(job.makes[k]) * n
			var kept: int = G.bag_add(String(k), int(got[k])) if DB.KEEP.has(String(k)) else 0      # potions you brew yourself go straight in your bag; what does not fit, and everything else, goes into stock
			if int(got[k]) - kept > 0: G.add(String(k), int(got[k]) - kept)
		made = Jobs.words(got)
	else: made = ""
	perfect = q >= DB.PERFECT
	if q >= FINE: G.teach(float(DB.LEARN.perfect if perfect else DB.LEARN.fine))      # 1.8.0
	var pays := _streak_on(q) if made != "" else 0.0
	if pays > 0.0:                                                     # 1.7.1: great work in a row gives a share of the work on top; what does not come to a whole thing yet is kept toward the next
		if job.has("boost"): job.boost.call(pays)
		var of: Dictionary = got.duplicate() if job.get("makes", {}).size() > 0 else job.get("extra_of", {})
		for k in of:
			bank[k] = float(bank.get(k, 0.0)) + float(of[k]) * pays; var ex := int(float(bank[k]) + 0.001)
			if ex <= 0: continue
			bank[k] = float(bank[k]) - ex; got[k] = int(got.get(k, 0)) + ex; var kp: int = G.bag_add(String(k), ex) if DB.KEEP.has(String(k)) and not job.has("make") else 0
			if ex - kp > 0: G.add(String(k), ex - kp)
	for k in got: tally[k] = int(tally.get(k, 0)) + int(got[k])
	G.state.stats["handwork"] = int(G.state.stats.get("handwork", 0)) + 1
	if made != "" and DB.BENCH_PROF.has(String(job.game)): G.prof_gain(String(DB.BENCH_PROF[job.game]), int(DB.PROF_XP[grade]) * (2 if perfect else 1))      # the work teaches the hand that did it
	Sfx.play(["work_rough", "work_good", "work_great"][grade], 0.6); best_grade = maxi(best_grade, grade)
	if perfect: Sfx.play("glint", 0.6)
	game.leave(carry); if supply != null: supply.sync()
	if _next_job().is_empty(): out = true; next_t = -1.0
	else: next_t = 0.02 if game.runs_on else float(TURN.get(String(job.game), NEXT_WAIT))
	if made != "": floats.append({"items": got, "word": ("Perfect!" if perfect else String(GRADES[grade][0])) + ("  x%d" % streak if streak >= 3 and has_streak() else ""), "k": 3 if perfect else grade, "t": 0.0, "spark": perfect, "at": Vector2(WorkGame.W / 2.0, 92) if out else game.float_at})      # off to the side while there is more to do, in the middle for the last
	_side()

func has_streak() -> bool: return not (job.get("makes", {}) as Dictionary).is_empty() or job.has("extra_of") or job.has("boost")      # work that turns out one thing of its own (a sword, a meal plan) has nothing to give a share of
static func share(n: int) -> float:
	var s := 0.0
	for row in DB.STREAK:
		if n >= int(row[0]): s = float(row[1])
	return s
func _streak_on(q: float) -> float:
	## Counts this piece into the streak. Gives back the share of the work it earns on top.
	if not has_streak(): return 0.0
	streak = streak + (2 if q >= DB.PERFECT else 1) if q >= FINE else 0
	return share(streak)

func stop() -> void:
	## Stopped by hand: what was made is said once on the way out.
	if runs > 0 and not tally.is_empty(): G.toast.emit("Made %s." % Jobs.words(tally), "hammer")
	elif runs > 0: G.toast.emit("%d piece%s done." % [runs, "" if runs == 1 else "s"], "hammer")
	hud.close_window()

func _process(dt: float) -> void:
	for f in floats.duplicate():
		f.t += dt
		if float(f.t) > 1.6: floats.erase(f)
	if fade_t > 0.0: fade_t -= dt
	if not floats.is_empty() or fade_t > -0.1: layer.queue_redraw()
	elif layer.get_meta("drawn", false): layer.set_meta("drawn", false); layer.queue_redraw()
	if next_t < 0.0: return
	next_t -= dt
	if next_t < 0.0: _again()

func _draw_floats() -> void:
	## What a piece made, on a small dark plate that rises off the middle of the bench and fades: the things made, and how well.
	if fade_t > 0.0: layer.draw_rect(Rect2(0, 0, 640, 360), Color(WorkGame.P("ink", 0), 0.5 * clampf(fade_t / FADE, 0.0, 1.0)))
	if floats.is_empty(): return
	layer.set_meta("drawn", true)
	var f: Font = DB.fonts["Jersey10-Regular"]
	for i in floats.size():
		var fl: Dictionary = floats[i]; var t := float(fl.t)
		var a := clampf(t / 0.12, 0.0, 1.0) * clampf((1.6 - t) / 0.4, 0.0, 1.0)
		var items: Dictionary = fl.items
		var w := 8.0
		for k in items: w += 18.0 + f.get_string_size("+%d" % int(items[k]), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 4.0
		var ww := f.get_string_size(String(fl.word), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 12.0
		w = maxf(w, ww)
		var c := Vector2(WorkGame.O.x + fl.at.x, WorkGame.O.y + fl.at.y - ease_out(t) * 34.0 - (floats.size() - 1 - i) * 4.0)
		var h := 34.0 if not items.is_empty() else 18.0
		var r := Rect2(roundf(c.x - w / 2.0), roundf(c.y - h / 2.0), roundf(w), h)
		layer.draw_rect(r, Color(WorkGame.P("ink", 0), a)); layer.draw_rect(r.grow(-1), Color(WorkGame.P("brass", 2), a)); layer.draw_rect(r.grow(-2), Color(WorkGame.P("ink", 1), 0.95 * a))
		var x := r.position.x + 6.0
		if not items.is_empty():
			for k in items:
				var tex: Texture2D = DB.icon(String(k))
				if tex != null: layer.draw_texture(tex, Vector2(x, r.position.y + 2), Color(1, 1, 1, a))
				x += 18.0; var s := "+%d" % int(items[k]); layer.draw_string(f, Vector2(x, r.position.y + 15), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(WorkGame.P("ui_paper", 4), a)); x += f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 4.0
		var wc: Color = [Color("fc8a7c"), Color("f0c187"), Color("93ea9b"), WorkGame.P("gold", 5)][int(fl.k)]
		if fl.get("spark", false):                                     # a perfect piece: gold sparks thrown off the plate
			for si in 14:
				var ang := si * TAU / 14.0 + float(si % 3) * 0.2; var far := (26.0 + float(si % 4) * 9.0) * ease_out(t * 1.4); var sp := r.get_center() + Vector2(cos(ang) * (far + r.size.x * 0.4), sin(ang) * far * 0.7)
				var sz := 2.0 if si % 2 == 0 else 1.0; var sc := Color(WorkGame.P("gold", 5 if si % 2 == 0 else 4), a * clampf(1.3 - t, 0.0, 1.0)); layer.draw_rect(Rect2(roundf(sp.x) - sz, roundf(sp.y), sz * 2.0 + 1.0, 1), sc); layer.draw_rect(Rect2(roundf(sp.x), roundf(sp.y) - sz, 1, sz * 2.0 + 1.0), sc)
		layer.draw_string(f, Vector2(r.position.x, r.end.y - 4), String(fl.word), HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 16, Color(wc, a))
static func ease_out(t: float) -> float: return 1.0 - pow(1.0 - clampf(t / 1.2, 0.0, 1.0), 3.0)

func _next_job() -> Dictionary:
	## What the same work would be done on next: the next proofs for the press, the next sheets for the knife, the same recipe for the rest. {} when there is nothing.
	var fresh = Jobs.for_station(b) if not b.is_empty() and int(b.get("uid", -1)) >= 0 and DB.BUILDINGS.has(String(b.get("type", ""))) and String(job.game) in ["press", "cut", "restore", "crimp"] else {}      # 0.88.0: and the next worn card
	if not fresh.is_empty() and not fresh.has("none") and Jobs.why_not(fresh, b) == "": return fresh
	if job.has("again"):                                                # 1.7.1: written out afresh for what stock is left, so the last few batches are not left behind
		var more: Dictionary = job.again.call()
		return more if Jobs.why_not(more, b) == "" else {}
	return job if can() else {}

func _again() -> void:
	## The next piece, on whatever is next.
	next_t = -1.0; var nj := _next_job()
	if nj.is_empty(): out = true; _side(); return
	job = nj; rebuild()
