class_name DeskStaff
## 1.19.0: the Staff page. On the board at the left everyone on your staff, with their rank, the upgrades they have, their job and what they cost a day, and under them
## whoever is on leave. At the right the one you picked, and below that either the jobs in the shop (win.row 0) or what a promotion to a rank brings
## (win.row: the rank), one card for each upgrade there is to choose from. The rules are in src/crew.gd.

static func page(win) -> void:
	var st := Desk.page(win, "staff"); var crew: Array = G.state.crew; var gone: Array = Crew.away(); var room := G.pop_cap(); var n := crew.size(); var pick: Dictionary = win.pick
	Desk.words(st, "Your staff", Vector2(14, 7), 90, "LightStrong", 16); Desk.words(st, "%d of %d" % [n, room], Vector2(100, 9), 48, "Dim", 13)
	if n > 0: var fl := UIKit.hbox(2); fl.alignment = BoxContainer.ALIGNMENT_END; fl.add_child(UIKit.icon_label("food", "%d of %d fed" % [G.staff_fed(), G.eaters().size()], "Light" if not G.any_unfed() else "LightWarn")); fl.tooltip_text = "Staff eat one meal a day each. Unfed staff work at half speed. Meals in stock: %d." % G.meals_in_stock(); fl.mouse_filter = Control.MOUSE_FILTER_STOP; Desk.put(st, fl, Vector2(146, 6), Vector2(100, 18))
	var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_PASS; var y := 0.0; var at := 0.0
	for h in crew:
		if is_same(h, pick): at = y
		_hand(win, c, h, y, is_same(h, pick), false); y += 43.0
	if room > n:
		_blank(c, y, true); Desk.words(c, "A free place" if room - n == 1 else "%d free places" % (room - n), Vector2(42, y + 5), 180, "Light", 14); Desk.words(c, "Hire someone to fill it" if n > 0 else "Your first hire works at the counter", Vector2(42, y + 20), 186, "Dim", 13); y += 43.0
		if gone.is_empty():
			for k in room - n - 1:                                      # the rest of the places, as far as the board goes
				if y > 180.0: break
				_blank(c, y, false); y += 43.0
	if not gone.is_empty():
		Desk.words(c, "On leave", Vector2(4, y), 120, "LightStrong", 14); Desk.words(c, "no wage, no work", Vector2(60, y + 1), 160, "Dim", 13); y += 18.0
		for h in gone:
			if is_same(h, pick): at = y
			_hand(win, c, h, y, is_same(h, pick), true); y += 43.0
	for ty in ["cottage", "townhouse", ""]:                            # what would make room for more, while the board has room to say so
		if y > 180.0 or room >= 5: break
		var r := _blank(c, y, false); pic(r, Plans.icon_of(ty) if ty != "" else DB.icon("house"), true); Desk.words(r, String(DB.BUILDINGS[ty].name) if ty != "" else "A bigger shop", Vector2(42, 5), 182, "Dim", 14); Desk.words(r, String(DB.BUILDINGS[ty].desc).get_slice(".", 0) if ty != "" else "Room for one more with each size", Vector2(42, 20), 184, "Dim", 13); y += 43.0
	c.custom_minimum_size = Vector2(230, y); win.keep_scroll(Desk.scroll(st, c, Vector2(12, 28), Vector2(238, 216)), maxf(0.0, at - 90.0))
	_foot(win, st, n, room)
	if pick.is_empty(): _nobody(st)
	else: _sheet(win, st, pick)
	if gone.any(func(h): return is_same(h, pick)): _on_leave(win, st, pick); return
	if win.row > 0: _choose(win, st, pick, win.row)
	else: _jobs(win, st, pick)

static func _blank(into: Control, y: float, open: bool) -> Control:
	return Desk.paint(into, Vector2(0, y), Vector2(230, 40), func(ci): ci.draw_rect(Rect2(0, 0, 230, 40), Color(0, 0, 0, 0.2 if open else 0.32)); ci.draw_rect(Rect2(0, 0, 230, 40), Color(1, 0.9, 0.7, 0.16 if open else 0.05), false, 1.0); ci.draw_circle(Vector2(20, 14), 6.0, Color(1, 0.9, 0.7, 0.10 if open else 0.0)); ci.draw_rect(Rect2(10, 22, 20, 12), Color(1, 0.9, 0.7, 0.10 if open else 0.0)))
