class_name DeskShop
## 1.18.0: the shop's own pages. Today: the door with its sign, a list on a clipboard of what needs you and what is in order, the day's figures on the slate.
## Marketing: your front from across the street, with as many people before it as come in a day. Production: the four machines a card goes through. Grow: the
## plans on the drawing board.

# ------------------------------------------------------------------ today
static func today(win) -> void:
	var st := Desk.page(win, "today"); var town = win.hud.world.town; var open: bool = G.state.get("shop_open", false); var early: bool = G.before_open(); var off: bool = G.weekend(); var night: bool = not early and not G.shop_hours() and not off; var shut: bool = early and G.shut_today()      # 1.26.0: early: before 2 pm. 2.2.2: shut: and it stays closed today
	# the door, its sign, and the name over it
	if night: Desk.paint(st, Vector2(27, 19), Vector2(87, 91), func(ci): ci.draw_rect(Rect2(0, 0, 87, 91), Color(0.05, 0.06, 0.2, 0.72)); for k in 9: ci.draw_rect(Rect2(6 + (k * 37) % 78, 5 + (k * 23) % 60, 1, 1), Color(1, 1, 0.9, 0.8)))
	var sg := TextureButton.new(); sg.texture_normal = UIKit.kit("sign_open" if open else "sign_closed"); sg.focus_mode = Control.FOCUS_NONE; sg.disabled = night or off; sg.tooltip_text = "Closed for the weekend." if off else "Closed for the night." if night else ("Click to open the shop at %s today." % G.clock_text(DB.SHOP_OPEN) if shut else ("The shop opens at %s. Click to keep it closed today." % G.clock_text(DB.SHOP_OPEN) if early else "The sign on the door. Click to turn it.")); sg.pressed.connect(func(): town.flip_sign()); Desk.put(st, sg, Vector2(33, 44), Vector2(74, 46)); UIKit.juice(sg)      # 1.7.0: the sign itself
	var sgl := Desk.words(sg, "Open" if open else "Closed", Vector2(4, 19), 66, "LightStrong", 17, HORIZONTAL_ALIGNMENT_CENTER); sgl.name = "SignWord"
	Desk.words(st, "Open until %s" % G.clock_text(DB.SHOP_CLOSE) if open else ("Opens on Monday" if off or (night and G.opens_at().begins_with("Monday")) else ("Closed for today" if shut or not early and not night else "Opens at %s" % G.clock_text(DB.SHOP_OPEN))), Vector2(20, 122), 100, "LightGood" if open else ("LightWarn" if night else "Light"), 13, HORIZONTAL_ALIGNMENT_CENTER)
	Desk.key(st, "Skip to Monday" if off else "Go to bed" if night else ("Open today" if shut else "Wait until %s" % G.clock_text(DB.SHOP_OPEN).replace(":00", "") if early else ("Close for today" if open else "Open again")), func():
		if (night or early or off) and not shut:
			var ww = win.hud.world; win.hud.close_window(false)
			if off: ww.skip_weekend()
			elif night: ww.go_to_bed(false)
			else: ww.wait_to_open()
		else: town.flip_sign(), Vector2(20, 143), Vector2(100, 25), "Ghost" if open else "Primary", "Only the host can skip ahead." if (early and not shut or off) and Net.client() else "", "Sleep through the rest of the weekend. The shop opens again on Monday." if off else "Sleep until %s. A new day begins." % G.clock_text(DB.DAY_START) if night else ("Customers come in today after all, from %s." % G.clock_text(DB.SHOP_OPEN) if shut else "Skip ahead to opening time. Your staff keep working." if early else ("No new customers come in until tomorrow." if open else "Customers come in again until %s." % G.clock_text(DB.SHOP_CLOSE))))
	Desk.key(st, "What to do next", func(): var hh = win.hud; hh.close_window(false); hh.open(MorningWindow.new(hh)), Vector2(20, 172), Vector2(100, 21), "Small", "", "What is running low, and what to do next. You can pin a task to the left of your screen.").name = "Ideas"
	Desk.words(st, "Shop name", Vector2(9, 209), 120, "Light", 13); var le := LineEdit.new(); le.text = G.state.town_name; le.max_length = 18; Desk.put(st, le, Vector2(8, 224), Vector2(122, 22))
	Desk.key(st, "Rename", func():
		var nm := le.text.strip_edges()
		if nm.length() >= 2: G.state.town_name = nm; G.toast.emit("The shop is now called %s." % nm, "house"); Sfx.play("ui_click"), Vector2(8, 250), Vector2(62, 19), "Small")
	_list(win, st, town, open, night, early); _slate(st); _counter(win, st)
