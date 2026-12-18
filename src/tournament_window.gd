class_name TournamentWindow
extends GameWindow
## The steward's table on Champions' Isle: three cups, three matches each, one loss and you are out.

const CUPS := [
	{"name": "Copper Cup", "fee": 40, "need": 50, "prize": 400, "v": 2, "skill": 0.45, "luck": 1.5, "lo": 1, "hi": 3, "rivals": ["Pell the Farmhand", "Old Marrow", "Captain Ibis"]},
	{"name": "Silver Cup", "fee": 150, "need": 80, "prize": 1500, "v": 3, "skill": 0.7, "luck": 3.0, "lo": 3, "hi": 6, "rivals": ["Sister Vane", "Thane Orrick", "The Glassmaker"]},
	{"name": "Gold Cup", "fee": 500, "need": 105, "prize": 5000, "v": 4, "skill": 0.95, "luck": 5.0, "lo": 6, "hi": 9, "rivals": ["Lady Ashgrove", "Corvane of the Dunes", "Maelis, the Champion"]}]

func _init(h) -> void:
	hud = h; frame("The tournament", 604, 0); rebuild()

func won() -> int: return int(G.state.get("cup_best", -1))

func refresh() -> void:
	## The deck you would bring across the top; the three cups side by side beneath it, each with its prize, its three opponents and what stands in the way.
	var deck := G.ring_deck(); var pw := Ring.deck_power(G.deck_cards().slice(0, 8)); var full := deck.size() >= Ring.DECK      # strength is still told by your eight best-placed creatures, as the cups were set by
	body.add_child(UIKit.page_head("Champions' Isle", "Three Ring matches in a row. Lose one and you are out for the day.", [["%d/%d" % [deck.size(), Ring.DECK], "Deck"], [str(pw), "Strength"], ["%d/3" % (won() + 1), "Cups won"]]))
	if not full: body.add_child(UIKit.label("A tournament deck needs all twenty cards: creatures, spells and utility together. Open your cards (%s) and fill it." % G.key_name("cards"), "Red", true))
	var row := UIKit.hbox(6); row.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(row)
	for i in CUPS.size():
		var c: Dictionary = CUPS[i]; var done: bool = won() >= i
		var why := ""
		if i > won() + 1: why = "Win the %s first." % CUPS[i - 1].name
		elif not full: why = "Needs a full deck of %d cards." % Ring.DECK
		elif pw < int(c.need): why = "Needs deck strength %d. Yours is %d. Use stronger creatures and rarer forms." % [c.need, pw]
		elif int(G.state.get("cup_day", {}).get(str(i), -1)) == int(G.state.day): why = "You were knocked out today. Come back tomorrow."
		elif G.funds() < Coin.q(int(c.fee)): why = "You are %s gold short of the entry fee." % Coin.s((int(c.fee) - G.funds()))
		var pc := PanelContainer.new(); pc.theme_type_variation = "CardOn" if why == "" else "Card"; pc.size_flags_horizontal = Control.SIZE_EXPAND_FILL; pc.custom_minimum_size.y = 196; row.add_child(pc)
		var col := UIKit.vbox(3); pc.add_child(col)
		var head := UIKit.hbox(4); col.add_child(head); var cup := UIKit.icon_rect("star"); cup.modulate = [Color("d08a52"), Color("d8dde6"), Color("ffd24a")][i]; cup.size_flags_vertical = Control.SIZE_SHRINK_CENTER; head.add_child(cup)
		head.add_child(UIKit.label(String(c.name), "Title")); head.add_child(UIKit.spacer())
		head.add_child(UIKit.chip("Won", "Good") if done else (UIKit.chip("Open", "Warn") if why == "" else UIKit.chip("Locked", "")))
		var figs := UIKit.hbox(4); col.add_child(figs); figs.add_child(UIKit.stat(Coin.s(int(c.prize)), "gold prize")); figs.add_child(UIKit.stat(["Common", "Uncommon", "Rare", "Epic", "Mythic"][int(c.v)], "card prize")); figs.add_child(UIKit.stat(Coin.s(int(c.fee)), "entry fee"))
		col.add_child(HSeparator.new()); col.add_child(UIKit.label("Opponents", "Caption"))
		for ri in 3: col.add_child(UIKit.label("%d. %s" % [ri + 1, String(c.rivals[ri])], "Soft"))
		col.add_child(UIKit.label("Deck strength %d or more" % int(c.need), "Caption"))
		var gap := UIKit.spacer(); gap.size_flags_vertical = Control.SIZE_EXPAND_FILL; col.add_child(gap)
		if why != "": col.add_child(UIKit.label(why, "Red", true))
		var b := UIKit.button("Enter again" if done else "Enter", func(): _enter(i), "Primary" if why == "" else "Small"); b.disabled = why != ""; col.add_child(b)

func _enter(i: int) -> void:
	var c: Dictionary = CUPS[i]
	if not G.pay({"gold": int(c.fee)}): return
	G.state.stats["cups"] = int(G.state.stats.get("cups", 0)) + 1; G.flag("cup"); G.add_rep(50); Sfx.play("level_up", 0.6)
	var hh = hud; hh.close_window(false); hh.open(RingWindow.new(hh, TournamentWindow.match_cfg(i, 0)))

static func match_cfg(i: int, round_: int) -> Dictionary:
	var c: Dictionary = CUPS[i]; var pool := []
	for b in DB.BIOMES:
		if G.biome_level.get(b, 1) >= int(c.lo) and G.biome_level.get(b, 1) <= int(c.hi): pool.append(b)
	if pool.is_empty(): pool = DB.BIOMES.duplicate()
	var b: String = pool[hash([G.state.seed, G.state.day, i, round_]) % pool.size()]
	var deck := Ring.npc_deck(b, hash([G.state.seed, G.state.day, i, round_, 7]), float(c.luck) + round_ * 0.6)
	var stage: String = ["First match", "Semi-final", "Final"][round_]
	return Ring.master({"name": c.rivals[round_], "deck": deck, "skill": min(1.0, float(c.skill) + round_ * 0.08), "actor": "actors/trader", "can_again": false, "again_win": "Next match", "title": "%s, %s" % [c.name, stage.to_lower()],
		"on_again": func(w): var hh = w.hud; hh.close_window(false); hh.open(RingWindow.new(hh, TournamentWindow.match_cfg(i, round_ + 1))),
		"on_end": func(w: int) -> Array:
			if w != 0:
				var cd: Dictionary = G.state.get("cup_day", {}); cd[str(i)] = int(G.state.day); G.state["cup_day"] = cd
				return ["%s: out of the %s." % [stage, c.name], "The entry fee is not refunded."]
			if round_ < 2: return ["%s won. %s is next." % [stage, c.rivals[round_ + 1]]]
			G.gain(int(c.prize)); G.state["cup_best"] = max(int(G.state.get("cup_best", -1)), i)
			var inst := G.make_inst(G.roll_species(b), 1, 3.0); inst.v = max(int(inst.v), int(c.v)); var card := G.make_card(inst)
			G.toast.emit("You won the %s!" % c.name, "star")
			return ["The %s is yours!" % c.name, "%s gold and a new card: %s." % [Coin.s(c.prize), G.inst_name(card)]]}, String(c.rivals[round_]), hash([G.state.seed, G.state.day, i, round_, 7]), float(c.luck) + round_ * 0.6)
