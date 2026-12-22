class_name BookGoals
## 1.7.0: the Goals page: a cork notice board. What to do next is the letter pinned in the middle of things; the day's three goals are
## slips beside it; the next boss is on a wanted poster; the shop's day and its name in town are pinned under them. The painted signs along
## the top turn the board to the milestones, the zone sets and your story so far.

static func pinned(win, kind: String, at: Vector2, sz: Vector2, pin := "red") -> Control:
	## A sheet pinned to the board. Returns the sheet, to write on.
	var c := Control.new(); win.put(c, at, sz); _sheet(c, kind, sz, pin); return c
static func _sheet(c: Control, kind: String, sz: Vector2, pin := "red") -> void:
	var p := Panel.new(); var sb := UIKit.piece(kind, 8, 8, 8, 8, 0, 0, 0, 0); sb.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE; p.add_theme_stylebox_override("panel", sb); p.size = sz + Vector2(3, 4); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.add_child(p)
	if pin != "": var t := TextureRect.new(); t.texture = UIKit.kit("pin_" + pin); t.position = Vector2(roundf(sz.x / 2.0) - 5, -3); t.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.add_child(t)
static func words(c: Control, text: String, at: Vector2, sz: Vector2, look := "", fs := 0, wrap := false, al := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := UIKit.label(text, look, wrap); l.horizontal_alignment = al; l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if fs > 0: l.add_theme_font_size_override("font_size", fs)
	if wrap: l.add_theme_constant_override("line_spacing", -3)
	c.add_child(l); l.position = at; l.size = sz; l.custom_minimum_size = Vector2(sz.x, 0); return l
static func icon(c: Control, id: String, at: Vector2) -> void:
	var t := UIKit.icon_rect(id); c.add_child(t); t.position = at; t.size = Vector2(16, 16)
static func bar(c: Control, v: float, at: Vector2, w: float) -> void:
	var b := UIKit.bar("bar_xp", int(w), 6); b.value = clampf(v, 0.0, 1.0); c.add_child(b); b.position = at; b.size = Vector2(w, 6); b.mouse_filter = Control.MOUSE_FILTER_IGNORE

static func build(win) -> void:
	var st: Control = win.stage("board"); var ready: int = G.milestones().filter(func(m): return m.ready).size(); var x := 20.0
	for t in ["Today", "Milestones", "Sets", "Story"]:
		var on: bool = t == win.goal_tab; var w: float = {"Today": 51.0, "Milestones": 90.0 if ready > 0 else 78.0, "Sets": 42.0, "Story": 48.0}[t]; var b := Button.new(); b.text = t + ("  %d" % ready if t == "Milestones" and ready > 0 else ""); b.focus_mode = Control.FOCUS_NONE
		for s in ["normal", "hover", "pressed", "focus"]: b.add_theme_stylebox_override(s, UIKit.piece("sign_green" if on else ("sign_blue" if s != "hover" else "sign_red"), 6, 6, 6, 6, 2, 0, 2, 0))
		for c in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]: b.add_theme_color_override(c, UIKit.BRASS_HI if on else UIKit.CREAM)
		b.add_theme_font_override("font", DB.fonts["Jersey15-Regular"]); b.pressed.connect(func(): win.goal_tab = t; Sfx.play("ui_click", 0.7); win.rebuild()); UIKit.juice(b); win.put(b, Vector2(x, 32), Vector2(w, 22)); x += w + 3.0
	match String(win.goal_tab):
		"Today": _today(win)
		"Milestones": _miles(win)
		"Sets": _sets(win)
		_: _story(win)

