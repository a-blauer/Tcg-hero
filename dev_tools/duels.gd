extends RefCounted
## 1.24.0: how often does a usual player beat each of the eleven who play for the travel tools (ToolDuel.FOES)? He has the cards a player usually knows by the time he sits down with
## each, from the zones he can walk to by then, put together by the game's own hand (Ring.auto_deck), and plays well but not perfectly (skill 0.75).
## Wanted: each harder than the last, from about 92% a match for the first to 38% for the last (three tries: 99% down to 75%).
##   godot --headless --path . -- --peek --only=ext --file=$PWD/dev_tools/duels.gd      (lines beginning with HARV)
## env: DUEL_N=200 (matches each)   DUEL_WHO=steppe,desert   DUEL_SK=0.75   DUEL_SEED=7
##      DUEL_TRY="steppe|cards|spells|skill|deep;;steppe|..." plays other decks in place of the ones in the game ("" keeps what is there)
const WANT := [92, 87, 80, 74, 68, 62, 56, 50, 46, 42, 38]
func collection(k: int) -> Array:
	## The cards he knows by then (as tests/peek.gd _know260 has it), two of each: whoever knows a card can print it as often as he likes. [creatures, {spell: 2}]
	var cs := []; var sp := {}; var q := float(k + 1); var knows := [int(3 + 8 * q), int(2.5 * q), int(3 * q), int(0.4 * q) + maxi(0, k - 6), int(0.1 * q) + maxi(0, k - 9)]
	for i in 12: G.town(String(DB.ZONE_ORDER[i])).found = i <= k
	for v in 5:
		var got := {}; var ids: Array = Ring.SPELL_ORDER.filter(func(id): return Ring.rarity_of(String(id)) == v)
		for i in int(knows[v]):
			for tries in 40:
				var key: String = "s:" + String(ids[randi() % ids.size()]) if randf() < G.SPELL_SHARE and not ids.is_empty() else String(G.roll_species(String(DB.ZONE_ORDER[randi() % (k + 1)])))
				if not got.has(key): got[key] = true; break
		for key in got:
			if String(key).begins_with("s:"): sp[String(key).substr(2)] = 2
			else: for j in 2: cs.append({"uid": 5000 + cs.size(), "sp": String(key), "v": v, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "bond": 0, "bonus": 1.0})
	return [cs, sp]
func play(a: Array, b: Array, r: RandomNumberGenerator, sk: Array, deep: Array) -> Dictionary:
	var s := Ring.new_game(a, b, r.randi())
	while not Ring.finished(s):
		var f := int(s.first)
		for sd in [f, 1 - f]: Ring.ai_turn(s, sd, float(sk[sd]), r, int(deep[sd]))
		Ring.resolve(s)
		if not Ring.finished(s): Ring.begin_round(s)
	return s
func env(k: String, d: String) -> String: return OS.get_environment(k) if OS.get_environment(k) != "" else d
func run(pk):
	var n := int(env("DUEL_N", "200")); var sk := float(env("DUEL_SK", "0.75")); seed(int(env("DUEL_SEED", "7"))); var r := RandomNumberGenerator.new(); r.seed = randi(); var jobs := []
	for t in env("DUEL_TRY", "").split(";;", false):
		var q: Array = Array(t.split("|")); while q.size() < 5: q.append("")
		var f: Dictionary = ToolDuel.FOES[q[0]]; jobs.append([q[0], ToolDuel.cards_of(Array(q[1].split(" ")) if q[1] != "" else f.cards, Array(q[2].split(" ")) if q[2] != "" else f.spells), float(q[3]) if q[3] != "" else float(f.skill), int(q[4]) if q[4] != "" else int(f.deep)])
	if jobs.is_empty(): for z in env("DUEL_WHO", ",".join(ToolDuel.FOES.keys())).split(","): jobs.append([z, ToolDuel.deck(z), float(ToolDuel.FOES[z].skill), int(ToolDuel.FOES[z].deep)])
	for j in jobs:
		var k: int = ToolDuel.FOES.keys().find(j[0]); var foe: Array = j[1]; var win := 0; var draw := 0; var rounds := 0; var mine := 0.0; var t0 := Time.get_ticks_msec()
		if foe.size() != Ring.DECK: print("HARV ", j[0], " has ", foe.size(), " cards")
		for g in n:
			var col := collection(k); var me := Ring.auto_deck(col[0], Ring.DECK, col[1]); mine += Ring.mean_cost(me); var flip := g % 2
			var s := play(me if flip == 0 else foe, foe if flip == 0 else me, r, [sk, j[2]] if flip == 0 else [j[2], sk], [0, j[3]] if flip == 0 else [j[3], 0]); var w := Ring.winner(s); rounds += int(s.round)
			if w < 0: draw += 1
			elif w == flip: win += 1
		var p := float(win) / n; print("HARV %-9s wins %3.0f%% (want %d)  draws %.0f%%  in three tries %3.0f%%  rounds %4.1f  a card costs %.1f, his %.1f  %d ms a game" % [j[0], p * 100.0, WANT[k], 100.0 * draw / n, 100.0 * (1.0 - pow(1.0 - p, 3)), float(rounds) / n, Ring.mean_cost(foe), mine / n, (Time.get_ticks_msec() - t0) / n])
	pk.get_tree().quit()
