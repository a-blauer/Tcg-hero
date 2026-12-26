class_name Loads
## 1.15.0: what is loaded into a machine. The Paper Vat, the Ink Mill, the Restoration Table and every station with recipes hold materials of their own:
## you load them from the shop's stock, as much as you like (LoadWindow), and whoever works there uses only that. The rest of the stock is yours.
## In the building: b.loaded {material: how many} and b.topup {row: batches}: topped up to that much from the stock whenever it runs dry.
## Working by hand takes what is in the machine first and then the stock. A row is one thing a machine can be loaded with: {"key", "uses", "makes"},
## one batch of each; the Ink Mill has a row for each pigment (its key), the others have one, key "".

static func loads(b: Dictionary) -> bool: return DB.BUILDINGS.has(String(b.get("type", ""))) and String(DB.BUILDINGS[b.type].kind) in ["paper", "ink", "recipe", "restore"]
static func _kind(b: Dictionary) -> String: return String(DB.BUILDINGS[b.type].kind)
static func inside(b: Dictionary) -> Dictionary:
	if not b.has("loaded"): b["loaded"] = {}
	return b.loaded
static func n(b: Dictionary, id: String) -> int: return int((b.get("loaded", {}) as Dictionary).get(id, 0))
static func total(id: String) -> int:
	## How many of a thing are in all the machines together.
	var t := 0
	for b in G.state.get("buildings", []): t += n(b, id)
	return t

static func row(b: Dictionary, key := "") -> Dictionary:
	match _kind(b):
		"paper": return {"key": "", "uses": G.paper_use(b), "makes": {"paper": 1}}
		"ink": return {"key": key, "uses": {key: 1}, "makes": {String(DB.PIGMENT[key][0]): G.ink_yield(key, b)}}
		"restore": return {"key": "", "uses": G.restore_cost(), "makes": {}}
	var rc: Array = DB.BUILDINGS[b.type].recipes; var r: Dictionary = rc[clampi(int(b.get("recipe", 0)), 0, rc.size() - 1)]
	return {"key": "", "uses": r["in"], "makes": r.out}
static func rows(b: Dictionary, stock := true) -> Array:
	## Everything it can be loaded with now; with stock false, only what is in it already.
	if _kind(b) != "ink": return [row(b)]
	var ps: Array = DB.PIGMENT.keys().filter(func(p): return n(b, p) > 0 or (stock and (G.count(p) > 0 or (b.get("topup", {}) as Dictionary).has(p))))
	ps.sort_custom(func(x, y): return DB.INKS.find(DB.PIGMENT[x][0]) * 100 + int(DB.PIGMENT[x][1]) < DB.INKS.find(DB.PIGMENT[y][0]) * 100 + int(DB.PIGMENT[y][1]))
	return ps.map(func(p): return row(b, String(p)))
static func batches(b: Dictionary, key := "") -> int:
	## How many batches of a row are in it.
	var k := 1 << 30; var u: Dictionary = row(b, key).uses
	for id in u: k = mini(k, n(b, id) / maxi(1, int(u[id])))
	return k
static func most(b: Dictionary, key := "") -> int:
	## The most batches of a row it could hold just now: what is in it and in the stock, and no more of anything than the stock itself has room for.
	var k := 1 << 30; var u: Dictionary = row(b, key).uses
	for id in u: k = mini(k, mini(n(b, id) + G.count(id), G.item_cap()) / maxi(1, int(u[id])))
	return maxi(k, batches(b, key))
static func empty(b: Dictionary) -> bool: return loads(b) and rows(b, false).all(func(r): return batches(b, String(r.key)) < 1)

static func put(b: Dictionary, key: String, k: int) -> void:
	## Fills it to k batches of a row, or takes what is over back out into the stock.
	k = clampi(k, 0, most(b, key)); var u: Dictionary = row(b, key).uses
	for id in u:
		var d: int = mini(k * int(u[id]) - n(b, id), G.count(id)); inside(b)[id] = n(b, id) + d; G.state.items[id] = G.count(id) - d
	G.changed.emit()
static func keep_full(b: Dictionary, key: String, k: int) -> void:
	## Top a row up to k batches from the stock each time it runs dry; 0 turns that off.
	if not b.has("topup"): b["topup"] = {}
	if k > 0: b.topup[key] = k
	else: b.topup.erase(key)
	G.changed.emit()
static func top_up(b: Dictionary) -> void:
	for key in b.get("topup", {}):
		if batches(b, String(key)) < 1 and most(b, String(key)) > 0: put(b, String(key), int(b.topup[key]))