static func pic(into: Control, t: Texture2D, dim := false) -> void:
	var ic := TextureRect.new(); ic.texture = t; ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; ic.mouse_filter = Control.MOUSE_FILTER_IGNORE; ic.modulate = Color(0.45, 0.4, 0.42) if dim else Color.WHITE; Desk.put(into, ic, Vector2(6, 5), Vector2(36, 28))
static func art(id: String, px := 16) -> AtlasTexture: return UIKit.sprite("ups%d" % px, id)

static func _hand(win, into: Control, h: Dictionary, y: float, on: bool, away: bool) -> void:
	## One of the staff: their face and name, their job, and under that their rank, the upgrades they have and what they cost a day.
	var idle: bool = String(h.post) == ""; var out: bool = not away and not Crew.paid(h); var ready: bool = not away and Crew.ready(h)
	var b := Desk.hot(into, Vector2(0, y), Vector2(230, 40), func(ci):
		ci.draw_style_box(UIKit.paper_box(Color("fddcb0") if on else (UIKit.PAPER_HI if ci.is_hovered() else (Color("d9cbb0") if away else Color("f3e8cc"))), UIKit.LINE, 0, 0, UIKit.BRASS if on else Color(0, 0, 0, 0)), Rect2(0, 0, 230, 40)), func(): win.pick_one(h), "%s\n%s: %s" % [String(h.name), String(DB.KNACKS[h.knack].name), String(DB.KNACKS[h.knack].desc)])
	var f: TextureRect = StaffWindow.face(h); f.modulate = Color(0.7, 0.66, 0.7) if away or out else Color.WHITE; Desk.put(b, f, Vector2(5, 4)); Desk.words(b, String(h.name), Vector2(42, 3), 96, "Strong", 15)
	var w := UIKit.hbox(0); w.alignment = BoxContainer.ALIGNMENT_END; w.mouse_filter = Control.MOUSE_FILTER_IGNORE; var ch := UIKit.chip("On leave" if away else ("Not paid" if out else ("No job" if idle else G.post_name(String(h.post)))), "" if away else ("Bad" if out else ("Warn" if idle else ""))); ch.mouse_filter = Control.MOUSE_FILTER_IGNORE; w.add_child(ch); Desk.put(b, w, Vector2(130, 2), Vector2(96, 18))
	Desk.words(b, Crew.title(h), Vector2(42, 21), 58, "Caption", 13); var x := 44.0 + ceilf(minf(58.0, Desk.wide(Crew.title(h), "Caption", 13)))
	for u in Crew.ups(h): Desk.pic(b, art(String(u)), Vector2(x, 21)); x += 17.0
	if ready: var m := Desk.pic(b, art("promote"), Vector2(x, 21)); _pulse(m)
	if not away: var co := UIKit.icon_label("gold", Coin.s(Crew.wage(h)), "Strong" if not out else "Red"); co.mouse_filter = Control.MOUSE_FILTER_IGNORE; var cw := UIKit.hbox(0); cw.alignment = BoxContainer.ALIGNMENT_END; cw.mouse_filter = Control.MOUSE_FILTER_IGNORE; cw.add_child(co); Desk.put(b, cw, Vector2(170, 20), Vector2(56, 18))
static func _pulse(c: Control) -> void:
	c.ready.connect(func(): var t := c.create_tween().set_loops(); t.tween_property(c, "modulate", Color(1.35, 1.3, 1.1), 0.55); t.tween_property(c, "modulate", Color(0.92, 0.9, 0.9), 0.55))

