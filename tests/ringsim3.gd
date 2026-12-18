extends Node
## 0.59.0: what one spell or utility card is worth. Two decks of the same make (13 creatures from all zones, six plain spells); one of them also
## carries the card. How often the deck WITH the card wins is the card's worth: 50% is a card that does nothing.
##   godot --headless --path . -- --ringsim3 [--part=0/2] [--games=240] [--cards=a,b]
func game(da: Array, dbk: Array, rng: RandomNumberGenerator) -> Dictionary:
	var s := Ring.new_game(da, dbk, rng.randi())
	while not Ring.finished(s):
		var f := int(s.first); Ring.ai_turn(s, f, 0.9, rng, 0); Ring.ai_turn(s, 1 - f, 0.9, rng, 0); Ring.resolve(s)
		if not Ring.finished(s): Ring.begin_round(s)
	return s
func deck(r: RandomNumberGenerator, extra: String, skip: String) -> Array:
	var keep := G.rng; G.rng = r; var out := []
	for i in 13:
		var inst := G.make_inst(G.roll_species(DB.BIOMES[r.randi() % 12]), 1, 2.0); out.append({"uid": -100 - i, "sp": inst.sp, "v": inst.v, "mods": inst.mods, "lvl": 1, "grade": "living", "gen": 0})
	G.rng = keep
	for id in ["spark", "mend", "whet", "firebolt", "snare", "insight", "tonic"]:
		if id != skip and out.size() < 19: out.append(Ring.spell_card(id))
	if extra != "": out.append(Ring.spell_card(extra))
	return out
func _ready() -> void:
	await get_tree().process_frame
	G.new_game("Sim", "meadow", 4242, 9); var rng := RandomNumberGenerator.new(); rng.seed = 11
	var ids: Array = Ring.SPELL_ORDER.duplicate(); var games := 240; var part := 0; var parts := 1
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--cards="): ids = Array(a.split("=")[1].split(","))
		if a.begins_with("--games="): games = int(a.split("=")[1])
		if a.begins_with("--part="): part = int(a.split("=")[1].split("/")[0]); parts = int(a.split("=")[1].split("/")[1])
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--master="):                                   # how often a master (deep 2) beats a careful player with the same kind of deck
			var w2 := 0; var t2 := 0
			for g in int(a.split("=")[1]):
				var b: String = DB.BIOMES[rng.randi() % 12]; var flip := g % 2; var s := Ring.new_game(Ring.npc_deck(b, rng.randi(), 2.0), Ring.npc_deck(b, rng.randi(), 2.0), rng.randi())
				while not Ring.finished(s):
					var f := int(s.first); Ring.ai_turn(s, f, 1.0, rng, 2 if f == flip else 0); Ring.ai_turn(s, 1 - f, 1.0, rng, 2 if 1 - f == flip else 0); Ring.resolve(s)
					if not Ring.finished(s): Ring.begin_round(s)
				if Ring.winner(s) >= 0: t2 += 1; w2 += 1 if Ring.winner(s) == flip else 0
			print("MASTER beats careful in %.1f%% of %d games" % [100.0 * w2 / max(1, t2), t2]); get_tree().quit(); return
	for k in ids.size():
		if k % parts != part: continue
		var id: String = ids[k]; var w := 0; var t := 0; var played := 0; var rounds := 0
		for g in games:
			var flip := g % 2; var with := deck(rng, id, id); var without := deck(rng, "", id)
			var s := game(with if flip == 0 else without, without if flip == 0 else with, rng); rounds += int(s.round)
			if Ring.winner(s) >= 0: t += 1; w += 1 if Ring.winner(s) == flip else 0
			if not (s.hand[flip] as Array).any(func(c): return Ring.is_spell(c) and String(c.spell) == id) and not (s.deck[flip] as Array).any(func(c): return Ring.is_spell(c) and String(c.spell) == id): played += 1
		print("CARD %-12s cost %d rarity %d  wins %3.0f%%  played in %3.0f%% of games  %.1f rounds" % [id, int(Ring.SPELLS[id].cost), Ring.rarity_of(id), 100.0 * w / max(1, t), 100.0 * played / games, rounds / float(games)])
	get_tree().quit()
