class_name DigThings
extends Node2D
## What can be used in the caverns of the dig and is there for nobody else: the lift, the hatch to the shop's stock, crystals worth breaking, lodes too big for a pick, whoever sits down here
## (a trader, card players, miners), and the places somebody laid out by hand (Scenes). Each is set down as you come near and put away again.
var l: DigLife; var d: Dig; var w: World
var list: Array = []              # {id, kind, pos, t, cave, nodes}
var scenes: Array = []            # [the scene, where its middle is, its zone]
func setup(life: DigLife) -> void:
	l = life; d = life.d; w = life.w
	if Dig.lv >= DigThemes.LAST: var k: Dictionary = d.gen.caves[1]; var tl := Vector2i(int(k.at.x), int(k.at.y - k.r.y) + 1); list.append({"id": "lastwall", "kind": "wall", "pos": Dig.p_of(tl), "tile": tl, "t": {}, "cave": 2, "nodes": []})
## Your grandmother dug here long before you. She left a note at every landing: the first line is good to know, the second is only her.
const NOTES := {"forest": ["Brambles only grow in the dark. Put up lights behind you.", "Found a bear asleep down here. I left it that way."], "autumn": ["If the wall hums, there are wasps in it. Use the smoker before you dig.", "The straw gets into everything. Bring a brush."],
	"coast": ["Drops on a wall mean water behind it. Stand to one side when you break it.", "Somebody lost a whole ship down here. Don't ask me how."], "swamp": ["Never bring a torch near the green air. I miss my eyebrows.", "The mud took my left boot. If you find it, you can keep it."],
	"fungal": ["Cut down the big mushroom first. Then the air clears by itself.", "This is the prettiest place I have ever seen. Don't stay long."], "steppe": ["When the ground shakes, get under a beam. No beam? Build one.", "I dropped my lunch into a chasm. I never heard it land."],
	"desert": ["Loose sand fills a tunnel in no time. Beams hold it back.", "I found a bakery. The bread was not good anymore."], "barrens": ["Don't stand around in the dark here. Count your torches first.", "I don't know what these bones belonged to, and I'm fine with that."],
	"volcanic": ["If the rock glows, there is lava behind it. Break it and run.", "You can fry an egg on the floor. I checked."], "crystal": ["Watch for the thin line. The lightning comes right after it.", "The crystals hum at night. It's a nice song."],
	"tundra": ["Light a fire before you are cold, not after.", "My fingers are too cold to write m"]}
const LAST_NOTE := ["There is writing scratched into the wall: \"I got this far.\"", "\"My knees won't take me home again if I stay longer. Somebody finish this for me.\"", "And under that, smaller: \"Eat something. You look pale.\""]
func _note(q: Dictionary, s: Node2D, lines: Array, nm: String, up: float) -> void:
	if not is_instance_valid(s): return
	var k := int(s.get_meta("said", 0)); s.set_meta("said", k + 1); Sfx.play("paper", 0.7); Speech.say(s, nm, String(lines[k % lines.size()]), up); if k == 0 and not Dig.st().has("note"): Dig.st()["note"] = 1; G.teach(0.02)
func add(p: Dictionary, t: Dictionary) -> void:
	if list.any(func(q): return q.id == p.id): return
	var tl := Vector2i(int(t.x), int(t.y)); var kind := String(t.kind); list.append({"id": String(p.id), "kind": kind, "pos": Dig.p_of(tl) + Vector2(0, 4), "tile": tl, "t": t, "cave": int(p.cave), "nodes": []})
	if kind in ["hatch", "gem", "player", "trader", "miner", "note"] and not (kind == "miner" and DigRescue.over(String(p.id))): w.solid[Dig.world_i(tl.x, tl.y)] |= 2
	if kind == "lift":
		for x in range(-1, 2): w.solid[Dig.world_i(tl.x + x, tl.y)] |= 2
	if kind == "deeplode":
		for y in 2: for x in range(-2, 3): w.solid[Dig.world_i(tl.x + x, tl.y - y)] |= 2
	if kind in ["player", "trader", "miner"]: _way_down(d.gen.caves[int(p.cave) - 1], Vector2(tl), kind == "trader")