static func _foot(win, st: Control, n: int, room: int) -> void:
	## Taking someone on, and what they all cost each morning.
	var cost := G.hire_cost()
	Desk.key(st, "Hire someone", func():
		if G.hire():
			win.pick = G.state.crew[-1]; win.row = 0; Sfx.play("reward", 0.7)
			G.toast.emit("%s joins the shop%s." % [String(win.pick.name), "" if String(win.pick.post) == "" else ", and starts at the %s" % G.post_name(String(win.pick.post))], "house"); win.rebuild()
		else: Sfx.play("error"), Vector2(12, 251), Vector2(98, 23), "GoldButton", "No room for more staff. Build Staff Lockers or a Staff Room." if n >= room else ("" if G.funds() >= Coin.q(cost) else "You need %s gold for their first day." % Coin.s(cost)), "They start at the job that suits them best, and are paid for today.")
	Desk.put(st, UIKit.icon_label("gold", "%s a day" % Coin.s(cost), "Light" if G.funds() >= cost else "LightBad"), Vector2(118, 254))
	if n == 0: Desk.words(st, "Until then you serve every customer yourself.", Vector2(13, 279), 234, "Dim", 13); return
	var due := Crew.owed(); var bill := Crew.bill()
	if due > 0:
		Desk.words(st, "%d not paid today" % Crew.unpaid().size(), Vector2(13, 279), 110, "LightWarn", 13)
		Desk.key(st, "Pay %s" % Coin.s(due), func(): Sfx.play("coin" if Crew.pay_now() > 0 else "error", 0.7); win.rebuild(), Vector2(128, 276), Vector2(116, 19), "Small", "" if G.funds() >= Coin.q(Crew.unpaid().map(func(h): return Crew.wage(h)).min()) else "The shop and your purse are both short of gold.", "Pay them for today and they come in to work."); return
	var short: bool = G.funds() < bill; Desk.words(st, "Wages every morning", Vector2(13, 279), 120, "LightWarn" if short else "Dim", 13)
	var bl := UIKit.icon_label("gold", Coin.s(bill), "LightBad" if short else "LightStrong"); bl.tooltip_text = "Paid each morning from the shop's gold, then from your purse.\n" + "Anyone you can't pay stays home until you can."; bl.mouse_filter = Control.MOUSE_FILTER_STOP; var hb := UIKit.hbox(0); hb.alignment = BoxContainer.ALIGNMENT_END; hb.add_child(bl); Desk.put(st, hb, Vector2(140, 278), Vector2(104, 18))

static func _nobody(st: Control) -> void:
	var s := Desk.sheet(st, "note", Vector2(260, 5), Vector2(341, 78)); Desk.box(s, UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), Vector2(8, 7), Vector2(64, 64)); Desk.pic(s, UIKit.smooth(DB.icon("pop"), 3), Vector2(16, 17)); Desk.words(s, "Jobs", Vector2(82, 8), 240, "Title", 19); Desk.text(s, "Hire someone, then choose their job. They sell and make things while you are out.", Vector2(82, 31), 248, "Soft", 14, 3)
