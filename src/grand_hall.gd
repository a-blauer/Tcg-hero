class_name GrandHall
## 1.14.0: the Grand Card Hall, what the whole game builds toward. Twelve stages, one for each zone: gold, building materials, and a feast for the builders
## out of what that zone grows, so a stage can only be finished once you have been there. You put in what you like, when you like, from the shop's stock
## (G.state.hall_fund); when the last of it is in, the builders put the new part up and the shop has what it gives for good. The twelfth ends the game.
## Its pictures are assets/world/grand_hall_0..12.png (art_src/art240_hall.py), one for each stage built.
const STAGES := [
	{"id": "ground", "name": "The Groundbreaking", "zone": "meadow", "cost": {"gold": 400, "wood": 40, "stone": 30, "wheat": 10}, "gives": "+5% customers.", "done": "The lot is cleared, and the builders have started digging."},
	{"id": "base", "name": "The Foundations", "zone": "forest", "cost": {"gold": 1200, "wood": 60, "stone": 80, "mushroom": 12}, "gives": "+10% customers.", "done": "The foundations and the front steps are laid."},
	{"id": "exhibit", "name": "The Exhibition Hall", "zone": "autumn", "cost": {"gold": 3000, "stone": 100, "ingot": 10, "pumpkin": 12}, "gives": "Visitors pay 2% of your ten best cards' value daily.", "done": "The front doors are open. Come in and see your best cards on show."},
	{"id": "vault", "name": "The Vault", "zone": "coast", "cost": {"gold": 6000, "stone": 120, "ingot": 24, "coconut": 14}, "gives": "Cellar cards gain value up to +100%.", "done": "The west wing is up, with a vault door as thick as a wall."},
	{"id": "school", "name": "The Printing School", "zone": "swamp", "cost": {"gold": 10000, "wood": 140, "steel": 10, "lotus": 14}, "gives": "Your staff learn twice as fast.", "done": "The east wing is up. Classes start in the morning."},
	{"id": "archive", "name": "The Archive", "zone": "fungal", "cost": {"gold": 18000, "wood": 160, "prism_glass": 6, "glowcap": 16}, "gives": "1 time in 5, learning a card costs no essence.", "done": "A whole floor of shelves, for every card ever printed."},
	{"id": "arena", "name": "The Tournament Rooms", "zone": "steppe", "cost": {"gold": 30000, "stone": 200, "steel": 20, "barley": 16}, "gives": "Players pay three times the buy-in at your tournaments.", "done": "The west wing has a second floor, full of tables."},
	{"id": "trade", "name": "The Trade Floor", "zone": "desert", "cost": {"gold": 50000, "stone": 200, "mithril": 10, "pear": 18}, "gives": "Distributors order twice as much and pay 10% more.", "done": "The east wing has a second floor. Buyers come from every region."},
	{"id": "gallery", "name": "The Grand Gallery", "zone": "barrens", "cost": {"gold": 80000, "mithril": 16, "moonsilver": 8, "chili": 18}, "gives": "Every card sells for 10% more.", "done": "The great roof is on, and the front has its carved gable."},
	{"id": "bell", "name": "The Bell Tower", "zone": "volcanic", "cost": {"gold": 130000, "stone": 250, "adamant": 10, "yam": 20}, "gives": "+20% customers.", "done": "The bell rang over the whole town this morning."},
	{"id": "stars", "name": "The Observatory", "zone": "crystal", "cost": {"gold": 200000, "crystal": 60, "prism_glass": 12, "starfruit": 20}, "gives": "Enemies drop essence 25% more often.", "done": "The copper dome turns, and the telescope is in."},
	{"id": "dome", "name": "The Great Dome", "zone": "tundra", "cost": {"gold": 320000, "adamant": 20, "starglass": 10, "frostberry": 24}, "gives": "+50% customers, permanently.", "done": "The Grand Card Hall is finished."}]
const WAS := [0, 2, 3, 4, 5, 7, 7, 8, 11, 11, 12]      # how far along a hall from before 1.14.0 is now: everything it had already earned, it keeps