func _way_down(c: Dictionary, who: Vector2, goods: bool) -> void:
	## 2.1.2: whoever is down here came down somehow ("There needs to be a ladder or some sort of visual with these to make it make sense how she got here").
	var id := "ladder:%d" % int(c.id)
	if list.any(func(q): return q.id == id): return
	var kept: Dictionary = Dig.st().get_or_add("ladder", {}); var key := str(int(c.id)); var at := []      # (it stays where it first stood, whatever is built or cleared away around it)
	if kept.get(key) is Array and (kept[key] as Array).size() == 2: var i := clampi(int(kept[key][0]), 0, Dig.W * Dig.H - 1); if int(d.gen.cav[i]) == int(c.id): at = [Vector2i(i % Dig.W, i / Dig.W), clampi(int(kept[key][1]), -1, 1)]
	if at.is_empty(): at = DigLadder.spot(d, c, who, goods)
	if at.is_empty(): return
	kept[key] = [int(at[0].y) * Dig.W + int(at[0].x), int(at[1])]
	var tl: Vector2i = at[0]; list.append({"id": id, "kind": "ladder", "pos": Dig.p_of(tl) + Vector2(0, 4), "tile": tl, "t": {"goods": int(at[1])}, "cave": int(c.id), "nodes": []}); w.solid[Dig.world_i(tl.x, tl.y)] |= 2
func scene(c: Dictionary) -> void:
	for s in Scenes.of(d.gen.z): if String(s.id) == String(c.scene) and not scenes.any(func(q): return q[0] == s):
		scenes.append([s, Dig.p_of(Vector2i(c.at)) + Vector2(0, 4), d.gen.z])
		if not (s.get("folk", []) as Array).is_empty(): var a: Array = s.folk[0].at; _way_down(c, Vector2(Vector2i(c.at)) + Vector2(float(a[0]), float(a[1])), true)
func scene_name(id: String) -> String:
	for s in Scenes.of(d.gen.z): if String(s.id) == id: return String(s.name).substr(0, 1).to_upper() + String(s.name).substr(1)
	return "Strange place"
func near() -> void:
	var pp: Vector2 = w.player.position
	for q in list:
		var e: float = (q.pos as Vector2).distance_to(pp)
		if e < 430.0 and (q.nodes as Array).is_empty() and not _gone(q): _show(q)
		elif e > 560.0 and not (q.nodes as Array).is_empty(): _hide(q)
		elif q.kind == "deeplode" and not (q.nodes as Array).is_empty():      # (a drill is at it, perhaps, or a friend's)
			for th in w.town.things: if str(th.get("poi", "")) == "own:" + String(q.id): var n := left(q); th["text"] = "%s  (%d left)" % [lode_name(), n] if n > 0 else "This lode is empty"
	for q in list.duplicate():
		if q.kind == "miner": DigRescue.near(self, q, (q.pos as Vector2).distance_to(pp))
		elif q.kind == "ladder" and not (q.nodes as Array).is_empty() and q.nodes[0].broken != DigRescue.broken(d, int(q.cave)): again.call_deferred(String(q.id))      # (a friend has mended it)
func _gone(q: Dictionary) -> bool: return (q.kind == "gem" and Dig.st().took.has(q.id)) or (q.kind == "miner" and DigRescue.over(String(q.id)) and not q.has("just")) or (q.kind == "lostpack" and Dig.st().took.has("h2:" + String(q.of)))      # (whoever you helped has climbed out)
func _hide(q: Dictionary) -> void:
	q.erase("just"); q.erase("man")
	for n in q.nodes: if is_instance_valid(n): n.queue_free()
	q.nodes = []; w.town.things = w.town.things.filter(func(th): return str(th.get("poi", "")) != "own:" + String(q.id))
func clear() -> void:
	for q in list: _hide(q)
func again(id: String) -> void:
	for q in list: if q.id == id: _hide(q)
	near()

func _pic(q: Dictionary, prop: String, at: Vector2, solid := true) -> Sprite2D:
	var s := Sprite2D.new(); s.texture = DB.prop_tex(prop) if DB.props.has(prop) else thing_tex(prop); s.centered = false; s.offset = Vector2(-s.texture.get_width() / 2, -s.texture.get_height() + 4); s.position = at; w.ents.add_child(s); q.nodes.append(s); return s