static func _list(win, st: Control, town, open: bool, night: bool, early: bool) -> void:
	## What needs you, each with the one button that deals with it; then what is in order.
	var todo: Array = G.attention(); Desk.words(st, "Needs attention", Vector2(153, 24), 140, "Title", 18); Desk.words(st, "%d thing%s" % [todo.size(), "" if todo.size() == 1 else "s"] if not todo.is_empty() else "all good", Vector2(280, 28), 80, "Warn" if not todo.is_empty() else "Green", 13, HORIZONTAL_ALIGNMENT_RIGHT); Desk.rule(st, Vector2(152, 46), 208)
	var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_PASS; var y := 2.0
	for it in todo:
		var has: bool = String(it.btn) != ""; var w := 118.0 if has else 184.0; var h := maxf(20.0, Desk.tall(String(it.text), w, "", 14)); Desk.icon(c, String(it.icon), Vector2(0, y + (h - 16.0) / 2.0 - 1)); Desk.text(c, String(it.text), Vector2(20, y + (h - Desk.tall(String(it.text), w, "", 14)) / 2.0 - 1), w, "", 14); var act := String(it.act)
		if has:
			Desk.key(c, String(it.btn), func():
				if act == "open": town.flip_sign()
				elif act == "fill": G.fill_posts(); Sfx.play("confirm", 0.6)
				elif act == "wages": Sfx.play("coin" if Crew.pay_now() > 0 else "error", 0.7)      # 1.19.0
				elif act == "mail":                                          # 0.90.0: every restored repair goes back in the post
					for o in G.repairs_ready().duplicate(): G.mail_repair(o)
					Sfx.play("paper", 0.6)
				elif act.begins_with("load:"):                               # 1.15.0
					for x in G.state.buildings:
						if int(x.uid) == int(act.substr(5)): win._open_load(x); break
				elif act.begins_with("tab:"): ShopNav.go(win.hud, act.substr(4)), Vector2(140, y + (h - 19.0) / 2.0 - 1), Vector2(68, 19), "Small")
		y += h + 4.0
	if todo.is_empty(): Desk.words(c, "Nothing needs your attention.", Vector2(0, y), 204, "", 14); y += 20.0
	Desk.rule(c, Vector2(0, y), 208); y += 4.0
	for q in _fine(open, night, early):
		if y + 17.0 > 214.0 and not todo.is_empty(): break                 # what is in order gives way to what is not
		if bool(q[1]): Desk.icon(c, "check", Vector2(0, y - 1))
		else: Desk.paint(c, Vector2(3, y + 3), Vector2(9, 9), func(ci): ci.draw_rect(Rect2(0, 0, 9, 9), UIKit.LINE, false, 1.0))
		Desk.words(c, String(q[0]), Vector2(20, y), 186, "Soft", 14); y += 18.0
	c.custom_minimum_size = Vector2(208, y)
	if y > 218.0: Desk.scroll(st, c, Vector2(152, 48), Vector2(218, 218))
	else: Desk.put(st, c, Vector2(152, 48), Vector2(208, y))
static func _fine(open: bool, night: bool, early: bool) -> Array:
	## The rest of the round: [words, is it as it should be].
	var out := []; var shown: int = G.state.cards.filter(func(c): return c.get("stall", false)).size(); var crew: Array = G.state.crew
	if G.weekend(): out.append(["Closed for the weekend", true])
	elif night: out.append(["Closed for the night", true])
	elif G.shut_today(): out.append(["Closed to customers today", true])
	elif early: out.append(["The shop opens at %s" % G.clock_text(DB.SHOP_OPEN), true])
	elif open: out.append(["The shop is open", true])
	out.append(["%d card%s on show" % [shown, "" if shown == 1 else "s"] if shown > 0 else "No cards on show", shown > 0])
	if crew.is_empty(): out.append(["No staff: you serve customers", false])
	else:
		if G.clerk(): out.append(["%s is at the counter" % String(G.hand_at("counter").name), true])
		elif G.hand_at("counter") == null: out.append(["Nobody at the counter: you serve customers", false])
		if not crew.any(func(h): return String(h.get("post", "")) == ""): out.append(["Everyone has a job", true])
		if Crew.unpaid().is_empty(): out.append(["Wages are paid: %s gold a day" % Coin.s(Crew.bill()), true])
		if not G.eaters().any(func(h): return not G.fed(h)): out.append(["Everyone has eaten today", true])
	if G.bare_stations() == 0: out.append(["Every station has a worker", true])
	if Loads.waiting().is_empty(): out.append(["No machine is waiting for materials", true])
	out.append(["%d card%s in the print queue" % [G.line_at(0).size(), "" if G.line_at(0).size() == 1 else "s"] if not G.line_at(0).is_empty() else "The print queue is empty", not G.line_at(0).is_empty()])
	if G.fresh_cards().is_empty(): out.append(["The Finished Cards bin is empty", true])
	if G.crates().is_empty(): out.append(["No crates to unload", true])
	if G.order_slots() > 0: out.append(["%d order%s in the Letter Box" % [G.orders().size(), "" if G.orders().size() == 1 else "s"], not G.orders().is_empty()])
	out.append(["%d meal%s in stock" % [G.meals_in_stock(), "" if G.meals_in_stock() == 1 else "s"] if G.meals_in_stock() > 0 else "No meals in stock", G.meals_in_stock() > 0]); return out
