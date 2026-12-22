extends Node
## 1.4.0: the card game's balance, measured, and the card ledger written from it.
##   godot --headless --path . -- --balance [--games=4000] [--tour=300] [--no-sim] [--no-tour] [--seed=N]
## 1. Plays --games matches of random decks against each other (every creature and every spell card turns up), both players careful,
##    and counts, for every card, how often the player who played it won. Writes them to /tmp/balance_cards.json.
## 2. Plays a reference deck (a careful player's, about midway in strength) through each tournament, round by round, and prints how
##    often it wins a match there against the targets (DB.TOUR_TARGET).
## 3. Writes docs/card_ledger.md: every move, keyword, ability and card, what it does, what sets it apart (data/card_roles.json),
##    its power against its cost (RingBudget) and its win rate when played.
var games := 10000
const BAND := 6.0          # aim for 5 points; flag past 6, since changing one card moves the others by about a point
## (a dear card is a burden early in a match, so dear cards as a whole win a little less: each is measured against its own cost)
static func cost_of_key(k: String) -> int:
	return int(Ring.SPELLS[k.substr(6)].cost) if k.begins_with("spell:") else int(DB.species[k.substr(3)].tier)
static func means(st: Dictionary) -> Dictionary:
	## The average in-deck win rate of the cards of each cost, creatures and other cards apart ("c3", "s2").
	var sum := {}; var n := {}
	for k in st:
		if int(st[k].decks) < 150: continue
		var g := ("s" if String(k).begins_with("spell:") else "c") + str(cost_of_key(String(k))); sum[g] = float(sum.get(g, 0.0)) + 100.0 * int(st[k].deck_won) / int(st[k].decks); n[g] = int(n.get(g, 0)) + 1
	var out := {}
	for g in sum: out[g] = float(sum[g]) / int(n[g])
	return out
static func flagged(st: Dictionary, mn: Dictionary, k: String) -> bool:
	## Past the band, and past what chance alone would explain (three standard errors: a card seldom drawn varies more, and with some 250 cards measured a looser bar flags a few by chance).
	var n := int(st[k].decks); return absf(off_of(st, mn, k)) > maxf(BAND, 3.0 * 50.0 / sqrt(maxf(1.0, n)))
static func off_of(st: Dictionary, mn: Dictionary, k: String) -> float:
	var g := ("s" if k.begins_with("spell:") else "c") + str(cost_of_key(k)); return 100.0 * int(st[k].deck_won) / int(st[k].decks) - float(mn.get(g, 50.0))
var tour_games := 300
var seed_ := 140

func _ready() -> void:
	await get_tree().process_frame
	var args := OS.get_cmdline_user_args()
	for a in args:
		if a.begins_with("--games="): games = int(a.split("=")[1])
		if a.begins_with("--tour="): tour_games = int(a.split("=")[1])
		if a.begins_with("--seed="): seed_ = int(a.split("=")[1])
	G.new_game("Sim", "meadow", 4242, 9)
	for b in DB.BIOMES: G.biome_level[b] = 9                          # every card can turn up
	var stats := {}
	if not "--no-sim" in args: stats = sim_cards()
	elif FileAccess.file_exists("/tmp/balance_cards.json"): stats = JSON.parse_string(FileAccess.get_file_as_string("/tmp/balance_cards.json"))
	if not "--no-tour" in args: sim_tours()
	write_ledger(stats)
	write_gear_ledger()
	print("BALANCE DONE")
	get_tree().quit()

# ------------------------------------------------------------------ every card's win rate when played
func random_deck(r: RandomNumberGenerator) -> Array:
	## Thirteen creatures, as often of each tier as the wild gives them (G.roll_species: many cheap, few dear, a boss now and then), and
	## seven spell cards drawn evenly from all of them, so every card turns up.
	var sps: Array = DB.species_list; var out := []; var have := {}; var tw := [0.0, 5.0, 4.0, 2.4, 1.1, 0.45, 0.25]; var tot := 0.0
	for sp in sps: tot += float(tw[clampi(int(DB.species[sp].tier), 1, 6)])
	while out.size() < 13:
		var x := r.randf() * tot; var sp: String = sps[0]
		for s2 in sps:
			x -= float(tw[clampi(int(DB.species[s2].tier), 1, 6)])
			if x <= 0.0: sp = s2; break
		if have.has(sp): continue
		have[sp] = true; out.append({"uid": -100 - out.size(), "sp": sp, "v": r.randi() % 3, "mods": [], "lvl": 1, "grade": "living", "gen": 0})
	var got := {}
	while out.size() < Ring.DECK:
		var id: String = Ring.SPELL_ORDER[r.randi() % Ring.SPELL_ORDER.size()]
		if got.has(id): continue
		got[id] = true; out.append(Ring.spell_card(id))
	return out