static func put_back(b: Dictionary, but := []) -> void:
	## Everything in it goes back in the stock, but for the materials named.
	for id in inside(b).keys():
		if not but.has(id): G.state.items[id] = G.count(id) + n(b, id); b.loaded[id] = 0      # kept at 0: two games add up what each of them changed
	G.changed.emit()
static func choose(b: Dictionary, recipe: int) -> void:
	## Sets what a station makes. What was loaded for something else goes back in the stock.
	b["recipe"] = recipe; b["prog"] = 0.0; b.erase("topup"); put_back(b, row(b).uses.keys())

static func can(b: Dictionary, cost: Dictionary) -> bool:
	## Whether a cost can be met at this station: by staff (G.by_staff) from what is loaded, by you from that and the stock.
	if not loads(b): return G.can_pay(cost)
	for id in cost: if n(b, id) + (0 if G.by_staff else G.count(id)) < int(cost[id]): return false
	return true
static func pay(b: Dictionary, cost: Dictionary) -> bool:
	if not loads(b): return G.pay(cost)
	if not can(b, cost): return false
	for id in cost:
		var m: int = mini(n(b, id), int(cost[id]))
		if m > 0: inside(b)[id] = n(b, id) - m
		if m < int(cost[id]): G.state.items[id] = G.count(id) - (int(cost[id]) - m)
	if G.by_staff: _ran_dry(b)
	G.changed.emit(); return true
static func _ran_dry(b: Dictionary) -> void:
	## Says so when staff use up the last of it and nothing will fill it again.
	top_up(b)
	if empty(b): G.news.emit("The %s is empty. Load it to keep your staff working." % String(DB.BUILDINGS[b.type].name), "hammer")

static func pig(b: Dictionary, ink := "") -> String:
	## The loaded pigment staff grind next: for one ink, or for whichever you have least of. The poorest that makes it goes first.
	var best := ""; var low := 1 << 30
	for p in inside(b):
		if n(b, p) <= 0 or not DB.PIGMENT.has(p): continue
		var k := String(DB.PIGMENT[p][0]); var c := G.count(k)
		if (ink != "" and k != ink) or c >= G.item_cap(): continue
		var at: int = c * 100 + int(DB.PIGMENT[p][1]) + (50 if G._wanted_elsewhere(String(p)) else 0)      # and coal, which steel needs too, after soot
		if at < low: low = at; best = String(p)
	return best

static func what(b: Dictionary) -> String:
	## What it is loaded with, in a few words: "ore and coal", "pigment".
	if _kind(b) == "ink": return "pigment"
	return G.and_list(row(b).uses.keys().map(func(id): return String(DB.ITEMS[id][0]).to_lower()))
static func short_of(b: Dictionary) -> String:
	## The first thing there is not enough of in the stock to load one batch, or "" if it could be loaded.
	if _kind(b) == "ink": return "" if not rows(b).is_empty() else "pigment"
	var u: Dictionary = row(b).uses
	for id in u: if n(b, id) + G.count(id) < int(u[id]): return String(DB.ITEMS[id][0]).to_lower()
	return ""
static func empty_words(b: Dictionary) -> String:
	return "Nothing loaded. Load %s%s." % [what(b), "" if _kind(b) != "ink" and row(b).uses.size() > 2 else " to get it going"] if short_of(b) == "" else "Nothing loaded, and not enough %s in stock." % short_of(b)
static func manned(b: Dictionary) -> bool: return b.get("on", true) and (G.has_fit(b, "hopper") or G.hand_at(str(int(b.uid))) != null or (G.on_line(b) and not G.line_hands().is_empty()))
static func waiting() -> Array:
	## The machines with staff to work them and nothing in them, that could be loaded now.
	return G.state.get("buildings", []).filter(func(b): return loads(b) and manned(b) and empty(b) and short_of(b) == "" and (_kind(b) != "restore" or not G.to_restore().is_empty()))

static func older() -> void:
	## A save from before 1.15.0: every machine somebody works starts with twenty batches in it. Coal and the like are not put in for ink.
	if G.state.get("loads250", false): return
	G.state["loads250"] = true
	for b in G.state.get("buildings", []):
		if not loads(b) or not manned(b): continue
		for r in rows(b): if r.key == "" or not G._wanted_elsewhere(String(r.key)): put(b, String(r.key), mini(20, most(b, String(r.key))))
	if not G.state.get("crew", []).is_empty(): G.tip("loads", "Staff now use only what you load into their machines. Yours start with some loaded.")
