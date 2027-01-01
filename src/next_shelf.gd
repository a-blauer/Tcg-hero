class_name NextShelf
extends ShopList
## 2.1.3: "Next up", the first page of the build menu: what is worth building next and what it still takes, the better machines you know, what would do the most for the look of the
## shop, and what the next level opens. ("not guided on what to build or make next")
func page() -> String: return "next"
func fill() -> void:
	var nx := StationGuide.good_next(3); var ups := Plans.upgrades(); var asked := StationGuide.wanted(); why = {}
	for id in nx: why[id] = String(asked.get(id, StationGuide.INFO[id].why))
	ups.sort_custom(func(a, b): return _ready_up(a) > _ready_up(b))      # (those you can make now first)
	if not nx.is_empty(): head("Build next"); for id in nx: row(String(id), true)
	if not ups.is_empty(): head("Make a better one"); for u in ups.slice(0, 2 if nx.size() > 1 else 4): row("up:%s:%d" % [String(u[0]), int(u[1])], nx.size() < 3)
	var nice := DecorShelf.best_now(self, 4)
	if not nice.is_empty(): head("Adds the most appeal"); for id in nice: tile(String(id))
	var opens := opening()
	if not opens.is_empty() and nx.size() + mini(2, ups.size()) < 5: later((opens[1] as Array).slice(0, 7), String(opens[0]))
static func _ready_up(u: Array) -> int: return 2 if int(Plans.kits().get(Plans.kit_key(u[0], u[1]), 0)) > 0 else (1 if Plans.why(u[0], u[1]) == "" else 0)
static func opening() -> Array:
	## What the next thing you reach opens: ["Opens at shop level 3", [stations, then pieces of decor]], or [].
	var by := {}
	for id in DB.BUILDINGS:
		if not (StationGuide.INFO.has(id) or Decor.is_decor(id)): continue
		var y := G.build_lock(id)
		if y == "Shop level %d" % (int(G.state.hall_level) + 1) or y == "Rank %d" % (G.rep_rank() + 1): by.get_or_add(y, []).append(id)
	var best := ""; for y in by: if best == "" or (by[y] as Array).filter(func(i): return StationGuide.INFO.has(i)).size() > (by[best] as Array).filter(func(i): return StationGuide.INFO.has(i)).size(): best = y
	if best == "": return []
	var ids: Array = by[best]; ids.sort_custom(func(a, b): return [0 if StationGuide.INFO.has(a) else 1, -int(DB.BUILDINGS[a].get("appeal", 0)), a] < [0 if StationGuide.INFO.has(b) else 1, -int(DB.BUILDINGS[b].get("appeal", 0)), b])
	return ["Opens at %s" % (best.to_lower() if best.begins_with("Shop") else "shop " + best.to_lower()), ids]
