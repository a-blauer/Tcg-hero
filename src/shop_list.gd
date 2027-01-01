class_name ShopList
extends BuildList
## 2.1.3: what the lists of the shop's build menu show about the four kinds of things in them, whichever page they are on: a station ("smelter"), a better machine
## ("up:paper_mill:2"), a piece of decor ("d_fern") and a color or finish ("wall:brick").
var info_d := {}                         # the appeal of the shop as it stands, worked out once for the whole list
var out_n := {}                          # type -> how many of it are out
var why := {}                            # on the first page, why to build each station: the usual reason, or what is waiting for what it makes (StationGuide.wanted)

func again() -> void:
	info_d = G.appeal_info(); out_n = {}
	for b in G.state.buildings: out_n[String(b.type)] = int(out_n.get(String(b.type), 0)) + 1
	super.again()
func away() -> bool: return screen.town.placing != "" or not screen.sel.is_empty() or not screen.fitting.is_empty() or not Decor.trying.is_empty()      # out of the way while you place or try something
static func sort_of(id: String) -> String:
	if id.begins_with("up:"): return "up"
	if id.begins_with("set:"): return "set"
	if id.contains(":"): return "finish"
	return "piece" if Decor.is_decor(id) or BuildWindow.FLOORING.has(id) else "station"
static func up_of(id: String) -> Array: return [id.get_slice(":", 1), int(id.get_slice(":", 2))]
static func ready_(id: String) -> bool: return G.build_lock(id) == "" and (G.stored(id) > 0 or G.can_pay(DB.BUILDINGS[id].cost))
func adds(id: String) -> float: return float(DB.BUILDINGS[id].get("appeal", 0)) * Decor.copy_k(int(out_n.get(id, 0)))      # what one more of it would add, out front
func with_set(id: String) -> float:
	## The same, with what it does for its set.
	var th := String(DB.BUILDINGS[id].get("theme", "")); var n := int(info_d.sets.get(th, 0)); return adds(id) + (Decor.set_bonus(n + 1, th) - Decor.set_bonus(n, th) if th != "" and int(out_n.get(id, 0)) == 0 else 0.0)

func choose(id: String) -> void:
	match sort_of(id):
		"up": var u := up_of(id); screen.pick_up(u[0], u[1])
		"finish": screen.try_on(id.get_slice(":", 0), id.get_slice(":", 1))
		"set": DecorScreen.kind = "sets"; DecorScreen.theme_set = id.get_slice(":", 1); Sfx.play("ui_click", 0.7); screen.set_tab("decor") if DecorScreen.tab != "decor" else screen.refresh_tray()
		_: screen.pick(id)

