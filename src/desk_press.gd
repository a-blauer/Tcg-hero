class_name DeskPress
## 1.18.0: the pages of the Card Press. Choose cards: the cards you know, what each sells for and how fast, and how many you have; what you pick goes into the queue.
## Print: the cards in the queue hang on the drying line, the next sheet lies on the bed of the press with a place for every card it holds, and the paper and
## inks stand on the shelf with what the sheet takes of each. Queue: every card that waits, on the wall. Staff: who works the press, what they choose to print themselves, and what good work is worth. Upgrade (1.21.0: it was at the foot of the
## Staff page, where nobody looked for it): your press beside the next model, what gets better, what it takes, and its fittings.
const LINE_H := 60.0             # from one drying line to the next

static func page(win) -> void:
	if String(win.press_tab) == "": win.press_tab = "Reprint" if G.line_at(0).is_empty() else "Make cards"
	var tab := String(win.press_tab); var st: Control
	if tab == "Make cards" or tab == "Proofs": st = Desk.page(win, "press" if tab == "Make cards" else "proofs")
	else: st = Desk.bare(win); DeskBack.worktop(st, "top_walnut")
	_tabs(win, st)
	match tab:
		"Reprint": _reprint(win, st)
		"Proofs": _proofs(win, st)
		"Staff and equipment": _staff(win, st)
		"Upgrade": _upgrade(win, st)
		_: _print(win, st)

