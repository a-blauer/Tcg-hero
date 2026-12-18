extends Node
## 0.91.0: the Ring with banked spirit, Trample and creature keywords, played against itself.  godot --headless --path . -- --ringsim91 [--games=300]
## Reports match length, the opener's edge, what is left unspent, how each keyword, ability, element and spell does in winning decks, how
## often each spell card is actually played, the masters against careful players, and the tavern's tiers against a middling hero.
var games := 300

func game(da: Array, dbk: Array, rng: RandomNumberGenerator, sk := [0.9, 0.9], deep := [0, 0], tally := {}) -> Dictionary:
	var s := Ring.new_game(da, dbk, rng.randi())
	while not Ring.finished(s):
		var f := int(s.first)
		for sd in [f, 1 - f]:
			for a in Ring.ai_turn(s, sd, sk[sd], rng, deep[sd]):
				if Ring.is_spell(a[2]): tally["cast:" + String(a[2].spell)] = int(tally.get("cast:" + String(a[2].spell), 0)) + 1
				else: tally["summons"] = int(tally.get("summons", 0)) + 1
			tally["left"] = int(tally.get("left", 0)) + int(s.spirit[sd]); tally["turns"] = int(tally.get("turns", 0)) + 1
			if int(s.spirit[sd]) + Ring.INCOME > Ring.CAP: tally["capped"] = int(tally.get("capped", 0)) + 1
		for e in Ring.resolve(s):
			if String(e.t) == "face" and e.get("trample", false): tally["trample"] = int(tally.get("trample", 0)) + 1; tally["trample_dmg"] = int(tally.get("trample_dmg", 0)) + int(e.dmg)
			if String(e.t) == "face": tally["face_dmg"] = int(tally.get("face_dmg", 0)) + int(e.dmg)
			if e.get("guard", false): tally["guarded"] = int(tally.get("guarded", 0)) + 1
			if String(e.t) == "trig": tally["trig"] = int(tally.get("trig", 0)) + 1
		if not Ring.finished(s): Ring.begin_round(s)
	return s