# ------------------------------------------------------------------ what a row or a tile shows
func look(id: String) -> Dictionary:
	match sort_of(id):
		"up":
			var u := up_of(id); var made := int(Plans.kits().get(Plans.kit_key(u[0], u[1]), 0)) > 0; var c := Plans.cost(u[0], u[1]); var no := "" if made else lack(c)
			return {"tex": DB.fixture_tex(u[0], 0, u[1]), "back": Color("d4e4f0"), "name": Plans.title(u[0], u[1]), "line": "Better %s" % String(DB.BUILDINGS[u[0]].name), "fact": "Place it" if made else ("Can build" if no == "" else no), "fc": UIKit.GREEN if no == "" else UIKit.RED, "on": screen.fitting == u, "needs": [] if made else needs(c), "done": "Built. Click it, then the old one."}
		"set":
			var th := id.get_slice(":", 1); var n := int(info_d.sets.get(th, 0)); var nx: Array = Decor.next_tier(n, th); var some := Decor.CATALOG.keys().filter(func(k): return String(Decor.CATALOG[k].theme) == th)
			return {"tex": DB.fixture_tex(String(some[0]), 0, 1), "name": String(Decor.THEMES[th][0]), "line": "%d of %d pieces out" % [n, Decor.set_size(th)], "fact": "" if nx.is_empty() else "+%d at %d" % [int(nx[1]), int(nx[0])], "fc": UIKit.GREEN if n > 0 else UIKit.INK_SOFT, "edge": UIKit.snap(Color(Decor.THEMES[th][1]))}
		"finish":
			var part := id.get_slice(":", 0); var f := id.get_slice(":", 1); var now_ := DecorShelf.real(part) == f; var d := DecorShelf.gain(part, f)
			return {"swatch": [part, f], "name": String(DecorShelf._table(part)[f][0]), "line": DecorShelf.where_(part), "fact": "Yours" if now_ else DecorShelf.signed(d), "fc": UIKit.INK if now_ else (UIKit.GREEN if d > 0.0 else (UIKit.RED if d < 0.0 else UIKit.INK_SOFT)), "on": not Decor.trying.is_empty() and String(Decor.trying.part) == part and String(Decor.trying.id) == f or (Decor.trying.is_empty() and now_)}
		"piece":
			var d2: Dictionary = DB.BUILDINGS[id]; var pts := adds(id); var n2 := int(out_n.get(id, 0)); var st := G.stored(id); var th2 := String(d2.get("theme", "")); var q := {"tex": DB.fixture_tex(id, 0, 1), "name": String(d2.name), "line": screen._where(id), "dim": G.build_lock(id) != "", "on": screen.picked == id and screen.town.placing == id}
			q["fact"] = "+%s" % DecorShelf.num(pts) if int(d2.get("appeal", 0)) > 0 else ""; q["fc"] = UIKit.GREEN if pts > 0.0 else UIKit.INK_SOFT
			if st > 0: q["mark"] = "%d stored" % st if q.fact == "" else "x%d" % st; q["mc"] = UIKit.GREEN
			elif n2 > 0: q["mark"] = "%d out" % n2 if q.fact == "" or String(q.fact).length() < 4 else str(n2)
			if th2 != "" and Decor.is_decor(id): q["edge"] = UIKit.snap(Color(Decor.THEMES[th2][1]))
			return q
	var d3: Dictionary = DB.BUILDINGS[id]; var i: Dictionary = StationGuide.INFO.get(id, {}); var have := StationGuide.built(id); var no3 := lack(d3.cost)
	return {"tex": DB.fixture_tex(id, 0, 1), "name": String(d3.name), "line": String(why.get(id, i.get("short", ""))), "fact": "Have %d" % have if have > 0 else ("Can build" if no3 == "" else no3), "fc": UIKit.GREEN if have > 0 or no3 == "" else UIKit.RED, "dim": G.build_lock(id) != "", "on": screen.picked == id and screen.town.placing == id, "needs": needs(d3.cost)}

# ------------------------------------------------------------------ the card
func about(id: String) -> void:
	match sort_of(id):
		"up": _about_up(up_of(id)[0], up_of(id)[1])
		"set": _about_set(id.get_slice(":", 1))
		"finish": _about_finish(id.get_slice(":", 0), id.get_slice(":", 1))
		"piece": _about_piece(id)
		_: _about_station(id)
func _about_station(id: String) -> void:
	var d: Dictionary = DB.BUILDINGS[id]; var i: Dictionary = StationGuide.INFO.get(id, {}); var n := StationGuide.built(id)
	title(DB.fixture_tex(id, 0, 1), String(d.name), [[screen._where(id), "Caption"], ["You have %d" % n if n > 0 else "Not in your shop yet", "Green" if n > 0 else "Caption"]])
	tell(body, String(i.get("says", d.desc)))
	if not (i.get("in", []) as Array).is_empty(): goods("Uses", i["in"])
	if not (i.get("out", []) as Array).is_empty(): goods("Makes" if not (i.get("in", []) as Array).is_empty() else "Gives you", i["out"])
	if String(i.get("next", "")) != "": tell(body, String(i.next), "Caption", 11)
	if G.build_lock(id) != "": locked(G.build_lock_long(id)); return
	costs(d.cost)
func _about_up(type: String, n: int) -> void:
	## A better machine: what it replaces, what it does better, what it takes.
	var made := int(Plans.kits().get(Plans.kit_key(type, n), 0)) > 0; var old := Plans.places(type, n)
	title(DB.fixture_tex(type, 0, n), Plans.title(type, n), [["A better %s" % String(DB.BUILDINGS[type].name), "Caption"], ["Built and ready" if made else "", "Green"]]); tell(body, Plans.gain(type, n), "", 12)
	if not old.is_empty(): tell(body, "It replaces your %s. Everything inside stays, and so does whoever works there." % G.model_name(old[0]), "Caption", 11)
	if made: rule(); tell(body, "Click it, then click the station it replaces.", "Green", 12); return
	var l := Plans.lock(Plans.model_plan(type, n))
	if l != "": locked(l); return
	costs(Plans.cost(type, n), false, "You have everything. Click it to build it.")
