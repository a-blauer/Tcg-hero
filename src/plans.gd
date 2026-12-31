class_name Plans
## 1.7.0: plans. Every boss (BossBook) carries some; beat it, pick them up, and you know how to make what they show, for good. A plan is written
## as a short word: a station's id; "model:paper_mill:2" (the next machine in a line); "kit:2" (the better version of every other station);
## "gear:3" (weapons and armor of a grade); "tools:1". (1.14.0: the way to the next zone is bought in town now: Travel.) What you know is kept in G.state.unlocks.
## 1.16.0: stations and machines are opened by the shop's rank now (Ranks). A boss gives the plans of weapons, armor or tools, its trophy for the Grand
## Card Hall ("trophy:<zone>", the lords), or an essence of a rare kind ("essence:<strength>").
static func known(p: String) -> bool: return p.begins_with("tools:") or (G.state.get("unlocks", []) as Array).has(p) or (Ranks.of(p) > 0 and Ranks.top() >= Ranks.of(p))
static func from(p: String) -> String:
	## Which boss carries it, or "".
	for id in BossBook.ALL:
		if (BossBook.ALL[id].gives as Array).has(p): return String(id)
	return ""
static func model_plan(type: String, n: int) -> String: return "model:%s:%d" % [type, n] if DB.MODELS.has(type) else "kit:%d" % n
static func gear_plan(g: int) -> String: return "gear:%d" % g
static func name_of(p: String) -> String:
	var q := p.split(":")
	match q[0]:
		"model": return String(DB.MODELS[q[1]][int(q[2]) - 1])
		"kit": return "%s stations" % ["", "", "Sturdy", "Master's"][int(q[1])]
		"gear": return "%s weapons and armor" % String(DB.GEAR_TIER[int(q[1])])
		"tools": return String(DB.TOOLS[int(q[1])].name)
		"trophy": return Trophy.name_of(q[1])
		"dig": return String(DigBuild.kind_of(q[1]).name)
		"essence": return G.essence_name("", int(q[1]))
	return String(DB.BUILDINGS[p].name) if DB.BUILDINGS.has(p) else p
static func says(p: String) -> String:
	## What it is good for, and where it is made.
	var q := p.split(":")
	match q[0]:
		"model": return "A better %s. Build it from the build menu (%s)." % [String(DB.BUILDINGS[q[1]].name), G.key_name("build")]
		"kit": return "A better version of every station that isn't used to make cards."
		"gear": return "Make them at your Crafting Table."
		"tools": return "Upgrades your axe and pickaxe at the Crafting Table."
		"dig": return "%s Build it underground (%s)." % [String(DigBuild.kind_of(q[1]).say), G.key_name("build")]
		"trophy": return "The Grand Card Hall needs it for %s." % String(Trophy.stage(q[1]).name).replace("The ", "the ")
		"essence": return "Teaches you a new %s card at the Essence Altar." % String(DB.ESSENCE[clampi(int(q[1]), 1, 5)])
	var i: Dictionary = StationGuide.INFO.get(p, {}); return String(i.get("short", "Unlocked for your shop")) + ". Find it in the build menu (%s)." % G.key_name("build")
static func icon_of(p: String) -> Texture2D:
	var q := p.split(":")
	match q[0]:
		"model": return DB.fixture_tex(q[1], 0, int(q[2]))
		"kit": return DB.icon("hammer")
		"gear": return DB.icon("w_sword_%d" % int(q[1]))
		"tools": return DB.icon("ingot" if int(q[1]) == 0 else ["ingot", "steel", "mithril", "adamant"][int(q[1])])
		"trophy": return Trophy.icon(q[1], 48)
		"dig": return DigThings.thing_tex("dg_" + q[1])
		"essence": return UIKit.kit("jar_%d" % int(q[1]))
	return DB.fixture_tex(p, 0, 1) if DB.BUILDINGS.has(p) else DB.icon("hammer")