static func stage() -> int: return clampi(int(G.state.get("grand_hall", 0)), 0, STAGES.size())
static func finished() -> bool: return stage() >= STAGES.size()
static func has(id: String) -> bool:
	for i in stage(): if String(STAGES[i].id) == id: return true
	return false
static func next() -> Dictionary: return STAGES[stage()] if not finished() else {}
static func fund() -> Dictionary:
	if not G.state.has("hall_fund"): G.state["hall_fund"] = {}
	return G.state.hall_fund
static func need(id: String) -> int: return 0 if finished() else (Coin.q(int(next().cost[id])) if id == "gold" else int(next().cost.get(id, 0)))
static func given(id: String) -> int: return mini(need(id), int(fund().get(id, 0)))
static func left(id: String) -> int: return maxi(0, need(id) - given(id))
static func have(id: String) -> int: return G.funds() if id == "gold" else G.count(id) + G.carried(id)      # what the shop has, and what you carry
static func can_give(id: String) -> int: return mini(left(id), have(id))
static func give(id: String, n: int) -> int:
	## Puts in up to n of something, from the shop's stock and your bag. Returns how much went in.
	var k := mini(n, can_give(id))
	if id == "gold": k = Coin.down(k)
	if k <= 0 or not G.pay({id: k}, true): return 0
	fund()[id] = int(fund().get(id, 0)) + k; G.changed.emit(); return k
static func trophy() -> bool: return finished() or Trophy.mine(String(next().zone))      # 1.16.0: each stage also needs the trophy of its zone's lord
static func give_all() -> int:
	## Everything the stage still needs that is not gold and that you have.
	var n := 0
	if finished(): return 0
	for id in next().cost: if String(id) != "gold": n += give(String(id), 1 << 30)
	return n
static func share() -> float:
	## How much of the stage under way is in, from 0 to 1: gold counts as much as everything else together.
	if finished(): return 1.0
	var c: Dictionary = next().cost; var rest := 1.0 if trophy() else 0.0
	for id in c: if String(id) != "gold": rest += float(given(String(id))) / maxf(1.0, float(need(String(id))))
	return 0.5 * float(given("gold")) / maxf(1.0, float(need("gold"))) + 0.5 * rest / c.size()
static func all_in() -> bool: return not finished() and trophy() and (next().cost as Dictionary).keys().all(func(id): return left(String(id)) == 0)
static func build() -> bool:
	## The last of it is in: the new part goes up. Everyone who plays here is told, wherever they are.
	if not all_in(): return false
	var st := next(); G.state["grand_hall"] = stage() + 1; G.state["hall_fund"] = {}; G.state.stats["hall"] = stage(); G.add_rep(30 + 20 * stage()); G.appeal_info(true)
	Net.air_on(Net.SHOP); G.news.emit("%s %s built. %s" % [String(st.name), "are" if DB.many(String(st.name)) else "is", String(st.gives)], "star"); Net.air_off()
	G.flag("hall1"); G.flag("grand"); G.changed.emit(); return true
static func spent() -> int:
	var n := given("gold")
	for i in stage(): n += Coin.q(int(STAGES[i].cost.gold))
	return n
static func says() -> String:
	## The Hall's line under the goal on the left: what it is waiting for.
	if finished(): return ""
	var n := 1 if trophy() else 0
	for id in next().cost: if left(String(id)) == 0: n += 1
	return "%d of %d" % [n, next().cost.size() + 1]
static func source(id: String) -> String:
	## Where to find what a stage asks for, in a few words.
	if DB.RARE.has(id): return "Glowing veins in %s" % String(DB.REGION[int(DB.RARE[id])]).replace("The ", "the ")
	return String(DB.ITEMS[id][1]) if DB.ITEMS.has(id) else ""
static func older(d: Dictionary) -> void:
	## A save from before 1.14.0: the ten stages of old are the twelve of now.
	if d.has("hall_fund"): return
	d["hall_fund"] = {}; d["grand_hall"] = int(WAS[clampi(int(d.get("grand_hall", 0)), 0, 10)])