static func _sheet(win, st: Control, h: Dictionary) -> void:
	## Whoever you picked: who they are, what they cost, and the four promotions there are to have.
	var away: bool = Crew.away().any(func(x): return is_same(x, h)); var k: Dictionary = DB.KNACKS[h.knack]; var r := Crew.rank(h); var ready: bool = Crew.ready(h) and not away
	var s := Desk.sheet(st, "note", Vector2(260, 5), Vector2(341, 78)); Desk.box(s, UIKit.sunk_box(Color("4a3a30"), UIKit.NIGHT, 2, 2), Vector2(8, 6), Vector2(66, 66)); Desk.put(s, StaffWindow.face(h, 3), Vector2(9, 7), Vector2(64, 64))
	Desk.words(s, String(h.name), Vector2(82, 3), 140, "Title", 19)
	if away: Desk.words(s, "On leave", Vector2(222, 6), 110, "Soft", 14, HORIZONTAL_ALIGNMENT_RIGHT)
	else: var wg := UIKit.icon_label("gold", "%s a day" % Coin.s(Crew.wage(h)), "Strong" if Crew.paid(h) else "Red"); var wr := UIKit.hbox(0); wr.alignment = BoxContainer.ALIGNMENT_END; wr.add_child(wg); Desk.put(s, wr, Vector2(222, 6), Vector2(110, 18))
	var kd := String(k.desc); Desk.text(s, "%s. %s: %s" % [Crew.title(h), String(k.name), kd.left(1).to_lower() + kd.substr(1)], Vector2(82, 21), 250, "", 13, 2)
	for i in 4: _slot(win, s, h, i, Vector2(82 + i * 29, 48), ready)
	var x := 202.0
	if away and Crew.ready(h): Desk.words(s, "Ready for a promotion", Vector2(x, 53), 130, "Soft", 14, HORIZONTAL_ALIGNMENT_RIGHT); return
	if ready and win.row != r + 1: Desk.key(s, "Promote", func(): win.row = r + 1; win.rebuild(), Vector2(-9, 49), Vector2(100, 22), "GoldButton", "", "Choose an upgrade for %s." % String(h.name)); return
	if ready: Desk.words(s, "Choose an upgrade", Vector2(x, 53), 130, "Strong", 14, HORIZONTAL_ALIGNMENT_RIGHT); return
	if r >= Crew.WAGES.size(): Desk.words(s, "The highest rank", Vector2(x, 53), 130, "Soft", 14, HORIZONTAL_ALIGNMENT_RIGHT); return
	var d := Crew.days_left(h); var a := float(DB.HAND_STEPS[r - 1]); var b := float(DB.HAND_STEPS[r]); Desk.words(s, "%s in %d day%s" % [String(DB.HAND_TITLES[r]), d, "" if d == 1 else "s"], Vector2(x, 48), 130, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); Desk.bar(s, clampf((float(h.get("xp", 0.0)) - a) / (b - a), 0.0, 1.0), Vector2(x + 10, 65), 120, 6)
static func _slot(win, into: Control, h: Dictionary, i: int, at: Vector2, ready: bool) -> void:
	## One of the four promotions: what was chosen, the one that is waiting to be, or an empty place. Press it to see what it could bring.
	var got: Array = Crew.ups(h); var r := i + 2; var id := String(got[i]) if i < got.size() else ""; var next: bool = ready and i == got.size(); var d := Crew.days_left(h, r); var tip := ""
	if id != "": var u := Crew.up(id); tip = "%s\n%s" % [String(u.name), String(u.desc)]
	elif next: tip = "%s is ready to be promoted to %s." % [String(h.name), String(DB.HAND_TITLES[r - 1])]
	else: tip = "%s, after %d more day%s at work." % [String(DB.HAND_TITLES[r - 1]), d, "" if d == 1 else "s"]
	var b := Desk.hot(into, at, Vector2(26, 26), func(ci):
		var here: bool = win.row == r; ci.draw_rect(Rect2(0, 0, 26, 26), UIKit.BRASS if here or ci.is_hovered() else UIKit.LINE); ci.draw_rect(Rect2(1, 1, 24, 24), Color("e9d9b4") if id != "" else (Color("6b4a1c") if next else Color("cdbd9c")))
		if id != "": ci.draw_texture(art(id, 24), Vector2(1, 1))
		elif not next: ci.draw_rect(Rect2(11, 11, 4, 4), Color("a8946e")), func(): win.row = 0 if win.row == r else r; win.rebuild(), tip)
	if next: _pulse(Desk.pic(b, art("promote", 24), Vector2(1, 1)))