static func where(p: String) -> String:
	## "Chief Nettlegrin in Greenmeadow", or "" for something no boss carries.
	var id := from(p); return "" if id == "" else "%s in %s" % [String(BossBook.ALL[id].name), String(DB.BIOME[id.get_slice("_", 0)].name)]
static func lock(p: String) -> String:
	## Why it cannot be made yet, in a sentence, or "".
	if known(p): return ""
	return Ranks.lock(p) if Ranks.of(p) > 0 else ("%s has the plans for this." % where(p) if from(p) != "" else "")
static func learn(boss: String) -> Array:
	## What a boss gives is yours: plans and trophies for the shop, essence for whoever picks it up. Once only. Returns what is new.
	var un: Array = (G.state.get("unlocks", []) as Array).duplicate(); var got := []
	for p in BossBook.ALL[boss].gives:
		if String(p).begins_with("essence:"):
			if beaten(boss): continue
			got.append(String(p)); var g := int(String(p).get_slice(":", 1))
			if not G.add_essence(G.ESS, g): G.state.packs.append({"b": G.ESS, "g": g})      # with a full bag it goes to the shop
		elif not un.has(p): un.append(p); got.append(String(p))
	G.state["unlocks"] = un
	if not beaten(boss):
		if not G.state.has("beat"): G.state["beat"] = {}
		G.state.beat[boss] = true; G.state["last_boss"] = String(BossBook.ALL[boss].name); G.state["last_boss_day"] = int(G.state.day)      # 2.1.0: customers have heard about it
	if not got.is_empty(): G.changed.emit()
	return got
static func due() -> Array:
	## Bosses whose plans have been dropped and not yet picked up.
	if not G.state.has("plans_due"): G.state["plans_due"] = []
	return G.state.plans_due
static func drop(world, boss: String, at: Vector2) -> void:
	## The plans fall where the boss fell. If they are left lying, they are yours all the same (settle).
	if beaten(boss): return
	if not due().has(boss): due().append(boss)
	world.drop_item("plans", at, {"boss": boss})
static func take(boss: String, hud = null) -> void:
	due().erase(boss); var got := learn(boss)
	if got.is_empty(): return
	Net.air_on(Net.SHOP); Net.show("plans", Vector2.INF, [got])        # 1.9.0: the plans are the shop's, and everyone sees what was found
	if hud != null: found(hud, got)
	var plans := got.filter(func(p): return not (p.begins_with("trophy:") or p.begins_with("essence:"))); var rest := got.filter(func(p): return not plans.has(p))
	if not plans.is_empty(): G.news.emit("You learned: %s." % ", ".join(plans.map(func(p): return name_of(p))), "hammer")
	if not rest.is_empty(): G.news.emit("%s left you: %s." % [String(BossBook.ALL[boss].name), ", ".join(rest.map(func(p): return name_of(p)))], "star")
	Net.air_off(); G.flag("")                                         # (the goal at the left may be to beat this one)
static func found(hud, got: Array) -> void:
		for p in got:
			var q := String(p).get_slice(":", 0); var col := Color("ffd24a") if q == "trophy" else (DB.ESSENCE_COL[clampi(int(String(p).get_slice(":", 1)), 1, 5)] as Color if q == "essence" else Color("7ac0ff"))
			hud.treasure.show_find({"tex": icon_of(p), "name": name_of(p) if q in ["trophy", "essence"] else "Plans: %s" % name_of(p), "sub": says(p), "col": col, "tier": 5})
