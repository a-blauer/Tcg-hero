class_name Ranks
## 1.16.0: what the shop's rank opens. Reputation (G.rep, DB.REP_RANKS) comes from selling cards and everything else a shop does well, and each rank opens
## stations and better machines for good. A station not named here can be built from the first day; no station waits on the size of the shop any more.
## Bosses teach weapons, armor and tools (Plans). The words are those of Plans: a station's id, "model:<station>:<n>", "kit:<n>".
const OPENS := {
	2: ["goods_rack", "sleeve_cutter", "singles_binder", "model:paper_mill:2"],
	3: ["tavern", "library", "snack_bar", "model:ink_vat:2", "model:card_press:2", "kit:2"],
	4: ["pack_sealer", "window_display", "townhouse"],
	5: ["binder_bench", "restoration_table", "preorder_desk", "deck_table", "model:paper_mill:3"],
	6: ["trade_counter", "appraisal_desk", "cellar_hatch", "model:ink_vat:3"],
	7: ["mail_desk", "mat_loom", "model:card_press:3", "model:card_cutter:3"],
	8: ["grading_desk", "vending_machine", "model:paper_mill:4"],
	9: ["auction_block", "model:ink_vat:4"],
	10: ["museum", "model:card_press:4", "model:card_cutter:4", "kit:3"],
	11: ["type_desk", "model:paper_mill:5", "model:ink_vat:5"],
	12: ["master_press", "hero_statue", "model:card_press:5", "model:card_cutter:5"]}
const EARLY := ["imbue_altar", "paper_mill", "ink_vat", "card_press", "card_cutter", "market_stall", "bargain_bin", "craft_table", "smelter", "tannery", "loom", "kitchen", "alchemist", "cottage", "storehouse"]      # never behind anything (checked)
const WAS_SIZE := {"storehouse": 2, "goods_rack": 2, "sleeve_cutter": 2, "singles_binder": 2, "snack_bar": 2, "deck_table": 2, "library": 2, "pack_sealer": 2, "window_display": 2, "alchemist": 2, "binder_bench": 3, "restoration_table": 3, "appraisal_desk": 3,
	"trade_counter": 3, "preorder_desk": 3, "vending_machine": 3, "townhouse": 3, "cellar_hatch": 3, "tavern": 3, "mat_loom": 4, "mail_desk": 4, "auction_block": 4, "grading_desk": 4, "type_desk": 4, "museum": 4, "master_press": 5, "hero_statue": 5}      # the shop size each waited on before, for older saves
const WAS_TAUGHT := {"meadow_1": ["smelter"], "meadow_2": ["gear:2"], "meadow_3": ["alchemist", "model:paper_mill:2"], "forest_1": ["tavern"], "forest_2": ["sleeve_cutter", "goods_rack"], "forest_3": ["model:ink_vat:2"], "autumn_1": ["pack_sealer"],
	"autumn_2": ["window_display"], "autumn_3": ["model:card_press:2", "kit:2"], "coast_1": ["binder_bench"], "coast_2": ["gear:3"], "coast_3": ["model:paper_mill:3"], "swamp_1": ["restoration_table"], "swamp_2": ["tools:1"], "swamp_3": ["model:ink_vat:3", "appraisal_desk"],
	"fungal_1": ["trade_counter"], "fungal_2": ["cellar_hatch"], "fungal_3": ["model:card_press:3", "model:card_cutter:3"], "steppe_1": ["mail_desk"], "steppe_2": ["gear:4"], "steppe_3": ["model:paper_mill:4"], "desert_1": ["preorder_desk"], "desert_2": ["tools:2"],
	"desert_3": ["model:ink_vat:4", "grading_desk"], "barrens_1": ["mat_loom"], "barrens_2": ["auction_block"], "barrens_3": ["model:card_press:4", "model:card_cutter:4", "kit:3"], "volcanic_1": ["gear:5"], "volcanic_2": ["vending_machine"], "volcanic_3": ["model:paper_mill:5"],
	"crystal_1": ["tools:3"], "crystal_2": ["museum"], "crystal_3": ["model:ink_vat:5"], "tundra_1": ["type_desk"], "tundra_2": ["model:card_cutter:5"], "tundra_3": ["model:card_press:5", "gear:6", "master_press", "hero_statue"]}      # what each boss taught before, for older saves

static var _of := {}
static func of(p: String) -> int:
	## The rank a thing opens at, or 0 if no rank keeps it.
	if _of.is_empty():
		for r in OPENS: for q in OPENS[r]: _of[q] = int(r)
	return int(_of.get(p, 0))
static func top() -> int: return maxi(G.rep_rank(), int(G.state.get("rank_top", 1)))      # the best rank the shop has had: what it opened stays open
static func title(r: int) -> String: return String(DB.REP_RANKS[clampi(r, 1, DB.REP_RANKS.size()) - 1][1])
static func lock(p: String) -> String: return "" if of(p) <= top() else "Unlocks at shop rank %d." % of(p)
static func opens(r: int) -> Array: return (OPENS.get(r, []) as Array).map(func(p): return Plans.name_of(String(p)))

static func rose(r: int) -> void:
	## The shop has reached a rank it never had before: everyone who plays here is told what it opened, wherever they are.
	G.state["rank_top"] = r; Net.air_on(Net.SHOP); Net.show("ranked", Vector2.INF, [r]); Net.air_off(); G.ranked_up.emit(r)
static func found(hud, r: int) -> void:
	## Said in the middle of the screen: the rank, and the first of what it opened.
	r = clampi(r, 1, DB.REP_RANKS.size()); var n := opens(r); if n.is_empty(): return
	var more: int = n.size() - 2
	hud.treasure.show_find({"tex": UIKit.big_icon("star", 24).texture, "name": "Shop rank %d: %s" % [r, title(r)], "sub": "New: %s%s" % [", ".join(n.slice(0, 2)), " and %d more" % more if more > 0 else ""], "col": Color("ffd24a"), "tier": 5})

static func older() -> void:
	## A save from before 1.16.0 keeps everything its bosses and its size had opened, and has the trophy of every zone's lord it has beaten.
	if G.state.get("ranks260", false): return
	G.state["ranks260"] = true; var un: Array = (G.state.get("unlocks", []) as Array).duplicate(); var beat: Dictionary = G.state.get("beat", {})
	for id in WAS_TAUGHT: if (WAS_TAUGHT[id] as Array).all(func(p): return un.has(p)): beat[id] = true
	for id in WAS_SIZE: if int(G.state.hall_level) >= int(WAS_SIZE[id]) and not WAS_TAUGHT.values().any(func(l): return l.has(id)) and not un.has(id): un.append(id)
	for z in G.state.get("routes", []): if not un.has("trophy:" + String(z)): un.append("trophy:" + String(z)); beat[String(z) + "_3"] = true
	G.state["unlocks"] = un; G.state["beat"] = beat; G.state["rank_top"] = G.rep_rank()
	if int(G.state.get("day", 1)) > 1: G.tip("ranks260", "Your shop's rank now unlocks stations and machines. You keep all you had.")