func _about_piece(id: String) -> void:
	var d: Dictionary = DB.BUILDINGS[id]; var deco := Decor.is_decor(id); var n := int(out_n.get(id, 0)); var st := G.stored(id)
	title(DB.fixture_tex(id, 0, 1), String(d.name), [[screen._where(id), "Caption"], [", ".join((["%d out" % n] if n > 0 else []) + (["%d in storage" % st] if st > 0 else [])), "Green"]])
	if deco and int(d.get("appeal", 0)) > 0:
		var pts := adds(id); var ar := UIKit.hbox(4); body.add_child(ar); ar.add_child(UIKit.chip("+%s appeal" % DecorShelf.num(pts), "Good" if pts > 0.0 else ""))
		var says: String = "" if n == 0 else ("A second one counts for half." if n == 1 else "Only the first two of a piece count.")
		if says != "": tell(ar, says, "Caption" if n == 1 else "Red", 11, CARD_W - 84)
	var th := String(d.get("theme", ""))
	if deco and th != "":
		var have := int(info_d.sets.get(th, 0)); var nx: Array = Decor.next_tier(have, th); var line := "%s: %d of %d pieces out." % [String(Decor.THEMES[th][0]), have, Decor.set_size(th)]
		if not nx.is_empty(): line += " %d more for +%d appeal." % [int(nx[0]) - have, int(nx[1]) - int(Decor.set_bonus(have, th))]
		tell(body, line, "Caption", 11)
	if G.build_lock(id) != "": locked(G.build_lock_long(id)); return
	if st > 0: rule(); tell(body, "You have one in storage. Click it to place it for free.", "Green", 12); return
	costs(d.cost)
func _about_set(th: String) -> void:
	var n := int(info_d.sets.get(th, 0)); var nx: Array = Decor.next_tier(n, th); var some := Decor.CATALOG.keys().filter(func(k): return String(Decor.CATALOG[k].theme) == th); title(DB.fixture_tex(String(some[0]), 0, 1), String(Decor.THEMES[th][0]), [["A set of %d pieces" % Decor.set_size(th), "Caption"], ["%d out" % n, "Green" if n > 0 else "Caption"]])
	tell(body, "Different pieces of a set placed together add extra appeal: %s." % ", ".join(Decor.SET_TIERS.map(func(t): return "+%d for %d" % [int(t[1]), int(t[0])])), "", 12)
	if not nx.is_empty(): tell(body, "%d more for +%d appeal." % [int(nx[0]) - n, int(nx[1]) - int(Decor.set_bonus(n, th))], "Green", 12)
	rule(); tell(body, "Click it to see its pieces.", "Caption", 11)
func _about_finish(part: String, id: String) -> void:
	## 2.1.3: what a color adds is told against the one that is there now ("It's misleading that after painting walls, it still shows that painting other colors still adds appeal").
	var sw := DecorShelf.Swatch.new(); sw.part = part; sw.id = id; sw.custom_minimum_size = Vector2(60, 46); title(sw, String(DecorShelf._table(part)[id][0]), [[DecorShelf.where_(part), "Caption"]])
	if part == "awning" and not G.front_has("awning"): tell(body, "Your awning goes up with your second sign.", "Red", 11)
	if DecorShelf.real(part) == id: rule(); tell(body, "This is what you have now.", "Green", 12); return
	var d := DecorShelf.gain(part, id); var ar := UIKit.hbox(4); body.add_child(ar); ar.add_child(UIKit.chip("Same appeal" if is_zero_approx(d) else "%s appeal" % DecorShelf.signed(d), "Good" if d > 0.0 else ("Warn" if d < 0.0 else ""))); tell(ar, "than what you have now" if not is_zero_approx(d) else "as what you have now", "Caption", 11, CARD_W - 90)
	rule(); tell(body, "%s. Click it to see how it looks. You only pay when you confirm." % ("Free" if DecorShelf.is_free(part, id) else "Costs %s gold" % Coin.s(int(DecorShelf.price(part).gold))), "Caption", 11)
