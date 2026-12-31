func deck_cards(n := 18) -> Array:
	var out := []; var pool := ["thunder_ram", "gem_serpent", "ember_drake", "frost_lynx", "elder_morel", "storm_hawk", "lava_golem", "shard_lizard", "moss_wolf", "winter_elk", "sun_cobra", "maple_stag", "star_stag", "crystal_golem", "ice_golem", "thistle_boar", "prism_moth", "capling"]
	for i in n: out.append({"sp": pool[i % pool.size()], "v": [2, 3, 1, 4, 2, 3][i % 6], "mods": [], "lvl": 1, "art": 1000 + i * 37})
	return out
var fw := 0
func forge_act(g) -> void:
	match String(g.sid):
		"forge":
			if g.ph == 0:
				if not g.held: g.down(Vector2(150, 140))
				elif g.heat >= 0.74: g.up()
			else:
				var s0 = null
				for s in g.spots: if not s.done: s0 = s; break
				if s0 == null: return
				var pc: Dictionary = g.pieces[g.shape]; var q := Vector2(float(pc.bx) + float(s0.t) * float(pc.L), 150)
				if not g.held:
					fw += 1; g.at(q)
					if fw > 4: fw = 0; g.down(q)
				elif g.power >= float(s0.want) - 0.02: g.up()
		"quench":
			var pc: Dictionary = g.pieces[g.shape]; var x: float = float(pc.bx) + float(pc.L) / 2.0
			if not g.held: g.set_meta("y", float(g.val)); g.down(Vector2(x, g.val))
			elif g.heat <= 0.60: g.set_meta("y", float(g.get_meta("y")) + 6.0); g.at(Vector2(x, float(g.get_meta("y"))))
func run(k) -> void:
	setup(k); G.state.hall_level = 3; w.rebuild_shop(); w.enter_shop(false); await wait(0.4); hud.toasts.visible = false; main.cursor.self_modulate.a = 0.0; var cards := deck_cards()
	for row in [["press1", "card_press", "press", 1, 2.4], ["press2", "card_press", "press", 2, 6.8], ["press4", "card_press", "press", 4, 4.4], ["press5", "card_press", "press", 5, 5.2], ["cut1", "card_cutter", "cut", 1, 3.0], ["cut5", "card_cutter", "cut", 5, 4.4],
			["paper2", "paper_mill", "sheet", 2, 4.0], ["ink2", "ink_vat", "stir", 2, 5.0], ["ink4", "ink_vat", "stir", 4, 3.0], ["crimp2", "pack_sealer", "crimp", 2, 3.4], ["bind2", "binder_bench", "bind", 2, 2.6], ["mat2", "mat_loom", "mat", 2, 3.8], ["forge", "craft_table", "forge", 1, 8.0]]:
		if not want(row[0]): continue
		var st := {"uid": -92, "type": row[1], "lvl": row[3]}; var nb: int = G.batch(st) if row[0] != "forge" else 1
		var opts := {"cards": cards.slice(0, DB.RUN * nb), "inks": ["ink_c", "ink_m", "ink_y", "ink_k"] if row[3] > 1 else ["ink_m", "ink_y", "ink_k"], "stuff": "cards", "pours": 3, "colours": [Color("6ac06a"), Color("8a5ad0"), Color("d05a6a")], "kind": "berries", "dark": DB.INK_COL["ink_c"] if row[0] == "ink4" else DB.INK_COL["ink_m"], "bit": Color(DB.INK_COL["ink_m"]).lightened(0.3), "foil": Color("7a4eb0")}
		if row[0] == "forge": opts = {"kind": "blade", "type": "greatsword", "grade": 4}
		hud.open(WorkWindow.new(hud, st, {"title": Jobs.title(st) if row[0] != "forge" else "Making a greatsword", "game": row[2], "uses": {}, "makes": {}, "opts": opts, "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"})); await wait(0.3)
		var ww = hud.window; var g: WorkGame = ww.game; mark(row[0], true); var t := 0.0; var was := -1; var done := false; fw = 0
		while t < float(row[4]):
			g = ww.game if is_instance_valid(ww) else null
			if g == null: break
			if not g.over and g.ending < 0.0:
				if row[0] == "forge": forge_act(g)
				else: BenchBot.act(g, true)
			if g.step != was: was = g.step; ev("%s step %d" % [row[0], was])
			if g.ending >= 0.0 and not done: done = true; ev("%s done" % row[0])
			await frame(); t += 1.0 / 30.0
		mark(row[0], false); hud.close_window(false); await wait(0.1)
	print("HARV done"); pk.get_tree().quit()