# ------------------------------------------------------------------ a promotion
static func _choose(win, st: Control, h: Dictionary, r: int) -> void:
	## What a promotion to rank r brings: three upgrades, one for each kind of job, of which one is theirs.
	var now := Crew.rank(h); var had: bool = r <= now; var open: bool = r == now + 1 and Crew.ready(h); var t := String(DB.HAND_TITLES[r - 1]); var d := Crew.days_left(h, r)
	if open and Crew.fresh(h): h["shown"] = r; ShopNav.sync(win.title_label.get_parent(), "Staff")      # looked at: nothing else reminds you of it
	Desk.words(st, ("Promote %s to %s" % [String(h.name), t]) if open else t, Vector2(262, 85), 200, "LightTitle", 18)
	Desk.words(st, "Wage: %s to %s gold a day" % [Coin.s(Crew.WAGES[r - 2]), Coin.s(Crew.WAGES[r - 1])], Vector2(452, 88), 149, "LightStrong", 14, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.words(st, "Pick one. They also work 6% faster, and earn more from tomorrow." if open else ("Already promoted. The upgrade is theirs for good." if had else "%d more day%s at work before %s can be promoted this far." % [d, "" if d == 1 else "s", String(h.name)]), Vector2(262, 104), 339, "Light", 14)
	var i := 0
	for u in Crew.row_of(r): _card(win, st, h, u, r, Vector2(261 + i * 115, 122), open, had); i += 1
	Desk.key(st, "Back to jobs", func(): win.row = 0; win.rebuild(), Vector2(262, 277), Vector2(84, 19), "Small")
static func suits(h: Dictionary, at: String) -> bool:
	## Whether an upgrade of this kind works where somebody is now.
	var p := String(h.get("post", h.get("was", ""))); return at == "any" or (at == "counter") == (p == "counter") and p != ""
static func _card(win, st: Control, h: Dictionary, u: Dictionary, r: int, at: Vector2, open: bool, had: bool) -> void:
	var id := String(u.id); var mine: bool = Crew.has(h, id); var fit: bool = suits(h, String(u.at)); var s := Desk.sheet(st, "note", at, Vector2(110, 151)); s.modulate = Color.WHITE if open or mine else Color(0.74, 0.7, 0.72)
	s.tooltip_text = "%s\n%s%s" % [String(u.name), String(u.desc), "\n" + String(Crew.ONE[id]) if Crew.ONE.has(id) else ""]; s.mouse_filter = Control.MOUSE_FILTER_STOP
	Desk.paint(s, Vector2(2, 2), Vector2(106, 15), func(ci): ci.draw_rect(Rect2(0, 0, 106, 15), Color("3f7a4a") if fit else Color("7a624a"))); Desk.words(s, String(Crew.AT[u.at]), Vector2(4, 1), 102, "LightStrong", 13, HORIZONTAL_ALIGNMENT_CENTER)
	Desk.box(s, UIKit.sunk_box(Color("e2cfa6") if mine else Color("4a3a30"), UIKit.NIGHT, 2, 2), Vector2(28, 19), Vector2(54, 52)); Desk.pic(s, art(id, 48), Vector2(31, 21))
	Desk.words(s, String(u.name), Vector2(5, 71), 100, "Strong", 15, HORIZONTAL_ALIGNMENT_CENTER); Desk.text(s, String(u.desc), Vector2(6, 87), 98, "", 13, 3, HORIZONTAL_ALIGNMENT_CENTER)
	if open: Desk.key(s, "Choose", func(): win.promote(h, id), Vector2(7, 127), Vector2(96, 19), "GoldButton", "", "%s becomes %s, and earns %s gold a day from tomorrow." % [String(h.name), String(DB.HAND_TITLES[r - 1]), Coin.s(Crew.WAGES[r - 1])])
	elif mine: Desk.words(s, "Chosen", Vector2(6, 130), 98, "Green", 14, HORIZONTAL_ALIGNMENT_CENTER)

# ------------------------------------------------------------------ leave
static func _on_leave(win, st: Control, h: Dictionary) -> void:
	## Somebody who is on leave: what they keep, and calling them back.
	var why := Crew.back_why(h); var cost := Crew.back_costs(h); var s := Desk.sheet(st, "note_kraft", Vector2(260, 92), Vector2(341, 96)); Desk.pic(s, art("leave", 48), Vector2(14, 14)); Desk.words(s, "%s is on leave" % String(h.name), Vector2(76, 8), 252, "Title", 18)
	Desk.text(s, "No wage, no work, no place taken on your staff. They keep all they have learned.", Vector2(76, 28), 256, "", 13, 3)
	Desk.key(s, "Call back", func():
		if Crew.call_back(h): Sfx.play("reward", 0.7); win.row = 0; G.toast.emit("%s is back%s." % [String(h.name), ", at the %s" % G.post_name(String(h.post)) if String(h.post) != "" else ""], "house"); win.rebuild()
		else: Sfx.play("error"), Vector2(76, 68), Vector2(90, 21), "GoldButton", why, "They come in today." if cost > 0 else "They are already paid for today.")
	if cost > 0 and why == "": Desk.put(s, UIKit.icon_label("gold", "%s for today" % Coin.s(cost), "Strong" if G.funds() >= cost else "Red"), Vector2(174, 70))
	if why != "": Desk.text(s, why, Vector2(174, 68), 158, "Red", 13, 2)
	_fire(win, s, h, Vector2(-10, 69))
	var got: Array = [""] + Crew.ups(h); Desk.words(st, "What %s brings back" % String(h.name), Vector2(262, 193), 300, "LightStrong", 15); var y := 5.0
	var p := Desk.box(st, UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0), Vector2(260, 211), Vector2(341, got.size() * 17.0 + 8.0))
	for id in got:                                                      # what they are good at of themselves, then every upgrade they have been given
		var k: Dictionary = DB.KNACKS[h.knack] if id == "" else Crew.up(String(id))
		if id == "": Desk.put(p, StaffWindow.face(h, 1), Vector2(5, y - 1), Vector2(20, 17))
		else: Desk.pic(p, art(String(id)), Vector2(7, y))
		Desk.words(p, String(k.name), Vector2(28, y - 1), 98, "Strong", 13); Desk.words(p, String(k.desc), Vector2(128, y - 1), 208, "Soft", 13); y += 17.0