static func _tabs(win, st: Control) -> void:
	var row := UIKit.hbox(3); Desk.put(st, row, Vector2(8, 4), Vector2(593, 20)); var b: Dictionary = win.b
	for tp in BuildingWindow.PRESS_TABS:
		var tk: String = tp[0]; var bt := UIKit.button("Queue %d" % G.line_at(0).size() if tk == "Proofs" else String(tp[1]), func(): win.press_tab = tk; win.rebuild(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(tk == win.press_tab); row.add_child(bt)
		if tk == "Upgrade" and G.next_model(b) != "" and G.model_why(b) == "": Desk.paint(bt, Vector2(Desk.key_wide("Upgrade", "Pill") - 5.0, -1), Vector2(7, 7), func(ci): ci.draw_rect(Rect2(0, 0, 7, 7), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 5, 5), Color("8ee08a")))      # it can be built now
		bt.tooltip_text = {"Upgrade": "A better press: better cards, faster staff, more on every sheet.", "Make cards": "Print the cards in the queue.", "Reprint": "Pick from the cards you know, and see what each sells for.", "Proofs": "Every card waiting to be printed.", "Staff and equipment": "Who works the press, and its equipment."}[tk]
	var who: Variant = G.worker_of(b); var crew_n: int = G.line_hands().size()      # 0.88.0: whoever on Card Production is at the press now
	row.add_child(UIKit.spacer()); var lb := UIKit.button("Logo", func(): var hh = win.hud; hh.close_window(false); hh.open(LogoWindow.new(hh, b)), "Small"); lb.tooltip_text = "Change the logo printed on the back of every card."; row.add_child(lb)
	var s: Array = win._state(); var short: String = "Switched off" if not b.get("on", true) else ("No staff" if crew_n == 0 else ("Not paid today" if not G.line_hands().any(func(h): return Crew.paid(h)) else Crew.off_words(true) if not G.work_hours() else "Staff elsewhere" if who == null else ("%s is hungry" % String(who.name) if not G.fed(who) else "%s is %s" % [String(who.name), "printing"])))
	var wc := UIKit.chip(short, {"good": "Good", "warn": "Warn", "bad": "Bad", "off": ""}.get(String(s[1]), ""))      # how the press stands, in two or three words; the whole of it when you point at it
	wc.tooltip_text = String(s[0]) + ("\nNobody is on Card Production. Print by hand, or give someone the job on the Staff page." if crew_n == 0 else ""); wc.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(wc)

# ------------------------------------------------------------------ the drying line
static func drying(into: Control, es: Array, cols: int, rows: int, pitch: float, at: Vector2, sz: Vector2, make: Callable) -> ScrollContainer:
	## Cards hung up to dry: `cols` to a line, at least `rows` lines, every one with its pegs. make(entry, index) gives the card to hang.
	var n := maxi(rows, ceili(float(es.size()) / cols)); var c := Control.new(); c.custom_minimum_size = Vector2(sz.x - (8.0 if n > rows else 0.0), n * LINE_H); c.mouse_filter = Control.MOUSE_FILTER_PASS
	var pad := roundf((c.custom_minimum_size.x - (cols * pitch - (pitch - 40.0))) / 2.0)
	c.draw.connect(func():
		for r in n: var y := r * LINE_H + 5.0; c.draw_rect(Rect2(0, y + 1, c.size.x, 1), Color(0, 0, 0, 0.35)); c.draw_rect(Rect2(0, y, c.size.x, 1), Color("bcac97")))
	for i in maxi(es.size(), n * cols):
		var p := Vector2(pad + (i % cols) * pitch, floorf(i / float(cols)) * LINE_H + 7.0)
		if i < es.size(): var th: Control = make.call(es[i], i); Desk.put(c, th, p, Vector2(40, 52))
		Desk.pic(c, Desk.tex("peg"), p + Vector2(17, -7), Color.WHITE if i < es.size() else Color(0.72, 0.68, 0.7))
	return Desk.scroll(into, c, at, sz)
static func _proof(win, e: Dictionary, i: int) -> CardThumb:
	## A card on the line of the Print page: a click has it printed first, or puts it back.
	var th := CardThumb.new().setup(e.c, "card", "1" if e.get("first", false) else ""); var need := G.ink_cost(e.c, win.b)
	if not G.can_pay(need): th.modulate = Color(1, 1, 1, 0.5)
	th.tooltip_text = "%d. %s\nTo print: %s\n%s" % [i + 1, th.tooltip_text, G.cost_words(need), "Prints first. Click to put it back in line." if e.get("first", false) else "Click to print it first."]
	th.pressed.connect(func(): G.proof_first(e); Sfx.play("ui_click"); win.dirty = true); return th

# ------------------------------------------------------------------ print
static func _print(win, st: Control) -> void:
	var b: Dictionary = win.b; var es: Array = G.proofs(); var cap: int = DB.RUN * G.batch(b); var job = Jobs.print_run(b); var run: Array = (job.opts.cards as Array) if not es.is_empty() else []; var can: bool = not G.next_proof(b).is_empty()
	Desk.words(st, "In the queue: %d" % es.size(), Vector2(14, 29), 200, "LightStrong", 15); Desk.key(st, "See all", func(): win.press_tab = "Proofs"; win.rebuild(), Vector2(309, 29), Vector2(56, 17), "Small", "" if not es.is_empty() else "Nothing is waiting.", "See the whole queue.")
	drying(st, es, 8, 2, 44.0, Vector2(10, 50), Vector2(354, 122), func(e, i): return _proof(win, e, i))
	if es.is_empty(): var s := Desk.sheet(st, "note", Vector2(52, 74), Vector2(270, 70), "red"); Desk.words(s, "The queue is empty", Vector2(12, 7), 246, "Title", 17, HORIZONTAL_ALIGNMENT_CENTER); Desk.key(s, "Choose cards", func(): win.press_tab = "Reprint"; win.rebuild(), Vector2(80, 35), Vector2(110, 22), "GoldButton", "", "Pick what to print from the cards you know.")
	# the shelf: paper and inks, and what the next sheet takes
	var uses: Dictionary = job.uses if not run.is_empty() else {}
	if uses.is_empty() and not run.is_empty(): uses = G.ink_cost(run[0], b)      # nothing in the run can be paid for: show what the first one wants
	var x := 14.0
	for id in ["paper"] + Array(DB.INKS):
		var n := G.count(id); var want: int = int(uses.get(id, 0)); var short: bool = n < want or n == 0; var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_STOP; Desk.put(st, c, Vector2(x, 190), Vector2(68, 38)); x += 70.0
		c.tooltip_text = "Paper: %s. A card takes one when it joins the queue." % DB.n(n, "sheet") if id == "paper" else "%s: %d.%s" % [String(DB.ITEMS[id][0]), n, " The next sheet takes %d." % want if want > 0 else ""]
		if id == "paper": Desk.paint(c, Vector2(0, 8), Vector2(30, 30), func(ci): _pile(ci, n))
		else: Desk.paint(c, Vector2(2, 5), Vector2(26, 33), func(ci): var h := roundf(20.0 * minf(1.0, sqrt(float(n) / G.item_cap()))); var col: Color = DB.INK_COL[id]; ci.draw_rect(Rect2(3, 10, 20, 20), Color("5d6a78")); ci.draw_rect(Rect2(3, 30 - h, 20, h), col); ci.draw_rect(Rect2(3, 30 - h, 20, minf(1.0, h)), col.lightened(0.35)); ci.draw_texture(Desk.tex("jar_small"), Vector2.ZERO))
		Desk.words(c, str(n), Vector2(31, 6), 38, "LightBad" if short else "LightStrong", 16)
		Desk.words(c, "takes %d" % want if want > 0 else ("sheets" if id == "paper" else String(DB.INK_WORD[id])), Vector2(31, 22), 38, "CaptionLight", 12)
	# how the staff are getting on, and what they may use
	var pl := Desk.words(st, "", Vector2(12, 243), 180, "Light", 13); var bar := UIKit.meter(100, 7); Desk.put(st, bar, Vector2(196, 249), Vector2(100, 7)); bar.tooltip_text = "How far your staff are with the next card."
	win.live.append(func(): var pr := clampf(float(b.get("prog", 0.0)), 0.0, 1.0); bar.value = pr; var wk = G.worker_of(b); pl.text = ("Staff: printing %d%%" % int(pr * 100.0)) if wk != null else ("No staff: print by hand" if G.line_hands().is_empty() else "Staff at another machine"))
	var top := G.line_top(); var sl := Desk.words(st, ("With an empty queue, staff pick what sells, up to %s." % String(DB.ESSENCE[top])) if top > 0 else "Staff only print what is in the queue.", Vector2(12, 258), 290, "CaptionLight", 13); sl.mouse_filter = Control.MOUSE_FILTER_STOP
	sl.tooltip_text = "They print what will sell, up to %d of each card, and stop when you have enough." % G.STAFF_KEEP
	Desk.key(st, "Change", func(): win.press_tab = "Staff and equipment"; win.rebuild(), Vector2(309, 250), Vector2(56, 19), "Small", "", "Choose the rarest card staff can print on their own.")
	# the bed of the press
	Desk.words(st, "Next sheet", Vector2(384, 29), 90, "LightStrong", 15); var lack: Array = G.short_ink(b) if not can and not es.is_empty() else []
	if not lack.is_empty(): Desk.key(st, "Needs more %s ink" % String(lack[0]) if lack.size() == 1 else "Needs more ink", func(): InkCard.show_again(); win.hud.close_window(), Vector2(468, 28), Vector2(128, 19), "Small", "", "Click to see how to get more.").name = "InkHelp"
	for k in 9:
		var p := Vector2(389 + (k % 3) * 45, 52 + floorf(k / 3.0) * 58.0)
		if k < run.size():
			var e: Dictionary = {}
			for w in es: if is_same(w.c, run[k]): e = w
			var th := _proof(win, e, es.find(e)); Desk.put(st, th, p, Vector2(40, 52))
		elif k < cap: var h := CardThumb.new().setup({}, "empty"); h.disabled = true; h.tooltip_text = "The sheet has room for another card."; Desk.put(st, h, p, Vector2(40, 52))
		else: Desk.paint(st, p, Vector2(40, 52), _barred, _bigger(int(k / 3.0)))
	var tx := 532.0; Desk.text(st, "holds up to %d cards" % cap, Vector2(tx, 50), 66, "Dim", 13, 2).tooltip_text = "Staff print one card at a time, in the same order."; Desk.rule(st, Vector2(tx, 84), 64, Color(1, 1, 1, 0.2)); var t := G.tier(b)
	Desk.words(st, "Staff print", Vector2(tx, 90), 66, "Dim", 13); Desk.words(st, String(DB.QUALITY[t]), Vector2(tx, 104), 66, "LightStrong", 15); Desk.words(st, "Best by hand", Vector2(tx, 128), 68, "Dim", 13); Desk.words(st, String(DB.QUALITY[mini(5, t + 1)]), Vector2(tx, 142), 66, "LightStrong", 15)
	Desk.rule(st, Vector2(tx, 166), 64, Color(1, 1, 1, 0.2)); Desk.words(st, "To be cut", Vector2(tx, 172), 66, "Dim", 13).tooltip_text = "Printed sheets waiting at the Card Cutter."; Desk.words(st, str(G.line_at(1).size()), Vector2(tx, 186), 66, "LightStrong", 15)
	Desk.key(st, "Print this sheet by hand", func(): win._open_job(win.print_job()), Vector2(377, 240), Vector2(227, 30), "Primary", "" if can else (G.short_words(b) if not es.is_empty() else "Choose cards to print first."), "Print up to %d cards yourself, up to one grade better than staff make them." % cap)
static func _pile(ci: CanvasItem, n: int) -> void:
	## A few sheets, or a pile.
	var k := clampi(ceili(sqrt(float(n)) * 0.7), 0, 13)
	for i in k: var dx := float([0, 1, 0, 1, 2][i % 5]); ci.draw_rect(Rect2(1 + dx, 26 - i * 2, 26, 3), UIKit.NIGHT); ci.draw_rect(Rect2(2 + dx, 26 - i * 2, 24, 2), Color("f3e8cc") if i % 2 else Color("d1c5ad"))
	if k > 0: ci.draw_rect(Rect2(1, 26 - k * 2, 27, 3), UIKit.NIGHT); ci.draw_rect(Rect2(2, 26 - k * 2, 25, 2), Color("fbf1df"))
static func _barred(ci: CanvasItem) -> void:
	## A place on the sheet this press cannot print yet.
	ci.draw_rect(Rect2(0, 0, 40, 52), Color("d1c5ad"), false, 1.0)
	for q in range(-52, 40, 8): var a := Vector2(maxf(q, 0.0), maxf(-q, 0.0)); var l := minf(40.0 - a.x, 52.0 - a.y); ci.draw_line(a + Vector2(0.5, 0.5), a + Vector2(l - 0.5, l - 0.5), Color("d1c5ad"), 1.0)
static func _bigger(row: int) -> String:
	var a: Array = DB.MODEL_BATCH.card_press
	for t in a.size(): if int(a[t]) > row: return "The %s prints %d cards at a time." % [String(DB.MODELS.card_press[t]), DB.RUN * int(a[t])]
	return ""

# ------------------------------------------------------------------ every proof
static func _proofs(win, st: Control) -> void:
	var b: Dictionary = win.b; var es: Array = G.proofs(); var worth := 0; var sel = null
	for e in es: worth += G.card_value(e.c); sel = e if int(e.c.uid) == int(win.proof_sel) else sel
	if sel == null and not es.is_empty(): sel = es[0]; win.proof_sel = int(es[0].c.uid)
	Desk.words(st, "Waiting to be printed: %d" % es.size(), Vector2(14, 29), 240, "LightStrong", 15); Desk.words(st, "worth about %s gold" % Coin.s(worth) if not es.is_empty() else "", Vector2(260, 30), 178, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	var sc := drying(st, es, 9, 3, 47.0, Vector2(10, 50), Vector2(430, 194), func(e, i):
		var th := CardThumb.new().setup(e.c, "card", "1" if e.get("first", false) else ""); th.selected = is_same(e, sel); th.tooltip_text = "%d. %s" % [i + 1, th.tooltip_text]
		if not G.can_pay(G.ink_cost(e.c, b)): th.modulate = Color(1, 1, 1, 0.55); th.tooltip_text += "\nNot enough ink to print it."
		th.pressed.connect(func(): win.proof_sel = int(e.c.uid); Sfx.play("ui_click", 0.5); win.rebuild()); return th)
	if sel == null:
		var s := Desk.sheet(st, "note", Vector2(94, 112), Vector2(262, 68), "red"); Desk.words(s, "The queue is empty", Vector2(12, 7), 238, "Title", 17, HORIZONTAL_ALIGNMENT_CENTER); Desk.text(s, "Cards you choose to print wait here for their turn.", Vector2(12, 29), 238, "", 13, 2, HORIZONTAL_ALIGNMENT_CENTER)
		Desk.words(st, "Cards print in this order, from the top left.", Vector2(14, 252), 420, "CaptionLight", 13); var gh := CardView.new(); gh.face_down = true; gh.modulate = Color(1, 1, 1, 0.22); Desk.put(st, gh, Vector2(461, 28)); Desk.text(st, "Pick cards on the Choose cards page.", Vector2(476, 104), 106, "Light", 14, 5, HORIZONTAL_ALIGNMENT_CENTER); return
	win.keep_scroll(sc, floorf(es.find(sel) / 9.0) * LINE_H - 60.0, "proofs"); var at := es.find(sel) + 1; var first: bool = sel.get("first", false); var need := G.ink_cost(sel.c, b)
	Desk.words(st, "Number %d in line. To print it: %s." % [at, G.cost_words(need).to_lower()], Vector2(14, 252), 424, "Light" if G.can_pay(need) else "Dim", 13)
	var cv := CardView.new(); Desk.put(st, cv, Vector2(461, 28)); cv.show_card(sel.c); Desk.words(st, "%s gold" % Coin.s(G.card_value(sel.c)), Vector2(457, 255), 60, "LightStrong", 14)
	Desk.key(st, "Later" if first else "First", func(): G.proof_first(sel); win.rebuild(), Vector2(514, 255), Vector2(42, 20), "Small" if first else "GoldButton", "", "Number %d of %d. %s" % [at, es.size(), "Return it to its place in line." if first else "Print it on the next sheet."])
	Desk.key(st, "Remove", func(): if G.unqueue(sel): Sfx.play("paper", 0.6); win.proof_sel = 0; win.rebuild(), Vector2(559, 255), Vector2(45, 20), "Small", "", "Take it out of the queue. You get the paper back.")

# ------------------------------------------------------------------ who works it
static func _staff(win, st: Control) -> void:
	var b: Dictionary = win.b; var top := UIKit.vbox(0); Desk.put(st, top, Vector2(8, 28), Vector2(593, 90)); win._hero(top); var left := UIKit.vbox(4); Desk.put(st, left, Vector2(8, 124), Vector2(190, 150)); win._crew(left)
	var uc := UIKit.card(2); left.add_child(uc[0]); uc[1].add_child(UIKit.label(G.model_name(b), "Strong")); uc[1].add_child(UIKit.label("Model %d of %d" % [G.model_no(b), G.model_count(b)], "Caption")); var ug := UIKit.button("See the upgrade" if G.next_model(b) != "" else "See the press", func(): win.press_tab = "Upgrade"; win.rebuild(), "Small"); ug.size_flags_horizontal = Control.SIZE_EXPAND_FILL; uc[1].add_child(ug)
	var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(st, c, Vector2(208, 122), Vector2(393, 154))
	if G.line_cap() > 0:
		## When the queue is empty, Card Production picks for itself what the shop is short of, one card at a time; this is the rarest it may pick. None: they only
		## print what is in the queue.
		Desk.words(c, "Staff pick cards up to", Vector2(2, 0), 200, "LightStrong", 15); Desk.words(c, "Used when the queue is empty.", Vector2(170, 1), 221, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT); var x := 0.0; var wide := [48.0, 63.0, 76.0, 62.0, 62.0, 62.0]
		for g in 6:
			var cw: float = wide[g]; var nm: String = "None" if g == 0 else String(DB.ESSENCE[g]); var on: bool = g == G.line_top(); var n: int = Learn.total(g - 1) - Learn.left(g - 1) if g > 0 else 0; var pb := UIKit.button(nm, func(): G.state["line_top"] = g; Sfx.play("ui_click", 0.6); G.changed.emit(), "Pill")
			pb.toggle_mode = true; pb.set_pressed_no_signal(on); pb.add_theme_font_size_override("font_size", 13); pb.tooltip_text = "Staff only print what you put in the queue." if g == 0 else ("Staff only pick Common cards." if g == 1 else "Staff can pick any card up to %s." % nm) + "\nYou know %d %s card%s." % [n, nm, "" if n == 1 else "s"]
			var used: bool = g > 0 and g <= G.line_top(); Desk.paint(c, Vector2(x, 20), Vector2(cw, 36), func(ci):
				ci.draw_style_box(UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), Rect2(0, 0, cw, 36))
				if g == 0: ci.draw_line(Vector2(cw / 2.0 - 7, 11), Vector2(cw / 2.0 + 7, 25), Color("bcac97"), 2.0); ci.draw_line(Vector2(cw / 2.0 + 7, 11), Vector2(cw / 2.0 - 7, 25), Color("bcac97"), 2.0); return
				AltarView.orb(ci, Vector2(20, 18), 9.0, (DB.ESSENCE_COL[g] as Color) if used else (DB.ESSENCE_COL[g] as Color).darkened(0.65), 0.0, 1.0 if used else 0.0); Desk.draw_words(ci, str(n), Vector2(35, 10), cw - 40.0, 15, UIKit.CREAM if used else Color("8d7c70"), HORIZONTAL_ALIGNMENT_CENTER, true))
			Desk.put(c, pb, Vector2(x, 58), Vector2(cw, 19)); x += cw + 4.0
	else: Desk.text(c, "Staff print here once the shop also has a Paper Vat, an Ink Mill and a Card Cutter.", Vector2(2, 14), 388, "Light", 14, 2)
	Desk.words(c, "Printing and cutting count for half of a card's quality each:", Vector2(2, 82), 388, "Light", 14); DeskBack.quality(c, Vector2(0, 100), 391, G.tier(b), "Staff print")

# ------------------------------------------------------------------ the next model
static func _upgrade(win, st: Control) -> void:
	var b: Dictionary = win.b; var nx: String = G.next_model(b); var t := G.tier(b); var nb: Dictionary = b.duplicate(); nb["lvl"] = int(b.lvl) + 1
	_model(st, b, "note", Vector2(8, 30), "Your press", G.model_name(b), {}); var c := Desk.sheet(st, "note_mint", Vector2(306, 30), Vector2(292, 192))
	if nx == "": Desk.words(c, "This is the best press there is", Vector2(14, 10), 262, "Title", 18); Desk.text(c, "Nothing prints better cards, or prints them faster.", Vector2(14, 38), 262, "", 14)
	else:
		c.queue_free(); _model(st, nb, "note_mint", Vector2(306, 30), "Next model", nx, b)
	var foot := Control.new(); foot.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(st, foot, Vector2(8, 228), Vector2(592, 48))
	# what it takes, and the button
	if nx != "":
		var plan := Plans.lock(Plans.model_plan("card_press", int(b.lvl) + 1)); var why: String = G.model_why(b)
		if plan != "": Desk.icon(foot, "lock", Vector2(300, 8)); Desk.text(foot, plan, Vector2(320, 8), 270, "Light", 14, 2)
		else:
			var cost: Dictionary = G.model_cost(b); var ready_: bool = int(Plans.kits().get(Plans.kit_key("card_press", int(b.lvl) + 1), 0)) > 0; var x := 300.0
			if ready_: Desk.words(foot, "Built and ready to put in", Vector2(300, 10), 160, "LightStrong", 14)
			else:
				var n := 0
				for k in cost:
					var need: int = Coin.q(int(cost[k])) if k == "gold" else int(cost[k]); var have: int = G.funds() if k == "gold" else G.count(k); var low := have < need; var at := Vector2(x + (n % 2) * 78.0, 2.0 + (n / 2) * 21.0); n += 1
					Desk.icon(foot, String(k), at); var l := Desk.words(foot, Coin.s(need) if k == "gold" else "%d of %d" % [mini(have, need), need], at + Vector2(19, 1), 58, "LightBad" if low else "LightStrong", 14); l.mouse_filter = Control.MOUSE_FILTER_STOP; l.tooltip_text = "Gold" if k == "gold" else String(DB.ITEMS[k][0])
			Desk.key(foot, "Build it", func(): if G.fit_model(b): Sfx.play("build"); G.toast.emit("Built the %s." % G.model_name(b), "hammer"), Vector2(462, 6), Vector2(130, 30), "Primary", why, "It replaces your %s. Your queue and your staff stay." % G.model_name(b))
	# the fittings, bought once for this press
	Desk.words(foot, "Fittings", Vector2(2, 0), 80, "LightStrong", 14); var fx := 2.0
	for fid in DB.FIT_ORDER:
		var fd: Array = DB.FITTINGS[fid]; var short := String(fd[0]).split(" ")[-1].capitalize(); var tip := "%s\n%s" % [String(fd[0]), String(fd[1])]
		if G.has_fit(b, fid): var ch := UIKit.chip(short, "Good"); ch.mouse_filter = Control.MOUSE_FILTER_STOP; ch.tooltip_text = tip + "\nInstalled."; Desk.put(foot, ch, Vector2(fx, 20)); fx += 72.0
		else:
			var fb := Desk.key(foot, short, func(): if G.buy_fit(b, fid): Sfx.play("build", 0.7); G.toast.emit("Installed %s." % String(fd[0]), "hammer"), Vector2(fx, 18), Vector2(68, 19), "Small", "" if G.can_pay(fd[2]) else "%s\nCosts %s." % [tip, G.cost_words(fd[2])], "%s\nCosts %s." % [tip, G.cost_words(fd[2])]); fb.name = "Fit_" + String(fid); fx += 72.0
static func _model(st: Control, b: Dictionary, paper: String, at: Vector2, head: String, nm: String, was: Dictionary) -> void:
	## One press on its sheet: its picture, and the four things a better one does better. was: the one it is measured against.
	var c := Desk.sheet(st, paper, at, Vector2(292, 192)); var t := G.tier(b); Desk.words(c, head, Vector2(14, 6), 120, "Caption", 13); Desk.words(c, "Model %d of %d" % [G.model_no(b), G.model_count(b)], Vector2(158, 6), 120, "Caption", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.words(c, nm, Vector2(14, 20), 264, "Title", 18); Desk.box(c, UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 0, 0), Vector2(14, 44), Vector2(104, 84)); var shown := b.duplicate(); shown.erase("fit"); Desk.put(c, StationView.new(shown, Vector2(100, 80), 1.0), Vector2(16, 46), Vector2(100, 80))
	var W: Array = DB.MODEL_WORK.card_press; Desk.text(c, String(W[t - 1]), Vector2(14, 134), 264, "Soft", 13, 3); var y := 46.0; var t0 := G.tier(was) if not was.is_empty() else t
	for r in [["Staff print", String(DB.QUALITY[t]), t > t0, "The quality of cards your staff print."], ["Best by hand", String(DB.QUALITY[mini(5, t + 1)]), mini(5, t + 1) > mini(5, t0 + 1), "The best you can print yourself."], ["Cards a sheet", str(DB.RUN * G.batch(b)), not was.is_empty() and G.batch(b) > G.batch(was), "How many cards you print by hand at a time."], ["Staff speed", "x%s" % str(DB.TIER_SPEED[t]), float(DB.TIER_SPEED[t]) > float(DB.TIER_SPEED[t0]), "Compared with the first model."]]:
		var l := Desk.words(c, String(r[0]), Vector2(128, y), 86, "Soft", 14); l.mouse_filter = Control.MOUSE_FILTER_STOP; l.tooltip_text = String(r[3]); Desk.words(c, String(r[1]), Vector2(206, y), 72, "Green" if r[2] else "Strong", 15, HORIZONTAL_ALIGNMENT_RIGHT); y += 20.0

# ------------------------------------------------------------------ choosing what to print
static func _reprint(win, st: Control) -> void:
	## Every card you know, with what customers pay for it today, how fast it sells and how many you have. Pick one to see its price over the week and what a copy
	## takes, and put it in the queue; or let the press choose what the shop is short of.
	var keys: Array = G.reprint_forms(); var s := Desk.sheet(st, "note", Vector2(8, 29), Vector2(366, 199)); var zones := ["", "spells"]
	for k in keys:
		if not String(k).begins_with("s:"): var zb := String(DB.species[String(k).split(":")[0]].biome); if not zones.has(zb): zones.append(zb)
	if not zones.has(win.rp_zone): win.rp_zone = ""
	var zo := OptionButton.new(); zo.focus_mode = Control.FOCUS_NONE; zo.disabled = keys.is_empty(); Desk.put(s, zo, Vector2(7, 7), Vector2(126, 21))
	for i in zones.size():
		zo.add_item("All cards" if zones[i] == "" else ("Spells" if zones[i] == "spells" else AltarView.zone_name(String(zones[i]))))
		if zones[i] == win.rp_zone: zo.select(i)
	zo.item_selected.connect(func(i): win.rp_zone = String(zones[i]); Sfx.play("ui_click", 0.5); win.rebuild())
	var so := UIKit.hbox(2); so.alignment = BoxContainer.ALIGNMENT_END; Desk.put(s, so, Vector2(150, 7), Vector2(208, 21))
	for q in [["price", "Price", "The most expensive first."], ["fast", "Sells fast", "What sells fastest first."], ["short", "Low stock", "What you have the fewest of first."]]:
		var sb := UIKit.button(String(q[1]), func(): win.rp_sort = String(q[0]); Sfx.play("ui_click", 0.5); win.rebuild(), "Pill"); sb.toggle_mode = true; sb.set_pressed_no_signal(win.rp_sort == String(q[0])); sb.disabled = keys.is_empty(); sb.tooltip_text = String(q[2]); so.add_child(sb)
	var shown: Array = keys.filter(func(k): return win.rp_zone == "" or (win.rp_zone == "spells" and String(k).begins_with("s:")) or (not String(k).begins_with("s:") and String(DB.species[String(k).split(":")[0]].biome) == win.rp_zone)); var mp := {}; var have := copies()
	for k in shown: mp[k] = G.ticket(G.key_card(String(k)))
	match String(win.rp_sort):
		"fast":
			var rate := {}
			for k in shown: rate[k] = Buyers.per_day(G.key_card(String(k)), float(mp[k]))
			shown.sort_custom(func(x, y): return float(rate[x]) > float(rate[y]))
		"short": shown.sort_custom(func(x, y): return [int(have.get(x, [0, 0])[0]) + int(have.get(x, [0, 0])[1]), -int(mp[x])] < [int(have.get(y, [0, 0])[0]) + int(have.get(y, [0, 0])[1]), -int(mp[y])])
		_: shown.sort_custom(func(x, y): return int(mp[x]) > int(mp[y]))
	if win.rp_sel == "" or not keys.has(win.rp_sel): win.rp_sel = String(shown[0]) if not shown.is_empty() else ""
	if keys.is_empty(): _no_cards(s)
	else:
		var list := Control.new(); list.custom_minimum_size = Vector2(342, shown.size() * 22.0); list.mouse_filter = Control.MOUSE_FILTER_PASS
		for i in shown.size(): _row(win, list, String(shown[i]), int(mp[shown[i]]), have.get(shown[i], [0, 0]), i * 22.0, i % 2 == 1)
		if shown.is_empty(): Desk.words(list, "You don't know any spells yet.", Vector2(4, 4), 330, "Soft", 14)
		var sc := Desk.scroll(s, list, Vector2(6, 32), Vector2(354, 160)); win.keep_scroll(sc, shown.find(win.rp_sel) * 22.0 - 66.0, "reprint")
	# the press picks: what the shop is short of, spread over several cards
	var plan := G.assorted_plan(10); var m := Desk.sheet(st, "note_kraft", Vector2(8, 233), Vector2(366, 41)); Desk.words(m, "Mix of best sellers", Vector2(11, 4), 230, "Strong", 15); Desk.words(m, "The press picks what your shop is short of." if not plan.is_empty() else "Needs paper, and cards you know.", Vector2(11, 19), 238, "Soft", 13); var tipw := PackedStringArray()
	for k in plan.slice(0, 10): tipw.append("%s  %s gold" % [G.card_name_of(String(k)), Coin.s(G.ticket(G.key_card(String(k))))])
	for an in [5, 10]:
		var n_ok := mini(an, plan.size()); Desk.key(m, "Add %d" % an, func():
			if G.reprint_assorted(an).is_empty(): Sfx.play("error"); return
			Sfx.play("paper", 0.8); win.rebuild(), Vector2(251 if an == 5 else 305, 10), Vector2(50, 20), "GoldButton" if an == 5 else "", "You need paper, and at least one card you know." if plan.is_empty() else "", "Puts %d cards in the queue, picked by what customers can pay for and what you have:\n" % n_ok + "\n".join(tipw.slice(0, n_ok)))
	_market(win, st, Desk.sheet(st, "note", Vector2(380, 29), Vector2(221, 245)), have)
static func copies() -> Dictionary:
	## How many of each card you have: {market key: [finished, in the queue or being cut]}.
	var out := {}
	for c in G.state.cards:
		if c.get("worn", false) or not (c.has("spell") or c.has("v")): continue
		var k := G.mkey(c); if not out.has(k): out[k] = [0, 0]
		out[k][0] += 1
	for e in G.line():
		var k := G.mkey(e.c); if not out.has(k): out[k] = [0, 0]
		out[k][1] += 1
	return out
static func _no_cards(s: Control) -> void:
	## Nothing learned yet: how a card comes to stand in this list.
	var x := 78.0
	for q in [["essence", "Essence"], ["star", "A new card"], ["deck", "In this list"]]:
		Desk.paint(s, Vector2(x, 52), Vector2(46, 46), func(ci): ci.draw_style_box(UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), Rect2(0, 0, 46, 46)); ci.draw_texture_rect(DB.icon(String(q[0])), Rect2(7, 7, 32, 32), false)); Desk.words(s, String(q[1]), Vector2(x - 14, 100), 74, "Soft", 13, HORIZONTAL_ALIGNMENT_CENTER)
		if q[0] != "deck": DeskBack.arrow(s, Vector2(x + 53, 69))
		x += 82.0
	Desk.text(s, "Learn cards at the Essence Altar. You can print any card you know as often as you like.", Vector2(30, 128), 306, "", 14, 2, HORIZONTAL_ALIGNMENT_CENTER)