static func _next(win, at: Vector2, sz: Vector2) -> void:
	## The letter that says what to do next.
	var c := pinned(win, "note", at, sz); var w := sz.x - 28.0; words(c, "What to do next", Vector2(14, 10), Vector2(w, 14), "Red", 13)
	if int(G.state.journal) >= DB.JOURNAL.size(): words(c, "The journal is finished", Vector2(14, 24), Vector2(w, 24), "Title", 20); words(c, "Keep exploring, and grow the shop.", Vector2(14, 52), Vector2(w, 60), "", 14, true); return
	var j: Array = DB.JOURNAL[int(G.state.journal)]; words(c, String(j[1]), Vector2(14, 24), Vector2(w, 24), "Title", 20 if String(j[1]).length() < 24 else 17); words(c, String(j[2]), Vector2(14, 52), Vector2(w, 74), "", 14, true)
	var line := ColorRect.new(); line.color = UIKit.LINE; c.add_child(line); line.position = Vector2(14, sz.y - 48); line.size = Vector2(w, 1); line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var r: Dictionary = G.goal_reward(int(G.state.journal)); words(c, "You get", Vector2(14, sz.y - 44), Vector2(60, 14), "Soft", 12); var fl := HFlowContainer.new(); fl.add_theme_constant_override("h_separation", 9); c.add_child(fl); fl.position = Vector2(14, sz.y - 30); fl.size = Vector2(w, 18); fl.tooltip_text = G.reward_words(r)
	for k in (r.get("items", {}) as Dictionary): var il := UIKit.icon_label(String(k), str(int(r.items[k])), "Strong"); il.tooltip_text = String(DB.ITEMS[k][0]) if DB.ITEMS.has(k) else String(k); il.mouse_filter = Control.MOUSE_FILTER_STOP; fl.add_child(il)
	if int(r.get("gold", 0)) > 0: fl.add_child(UIKit.icon_label("gold", "%s gold" % Coin.s(int(r.gold)), "Strong"))
	if int(r.get("rep", 0)) > 0: fl.add_child(UIKit.icon_label("star", "+%d" % int(r.rep), "Strong"))
	if int(r.get("xp", 0)) > 0: fl.add_child(UIKit.label("%d experience" % int(r.xp), "Strong"))
	if r.has("essence"): fl.add_child(UIKit.icon_label("essence", str(int(r.essence[1]) if r.essence is Array else int(r.essence)), "Strong"))

