class_name Travel
## 1.14.0: how you get from one zone to the next. Something stands along the border of every zone past the first, and one tool gets you through it. The tools are
## bought with the shop's gold at Stride & Sole, one after another, and nothing else opens the way: no boss, no plans, no crafting.
## The shop pays once: G.state.travel is what has been paid for, and everyone who plays there may pick up one of each (G.state.player.travel is your own).
## "kind" is what stands in the way: "river", "cliff" and "lava" are ground nobody can walk on (World.BARRIER), and their tool builds a way over that stays;
## the others are drawn and kept by BorderLand, and let whoever has the tool walk through.
const TOOLS := {
	"forest": {"name": "Bramble Shears", "kind": "bramble", "what": "the Bramble Wall", "price": 800, "say": "Cuts a path through the brambles around Thornwood.", "stop": "The brambles are too thick to push through."},
	"autumn": {"name": "Wasp Smoker", "kind": "wasps", "what": "the Wasp Nests", "price": 1600, "say": "The smoke puts the wasps of Emberleaf Vale to sleep.", "stop": "The wasps won't let anyone past."},
	"coast": {"name": "Rope Bridge", "kind": "river", "what": "the Wide River", "price": 3000, "say": "Rope and planks. Build a bridge anywhere along the Wide River.", "stop": "The river is too wide and too fast to swim.", "verb": "Build a bridge", "built": "A rope bridge over the Wide River"},
	"swamp": {"name": "Mud Shoes", "kind": "mire", "what": "the Deep Mud", "price": 4500, "say": "Wide wooden shoes that keep you from sinking on the way to Mirefen.", "stop": "You'd sink in mud this deep."},
	"fungal": {"name": "Spore Mask", "kind": "spores", "what": "the Spore Clouds", "price": 6500, "say": "Lets you breathe in the spore clouds around Sporehollow.", "stop": "You can't breathe in there."},
	"steppe": {"name": "Climbing Rig", "kind": "cliff", "what": "the Sheer Cliffs", "price": 9000, "say": "Hang a rope ladder anywhere along the Sheer Cliffs.", "stop": "The cliffs are too steep to climb by hand.", "verb": "Hang a rope ladder", "built": "A rope ladder up the Sheer Cliffs"},
	"desert": {"name": "Storm Goggles", "kind": "sandstorm", "what": "the Sandstorm", "price": 12000, "say": "Keeps the sand out of your eyes on the way into Sunscar Dunes.", "stop": "You can't see a thing in that sandstorm."},
	"barrens": {"name": "Spirit Lantern", "kind": "ghosts", "what": "the Ghost Fog", "price": 17000, "say": "Its light keeps the ghosts of the Bone Barrens away from you.", "stop": "The ghosts in the fog turn you around."},
	"volcanic": {"name": "Cooling Charge", "kind": "lava", "what": "the Lava Flow", "price": 23000, "say": "Hardens lava. Make a path anywhere across the Lava Flow.", "stop": "Nobody can walk on lava.", "verb": "Cool the lava", "built": "A path of cooled lava across the flow"},
	"crystal": {"name": "Lightning Rod", "kind": "lightning", "what": "the Lightning Spires", "price": 31000, "say": "Catches the lightning at the edge of the Glimmer Highlands.", "stop": "Lightning strikes anything that steps between the spires."},
	"tundra": {"name": "Fur Coat", "kind": "blizzard", "what": "the Blizzard", "price": 42000, "say": "Warm enough for the blizzard that guards Frostreach.", "stop": "You'd freeze before you got through."}}
const BUILDS := {2: "coast", 5: "steppe", 8: "volcanic"}      # the borders where the tool builds a way over that everyone can use from then on, by the zone below each

static func shop() -> String: return String(DB.SHOPS["stable"].name)
static func tool_at(k: int) -> String: return String(DB.ZONE_ORDER[k + 1]) if k >= 0 and k + 1 < DB.ZONE_ORDER.size() else ""      # the zone past border k, whose tool it takes
static func name_of(z: String) -> String: return String(TOOLS[z].name)
static func price(z: String) -> int: return Coin.q(int(TOOLS[z].price))
static func icon(z: String, size := 24) -> Texture2D: return UIKit.sprite("travel%d" % size, z)
static func bought() -> Dictionary:
	if not G.state.has("travel"): G.state["travel"] = {}
	return G.state.travel
