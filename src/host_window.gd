class_name HostWindow
extends GameWindow
## 1.6.0: tournaments at your own Play Tables. Before one: the three you can put on, what each draws and costs to play, and a button to
## announce it. While players come in: who has bought in and who is still to come, and your own place in it. Once it starts: the bracket
## (four, eight or sixteen places, with byes), what the top three win, the match you play next, and what has happened at the tables.

const BW := 384.0
const BH := 214.0
var board: Control
var slot_rects := {}                 # "round:place" -> where that name is drawn on the board (for the tests)

func cover() -> String: return "purple"
func _init(h) -> void:
	hud = h; frame("Tournaments", 612, 0); rebuild()

func refresh() -> void:
	var hh := G.host()
	if hh.is_empty() or (String(hh.phase) in ["over", "off"] and int(hh.day) < int(G.state.day)): _lobby()
	elif String(hh.phase) == "reg": _register()
	elif String(hh.phase) == "off": _lobby()
	else: _bracket()

func _process(_dt: float) -> void:
	if board != null and is_instance_valid(board): board.queue_redraw()

# ---------------------------------------------------------------- before one is announced
func _lobby() -> void:
	var rk := G.rep_rank()
	body.add_child(UIKit.page_head("Your Play Tables", "You can host one every %d days." % DB.HOST_GAP, [[str(G.host_seats()), "Seats"], [String(DB.REP_RANKS[rk - 1][1]), "Rank"], [str(int(G.appeal())), "Appeal"]]))
	var when := "tonight" if G.host_day() == int(G.state.day) else "tomorrow"
	body.add_child(UIKit.label("Players buy in at the counter, then take a seat. The bracket is drawn at 5 pm. A better, more famous shop attracts more players.", "Soft", true))
	var row := UIKit.hbox(5); row.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(row)
	for i in 3:
		var c: Dictionary = DB.TOURNEYS[i]; var why := G.host_why(i); var best := G.tour_best(i); var n := G.host_expect(i)
		var pc := PanelContainer.new(); pc.name = "Host%d" % i; pc.theme_type_variation = "CardOn" if why == "" else "Card"; pc.size_flags_horizontal = Control.SIZE_EXPAND_FILL; pc.custom_minimum_size.y = 150; row.add_child(pc)
		var col := UIKit.vbox(2); pc.add_child(col)
		var head := UIKit.hbox(3); col.add_child(head); var cup := UIKit.icon_rect("star"); cup.modulate = [Color("d08a52"), Color("d8dde6"), Color("ffd24a")][i]; cup.size_flags_vertical = Control.SIZE_SHRINK_CENTER; head.add_child(cup)
		var nm := UIKit.label(String(c.name), "Title"); nm.clip_text = true; nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL; head.add_child(nm)
		col.add_child(UIKit.chip(["", "You came first", "You came second", "You came third"][best], "Good") if best > 0 else UIKit.chip("Open" if G.host_tier_why(i) == "" else "Locked", "Warn" if G.host_tier_why(i) == "" else ""))
		var fr := UIKit.hbox(3); col.add_child(fr); fr.add_child(UIKit.label("Buy-in", "Soft")); fr.add_child(UIKit.spacer()); fr.add_child(UIKit.label("%s gold" % Coin.s(G.host_fee(i)), "Title"))
		var er := UIKit.hbox(3); col.add_child(er); er.add_child(UIKit.label("Players", "Soft")); er.add_child(UIKit.spacer()); var el := UIKit.label("about %d" % n, "Gold" if n >= 4 else "Red"); el.name = "Expected"; er.add_child(el)
		col.add_child(HSeparator.new())
		col.add_child(UIKit.label("The top three share 60%% of the buy-ins. You play for free. Strength %d." % int(c.need), "Caption", true))
		var gap := UIKit.spacer(); gap.size_flags_vertical = Control.SIZE_EXPAND_FILL; col.add_child(gap)
		if why != "": var wl := UIKit.label(why, "Red", true); wl.name = "Why"; col.add_child(wl)
		elif n < 4: col.add_child(UIKit.label("Fewer than four players would come, so it would be canceled.", "Red", true))
		var b := UIKit.button("Announce for %s" % when, func(): _announce(i), "Primary" if why == "" else "Small"); b.name = "Announce"; b.disabled = why != ""; col.add_child(b)
	var hh := G.host()
	if not hh.is_empty() and String(hh.phase) in ["over", "off"]: body.add_child(UIKit.label(_summary(hh), "Caption", true))