static var _info := {}
const RIG_CELL := 72; const RIG_FOOT := 58; const RIG_TURNS := 4      # assets/dig/rigs.png (art570_rigs.py): its cells are this wide and high, it stands on this row of them, and it has so many pictures for each side
static func rig_row(up: Dictionary) -> int:
	## 2.2.0: which of the machines it is, by what it has been given.
	return (4 if int(up.get("wide", 0)) > 0 else clampi(int(up.get("saw", 0)), 0, 3)) + 5 * (clampi(int(up.get("hopper", 0)), 0, 2) + 3 * clampi(int(up.get("boiler", 0)), 0, 1))
static func rig_tex(up: Dictionary, frame := 0) -> AtlasTexture: return DB.atlas("dig/rigs", Rect2(frame * RIG_CELL, rig_row(up) * RIG_CELL, RIG_CELL, RIG_CELL))
static func thing_tex(id: String, frame := 0) -> AtlasTexture:
	if id == "dg_digger": return DB.atlas("dig/rigs", Rect2(frame * RIG_CELL + 13, 24, 48, 38))      # (by itself, for a list: a new one, without the room round it)
	if _info.is_empty(): _info = DB._json("res://data/dig_things.json")
	var r: Array = _info[id]; return DB.atlas("dig/things", Rect2(int(r[0]) + frame * int(r[2]), r[1], r[2], r[3]))
func _use(q: Dictionary, text: String, cb: Callable, r := 34.0, off := Vector2.ZERO) -> void: w.town.things.append({"pos": q.pos + off, "r": r, "text": text, "cb": cb, "poi": "own:" + String(q.id)})
func _man(q: Dictionary, who: String, at: Vector2, frame := 17, hue := -1.0) -> Sprite2D:
	var g := Sprite2D.new(); g.set_meta("net_mirror", true); g.texture = DB.t("actors/" + who); g.hframes = 17; g.vframes = Looks.ROWS; g.offset = Vector2(0, -17); g.frame = frame; g.position = at; Looks.vary(g, g.texture.resource_path, hue); w.ents.add_child(g); g.add_child(Looks.shadow(16, 5)); q.nodes.append(g)
	var tw := g.create_tween().set_loops(); tw.tween_property(g, "scale:y", 1.018, 0.9).set_trans(Tween.TRANS_SINE); tw.tween_property(g, "scale:y", 1.0, 0.9).set_trans(Tween.TRANS_SINE); return g
func _light(q: Dictionary, kind: String, at: Vector2, k := 1.0) -> void: q.nodes.append(Lighting.spot(w.light_root, kind, at, k))

func _show(q: Dictionary) -> void:
	match String(q.kind):
		"lift":
			var s := _pic(q, "dg_lift", q.pos + Vector2(0, 8)); s.z_index = 0; _light(q, "lantern", q.pos + Vector2(0, -20), 1.0); _use(q, "Take the lift", func(): w.hud.open(DigLift.new(w.hud)), 40.0, Vector2(0, 10))
		"hatch":
			_pic(q, "dg_hatch", q.pos + Vector2(0, 5)); _use(q, "Send your things up to the shop", _send_up.bind(q), 34.0, Vector2(0, 8))
		"gem":
			var g := int(q.t.get("g", 3)); _pic(q, "dg_gem_%d" % g, q.pos + Vector2(0, 4)); q.nodes.append(Lighting.spot(w.light_root, "glowshroom", q.pos + Vector2(0, -8), 0.8, Color(DB.ESSENCE_COL[g]))); _use(q, "Break the crystal open", _break.bind(q), 30.0)
		"deeplode":
			var ore := ore_of(); _pic(q, "dg_lode_" + ore, q.pos + Vector2(0, 10)); var n: int = left(q)
			_use(q, "%s  (%d left)" % [lode_name(), n] if n > 0 else "This lode is empty", func():
				if n > 0: G.toast.emit("Too big for a pick. Put an Ore Drill next to it (%s) and it digs the ore out for you." % G.key_name("build"), "lock"); Sfx.play("dig_stone", 0.7), 62.0, Vector2(0, 14))
		"note":
			var s := _pic(q, "d_signpost", q.pos + Vector2(0, 3)); _use(q, "Read your grandmother's note", func(): _note(q, s, NOTES.get(d.gen.z, NOTES.forest), "Your grandmother", 34.0), 24.0, Vector2(0, 8))
		"wall":
			if not G.state.get("ended", false): return
			var o := Node2D.new(); o.position = q.pos + Vector2(0, 6); w.ents.add_child(o); q.nodes.append(o); _light(q, "candle", q.pos + Vector2(0, -8), 1.2); _use(q, "Look at the wall", func(): _note(q, o, LAST_NOTE, "The last wall", 30.0), 34.0, Vector2(0, 10))
		"player": _player(q)
		"trader":
			var who: Array = TRADERS[absi(hash(q.id)) % 3]; _man(q, String(who[0]), q.pos); _light(q, "lantern", q.pos + Vector2(16, -22), 0.9); _use(q, "Trade with %s" % String(who[1]), func(): w.hud.open(DigTrade.new(w.hud, String(who[0]), String(who[1]), String(q.id))), 36.0)
		"miner": _miner(q)
		"lostpack": DigRescue.show_pack(self, q)
		"ladder":
			var o := DigLadder.new(); o.goods = int(q.t.goods); o.broken = DigRescue.broken(d, int(q.cave)); o.position = q.pos; w.ents.add_child(o); q.nodes.append(o); _light(q, "lantern", q.pos + Vector2(0, -4), 0.4)
			if not o.broken: _light(q, "lantern", q.pos + Vector2(-9, -54), 0.65)