static func settle(hud = null) -> void: for b in due().duplicate(): take(String(b), hud)
static func beaten(boss: String) -> bool: return (G.state.get("beat", {}) as Dictionary).has(boss)      # whether what it gives has been taken
static func carry_over() -> void:
	## A save from before the plans: whatever it had built, wore, or could already have made stays known, and every zone already beaten gives all of its plans.
	if G.state.has("plans17"): return
	G.state["plans17"] = true; var un: Array = (G.state.get("unlocks", []) as Array).duplicate(); var add := func(p: String) -> void: if not un.has(p): un.append(p)
	if int(G.state.get("day", 1)) <= 1 and (G.state.get("routes", []) as Array).is_empty() and int(G.state.player.get("level", 1)) <= 1: return      # a new game starts with nothing
	for z in G.state.get("routes", []):
		for id in BossBook.of_zone(String(z)):
			for p in Ranks.WAS_TAUGHT[id]: add.call(String(p))
	for t in DB.MODELS:
		for n in range(2, 6):
			if n <= G.best_tier(String(t)) or n <= int(G.state.hall_level): add.call(model_plan(String(t), n))
	for n in [2, 3]:
		if int(G.state.hall_level) >= n: add.call("kit:%d" % n)
	for b in G.state.buildings:
		if DB.BUILDINGS.has(b.type) and not DB.MODELS.has(b.type):
			for n in range(2, int(b.get("lvl", 1)) + 1): add.call("kit:%d" % n)
			if Ranks.of(String(b.type)) > 0: add.call(String(b.type))
	var best := 1
	for w in DB.WEAPON_ORDER: best = maxi(best, G.wbest(String(w)))
	for g in range(2, 7):
		if g <= best or int(DB.GEAR_LEVEL[g]) <= int(G.state.player.level): add.call("gear:%d" % g)
	for n in range(1, G.tool_grade() + 1): add.call("tools:%d" % n)
	G.state["unlocks"] = un

static func take_back() -> void:
	## 1.24.0: until now a new game, the first time it was opened again, was taken for one from before the plans, and carry_over gave it gear by its hero's level.
	## Whatever a boss should have taught and none has is locked again, once; what was made with it stays. (A save that is older than 1.16.0 is left alone: there
	## Ranks.older has marked the boss of everything known as beaten, and what it knew by its hero's level it was meant to keep.)
	if G.state.get("plans360", false): return
	G.state["plans360"] = true; if G.tips_seen().has("ranks260"): return
	var un: Array = (G.state.get("unlocks", []) as Array).duplicate(); var gear := []; var tools := []; var who := []
	for p in un.duplicate():
		var q := String(p).split(":"); var id := from(String(p))
		if not q[0] in ["gear", "tools"] or id == "" or beaten(id): continue
		un.erase(p); (gear if q[0] == "gear" else tools).append(String(DB.GEAR_TIER[int(q[1])]).to_lower() if q[0] == "gear" else String(DB.TOOLS[int(q[1])].name).to_lower().trim_suffix(" tools"))
		if not who.has(String(BossBook.ALL[id].name)): who.append(String(BossBook.ALL[id].name))
	if who.is_empty(): return
	var what := []
	if not gear.is_empty(): what.append(_and(gear) + " gear")
	if not tools.is_empty(): what.append(_and(tools) + " tools")
	G.state["unlocks"] = un; G.tip("plans360", "A bug unlocked %s too early. To get %s back, beat %s. You keep anything you made." % [_and(what), "it" if gear.size() + tools.size() == 1 and tools.is_empty() else "them", _and(who)])
static func _and(l: Array) -> String: return String(l[0]) if l.size() == 1 else "%s and %s" % [", ".join(l.slice(0, -1)), String(l[-1])]

# ------------------------------------------------------------------ a better machine, made and then put in the old one's place
static func kits() -> Dictionary:
	if not G.state.has("kits"): G.state["kits"] = {}
	return G.state.kits
static func kit_key(type: String, n: int) -> String: return "%s:%d" % [type, n]
static func upgrades() -> Array:
	## The better machines you know how to make and have a place for, or have made and not yet placed: [[type, model], ...], in the order of the build list.
	var out := []
	for g in StationGuide.GROUPS:
		for t in g[1]:
			var type := String(t)
			for n in range(2, 6):
				if int(kits().get(kit_key(type, n), 0)) > 0 or (known(model_plan(type, n)) and not places(type, n).is_empty() and not known_better(type, n)): out.append([type, n])
	return out
