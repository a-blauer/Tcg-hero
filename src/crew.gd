class_name Crew
## 1.19.0: what the staff cost, and what becomes of them.
## Everyone on the staff (G.state.crew) is paid each working day, in the morning, out of the shop's gold and then out of the purse. Whoever cannot be paid stays
## home until they can. Days at work make somebody ready for a promotion (G.hand_level is over their rank), and nothing changes until you give it: it
## more than doubles their wage, makes them quicker and brings one upgrade of the three in its row of UPS. People on leave are in G.state.away: they cost nothing, do
## nothing and take no place on the staff, and they keep all they have.
## Somebody: {uid, name, look, hue, knack, post, day, xp (days at work), ups (upgrades chosen, one a promotion, in order), paid (the last day paid for), fed, was}

const MOST := 3                                # 1.26.0: how many can be on the staff at once. The shop is yours to run
const WAGES := [100, 250, 600, 1400, 3000]     # a day at each rank, in tenths: a promotion more than doubles it (1.26.0: there were up to twelve of them, at half this)
const ROOMS := {"cottage": 0.1, "townhouse": 0.1}      # what the Staff Lockers and the Staff Room add to everybody's speed
const QUICKER := 0.06                          # what each promotion adds to their speed
const LATE := 17.0                             # nobody comes in after this for the rest of a day they were not paid for in the morning
const IDLE := 6.0                              # seconds with nothing to do before a Helping hand looks for work elsewhere
const AT := {"counter": "At the counter", "station": "At a station", "any": "At any job"}
const UPS := [
	[{"id": "seller", "at": "counter", "name": "Good talker", "desc": "Gets 6% more for every card."},
		{"id": "quick", "at": "station", "name": "Fast hands", "desc": "Works 25% faster."},
		{"id": "frugal", "at": "any", "name": "Small appetite", "desc": "Never needs a meal."}],
	[{"id": "showman", "at": "counter", "name": "Showman", "desc": "10% more customers come in."},
		{"id": "thrifty", "at": "station", "name": "Thrifty", "desc": "1 batch in 4 uses no materials."},
		{"id": "mentor", "at": "any", "name": "Mentor", "desc": "Everyone else learns 50% faster."}],
	[{"id": "upsell", "at": "counter", "name": "Upseller", "desc": "1 customer in 5 buys another card."},
		{"id": "double", "at": "station", "name": "Big batches", "desc": "1 batch in 5 makes double."},
		{"id": "helper", "at": "any", "name": "Helping hand", "desc": "With nothing to do, works at an empty station."}],
	[{"id": "friend", "at": "counter", "name": "Collectors' friend", "desc": "Sells Rare and better cards at the full price."},
		{"id": "touch", "at": "station", "name": "Master's touch", "desc": "Works 25% faster. Cards come out one quality better."},
		{"id": "leader", "at": "any", "name": "Team leader", "desc": "Everyone else works 10% faster."}]]
const ONE := {"mentor": "Only one Mentor counts.", "leader": "Only one Team leader counts."}      # more of the same on the staff add nothing

static func up(id: String) -> Dictionary:
	for row in UPS:
		for u in row: if String(u.id) == id: return u
	return {}
static func ups(h: Dictionary) -> Array: return h.get("ups", [])
static func has(h, id: String) -> bool: return h != null and (h.get("ups", []) as Array).has(id)
static func rank(h: Dictionary) -> int: return clampi(1 + ups(h).size(), 1, WAGES.size())
static func title(h: Dictionary) -> String: return String(DB.HAND_TITLES[rank(h) - 1])
static func away() -> Array:
	if not G.state.has("away"): G.state["away"] = []
	return G.state.away
static func everyone() -> Array: return G.state.get("crew", []) + away()

# ------------------------------------------------------------------ wages
static func wage(h: Dictionary) -> int: return int(WAGES[rank(h) - 1])
static func bill() -> int:
	## What the whole staff costs each morning.
	var n := 0
	for h in G.state.get("crew", []): n += wage(h)
	return n
static func paid(h) -> bool: return h != null and int(h.get("paid", -1)) == int(G.state.day)      # and so they come in today
static func here(h) -> bool:
	## 2.0.1: in the shop just now: paid for today, and it is their shift (noon to 8). Whoever minds the counter stays until the last customer has been served.
	return paid(h) and (G.work_hours() or (G.closing and String(h.get("post", "")) == "counter"))