static func _fire(win, st: Control, h: Dictionary, at := Vector2(-9, 277)) -> void:
	## Asked twice when there is something to lose by it, on the button itself.
	Desk.key(st, "Fire", func():
		var b: Button = st.get_node("Fire")
		if Crew.rank(h) > 1 and not b.has_meta("sure"):
			b.set_meta("sure", true); b.text = "Sure?"; Sfx.play("ui_click", 0.5); win.get_tree().create_timer(3.0).timeout.connect(func(): if is_instance_valid(b): b.remove_meta("sure"); b.text = "Fire")
			return
		win.pick = {}; win.row = 0; Crew.let_go(h); G.toast.emit("%s has left the shop." % String(h.name), "house"); win.rebuild(), at, Vector2(44, 19), "Small", "", "%s leaves for good, with everything they have learned.%s" % [String(h.name), " Leave costs nothing, and they keep it all." if Crew.rank(h) > 1 or G.hand_level(h) > 1 else ""]).name = "Fire"

# ------------------------------------------------------------------ jobs
static func _jobs(win, st: Control, pick: Dictionary) -> void:
	## Every job there is, then the stations that would bring more.
	var y0 := 88.0; var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_PASS; var y := 0.0; var at := -1.0; var posts: Array = G.posts()
	for p in posts:
		if not pick.is_empty() and String(pick.post) == String(p.id): at = y
		_job(win, c, p, pick, y); y += 41.0
	for type in DB.BUILD_ORDER:
		if y > 186.0: break
		if not DB.BUILDINGS.has(type) or not String(DB.BUILDINGS[type].get("kind", "")) in ["recipe", "seal", "restore", "mail"] or G.has_building(type): continue
		var lock := G.build_lock(type); var r := Desk.paint(c, Vector2(0, y), Vector2(332, 38), func(ci): ci.draw_rect(Rect2(0, 0, 332, 38), Color(0, 0, 0, 0.24)); ci.draw_rect(Rect2(0, 0, 332, 38), Color(1, 0.9, 0.7, 0.10), false, 1.0)); pic(r, Plans.icon_of(type), true); Desk.words(r, String(DB.BUILDINGS[type].name), Vector2(48, 4), 190, "Dim", 14); Desk.words(r, "Not built yet" if lock == "" else lock, Vector2(48, 19), 270, "Dim", 13); y += 41.0
	c.custom_minimum_size = Vector2(332, y); win.keep_scroll(Desk.scroll(st, c, Vector2(261, y0), Vector2(341, 272.0 - y0)), maxf(0.0, at - 60.0), "jobs")
	if pick.is_empty(): Desk.words(st, "Every station you build in the back room gives another job.", Vector2(262, 280), 338, "Dim", 13); return
	Desk.key(st, "Put on leave", func(): Crew.put_on_leave(pick); Sfx.play("ui_close", 0.8); G.toast.emit("%s is on leave. Call them back any time." % String(pick.name), "house"); win.rebuild(), Vector2(262, 277), Vector2(82, 19), "Small", "", "No work and no wage until you call %s back. They keep their rank and upgrades." % String(pick.name))
	Desk.key(st, "Fill empty jobs", func(): var got := G.fill_posts(); Sfx.play("ui_open" if got > 0 else "error", 0.8); win.rebuild(), Vector2(350, 277), Vector2(90, 19), "Small", "Everyone has a job." if not G.state.crew.any(func(h): return String(h.post) == "") else "", "Assign everyone without a job to an empty station, matching skills where possible.")
	_fire(win, st, pick)