static func _slate(st: Control) -> void:
	## The day's figures in chalk, and the week against the rival.
	var t := G.today(); var idle: int = G.state.crew.filter(func(h): return String(h.post) == "").size(); Desk.words(st, "Today", Vector2(394, 11), 80, "LightTitle", 17); Desk.words(st, "%s, day %d" % [G.day_name(), int(G.state.day)], Vector2(470, 13), 122, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT); var i := 0
	for f in [[str(int(t.sold)), "sold", false], [Coin.s(int(t.gold)), "gold earned", false], [str(G.state.cards.filter(func(c): return c.get("stall", false)).size()), "on show", false], [str(int(t.lost)), "lost", int(t.lost) > 0], ["%d/%d" % [G.hands(), G.pop_cap()], "staff" if idle == 0 else "%d with no job" % idle, idle > 0], [str(G.meals_in_stock()), "meals" if not G.any_unfed() else "staff not fed", G.any_unfed()]]:
		var x := 392.0 + (i % 3) * 67.0; var y := 31.0 + (i / 3) * 37.0; Desk.words(st, String(f[0]), Vector2(x, y), 67, "LightBad" if bool(f[2]) else "LightTitle", 19, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(st, String(f[1]), Vector2(x, y + 19), 67, "LightBad" if bool(f[2]) else "CaptionLight", 12, HORIZONTAL_ALIGNMENT_CENTER); i += 1
	Desk.rule(st, Vector2(394, 107), 197, Color(1, 1, 1, 0.22))
	if G.rival().owned: Desk.text(st, "Your branch across the square sells for you now.", Vector2(396, 114), 194, "Dim", 14, 2, HORIZONTAL_ALIGNMENT_CENTER); return
	var a := G.rival_mine(); var b := G.rival_theirs(); var most := maxf(1.0, maxf(a, b)); var k := 0; Desk.words(st, "This week" if not G.weekend() else "Next week", Vector2(394, 109), 100, "CaptionLight", 12); Desk.words(st, "%d day%s left" % [G.rival_days_left(), "" if G.rival_days_left() == 1 else "s"] if not G.weekend() else "starts Monday", Vector2(494, 109), 98, "CaptionLight", 12, HORIZONTAL_ALIGNMENT_RIGHT)
	for q in [["You", a, a >= b], ["Rival", b, false]]:
		var y := 122.0 + k * 14.0; k += 1; Desk.words(st, String(q[0]), Vector2(394, y), 36, "Light", 13); var w := maxf(1.0, roundf(104.0 * float(q[1]) / most)); Desk.paint(st, Vector2(430, y + 4), Vector2(104, 7), func(ci): ci.draw_rect(Rect2(0, 0, 104, 7), Color(1, 1, 1, 0.08)); ci.draw_rect(Rect2(0, 0, w, 7), Color("93ea9b") if bool(q[2]) else (Color("f3e8cc") if q[0] == "You" else Color("fc8a7c"))))
		Desk.words(st, Coin.s(int(q[1])), Vector2(536, y), 57, "Light", 13, HORIZONTAL_ALIGNMENT_RIGHT)
static func _counter(win, st: Control) -> void:
	## The card on the counter: the shop's rank, and its prices.
	var rk := G.rep_rank(); var span := G.rep_span(); var s := Desk.sheet(st, "note", Vector2(383, 170), Vector2(219, 101)); Desk.icon(s, "star", Vector2(11, 8)); Desk.words(s, String(DB.REP_RANKS[rk - 1][1]), Vector2(30, 7), 126, "Strong", 15)
	var rb := Desk.key(s, "Rank %d" % rk, func(): var hh = win.hud; hh.close_window(false); hh.open(RankWindow.new(hh, "Today")), Vector2(-11, 6), Vector2(50, 19), "Small", "", "See what every rank unlocks."); rb.name = "Ranks"
	var bar := Desk.bar(s, float(span[0]) / float(max(1, span[1])), Vector2(12, 28), 195, 6); bar.mouse_filter = Control.MOUSE_FILTER_STOP; bar.tooltip_text = ("%d of %d reputation. Next, %s: %s" % [span[0], span[1], String(DB.REP_RANKS[rk][1]).to_lower(), String(DB.REP_RANKS[rk][2])]) if rk < DB.REP_RANKS.size() else "The highest rank."
	Desk.words(s, "Prices", Vector2(12, 42), 40, "Strong", 14)
	if rk < 3: Desk.text(s, "Normal prices. You can set your own from rank 3.", Vector2(12, 60), 195, "Soft", 14, 2); return
	var row := UIKit.hbox(3); row.alignment = BoxContainer.ALIGNMENT_END; Desk.put(s, row, Vector2(52, 41), Vector2(156, 19))
	for i in DB.PRICE_TIERS.size(): var bt := UIKit.button(String(DB.PRICE_TIERS[i][0]), func(): G.state["price_tier"] = i; Sfx.play("ui_click"); G.changed.emit(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(G.price_tier() == i); bt.tooltip_text = String(DB.PRICE_TIERS[i][3]); row.add_child(bt)
	Desk.text(s, String(DB.PRICE_TIERS[G.price_tier()][3]), Vector2(12, 65), 195, "Soft", 13, 2)

# ------------------------------------------------------------------ marketing
static func marketing(win) -> void:
	## How many customers come in, what brings them, and what you can do to bring in more. 0.90.0: appeal (decorating) first.
	var st := Desk.page(win, "marketing"); var per: float = G.customers_per_day(); var n := clampi(int(round(per)), 1, 16)
	var v := Control.new(); v.clip_contents = true; v.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(st, v, Vector2(14, 12), Vector2(306, 202)); _front(v, win.hud.world.town); var gap := minf(19.0, 128.0 / maxf(1.0, ceilf((n - 1) / 2.0)))
	for i in n:                                                         # the people of an ordinary day: one in the door, the rest along the street
		var a := AtlasTexture.new(); var actor := "actors/villager_" + String(DB.TOWNSFOLK[(i * 7 + 3) % DB.TOWNSFOLK.size()]); a.atlas = DB.t(actor); a.region = Rect2(0, [40, 0, 80, 0][i % 4], 32, 40); var x := 137.0 + ((1.0 if i % 2 else -1.0) * (ceilf(i / 2.0) * gap + 4.0) if i > 0 else 0.0); var r := Desk.pic(v, a, Vector2(roundf(x), 159 + (i * 5) % 9 if i > 0 else 143)); r.flip_h = i % 4 == 1; Looks.vary(r, actor, fmod(i * 0.37, 1.0))
	Desk.words(st, "%.0f" % per if per >= 10.0 else "%.1f" % per, Vector2(12, 229), 88, "BigLight", 24, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(st, "customers a day", Vector2(12, 256), 88, "CaptionLight", 13, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(st, "x%.1f" % G.traffic(), Vector2(102, 229), 96, "BigLight", 24, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(st, "against a new shop", Vector2(102, 256), 96, "CaptionLight", 13, HORIZONTAL_ALIGNMENT_CENTER)
	var info := G.appeal_info(); var am := BuildWindow.appeal_meter(true); Desk.put(st, am, Vector2(200, 232), Vector2(118, 30)); Desk.words(st, "Next: %s" % String(am.tooltip_text).get_slice(".", 0).trim_prefix("Next: ") if String(am.tooltip_text).begins_with("Next") else "The highest level", Vector2(200, 256), 118, "CaptionLight", 13); Desk.words(st, "People come for the look of the shop, its name and its fliers." if G.crowded() < 1.02 else "The shop is full. Being better known now brings in richer customers.", Vector2(14, 279), 306, "CaptionLight", 13)
	# ---- what brings them, and what could
	var rows: Array = (info.rows as Array).slice(0, 8); var ph := 30.0 + ceilf(rows.size() / 2.0) * 17.0; var sh := 180.0 - ph; var s := Desk.sheet(st, "note", Vector2(334, 6), Vector2(266, sh)); Desk.words(s, "What attracts them", Vector2(12, 6), 160, "Title", 16); var src: Array = G.traffic_sources(); var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_PASS; var y := 0.0; var most := 0.01
	for q in src: most = maxf(most, float(q[2]) if String(q[1]) == "add" else absf(float(q[2]) - 1.0))
	for q in src:
		var add: bool = String(q[1]) == "add"; var up: bool = add or float(q[2]) >= 1.0; var row := Control.new(); row.mouse_filter = Control.MOUSE_FILTER_STOP; row.tooltip_text = "%s%s" % [String(q[0]), "" if String(q[3]) == "" else ": " + String(q[3])]; Desk.put(c, row, Vector2(0, y), Vector2(238, 16)); Desk.words(row, String(q[0]), Vector2(0, 0), 128, "", 14)
		Desk.bar(row, (float(q[2]) if add else absf(float(q[2]) - 1.0)) / most, Vector2(132, 6), 60, 5); Desk.words(row, ("+%d%%" % int(round(float(q[2]) * 100.0))) if add else "x%.2f" % float(q[2]), Vector2(194, 0), 44, "Green" if up else "Red", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 16.0
	var more := _could()
	if not more.is_empty(): Desk.words(c, "Could bring more", Vector2(0, y + 1), 100, "Caption", 12); Desk.rule(c, Vector2(84, y + 9), 154); y += 17.0
	for q in more: var row := Control.new(); row.mouse_filter = Control.MOUSE_FILTER_STOP; row.tooltip_text = String(q[2]); Desk.put(c, row, Vector2(0, y), Vector2(238, 16)); Desk.words(row, String(q[0]), Vector2(0, 0), 180, "Soft", 14); Desk.words(row, String(q[1]), Vector2(184, 0), 54, "Soft", 14, HORIZONTAL_ALIGNMENT_RIGHT); y += 16.0
	c.custom_minimum_size = Vector2(238, y); Desk.scroll(s, c, Vector2(12, 27), Vector2(248, sh - 32.0))
	# ---- appeal: what it is made of, and the way to raise it
	var p := Desk.sheet(st, "note", Vector2(334, 192.0 - ph), Vector2(266, ph)); Desk.words(p, "Appeal", Vector2(12, 6), 80, "Title", 16); Desk.words(p, "+%d%% customers" % int(round(G.appeal_traffic() * 100.0)), Vector2(70, 9), 100, "Green", 13); var i := 0
	for q in rows: var al := Desk.words(p, String(q[0]), Vector2(12 + (i % 2) * 124, 27 + (i / 2) * 17), 84, "", 14); al.tooltip_text = String(q[2]); al.mouse_filter = Control.MOUSE_FILTER_STOP; Desk.words(p, "+%d" % int(round(float(q[1]))), Vector2(94 + (i % 2) * 124, 27 + (i / 2) * 17), 30, "Green" if float(q[1]) >= 0.5 else "Caption", 14, HORIZONTAL_ALIGNMENT_RIGHT); i += 1
	Desk.key(p, "Decorate", func():
		var hh = win.hud; hh.close_window(false)
		if hh.world.in_shop(): DecorScreen.tab = "decor"; hh.open_decor()
		else: G.toast.emit("Decorate inside your shop: press %s there." % G.key_name("build"), "house"), Vector2(-11, 6), Vector2(66, 19), "Small", "", "Opens the Decorate screen (%s)." % G.key_name("build"))
	# ---- fliers: printed here, posted by hand on the boards in town
	Desk.words(st, "Fliers", Vector2(345, 203), 50, "LightStrong", 15); Desk.words(st, "%d of %d boards" % [G.boards_up(), DB.BOARDS.size()], Vector2(386, 204), 80, "Light", 13); Desk.put(st, UIKit.cost_row(DB.FLIER_COST), Vector2(470, 203))
	Desk.key(st, "Print %d" % int(DB.TRAFFIC.flier_batch), func(): if G.print_fliers(): Sfx.play("paper", 0.6), Vector2(-14, 203), Vector2(56, 19), "Small", "" if G.can_pay(DB.FLIER_COST) else "You need %s." % G.cost_words(DB.FLIER_COST), "Post them on the notice boards around town. Each board brings +%d%% customers for %d days." % [int(float(DB.TRAFFIC.board) * 100.0), int(DB.TRAFFIC.flier_days)])
	for k in DB.BOARDS.size():
		var days := G.board_days(String(DB.BOARDS[k])); var at := Vector2(345 + k * 42, 222)
		if days > 0: Desk.pic(st, Desk.tex("flier"), at + Vector2(3, 0)); Desk.pic(st, UIKit.kit("pin_red"), at + Vector2(14, -4))
		else: Desk.paint(st, at + Vector2(3, 0), Vector2(32, 40), _no_flier)
		if days > 0: Desk.words(st, "%d day%s" % [days, "" if days == 1 else "s"], at + Vector2(0, 41), 38, "LightStrong", 12, HORIZONTAL_ALIGNMENT_CENTER)
	Desk.words(st, "You have %d to post in town." % G.fliers() if G.fliers() > 0 else "Print some, then post them on the boards in town.", Vector2(345, 277), 248, "LightGood" if G.fliers() > 0 else "Light", 13)
static func _could() -> Array:
	## What would bring more people that the shop does not have yet: [what, how much, where it comes from].
	var out := []; var sg := G.sign_tier()
	if sg + 1 < DB.SIGNS.size(): out.append([String(DB.SIGNS[sg + 1].name), "+%d%%" % int(round((float(DB.SIGNS[sg + 1].traffic) - float(DB.SIGNS[sg].traffic)) * 100.0)), "A better sign over the door. It is on the Grow page."])
	if G.boards_up() < DB.BOARDS.size(): out.append(["Fliers on all %d boards" % DB.BOARDS.size(), "+%d%%" % int(round(float(DB.TRAFFIC.board) * (DB.BOARDS.size() - G.boards_up()) * 100.0)), "Print them here, then post them on the boards in town."])
	if not GrandHall.has("ground"): out.append(["The Grand Card Hall", String(GrandHall.STAGES[0].gives).get_slice(" ", 0), "Its first stage already brings people to your shop."])
	return out
static func _front(v: Control, town) -> void:
	## Your shop from across the street as it stands now: the house, its glass and door, the sign, and whatever hangs out front.
	if town == null or not is_instance_valid(town.facade): return
	var o := Vector2(153, 178); var fc: Sprite2D = town.facade; Desk.pic(v, fc.texture, o + fc.offset); var ff := ShopFront.FacadeFront.new(); ff.w = fc.texture.get_width(); ff.position = o; v.add_child(ff); var bits: Array = town.front_bits.duplicate()
	if is_instance_valid(town.shop_sign): bits.push_front(town.shop_sign)
	for b in bits:
		if not is_instance_valid(b) or not b is Sprite2D: continue
		var s := Sprite2D.new(); s.texture = b.texture; s.centered = false; s.vframes = b.vframes; s.offset = b.offset; s.flip_h = b.flip_h; s.material = b.material; s.region_enabled = b.region_enabled; s.region_rect = b.region_rect; s.texture_repeat = b.texture_repeat; s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; s.position = o + (b.position - fc.position).round(); v.add_child(s)

static func _no_flier(ci: CanvasItem) -> void:
	## A board with nothing on it: where a flier would go.
	var c := Color(0.2, 0.1, 0.05, 0.85)
	for q in range(0, 32, 6): ci.draw_rect(Rect2(q, 0, 3, 1), c); ci.draw_rect(Rect2(q, 39, 3, 1), c)
	for q in range(1, 38, 6): ci.draw_rect(Rect2(0, q, 1, 3), c); ci.draw_rect(Rect2(31, q, 1, 3), c)

# ------------------------------------------------------------------ production
const DOES := {"paper_mill": "paper", "ink_vat": "ink", "card_press": "proofs", "card_cutter": "printed"}
static func production(win) -> void:
	## The whole of how a card is made, step by step: what stands at each step, what is waiting there, and what is holding it up.
	var st := Desk.page(win, "production"); Desk.words(st, "How cards are made", Vector2(14, 6), 200, "LightStrong", 16); Desk.words(st, "%d made so far" % int(G.state.stats.get("made", 0)), Vector2(440, 7), 156, "Dim", 14, HORIZONTAL_ALIGNMENT_RIGHT); var k := 0; var on := G.line_hands().size()
	Desk.words(st, "Nobody is on Card Production" if on == 0 else "%d on Card Production: %s" % [on, G.line_status()], Vector2(168, 7), 270, "LightWarn" if on == 0 else "Light", 14)
	for type in DB.LINE:
		var bb = null; var x := 9.0 + k * 149.0
		for b in G.state.buildings: if b.type == type and (bb == null or G.tier(b) > G.tier(bb)): bb = b
		var s := Desk.sheet(st, "note_photo", Vector2(x, 32), Vector2(144, 176), "red" if k % 2 == 0 else "blue"); k += 1
		if bb == null:
			Desk.box(s, UIKit.sunk_box(Color("1f150e"), UIKit.NIGHT, 2, 2), Vector2(6, 7), Vector2(132, 88)); Desk.words(s, "%s: no %s" % [String(DB.LINE_STEP[type]), String(DB.BUILDINGS[type].name)], Vector2(8, 98), 128, "Red", 14); Desk.text(s, "You need one of these to continue. Press B in the back room and build one.", Vector2(8, 115), 128, "Soft", 13, 4); continue
		var wk = G.worker_of(bb); var sv := StationView.framed(bb, Vector2(132, 88)); (sv.get_child(0) as StationView).worker = wk; Desk.put(s, sv, Vector2(6, 7), Vector2(132, 88))      # 0.88.0: worked by Card Production
		Desk.words(s, "%s: %s" % [String(DB.LINE_STEP[type]), G.model_name(bb)], Vector2(8, 97), 128, "Strong", 14); Desk.words(s, "%s work, x%s speed" % [String(DB.QUALITY[G.tier(bb)]), str(DB.TIER_SPEED[G.tier(bb)]).trim_suffix(".0")], Vector2(8, 112), 128, "Soft", 13); _waits(s, type)
		var busy: bool = wk != null and G.line_doing(wk) != ""; var dry := Loads.empty(bb); var ready := G.line_at(0 if type == "card_press" else 1).size() > 0      # what is going on there, or what it waits for
		Desk.words(s, "%s: %s" % [String(wk.name), {"paper": "making paper", "ink": "grinding ink"}.get(String(wk.get("job", "")), G.line_doing(wk).get_slice(" ", 0))] if busy else (("Nothing loaded" if dry else "Loaded") if Loads.loads(bb) else ("Ready to work" if ready else ("Queue is empty" if type == "card_press" else "Waits for sheets"))), Vector2(8, 153), 82, "Green" if busy else ("Warn" if dry else "Soft"), 13); Desk.key(s, "Open", func(): var hh = win.hud; hh.close_window(false); hh.open_building(bb), Vector2(-7, 151), Vector2(44, 19), "Small")
		if k < 4: Desk.pic(st, Desk.tex("next"), Vector2(x + 137, 74))
	# ---- what comes before and after
	k = 0
	for q in [["imbue_altar", "Essence Altar", "%d essence" % (G.state.get("packs", []) as Array).size(), "Essence teaches you new cards."], ["grading_desk", "Grading Desk", "", "A high grade makes a card worth more."], ["pack_sealer", "Pack Sealer", "", "The more Rares you know, the better packs sell."]]:
		var type := String(q[0]); var bb = null; var s := Desk.sheet(st, "note_kraft", Vector2(9 + k * 199, 215), Vector2(193, 82)); k += 1
		for b in G.state.buildings: if b.type == type: bb = b
		if bb != null: Desk.put(s, StationView.framed(bb, Vector2(66, 62)), Vector2(9, 10), Vector2(66, 62))
		else:                                                               # not built yet: its shape in the dark
			Desk.box(s, UIKit.sunk_box(Color("54381f"), UIKit.NIGHT, 2, 2), Vector2(9, 10), Vector2(66, 62)); var t: Texture2D = DB.fixture_tex(type)
			if t.get_width() <= 62 and t.get_height() <= 58: Desk.pic(s, t, Vector2(roundf(42 - t.get_width() / 2.0), roundf(68.0 - t.get_height())), Color(0.12, 0.09, 0.12))
			Desk.icon(s, "lock", Vector2(34, 32))
		Desk.words(s, String(q[1]), Vector2(81, 9), 102, "Strong", 14); Desk.text(s, String(q[3]), Vector2(81, 24), 102, "Soft", 13, 2)
		if bb != null: Desk.key(s, "Open", func(): var hh = win.hud; hh.close_window(false); hh.open_building(bb), Vector2(-11, 53), Vector2(44, 19), "Small"); Desk.words(s, String(q[2]) if String(q[2]) != "" else "Yours", Vector2(81, 55), 54, "Green", 13)
		else: Desk.words(s, "Ready to build" if G.build_lock(type) == "" else G.build_lock(type).trim_suffix("."), Vector2(81, 55), 102, "Green" if G.build_lock(type) == "" else "Warn", 13)
static func _waits(s: Control, type: String) -> void:
	## What stands ready at a step.
	if type == "ink_vat":
		var x := 8.0
		for id in DB.INKS: Desk.icon(s, String(id), Vector2(x - 2, 130), "%s: %d" % [String(DB.ITEMS[id][0]), G.count(id)]); Desk.words(s, str(G.count(id)), Vector2(x + 12, 131), 20, "" if G.count(id) > 0 else "Red", 13); x += 33.0
		return
	var n: int = G.count("paper") if type == "paper_mill" else (G.line_at(0).size() if type == "card_press" else G.line_at(1).size()); Desk.icon(s, "paper" if type != "card_press" else "blank_card", Vector2(6, 130)); Desk.words(s, ("%d sheet%s of paper" if type == "paper_mill" else ("%d card%s to print" if type == "card_press" else "%d sheet%s to cut")) % [n, "" if n == 1 else "s"], Vector2(25, 131), 110, "" if n > 0 else "Soft", 14)

# ------------------------------------------------------------------ grow
static func grow(win) -> void:
	var st := Desk.page(win, "plans"); var pills := UIKit.hbox(3); Desk.put(st, pills, Vector2(8, 4), Vector2(400, 20))
	for t in ["Rank and size", "Projects"]: var bt := UIKit.button(t, func(): BuildingWindow.grow_tab = t; win.rebuild(), "Pill"); bt.toggle_mode = true; bt.set_pressed_no_signal(t == BuildingWindow.grow_tab); pills.add_child(bt)
	if BuildingWindow.grow_tab == "Projects": _projects(win, st)
	else: _size(win, st)
static func _projects(win, st: Control) -> void:
	## The big things a shop saves up for: one at a time, in order, each dearer than the last.
	var nx := G.next_project(); var done: int = (G.state.get("projects", []) as Array).size(); var k := 0
	Desk.words(st, "%d of %d built, one after another" % [done, DB.PROJECTS.size()], Vector2(166, 6), 154, "Light", 14); var before := ""
	if not nx.is_empty(): Desk.bar(st, float(G.funds()) / float(nx[2]), Vector2(326, 10), 84, 8); Desk.words(st, "%s of %s gold for the %s" % [Coin.s(mini(int(G.funds()), int(nx[2]))), Coin.s(int(nx[2])), String(nx[1])], Vector2(414, 6), 187, "Light", 14, HORIZONTAL_ALIGNMENT_RIGHT)
	for p in DB.PROJECTS:
		var built := G.project(String(p[0])); var next: bool = not nx.is_empty() and String(nx[0]) == String(p[0]); var at := Vector2(8 + (k % 3) * 199, 30 + (k / 3) * 135); k += 1; Desk.pic(st, Desk.tex("plan"), at); Desk.pic(st, Desk.tex("bp_" + String(p[0])), at + Vector2(9, 23), Color.WHITE if built or next else Color(1, 1, 1, 0.55))
		Desk.words(st, String(p[1]), at + Vector2(10, 5), 172, "LightStrong", 17); Desk.text(st, String(p[3]), at + Vector2(104, 27), 82, "Light" if built or next else "Dim", 14, 5); var foot := at + Vector2(10, 105)
		if built: Desk.icon(st, "check", foot); Desk.words(st, "Built", foot + Vector2(18, 0), 80, "LightGood", 15)
		elif next:
			Desk.key(st, "%s gold" % Coin.s(int(p[2])), func():
				if G.buy_project(): Sfx.play("build"); Sfx.play("reward", 0.6); G.toast.emit("Built the %s." % String(p[1]), "house")
				else: Sfx.play("error"), foot + Vector2(-1, -4), Vector2(176, 24), "GoldButton", "" if int(G.funds()) >= int(p[2]) else "You need %s gold." % Coin.s(int(p[2])), "Builds the %s." % String(p[1]))
		else: Desk.icon(st, "lock", foot, "Build the %s first." % before); Desk.words(st, "%s gold" % Coin.s(int(p[2])), foot + Vector2(18, 0), 80, "Dim", 15)
		before = String(p[1])
static func _size(win, st: Control) -> void:
	## Where the shop stands and what the next rank opens; and on the drawing board, what makes the shop itself bigger and better known.
	var lv: int = G.state.hall_level; var rk := G.rep_rank(); Desk.put(st, RankWindow.plate(), Vector2(8, 27), Vector2(290, 34)); Desk.key(st, "All ranks", func(): var hh = win.hud; hh.close_window(false); hh.open(RankWindow.new(hh, "Grow")), Vector2(-311, 4), Vector2(66, 20), "Small", "", "What every rank unlocks.")      # 1.16.0: the rank opens stations, the size gives room
	var s := Desk.sheet(st, "note", Vector2(8, 67), Vector2(290, 230)); var last: int = DB.REP_RANKS.size()
	if rk < last:
		var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_PASS; var y := 0.0
		for r in range(rk + 1, mini(last, rk + 3) + 1):
			Desk.words(c, "Rank %d unlocks" % r, Vector2(0, y), 130, "Title" if r == rk + 1 else "Strong", 16 if r == rk + 1 else 15); y += 20.0; var gift := String(DB.REP_RANKS[r - 1][2]); Desk.text(c, gift, Vector2(0, y), 262, "Soft", 13); y += Desk.tall(gift, 262, "Soft", 13) + 2.0
			var i := 0; var ps: Array = Ranks.OPENS.get(r, [])
			for p in ps: _tile(c, String(p), Vector2((i % 2) * 133, y + (i / 2) * 30), r == rk + 1); i += 1
			y += ceilf(ps.size() / 2.0) * 30.0 + 8.0
		c.custom_minimum_size = Vector2(264, y); Desk.scroll(s, c, Vector2(12, 8), Vector2(272, 214))
	else:
		Desk.words(s, "The top rank", Vector2(12, 7), 260, "Title", 17); var y := 28.0
		for r in last: Desk.icon(s, "check", Vector2(11, y)); Desk.words(s, String(DB.REP_RANKS[r][1]), Vector2(30, y), 130, "Strong" if r == last - 1 else "", 14); Desk.words(s, "%d reputation" % int(DB.REP_RANKS[r][0]), Vector2(164, y), 112, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); y += 16.5
	# ---- the drawing board
	var y := 27.0; var name := String(G.state.town_name)
	if lv + 1 < DB.HALL_UPGRADES.size():
		var up: Dictionary = DB.HALL_UPGRADES[lv + 1]
		_plan(st, y, "size", "%s, a %s" % [name, G.tier_name().to_lower()], "Next, a %s. %s" % [String(DB.TIERS[lv + 1]).to_lower(), String(up.note)], up.cost, "Expand the shop", func():
			if G.pay(up.cost):
				var old_loft: Rect2i = win.hud.world.loft_rect(); G.state.hall_level += 1; win.hud.world.keep_loft(old_loft)      # 0.90.0: what stands in the loft moves back with it
				Sfx.play("level_up"); G.flag("hall2"); win.hud.world.town.refresh_facade(); G.toast.emit("%s is now %s." % [name, DB.an(G.tier_name().to_lower())], "house"), "" if G.can_pay(up.cost) else (G.rare_hint(up.cost) if G.rare_hint(up.cost) != "" else "You do not have everything it takes."), "", true)
	else: _plan(st, y, "size", "%s, a %s" % [name, G.tier_name().to_lower()], "The largest size there is.", {}, "", Callable(), "", "Built")
	y += 68.0; var sg := G.sign_tier(); var now := "%s: +%d%% customers." % [String(DB.SIGNS[sg].name), int(float(DB.SIGNS[sg].traffic) * 100.0)]      # the sign over the door
	if sg + 1 < DB.SIGNS.size():
		var ns: Dictionary = DB.SIGNS[sg + 1]; _plan(st, y, "sign", "Shop sign", "%s A%s brings %d%%." % [now, DB.an(String(ns.name).to_lower()).substr(1), int(float(ns.traffic) * 100.0)], ns.cost, "Hang it", func(): if G.buy_sign(): Sfx.play("build"); win.hud.world.town.hang_sign(); win.hud.world.town.dress_front(), "" if G.can_pay(ns.cost) else "You do not have everything it takes.", "", false, "Hang a %s: +%d%% customers, and %s out front." % [String(ns.name).to_lower(), int(float(ns.traffic) * 100.0), ["banners", "an awning", "string lights"][sg]])      # 0.90.0: the shop front comes with the sign
	else: _plan(st, y, "sign", "Shop sign", now + " The best on the square.", {}, "", Callable(), "", "Built")
	y += 68.0                                                           # the loft
	if G.has_loft(): _plan(st, y, "loft", "The loft", "A second workroom behind the back room.", {}, "", Callable(), "", "Built")
	else: _plan(st, y, "loft", "The loft", "A second workroom behind the back room.", DB.LOFT_COST, "Build the loft", func(): if G.buy_loft(): Sfx.play("level_up"); win.hud.world.rebuild_shop(); G.toast.emit("The loft is built. Its stairs are in the back room.", "house"), "Needs shop level 4." if lv < 4 else ("" if G.can_pay(DB.LOFT_COST) else "You do not have everything it takes."), "Needs shop level 4" if lv < 4 else "", false, "More room for stations.")
	y += 68.0; var rc := G.renown_cost(); var may: bool = G.state.ended or G.state.get("was_ended", false) or int(G.state.renown) > 0 or lv >= 5
	_plan(st, y, "renown", "Renown %d" % int(G.state.renown), "Each level makes every card you sell worth 1% more.", {"gold": rc} if may else {}, "Advertise" if may else "", func(): if G.pay({"gold": rc}): G.state.renown = int(G.state.renown) + 1; Sfx.play("reward", 0.6), "" if G.funds() >= Coin.q(rc) else "You need %s gold." % Coin.s(rc), "" if may else "Needs shop level 5")
static func _tile(into: Control, p: String, at: Vector2, lit: bool) -> void:
	## A thing a rank opens: its picture and its name.
	var c := Desk.box(into, UIKit.paper_box(UIKit.PAPER_HI if lit else UIKit.PAPER_LO, UIKit.LINE, 0, 0), at, Vector2(130, 27)); c.mouse_filter = Control.MOUSE_FILTER_PASS; c.tooltip_text = Plans.says(p); c.name = "Open_" + p.replace(":", "_"); var ic := TextureRect.new(); ic.texture = Plans.icon_of(p); ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; ic.mouse_filter = Control.MOUSE_FILTER_IGNORE; ic.modulate = Color(1, 1, 1, 1.0 if lit else 0.7)
	Desk.put(c, ic, Vector2(4, 3), Vector2(26, 21)); Desk.words(c, Plans.name_of(p), Vector2(34, 1), 92, "" if lit else "Soft", 14); Desk.words(c, RankWindow.kind_of(p), Vector2(34, 13), 92, "Caption", 12)
static func _plan(st: Control, y: float, pic: String, title: String, says: String, cost: Dictionary, act: String, cb: Callable, why := "", state := "", main := false, tip := "") -> void:
	## One plan on the drawing board: its drawing, what it does, what it takes and the button; or the word for how it stands.
	var at := Vector2(305, y); Desk.pic(st, Desk.tex("plan_wide"), at); Desk.pic(st, Desk.tex("bp_" + pic), at + Vector2(5, 10)); var bw := maxf(58.0, Desk.key_wide(act, "GoldButton" if main else "Small")) if act != "" else 0.0; Desk.words(st, title, at + Vector2(70, 3), 220.0 - bw, "LightStrong", 16); Desk.text(st, says, at + Vector2(70, 21), 222, "Light", 13, 2)
	if not cost.is_empty() and (state == "" or act != ""):
		var x := 70.0
		for k in cost: var n := int(cost[k]); var have: int = int(G.funds()) if String(k) == "gold" else G.count(String(k)); var t := Coin.s(n) if String(k) == "gold" else str(n); Desk.icon(st, String(k), at + Vector2(x, 48), "%s %s. You have %s." % [t, String("gold" if String(k) == "gold" else DB.ITEMS[k][0]).to_lower(), Coin.s(have) if String(k) == "gold" else str(have)]); Desk.words(st, t, at + Vector2(x + 16, 48), 30, "Light" if have >= n else "LightBad", 13); x += 18.0 + Desk.wide(t, "", 13) + 5.0
	if act != "": Desk.key(st, act, cb, at + Vector2(292.0 - bw, 3), Vector2(bw, 19), "GoldButton" if main else "Small", why, tip)
	elif state != "":
		if state == "Built": Desk.icon(st, "check", at + Vector2(236, 46)); Desk.words(st, state, at + Vector2(252, 46), 40, "LightGood", 14)
		else: Desk.icon(st, "lock", at + Vector2(70, 47)); Desk.words(st, state, at + Vector2(88, 48), 150, "Dim", 13)