static func off_words(short := false) -> String:
	## Why the staff are not here, out of hours. "" while they are.
	if G.work_hours(): return ""
	if G.weekend(): return "Off until Monday" if short else "Your staff are off until Monday."
	var from := G.clock_text(DB.SHIFT_FROM).replace(":00", "")
	if G.hour() >= DB.DAY_START and G.hour() < DB.SHIFT_FROM: return "In at %s" % from if short else "Staff come in at %s." % from
	return "Gone home" if short else ("Staff have gone home. They come in at %s." % from if not G.weekend(int(G.state.day) + (1 if G.hour() >= DB.DAY_START else 0)) else "Staff have gone home until Monday.")
static func unpaid() -> Array: return G.state.get("crew", []).filter(func(h): return not paid(h))
static func owed() -> int:
	var n := 0
	for h in unpaid(): n += wage(h)
	return n
static func _in_turn() -> Array:
	## Who is paid first when there is not enough for all: whoever minds the counter, then the rest as they joined.
	var out: Array = G.state.crew.filter(func(h): return String(h.get("post", "")) == "counter")
	return out + G.state.crew.filter(func(h): return String(h.get("post", "")) != "counter")
static func _pay(v: int) -> void:
	## Wages come out of the shop's gold first. What it is short of comes out of the purse of whoever is paying.
	var from_shop := clampi(v, 0, maxi(0, int(G.state.gold))); G.state.gold -= from_shop
	if v > from_shop: G.state.player["purse"] = G.purse() - (v - from_shop)
static func _pay_all(purse_too: bool) -> Array:
	## Pays everyone not yet paid today that there is gold for. Returns who that was.
	var out := []
	for h in _in_turn():
		if paid(h) or (G.funds() if purse_too else int(G.state.gold)) < wage(h): continue
		_pay(wage(h)); h["paid"] = int(G.state.day); out.append(h)
	if not out.is_empty(): var t := G.today(); t["wages"] = int(t.get("wages", 0)) + out.reduce(func(n, h): return n + wage(h), 0); G.assign_workers(); G.changed.emit()
	return out
static func pay_day() -> void:
	## Six in the morning. 2.1.0: on a weekend they are off, and nothing is owed.
	if G.state.get("crew", []).is_empty(): return
	if G.weekend():
		for h in G.state.crew: h["paid"] = int(G.state.day)
		return
	var due := owed(); var got := _pay_all(true); var out := unpaid()
	if not got.is_empty(): G.news.emit("Wages: %s gold for %d staff." % [Coin.s(due - owed()), got.size()], "wages")
	if not out.is_empty(): G.news.emit("Not enough gold for wages. %s stay%s home." % [G.and_list(out.map(func(h): return String(h.name))) if out.size() < 4 else "%d staff" % out.size(), "s" if out.size() == 1 else ""], "wages")
static func late_pay() -> void:
	## Whoever stayed home unpaid is sent for as soon as the shop has taken enough, while there is still some of the day left to work.
	if G.hour() >= LATE or unpaid().is_empty(): return
	for h in _pay_all(false): G.news.emit("%s has been paid and is on the way in." % String(h.name), "wages")
static func pay_now() -> int:
	## The Pay button: whoever there is gold for, from the shop and the purse, at any hour.
	return _pay_all(true).size()

# ------------------------------------------------------------------ promotions
static func ready(h: Dictionary) -> bool: return rank(h) < WAGES.size() and G.hand_level(h) > rank(h)
static func fresh(h: Dictionary) -> bool: return ready(h) and int(h.get("shown", 0)) <= rank(h)      # ready, and you have not looked at the choice yet: you may be holding it back on purpose
static func waiting() -> int: return G.state.get("crew", []).filter(func(h): return fresh(h)).size()
static func row_of(r: int) -> Array: return UPS[r - 2] if r >= 2 and r - 2 < UPS.size() else []      # the three to choose from when somebody is raised to rank r
static func fits(h: Dictionary, kind: String) -> Array:
	## Why somebody is a good fit for a job: what they are good at of themselves, and the upgrades they have for it. Each a line to read.
	var out := []; var at := "counter" if kind == "counter" else "station"
	if G.knack_fits(h, kind): out.append("%s: %s" % [String(DB.KNACKS[h.knack].name), String(DB.KNACKS[h.knack].desc)])
	for id in ups(h): var u := up(String(id)); if String(u.get("at", "")) == at: out.append("%s: %s" % [String(u.name), String(u.desc)])
	return out