func _ready() -> void:
	await get_tree().process_frame
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--games="): games = int(a.split("=")[1])
		if a.begins_with("--noise="): Ring.T_NOISE = float(a.split("=")[1])
	G.new_game("Sim", "meadow", 4242, 9); var rng := RandomNumberGenerator.new(); rng.seed = 91
	print("SIM91 zone levels as a new game has them: ", G.biome_level)
	if "--world-levels" in OS.get_cmdline_user_args():                  # as the world sets them (the tests' tavern check runs in a world)
		for i in 12: G.biome_level[DB.ZONE_ORDER[i]] = [1, 2, 2, 3, 3, 4, 5, 5, 6, 7, 8, 9][i]
	elif not "--real-levels" in OS.get_cmdline_user_args():
		for b in DB.BIOMES: G.biome_level[b] = 1 + DB.BIOMES.find(b) % 9
	var n := 0; var rounds := 0; var draws := 0; var left := 0; var by_len := {}; var tally := {}
	var kw_n := {}; var kw_w := {}; var tr_n := {}; var tr_w := {}; var el_n := {}; var el_w := {}; var sp_n := {}; var sp_w := {}; var cost_n := {}; var cost_w := {}
	var t0 := Time.get_ticks_msec()
	for g in (games if not "--tavern-only" in OS.get_cmdline_user_args() else 0):
		var da := Ring.npc_deck(DB.BIOMES[rng.randi() % 12], rng.randi(), 2.0); var dbk := Ring.npc_deck(DB.BIOMES[rng.randi() % 12], rng.randi(), 2.0)
		var s := game(da, dbk, rng, [0.9, 0.9], [0, 0], tally); var w := Ring.winner(s); n += 1; rounds += int(s.round); var rk := mini(int(s.round), 21) / 3 * 3; by_len[rk] = int(by_len.get(rk, 0)) + 1
		if w < 0: draws += 1; continue
		left += int(s.hp[w])
		for side in 2:
			for c in (da if side == 0 else dbk):
				var won := 1 if side == w else 0
				if Ring.is_spell(c):
					sp_n[c.spell] = int(sp_n.get(c.spell, 0)) + 1; sp_w[c.spell] = int(sp_w.get(c.spell, 0)) + won
				else:
					var st := Ring.stats(c)
					for k in st.kw: kw_n[k] = int(kw_n.get(k, 0)) + 1; kw_w[k] = int(kw_w.get(k, 0)) + won
					if String(st.tr) != "": tr_n[st.tr] = int(tr_n.get(st.tr, 0)) + 1; tr_w[st.tr] = int(tr_w.get(st.tr, 0)) + won
					el_n[st.el] = int(el_n.get(st.el, 0)) + 1; el_w[st.el] = int(el_w.get(st.el, 0)) + won
					cost_n[int(st.cost)] = int(cost_n.get(int(st.cost), 0)) + 1; cost_w[int(st.cost)] = int(cost_w.get(int(st.cost), 0)) + won
	print("SIM91 %d games in %.0f s: average %.1f rounds, draws %d, winner keeps %.1f health" % [n, (Time.get_ticks_msec() - t0) / 1000.0, rounds / float(n), draws, left / float(maxi(1, n - draws))])
	var ks := by_len.keys(); ks.sort(); var line := ""
	for k in ks: line += "%d-%d: %d  " % [k, k + 2, by_len[k]]
	print("SIM91 rounds: ", line)
	print("SIM91 a turn ends with %.1f spirit unspent on average; %.0f%% of turns end where the next gain would pass the cap; %.1f creatures and %.1f other cards played a game" % [float(tally.get("left", 0)) / maxf(1.0, tally.get("turns", 1)), 100.0 * float(tally.get("capped", 0)) / maxf(1.0, tally.get("turns", 1)), float(tally.get("summons", 0)) / n, float(tally.keys().filter(func(k): return String(k).begins_with("cast:")).map(func(k): return int(tally[k])).reduce(func(a, b): return a + b, 0)) / n])
	print("SIM91 trample hits %.1f a game (%.1f damage; all damage to players %.1f a game); Guard took %.1f blows a game; abilities went off %.1f times a game" % [float(tally.get("trample", 0)) / n, float(tally.get("trample_dmg", 0)) / n, float(tally.get("face_dmg", 0)) / n, float(tally.get("guarded", 0)) / n, float(tally.get("trig", 0)) / n])
	line = ""
	for k in Ring.KW_ORDER:
		if kw_n.has(k): line += "%s %.0f%%(%d)  " % [k, 100.0 * int(kw_w.get(k, 0)) / int(kw_n[k]), kw_n[k]]
	print("SIM91 keywords, share in winning decks: ", line)
	line = ""
	for k in tr_n: line += "%s %.0f%%(%d)  " % [k, 100.0 * int(tr_w.get(k, 0)) / int(tr_n[k]), tr_n[k]]
	print("SIM91 abilities: ", line)
	line = ""
	for k in el_n: line += "%s %.0f%%  " % [k, 100.0 * int(el_w.get(k, 0)) / int(el_n[k])]
	print("SIM91 elements: ", line)
	line = ""
	var cks := cost_n.keys(); cks.sort()
	for k in cks: line += "%d: %.0f%%(%d)  " % [k, 100.0 * int(cost_w.get(k, 0)) / int(cost_n[k]), cost_n[k]]
	print("SIM91 creature cost: ", line)
	line = ""
	for id in Ring.SPELL_ORDER:
		if sp_n.has(id): line += "%s %.0f%%(%d,%d)  " % [id, 100.0 * int(sp_w.get(id, 0)) / int(sp_n[id]), sp_n[id], int(tally.get("cast:" + id, 0))]
	print("SIM91 spells, share in winning decks (in decks, times played): ", line)
	# who plays first in round one
	var ow := 0; var ot := 0; var tav := "--tavern-only" in OS.get_cmdline_user_args()
	for g in (games / 2 if not tav else 0):
		var b0: String = DB.BIOMES[rng.randi() % 12]; var d1 := Ring.npc_deck(b0, rng.randi(), 2.0); var d2 := Ring.npc_deck(b0, rng.randi(), 2.0); var sd0 := rng.randi()
		var s2 := Ring.new_game(d1, d2, sd0); var f1 := int(s2.first)                # who plays first in round one
		while not Ring.finished(s2):
			var f := int(s2.first); Ring.ai_turn(s2, f, 0.9, rng); Ring.ai_turn(s2, 1 - f, 0.9, rng); Ring.resolve(s2)
			if not Ring.finished(s2): Ring.begin_round(s2)
		if Ring.winner(s2) >= 0: ot += 1; ow += 1 if Ring.winner(s2) == f1 else 0
	print("SIM91 the player who plays first in round one wins %.0f%% of %d games" % [100.0 * ow / maxi(1, ot), ot])
	# skill and the masters
	for pair in ([[0.95, 0.2], [0.95, 0.6], [0.6, 0.2]] if not tav else []):
		var wins := 0; var tot := 0
		for g in 80:
			var b: String = DB.BIOMES[rng.randi() % 12]; var flip := g % 2; var sk := [pair[0], pair[1]] if flip == 0 else [pair[1], pair[0]]
			var s3 := game(Ring.npc_deck(b, rng.randi(), 2.0), Ring.npc_deck(b, rng.randi(), 2.0), rng, sk)
			if Ring.winner(s3) >= 0: tot += 1; wins += 1 if Ring.winner(s3) == flip else 0
		print("SIM91 skill %.2f beats skill %.2f in %.0f%% of games" % [pair[0], pair[1], 100.0 * wins / maxi(1, tot)])
	for pair2 in ([[1, 0], [2, 0]] if not tav else []):
		var wins2 := 0; var tot2 := 0; var worst := 0
		for g in 100:
			var b2: String = DB.BIOMES[rng.randi() % 12]; var flip2 := g % 2; var dp := [pair2[0], pair2[1]] if flip2 == 0 else [pair2[1], pair2[0]]
			var t1 := Time.get_ticks_msec(); var s4 := game(Ring.npc_deck(b2, rng.randi(), 2.0), Ring.npc_deck(b2, rng.randi(), 2.0), rng, [1.0, 1.0], dp); worst = maxi(worst, Time.get_ticks_msec() - t1)
			if Ring.winner(s4) >= 0: tot2 += 1; wins2 += 1 if Ring.winner(s4) == flip2 else 0
		print("SIM91 depth %d beats depth %d (both careful, same zone's decks) in %.0f%% of %d games (slowest whole game %d ms)" % [pair2[0], pair2[1], 100.0 * wins2 / maxi(1, tot2), tot2, worst])
	# the masters' own decks against the strongest ordinary players' decks, each with its own skill
	var mw := 0; var mt := 0
	for g in (60 if not tav else games * 3):
		var who: String = ["Corwin Blackglass", "The Gilded Hand"][g % 2]; var mcfg := Ring.master({}, who, rng.randi(), 3.2)
		var tough: Dictionary = G.tavern_player(["Sister Isolde", "Dunstan Sandmere", "Rurik Ashfist", "Maeve of the Barrens"][g % 4]); var td := G.tavern_deck(tough); var flip3 := g % 2
		var s5 := game(mcfg.deck if flip3 == 0 else td, td if flip3 == 0 else mcfg.deck, rng, [1.0, float(tough.skill)] if flip3 == 0 else [float(tough.skill), 1.0], [int(mcfg.deep), 0] if flip3 == 0 else [0, int(mcfg.deep)])
		if Ring.winner(s5) >= 0: mt += 1; mw += 1 if Ring.winner(s5) == flip3 else 0
	print("SIM91 a Master with their own deck beats a Tough player with theirs in %.0f%% of %d games" % [100.0 * mw / maxi(1, mt), mt])
	# the tavern's tiers, as _tavern88 plays them: a middling hero (skill 0.6, a swamp deck) against each Easy, Fair and Tough player
	var won_t := [0, 0, 0]; var n_t := [0, 0, 0]
	for row in DB.TAVERN_PLAYERS:
		var q: Dictionary = G.tavern_player(String(row[0])); var t := int(q.tier)
		if t > 2: continue
		var d4: Array = G.tavern_deck(q)

		for g in (24 if not tav else games):
			var s6 := game(Ring.npc_deck("swamp", rng.randi()), d4, rng, [0.6, float(q.skill)])
			n_t[t] += 1; won_t[t] += 1 if Ring.winner(s6) == 0 else 0
	print("SIM91 a middling hero wins %.0f%% against Easy, %.0f%% against Fair, %.0f%% against Tough players" % [100.0 * won_t[0] / maxi(1, n_t[0]), 100.0 * won_t[1] / maxi(1, n_t[1]), 100.0 * won_t[2] / maxi(1, n_t[2])])
	get_tree().quit()