static func _today(win) -> void:
	var t := G.today(); _next(win, Vector2(24, 64), Vector2(226, 172))
	for i in mini(3, t.goals.size()):
		var g: Dictionary = t.goals[i]; var c := pinned(win, "note_photo", Vector2(264 + i * 122, 34 + [2, 8, 0][i]), Vector2(114, 120), "gold"); var hd := ColorRect.new(); hd.color = Color("1e6334") if g.done else Color("2b3e83"); c.add_child(hd); hd.position = Vector2(1, 1); hd.size = Vector2(112, 18); hd.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.move_child(hd, 1)
		words(c, "Done" if g.done else "Today", Vector2(8, 1), Vector2(44, 16), "LightStrong", 13); words(c, String(g.text), Vector2(8, 24), Vector2(100, 46), "Strong", 14, true)
		bar(c, float(g.prog) / float(g.n), Vector2(8, 74), 98); words(c, "Done" if g.done else (("%s of %s" % [Coin.s(min(int(g.prog), int(g.n))), Coin.s(int(g.n))]) if String(g.id) == "gold" else "%d of %d" % [min(int(g.prog), int(g.n)), int(g.n)]), Vector2(8, 80), Vector2(98, 14), "Green" if g.done else "Soft", 12)
		icon(c, "gold", Vector2(6, 98)); words(c, Coin.s(int(g.gold)), Vector2(24, 98), Vector2(30, 15), "Strong", 14); icon(c, "star", Vector2(56, 98)); words(c, "+%d" % int(g.rep), Vector2(74, 98), Vector2(34, 15), "Strong", 14); c.tooltip_text = "Reward: %s gold and %d reputation.\nNew goals every morning." % [Coin.s(int(g.gold)), int(g.rep)]
	_poster(win, Vector2(266, 168), Vector2(130, 178))
	var s := pinned(win, "note_mint", Vector2(412, 170), Vector2(212, 98), "blue"); words(s, "The shop today", Vector2(12, 7), Vector2(120, 16), "Strong", 15); var yd: Dictionary = G.state.get("yesterday", {})
	words(s, "Yesterday", Vector2(140, 9), Vector2(62, 14), "Soft", 12, false, HORIZONTAL_ALIGNMENT_RIGHT); var y := 25.0
	for r in [["Cards sold", str(int(t.sold)), str(int(yd.get("sold", 0)))], ["Gold earned", Coin.s(int(t.gold)), Coin.s(int(yd.get("gold", 0)))], ["Customers lost", str(int(t.lost)), str(int(yd.get("lost", 0)))], ["Reputation", "%+d" % int(t.rep), "%+d" % int(yd.get("rep", 0))]]:
		words(s, String(r[0]), Vector2(12, y), Vector2(90, 15), "", 13); words(s, String(r[1]), Vector2(96, y), Vector2(48, 15), "Strong", 14, false, HORIZONTAL_ALIGNMENT_RIGHT); words(s, String(r[2]) if not yd.is_empty() else "-", Vector2(150, y), Vector2(52, 15), "Soft", 13, false, HORIZONTAL_ALIGNMENT_RIGHT); y += 16.0
	# its name in town
	var rk := G.rep_rank(); var c2 := Control.new(); win.put(c2, Vector2(412, 284), Vector2(212, 58)); var p := Panel.new(); p.add_theme_stylebox_override("panel", UIKit.piece("ribbon_wide", 15, 5, 15, 7, 0, 0, 0, 0)); p.size = Vector2(212, 58); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; c2.add_child(p)
	var big := UIKit.big_icon("star", 24); c2.add_child(big); big.position = Vector2(20, 11); big.size = Vector2(24, 24); words(c2, String(DB.REP_RANKS[rk - 1][1]), Vector2(50, 7), Vector2(110, 17), "BigLight", 15); words(c2, "Rank %d of %d" % [rk, DB.REP_RANKS.size()], Vector2(120, 9), Vector2(74, 14), "Dim", 12, false, HORIZONTAL_ALIGNMENT_RIGHT)
	var lo: int = int(DB.REP_RANKS[rk - 1][0]); var hi: int = int(DB.REP_RANKS[rk][0]) if rk < DB.REP_RANKS.size() else lo + 1; var rb := UIKit.meter(144, 8); rb.add_theme_stylebox_override("fill", UIKit.bar_box(UIKit.BRASS)); rb.value = clampf(float(G.rep() - lo) / float(maxi(1, hi - lo)), 0.0, 1.0); c2.add_child(rb); rb.position = Vector2(50, 27); rb.size = Vector2(144, 8); rb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c2.tooltip_text = ("%d of %d reputation.\nNext: %s. %s" % [G.rep(), hi, String(DB.REP_RANKS[rk][1]), String(DB.REP_RANKS[rk][2])]) if rk < DB.REP_RANKS.size() else "The best-known shop there is."
	var no: int = G.orders().size(); var lt := pinned(win, "note", Vector2(24, 254), Vector2(226, 88), "gold"); icon(lt, "letter" if DB.icons.has("letter") else "book", Vector2(12, 10)); words(lt, "Your Letter Box", Vector2(34, 9), Vector2(180, 16), "Strong", 15)
	words(lt, "Special orders come from rank 2." if G.order_slots() == 0 else ("No special orders today." if no == 0 else ("1 special order is waiting. Collectors pay well for the exact card they want." if no == 1 else "%d special orders are waiting. Collectors pay well for the exact card they want." % no)), Vector2(12, 30), Vector2(202, 46), "", 14, true)