func _announce(i: int) -> void:
	if G.host_announce(i): Sfx.play("level_up", 0.6); rebuild()
	else: Sfx.play("error")

func _summary(hh: Dictionary) -> String:
	var c: Dictionary = DB.TOURNEYS[int(hh.tier)]
	if String(hh.phase) == "off": return "Day %d: the %s was canceled. Not enough players came." % [int(hh.day), String(c.name)]
	var champ := ""
	for p in hh.people:
		if int(p.place) == 1: champ = String(p.name)
	return "Day %d: %s won the %s. Buy-ins %s gold, prizes %s, the shop kept %s, and players spent %s more." % [int(hh.day), champ, String(c.name), Coin.s(int(hh.fees)), Coin.s(int(hh.prizes)), Coin.s(int(hh.fees) - int(hh.prizes)), Coin.s(int(hh.sales))]

# ---------------------------------------------------------------- players coming in
func _register() -> void:
	var hh := G.host(); var c: Dictionary = DB.TOURNEYS[int(hh.tier)]; var seated := G.host_seated().size()
	var when := "Tonight at 5 pm" if int(hh.day) == int(G.state.day) else "Tomorrow at 5 pm"
	body.add_child(UIKit.page_head(String(c.name), when + ". Players buy in at the counter.", [["%d/%d" % [seated, G.host_seats()], "Seated"], [Coin.s(int(hh.fees)), "Buy-ins"], [G.clock_text(), "Now"]]))
	var row := UIKit.hbox(6); row.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(row)
	var list := UIKit.vbox(1); list.name = "People"
	for k in (hh.people as Array).size():
		var p: Dictionary = hh.people[k]; var st := String(p.st)
		if st == "gone": continue
		var pr := UIKit.hbox(4); list.add_child(pr)
		var nm := UIKit.label(String(p.name), "Gold" if p.get("you", false) else ""); nm.clip_text = true; nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL; pr.add_child(nm)
		var say: String = {"due": "About %s expected" % G.clock_text(float(p.arrive)), "in": "At the counter", "seated": "Bought in" if not p.get("you", false) else "Playing", "left": "Went home"}.get(st, "")
		if p.get("master", false) and st == "seated": say = "One of the best Ring players"
		pr.add_child(UIKit.label(say, {"seated": "Green", "left": "Red"}.get(st, "Soft")))
	if list.get_child_count() == 0: list.add_child(UIKit.label("Nobody has come yet.", "Soft"))
	var sc := UIKit.scroll(list, Vector2(330, 160)); sc.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(sc)
	var side := UIKit.vbox(3); side.custom_minimum_size.x = 220; row.add_child(side)
	side.add_child(UIKit.section("You"))
	if int(hh.you) >= 0:
		side.add_child(UIKit.label("You are entered. Your seat is saved.", "Green", true))
		var wb := UIKit.button("Withdraw", func(): G.host_withdraw(); rebuild(), "Small"); wb.name = "Withdraw"; side.add_child(wb)
	else:
		var why := G.host_enter_why()
		side.add_child(UIKit.label("You can enter for free. If you win, you get the champion's card.", "Soft", true))
		if why != "": var wl := UIKit.label(why, "Red", true); wl.name = "Why"; side.add_child(wl)
		var eb := UIKit.button("Enter it", func(): if G.host_enter(): Sfx.play("level_up", 0.6); rebuild(), "Primary"); eb.name = "Enter"; eb.disabled = why != ""; side.add_child(eb)
	side.add_child(HSeparator.new())
	side.add_child(UIKit.label("Someone has to take the buy-ins at the counter: you or a staff member. With fewer than four players, it will be canceled.", "Caption", true))

