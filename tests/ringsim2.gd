extends Node
## 0.56.0: plays the new Ring against itself to check its balance.  godot --headless --path . -- --ringsim2
func game(da: Array, dbk: Array, rng: RandomNumberGenerator, sk := [0.9, 0.9], deep := [0, 0]) -> Dictionary:
	var s := Ring.new_game(da, dbk, rng.randi())
	while not Ring.finished(s):
		var f := int(s.first); Ring.ai_turn(s, f, sk[f], rng, deep[f]); Ring.ai_turn(s, 1 - f, sk[1 - f], rng, deep[1 - f]); Ring.resolve(s)
		if not Ring.finished(s): Ring.begin_round(s)
	return s
func _ready() -> void:
	await get_tree().process_frame
	G.new_game("Sim", "meadow", 4242, 9); var rng := RandomNumberGenerator.new(); rng.seed = 7
	for b in DB.BIOMES: G.biome_level[b] = 1 + DB.BIOMES.find(b) % 9
	var n := 0; var rounds := 0; var draws := 0; var left := 0; var sp_n := {}; var sp_w := {}; var el_n := {}; var el_w := {}; var pat_n := {}; var pat_w := {}; var decked := 0; var long := 0
	for g in 240:
		var da := Ring.npc_deck(DB.BIOMES[rng.randi() % 12], rng.randi(), 2.0); var dbk := Ring.npc_deck(DB.BIOMES[rng.randi() % 12], rng.randi(), 2.0)
		var s := game(da, dbk, rng); var w := Ring.winner(s); n += 1; rounds += int(s.round)
		if int(s.round) > Ring.MAX_ROUNDS: long += 1
		if s.deck[0].is_empty() or s.deck[1].is_empty(): decked += 1
		if w < 0: draws += 1; continue
		left += int(s.hp[w])
		for side in 2:
			for c in (da if side == 0 else dbk):
				if Ring.is_spell(c):
					sp_n[c.spell] = int(sp_n.get(c.spell, 0)) + 1
					if side == w: sp_w[c.spell] = int(sp_w.get(c.spell, 0)) + 1
				else:
					var st := Ring.stats(c)
					el_n[st.el] = int(el_n.get(st.el, 0)) + 1; pat_n[st.pat] = int(pat_n.get(st.pat, 0)) + 1
					if side == w: el_w[st.el] = int(el_w.get(st.el, 0)) + 1; pat_w[st.pat] = int(pat_w.get(st.pat, 0)) + 1
	print("RING2 games %d, average %.1f rounds, draws %d, ran to the last round %d, a deck ran out in %d, winner keeps %.1f health" % [n, rounds / float(n), draws, long, decked, left / float(max(1, n - draws))])
	var line := ""
	for id in Ring.SPELL_ORDER:
		if sp_n.has(id): line += "%s %.0f%%(%d)  " % [id, 100.0 * int(sp_w.get(id, 0)) / int(sp_n[id]), sp_n[id]]
	print("RING2 spells, share in winning decks: ", line)
	line = ""
	for e in el_n: line += "%s %.0f%%  " % [e, 100.0 * int(el_w.get(e, 0)) / int(el_n[e])]
	print("RING2 elements: ", line); line = ""
	for e in pat_n: line += "%s %.0f%%  " % [e, 100.0 * int(pat_w.get(e, 0)) / int(pat_n[e])]
	print("RING2 moves: ", line)
	# the same question with the zone taken out of it: every deck drawn from all twelve zones at once, the same seven spells in each
	var mix := func(r: RandomNumberGenerator) -> Array:
		var keep := G.rng; G.rng = r; var out := []
		for i in 13:
			var inst := G.make_inst(G.roll_species(DB.BIOMES[r.randi() % 12]), 1, 2.0); out.append({"uid": -100 - i, "sp": inst.sp, "v": inst.v, "mods": inst.mods, "lvl": 1, "grade": "living", "gen": 0})
		G.rng = keep
		for id in ["spark", "mend", "whet", "firebolt", "snare", "insight", "tonic"]: out.append(Ring.spell_card(id))
		return out
	var e_n := {}; var e_w := {}; var p_n := {}; var p_w := {}; var c_n := {}; var c_w := {}
	for g in 300:
		var da: Array = mix.call(rng); var dbk: Array = mix.call(rng); var s := game(da, dbk, rng); var w := Ring.winner(s)
		if w < 0: continue
		for side in 2:
			for c in (da if side == 0 else dbk):
				if Ring.is_spell(c): continue
				var st := Ring.stats(c)
				e_n[st.el] = int(e_n.get(st.el, 0)) + 1; p_n[st.pat] = int(p_n.get(st.pat, 0)) + 1; c_n[st.cost] = int(c_n.get(st.cost, 0)) + 1
				if side == w: e_w[st.el] = int(e_w.get(st.el, 0)) + 1; p_w[st.pat] = int(p_w.get(st.pat, 0)) + 1; c_w[st.cost] = int(c_w.get(st.cost, 0)) + 1
	line = ""
	for e in e_n: line += "%s %.0f%%  " % [e, 100.0 * int(e_w.get(e, 0)) / int(e_n[e])]
	print("RING2 mixed decks, elements: ", line); line = ""
	for e in p_n: line += "%s %.0f%%  " % [e, 100.0 * int(p_w.get(e, 0)) / int(p_n[e])]
	print("RING2 mixed decks, moves: ", line); line = ""
	var cs := c_n.keys(); cs.sort()
	for e in cs: line += "cost %d: %.0f%% (%d)  " % [e, 100.0 * int(c_w.get(e, 0)) / int(c_n[e]), c_n[e]]
	print("RING2 mixed decks, by cost: ", line)
	var styles := ["rush", "wall", "control", "balanced"]
	for a in styles:
		line = ""
		for b in styles:
			if a == b: line += "   -   "; continue
			var w := 0; var t := 0
			for g in 40:
				var bio := [DB.BIOMES[rng.randi() % 12], DB.BIOMES[rng.randi() % 12], DB.BIOMES[rng.randi() % 12]]
				var s := game(Ring.built_deck(a, bio, rng.randi(), 2.0), Ring.built_deck(b, bio, rng.randi(), 2.0), rng, [1.0, 1.0])
				if Ring.winner(s) >= 0: t += 1; w += 1 if Ring.winner(s) == 0 else 0
			line += "%s %3.0f%%  " % [b.substr(0, 4), 100.0 * w / max(1, t)]
		print("RING2 %-8s beats: %s" % [a, line])
	for pair in [[0.95, 0.2], [0.95, 0.6], [0.6, 0.2]]:
		var w := 0; var t := 0
		for g in 60:
			var b: String = DB.BIOMES[rng.randi() % 12]; var s := game(Ring.npc_deck(b, rng.randi(), 2.0), Ring.npc_deck(b, rng.randi(), 2.0), rng, pair)
			if Ring.winner(s) >= 0: t += 1; w += 1 if Ring.winner(s) == 0 else 0
		print("RING2 skill %.2f beats skill %.2f in %.0f%% of games" % [pair[0], pair[1], 100.0 * w / max(1, t)])
	var w2 := 0; var t2 := 0
	for g in 40:
		var b: String = DB.BIOMES[rng.randi() % 12]; var flip := g % 2; var s := game(Ring.npc_deck(b, rng.randi(), 2.0), Ring.npc_deck(b, rng.randi(), 2.0), rng, [1.0, 1.0], [2 if flip == 0 else 0, 2 if flip == 1 else 0])
		if Ring.winner(s) >= 0: t2 += 1; w2 += 1 if Ring.winner(s) == flip else 0
	print("RING2 a master (deep 2) beats a careful player in %.0f%% of games" % (100.0 * w2 / max(1, t2)))
	get_tree().quit()
