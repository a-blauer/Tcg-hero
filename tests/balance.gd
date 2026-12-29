extends Node
## 1.4.0: the card game's balance, measured, and the card ledger written from it.
##   godot --headless --path . -- --balance [--games=4000] [--tour=300] [--styles=0] [--no-sim] [--no-tour] [--seed=N]
## 1. Plays --games matches of random decks against each other (every creature and every spell card turns up), both players careful,
##    and counts, for every card, how often the player who played it won. Writes them to /tmp/balance_cards.json.
## 2. Plays an ordinary player's deck (reference_deck) through each tournament, round by round, and prints how
##    often it wins a match there against the targets (DB.TOUR_TARGET).
## 3. Writes docs/card_ledger.md: every keyword and card, what it does, what it is for, and its win rate.
## 4. 1.27.0: --styles=4000 plays decks built for one plan (Ring.STYLE) against each other: how often each kind of deck wins, and how its cards do in it. A card
##    that needs others round it (a pack, dead creatures, spells) is weak in a random deck and has to be good in its own.
var games := 10000
const BAND := 6.0          # aim for 5 points; flag past 6, since changing one card moves the others by about a point
## (a dear card is a burden early in a match, so dear cards as a whole win a little less: each is measured against its own cost)
static func cost_of_key(k: String) -> int:
	return int(Ring.SPELLS[k.substr(6)].cost) if k.begins_with("spell:") else int(Ring.row(k.substr(3)).cost)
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
	for a in args:
		if a.begins_with("--styles="): sim_styles(int(a.split("=")[1]))
		if a.begins_with("--ablate="): ablate(a.split("=")[1].split(",")[0], int(a.split("=")[1].split(",")[1]))
	if not "--no-tour" in args: sim_tours()
	write_ledger(stats)
	write_gear_ledger()
	print("BALANCE DONE")
	get_tree().quit()

# ------------------------------------------------------------------ every card's win rate when played
func random_deck(r: RandomNumberGenerator) -> Array:
	## Thirteen creatures, more cheap ones than dear ones, as in a deck somebody would play, and seven spell cards drawn evenly from all of them, so every card turns up.
	var sps: Array = DB.species_list; var out := []; var have := {}; var tw := [0.0, 1.0, 1.0, 0.9, 0.9, 0.7, 0.45, 0.45, 0.45]; var tot := 0.0
	for sp in sps: tot += float(tw[clampi(int(Ring.row(sp).cost), 1, 8)])
	while out.size() < 13:
		var x := r.randf() * tot; var sp: String = sps[0]
		for s2 in sps:
			x -= float(tw[clampi(int(Ring.row(s2).cost), 1, 8)])
			if x <= 0.0: sp = s2; break
		if have.has(sp): continue
		have[sp] = true; out.append({"uid": -100 - out.size(), "sp": sp, "v": 0, "mods": [], "lvl": 1, "grade": "living", "gen": 0})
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

# ------------------------------------------------------------------ 1.27.0: decks with a plan
func style_deck(style: String, r: RandomNumberGenerator) -> Array:
	## Twelve creatures that belong in this kind of deck, one for each step of its curve, no more than two alike, and its eight other cards.
	var st: Dictionary = Ring.STYLE[style]; var out := []; var have := {}; var mine: Array = DB.species_list.filter(func(sp): return style == "balanced" or String(Ring.row(sp).deck).split(",").has(style))
	for want in st.curve:
		for off in [0, 1, -1, 2, -2, 3, -3]:
			var can: Array = mine.filter(func(sp): return int(Ring.row(sp).cost) == int(want) + off and int(have.get(sp, 0)) < Ring.COPIES)
			if can.is_empty(): continue
			var sp: String = can[r.randi() % can.size()]; have[sp] = int(have.get(sp, 0)) + 1; out.append({"uid": -100 - out.size(), "sp": sp, "v": 0, "mods": [], "lvl": 1, "grade": "living", "gen": 0}); break
	for id in (Ring.STYLE.balanced.spells if "--same-spells" in OS.get_cmdline_user_args() else st.spells): out.append(Ring.spell_card(String(id)))
	return out
func ablate(style: String, n: int) -> void:
	## What each of the eight other cards of a kind of deck brings it: how often it wins against the rest with that card taken out for a Barkskin.
	var r := RandomNumberGenerator.new(); r.seed = seed_ + 9; var ks: Array = Ring.STYLE.keys().filter(func(k): return k != style)
	for out_ in [""] + (Ring.STYLE[style].spells as Array):
		var won := 0
		for g in n:
			var da := style_deck(style, r); var dbk := style_deck(String(ks[r.randi() % ks.size()]), r)
			for i in da.size(): if Ring.is_spell(da[i]) and String(da[i].spell) == String(out_): da[i] = Ring.spell_card("bark")
			won += 1 if Ring.winner(play(da, dbk, r)) == 0 else 0
		print("BALANCE ABLATE %s without %s: wins %.0f%%" % [style, out_, 100.0 * won / n])
