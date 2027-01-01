class_name DigShelf
extends BuildList
## 2.1.3: what the build menu offers under the shop, a page for each tab (DigMenu), drawn and laid out as in the shop (BuildList). `screen` is the DigMenu.
const SHORT := {"torch": "Light to see and grow by", "lamp": "Lights up twice as far", "campfire": "Light, and warmth", "brazier": "A fire in an iron bowl", "shroom": "Light without a flame", "crystal": "The brightest light there is",
	"bed": "Plant seeds in it", "beam": "Holds up the roof", "keg": "Blows up rock", "earth": "Fills in an open tile", "rail": "A track for a cart", "cart": "Ride it on rails", "deck": "Boards over water or mud", "rope": "A way over a chasm", "cool": "Turns lava to rock", "rod": "Draws off lightning",
	"hatch": "Sends things to your shop", "digger": "Digs a straight tunnel", "drill": "Empties a deep lode", "helper": "Picks ripe garden beds"}
var why := {}                            # on the first page: why each thing is there
func b_() -> DigBuild: return screen.b
func page() -> String: return "dig:" + DigMenu.tab
func away() -> bool: return b_().hand != "" or not b_().carry.is_empty() or not b_().sel.is_empty()
func choose(id: String) -> void: b_().take_in_hand(id)

func fill() -> void:
	why = {}; var ids: Array = DigBuild.KINDS.filter(func(k): return String(k.tab) == DigMenu.tab and DigBuild.offered(k)).map(func(k): return String(k.id)); var shut_: Array = ids.filter(func(i): return DigBuild.shut(i) != ""); var open_: Array = ids.filter(func(i): return DigBuild.shut(i) == "")
	match DigMenu.tab:
		"next":
			var o := ideas()
			if o.is_empty(): say("Nothing is missing here. Look around, and dig on.")
			else: head("Build next"); for q in o: why[q[0]] = q[1]; row(String(q[0]), true)
			later(["digger", "drill", "helper"].filter(func(i): return DigBuild.shut(i) != ""), "Beat a boss for the plans")
		"garden":
			head("Garden"); row("bed"); var mine: Array = open_.filter(func(i): return i.begins_with("seed_") and G.have(i) > 0); var rest: Array = open_.filter(func(i): return i.begins_with("seed_") and G.have(i) <= 0)
			for g in [["For paper and ink", SEEDS_FIRST.slice(0, 6)], ["For silk and wood", SEEDS_FIRST.slice(6)], ["For cooking", mine.filter(func(i): return not SEEDS_FIRST.has(i))]]:      # (what each is for, and tiles once there are more than a few)
				var some: Array = (g[1] as Array).filter(func(i): return mine.has(i)); if some.is_empty(): continue
				head(String(g[0]))
				for i in some: (tile if mine.size() > 7 else row).call(i)
			later(rest, "Seeds you don't have")
		"floor", "decor": head("Floors" if DigMenu.tab == "floor" else "Decor"); for i in open_: tile(i)
		_:
			head({"light": "Lights", "work": "Tunnels", "mach": "Machines"}[DigMenu.tab]); for i in open_: row(i)
			later(shut_, "Beat a boss for the plans")

func how_many(id: String) -> int:
	## How many of it you could put down with what you have.
	var n := 9999; var c: Dictionary = DigBuild.kind_of(id).cost
	for k in c: n = mini(n, G.funds() / maxi(1, Coin.q(int(c[k]))) if k == "gold" else G.have(String(k)) / int(c[k]))
	return n
func look(id: String) -> Dictionary:
	var k := DigBuild.kind_of(id); var shut_ := DigBuild.shut(id); var n := how_many(id); var packed: bool = k.get("machine", false) and G.have("dig_" + id) > 0; var seed_ := id.begins_with("seed_"); var q := {"tex": b_()._icon(id), "name": String(k.name), "dim": shut_ != "" or (seed_ and G.have(id) <= 0), "on": b_().hand == id}
	q["line"] = why[id] if why.has(id) else (SHORT.get(id, "") if not seed_ else crop(id)); q["fact"] = "In your bag" if packed else ("x%d" % mini(n, 999) if n > 0 else (lack(k.cost, true) if not DigMenu.tab in ["floor", "decor"] else "x0")); q["fc"] = UIKit.GREEN if n > 0 else UIKit.RED
	if why.has(id): q["needs"] = needs(k.cost, true) if not packed else []; q["fact"] = "In your bag" if packed else ""; q["done"] = "Free to set down"
	return q
static func crop(id: String) -> String:
	var c := id.trim_prefix("seed_"); return "%d %s %s" % [int(DigBuild.CROPS[c]), String(DB.ITEMS[c][0]).to_lower(), "every other day" if DigBuild.SLOW.has(c) else "a day"]
