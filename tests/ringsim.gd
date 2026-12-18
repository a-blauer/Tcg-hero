extends Node
## Plays the Ring against itself to check its balance.  godot --headless --path . -- --ringsim
func _ready() -> void:
	await get_tree().process_frame
	G.new_game("Sim", "meadow", 4242, 9); var rng := RandomNumberGenerator.new(); rng.seed = 7
	for b in DB.BIOMES: G.biome_level[b] = 1 + DB.BIOMES.find(b) % 9
	var rounds := 0; var n := 0; var first_wins := 0; var draws := 0; var pat_w := {}; var pat_n := {}; var cost_w := {}; var cost_n := {}; var left := 0
	for g in (300 if not "--ringsim-decks" in OS.get_cmdline_user_args() else 0):
		var ba: String = DB.BIOMES[rng.randi() % 12]; var bb: String = DB.BIOMES[rng.randi() % 12]
		var da := Ring.npc_deck(ba, rng.randi(), 2.0); var dbk := Ring.npc_deck(bb, rng.randi(), 2.0)
		var s := Ring.new_game(da, dbk, rng.randi()); var opener := 1 - int(s.first)
		while not Ring.finished(s):
			var f := int(s.first); Ring.ai_turn(s, f, 0.9, rng); Ring.ai_turn(s, 1 - f, 0.9, rng); Ring.resolve(s)
			if not Ring.finished(s): Ring.begin_round(s)
		var w := Ring.winner(s); n += 1; rounds += int(s.round)
		if w < 0: draws += 1; continue
		left += int(s.hp[w])
		if w == int(1 - opener): pass
		if w == opener: first_wins += 1
		for side in 2:
			var d: Array = da if side == 0 else dbk; var avg := 0.0
			for c in d:
				var st := Ring.stats(c); pat_n[st.pat] = int(pat_n.get(st.pat, 0)) + 1; avg += float(st.cost)
				if side == w: pat_w[st.pat] = int(pat_w.get(st.pat, 0)) + 1
			var k := int(round(avg / 8.0 * 2.0)); cost_n[k] = int(cost_n.get(k, 0)) + 1
			if side == w: cost_w[k] = int(cost_w.get(k, 0)) + 1
	print("RING games %d, average %.1f rounds, draws %d, side that summons second in round one wins %.0f%%, winner keeps %.1f health" % [n, rounds / float(n), draws, 100.0 * first_wins / max(1, n - draws), left / float(max(1, n - draws))])
	for p in pat_n: print("RING   %-7s in winning decks %.0f%% of the time (%d cards)" % [p, 100.0 * int(pat_w.get(p, 0)) / int(pat_n[p]), pat_n[p]])
	var ks := cost_n.keys(); ks.sort()
	for k in ks: print("RING   decks averaging %.1f spirit a card win %.0f%% (%d decks)" % [k / 2.0, 100.0 * int(cost_w.get(k, 0)) / int(cost_n[k]), cost_n[k]])
	# skill ladder: how often does a careful player beat a careless one with the same kind of deck?
	for pair in [[0.95, 0.2], [0.95, 0.6], [0.6, 0.2]]:
		var wins := 0; var tot := 0
		for g in 80:
			var b: String = DB.BIOMES[rng.randi() % 12]
			var s := Ring.new_game(Ring.npc_deck(b, rng.randi(), 2.0), Ring.npc_deck(b, rng.randi(), 2.0), rng.randi())
			while not Ring.finished(s):
				var f := int(s.first); Ring.ai_turn(s, f, pair[f], rng); Ring.ai_turn(s, 1 - f, pair[1 - f], rng); Ring.resolve(s)
				if not Ring.finished(s): Ring.begin_round(s)
			if Ring.winner(s) >= 0: tot += 1; wins += 1 if Ring.winner(s) == 0 else 0
		print("RING   skill %.2f beats skill %.2f in %.0f%% of games" % [pair[0], pair[1], 100.0 * wins / max(1, tot)])
	if "--ringsim-seeds" in OS.get_cmdline_user_args():
		for sd0 in [11, 12, 13, 14]:
			var r2 := RandomNumberGenerator.new(); r2.seed = sd0; var w := 0; var t := 0
			for g in 100:
				var b2: String = DB.BIOMES[r2.randi() % 12]; var s2 := Ring.new_game(Ring.npc_deck(b2, r2.randi(), 2.0), Ring.npc_deck(b2, r2.randi(), 2.0), r2.randi()); var flip := g % 2
				while not Ring.finished(s2):
					for sd in [int(s2.first), 1 - int(s2.first)]: Ring.ai_turn(s2, sd, 1.0, r2, 2 if sd == flip else 0)
					Ring.resolve(s2)
					if not Ring.finished(s2): Ring.begin_round(s2)
				if Ring.winner(s2) >= 0: t += 1; w += 1 if Ring.winner(s2) == flip else 0
			print("SEED %d: %d of %d" % [sd0, w, t])
		get_tree().quit(); return
	if "--ringsim-tune" in OS.get_cmdline_user_args():
		for v in [[0.15, 0.6, 0.65, 8], [0.0, 0.6, 0.65, 8], [0.15, 0.0, 0.65, 8], [0.15, 0.6, 0.4, 8], [0.15, 0.6, 0.85, 8], [0.0, 0.3, 0.5, 14]]:
			Ring.T_HOLD = v[0]; Ring.T_FREE = v[1]; Ring.T_BLEND = v[2]; Ring.T_SHORT = v[3]; var r2 := RandomNumberGenerator.new(); r2.seed = 99; var w := 0; var t := 0
			for g in 300:
				var b2: String = DB.BIOMES[r2.randi() % 12]; var s2 := Ring.new_game(Ring.npc_deck(b2, r2.randi(), 2.0), Ring.npc_deck(b2, r2.randi(), 2.0), r2.randi()); var flip := g % 2
				while not Ring.finished(s2):
					for sd in [int(s2.first), 1 - int(s2.first)]: Ring.ai_turn(s2, sd, 1.0, r2, 2 if sd == flip else 0)
					Ring.resolve(s2)
					if not Ring.finished(s2): Ring.begin_round(s2)
				if Ring.winner(s2) >= 0: t += 1; w += 1 if Ring.winner(s2) == flip else 0
			print("TUNE hold %.2f free %.2f blend %.2f short %d: %.0f%% of %d" % [v[0], v[1], v[2], v[3], 100.0 * w / max(1, t), t])
		get_tree().quit(); return
	# the masters: does planning the whole turn, and the round after, beat the careful one-move-at-a-time player with the same kind of deck?
	for pair2 in [[1, 0], [2, 0], [2, 1]]:
		var wins2 := 0; var tot2 := 0; var t0 := Time.get_ticks_usec(); var turns := 0; var worst := 0
		for g in (120 if not "--ringsim-deep" in OS.get_cmdline_user_args() else 500):
			var b2: String = DB.BIOMES[rng.randi() % 12]; var da2 := Ring.npc_deck(b2, rng.randi(), 2.0); var db2 := Ring.npc_deck(b2, rng.randi(), 2.0)
			var s2 := Ring.new_game(da2, db2, rng.randi()); var flip := g % 2                      # each takes each seat as often
			while not Ring.finished(s2):
				for sd in [int(s2.first), 1 - int(s2.first)]:
					var dp: int = pair2[0] if sd == flip else pair2[1]; var t1 := Time.get_ticks_usec(); Ring.ai_turn(s2, sd, 1.0, rng, dp)
					if dp == pair2[0]: turns += 1; worst = maxi(worst, Time.get_ticks_usec() - t1)
				Ring.resolve(s2)
				if not Ring.finished(s2): Ring.begin_round(s2)
			if Ring.winner(s2) >= 0: tot2 += 1; wins2 += 1 if Ring.winner(s2) == flip else 0
		print("RING   depth %d beats depth %d in %.0f%% of %d games (slowest turn %.0f ms)" % [pair2[0], pair2[1], 100.0 * wins2 / max(1, tot2), tot2, worst / 1000.0])
	# built decks against dealt ones, both played by the same careful hand
	for look in ([12, 16, 20, 28] if not "--ringsim-deep" in OS.get_cmdline_user_args() else []):
		var wins3 := 0; var tot3 := 0; var pw_b := 0; var pw_d := 0
		for g in 200:
			var style: String = Ring.STYLE.keys()[g % 4]; var b3: String = DB.BIOMES[rng.randi() % 12]; var b4: String = DB.BIOMES[rng.randi() % 12]; var built := Ring.built_deck(style, [b3, b4], rng.randi(), 2.0, look); var dealt := Ring.npc_deck(b3 if g % 2 == 0 else b4, rng.randi(), 2.0)
			pw_b += Ring.deck_power(built); pw_d += Ring.deck_power(dealt); var s3 := Ring.new_game(built, dealt, rng.randi())
			while not Ring.finished(s3):
				var f3 := int(s3.first); Ring.ai_turn(s3, f3, 1.0, rng); Ring.ai_turn(s3, 1 - f3, 1.0, rng); Ring.resolve(s3)
				if not Ring.finished(s3): Ring.begin_round(s3)
			if Ring.winner(s3) >= 0: tot3 += 1; wins3 += 1 if Ring.winner(s3) == 0 else 0
		print("RING   a deck built from %d creatures beats a dealt deck in %.0f%% of %d games (power %d against %d)" % [look, 100.0 * wins3 / max(1, tot3), tot3, pw_b / 200, pw_d / 200])
	get_tree().quit()