static func key_of(c: Dictionary) -> String: return "spell:" + String(c.spell) if Ring.is_spell(c) else "sp:" + String(c.sp)

func play(da: Array, dbk: Array, r: RandomNumberGenerator, sk := [0.9, 0.9], deep := [0, 0], played := [{}, {}]) -> Dictionary:
	var s := Ring.new_game(da, dbk, r.randi())
	while not Ring.finished(s):
		var f := int(s.first)
		for sd in [f, 1 - f]:
			for a in Ring.ai_turn(s, sd, float(sk[sd]), r, int(deep[sd])): played[sd][key_of(a[2])] = true
		Ring.resolve(s)
		if not Ring.finished(s): Ring.begin_round(s)
	return s

func sim_cards() -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = seed_; var n := {}; var w := {}; var dn := {}; var dw := {}; var t0 := Time.get_ticks_msec(); var draws := 0
	for g in games:
		var da := random_deck(r); var dbk := random_deck(r); var played := [{}, {}]
		var s := play(da, dbk, r, [0.9, 0.9], [0, 0], played); var win := Ring.winner(s)
		if win < 0: draws += 1; continue
		for sd in 2:
			for k in played[sd]: n[k] = int(n.get(k, 0)) + 1; w[k] = int(w.get(k, 0)) + (1 if sd == win else 0)
			for c in (da if sd == 0 else dbk):
				var k2 := key_of(c); dn[k2] = int(dn.get(k2, 0)) + 1; dw[k2] = int(dw.get(k2, 0)) + (1 if sd == win else 0)
		if g % 500 == 499: print("BALANCE %d games, %.0f s" % [g + 1, (Time.get_ticks_msec() - t0) / 1000.0])
	var out := {}
	for k in dn: out[k] = {"played": int(n.get(k, 0)), "won": int(w.get(k, 0)), "decks": int(dn[k]), "deck_won": int(dw.get(k, 0))}
	var f := FileAccess.open("/tmp/balance_cards.json", FileAccess.WRITE); f.store_string(JSON.stringify(out)); f.close()
	print("BALANCE %d games (%d drawn) in %.0f s" % [games, draws, (Time.get_ticks_msec() - t0) / 1000.0])
	var rows := []; var mn := means(out)
	for k in out:
		var dk := int(out[k].decks)
		if dk >= 150: rows.append([off_of(out, mn, k), k, dk, 100.0 * int(out[k].deck_won) / dk])
	rows.sort()
	var lo := rows.filter(func(x): return float(x[0]) < 0.0 and flagged(out, mn, String(x[1]))); var hi := rows.filter(func(x): return float(x[0]) > 0.0 and flagged(out, mn, String(x[1])))
	print("BALANCE average by cost: ", mn)
	print("BALANCE weakest for their cost: ", ", ".join(lo.map(func(x): return "%s %.0f%% (%+.1f, %d)" % [x[1], x[3], x[0], x[2]])))
	print("BALANCE strongest for their cost: ", ", ".join(hi.map(func(x): return "%s %.0f%% (%+.1f, %d)" % [x[1], x[3], x[0], x[2]])))
	return out

# ------------------------------------------------------------------ the tournaments against a reference deck
func reference_deck(r: RandomNumberGenerator) -> Array:
	## A careful player's deck about midway in strength (the strength of its eight best cards near DB.TOUR_REF).
	while true:
		var d := Ring.npc_deck(DB.BIOMES[r.randi() % DB.BIOMES.size()], r.randi(), 2.6)
		if absi(top8(d) - int(DB.TOUR_REF)) <= 8: return d
	return []

static func top8(d: Array) -> int:
	var p := d.map(func(c): return Ring.power(c)); p.sort(); p.reverse(); var t := 0
	for i in mini(8, p.size()): t += int(p[i])
	return t