static func _poster(win, at: Vector2, sz: Vector2) -> void:
	## The next boss to go after, as it looks in the world: the first one, zone by zone, whose plans you do not have.
	var bid := ""
	for z in win.hud.world.order if win.hud != null and win.hud.world != null else DB.BIOMES:
		for q in BossBook.of_zone(String(z)):
			if bid == "" and not Plans.beaten(String(q)): bid = String(q)
	if bid == "": return
	var pg := BossBook.page(bid); var b := String(pg.zone); var id: String = String(DB.ISLE_BOSS[b]) if int(pg.rank) == 3 else String(pg.get("sp", G.zone_foe(b, "f2")))
	var seen: bool = G.town(b).get("found", false); var c := pinned(win, "note_kraft", at, sz); words(c, "WANTED", Vector2(8, 9), Vector2(sz.x - 16, 26), "Title", 24, false, HORIZONTAL_ALIGNMENT_CENTER)
	var fr := ColorRect.new(); fr.color = Color("30130a"); c.add_child(fr); fr.position = Vector2(12, 40); fr.size = Vector2(sz.x - 24, 82); fr.clip_contents = true; fr.mouse_filter = Control.MOUSE_FILTER_IGNORE; var sky := ColorRect.new(); sky.color = (DB.ZONE_COL[b] as Color).lerp(Color("f3e8cc"), 0.55); fr.add_child(sky); sky.position = Vector2(1, 1); sky.size = fr.size - Vector2(2, 2); sky.clip_contents = true; sky.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var z := int(DB.species[id].size); var tr := TextureRect.new(); tr.texture = DB.atlas("creatures/" + id, Rect2(0, 0, z, z)); tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; tr.mouse_filter = Control.MOUSE_FILTER_IGNORE; var bx: Array = DB.species[id].get("box", [0, 0, z, z]); tr.position = Vector2(roundf(sky.size.x / 2.0 - (float(bx[0]) + float(bx[2]) / 2.0)), minf(roundf(sky.size.y + 6.0 - (float(bx[1]) + float(bx[3]))), roundf(4.0 - float(bx[1])) if float(bx[3]) > 86.0 else 999.0)); sky.add_child(tr)
	if not seen: tr.modulate = Color(0.1, 0.06, 0.08)
	words(c, String(pg.name) if seen else "Not met yet", Vector2(6, 125), Vector2(sz.x - 12, 17), "Strong", 14, false, HORIZONTAL_ALIGNMENT_CENTER); words(c, String(DB.BIOME[b].name), Vector2(6, 140), Vector2(sz.x - 12, 15), "Soft", 12, false, HORIZONTAL_ALIGNMENT_CENTER)
	var plans := []
	for u in pg.gives: plans.append(Plans.name_of(String(u)))
	words(c, "Level %d" % G.rec_level(G.level_of(b) + 1), Vector2(6, 154), Vector2(sz.x - 12, 15), "Red", 13, false, HORIZONTAL_ALIGNMENT_CENTER); c.tooltip_text = "Beat it for%s its card." % ((" plans (%s) and" % ", ".join(plans)) if not plans.is_empty() else "")

static func _grid(win, cols: int, y: float) -> GridContainer:
	var g := GridContainer.new(); g.columns = cols; g.add_theme_constant_override("h_separation", 10); g.add_theme_constant_override("v_separation", 12); var m := MarginContainer.new(); m.add_theme_constant_override("margin_top", 6); m.add_theme_constant_override("margin_left", 3); m.add_child(g); win.put(UIKit.scroll(m, Vector2(606, 346 - y)), Vector2(20, y), Vector2(606, 346 - y)); return g