# ---------------------------------------------------------------- the bracket
func _bracket() -> void:
	var hh := G.host(); var c: Dictionary = DB.TOURNEYS[int(hh.tier)]; var draw: Array = hh.draws[-1] if not (hh.draws as Array).is_empty() else []
	var stage := "Finished" if String(hh.phase) == "over" else G.host_round_name(draw.size())
	body.add_child(UIKit.page_head(String(c.name), "Tonight at your Play Tables.", [[stage, "Round"], [str(G.host().people.filter(func(p): return int(p.place) > 0 or String(p.st) == "seated").size()), "Players"], [Coin.s(int(hh.fees)), "Buy-ins"]]))
	var row := UIKit.hbox(6); row.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(row)
	var well := PanelContainer.new(); well.theme_type_variation = "Well"; row.add_child(well)
	board = Control.new(); board.name = "Bracket"; board.custom_minimum_size = Vector2(BW, BH); board.draw.connect(_draw_board); well.add_child(board)
	var side := UIKit.vbox(3); side.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(side)
	side.add_child(UIKit.section("Prizes"))
	for k in 3:
		var pr := UIKit.hbox(4); side.add_child(pr)
		var med := UIKit.icon_rect("star"); med.modulate = [Color("ffd24a"), Color("d8dde6"), Color("d08a52")][k]; med.size_flags_vertical = Control.SIZE_SHRINK_CENTER; pr.add_child(med)
		pr.add_child(UIKit.label(["1st", "2nd", "3rd"][k])); pr.add_child(UIKit.spacer()); pr.add_child(UIKit.label("%s gold" % Coin.s(G.host_prize(k + 1)), "Soft"))
	side.add_child(HSeparator.new())
	if String(hh.phase) == "over":
		side.add_child(UIKit.section("Tonight")); side.add_child(UIKit.label(_summary(hh), "Soft", true))
		if int(hh.you) >= 0:
			var pl := int(hh.people[int(hh.you)].place)
			side.add_child(UIKit.label(["You played.", "You won it!", "You were second.", "You were third.", "You were fourth."][mini(pl, 4)] if pl <= 4 else "You were knocked out early.", "Gold" if pl <= 3 and pl > 0 else "Soft", true))
		return
	var rv := G.host_rival()
	if rv >= 0:
		var m := G.host_your_match(); var standing: int = draw.size()
		side.add_child(UIKit.section("Your next match"))
		var who := UIKit.label(String(hh.people[rv].name), "Title"); who.clip_text = true; side.add_child(who)
		side.add_child(UIKit.label("The %s." % ("match for third place" if bool(m.third) else G.host_round_of(standing)), "Soft"))
		var gap := UIKit.spacer(); gap.size_flags_vertical = Control.SIZE_EXPAND_FILL; side.add_child(gap)
		var here: bool = hud.world.in_shop()
		if not here: side.add_child(UIKit.label("Come back to the shop to play it.", "Red", true))
		var pb := UIKit.button("Play it now", _play, "Primary"); pb.name = "Play"; pb.disabled = not here; side.add_child(pb)
	else:
		side.add_child(UIKit.section("Playing now"))
		var lg: Array = hh.log
		for k in range(maxi(0, lg.size() - 5), lg.size()): side.add_child(UIKit.label(String(lg[k]), "Caption", true))

func _play() -> void:
	var cfg := G.host_match()
	if cfg.is_empty(): Sfx.play("error"); return
	var hh = hud; hh.close_window(false); hh.open(RingWindow.new(hh, cfg))