func sim_tours() -> Array:
	var r := RandomNumberGenerator.new(); r.seed = seed_ + 1; var out := []
	for zi in DB.ZONE_ORDER.size(): G.biome_level[DB.ZONE_ORDER[zi]] = [1, 2, 2, 3, 3, 4, 5, 5, 6, 7, 8, 9][zi]      # the zones' levels as the world sets them
	for i in DB.TOURNEYS.size():
		var won := [0, 0, 0]; var tot := [0, 0, 0]
		for g in tour_games:
			var rnd := g % 3; var rate := 0.9 + 0.1 * r.randf() if (i >= 2 and r.randf() < (0.25 + 0.25 * rnd)) else r.randf() * 0.8
			var who := String(DB.TOUR_MASTERS[r.randi() % 3]) if rate >= 0.9 else "Sim Rival"
			var cfg: Dictionary = G.tour_cfg(i, rnd, who, r.randi(), rate)
			var flip := g % 2; var me := reference_deck(r)
			var s := play(me if flip == 0 else cfg.deck, cfg.deck if flip == 0 else me, r, [0.6, float(cfg.skill)] if flip == 0 else [float(cfg.skill), 0.6], [0, int(cfg.get("deep", 0))] if flip == 0 else [int(cfg.get("deep", 0)), 0])
			tot[rnd] += 1; won[rnd] += 1 if Ring.winner(s) == flip else 0
		var pct := [0, 1, 2].map(func(k): return 100.0 * won[k] / maxi(1, tot[k])); var avg: float = (pct[0] + pct[1] + pct[2]) / 3.0
		out.append(avg)
		print("BALANCE TOUR %s: the reference deck wins %.0f%% of its matches (%.0f / %.0f / %.0f by round), target %d%%" % [String(DB.TOURNEYS[i].name), avg, pct[0], pct[1], pct[2], int(DB.TOUR_TARGET[i])])
	return out

# ------------------------------------------------------------------ the ledger
func write_ledger(stats: Dictionary) -> void:
	var roles: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/card_roles.json"))
	var L := []
	L.append("# The card ledger")
	L.append("")
	L.append("Written by `tests/balance.gd` (run it with `--balance`); do not edit by hand. What sets each thing apart comes from `data/card_roles.json`; the rules every card must keep are in CLAUDE.md under \"Card design rules\". \"Win %%\" is, over %d simulated matches of random decks between careful players, how often a deck with the card in it won, then how often the player who played it won (the first is the fair measure: a dear card is played late, in games often already won). A card whose decks win more than %d points away from the average of cards of its cost is flagged (dear cards as a whole win a little less: they are a burden early in a match)." % [games, int(BAND)])
	L.append("")
	var mn := means(stats)
	var wr := func(k: String) -> String:
		if not stats.has(k) or int(stats[k].decks) < 150: return ""
		var p := 100.0 * int(stats[k].deck_won) / int(stats[k].decks); var flag := " ⚠" if flagged(stats, mn, k) else ""
		return "%.0f%% / %.0f%%%s" % [p, 100.0 * int(stats[k].won) / maxi(1, int(stats[k].played)), flag]
	# moves, keywords, abilities: how many creatures have each
	var crs := RingBudget.creatures(); var kw_n := {}; var tr_n := {}; var mv_n := {}
	for c in crs:
		for k in c.st.kw: kw_n[k] = int(kw_n.get(k, 0)) + 1
		if String(c.st.tr) != "": tr_n[c.st.tr] = int(tr_n.get(c.st.tr, 0)) + 1
		mv_n[c.st.pat] = int(mv_n.get(c.st.pat, 0)) + 1
	L.append("## Moves"); L.append(""); L.append("| Move | What it does | What sets it apart | Points | Creatures |"); L.append("|---|---|---|---|---|")
	for m in Ring.MOVE: L.append("| %s | %s | %s | %.2f | %d |" % [Ring.MOVE[m][0], Ring.MOVE[m][1], roles.move.get(m, "**missing**"), float(RingBudget.MOVE_VAL.get(m, 0.5)), int(mv_n.get(m, 0))])
	L.append(""); L.append("## Keywords"); L.append(""); L.append("| Keyword | What it does | What sets it apart | Points | Creatures |"); L.append("|---|---|---|---|---|")
	for k in Ring.KW_ORDER: L.append("| %s | %s | %s | %.2f | %d |" % [Ring.KW[k][0], Ring.KW[k][1], roles.kw.get(k, "**missing**"), float(RingBudget.KW_VAL.get(k, 0.5)), int(kw_n.get(k, 0))])
	L.append(""); L.append("## Abilities"); L.append(""); L.append("| Ability | What it does | What sets it apart | Points (flat + per step) | Creatures |"); L.append("|---|---|---|---|---|")
	for t in Ring.TRIG: L.append("| %s | %s | %s | %.2f + %.2f | %d |" % [t, String(Ring.TRIG[t][1]).replace("%d", "N"), roles.trig.get(t, "**missing**"), float(RingBudget.TR_VAL.get(t, [0, 0])[0]), float(RingBudget.TR_VAL.get(t, [0, 0])[1]), int(tr_n.get(t, 0))])
	# cards
	var fams := RingBudget.families(); var fam_of := {}
	for f in fams:
		for id in fams[f]: fam_of[id] = "%s (%d)" % [f.split("/")[2], (fams[f] as Array).size()] if (fams[f] as Array).size() > 1 else ""
	L.append(""); L.append("## Spell, utility, trap, gear and field cards"); L.append("")
	L.append("| Card | Kind | Cost | What it does | What sets it apart | Family | Win % |"); L.append("|---|---|---|---|---|---|---|")
	for id in Ring.SPELL_ORDER:
		var d: Dictionary = Ring.SPELLS[id]
		L.append("| %s | %s | %d | %s | %s | %s | %s |" % [d.name, d.kind, int(d.cost), d.text, roles.card.get(id, "**missing**"), fam_of.get(id, ""), wr.call("spell:" + String(id))])
	L.append(""); L.append("## Creatures"); L.append("")
	L.append("Attack and health are each tier's, at Common (rarer cards are stronger). \"Extras\" are the points of the creature's keywords, ability and move; \"Off\" is how far that sits from the middle of its tier (flagged past %.2f)." % RingBudget.SPREAD)
	L.append(""); L.append("| Creature | Tier | Atk/Hp | Move | Keywords | Ability | Extras | Off | Win % |"); L.append("|---|---|---|---|---|---|---|---|---|")
	crs.sort_custom(func(a, b): return int(a.tier) < int(b.tier) or (int(a.tier) == int(b.tier) and String(a.sp) < String(b.sp)))
	for c in crs:
		var st: Dictionary = c.st; var flag := " ⚠" if absf(float(c.off)) > RingBudget.SPREAD else ""
		L.append("| %s | %d | %d/%d | %s | %s | %s | %.2f | %+.2f%s | %s |" % [String(DB.species[c.sp].name), int(c.tier), int(st.atk), int(st.hp), Ring.MOVE[st.pat][0], Ring.kw_names(st.kw), Ring.trig_text(String(st.tr), int(st.tn)), float(c.extras), float(c.off), flag, wr.call("sp:" + String(c.sp))])
	L.append(""); L.append("## Problems"); L.append("")
	var probs: Array = RingBudget.spell_problems() + RingBudget.name_clashes() + RingBudget.creature_outliers().map(func(c): return "%s: extras %.2f against its tier's %.2f" % [c.sp, float(c.extras), float(c.mid)])
	for id in Ring.SPELL_ORDER:
		if not roles.card.has(id): probs.append("%s: nothing says what sets it apart" % id)
	L.append("None." if probs.is_empty() else "\n".join(probs.map(func(p): return "- " + String(p))))
	var f := FileAccess.open("res://docs/card_ledger.md", FileAccess.WRITE); f.store_string("\n".join(L) + "\n"); f.close()
	print("BALANCE ledger written: %d problems" % probs.size())
	for p in probs: print("BALANCE PROBLEM ", p)