static func _miles(win) -> void:
	var ms := G.milestones(); ms.sort_custom(func(a, c): return int(a.ready) > int(c.ready)); var n: int = ms.filter(func(m): return m.ready).size()
	var ab := UIKit.button("Claim all for the shop", func(): Sfx.play("reward", 0.6) if int(G.claim_all_milestones().n) > 0 else Sfx.play("error"), "GoldButton"); ab.disabled = n == 0; ab.tooltip_text = "Rewards go to the shop."; win.put(ab, Vector2(478, 33), Vector2(146, 21)); var g := _grid(win, 3, 60)
	for m in ms:
		var c := Control.new(); c.custom_minimum_size = Vector2(190, 84); g.add_child(c); _sheet(c, "note_mint" if m.ready else "note", Vector2(188, 80), "gold" if m.ready else ("green" if int(m.next) < 0 else "blue"))
		words(c, String(m.name), Vector2(10, 7), Vector2(130, 16), "Strong", 14); words(c, "%d of %d" % [min(int(m.step) + 1, int(m.steps)), int(m.steps)], Vector2(130, 8), Vector2(48, 14), "Soft", 12, false, HORIZONTAL_ALIGNMENT_RIGHT); var gold: bool = String(m.id) == "earned"
		if int(m.next) < 0: words(c, "%s %s" % [Coin.s(m.value) if gold else str(int(m.value)), String(m.what)], Vector2(10, 24), Vector2(168, 30), "", 13, true); words(c, "Complete", Vector2(10, 58), Vector2(100, 15), "Green", 14); continue
		words(c, "%s of %s %s" % [Coin.s(min(int(m.value), int(m.next))) if gold else str(min(int(m.value), int(m.next))), Coin.s(int(m.next)) if gold else str(int(m.next)), String(m.what)], Vector2(10, 23), Vector2(170, 16), "", 13); BookHero._fit(c.get_child(c.get_child_count() - 1), 168.0); bar(c, float(m.value) / float(m.next), Vector2(10, 42), 168)
		icon(c, "gold", Vector2(8, 54)); words(c, Coin.s(int(m.gold)), Vector2(26, 54), Vector2(40, 15), "Strong", 13); icon(c, "star", Vector2(62, 54)); words(c, "+%d" % int(m.rep), Vector2(80, 54), Vector2(40, 15), "Strong", 13)
		if m.ready: var bt := UIKit.button("Claim", func(): Sfx.play("reward", 0.6) if G.claim_milestone(String(m.id)) else Sfx.play("error"), "GoldButton"); c.add_child(bt); bt.position = Vector2(122, 52); bt.size = Vector2(58, 20)

static func _sets(win) -> void:
	var top := pinned(win, "note_photo", Vector2(286, 28), Vector2(338, 34), ""); words(top, "Print two of each kind of creature in a zone. A finished set gives gold, 60 reputation, and +5% on that zone's cards.", Vector2(8, 2), Vector2(324, 30), "", 13, true); var g := _grid(win, 4, 68)
	for b in DB.BIOMES:
		var pr := G.set_progress(b); var done: bool = G.state.get("sets", []).has(b); var seen: bool = G.town(b).found; var c := Control.new(); c.custom_minimum_size = Vector2(140, 92); g.add_child(c); _sheet(c, "note_photo", Vector2(138, 88), "green" if done else "red")
		var ph := ColorRect.new(); ph.color = UIKit.NIGHT; c.add_child(ph); ph.position = Vector2(7, 7); ph.size = Vector2(124, 46); ph.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if ResourceLoader.exists("res://assets/cards/bg_%s.png" % b): var t := TextureRect.new(); var full := DB.t("cards/bg_" + String(b)); t.texture = DB.atlas("cards/bg_" + String(b), Rect2(0, maxf(0.0, full.get_height() * 0.5 - 22.0), mini(122, full.get_width()), 44)); c.add_child(t); t.position = Vector2(8, 8); t.size = Vector2(122, 44); t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; t.clip_contents = true; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; t.modulate = Color.WHITE if seen else Color(0.25, 0.22, 0.28)
		words(c, String(DB.BIOME[b].name) if seen else "Not yet visited", Vector2(7, 54), Vector2(124, 15), "Strong" if seen else "Soft", 13, false, HORIZONTAL_ALIGNMENT_CENTER); bar(c, float(pr[0]) / float(max(1, pr[1])), Vector2(8, 74), 78); words(c, "Complete" if done else "%d of %d" % [pr[0], pr[1]], Vector2(86, 69), Vector2(46, 14), "Green" if done else "Soft", 11, false, HORIZONTAL_ALIGNMENT_RIGHT)