static func promote(h: Dictionary, id: String) -> bool:
	if not ready(h) or not row_of(rank(h) + 1).any(func(u): return String(u.id) == id): return false
	h["ups"] = ups(h) + [id]; h["glad"] = int(G.state.day); G.changed.emit(); return true
static func days_left(h: Dictionary, r := 0) -> int:
	## Days at work still needed before a promotion to rank r (the next, if none is named).
	if r == 0: r = rank(h) + 1
	if r > WAGES.size(): return 0
	return maxi(0, ceili((float(DB.HAND_STEPS[r - 1]) - float(h.get("xp", 0.0))) / learns(h) - 0.001))
static func learns(h: Dictionary) -> float:
	## How many days' experience a day's work gives them: more with a Staff Room, the Hall's school, or a Mentor on the staff.
	return G.learn_rate() * (1.5 if _other(h, "mentor", 1) else 1.0)      # what a day taught is counted the next morning
static func _other(h: Dictionary, id: String, ago := 0) -> bool:
	## Whether somebody else at work today (or that many days ago) has an upgrade that helps the rest.
	for x in G.state.get("crew", []):
		if not is_same(x, h) and has(x, id) and String(x.get("post", "")) != "" and int(x.get("paid", -1)) >= int(G.state.day) - ago: return true
	return false

# ------------------------------------------------------------------ what the upgrades do
static func speed(h: Dictionary) -> float:
	var rooms := 0.0
	for t in ROOMS: if G.has_building(String(t)): rooms += float(ROOMS[t])
	return 1.0 + rooms + QUICKER * (rank(h) - 1) + (0.25 if has(h, "quick") else 0.0) + (0.25 if has(h, "touch") else 0.0) + (0.1 if _other(h, "leader") else 0.0)
static func clerk() -> Variant:
	## Whoever is minding the counter now, or null.
	var h = G.hand_at("counter"); return h if here(h) else null
const CLERK_GETS := 0.88                        # of what a card is worth, whoever minds the counter gets this much by themselves
static func gain(card := {}) -> float:
	## What the clerk gets for a card, against what it is worth: some of the way on their own, all of it with the right knack or upgrade, and never more (2.3.0).
	var h = clerk()
	if h == null: return CLERK_GETS
	return minf(1.0, CLERK_GETS + (float(DB.KNACKS[h.knack].gain) if G.knack_fits(h, "counter") else 0.0) + (0.06 if has(h, "seller") else 0.0) + (1.0 if has(h, "friend") and int(card.get("v", 0)) >= 2 else 0.0))
static func one_more() -> bool: return has(clerk(), "upsell") and randf() < 0.2
static func crowd() -> float: return 0.1 if has(clerk(), "showman") else 0.0
static func thrift(h) -> bool: return has(h, "thrifty") and G.rng.randf() < 0.25
static func doubles(h) -> bool: return has(h, "double") and G.rng.randf() < 0.2
static func finer(h) -> float: return 1.0 if has(h, "touch") else 0.0      # added to the quality of what they print or cut

static var _idle := {}                         # name -> seconds with nothing to do
static func idle(h: Dictionary) -> bool:
	## Whether their own job has nothing for them just now.
	var p := String(h.get("post", ""))
	match p:
		"": return true
		"counter": return false
		"dock": return G.next_crate().is_empty()
		"line": return G.line_doing(h) == ""
	var b = G.station_of(p); return b == null or not b.get("on", true) or G.station_blocked(b) != ""
static func _line_work() -> bool:
	## Whether Card Production has a step to do at a machine nobody is at.
	var taken := {}
	for h in G.line_hands(): if int(h.get("at", 0)) != 0: taken[int(h.at)] = true
	return G.line_room() > 0 and not G._line_pick(taken).is_empty()
static func wanted_back(h: Dictionary) -> bool:
	## Whether the job a Helping hand left has something for them again.
	var home := String(h.get("home", ""))
	match home:
		"": return false
		"counter": return true
		"dock": return not G.next_crate().is_empty()
		"line": return _line_work()
	var b = G.station_of(home); return b != null and b.get("on", true) and G.station_blocked(b) == ""
