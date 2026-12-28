extends Node
## Put into an older version of the game as an autoload by old_save.sh: starts a shop, builds stations, a case and decorations in it, saves, and stops.
var g; var main; var step := 0; var t := 0.0
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; go()
func w8(s: float) -> void: await get_tree().create_timer(s, true, false, true).timeout
func go() -> void:
	await w8(1.0); g = get_node("/root/G"); main = null
	for i in 60:
		for c in get_tree().root.get_children():
			if c.has_method("start_game"): main = c
		if main != null: break
		await w8(0.5)
	if main == null: print("ZZ no main"); get_tree().quit(); return
	await w8(1.0)
	g.new_game("Older", "meadow", 4242, 1); main.start_game(true); await w8(3.0)
	var w = main.world; var town = w.town
	if not w.in_shop(): w.enter_shop(); await w8(0.5)
	g.state["rank_top"] = 9
	if g.state.has("unlocks") and g.state.unlocks is Array: g.state["unlocks"] = g.state.unlocks
	var DBx = load("res://src/db.gd") if get_node_or_null("/root/DB") == null else get_node("/root/DB")
	var made := []; var turns: bool = "place_rot" in town; var args := 2
	for m in town.get_method_list(): if m.name == "can_place": args = m.args.size()
	if not w.has_method("back_rect"): print("ZZ no back room in this version"); get_tree().quit(); return
	for ty in ["paper_mill", "ink_vat", "card_press", "card_cutter", "smelter", "loom", "goods_rack", "storehouse", "cottage", "library", "market_stall", "singles_binder", "tavern", "lamp", "oak", "d_rag_rug", "d_wall_shelf"]:
		if not DBx.BUILDINGS.has(ty): continue
		var b0: Dictionary = DBx.BUILDINGS[ty]
		for k in b0.cost:
			if k == "gold": g.state.gold = 9000000
			else: g.state.items[k] = 900
		if int(g.state.hall_level) < 2: g.state.hall_level = 2; w.rebuild_shop(); await w8(0.3)
		var done := false
		for r in [w.back_rect(), w.shop_rect()]:
			for y in range(r.position.y, r.end.y):
				for x in range(r.position.x, r.end.x):
					if done: break
					if turns: town.place_rot = 0
					var why = town.can_place(ty, Vector2i(x, y), 0, true) if args >= 4 else (town.can_place(ty, Vector2i(x, y), 0) if args == 3 else town.can_place(ty, Vector2i(x, y)))
					if why is String and why == "" or why is bool and why:
						town.start_placing(ty); done = town.place_at(ty, Vector2i(x, y)); town.stop_placing()
				if done: break
			if done: break
		made.append([ty, done])
	print("ZZ version ", ProjectSettings.get_setting("application/config/version", "?"), " save ", g.state.get("version"), " mid ", w._shop_mid() if w.has_method("_shop_mid") else "?", " made ", made)
	if w.has_method("store_player"): w.store_player()
	else: g.state.player.x = w.player.position.x; g.state.player.y = w.player.position.y
	g.save_game(); await w8(0.5); print("ZZ saved ", g.state.buildings.size(), " ", ProjectSettings.globalize_path("user://")); get_tree().quit()