# ------------------------------------------------------------------ the hatch
func _send_up(_q: Dictionary) -> void:
	## Everything you carry that the shop can use goes up on the rope: materials, essence and gold, never potions or gear.
	var r: Dictionary = G.put_away(); var n := int(r.get("essence", 0)); var gold: int = G.deposit_gold(); var best := ""
	for k in r.get("items", {}):
		n += int(r.items[k])
		if best == "" or int(r.items[k]) > int(r.items[best]): best = String(k)
	if n <= 0 and gold <= 0: G.toast.emit("Your shop's stock is full." if int(r.get("left", 0)) > 0 else "You have nothing to send up.", "lock"); Sfx.play("error", 0.5); return
	Sfx.play("ratchet", 0.8); Sfx.play("bell", 0.4); G.changed.emit()
	G.toast.emit("Up it goes: %s." % (DB.n(n, "thing") + (" and %s gold" % Coin.s(gold) if gold > 0 else "") if n > 0 else "%s gold" % Coin.s(gold)), best if best != "" else "gold")
# ------------------------------------------------------------------ a crystal, and what is in it
func _break(q: Dictionary) -> void:
	Dig.st().took[q.id] = 1; var g := int(q.t.get("g", 3)); Sfx.play("dig_crack", 1.0); Sfx.play("dig_gem", 1.0); w.shake = maxf(w.shake, 2.5); FxSheet.play(w.fx_root, "crit", q.pos + Vector2(0, -8), ["magic_green", "magic_green", "magic_green", "magic_blue", "magic_violet"][g]); w.puff(q.pos + Vector2(0, -8), 10, Color(DB.ESSENCE_COL[g]), 18.0, 0.6)
	w.drop_item("essence", q.pos, {"b": G.ESS, "g": g})
	for k in 2: w.drop_item("crystal", q.pos + Vector2(randf_range(-10, 10), randf_range(0, 6)), {}, true)
	w.solid[Dig.world_i(q.tile.x, q.tile.y)] &= ~2; G.teach(0.02); _hide(q)
# ------------------------------------------------------------------ a deep lode
const LODES := {"meadow": "ore", "forest": "ore", "autumn": "ore", "coast": "coal", "swamp": "coal", "fungal": "coal", "steppe": "mithril_ore", "desert": "mithril_ore", "barrens": "mithril_ore", "volcanic": "adamant_ore", "crystal": "adamant_ore", "tundra": "adamant_ore", "deep": "adamant_ore"}
func ore_of() -> String: return String(LODES[d.gen.z])
func rare_of() -> String: return {"ore": "gilt_leaf", "coal": "prism_glass", "mithril_ore": "moonsilver", "adamant_ore": "starglass"}[ore_of()]      # and what a drill brings up with it now and then
func lode_name() -> String: return {"ore": "Deep iron lode", "coal": "Deep coal seam", "mithril_ore": "Deep mithril lode", "adamant_ore": "Deep adamant lode"}[ore_of()]
func lode_by(p: Vector2i, r := 5.0) -> Dictionary:
	for q in list: if q.kind == "deeplode" and Vector2((q.tile as Vector2i) - p).length() <= r: return q
	return {}