static func paid(z: String) -> bool: return not TOOLS.has(z) or bought().has(z)
static func own() -> Array:
	if not G.state.player.has("travel"): G.state.player["travel"] = []
	return G.state.player.travel
static func mine(z: String) -> bool: return not TOOLS.has(z) or own().has(z)
static func next() -> String:
	## The next tool to save for: the first zone nobody has paid the way into yet, or "".
	for z in DB.ZONE_ORDER: if not paid(String(z)): return String(z)
	return ""
static func waiting() -> Array:
	## Tools the shop has paid for that you have not picked up.
	return DB.ZONE_ORDER.filter(func(z): return TOOLS.has(z) and paid(String(z)) and not mine(String(z)))
static func share(z: String) -> float: return clampf(float(G.funds()) / maxf(1.0, float(price(z))), 0.0, 1.0)      # how much of its price the shop has
static func why(z: String) -> String:
	## Why it cannot be bought just now, or "".
	if paid(z): return "" if not mine(z) else "You have this."
	if next() != z: return "Buy the %s first." % name_of(next())
	if G.funds() < price(z): return "You need %s more gold." % Coin.s(price(z) - G.funds())
	return ""
static func buy(z: String) -> bool:
	## The shop pays for it, and you take yours. Everyone else is told theirs is waiting.
	if paid(z) or why(z) != "" or not G.pay({"gold": int(TOOLS[z].price)}): return false
	bought()[z] = int(G.state.day); G.state.stats["tools"] = int(G.state.stats.get("tools", 0)) + 1; claim(z); G.flag("tool"); G.changed.emit()
	Net.air_on(Net.SHOP); Net.show("news", Vector2.INF, ["The team bought %s. Pick up your own at %s." % [_a(z), shop()], "map"]); Net.air_off()      # to everyone else, wherever they are
	return true
static func claim(z: String) -> bool:
	if not paid(z) or mine(z): return false
	own().append(z); G.changed.emit(); return true
static func claim_all() -> int:
	var n := 0
	for z in waiting(): if claim(String(z)): n += 1
	return n
static func _a(z: String) -> String:
	var n := name_of(z); return ("the " if n.ends_with("s") else ("an " if n[0] in ["A", "E", "I", "O", "U"] else "a ")) + n
static func need_line(z: String) -> String:
	## What someone standing at the border without the tool is told.
	return "%s %s" % [String(TOOLS[z].stop), ("Your %s %s waiting at %s." % [name_of(z), "are" if name_of(z).ends_with("s") else "is", shop()]) if paid(z) else "Buy %s at %s (%s gold)." % [_a(z), shop(), Coin.s(price(z))]]

static func older(d: Dictionary) -> void:
	## A save from before the tools: the way into every zone it has been to, had the plans for, or carried the crafted thing for is paid, and everyone who played there has theirs.
	if d.has("travel"): return
	var got := {}; var far := 0; var un: Array = d.get("unlocks", []); var routes: Array = d.get("routes", [])
	for i in DB.ZONE_ORDER.size():
		var z := String(DB.ZONE_ORDER[i]); var tw = (d.get("towns", {}) as Dictionary).get(z, {})
		if tw is Dictionary and tw.get("found", false): far = maxi(far, i)
	for k in BUILDS:
		var held := false; var thing := String({2: "rope_bridge", 5: "climbing_rig", 8: "cooling_charge"}[k])
		for who in [d.get("player", {})] + (d.get("guests", {}) as Dictionary).values():
			if who is Dictionary and who.get("bag") is Dictionary and (who.bag.get("items") is Dictionary) and who.bag.items.has(thing): held = true; who.bag.items.erase(thing)
		if held or un.has("cross:%d" % k) or routes.has(String(DB.ZONE_ORDER[k])) or (d.get("crossings", []) as Array).any(func(c): return int(c.get("k", -1)) == k): far = maxi(far, k + 1)
		(d.get("items", {}) as Dictionary).erase(thing)
	for i in range(1, far + 1): got[String(DB.ZONE_ORDER[i])] = 1
	d["travel"] = got
	for who in [d.get("player", {})] + (d.get("guests", {}) as Dictionary).values(): if who is Dictionary: who["travel"] = got.keys()