static func known_better(type: String, n: int) -> bool: return n + 1 <= (5 if DB.MODELS.has(type) else 3) and known(model_plan(type, n + 1)) and places(type, n + 1).size() == places(type, n).size() and int(kits().get(kit_key(type, n), 0)) == 0
static func lvl_of(b: Dictionary) -> int: return G.tier(b) if DB.MODELS.has(b.type) else int(b.get("lvl", 1))
static func places(type: String, n: int) -> Array: return G.state.buildings.filter(func(b): return String(b.type) == type and lvl_of(b) < n and G.levels(b))      # the old machines it could replace
static func title(type: String, n: int) -> String: return String(DB.MODELS[type][n - 1]) if DB.MODELS.has(type) else "%s %s" % [DB.MODEL_WORDS[n], String(DB.BUILDINGS[type].name)]
static func gain(type: String, n: int) -> String:
	## What the better machine does better.
	if DB.MODELS.has(type):
		var qual := type in ["card_press", "card_cutter"]                  # only the press and the cutter make better cards on a better model; the vat and the mill just make more, faster
		var out := ("Makes %s quality instead of %s. " % [String(DB.QUALITY[n]).to_lower(), String(DB.QUALITY[n - 1]).to_lower()] if qual else "") + "Staff work x%s as fast as on the first model. Uses %d%% more materials per item." % [str(DB.TIER_SPEED[n]), int(round((float(DB.TIER_USE[n]) / float(DB.TIER_USE[n - 1]) - 1.0) * 100.0))]
		var W: Array = DB.MODEL_WORK.get(type, []); return ("By hand: %s\n%s" % [String(W[n - 1]), out]) if n - 1 < W.size() and String(W[n - 1]) != "" else out
	var hw: Array = DB.MODEL_WORK.get(type, []); var by := "By hand: %s\nStaff are " % String(hw[n - 1]) if n - 1 < hw.size() and String(hw[n - 1]) != "" else ""      # 1.7.1: what the better machine is like to work, for these stations too
	return {"rack": "More extra sales.", "appraise": "One more repair per day.", "auction": "One more auction lot per night.", "mail": "Faster, with one more order.", "cellar": "Holds four more cards.", "bin": "Holds more cards.", "snacks": "Snacks sell for 1 gold more.", "decks": "5% more on featured cards.", "tradein": "One more offer per day.", "preorder": "One more order at a time.", "vending": "Three more packs per night."}.get(String(DB.BUILDINGS[type].kind), by + "50% faster.")
static func cost(type: String, n: int) -> Dictionary: return G.model_cost({"type": type, "lvl": n - 1})
static func why(type: String, n: int) -> String:
	## Why this machine cannot be made now, or "".
	var l := lock(model_plan(type, n))
	if l != "": return l
	var c := cost(type, n)
	if G.can_pay(c): return ""
	if G.funds() < Coin.q(int(c.gold)): return "You can't afford it yet."
	c.erase("gold"); var far := G.rare_hint(c); return far if far != "" else "Needs %s (Smelter, Tannery or Loom)." % G.cost_words(c)
static func make(type: String, n: int) -> bool:
	if why(type, n) != "" or not G.pay(cost(type, n)): return false
	kits()[kit_key(type, n)] = int(kits().get(kit_key(type, n), 0)) + 1; G.state.stats["crafted"] = int(G.state.stats.get("crafted", 0)) + 1; G.changed.emit(); return true
static func fit(b: Dictionary, n: int) -> bool:
	## The new machine goes where the old one stood. What was in it, and who works it, stays.
	var k := kit_key(String(b.type), n)
	if int(kits().get(k, 0)) <= 0 or lvl_of(b) >= n: return false
	kits()[k] = int(kits()[k]) - 1
	if int(kits()[k]) <= 0: kits().erase(k)
	b.lvl = n; G.changed.emit(); return true
