extends RefCounted
## 1.24.0: how often does a usual player beat each of the eleven who play for the travel tools (ToolDuel.FOES)? He has made CARDS cards by the time he sits down with
## each, of the zones he can walk to by then, put his deck together with the Auto button's own sorting, and plays well but not perfectly (skill 0.75).
## Wanted: each harder than the last, from about 92% a match for the first to 38% for the last (three tries: 99% down to 75%), and each deck stronger than the last.
##   godot --headless --path . -- --peek --only=ext --file=$PWD/dev_tools/duels.gd      (lines beginning with HARV)
## env: DUEL_N=200 (matches each)   DUEL_WHO=steppe,desert   DUEL_SK=0.75   DUEL_SEED=7
##      DUEL_TRY="steppe|cards|spells|skill|deep;;steppe|..." plays other decks in place of the ones in the game ("" keeps what is there)
const CARDS := [28, 50, 80, 115, 155, 200, 250, 300, 350, 400, 460]
const WANT := [92, 87, 80, 74, 68, 62, 56, 50, 46, 42, 38]
func collection(k: int, n: int) -> Array:
	## n cards from the zones he has been to, as essence gives them (DB.ESSENCE_ODDS), one in four a spell.
	var cs := []; var sp := {}; G.imbue_only = "creature"
	for i in 12: G.town(String(DB.ZONE_ORDER[i])).found = i <= k
	for i in n:
		var g := 1; var x := randf() * 100.0
		for e in DB.ESSENCE_ODDS.size():
			x -= float(DB.ESSENCE_ODDS[e])
			if x <= 0.0: g = e + 1; break
		if randf() < 0.25: var id := spell_of(g); sp[id] = int(sp.get(id, 0)) + 1
		else: var it := G._imbue_roll("", g); cs.append({"uid": 5000 + i, "sp": it.sp, "v": int(it.v), "mods": it.mods, "lvl": 1, "grade": "essence", "gen": 0, "bond": 0, "bonus": 1.0})
	return [cs, sp]
func spell_of(g: int) -> String:
	var pool: Array = Ring.SPELL_ORDER; var tot := 0.0; var wt := [6.0, 4.0, 2.0, 0.6, 0.15]
	for id in pool: tot += float(wt[Ring.rarity_of(id)]) * (1.0 if Ring.rarity_of(id) >= g - 1 else 0.05)
	var x := randf() * tot
	for id in pool:
		x -= float(wt[Ring.rarity_of(id)]) * (1.0 if Ring.rarity_of(id) >= g - 1 else 0.05)
		if x <= 0.0: return id
	return pool[0]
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
		var k: int = ToolDuel.FOES.keys().find(j[0]); var foe: Array = j[1]; var win := 0; var draw := 0; var rounds := 0; var mine := 0; var t0 := Time.get_ticks_msec()
		if foe.size() != Ring.DECK: print("HARV ", j[0], " has ", foe.size(), " cards")
		for g in n:
			var col := collection(k, CARDS[k]); var me := Ring.auto_deck(col[0], Ring.DECK, col[1]); mine += ToolDuel.strength(me); var flip := g % 2
			var s := play(me if flip == 0 else foe, foe if flip == 0 else me, r, [sk, j[2]] if flip == 0 else [j[2], sk], [0, j[3]] if flip == 0 else [j[3], 0]); var w := Ring.winner(s); rounds += int(s.round)
			if w < 0: draw += 1
			elif w == flip: win += 1
		var p := float(win) / n; print("HARV %-9s wins %3.0f%% (want %d)  draws %.0f%%  in three tries %3.0f%%  rounds %4.1f  strength %d, his %d  %d ms a game" % [j[0], p * 100.0, WANT[k], 100.0 * draw / n, 100.0 * (1.0 - pow(1.0 - p, 3)), float(rounds) / n, ToolDuel.strength(foe), mine / n, (Time.get_ticks_msec() - t0) / n])
	pk.get_tree().quit()