static func _story(win) -> void:
	_next(win, Vector2(24, 66), Vector2(226, 172)); var done := pinned(win, "note_mint", Vector2(24, 256), Vector2(226, 88), "green"); var nj: int = mini(int(G.state.journal), DB.JOURNAL.size()); words(done, "Done so far: %d of %d" % [nj, DB.JOURNAL.size()], Vector2(12, 7), Vector2(200, 16), "Strong", 14); var dl := UIKit.vbox(0)
	for i in range(nj - 1, -1, -1): dl.add_child(UIKit.icon_label("check", String(DB.JOURNAL[i][1])))
	if nj == 0: dl.add_child(UIKit.label("Nothing yet.", "Soft"))
	var ds := UIKit.scroll(dl, Vector2(202, 54)); done.add_child(ds); ds.position = Vector2(12, 26); ds.size = Vector2(202, 54)
	var c := pinned(win, "note_photo", Vector2(268, 66), Vector2(170, 278), "blue"); words(c, G.state.town_name, Vector2(12, 8), Vector2(148, 20), "Title", 17); words(c, "A %s" % G.tier_name().to_lower(), Vector2(12, 27), Vector2(148, 15), "Soft", 13); var y := 48.0; var s: Dictionary = G.state.stats
	for r in [["Day", G.state.day], ["Shop appeal", int(G.prosperity())], ["Cards imbued", int(s.get("opened", 0))], ["Cards printed", s.pressed], ["Cards sold", s.sold], ["Gold earned", Coin.s(int(s.earned)) if s.earned is int or s.earned is float else s.earned], ["Essence collected", int(s.get("essence", 0))], ["Enemies beaten", s.kills], ["Bosses beaten", s.bosses], ["Chests opened", s.chests], ["Zones visited", G.discovered_count()], ["Relics", "%d of 12" % G.state.relics.size()]]:
		words(c, String(r[0]), Vector2(12, y), Vector2(100, 15), "", 13); words(c, str(r[1]), Vector2(98, y), Vector2(60, 15), "Strong", 13, false, HORIZONTAL_ALIGNMENT_RIGHT); y += 18.0
	var k := pinned(win, "note", Vector2(456, 66), Vector2(168, 278), "gold"); var v := UIKit.vbox(3); v.add_child(UIKit.label("Keys", "Title"))
	for r in [["WASD", "Move"], ["Left mouse", "Attack"], ["Right mouse", "Block"], ["Space", "Dash"], [G.key_name("interact"), "Use"], [G.key_name("potion"), "Potion"], [G.key_name("swap"), "Swap weapon"], [G.key_name("work"), "Work by hand"], [G.key_name("build"), "Decorate"], [G.key_name("shop"), "Shop"], [G.key_name("bag"), "Bag"], [G.key_name("cards"), "Cards"], [G.key_name("skills"), "Hero and skills"], [G.key_name("profs"), "Professions"], [G.key_name("journal"), "Goals"], [G.key_name("map"), "Map"]]: v.add_child(UIKit.kv(String(r[1]), String(r[0]), "Strong"))
	if not G.state.relics.is_empty():
		v.add_child(UIKit.label("Relics", "Title"))
		for rb in G.state.relics: v.add_child(UIKit.label("%s: %s" % [DB.RELICS[rb][0], DB.RELICS[rb][1]], "", true))
	var log: Array = G.state.get("tip_log", [])
	if not log.is_empty():
		v.add_child(UIKit.label("Tips so far", "Title"))
		for tp in log: v.add_child(UIKit.label(String(tp), "", true))
	var sc := UIKit.scroll(v, Vector2(146, 256)); k.add_child(sc); sc.position = Vector2(12, 12); sc.size = Vector2(146, 256)