func left(q: Dictionary) -> int: return int((Dig.st().get("lodes", {}) as Dictionary).get(q.id, 160 + absi(hash([q.id, int(G.state.seed)])) % 90))
func take(q: Dictionary, n: int) -> int: var g := mini(n, left(q)); Dig.st().get_or_add("lodes", {})[q.id] = left(q) - g; return g
# ------------------------------------------------------------------ somebody to play cards with
const FOLK := [["Old Perrin", "villager_m02"], ["Nettie Cobb", "villager_m05"], ["Digger Joe", "villager_m04"], ["Salty Finn", "villager_m06"], ["Brother Moss", "villager_m08"], ["Wilma Stone", "villager_m03"], ["Red Harlan", "villager_m10"], ["Hattie Marsh", "villager_m01"]]      # (women's sheets are the odd numbers, men's the even ones)
const TRADERS := [["collector_c", "Mags Dunmore"], ["trader", "Silas Rook"], ["collector_b", "Bertie Lowe"]]
func _player(q: Dictionary) -> void:
	## They play for a booster pack, once a day each: Bronze in the upper layers, Silver and Gold farther down.
	var i := absi(hash([q.id, Dig.lv])) % FOLK.size(); var nm := String(FOLK[i][0]); var tier := clampi(1 + Dig.lv / 4, 1, 3); _man(q, String(FOLK[i][1]) if ResourceLoader.exists("res://assets/actors/%s.png" % FOLK[i][1]) else "villager_a", q.pos); _light(q, "lantern", q.pos + Vector2(10, -20), 0.8)
	var key := "%s:%s" % [q.id, nm]; var ante: int = [100, 200, 300, 800][tier]; var done: bool = int((G.state.get("dig_games", {}) as Dictionary).get(key, -9)) == int(G.state.day)
	_use(q, "Play %s for a %s  (%s gold)" % [nm, Foil.name_of(tier), Coin.s(ante)] if not done else "%s has no more packs today" % nm, func():
		if done: Sfx.play("error", 0.4); return
		if ToolDuel.own_cards() < Ring.DECK and G.play_deck().size() < Ring.DECK: G.toast.emit("You need a deck of %d cards to play." % Ring.DECK, "lock"); Sfx.play("error"); return
		if G.funds() < Coin.q(ante) or not G.pay({"gold": ante}): G.toast.emit("You need %s gold to play." % Coin.s(ante), "lock"); Sfx.play("error"); return
		var z: String = d.gen.z; var T_: Array = DB.TAVERN_TIERS[tier]; var deck: Array = Ring.deck_by(nm, G.near_zones(z), hash([G.state.seed, "deep", nm]), float(T_[3]), int(T_[4]))
		w.hud.open(RingWindow.new(w.hud, {"title": "By the fire", "name": nm, "deck": deck, "skill": 0.12 + 0.07 * Dig.lv, "play": 0.12 + 0.07 * Dig.lv, "actor": "actors/" + String(FOLK[i][1]), "hue": -1.0, "stake": ante, "pack": tier, "can_again": false, "on_end": func(r: int) -> Array:
			if r < 0: G.gain(ante); return ["It's a draw. You get your %s gold back." % Coin.s(ante)]
			G.state.get_or_add("dig_games", {})[key] = int(G.state.day)
			if r != 0: return ["%s keeps your %s gold." % [nm, Coin.s(ante)]]
			Foil.add(tier); G.changed.emit(); again.call_deferred(String(q.id)); return ["You win a %s." % Foil.name_of(tier)]})), 34.0)
# ------------------------------------------------------------------ somebody who has been down here too long
func _miner(q: Dictionary) -> void:
	## 2.1.3: what is the matter with them, and what you have to do about it, is DigRescue's.
	var f := DigRescue.who(String(q.id)); q["man"] = _man(q, String(f[1]) if ResourceLoader.exists("res://assets/actors/%s.png" % f[1]) else "villager_b", q.pos); _light(q, "lantern", q.pos + Vector2(-10, -18), 0.8); _use(q, DigRescue.words(self, q), DigRescue.use.bind(self, q), 34.0)