func sim_styles(n: int) -> void:
	var r := RandomNumberGenerator.new(); r.seed = seed_ + 5; var ks: Array = Ring.STYLE.keys(); var won := {}; var tot := {}; var cn := {}; var cw := {}; var rounds := 0; var t0 := Time.get_ticks_msec()
	for g in n:
		var a: String = ks[r.randi() % ks.size()]; var b: String = ks[r.randi() % ks.size()]
		if a == b: continue
		var da := style_deck(a, r); var dbk := style_deck(b, r); var s := play(da, dbk, r); var w := Ring.winner(s); rounds += int(s.round)
		if w < 0: continue
		for q in [[a, b, w == 0, da], [b, a, w == 1, dbk]]:
			var key := String(q[0]) + "|" + String(q[1]); tot[key] = int(tot.get(key, 0)) + 1; won[key] = int(won.get(key, 0)) + (1 if q[2] else 0); tot[q[0]] = int(tot.get(q[0], 0)) + 1; won[q[0]] = int(won.get(q[0], 0)) + (1 if q[2] else 0)
			var once := {}
			for c in q[3]:
				var ck := String(q[0]) + "|" + key_of(c)
				if once.has(ck): continue
				once[ck] = true; cn[ck] = int(cn.get(ck, 0)) + 1; cw[ck] = int(cw.get(ck, 0)) + (1 if q[2] else 0)
	print("BALANCE STYLES %d games in %.0f s, %.1f rounds on average" % [n, (Time.get_ticks_msec() - t0) / 1000.0, float(rounds) / maxi(1, n)])
	for a in ks: print("BALANCE STYLE %-9s wins %.0f%%: %s" % [a, 100.0 * won.get(a, 0) / maxi(1, tot.get(a, 0)), ", ".join(ks.filter(func(b): return b != a).map(func(b): return "%s %.0f" % [b, 100.0 * won.get(a + "|" + b, 0) / maxi(1, tot.get(a + "|" + b, 0))]))])
	for a in ks:
		var base: float = 100.0 * won.get(a, 0) / maxi(1, tot.get(a, 0)); var rows := []
		for ck in cn:
			if String(ck).begins_with(a + "|") and int(cn[ck]) >= 60: rows.append([100.0 * cw[ck] / cn[ck] - base, String(ck).get_slice("|", 1).trim_prefix("sp:"), int(cn[ck])])
		rows.sort(); rows.reverse(); print("BALANCE IN %s: %s" % [a, ", ".join(rows.map(func(x): return "%s %+.0f" % [x[1], x[0]]))])

# ------------------------------------------------------------------ the tournaments against a reference deck
func reference_deck(r: RandomNumberGenerator) -> Array:
	## An ordinary player's deck: a plan, and some choice of cards for it.
	var zs := []; for i in 3: zs.append(DB.BIOMES[r.randi() % DB.BIOMES.size()])
	return Ring.built_deck(String(Ring.STYLE.keys()[r.randi() % Ring.STYLE.size()]), zs, r.randi(), 2.0, 24)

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
	var crs := RingBudget.creatures(); var kw_n := {}
	for c in crs:
		for k in c.st.kw: kw_n[k] = int(kw_n.get(k, 0)) + 1
	L.append("## Keywords"); L.append(""); L.append("| Keyword | What it does | What sets it apart | Creatures |"); L.append("|---|---|---|---|")
	for k in Ring.KW_ORDER: L.append("| %s | %s | %s | %d |" % [Ring.KW[k][0], Ring.KW[k][1], roles.kw.get(k, "**missing**"), int(kw_n.get(k, 0))])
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
	L.append("Every one does something no other does. They are the same at every rarity. The numbers are attack, health and speed."); L.append("")
	L.append("| Creature | Zone | Cost | Atk/Hp/Spd | Keywords | On the card | Good for | Win % |"); L.append("|---|---|---|---|---|---|---|---|")
	crs.sort_custom(func(x, y): return int(x.st.cost) < int(y.st.cost) or (int(x.st.cost) == int(y.st.cost) and String(x.sp) < String(y.sp)))
	for c in crs:
		var st: Dictionary = c.st; L.append("| %s | %s | %d | %d/%d/%d | %s | %s | %s | %s |" % [String(DB.species[c.sp].name), String(DB.species[c.sp].biome), int(st.cost), int(st.atk), int(st.hp), int(st.spd), Ring.kw_names(st.kw), String(st.text), String(st.tip), wr.call("sp:" + String(c.sp))])
	L.append(""); L.append("## Problems"); L.append("")
	var probs: Array = RingBudget.spell_problems() + RingBudget.name_clashes() + RingBudget.creature_problems()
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