func _draw_board() -> void:
	## Every round as a column, the first on the left; the champion's plate last. Byes are shown as such; a beaten player's name is dimmed;
	## your own name is gold wherever it stands.
	var hh := G.host(); slot_rects = {}
	if hh.is_empty() or (hh.draws as Array).is_empty(): return
	var f: Font = DB.fonts["Jersey10-Regular"]; var size := int(hh.size); var rounds := 0
	while (1 << rounds) < size: rounds += 1
	var cols := rounds + 1; var gap := 8.0; var cw := floorf((BW - 8.0 - gap * (cols - 1)) / cols); var top := 16.0
	var ink := Color("1a1220"); var line := Color("8a7a5c"); var you := int(hh.you)
	var heads := []
	for r in rounds: heads.append(G.host_round_name(size >> r))
	heads.append("Champion")
	for i in cols: board.draw_string(f, Vector2(4.0 + i * (cw + gap), 11), String(heads[i]), HORIZONTAL_ALIGNMENT_CENTER, cw, 13 if cw < 80 else 16, Color("cdbf9c"))
	var step := (BH - top - 28.0) / float(size); var ch := minf(17.0, step * 2.0 - 2.0) if size >= 16 else 17.0
	var ys := []
	for r in cols:
		var slots: Array = []
		if r < (hh.draws as Array).size(): slots = (hh.draws[r] as Array)
		elif r == rounds and (hh.wins as Array).size() == rounds: slots = [int(hh.wins[rounds - 1][0])]
		elif r == (hh.draws as Array).size() and String(hh.phase) == "play":      # who has already gone through from the round being played (a bye, a match done)
			for m in hh.matches:
				if not bool(m.third): slots.append(int(m.win) if int(m.win) >= 0 else -2)
		var n := size >> r if r < rounds else 1; var col_y := []
		for k in n:
			var y := 0.0
			if r == 0: y = top + k * step * 1.0 + (step - ch) / 2.0 if size < 16 else top + k * step + (step - ch) / 2.0
			else: y = (float(ys[r - 1][k * 2]) + float(ys[r - 1][k * 2 + 1])) / 2.0
			col_y.append(y)
			var x := 4.0 + r * (cw + gap); var rr := Rect2(x, y, cw, ch); slot_rects["%d:%d" % [r, k]] = rr
			var pl := int(slots[k]) if k < slots.size() else -2       # -2 not known yet, -1 a bye
			var out := false
			if pl >= 0 and r < (hh.wins as Array).size() and not (hh.wins[r] as Array).has(pl): out = true
			var me := pl >= 0 and pl == you
			var bg := Color("3a2a1c") if pl < 0 else ((Color("4a3a1c") if out else Color("6a4a12")) if me else (Color("2c2430") if out else Color("4a3626")))
			if r == rounds and pl >= 0: bg = Color("8a6410")
			board.draw_rect(rr, ink); board.draw_rect(rr.grow(-1), bg)
			if me and not out: board.draw_rect(rr, Color("ffd24a"), false, 1.0)
			var nm := "bye" if pl == -1 else ("…" if pl == -2 else String(hh.people[pl].name)); var colr := Color("8a7a5c") if pl < 0 else ((Color("a8946a") if out else Color("ffe9a8")) if me else (Color("8a8090") if out else Color("f4ead2")))
			var fs := 16 if ch >= 15.0 else 13
			while fs > 10 and f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > cw - 6.0: fs -= 1
			if f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > cw - 6.0: nm = nm.split(" ")[0]
			board.draw_string(f, rr.position + Vector2(3, ch / 2.0 + fs * 0.3), nm, HORIZONTAL_ALIGNMENT_LEFT, cw - 6.0, fs, colr)
			if r > 0:
				var a := float(ys[r - 1][k * 2]) + ch / 2.0; var b := float(ys[r - 1][k * 2 + 1]) + ch / 2.0; var x0 := x - gap; var xm := x0 + gap / 2.0
				board.draw_line(Vector2(x0, a), Vector2(xm, a), line, 1.0); board.draw_line(Vector2(x0, b), Vector2(xm, b), line, 1.0); board.draw_line(Vector2(xm, a), Vector2(xm, b), line, 1.0)
				board.draw_line(Vector2(xm, y + ch / 2.0), Vector2(x, y + ch / 2.0), Color("ffd24a") if me else line, 1.0)
		ys.append(col_y)
	# the match for third place, under the bracket
	var ty := BH - 22.0; var third := "The two players who lost in the semi-finals"
	for m in hh.get("matches", []):
		if bool(m.third): third = "%s v %s" % [String(hh.people[int(m.a)].name).split(" ")[0], String(hh.people[int(m.b)].name).split(" ")[0]] + ("" if int(m.win) < 0 else ": %s" % String(hh.people[int(m.win)].name).split(" ")[0])
	for p in hh.people:
		if int(p.place) == 3: third = "Third: %s" % String(p.name)
	var r3 := Rect2(4.0, ty, BW - 8.0, 17.0); board.draw_rect(r3, ink); board.draw_rect(r3.grow(-1), Color("3a2a1c")); slot_rects["third"] = r3
	board.draw_string(f, r3.position + Vector2(4, 13), "Third place: " + third if not third.begins_with("Third") else third, HORIZONTAL_ALIGNMENT_LEFT, r3.size.x - 8.0, 16, Color("cdbf9c"))