static func _row(win, list: Control, key: String, price: int, have: Array, y: float, odd: bool) -> void:
	## One card of the list: its picture and name, how fast it sells, its price, and how many you have.
	var kc := G.key_card(key); var bw: Array = Buyers.word(kc, float(price)); var sel: bool = key == String(win.rp_sel); var nm := G.card_name_of(key).replace(String(DB.RARITY[int(kc.v)]) + " ", ""); var pic := _pic(key); var n: int = int(have[0]) + int(have[1])
	var bt := Desk.hot(list, Vector2(0, y), Vector2(342, 22), func(ci):
		if sel or ci.is_hovered(): ci.draw_rect(Rect2(0, 0, 342, 21), Color("fddcb0") if sel else Color(1, 1, 1, 0.45)); ci.draw_rect(Rect2(0, 0, 342, 21), UIKit.BRASS, false, 1.0)
		elif odd: ci.draw_rect(Rect2(0, 0, 342, 22), Color(0.35, 0.2, 0.1, 0.06))
		ci.draw_texture_rect(pic, Rect2(4, 1, 20, 20), false)
		Desk.draw_words(ci, nm, Vector2(28, 2), 122.0, 15, (DB.RARITY_COL[int(kc.v)] as Color).darkened(0.45)), func(): win.rp_sel = key; win.rebuild(), "%s\n%s gold today. %s\n%s" % [G.card_name_of(key), Coin.s(price), String(bw[2]), have_words(have)])
	var ch := UIKit.chip(String(bw[0]), String(bw[1])); ch.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(bt, ch, Vector2(153, 2)); Desk.words(bt, Coin.s(price), Vector2(246, 2), 44, "Strong", 15, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.icon(bt, "deck", Vector2(299, 3), "", Color.WHITE if n > 0 else Color(0.5, 0.45, 0.45, 0.45)); Desk.words(bt, str(n), Vector2(318, 2), 22, "Strong" if n > 0 else "Caption", 14)
static func have_words(have: Array) -> String:
	if int(have[0]) + int(have[1]) == 0: return "You have none."
	return "You have %d.%s" % [int(have[0]), " %d more on the way." % int(have[1]) if int(have[1]) > 0 else ""]
static func _pic(key: String) -> Texture2D:
	if key.begins_with("s:"): return DB.icon(String(Ring.SPELL_ICON[key.substr(2)]))
	var p := key.split(":"); return DB.creature_frame(String(p[0]), int(p[1]), 0)
static func _market(win, st: Control, s: Control, have: Dictionary) -> void:
	## The card picked: whole, what it fetches, how fast it sells, its price over the week, what a copy takes, and the two buttons that put it in the queue.
	var key := String(win.rp_sel); var why := G.reprint_why(key) if key != "" else "Learn a card first."
	if key == "":
		var h := Desk.paint(s, Vector2(10, 10), Vector2(98, 153), func(ci): ci.draw_style_box(UIKit.sunk_box(UIKit.PAPER_LO, UIKit.LINE), Rect2(0, 0, 98, 153)); ci.draw_rect(Rect2(6, 6, 86, 141), Color("bda375"), false, 1.0)); h.name = "NoCard"; Desk.text(s, "Pick a card to see what it sells for and what a copy takes.", Vector2(116, 40), 96, "Soft", 14, 6)
		_chart(s, [], Vector2(10, 170)); Desk.key(s, "Add to queue", func(): pass, Vector2(10, 218), Vector2(97, 21), "GoldButton", why); Desk.key(s, "Add 5", func(): pass, Vector2(113, 218), Vector2(97, 21), "", why); return
	var kc := G.key_card(key); var hist: Array = G.price_history(key); var dw: Array = G.demand_word(key); var glut := G.glut_of(key); var price := G.ticket(kc); var bw: Array = Buyers.word(kc, float(price)); var hv: Array = have.get(key, [0, 0]); Desk.card(s, kc, Vector2(8, 8)); var x := 112.0; var w := 102.0
	Desk.words(s, "%s gold" % Coin.s(price), Vector2(x, 6), w, "Title", 18); var ch := UIKit.chip(String(bw[0]), String(bw[1])); ch.tooltip_text = String(bw[2]) + "\nEvery customer has a budget. The more a card costs, the fewer can afford it."; ch.mouse_filter = Control.MOUSE_FILTER_STOP; Desk.put(s, ch, Vector2(x, 28))
	Desk.rule(s, Vector2(x, 50), w); Desk.words(s, "You have", Vector2(x, 54), 60, "Soft", 13); var hl := Desk.words(s, "%d%s" % [int(hv[0]), " + %d" % int(hv[1]) if int(hv[1]) > 0 else ""], Vector2(x + 52, 53), w - 52, "Strong", 14, HORIZONTAL_ALIGNMENT_RIGHT); hl.tooltip_text = have_words(hv); hl.mouse_filter = Control.MOUSE_FILTER_STOP
	Desk.words(s, "Sold this week", Vector2(x, 71), 78, "Soft", 13); Desk.words(s, str(G.sold_week(key)), Vector2(x + 74, 70), w - 74, "Strong", 14, HORIZONTAL_ALIGNMENT_RIGHT); Desk.words(s, "Demand", Vector2(x, 88), 50, "Soft", 13); var dl := Desk.words(s, String(dw[0]), Vector2(x + 46, 87), w - 46, String(dw[1]) if String(dw[1]) in ["Good", "Warn"] else ("Red" if String(dw[1]) == "Bad" else "Strong"), 14, HORIZONTAL_ALIGNMENT_RIGHT); dl.tooltip_text = "It sells for %d%% of its full value today." % int(round(G.demand(key) * 100.0)); dl.mouse_filter = Control.MOUSE_FILTER_STOP; Desk.rule(s, Vector2(x, 108), w)
	Desk.text(s, "Collectors want it this week." if G.hot(key) else ("You sold too many lately. Buyers skip it for now." if glut > 0.6 else ("Every copy you sell lowers the price for a few days." if glut > 0.05 else "Few have been sold lately.")), Vector2(x, 112), w, "", 13, 4)
	_chart(s, hist, Vector2(10, 168)); var ink := G.ink_cost(kc, win.b); var ix := 9.0
	for id in ["paper"] + Array(DB.INKS):
		var need: int = 1 if id == "paper" else int(ink.get(id, 0)); var short: bool = G.count(String(id)) < need; Desk.icon(s, String(id), Vector2(ix, 200), "%s: %d for each copy. You have %d." % [String(DB.ITEMS[id][0]), need, G.count(String(id))]); Desk.words(s, str(need), Vector2(ix + 18, 201), 18, "Red" if short else "", 14); ix += 41.0
	for rn in [1, 5]:
		Desk.key(s, "Add to queue" if rn == 1 else "Add %d" % rn, func():
			if G.reprint(key, rn).is_empty(): Sfx.play("error"); return
			Sfx.play("paper", 0.8); win.rebuild(), Vector2(10 if rn == 1 else 113, 219), Vector2(97, 21), "GoldButton" if rn == 1 else "", why if why != "" else ("You need more paper." if rn > 1 and G.paper_ready() < 2 else ""), "Takes 1 sheet of paper now, and the ink when it is printed." if rn == 1 else "Up to %d copies, as far as your paper goes." % rn)
static func _chart(s: Control, pts: Array, at: Vector2) -> void:
	## A card's price over the last seven days, today at the right, with the first and the last written in.
	var lo := float(pts.min()) if not pts.is_empty() else 0.0; var hi := float(pts.max()) if not pts.is_empty() else 1.0
	if hi - lo < 1.0: hi = lo + 1.0
	Desk.paint(s, at, Vector2(201, 30), func(ci):
		ci.draw_rect(Rect2(0, 0, 201, 30), Color("2b2232")); ci.draw_rect(Rect2(0, 0, 201, 30), Color("4a3a40"), false, 1.0)
		for k in 6: ci.draw_rect(Rect2(33 + k * 27, 1, 1, 28), Color(1, 1, 1, 0.05))
		if pts.size() < 2: Desk.draw_words(ci, "Price over seven days", Vector2(0, 7), 201.0, 13, Color("8d7c90"), HORIZONTAL_ALIGNMENT_CENTER); return
		var ln := PackedVector2Array(); var col := Color("8ae0a0") if float(pts[-1]) >= float(pts[0]) else Color("ff8a7a")
		for i in pts.size(): ln.append(Vector2(roundf(33.0 + 132.0 * i / float(pts.size() - 1)), roundf(25.0 - 20.0 * (float(pts[i]) - lo) / (hi - lo))))
		ci.draw_polyline(ln, col, 1.0)
		for q in ln: ci.draw_rect(Rect2(q - Vector2(1, 1), Vector2(2, 2)), col)
		ci.draw_rect(Rect2(ln[-1] - Vector2(2, 2), Vector2(4, 4)), Color("fff6d0")); Desk.draw_words(ci, Coin.s(int(pts[0])), Vector2(3, clampf(ln[0].y - 8.0, 0.0, 15.0)), 27.0, 13, Color("bcac97"), HORIZONTAL_ALIGNMENT_RIGHT); Desk.draw_words(ci, Coin.s(int(pts[-1])), Vector2(170, clampf(ln[-1].y - 8.0, 0.0, 15.0)), 29.0, 13, UIKit.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true),
		"The price of a plain copy each day this week: %s gold." % ", ".join(pts.map(func(v): return Coin.s(int(v)))) if pts.size() > 1 else "")