static func _somewhere() -> String:
	## A station with work to do and nobody at it, or "".
	for p in G.posts():
		if p.b != null and p.b.get("on", true) and G.hand_at(String(p.id)) == null and G.station_blocked(p.b) == "": return String(p.id)
	return "line" if _line_work() else ""
static func helpers(dt: float) -> void:
	## A Helping hand with nothing to do goes where there is work and nobody to do it, and comes back once that is done (Game.task_step).
	for h in G.state.get("crew", []):
		if not has(h, "helper") or not here(h) or h.has("home"): continue
		var nm := String(h.name)
		if not idle(h): _idle.erase(nm); continue
		_idle[nm] = float(_idle.get(nm, 0.0)) + dt
		if float(_idle[nm]) < IDLE: continue
		_idle[nm] = 0.0; var p := _somewhere()
		if p != "" and p != String(h.get("post", "")): h["lent"] = true; G.send_to(h, p)

# ------------------------------------------------------------------ leave
static func put_on_leave(h: Dictionary) -> void:
	## Off the staff and out of the shop, with everything they know. Their job is remembered.
	if not G.state.crew.has(h): return
	h["was"] = String(h.get("home", h.get("post", ""))); h["post"] = ""
	for k in ["home", "lent", "idle_t", "at", "job", "pig", "what", "done"]: h.erase(k)
	G.state.crew.erase(h); away().append(h); G.assign_workers(); G.changed.emit()
static func back_costs(h: Dictionary) -> int: return 0 if paid(h) else wage(h)      # somebody paid this morning is not paid again
static func back_why(h: Dictionary) -> String:
	if G.hands() >= G.pop_cap(): return "You can have %d people on staff. Put somebody else on leave first." % MOST
	return "" if G.funds() >= back_costs(h) else "You need %s gold for today's wage." % Coin.s(back_costs(h))
static func call_back(h: Dictionary) -> bool:
	if not away().has(h) or back_why(h) != "": return false
	_pay(back_costs(h)); h["paid"] = int(G.state.day); away().erase(h); G.state.crew.append(h); var was := String(h.get("was", "")); h.erase("was")
	var free: bool = was != "" and G.posts().any(func(p): return String(p.id) == was) and (G.line_room() > 0 if was == "line" else G.hand_at(was) == null)
	h["post"] = was if free else G.best_post(h); G.assign_workers(); G.changed.emit(); return true
static func let_go(h: Dictionary) -> void:
	away().erase(h); G.dismiss(h)

# ------------------------------------------------------------------ older saves
static func fewer() -> void:
	## 1.26.0: a save with more than three on the staff keeps the three furthest along, the clerk among them, and the rest are on leave: nobody is lost.
	var l: Array = (G.state.get("crew", []) as Array).duplicate()
	if l.size() <= MOST: return
	l.sort_custom(func(a, b): return [rank(a), float(a.get("xp", 0.0))] > [rank(b), float(b.get("xp", 0.0))])
	var ck: Array = l.filter(func(h): return String(h.get("post", "")) == "counter")
	if not ck.is_empty(): l.erase(ck[0]); l.push_front(ck[0])
	for h in l.slice(MOST): put_on_leave(h)
static func one_room() -> Dictionary:
	## And one set of lockers and one Staff Room are enough: what the others cost comes back. Returns what that was.
	var back := {}
	for t in ROOMS:
		for b in G.state.buildings.filter(func(b): return b.type == t).slice(1):
			G.state.buildings.erase(b)
			for k in DB.BUILDINGS[t].cost: back[k] = int(back.get(k, 0)) + int(DB.BUILDINGS[t].cost[k])
	for k in back:
		if k == "gold": G.state.gold = int(G.state.gold) + Coin.q(int(back[k]))
		else: G.state.items[k] = G.count(String(k)) + int(back[k])
	return back
static func older() -> void:
	## A save from before 1.19.0: everyone starts on the lowest wage, and the promotions their days have earned are waiting for them. What somebody had
	## specialized in is one of the upgrades to choose now.
	for h in everyone(): if not h.has("uid"): h["uid"] = G.uid()      # playing together, two games tell people apart by it (Net._diff)
	if G.state.get("wages290", false): return
	G.state["wages290"] = true
	for h in G.state.get("crew", []): h["ups"] = []; h.erase("trade"); h["paid"] = int(G.state.day)
	if not G.state.get("crew", []).is_empty(): G.tip("wages", "Staff now earn a daily wage. Promote them on the Staff page to choose their upgrades.")