func about(id: String) -> void:
	var k := DigBuild.kind_of(id); var out := built(id); title(b_()._icon(id), String(k.name), [["Lights %d tiles around it" % int(k.lit) if k.has("lit") else {"floor": "Laid tile by tile", "garden": "Goes on a floor, in the light" if id == "bed" else "Goes in a garden bed"}.get(String(k.tab), ""), "Caption"], ["%d on this layer" % out if out > 0 else "", "Green"]])
	tell(body, String(k.say), "", 13)
	if id.begins_with("seed_"):
		goods("Grows", [id.trim_prefix("seed_")])
		if G.have(id) <= 0: rule(); tell(body, "You have none. Plants you pick may leave some, and Hesper sells them on the square.", "Red", 11); return
		rule(); tell(body, "You have %d. Click them, then click a garden bed." % G.have(id), "Caption", 11); return
	if DigBuild.shut(id) != "": locked("Beat %s to get the plans." % String(BossBook.ALL[Plans.from(String(k.plan))].name)); return
	if k.get("machine", false) and G.have("dig_" + id) > 0: rule(); tell(body, "You have one in your bag. Click it to set it down for free.", "Green", 12); return
	costs(k.cost, true)
func built(id: String) -> int:
	var s := Dig.st()
	if id == "bed": return (s.beds as Dictionary).size()
	if DigBuild.kind_of(id).get("machine", false): return (s.get("mach", []) as Array).filter(func(m): return String(m.k) == id).size()
	if DigBuild.FLOORS.has(id): return 0
	return (s.put as Dictionary).values().count(id)

func ideas() -> Array:
	## What is worth building here now, and why, the most useful first: [[what, why], ...].
	var out := []; var b := b_(); var s := Dig.st(); var add := func(id: String, says: String) -> void: if DigBuild.shut(id) == "" and not out.any(func(q): return q[0] == id): out.append([id, says])
	if Dig.lv >= DigThemes.LAST: return [["torch", "It's dark down here."]]
	var g: Array = screen.garden(); var seeds: Array = DigBuild.KINDS.filter(func(k): return String(k.id).begins_with("seed_") and G.have(String(k.id)) > 0).map(func(k): return String(k.id)); var sown: Array = (s.beds as Dictionary).values().map(func(q): return "seed_" + String(q.k))
	seeds.sort_custom(func(a, c): return [1 if sown.has(a) else 0, SEEDS_FIRST.find(a) if SEEDS_FIRST.has(a) else 9] < [1 if sown.has(c) else 0, SEEDS_FIRST.find(c) if SEEDS_FIRST.has(c) else 9])
	var goal := String(DB.JOURNAL[int(G.state.journal)][0]) if int(G.state.journal) < DB.JOURNAL.size() else ""
	if int(g[4]) > 0 and not seeds.is_empty(): add.call(String(seeds[0]), "%s empty." % ("A garden bed is" if int(g[4]) == 1 else "%d garden beds are" % int(g[4])))
	if int(g[5]) > 0: add.call("torch", "A garden bed is too dark to grow.")
	if goal == "bed" or (int(g[2]) == 0 and Dig.lv == 0): add.call("bed", "Grow paper and ink down here.")
	elif int(g[4]) == 0 and seeds.any(func(q): return not sown.has(q)): add.call("bed", "You have seeds to plant.")
	if not b.lit(Dig.t_of(b.w.player.position)): add.call("torch", "It's dark where you stand.")
	var dg: Array = DANGER.get(String(DigThemes.of(Dig.lv).danger), []); if not dg.is_empty() and built(String(dg[0])) < 3: add.call(String(dg[0]), String(dg[1]))
	for id in ["digger", "drill", "helper"]:
		if G.have("dig_" + id) > 0: add.call(id, "Set it down where you need it.")
	if built("digger") == 0: add.call("digger", "Digs while you do other things.")
	if built("drill") == 0 and b.d.life.own.list.any(func(q): return String(q.kind) == "deeplode" and b.d.gen.caves[int(q.cave) - 1].known and b.d.life.own.left(q) > 0): add.call("drill", "You found a deep lode here.")
	if built("helper") == 0 and int(g[2]) >= 4: add.call("helper", "Picks your ripe beds for you.")
	if built("hatch") == 0 and (Dig.lv > 0 or b.d.lift_spot().distance_to(b.w.player.position) > 700.0): add.call("hatch", "Empty your bag from here.")
	if out.size() < 4 and int(G.state.stats.get("dug", 0)) > 400 and (s.get("rails", {}) as Dictionary).is_empty(): add.call("rail", "Long tunnels go faster by cart.")
	if out.size() < 4: add.call("bed", "More beds, more paper and ink."); add.call("torch", "Mark the way back with light."); add.call("beam", "Safer digging under a loose roof.") if String(DigThemes.of(Dig.lv).danger) in ["quake", "sand"] else add.call("lamp", "Lights up a whole cavern.")
	return out.slice(0, 5)
const SEEDS_FIRST := ["seed_woad", "seed_berries", "seed_marigold", "seed_fiber", "seed_madder", "seed_saffron", "seed_silkweed", "seed_wood"]
const DANGER := {"bramble": ["lamp", "Brambles only grow in the dark."], "water": ["deck", "Cross the water on boards."], "gas": ["shroom", "No flame, so gas can't catch fire."], "quake": ["beam", "Holds the roof when the ground shakes."], "sand": ["beam", "Holds back the loose sand."],
	"ghosts": ["lamp", "What lives here stays out of light."], "lava": ["cool", "Turns lava to rock you can walk on."], "lightning": ["rod", "Draws off the lightning."], "cold": ["campfire", "Stand by it to warm up."], "spores": ["shroom", "Light for the dark caverns."], "wasps": ["torch", "See the walls before you dig them."]}
