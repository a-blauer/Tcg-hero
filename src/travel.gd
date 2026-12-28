class_name Travel
## 1.14.0: how you get from one zone to the next. Something stands along the border of every zone past the first, and one tool gets you through it, and nothing
## else opens the way: no boss, no plans, no crafting. 1.24.0: a tool is won, not bought: somebody at the Gilded Hand plays for each, one after another (ToolDuel).
## G.state.travel is what has been won ({zone: the day}); it is everyone's who plays in this shop from that moment on.
## "kind" is what stands in the way: "river", "cliff" and "lava" are ground nobody can walk on (World.BARRIER), and their tool builds a way over that stays;
## the others are drawn and kept by BorderLand, and let whoever has the tool walk through.
const TOOLS := {
	"forest": {"name": "Bramble Shears", "kind": "bramble", "what": "the Bramble Wall", "price": 800, "say": "Cuts a path through the brambles around Thornwood.", "stop": "The brambles are too thick to push through."},
	"autumn": {"name": "Wasp Smoker", "kind": "wasps", "what": "the Wasp Nests", "price": 1600, "say": "The smoke puts the wasps of Emberleaf Vale to sleep.", "stop": "The wasps won't let anyone past."},
	"coast": {"name": "Rope Bridge", "kind": "river", "what": "the Wide River", "price": 3000, "say": "Build a bridge anywhere along the Wide River.", "stop": "The river is too wide and too fast to swim.", "verb": "Build a bridge", "built": "A rope bridge over the Wide River"},
	"swamp": {"name": "Mud Shoes", "kind": "mire", "what": "the Deep Mud", "price": 4500, "say": "Wide wooden shoes that keep you from sinking.", "stop": "You'd sink in mud this deep."},
	"fungal": {"name": "Spore Mask", "kind": "spores", "what": "the Spore Clouds", "price": 6500, "say": "Lets you breathe in the spore clouds around Sporehollow.", "stop": "You can't breathe in there."},
	"steppe": {"name": "Climbing Rig", "kind": "cliff", "what": "the Sheer Cliffs", "price": 9000, "say": "Hang a rope ladder anywhere along the Sheer Cliffs.", "stop": "The cliffs are too steep to climb by hand.", "verb": "Hang a rope ladder", "built": "A rope ladder up the Sheer Cliffs"},
	"desert": {"name": "Storm Goggles", "kind": "sandstorm", "what": "the Sandstorm", "price": 12000, "say": "They keep the sand out of your eyes.", "stop": "You can't see a thing in that sandstorm."},
	"barrens": {"name": "Spirit Lantern", "kind": "ghosts", "what": "the Ghost Fog", "price": 17000, "say": "Its light keeps the ghosts away from you.", "stop": "The ghosts in the fog turn you around."},
	"volcanic": {"name": "Cooling Charge", "kind": "lava", "what": "the Lava Flow", "price": 23000, "say": "Hardens lava. Make a path anywhere across the Lava Flow.", "stop": "Nobody can walk on lava.", "verb": "Cool the lava", "built": "A path of cooled lava across the flow"},
	"crystal": {"name": "Lightning Rod", "kind": "lightning", "what": "the Lightning Spires", "price": 31000, "say": "Catches the lightning, so it doesn't hit you.", "stop": "Lightning strikes anything that steps between the spires."},
	"tundra": {"name": "Fur Coat", "kind": "blizzard", "what": "the Blizzard", "price": 42000, "say": "Warm enough for the blizzard that guards Frostreach.", "stop": "You'd freeze before you got through."}}
const BUILDS := {2: "coast", 5: "steppe", 8: "volcanic"}      # the borders where the tool builds a way over that everyone can use from then on, by the zone below each

static func shop() -> String: return String(DB.SHOPS["stable"].name)
static func tool_at(k: int) -> String: return String(DB.ZONE_ORDER[k + 1]) if k >= 0 and k + 1 < DB.ZONE_ORDER.size() else ""      # the zone past border k, whose tool it takes
static func name_of(z: String) -> String: return String(TOOLS[z].name)
static func price(z: String) -> int: return Coin.q(int(TOOLS[z].price))
static func icon(z: String, size := 24) -> Texture2D: return UIKit.sprite("travel%d" % size, z)
static func won() -> Dictionary:
	if not G.state.has("travel"): G.state["travel"] = {}
	return G.state.travel
static func mine(z: String) -> bool: return not TOOLS.has(z) or won().has(z)      # 1.24.0: once it is won everyone has it; until then each hero had to pick up one of their own
static func next() -> String:
	## The next tool to win: the first zone nobody has opened the way into yet, or "".
	for z in DB.ZONE_ORDER: if not mine(String(z)): return String(z)
	return ""
static func share(z: String) -> float: return clampf(float(G.funds()) / maxf(1.0, float(price(z))), 0.0, 1.0)      # how much of the buy-in the shop has
static func win(z: String) -> bool:
	## Its owner has been beaten: from now on everyone who plays here has one. The others are told, wherever they are. False if someone else won it first.
	if mine(z): return false
	won()[z] = int(G.state.day); G.state.stats["tools"] = int(G.state.stats.get("tools", 0)) + 1; G.flag("tool"); G.changed.emit()
	Net.air_on(Net.SHOP); Net.show("news", Vector2.INF, ["%s beat %s. You have the %s now, too." % [Net.my_name, ToolDuel.who(z), name_of(z)], "map"]); Net.air_off()
	return true
static func plural(z: String) -> bool: return name_of(z).ends_with("s")
static func need_line(z: String) -> String:
	## What someone standing at the border without the tool is told.
	var nx := next(); return "%s %s" % [String(TOOLS[z].stop), "Beat %s at the %s to win the %s." % [ToolDuel.who(nx), ToolDuel.place().trim_prefix("The "), name_of(nx)]]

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