static func _job(win, into: Control, p: Dictionary, pick: Dictionary, y: float) -> void:
	var id := String(p.id); var line: bool = id == "line"; var plain: bool = p.b == null; var here: bool = not pick.is_empty() and String(pick.post) == id; var there = null if line else G.hand_at(id); var name := String(p.name); var sub := ""; var bad := false; var tip := ""
	if line:                                                            # 0.88.0: one job for the whole line, one person for each machine
		var on: Array = G.line_hands(); var cap: int = G.line_cap(); var needs: String = G.line_needs(); sub = needs.left(1).to_upper() + needs.substr(1) if cap == 0 else ("Nobody on it" if on.is_empty() else "%d of %d: %s" % [on.size(), cap, G.line_status()]); bad = not on.any(func(h): return G.line_doing(h) != "")
		tip = "Makes cards from start to finish, for the Finished Cards bin. One person per machine." + ("" if needs == "" or cap == 0 else "\nIt still %s." % needs) + ("" if on.is_empty() else "\nWorking on it: %s." % ", ".join(on.map(func(h): return String(h.name))))
	else:
		var off: bool = not plain and not p.b.get("on", true); var home: bool = there != null and not Crew.paid(there); var dry: bool = there != null and not plain and not off and Loads.empty(p.b)      # 1.15.0
		sub = "Switched off" if off else (("%s was not paid today" % String(there.name)) if home else (("%s works here. Nothing loaded" % String(there.name)) if dry else ("%s works here" % String(there.name) if there != null else "No worker"))); bad = home or (there == null and not off)
		tip = "Serves customers so that cards sell without you." if id == "counter" else ("Unloads the crates your properties send, as soon as there is room in stock." if plain else win._does(p.b)); if not plain and int(p.b.lvl) > 1: name += "  (level %d)" % int(p.b.lvl)
	var r := Desk.box(into, UIKit.paper_box(Color("fddcb0") if here else UIKit.PAPER_HI, UIKit.LINE, 0, 0, UIKit.BRASS if here else Color(0, 0, 0, 0)), Vector2(0, y), Vector2(332, 38)); r.mouse_filter = Control.MOUSE_FILTER_PASS; r.tooltip_text = tip; pic(r, Plans.icon_of("town_hall" if id == "counter" else ("card_press" if line else ("storehouse" if plain else String(p.b.type))))); var w := 270.0
	if not pick.is_empty():
		var fits := Crew.fits(pick, String(p.kind)); w = 118.0 if not fits.is_empty() else 172.0
		if not fits.is_empty(): var ch := UIKit.chip("Good fit", "Good"); ch.tooltip_text = "\n".join(fits); ch.mouse_filter = Control.MOUSE_FILTER_STOP; Desk.put(r, ch, Vector2(170, 10))
		var full: bool = line and not here and G.line_room() <= 0; Desk.key(r, "Works here now" if here else ("Swap" if there != null else "Assign here"), func(): G.set_post_for_good(pick, id); Sfx.play("confirm", 0.6); win.rebuild(), Vector2(226, 9), Vector2(100, 20), "Small", "%s already works here." % String(pick.name) if here else (("Build a Paper Vat, Ink Mill, Card Press or Card Cutter first." if G.line_cap() == 0 else "Full: one person per machine.") if full else ""), "Swap with %s." % String(there.name) if there != null else "")
	Desk.words(r, name, Vector2(48, 4), w, "Strong", 14); Desk.words(r, sub, Vector2(48, 19), w, "Warn" if bad else "Soft", 13)