# ------------------------------------------------------------------ the gear ledger
func write_gear_ledger() -> void:
	## docs/gear_ledger.md: every piece of armor's stats and worth (GearBudget), crafted and from the zones, and what the rules find.
	var L := ["# The gear ledger", "", "Written by `tests/balance.gd`; do not edit by hand. Worth is a piece's stats counted in points of health (`GearBudget.WORTH`). The rules are at the top of `src/gear_budget.gd`.", ""]
	L.append("## Crafted"); L.append(""); L.append("| Slot | Grade | Name | Stats | Worth | Gold |"); L.append("|---|---|---|---|---|---|")
	for slot in ["head", "body", "hands", "feet", "charm"]:
		for g in range(1, 7):
			var d := DB.gear("%s_%d" % [slot, g]); L.append("| %s | %d | %s | %s | %.0f | %d |" % [slot, g, d.name, str(d.stats), GearBudget.worth(d.stats), int(d.cost.get("gold", 0))])
	L.append(""); L.append("## From the zones"); L.append(""); L.append("| Zone | Grade | Piece | Stats | Worth | Crafted beside it |"); L.append("|---|---|---|---|---|---|")
	for zi in DB.ZONE_ORDER.size():
		for si in 2:
			for slot in ["head", "body", "hands", "feet"]:
				var d2 := DB.gear("%s_%d" % [slot, 100 + zi * 2 + si])
				L.append("| %s | %.1f | %s | %s | %.0f | %.0f |" % [DB.ZONE_ORDER[zi], float(DB.ZONE_GRADE[zi]), d2.name, str(d2.stats), GearBudget.worth(d2.stats), GearBudget.crafted(slot, float(DB.ZONE_GRADE[zi]))])
	var probs := GearBudget.problems()
	L.append(""); L.append("## Problems"); L.append(""); L.append("None." if probs.is_empty() else "\n".join(probs.map(func(p): return "- " + String(p))))
	var f := FileAccess.open("res://docs/gear_ledger.md", FileAccess.WRITE); f.store_string("\n".join(L) + "\n"); f.close()
	print("BALANCE gear ledger written: %d problems" % probs.size())
	for p in probs: print("BALANCE GEAR ", p)
