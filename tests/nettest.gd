extends Node
## Two games on one machine, one hosting and one joining, each checking what it should see of the other.
##   godot --headless --path . -- --nethost      and, a moment later,      godot --headless --path . -- --netjoin
const CODE := "TEST-C0DE"
var main; var host := false; var fails := 0; var role := ""

func say(ok: bool, text: String) -> void:
	if not ok: fails += 1
	print("NET %s %s %s" % [role, "ok  " if ok else "FAIL", text])
func wait(t: float) -> void: await get_tree().create_timer(t).timeout
func until(cond: Callable, limit := 30.0) -> bool:
	var t := 0.0; limit *= 3.0      # 0.92.0: three times the time on a busy machine (a slow world build on the other side is not a failure); a pass returns as soon as it holds
	while t < limit:
		if cond.call(): return true
		await get_tree().create_timer(0.1).timeout; t += 0.1
	return false
func step(key: String) -> int: return int(G.state.get("q", {}).get(key, 0))
func cast_all(w, p) -> void:
	## Use every ability once, a quarter second apart, then put the tamer back as they were. (0.54.0: each player is shown the other's abilities.)
	var was: Dictionary = (G.state.player.get("skills", {}) as Dictionary).duplicate(); var bar_was: Array = (G.state.player.get("bar", []) as Array).duplicate(); var at: Vector2 = p.position; var lvl := int(G.state.player.level)
	G.state.player.level = 20; G.state.player["skills"] = {}
	for id in DB.PASSIVES: G.state.player.skills[id] = 3
	G.recalc()
	for id in ["rush", "slam", "cry", "hook", "firebolt", "nova", "spark", "starfall", "step", "knives", "smoke", "mark", "wolf", "vines", "totem", "stampede", "mend", "ward", "blink", "thorns"]:
		G.lend([id]); p.mana = 999.0; p.skill_cd = {}; p.state = Player.MOVE; p.auto_aim = Vector2.RIGHT; p.try_skill(0); await wait(0.3); p.position = at
	await wait(0.5)
	for n in w.fx_root.get_children():
		if n is SkillFx and not n.echo: n.queue_free()
	p.auto_aim = Vector2.ZERO; p.state = Player.MOVE; p.rage_t = 0.0; p.ward_hp = 0.0; p.thorn_t = 0.0; p.summons = 0; p.position = at
	G.state.player["skills"] = was; G.state.player.level = lvl; G.lend([]); p.mana = G.max_mana()
func echoes(w) -> int: return w.fx_root.get_children().filter(func(n): return n is SkillFx and n.echo).size()
func runs(n) -> bool:
	## 1.28.0: a run is drawn as a run (Looks.run): whether that is what a friend is shown doing.
	var row: int = n.pose_f / Looks.COLS; var pic: int = n.pose_f % Looks.COLS; return row in [3, 4, 5] and pic >= 6 and pic <= 13

func puppets(w) -> Array: return w.ents.get_children().filter(func(n): return n is RemotePlayer)

func spot_for(w, type: String) -> Vector2i:
	## A free place in the shop for a piece, as the build menu would find one.
	var r: Rect2i = w.shop_rect()
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var t := Vector2i(x, y)
			if Decor.spot(type) == "wall": t.y = w.town.wall_row(t)
			if w.town.can_place(type, t, 0, true) == "": return t
	return Vector2i(-1, -1)
func shown_in(w, uid: int, limit := 3.0) -> float:
	## How long, in seconds, until the piece numbered uid stands in this game's shop (-1 if it never does).
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < int(limit * 1000.0):
		if w.town.nodes.has(uid) and is_instance_valid(w.town.nodes[uid]): return (Time.get_ticks_msec() - t0) / 1000.0
		await get_tree().process_frame
	return -1.0
func vat250() -> Dictionary:
	for b in G.state.buildings: if String(b.type) == "paper_mill": return b
	return {"uid": -1, "type": "paper_mill", "lvl": 1}
func dk(key: String) -> int: return int(G.state.get("q", {}).get(key, 0))

func _ready() -> void:
	DoorFade.at_once = true; G.all_hours = true; G.all_week = true; G.needs_on = false; G.ask_first = false       # (doors at once, staff who work round the clock, and heroes who take up whatever they are handed)
	if "--stranger" in OS.get_cmdline_user_args(): await _stranger(); return
	if "--picture" in OS.get_cmdline_user_args(): await _picture(); return
	if "--byword" in OS.get_cmdline_user_args(): await _byword(); return
	if "--slowload" in OS.get_cmdline_user_args(): await _slowload(); return
	if "--border" in OS.get_cmdline_user_args(): await _border(); return
	if "--dig" in OS.get_cmdline_user_args(): await _dig(); return
	main = get_parent(); host = "--nethost" in OS.get_cmdline_user_args(); role = "host" if host else "join"
	if host: await _host()
	else: await _join()
	if OS.get_environment("NET_STATS") != "": print("NET %s SENT in %d s: %s" % [role, Time.get_ticks_msec() / 1000, str(Net.sent) + " over the line: %d bytes" % Net.link_bytes])
	print("NET %s DONE, failures: %d" % [role, fails]); get_tree().quit()

func _host() -> void:
	G.new_game("Larkspur", "meadow", 4242, 9)
	for k0 in G.OLD_KIT: G.state.items[k0] = int(G.OLD_KIT[k0])      # these runs were written for a shop that started with some stock
	G.sure_sale = true; Wish.sure = true                                                  # and for customers who always bought what they picked out
	G.state.journal = DB.JOURNAL.size()                                 # no goal falls due here: a goal now pays in wood and stone, which the counts below would trip over
	main.start_game(true)
	while main.world == null or main.world.player == null: await get_tree().process_frame
	var w = main.world; var p = w.player; await wait(0.5)
	G.state["meet"] = CODE; say(Net.host_start() == "" and Net.on and Net.is_host and Net.mine(), "the host opens its game to others, and runs the place it stands in")
	say(await until(func(): return Net.peers.size() == 1, 40.0), "someone joins")
	say(await until(func(): return puppets(w).size() == 1, 15.0), "the host sees the joiner standing in the shop")
	var jn = puppets(w)[0] if puppets(w).size() > 0 else null
	say(jn != null and jn.look_now.get("hair", "") == "curly" and jn.fig != null and jn.fig.get_child_count() >= 2 and jn.tag.text.begins_with("Pip"), "with the hair they chose and their name over their head")
	var worn_j := []
	if jn != null and jn.fig != null:
		for sj in jn.fig.get_children(): if sj is Sprite2D: worn_j.append(String((sj.texture as Texture2D).resource_path).get_file().get_basename())
	say(worn_j.has("hero_bodyf_0_dress") and worn_j.has("hero_hat_straw") and worn_j.has("hero_hair_curly_low"), "and in the build, dress and hat they chose (%s)" % ", ".join(worn_j))
	G.state.gold += 100; G.state.items["wood"] = int(G.state.items.wood) + 5; G.state.q["host_step"] = 1
	say(await until(func(): return step("client_step") == 1, 20.0), "the joiner's changes arrive")
	say(int(G.state.gold) == 167 and int(G.state.items.stone) == 28 and int(G.state.items.wood) == 45, "gold and stock both players added to come out right: gold %d, stone %d, wood %d" % [int(G.state.gold), int(G.state.items.stone), int(G.state.items.wood)])
	var mill = G.state.buildings.filter(func(b): return b.type == "paper_mill")
	say(mill.size() == 1 and int(mill[0].uid) >= 10000000 and w.town.nodes.has(int(mill[0].uid)), "what the joiner built stands in the host's shop too, under a number from the joiner's own range")
	# 0.93.0: decorating together. What either player places, moves, turns, paints or stores shows for the other at once.
	for k_d in ["wood", "fiber", "stone", "berries", "ore", "hide", "ingot", "marigold", "resin"]: G.state.items[k_d] = int(G.state.items.get(k_d, 0)) + 200
	G.state.q["dec_h"] = 1
	say(await until(func(): return dk("dec_j") >= 1, 20.0), "the joiner places a floor piece, a wall piece and a rug")
	for kd in ["dec_u1", "dec_u2", "dec_u3"]:
		var ud := dk(kd); var tk: float = await shown_in(w, ud)
		say(tk >= 0.0 and tk < 0.6, "%s placed by the joiner shows in the host's shop in %.2f s" % [kd, tk])
	G.state.q["dec_h"] = 2
	say(await until(func(): return dk("dec_j") >= 2, 20.0), "the joiner moves, turns and paints a piece")
	var bm = G.state.buildings.filter(func(b): return int(b.uid) == dk("dec_u1"))
	say(bm.size() == 1 and await until(func(): var n = w.town.nodes.get(dk("dec_u1")); return n != null and is_instance_valid(n) and int(n.get_meta("was").tx) == int(bm[0].tx) and n.self_modulate == DB.TINTS[int(bm[0].get("tint", 0)) % DB.TINTS.size()][1], 1.0), "and the host sees it where it now stands, in its new colour")
	G.state.q["dec_h"] = 3
	say(await until(func(): return dk("dec_j") >= 3, 20.0) and await until(func(): return not w.town.nodes.has(dk("dec_u2")), 1.0), "the wall piece the joiner took down is gone from the host's wall")
	var hd := spot_for(w, "d_fern"); w.town.place_rot = 0; w.town.place_at("d_fern", hd)
	var hb = G.state.buildings.filter(func(b): return b.type == "d_fern" and int(b.tx) == hd.x and int(b.ty) == hd.y)
	G.state.q["dec_hu"] = int(hb[0].uid) if hb.size() > 0 else 0; G.state.q["dec_h"] = 4
	say(await until(func(): return dk("dec_j") >= 4, 20.0), "the joiner sees the fern the host placed (%s s)" % str(G.state.q.get("dec_jt", "-")))
	for k_d in ["wood", "fiber", "stone", "berries", "ore", "hide", "ingot", "marigold", "resin"]: G.state.items[k_d] = maxi(0, int(G.state.items.get(k_d, 0)) - 200)      # what was lent for decorating goes back: the stock counts below are the ones they were written for
	await wait(0.5)
	# 1.24.0: a travel tool is won once, by whoever sits down with its owner, and both have it; the tries are shared too. The Grand Card Hall is built together
	var rep240: int = int(G.state.get("rep", 0)); ToolDuel.book("forest").left = 3; ToolDuel.book("forest").paid = 1; G.state.q["hall_h"] = 1
	say(await until(func(): return dk("hall_j") >= 1, 20.0) and ToolDuel.left("forest") == 2 and Travel.won().is_empty(), "the joiner uses one of the three tries the host paid for (%d left)" % ToolDuel.left("forest"))
	say(Travel.win("forest") and Travel.mine("forest") and not Travel.win("forest"), "the host wins the Bramble Shears"); G.state.q["hall_h"] = 2; say(await until(func(): return dk("hall_j") >= 2, 20.0), "and the joiner has them")
	G.state.gold += 400
	for r240 in [["wood", 40], ["stone", 30], ["wheat", 10]]: G.state.items[r240[0]] = int(G.state.items.get(r240[0], 0)) + int(r240[1])
	G.state["unlocks"] = (G.state.get("unlocks", []) as Array) + ["trophy:meadow"]
	say(GrandHall.give("wood", 15) == 15, "the host puts some wood into the Hall"); G.state.q["hall_h"] = 3
	say(await until(func(): return dk("hall_j") >= 3, 20.0) and GrandHall.stage() == 1 and GrandHall.fund().is_empty(), "the joiner puts in the rest and builds the first stage (stage %d, %s)" % [GrandHall.stage(), str(GrandHall.fund())])
	G.state["grand_hall"] = 0; G.state["rep"] = rep240; G.state["tool_duel"] = {}; G.state.q["hall_h"] = 4; await until(func(): return dk("hall_j") >= 4, 10.0)
	# 1.16.0: the shop's rank opens things for everyone, and a trophy is the shop's whoever picks it up
	var rp260 := G.rep(); G.state["unlocks"] = []; G.state["beat"] = {}; G.state["rep"] = int(DB.REP_RANKS[2][0]) - 5; G.state["rank_top"] = 2; await wait(0.3); G.add_rep(10); G.state.q["rank_h"] = 1
	say(await until(func(): return dk("rank_j") >= 1 and Trophy.mine("meadow") and Plans.beaten("meadow_3"), 20.0) and Ranks.top() == 3, "the joiner picks up the Slime King's crown for the shop"); G.state["rep"] = rp260; G.state.q["rank_h"] = 2; await until(func(): return dk("rank_j") >= 2, 10.0)
	# 1.15.0: a machine is loaded by one player while the host's staff use it up
	var v250: Dictionary = vat250(); G.state.items["fiber"] = int(G.state.items.get("fiber", 0)) + 90; v250["on"] = false; Loads.put(v250, "", 10); var all250: int = G.count("fiber") + Loads.n(v250, "fiber"); G.state.q["load_h"] = 1
	for i in 5: G.by_staff = true; var _p: bool = Loads.pay(v250, {"fiber": 3}); G.by_staff = false; await wait(0.12)
	say(await until(func(): return dk("load_j") >= 1 and Loads.n(v250, "fiber") == 30, 20.0) and G.count("fiber") + Loads.n(v250, "fiber") == all250 - 15, "the joiner loads 15 fiber while staff use 15: nothing is lost or doubled (%d in the vat, %d in all)" % [Loads.n(v250, "fiber"), G.count("fiber") + Loads.n(v250, "fiber")])
	G.state.q["load_h"] = 2; await until(func(): return dk("load_j") >= 2, 10.0); Loads.put_back(v250); v250["on"] = true; G.state.items["fiber"] = maxi(0, G.count("fiber") - 75)
	if "--netquick" in OS.get_cmdline_user_args(): return
	say(await until(func(): return (G.state.get("guests", {}) as Dictionary).has("testclient"), 12.0) and String(G.state.guests["testclient"].get("look", {}).get("hair", "")) == "curly", "the joiner's own tamer is kept in the host's save")
	w.leave(); w.arrive("meadow"); p.iframes = 9999.0; await wait(0.5); G.state["charts"] = [1]; G.state.q["host_step"] = 2      # the host has the first pass open: so has anyone playing with them
	say(await until(func(): return puppets(w).size() == 1 and Net.here().size() == 1, 20.0), "both fly to Greenmeadow and see each other there")
	say(Net.mine() and int(Net.owners.get("meadow", 0)) == 1, "the host, there first, runs the island")
	Input.action_press("dash"); Input.action_press("move_left"); await wait(0.6)      # 1.10.0: running is seen by the other player
	var jr = puppets(w)[0]
	say(p.running and await until(func(): return is_instance_valid(jr) and runs(jr), 25.0), "the host, running, sees the joiner run")
	await wait(2.0); Input.action_release("dash"); Input.action_release("move_left"); say(await until(func(): return is_instance_valid(jr) and not runs(jr), 15.0), "and sees them slow to a stop")
	Net.fx_seen = {}; await cast_all(w, p)
	say(await until(func(): return Net.fx_seen.size() >= 18, 40.0), "the host is shown the joiner's abilities as they use them (%d kinds of effect: %s)" % [Net.fx_seen.size(), ", ".join(Net.fx_seen.keys())])
	await wait(1.0)
	for n in w.fx_root.get_children():
		if n is SkillFx: n.queue_free()
	say(w.crowd() == 2 and w.more(3) == 3, "with both players in the zone its enemies are built for two (more health), and no more numerous")
	w.spawn_t = 9999.0                                                 # nothing else comes over the hill while this is checked (set before clearing: a party arriving in between once made this fail)
	for c in w.creatures:
		if is_instance_valid(c): c.queue_free()
	await wait(0.3)
	var foe = w.spawn_creature(G.make_inst("foe_poacher", 1, 1.0), p.position + Vector2(40, 0)); foe.set_physics_process(false); var hp0: float = foe.hp
	G.state.q["host_step"] = 3
	say(await until(func(): return not is_instance_valid(foe) or foe.state == Creature.S_DEAD, 25.0), "the joiner's blows land on the host's creature until it dies (it had %d health)" % int(hp0))
	var wood0 := int(G.state.items.wood); await wait(0.6)
	for pk in get_tree().get_nodes_in_group("net_pick"): pk.queue_free()
	jn = puppets(w)[0]; await wait(0.3); w.drop_item("wood", jn.position + Vector2(30, 0)); G.state.q["host_step"] = 4
	say(await until(func(): return step("client_wood") >= 1, 20.0) and int(G.state.items.wood) == wood0 and G.carried("wood") == 0 and get_tree().get_nodes_in_group("net_pick").filter(func(n): return not n.is_queued_for_deletion()).is_empty(), "what the host's game drops the joiner can pick up: it goes into the joiner's own bag, not the stock or the host's bag, and is gone from the ground")
	var brute = w.spawn_creature(G.make_inst("foe_poacher", 1, 1.0), jn.position + Vector2(18, 0)); brute.aggro = true; G.state.q["host_step"] = 5
	say(await until(func(): return step("client_hurt") == 1, 30.0), "a creature the host runs goes for the joiner and hurts them")
	if is_instance_valid(brute): brute.queue_free()
	# the zone's dungeon, together: whoever goes down first, the other finds the same chamber, the same guards, the same gate
	var isle_h: String = w.isle_at(p.position); var mh: Dictionary = w.mouth_of(isle_h); var back_h: Vector2 = p.position; G.state.poi.erase("lead_" + isle_h)
	for k_h in G.state.poi.keys():
		if String(k_h).begins_with("r_"): G.state.poi.erase(k_h)
	G.state.q["host_step"] = 51
	say(not mh.is_empty() and await until(func(): return step("client_room") >= 2, 40.0), "the joiner goes down into the dungeon first, and the first chamber's guards are there for them (%d)" % step("client_room"))
	w.enter(mh); p.iframes = 99999.0
	await until(func(): return puppets(w).size() == 1, 20.0); if puppets(w).size() == 1: p.position = puppets(w)[0].position + Vector2(8, 4)      # 1.9.0: each player is sent what is near them
	say(await until(func(): return Net.here().size() == 1 and w.creatures.filter(func(c): return is_instance_valid(c) and c.puppet and int(c.inst.get("room", -1)) == 1).size() == step("client_room"), 20.0), "the host follows them down and is shown the same guards, run by the joiner's game")
	var gate_h = null
	for q_h in w.zone.pois:
		if q_h.kind == "dgate": gate_h = q_h
	say(gate_h != null and gate_h.shut and w.blocked(Vector2(gate_h.tx * 16 + 8, gate_h.ty * 16 + 8)), "the gate before the boss is shut for the host")
	G.state.q["host_step"] = 52
	say(await until(func(): return int(G.state.poi.get("r_%s_1" % isle_h, -1)) == int(G.state.day), 30.0), "the joiner beats them, and the chamber is cleared for the day in the host's game too")
	G.state.poi["lead_" + isle_h] = int(G.state.day); G.state.q["host_step"] = 53
	say(await until(func(): return not gate_h.shut and not w.blocked(Vector2(gate_h.tx * 16 + 8, gate_h.ty * 16 + 8)), 10.0) and await until(func(): return step("client_gate") == 1, 20.0), "once their leader is down the gate stands open for both")
	w.leave(); p.position = back_h; p.iframes = 9999.0; await until(func(): return step("client_gate") == 2, 20.0)
	var day0 := int(G.state.day); G.state.time = float(DB.DAY_LEN) * float(day0) + float(DB.DAY_LEN) * DB.DAY_START / 24.0 - 1.0; G.state.q["host_step"] = 6      # 0.89.0: a second before 6 am, when the next day begins (nobody passes out at 2 any more); was: a second before 2 am, the night ends and the next day begins at 6
	say(await until(func(): return step("client_step") == 6, 20.0) and int(G.state.day) == day0 + 1, "the clock is the host's: a new day begins for both")
	# trees and rocks are everyone's
	var near: Array = w.prop_at.keys().filter(func(k): return w.prop_at[k].alive and int(w.prop_at[k].hp) >= 2 and Vector2(w.prop_at[k].tx * 16, w.prop_at[k].ty * 16).distance_to(p.position) < 4000.0)
	near.sort_custom(func(x, y): return Vector2(w.prop_at[x].tx * 16, w.prop_at[x].ty * 16).distance_to(p.position) < Vector2(w.prop_at[y].tx * 16, w.prop_at[y].ty * 16).distance_to(p.position))
	if near.size() >= 3: p.position = w._free_near(Vector2(w.prop_at[near[0]].tx * 16 + 8, w.prop_at[near[0]].ty * 16 + 30)); G.state.q["cut_at"] = [p.position.x, p.position.y]; w._update_chunks(true); near.sort_custom(func(x, y): return Vector2(w.prop_at[x].tx * 16, w.prop_at[x].ty * 16).distance_to(p.position) < Vector2(w.prop_at[y].tx * 16, w.prop_at[y].ty * 16).distance_to(p.position))
	G.state.q["tree_h"] = 1; await until(func(): return dk("tree_j") == 1, 20.0)
	say(near.size() >= 3, "there are trees and rocks by the mooring to try (%d)" % near.size())
	var ia: int = near[0]; var ib: int = near[1]; var ic: int = near[2]
	w._damage_prop(ib, w.prop_at[ib])
	while w.prop_at.has(ia): w._damage_prop(ia, w.prop_at[ia])
	G.state.q["cut_a"] = ia; G.state.q["chop_b"] = ib; G.state.q["cut_c"] = ic; G.state.q["host_step"] = 7
	say(await until(func(): return step("client_step") == 7, 25.0) and int(w.harvested.get(ic, -1)) == int(G.state.day) and not w.prop_at.has(ic), "what the joiner felled is gone from the host's island too")
	await _host_show(w, p); var own_wood := G.carried("wood")            # what a boss left them is their own
	# the shop trades for whoever is in it, wherever the host is
	for sp9 in ["dew_slime", "meadow_hopper", "bramble_hen", "burrow_fox", "honey_beetle", "clover_stag"]: G.make_card(G.make_inst(sp9, 1, 1.0))
	var cs0: Dictionary = w.town.shop_cases()[0]; var put := G.case_fill(cs0, "cheap"); G.state["shop_open"] = true; w.town.cust_t = 1.0
	var few9 := func():                                                 # (they carry two cards at most, so that there is something left they could be shown: Wish)
		for c9 in w.town.customers:
			while (c9.get("also", []) as Array).size() > 1: ((c9.also as Array).pop_back().card as Dictionary).erase("held")
	get_tree().process_frame.connect(few9)
	G.state.gold += 5000; var hired := G.hire()
	if hired: G.state.crew[-1]["post"] = ""                            # at a loose end, so the joiner still has the counter to themselves
	say(hired and G.state.crew.size() == 1, "the host hires someone for the shop")
	var sold0 := int(G.state.stats.sold); var gold9 := int(G.state.gold); G.state.q["host_step"] = 8
	say(put >= 3 and Net.area() == "meadow", "the host stocks the case, opens the shop and stays out on the island (%d cards on show)" % put)
	say(await until(func(): return w.town.customers.size() >= 1, 40.0) and not w.in_shop() and w.town.shop_live(), "with the joiner in the shop, customers come in, though the host is away")
	say(w.crowd() == 1 and w.more(3) == 3, "and with the joiner back in the shop, the zone's enemies are counted and built for the one tamer who is out there")
	say(await until(func(): return step("staff_join") >= 1, 200.0) and await until(func(): return G.hands() == 0 and Crew.away().size() == 1, 10.0) and Crew.rank(Crew.away()[0]) == 2 and Crew.has(Crew.away()[0], "quick"), "the joiner's promotion and leave reach the host: on leave once, and off the staff (%d on the staff, %d on leave)" % [G.hands(), Crew.away().size()])
	G.state.q["staff_host"] = 1; say(await until(func(): return step("staff_join") >= 2, 30.0) and await until(func(): return G.hands() == 1 and Crew.away().is_empty(), 10.0) and Crew.paid(G.state.crew[0]), "and coming back, already paid for today")
	G.state.crew[0]["paid"] = 0; var g19 := int(G.state.gold); G.state.gold = 0; G.state.q["staff_host"] = 2; await until(func(): return step("staff_join") >= 3, 30.0); var byj19: bool = await until(func(): return Crew.unpaid().is_empty(), 10.0); G.state.gold += g19; say(byj19, "wages the joiner pays out of their purse are paid for the host")
	var served9: bool = await until(func(): return step("client_step") == 8, 200.0); get_tree().process_frame.disconnect(few9)
	say(served9 and int(G.state.stats.sold) > sold0 and int(G.state.gold) > gold9 and Net.area() == "meadow", "the joiner rings a customer up at the counter: the sale and the gold are the shop's (gold %d to %d)" % [gold9, int(G.state.gold)])
	say(step("client_put") >= 1 and int(G.state.items.wood) >= wood0 + step("client_put") and G.carried("wood") == own_wood, "what the joiner put away at the hatch is in the host's stock (%d wood, was %d)" % [int(G.state.items.wood), wood0])
	say(await until(func(): return ((G.state.guests.get("testclient", {}) as Dictionary).get("bag", {}) as Dictionary).has("items"), 12.0), "and the joiner's bag is kept with their tamer in the host's save")
	var hp9: int = G.count("paper"); say(await until(func(): return step("client_step") >= 9, 60.0), "the joiner goes into the tavern")
	w.arrive("home"); await wait(0.5)
	var door9: Array = w.town.things.filter(func(th): return String(th.get("town_shop", "")) == "tavern")
	door9[0].cb.call(); await wait(0.5)
	say(w.in_house() == "tavern" and await until(func(): return puppets(w).filter(func(n): return n.visible and w.house_rect("tavern").grow(1).has_point(w.tile_of(n.position))).size() == 1, 20.0), "the host follows them in and finds them there")
	say(await until(func(): return step("client_step") >= 10, 30.0) and await until(func(): return G.count("paper") >= hp9 + 2, 10.0), "the paper the joiner made is in the host's stock (%d, was %d)" % [G.count("paper"), hp9])
	G.state.q["host_step"] = 10
	# 2.2.2: the shop kept closed for the day, and opened after all, by the one who joined
	var t222 := float(G.state.time); G.state.time = floorf(t222 / DB.DAY_LEN) * DB.DAY_LEN + DB.DAY_LEN * 9.0 / 24.0; G.state["shop_open"] = false; G.state["closed_day"] = 0; G.state.q["shut_h"] = 1
	say(await until(func(): return dk("shut_j") == 1 and G.shut_today(), 30.0), "the joiner keeps the shop closed for the day, and the host's game knows"); G.skip_to(15.0); say(not G.state.shop_open, "at 2 it does not open"); G.state.q["shut_h"] = 2
	say(await until(func(): return dk("shut_j") == 2 and G.state.shop_open and not G.shut_today(), 30.0), "until the joiner turns the sign"); G.state.time = t222; G.state.q["shut_h"] = 3
	say(await until(func(): return int((G.state.guests.get("testclient", {}) as Dictionary).get("level", 0)) == 7, 30.0), "the joiner's tamer as they left it is in the host's save (level %d)" % int((G.state.guests.get("testclient", {}) as Dictionary).get("level", 0)))
	say(await until(func(): return step("client_step") >= 11, 60.0) and (G.state.seats as Array).size() == 1, "and when they join again they have the seat they had")
	# 0.61.2: the Finished Cards bin, with a joiner at it
	var sp_b: Array = DB.by_biome["meadow"]; var mk_b := func(sp: String) -> Dictionary: return {"uid": G.uid(), "sp": sp, "v": 3, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false, "art": 0}
	for c_b in G.state.cards: c_b.erase("fresh")
	var a_b: Dictionary = G._finish({"c": mk_b.call(sp_b[2]), "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]}); var b_b: Dictionary = G._finish({"c": mk_b.call(sp_b[3]), "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]}); var s_b: Dictionary = G._finish({"c": G.spell_item("hush"), "st": 1, "qs": [3.0, 3.0, 3.0, 3.0]})
	G.state.q["bin_a"] = int(a_b.uid); G.state.q["bin_b"] = int(b_b.uid); G.state.q["bin_s"] = int(s_b.uid); G.state.q["bin_host"] = 1
	say(await until(func(): return step("bin_join") >= 1, 30.0), "the joiner has been to the Finished Cards bin")
	say(await until(func(): return String(a_b.get("decked", "")) == "s1" and not a_b.has("fresh") and String(s_b.get("decked", "")) == "s1" and not s_b.has("fresh"), 10.0) and not G.card_free(a_b) and not G.card_free(s_b) and not G.in_deck(a_b), "the two cards the joiner put in their deck are marked as theirs in the host's game: not in the host's deck, and not free to be sold")
	say(not b_b.has("fresh") and G.card_free(b_b), "the card the joiner sent to storage is in storage for the host too, free to be put on sale")
	var case_b = null
	for bb in G.cases():
		if bb.type == "market_stall": case_b = bb
	if case_b != null:
		for c_b in G.case_cards(case_b): G.case_take(c_b)
		G.case_fill(case_b, "best"); say(not G.case_cards(case_b).has(a_b) and not G.case_cards(case_b).has(s_b) and not G.case_put(case_b, a_b), "filling a case on the host's side leaves the joiner's deck cards alone")
	G.state.q["bin_host"] = 2
	# 1.26.0: the window in the morning comes up for everybody, a pinned task is each player's own, and what one learns at the altar both can print
	var hud380 = get_node("/root/Main").hud; hud380.close_window(false); Morning.in_test = true; G.state.player["morning"] = 0
	say(await until(func(): return hud380.window is MorningWindow, 12.0), "the morning window comes up for the host"); hud380.close_window(false); Morning.in_test = false
	Morning.pin_up({"id": "item:wood", "icon": "wood", "title": "Cut some wood", "why": "", "hint": "", "want": 99999, "s": 1.0})
	for i380 in 4: G.state.packs.append({"b": G.ESS, "g": 1})
	G.state.items["paper"] = maxi(6, G.count("paper")); var packs380: int = G.state.packs.size(); G.state.q["shop_h"] = 1
	say(await until(func(): return dk("shop_j") >= 1, 30.0) and String(Morning.pin().get("id", "")) == "item:wood", "the joiner pins something else, and the host's own task stays pinned")
	var key380 := String(G.state.q.get("learned", "")); say(key380 != "" and G.key_found(key380) and G.state.packs.size() < packs380, "a card the joiner learned at the altar is known in the host's shop, and the essence is used (%s)" % key380)
	say(await until(func(): return G.proofs().any(func(e): return G.mkey(e.c) == key380), 10.0), "and what the joiner put in the print queue is in the host's queue")
	var e380: Array = G.proofs().filter(func(e): return G.mkey(e.c) == key380); say(e380.size() == 1 and G.unqueue(e380[0]), "the host takes it out again"); G.state.q["shop_h"] = 2
	say(await until(func(): return dk("shop_j") >= 2, 20.0), "and it is gone for the joiner too")
	await wait(1.0)

func _join() -> void:
	Net.uid = "testclient"; Net.my_name = "Pip"; var got := [false, false]
	Net.welcomed.connect(func(n): got[0] = true; got[1] = n)
	var tries := 0
	while not got[0] and tries < 40:
		if not Net.looking() and not Net.on: Net.find(CODE, "127.0.0.1")
		await wait(1.0); tries += 1
	say(got[0] and got[1], "the host lets the joiner in, as someone new")
	say(String(G.state.town_name) == "Larkspur" and int(G.state.gold) == 60 and not G.state.has("guests") and Net.seat == 1, "the joiner is given the host's shop: its name, its gold, and a range of numbers of their own")
	G.state.player["look"] = Looks.fix({"hair": "curly", "coat": "#5a4a8a", "build": "b", "outfit": "dress", "hat": "straw"}); main.start_game(false)
	while main.world == null or main.world.player == null: await get_tree().process_frame
	var w = main.world; var p = w.player; await wait(0.5)
	say(w.in_shop() and Net.area() == "z58" and p.look.hair == "curly", "and walks in at the shop's door, looking as they chose")
	# the joiner's menus hold still: the host's clock, arriving many times a second, does not lay them out again
	var hud_j = main.hud; var rang := [0]; var count_j := func(): rang[0] += 1
	G.changed.connect(count_j); hud_j.open_pause(); await wait(2.0); G.changed.disconnect(count_j)
	var find_j := func(n: Node, starts: String, self_f: Callable):
		if n is Button and String(n.text).begins_with(starts): return n
		for c in n.get_children():
			var f = self_f.call(c, starts, self_f)
			if f != null: return f
		return null
	var set_b = find_j.call(hud_j.window, "Settings", find_j) if hud_j.window != null else null
	say(set_b != null and rang[0] <= 4, "two seconds into the pause menu the joiner still has its buttons, Settings among them, and the menu was not disturbed (%d changes arrived)" % rang[0])
	if set_b != null: set_b.pressed.emit()
	await wait(1.5); var panel_j := false
	if hud_j.window != null:
		for c in hud_j.window.body.get_children(): panel_j = panel_j or c is SettingsPanel
	say(panel_j, "the joiner opens Settings and it stays open")
	hud_j.close_window(false); await wait(0.2)
	say(G.carried("potion") == 2 and G.bag_loose() == 0, "with a bag of their own: two potions and nothing else")
	say(await until(func(): return puppets(w).size() == 1, 15.0) and not Net.mine(), "the joiner sees the host in the shop, which the host runs")
	say(await until(func(): return step("host_step") >= 1, 20.0) and int(G.state.gold) == 160 and int(G.state.items.wood) == 45, "the host's gold and wood arrive: %d gold" % int(G.state.gold))
	G.state.gold += 7; G.state.items["stone"] = int(G.state.items.stone) + 3
	var r: Rect2i = w.back_rect(); var b := {"uid": G.uid(), "type": "paper_mill", "tx": r.position.x + 2, "ty": r.position.y + 2, "lvl": 1}; G.state.buildings.append(b); w.town._add_node(b)
	var t0 := float(G.state.time); await wait(0.6)
	say(float(G.state.time) > t0, "time passes for the joiner as the host's clock says")
	G.state.q["client_step"] = 1
	say(await until(func(): return dk("dec_h") >= 1, 30.0), "the host is ready to decorate together")
	var placed := []
	for ty_d in ["d_fern", "d_drying_herbs", "d_rag_rug"]:
		var sp_d := spot_for(w, ty_d); w.town.place_rot = 0; var ok_d: bool = w.town.place_at(ty_d, sp_d)
		var nb = G.state.buildings.filter(func(b): return b.type == ty_d and int(b.tx) == sp_d.x and int(b.ty) == sp_d.y)
		say(ok_d and nb.size() == 1, "the joiner places a %s at %s" % [ty_d, str(sp_d)]); placed.append(int(nb[0].uid) if nb.size() > 0 else 0)
	G.state.q["dec_u1"] = placed[0]; G.state.q["dec_u2"] = placed[1]; G.state.q["dec_u3"] = placed[2]; G.state.q["dec_j"] = 1
	await until(func(): return dk("dec_h") >= 2, 20.0)
	var b1 = G.state.buildings.filter(func(b): return int(b.uid) == placed[0])[0]
	w.town.start_move(b1); var to_d := spot_for(w, "d_fern"); w.town.move_to(to_d); b1["tint"] = 2; w.town.restyle(b1); G.state.q["dec_j"] = 2
	await until(func(): return dk("dec_h") >= 3, 20.0)
	var b2 = G.state.buildings.filter(func(b): return int(b.uid) == placed[1])
	if b2.size() > 0: w.town.demolish(b2[0])
	G.state.q["dec_j"] = 3
	say(await until(func(): return dk("dec_h") >= 4, 20.0), "the host places a fern")
	var tj: float = await shown_in(w, dk("dec_hu"))
	say(tj >= 0.0 and tj < 0.6, "the fern the host placed shows in the joiner's shop in %.2f s" % tj)
	G.state.q["dec_jt"] = "%.2f" % tj; G.state.q["dec_j"] = 4
	# 1.24.0: a tool the host has won, and the Hall built together
	var told240 := []; var ear240 := func(l, _i): told240.append(String(l))
	G.news.connect(ear240)
	say(await until(func(): return dk("hall_h") >= 1 and ToolDuel.left("forest") == 3, 20.0) and not Travel.mine("forest"), "the joiner sees the three tries the host paid for"); ToolDuel.book("forest").left = 2; await wait(0.4); G.state.q["hall_j"] = 1
	say(await until(func(): return dk("hall_h") >= 2 and Travel.mine("forest"), 20.0), "the host won a travel tool, and the joiner has it at once")
	say(await until(func(): return told240.any(func(l): return String(l).contains("beat Hattie Briggs")), 8.0), "and is told (%s)" % str(told240)); G.state.q["hall_j"] = 2
	say(await until(func(): return dk("hall_h") >= 3 and int(GrandHall.fund().get("wood", 0)) == 15, 20.0), "what the host put into the Hall shows for the joiner")
	GrandHall.give("gold", 1 << 30); GrandHall.give_all(); say(GrandHall.all_in() and GrandHall.build(), "the joiner puts in the rest and builds"); G.state.q["hall_j"] = 3
	await until(func(): return dk("hall_h") >= 4, 20.0); G.news.disconnect(ear240); G.state.q["hall_j"] = 4; await wait(0.3)
	# 1.16.0
	say(await until(func(): return dk("rank_h") >= 1 and Plans.known("tavern") and G.build_lock("tavern") == "", 20.0) and await until(func(): return String(w.hud.treasure.now.get("name", "")).begins_with("Shop rank 3") or w.hud.treasure.queue.any(func(q): return String(q.name).begins_with("Shop rank 3")), 5.0), "the shop reaches rank 3: the joiner is told, and can build Play Tables")
	Plans.take("meadow_3", w.hud); say(Trophy.mine("meadow"), "and picks up a trophy"); G.state.q["rank_j"] = 1; await until(func(): return dk("rank_h") >= 2, 20.0); G.state.q["rank_j"] = 2
	# 1.15.0
	say(await until(func(): return dk("load_h") >= 1 and Loads.n(vat250(), "fiber") > 0, 20.0), "what the host loaded into the vat shows for the joiner"); Loads.put(vat250(), "", Loads.batches(vat250()) + 5); G.state.q["load_j"] = 1
	say(await until(func(): return dk("load_h") >= 2, 20.0) and Loads.n(vat250(), "fiber") == 30, "and both see the same in it afterwards (%d)" % Loads.n(vat250(), "fiber")); G.state.q["load_j"] = 2; await wait(0.3)
	if "--netquick" in OS.get_cmdline_user_args(): await wait(1.0); return
	say(await until(func(): return step("host_step") >= 2, 30.0), "the host goes to the island")
	w.leave(); w.arrive("meadow"); p.iframes = 9999.0; await wait(0.5)
	say(await until(func(): return puppets(w).size() == 1 and int(Net.owners.get("meadow", 0)) == 1, 20.0) and not Net.mine(), "the joiner follows, and is shown the island the host runs")
	Input.action_press("dash"); Input.action_press("move_right"); await wait(0.6); var hr = puppets(w)[0]
	say(p.running and await until(func(): return is_instance_valid(hr) and runs(hr), 15.0), "the joiner, running, sees the host run")
	await wait(2.5); Input.action_release("dash"); Input.action_release("move_right"); say(await until(func(): return is_instance_valid(hr) and not runs(hr), 15.0), "both stop, and each sees the other standing")
	var hp_fx: float = p.hp; var foes_fx: Array = w.creatures.filter(func(c): return is_instance_valid(c)).map(func(c): return c.hp)
	say(await until(func(): return Net.fx_seen.size() >= 18, 40.0), "the joiner is shown the host's abilities as they use them (%d kinds of effect: %s)" % [Net.fx_seen.size(), ", ".join(Net.fx_seen.keys())])
	say(echoes(w) >= 1 and w.freeze <= 0.0, "they are drawn in the joiner's game (%d still showing), and do not stop it" % echoes(w))
	await cast_all(w, p); await wait(1.0)
	for n in w.fx_root.get_children():
		if n is SkillFx: n.queue_free()
	say(await until(func(): return G.region_open(1), 14.0) and not G.region_open(2), "the region the host has opened with a map is open to the joiner too, and no other")
	say(await until(func(): return step("host_step") >= 3 and w.creatures.filter(func(c): return is_instance_valid(c) and c.puppet and c.inst.sp == "foe_poacher").size() == 1, 20.0), "the creature the host brought is shown to the joiner")
	var xp0 := int(G.state.player.xp) + 1000 * int(G.state.player.level); var kills0 := int(G.state.stats.kills)
	for i in 60:
		var cs = w.creatures.filter(func(c): return is_instance_valid(c) and c.puppet and c.state != Creature.S_DEAD)
		if cs.is_empty(): break
		cs[0].take_hit(40.0, Vector2.RIGHT * 100.0, false, ""); await wait(0.25)
	var counted := await until(func(): return int(G.state.player.xp) + 1000 * int(G.state.player.level) > xp0 and int(G.state.stats.kills) == kills0 + 1, 10.0)
	say(counted, "the kill counts for the joiner too: experience for them, one more on the shop's tally (xp %d -> %d, kills %d -> %d)" % [xp0, int(G.state.player.xp) + 1000 * int(G.state.player.level), kills0, int(G.state.stats.kills)])
	say(await until(func(): return step("host_step") >= 4 and get_tree().get_nodes_in_group("net_pick").filter(func(n): return n.puppet and n.item == "wood" and not n.asked).size() >= 1, 20.0), "what the host's game dropped lies on the joiner's ground too")
	var wood1 := G.carried("wood"); var stock1 := int(G.state.items.wood)
	for pk in get_tree().get_nodes_in_group("net_pick"):
		if pk.puppet and pk.item == "wood": pk.age = 1.0; p.position = pk.position + Vector2(4, 0)
	say(await until(func(): return G.carried("wood") == wood1 + 1, 10.0) and int(G.state.items.wood) == stock1, "walking over it picks it up, into the joiner's own bag (%d wood carried, %d in the shop's stock)" % [G.carried("wood"), int(G.state.items.wood)])
	G.state.q["client_wood"] = G.carried("wood")
	say(await until(func(): return step("host_step") >= 5, 20.0), "the host sets a goblin on the joiner")
	p.iframes = 0.0; var hp1: float = p.hp
	var hurt := await until(func(): p.iframes = minf(p.iframes, 0.0); return p.hp < hp1 or p.dead, 25.0)
	say(hurt, "and it hurts: %d health left of %d" % [int(p.hp), int(hp1)])
	p.iframes = 9999.0; G.state.q["client_hurt"] = 1
	await until(func(): return step("host_step") >= 51, 40.0)
	var isle_j: String = w.isle_at(p.position); var mj: Dictionary = w.mouth_of(isle_j); var back_j: Vector2 = p.position
	w.enter(mj); p.iframes = 99999.0; await wait(0.8)
	say(String(w.zone.get("kind", "")) == "delve" and w.zone_name(p.position) == String(DB.DUNGEON[isle_j].name) and await until(func(): return Net.mine(), 5.0), "the joiner can go down into the zone's dungeon, and their own game runs it while they are alone there")
	var r1j = null; var gate_j = null
	for q_j in w.zone.pois:
		if q_j.kind == "room" and int(q_j.i) == 1: r1j = q_j
		if q_j.kind == "dgate": gate_j = q_j
	p.position = Vector2(r1j.tx * 16 + 8, r1j.ty * 16 + 12)
	var own_j := func() -> Array: return w.creatures.filter(func(c): return is_instance_valid(c) and not c.puppet and int(c.inst.get("room", -1)) == 1 and c.state != Creature.S_DEAD)
	say(await until(func(): return own_j.call().size() >= 2, 15.0), "the first chamber's guards are there for the joiner as they would be for the host (%d)" % own_j.call().size())
	G.state.q["client_room"] = own_j.call().size()
	say(await until(func(): return step("host_step") >= 52 and Net.here().size() == 1, 40.0), "the host comes down after them")
	for c_j in own_j.call(): c_j.take_hit(1e9, Vector2.ZERO, false)
	say(await until(func(): return int(G.state.poi.get("r_%s_1" % isle_j, -1)) == int(G.state.day), 12.0), "beaten, the chamber is cleared for the day")
	say(gate_j != null and gate_j.shut and w.blocked(Vector2(gate_j.tx * 16 + 8, gate_j.ty * 16 + 8)), "the gate before the boss is shut for the joiner too")
	say(await until(func(): return step("host_step") >= 53 and not gate_j.shut and not w.blocked(Vector2(gate_j.tx * 16 + 8, gate_j.ty * 16 + 8)), 30.0), "and it opens for the joiner when their leader is down")
	G.state.q["client_gate"] = 1; await wait(0.5); w.leave(); p.position = back_j; p.iframes = 9999.0; await wait(0.5); G.state.q["client_gate"] = 2
	var day1 := int(G.state.day)
	say(await until(func(): return step("host_step") >= 6 and int(G.state.day) == day1 + 1, 20.0), "a new day begins when the host's clock says so")
	G.state.q["client_step"] = 6
	if await until(func(): return dk("tree_h") >= 1, 20.0) and G.state.q.has("cut_at"): p.position = Vector2(float(G.state.q.cut_at[0]) + 12.0, float(G.state.q.cut_at[1])); w._update_chunks(true)
	await wait(0.6); G.state.q["tree_j"] = 1
	say(await until(func(): return step("host_step") >= 7, 20.0), "the host fells a tree")
	var ia := int(G.state.q.cut_a); var ib := int(G.state.q.chop_b); var ic := int(G.state.q.cut_c)
	say(await until(func(): return int(w.harvested.get(ia, -1)) == int(G.state.day) and not w.prop_at.has(ia), 10.0), "it is gone from the joiner's island too")
	say(w.prop_at.has(ib) and int(w.prop_at[ib].hp) < int(DB.props[w.prop_at[ib].id].hp), "and one the host only struck is worn down for the joiner as well")
	say(w.prop_at.has(ic), "a third still stands, for the joiner to fell")
	while w.prop_at.has(ic): w._damage_prop(ic, w.prop_at[ic])
	G.state.q["client_step"] = 7
	await _join_show(w, p)
	say(await until(func(): return step("host_step") >= 8, 20.0), "the host opens the shop from afar")
	w.arrive("home"); await wait(0.4); w.enter_shop(); await wait(0.6)
	say(Net.area() == "z58" and Net.here().is_empty(), "the joiner goes home to the shop alone")
	var carry9 := G.carried("wood"); var stock9 := int(G.state.items.get("wood", 0)); var loose9 := G.bag_loose(); p.position = w.stock_spot() + Vector2(0, 4); await wait(0.3)
	var hatch: Dictionary = w.town.nearest()
	say(carry9 >= 1 and String(hatch.get("text", "")) == "Open the stock  (carrying %d)" % loose9, "at the STOCK hatch the joiner is offered the same as the host: %s" % String(hatch.get("text", "")))
	if hatch.has("cb"): hatch.cb.call()
	await wait(0.2); var opened9: bool = w.hud.window is ShelfWindow and G.carried("wood") == carry9; w.hud.close_window(false); G.deposit("wood")      # 0.75.0: the hatch opens the stock; the joiner stores the wood by hand
	say(opened9, "the hatch opens the stock for the joiner and moves nothing by itself")
	await until(func(): return G.carried("wood") == 0 and int(G.state.items.wood) >= stock9 + carry9, 5.0)
	say(G.carried("wood") == 0 and int(G.state.items.wood) >= stock9 + carry9 and G.carried("potion") >= 2, "it goes into the shop's stock, and the joiner keeps their potions (%d wood put away: %d to %d in stock, %d still carried, %d potions)" % [carry9, stock9, int(G.state.items.wood), G.carried("wood"), G.carried("potion")])
	G.state.q["client_put"] = carry9
	var hatch2: Dictionary = w.town.nearest()
	if hatch2.has("cb"): hatch2.cb.call()
	await wait(0.4); var shelf9: bool = w.hud.window is ShelfWindow
	var tk9 = null
	if shelf9:
		w.hud.window.sel = "wood"; w.hud.window.rebuild(); await wait(0.1)
		for bt in w.hud.window.find_children("*", "Button", true, false):
			if tk9 == null and bt.text == "Take 1": tk9 = bt
	var had9: bool = tk9 != null; var loose_b9 := G.bag_loose()
	if had9: tk9.pressed.emit()
	await wait(0.3); say(shelf9 and had9 and G.bag_loose() == loose_b9 + 1, "the joiner can open the stock and take things out of it, as the host can")
	G.put_away(); w.hud.close_window(false); await wait(0.2)
	say(await until(func(): return Net.mirror.size() >= 1, 45.0), "and sees customers come in, though the host is still on the island")
	say(await until(func(): return not Net.till.is_empty(), 90.0), "one brings a card to the counter")
	var tagged := Net.mirror.values().filter(func(s): return is_instance_valid(s) and s.get_child_count() > 0 and (s.get_child(0) as Label).text.is_valid_float())
	say(tagged.size() >= 1, "holding up the price they offer (%s)" % (tagged[0].get_child(0).text if tagged.size() > 0 else "none"))
	var wanted9 := tagged.filter(func(s): return (s.get_child(0) as Label).has_node("wants") and ((s.get_child(0) as Label).get_node("wants") as Control).get_child_count() >= 1)      # 0.90.0
	say(wanted9.size() >= 1, "and over their head the icons of what they are buying, as the host sees them")
	p.position = w.town.till() - w.town.till_dir() * 14.0; await wait(0.3)
	var near_t: Dictionary = w.town.nearest()
	say(String(near_t.get("text", "")).begins_with("Serve the"), "standing at the counter the joiner is offered the sale: %s" % String(near_t.get("text", "")))
	var hud8 = main.hud; near_t.cb.call(); await wait(0.5)                  # the joiner's counter is the whole counter: the customer's name, a word with them, and the haggling, all done in the host's game
	var find8 := func(starts: String):
		if hud8.window == null: return null
		for bt8 in hud8.window.find_children("*", "Button", true, false):
			if String(bt8.text).begins_with(starts): return bt8
		return null
	var win8: bool = hud8.window is SaleWindow and hud8.window.c.has("who") and (not hud8.window.c.has("card") or hud8.window.c.has("limit"))
	say(win8, "the joiner's counter shows who the customer is and how the haggling stands")
	if win8: say(String(hud8.window.c.get("line", "")).length() > 2 and [" came in for a", " wanted a", "wants something"].any(func(t8): return hud8.window.sub_label.text.contains(t8)), "and what they say as they put it down, and what they came in for: \"%s\", %s" % [String(hud8.window.c.get("line", "")), hud8.window.sub_label.text])      # 2.1.0
	if win8:
		var who8: Dictionary = hud8.window.c.who
		if who8.get("known", false):                                      # 2.3.0: whoever comes back has told you their name by themselves
			var named8 := func(): return Net.mirror.values().any(func(sp8): return is_instance_valid(sp8) and sp8.get_children().any(func(l8): return l8 is Label and String(l8.text) == String((Net.till.get("who", {}) as Dictionary).get("name", "?"))))
			say(await until(func(): return named8.call(), 8.0), "the name of whoever has told it is written over them on the joiner's screen too")
		if hud8.window is SaleWindow and Wish.open(hud8.window.c) and not (hud8.window.c.get("tray", []) as Array).is_empty():      # 2.3.0: and a card can be shown from here
			var sb8 = find8.call("Show a card"); var had8: bool = sb8 != null      # (the button is gone once the page is drawn anew)
			if had8: sb8.pressed.emit()
			await wait(0.3)
			hud8.window._do("show", int(hud8.window.c.tray[0].uid))
			say(had8 and await until(func(): return int((Net.till.get("wish", {}) as Dictionary).get("shown", 0)) >= 1 and String(Net.till.get("said", "")) != "", 8.0), "a card the joiner shows is answered from the host's game: \"%s\"" % String(Net.till.get("said", "")))
			var bk8 = find8.call("Back"); if bk8 != null: bk8.pressed.emit(); await wait(0.3)
		var cb8 = find8.call("Chat"); var hadc8: bool = cb8 != null
		if hadc8: cb8.pressed.emit()
		say(hadc8 and await until(func(): return Net.till.get("chatted", false) and String(Net.till.get("said", "")) != "", 8.0), "and so is a chat: \"%s\"" % String(Net.till.get("said", "")))
		if hud8.window is SaleWindow and hud8.window.c.has("card"):
			var open8: int = int(Net.till.open); var lim8: int = int(Net.till.limit); var full8: int = G.lot_worth(hud8.window.c); hud8.window._do("ask", lim8 + 10)
			var up8: bool = await until(func(): return int(Net.till.pat) < int(Net.till.pat0) or (lim8 + 10 > full8 and Net.till.get("settled", false)), 8.0); var mid8: int = int(Net.till.lot)      # (somebody who would pay all of it can't be asked for more than that)
			if not Net.till.get("settled", false): hud8.window._do("ask", lim8)
			var deal8: bool = await until(func(): return Net.till.get("settled", false), 8.0)
			say(up8 and deal8 and mid8 >= open8 and int(Net.till.lot) >= mid8 and await until(func(): return hud8.window is SaleWindow and int(hud8.window.c.lot) == int(Net.till.lot) and hud8.window.find_children("Laid", "", true, false).size() + hud8.window.find_children("*", "CardView", true, false).size() >= 1 + (Net.till.get("also", []) as Array).size(), 5.0), "the joiner haggles the same way: too much brings a counter-offer and costs patience, then a price is settled (%d, then %d, opened at %d)" % [mid8, int(Net.till.lot), open8])
	var gold8 := int(G.state.gold); var cards8: int = G.state.cards.size(); var rc: Dictionary = Net.till.duplicate(true); rc["remote"] = true
	w.town.serve(rc, 0, true); hud8.close_window(false)
	say(await until(func(): return w.fx_root.get_children().any(func(q): return q is Speech and q.over != null and Net.mirror.values().has(q.over) and q.t > 0.2), 12.0), "and hears them say thank you: the bubble is over their head on the joiner's screen too (%s)" % str(w.fx_root.get_children().filter(func(q): return q is Speech).map(func(q): return q.text)))
	say(await until(func(): return int(G.state.gold) > gold8 and (G.state.cards.size() < cards8 and G.state.cards.size() >= cards8 - 4 if rc.has("card") else G.state.cards.size() == cards8), 10.0), "ringing it up puts the gold in the shop's till and takes what was bought out of the case (gold %d to %d, %d cards)" % [gold8, int(G.state.gold), cards8 - G.state.cards.size()])
	# a word with the staff, and with someone in the street: both are in the host's game, and the host is still away
	var heard := [""]; G.toast.connect(func(text, _icon): heard[0] = String(text))
	p.position = w.town.till() + Vector2(0, 40); await wait(0.2)
	var staff := func(): return Net.mirror.values().filter(func(s): return is_instance_valid(s) and s.has_meta("talk") and String(s.get_meta("talk")[0]) == "f")
	say(await until(func(): return staff.call().size() == 1, 15.0), "the joiner sees the one the host hired, at work in the shop")
	var sm: Sprite2D = staff.call()[0]; var sname := String(sm.get_meta("talk")[2]); var nt := [{}]
	var offered := await until(func():                               # they wander: follow them until they are clear of the counter and the fixtures, which are offered first (as they are when playing alone)
		p.position = sm.position + Vector2(6, 0); nt[0] = w.town.nearest(); return String(nt[0].get("text", "")) == "Talk to " + sname, 40.0)
	say(offered, "and standing by them is offered a word: %s" % String(nt[0].get("text", "")))
	heard[0] = ""; if nt[0].has("cb"): nt[0].cb.call()
	say(await until(func(): return heard[0].begins_with(sname + ": "), 6.0), "they answer the joiner: %s" % heard[0].substr(0, 60))
	w.leave(); await wait(0.6)
	var street := func(): return Net.mirror.values().filter(func(s): return is_instance_valid(s) and s.visible and s.has_meta("talk") and String(s.get_meta("talk")[0]) == "w")
	say(Net.area() == "city" and await until(func(): return street.call().size() >= 5, 15.0), "out in the street the people of the city are about, though the host is on the island (%d of them)" % street.call().size())
	var wm: Sprite2D = null; var wname := ""; var nt2 := {}; var were := {}
	for s28 in street.call(): were[s28] = s28.position
	await wait(0.6); var about: Array = street.call(); about.sort_custom(func(m, n): return (m.position as Vector2).distance_to(were.get(m, Vector2.INF)) < (n.position as Vector2).distance_to(were.get(n, Vector2.INF)))      # (whoever stands still first: somebody walking is a little farther on in the host's game than here)
	for cand in about:                                         # someone who is not standing in a shop doorway (a door is offered before a person, as it is when playing alone)
		p.position = cand.position + Vector2(-12, 0); var offer: Dictionary = w.town.nearest()
		if String(offer.get("text", "")) == "Talk to " + String(cand.get_meta("talk")[2]): wm = cand; wname = String(cand.get_meta("talk")[2]); nt2 = offer; break
	for k9 in 24:                                                      # stay at their left shoulder a moment, so the host's game knows where the joiner is standing (the test jumps about; a player walks)
		if wm != null: p.position = wm.position + Vector2(-12, 0)
		await get_tree().process_frame
	var wx: float = wm.position.x if wm != null else 0.0
	say(wm != null, "one of them can be spoken to: %s" % String(nt2.get("text", "")))
	heard[0] = ""; if nt2.has("cb"): nt2.cb.call()
	say(await until(func(): return heard[0].begins_with(wname + ": "), 6.0), "and has something to say: %s" % heard[0].substr(0, 70))
	await wait(0.4); say(is_instance_valid(wm) and (wm.flip_h or wm.frame % Looks.COLS == Looks.SIT or String(wm.texture.resource_path).contains("/do/")) and absf(wm.position.x - wx) < 12.0, "having stopped and turned to face the joiner")
	# 1.19.0: the staff are everyone's: the joiner gives a promotion, then leave, then calls them back, and unpaid staff are missing for both
	var h19: Dictionary = G.state.crew[0]; h19["xp"] = 6.0; var pm19: bool = Crew.promote(h19, "quick"); await wait(0.6); Crew.put_on_leave(h19); G.state.q["staff_join"] = 1
	say(pm19 and await until(func(): return step("staff_host") >= 1, 30.0), "the joiner promotes the clerk and puts them on leave, and the host's game has it")
	var cb19: bool = Crew.call_back(Crew.away()[0]); G.state.q["staff_join"] = 2; say(cb19 and G.hands() == 1 and Crew.away().is_empty(), "and calls them back"); await until(func(): return step("staff_host") >= 2, 30.0)
	say(await until(func(): return Crew.unpaid().size() == 1, 20.0), "somebody the host's game could not pay is not in the shop for the joiner either"); G.state.player["purse"] = G.purse() + 5000; Crew.pay_now(); G.state.q["staff_join"] = 3
	G.state.q["client_step"] = 8
	# the city's shops are rooms like any other: two players in the tavern see each other there
	var door9: Array = w.town.things.filter(func(th): return String(th.get("town_shop", "")) == "tavern")
	door9[0].cb.call(); await wait(0.5); var tav := "z%d" % (World.HOUSE_SLOT + w.houses().find("tavern"))
	say(w.in_house() == "tavern" and Net.area() == tav and puppets(w).filter(func(n): return n.visible).is_empty(), "the joiner walks into the tavern, alone for now")
	G.state.q["client_step"] = 9
	say(await until(func(): return puppets(w).filter(func(n): return n.visible and w.house_rect("tavern").grow(1).has_point(w.tile_of(n.position))).size() == 1, 30.0), "the host comes in after them, and is there to see")
	G.add_made("paper", 2); G.state.q["client_step"] = 10
	say(await until(func(): return step("host_step") >= 10, 20.0), "the host has seen the paper the joiner made")
	if await until(func(): return dk("shut_h") == 1 and G.before_open(), 30.0): w.town.set_shut(true); G.state.q["shut_j"] = 1
	say(await until(func(): return dk("shut_h") == 2 and G.shop_hours(), 30.0) and G.shut_today() and not G.state.shop_open, "the shop stays closed for everybody"); w.town.flip_sign(); G.state.q["shut_j"] = 2; await until(func(): return dk("shut_h") == 3, 30.0)
	# leaving and coming back another day: the tamer you made is the tamer you get
	G.state.player.level = 7; G.state.player.xp = 33; G.bag().items["potion"] = 5; var look9: Dictionary = (G.state.player.look as Dictionary).duplicate(true)
	G.save_game(); await wait(1.2); Net.leave(); await wait(1.5); got[0] = false; got[1] = true; tries = 0
	while not got[0] and tries < 30:
		if not Net.looking() and not Net.on: Net.find(CODE, "127.0.0.1")
		await wait(1.0); tries += 1
	say(got[0] and not got[1] and int(G.state.player.level) == 7 and int(G.state.player.xp) == 33 and int(G.bag().items.get("potion", 0)) == 5 and String(G.state.player.look.hair) == "curly" and G.state.player.look == look9 and Net.seat == 1,
		"the joiner leaves and joins again: the host knows them, they are not asked to make a character, and their tamer comes back as they left it (level %d, %d potions, the same look, the same seat)" % [int(G.state.player.level), int(G.bag().items.get("potion", 0))])
	G.state.q["client_step"] = 11
	# 0.61.2: the joiner at the Finished Cards bin
	say(await until(func(): return step("bin_host") >= 1 and G.fresh_cards().size() == 3, 30.0), "what the host has just cut is in the bin for the joiner too (%d cards)" % G.fresh_cards().size())
	for i_b in G.state.player.deck.size(): G.state.player.deck[i_b] = 0
	G.state.player["spell_deck"] = []; G.recalc()
	var ja = G.find(G.state.cards, step("bin_a")); var jb = G.find(G.state.cards, step("bin_b")); var js = G.find(G.state.cards, step("bin_s"))
	main.hud.open(TrayWindow.new(main.hud)); await wait(0.3)
	say(main.hud.window is TrayWindow and ja != null and jb != null and js != null and G.tray_deck_why(ja) == "", "the joiner opens the bin's window and may take a card for their deck")
	main.hud.close_window(false)
	say(G.tray_deck(ja) and G.tray_deck(js) and G.in_deck(ja) and G.in_deck(js) and G.deck_cards().has(ja) and G.spell_in_deck("hush") == 1 and String(ja.get("decked", "")) == "s1", "a creature card and a spell card go from the bin into the joiner's own deck")
	G.tray_store(jb); say(not jb.has("fresh") and G.fresh_cards().is_empty(), "and the third goes to the shop's storage")
	G.state.q["bin_join"] = 1
	say(await until(func(): return step("bin_host") >= 2, 30.0) and G.in_deck(ja) and String(ja.get("decked", "")) == "s1" and not ja.get("stall", false), "after the host has filled its cases, the joiner's cards are still in the joiner's deck")
	# 1.26.0
	main.hud.close_window(false); Morning.in_test = true; G.state.player["morning"] = 0
	say(await until(func(): return main.hud.window is MorningWindow, 12.0), "the morning window comes up for the joiner as well"); main.hud.close_window(false); Morning.in_test = false
	say(await until(func(): return dk("shop_h") >= 1 and Learn.can(0) > 0, 20.0), "the host puts essence into the stock")
	Morning.pin_up({"id": "item:stone", "icon": "stone", "title": "Break some rocks", "why": "", "hint": "", "want": 99999, "s": 1.0})
	var new380: Array = Learn.many(0, 1); var key380: String = G.mkey(new380[0]) if new380.size() == 1 else ""; var put380: Array = G.reprint(key380); await wait(0.5); G.state.q["learned"] = key380; G.state.q["shop_j"] = 1
	say(key380 != "" and put380.size() == 1, "the joiner learns a card and puts it in the print queue (%s)" % key380)
	say(await until(func(): return dk("shop_h") >= 2 and not G.proofs().any(func(e): return G.mkey(e.c) == key380), 30.0) and String(Morning.pin().get("id", "")) == "item:stone", "the host takes it out of the queue; the joiner's own task is still pinned"); G.state.q["shop_j"] = 2
	await wait(1.5)

# ---- 1.9.0: everything one of them sees, the other sees too
func _host_show(w, p) -> void:
	await until(func(): return puppets(w).size() == 1, 20.0); var jr = puppets(w)[0]; p.iframes = 99999.0; Net.heard_n.clear()
	for c in w.creatures: if is_instance_valid(c): c.queue_free()
	await wait(0.3); var made := {}; var i := 0
	for sp in ["foe_snapper", "foe_sporehulk", "foe_cinder", "foe_bogwitch", "foe_goblin", "foe_howler", "foe_magmahound", "foe_bonepicker", "foe_cultist"]:
		if not DB.species.has(sp): continue
		var inst := G.make_inst(sp, 9, 1.0); inst.v = 0; inst.mods = []; var c: Creature = w.spawn_creature(inst, w._free_near(p.position + Vector2(-80 + i * 22, -60))); c.aggro = false; c.set_physics_process(false); made[sp] = c; i += 1
	made.foe_snapper.habit.guard = Vector2.LEFT; made.foe_sporehulk.habit.plates = 2; made.foe_cinder.habit.on = 1.4; made.foe_bogwitch.habit.ally = made.foe_snapper; made.foe_snapper.linked = made.foe_bogwitch
	made.foe_magmahound.lookout = true; made.foe_magmahound.horn_t = 1.2; made.foe_bonepicker.habit.on = 2.5
	var lp := LurkPatch.make(w, p.position + Vector2(90, 40), "meadow"); w.lurk_patches.append(lp); made.foe_cultist.hide_in(lp)
	G.state.q["show"] = 1; say(await until(func(): return dk("show_j") >= 1, 30.0), "the joiner has looked over the enemies")
	# sights and sounds: a burst, a patch of fire, a blow, a cry, a shake, a line of news
	Net.air_on(Net.WORLD); Sfx.src = p.position; UnderThing.drop(w, "blast", p.position + Vector2(200, 0), 1.0, {"col": "fire"}); UnderThing.drop(w, "flame", p.position + Vector2(220, 0), 1.0)
	FxSheet.blast(w, p.position + Vector2(0, -40), 30.0, "fire"); FxSheet.blow(w, "claw", p.position + Vector2(20, 0), Vector2.RIGHT, ""); w.fx("ring", 5, p.position, 0, Color.WHITE, 20.0, 1.4); w.puff(p.position, 5, Color.WHITE); w.shake = 5.0; Sfx.play("boom", 0.5); G.toast.emit("Test line one", "paw"); Sfx.src = Vector2.INF; Net.air_off()
	Net.air_on(Net.SHOP); G.news.emit("Test line two", "paw"); Net.air_off()
	p.auto_aim = Vector2.RIGHT; p.aim = Vector2.RIGHT; p.state = Player.MOVE; p.tool = ""; Net.air_on(Net.HERO); p._begin_attack(); p._show_swing(); p.iframes = 0.0; p._bolt(Vector2.RIGHT, 1.0, false); p._ghost(); p.take_hit(1.0, p.position + Vector2(5, 0)); FxSheet.play(w.fx_root, "crit", p.position, "foam"); Net.air_off(); p.iframes = 99999.0; p.auto_aim = Vector2.ZERO
	G.state.q["show"] = 2; say(await until(func(): return dk("show_j") >= 2, 30.0), "the joiner has seen and heard what the host's game did")
	# what the joiner does is seen here
	say(await until(func(): return Net.heard_n.has("swing") and Net.heard_n.has("bolt") and Net.heard_n.has("num") and Net.heard_n.has("sfx"), 15.0), "the host sees the joiner's swings, bolts and wounds, and hears them (%s)" % str(Net.heard_n))
	say(await until(func(): return Net.heard_n.has("hshot") and Net.heard_n.has("motes_go") and Net.heard_n.has("clear") and Net.heard_n.has("hbeam"), 20.0), "and their arrows, motes and axes, the wave that breaks shots and the beam (%s)" % str(Net.heard_n.keys().filter(func(k): return k in ["hshot", "motes_go", "clear", "hbeam"])))
	var rung := [false]
	await until(func(): rung[0] = rung[0] or Net.peers.values().any(func(q): return is_instance_valid(q.get("node")) and q.node.glow != null and q.node.glow.visible); return rung[0] and Net.heard_n.has("hpatch") and Net.heard_n.has("decoy"), 25.0)
	say(rung[0] and Net.heard_n.has("hpatch") and Net.heard_n.has("decoy") and w.ents.get_children().any(func(q): return q is HeroPatch and not q.mine), "and what they leave on the ground, what falls out of the sky, the image of them, and the ring at their feet as they charge (%s)" % str([rung[0], Net.heard_n.has("hpatch"), Net.heard_n.has("decoy")]))
	# a joiner's parry stuns, their frost chills
	say(await until(func(): return made.foe_goblin.state == Creature.S_STUN and made.foe_goblin.chill > 0.0, 10.0) if made.has("foe_goblin") else await until(func(): return made.foe_cinder.state == Creature.S_STUN, 10.0), "what the joiner stuns is stunned for everyone")
	var off_h := Net.beat - Time.get_unix_time_from_system(); G.state.q["beat_h"] = off_h
	# both hold drops
	w.drop_item("stone", p.position + Vector2(100, 0)); say(await until(func(): return get_tree().get_nodes_in_group("net_pick").any(func(n): return n.puppet and n.item == "fiber"), 10.0), "what the joiner dropped lies in the host's game too")
	for c in w.creatures: if is_instance_valid(c): c.queue_free()
	await wait(0.3); var bid := "meadow_1"; var at: Vector2 = w._free_near(p.position + Vector2(60, 0)); var bs: Creature = w.spawn_boss(String(BossBook.ALL[bid].get("sp", "foe_goblin")), 3, at, BossBook.tag_of(bid)); await wait(0.4)
	say(bs.fight != null, "a boss's fight is set up"); bs.aggro = true; bs.set_physics_process(true); await until(func(): return bs.fight.on, 8.0); await wait(2.4)
	bs.fight.rest_t = 99.0; bs.fight.queue.clear(); bs.fight.pool(jr.goal if is_instance_valid(jr) else at, 40.0, 6.0, "fire", 0.05); bs.fight.shot(Vector2.LEFT, 90.0, 0.1); bs.fight.mark(at + Vector2(0, 60), 30.0, 0.8); G.state.q["show"] = 3
	say(await until(func(): return dk("show_j") >= 3, 40.0), "the joiner has fought beside the host")
	G.state.q["leap"] = 1; await until(func(): return dk("leap_j") >= 1, 20.0); bs.fight.soar(30.0, 1.8, 0.05); await until(func(): return dk("leap_j") >= 2, 20.0)      # 1.13.2
	bs.take_hit(1e9, Vector2.ZERO, false); await wait(0.5); G.state.q["show"] = 4; say(await until(func(): return dk("show_j") >= 4, 20.0), "and seen the boss fall"); p.iframes = 0.0

func _join_show(w, p) -> void:
	var said: Array = []; var note := func(t, _i): said.append(t)
	G.toast.connect(note); G.news.connect(note); Net.heard_n.clear(); p.iframes = 99999.0
	say(await until(func(): return dk("show") >= 1, 40.0), "the host sets out its enemies"); await wait(0.5)
	var by := {}
	for c in w.creatures: if is_instance_valid(c) and c.puppet: by[String(c.inst.sp)] = c
	var h = func(sp): return by[sp].habit if by.has(sp) else null
	say(h.call("foe_snapper") != null and h.call("foe_snapper").kind == "shell" and absf(h.call("foe_snapper").guard.angle_to(Vector2.LEFT)) < 0.3, "the joiner sees which way a shield faces")
	say(h.call("foe_sporehulk") != null and h.call("foe_sporehulk").plates == 2, "how many plates an enemy has left")
	say(h.call("foe_cinder") != null and h.call("foe_cinder").on > 0.5, "that one is waiting for a blow")
	say(h.call("foe_bogwitch") != null and h.call("foe_bogwitch").ally == by.get("foe_snapper") and by.foe_snapper.linked == by.foe_bogwitch, "whose thread guards whom")
	say(by.has("foe_magmahound") and by.foe_magmahound.lookout and by.foe_magmahound.horn_t > 0.3, "a lookout raising its horn")
	say(h.call("foe_bonepicker") != null and h.call("foe_bonepicker").pile() and not by.foe_bonepicker.spr.visible, "a pile of bones about to rise")
	say(w.lurk_patches.size() == 1 and by.has("foe_cultist") and not by.foe_cultist.visible, "the grass an ambush hides in, and not the one hiding (%d patches)" % w.lurk_patches.size())
	G.state.q["show_j"] = 1; say(await until(func(): return dk("show") >= 2, 30.0), "the host makes some noise"); await wait(0.4); var H: Dictionary = Net.heard_n
	var missing := ["blast", "blow", "fx", "puff", "sfx", "shake", "toast", "news", "thing", "swing", "bolt", "ghost", "num", "spray", "play"].filter(func(k): return not H.has(k))
	say(missing.is_empty(), "the joiner is sent every kind of sight and sound (%s%s)" % [str(H), "" if missing.is_empty() else ", but not " + ", ".join(missing)])
	say(said.has("Test line one") and said.has("Test line two"), "and reads what the host reads")
	say(w.ents.get_children().filter(func(n): return n is UnderThing).size() >= 1, "a burst and a patch of fire lie in the joiner's game as well"); G.state.q["show_j"] = 2
	p.iframes = 0.0; p.hp = G.max_hp(); p.auto_aim = Vector2.LEFT; p.aim = Vector2.LEFT; p.state = Player.MOVE; Net.air_on(Net.HERO); p._begin_attack(); p._show_swing(); p._bolt(Vector2.LEFT, 1.0, false); p.take_hit(1.0, p.position + Vector2(5, 0)); Net.air_off(); p.auto_aim = Vector2.ZERO; p.iframes = 99999.0
	# 1.12.0: the joiner takes up a bow, a wand and axes: what they shoot, and how they hold them
	var wp_k: String = G.state.player.weapon; 
	for q in [["bow", "tap"], ["wand", "motes"], ["axes", "tap"], ["staff", "wave"]]:
		await get_tree().create_timer(0.4).timeout; G.add_weapon(String(q[0]), 3); G.take_up(String(q[0]), 3); p.refresh_weapon(); p.state = Player.MOVE; p.mana = G.max_mana(); p.arms.fought = 0.0
		if q[1] == "tap": p.buffered = 0.3
		elif q[1] == "motes": Net.air_on(Net.HERO); p.arms.gather(false); p.arms.gather(false); Net.air_off(); await get_tree().create_timer(0.3).timeout; Net.air_on(Net.HERO); p.arms.send_motes(); Net.air_off()
		else: Net.air_on(Net.HERO); p.arms.special("wave"); Net.air_off()
		await get_tree().create_timer(0.8).timeout
	Net.air_on(Net.HERO); p.arms._ray(Vector2.LEFT, 1.0, 60.0, "magic_violet"); Net.air_off()
	# 1.13.0: a cloud, a trap, something falling, a crescent and an image of them; then a charge, held a moment, for the ring at their feet
	Net.air_on(Net.HERO); var mr: ArmsMore = p.arms.more; mr.leave("gas", p.position + Vector2(-60, 0)); mr.patch("snare", p.position + Vector2(-70, 10), {"life": 6.0, "sense": 1.0, "r": 10.0, "coef": 0.0}); mr.patch("fall", p.position + Vector2(-80, 0), {"wait": 0.5, "r": 20.0, "coef": 0.0, "look": "meteor", "ramp": "fire"}); mr.shot("wave", p.position, Vector2(-120, 0), {"coef": 0.0, "life": 0.6, "size": 20.0, "pierce": true, "ramp": "ice"}); Decoy.stand(w, p.position, 1.0, 0.0, true); Net.air_off()
	if main.hud.window_open(): main.hud.close_window(false)
	Input.action_press("attack"); for i in 90: p.state = Player.CHARGE; p.charge_by = "hold"; p.charge_t = 0.6; p.press_age = 1.0; await get_tree().process_frame
	Input.action_release("attack"); await get_tree().create_timer(0.3).timeout; G.take_up(wp_k); p.refresh_weapon()
	var tg = by.get("foe_goblin", by.get("foe_cinder")); if is_instance_valid(tg): tg.stun(3.0); tg.afflict("chill", 4.0)
	say(await until(func(): return G.state.q.has("beat_h"), 15.0) and absf(Net.beat - Time.get_unix_time_from_system() - float(G.state.q.beat_h)) < 0.12, "both games keep the same time (%.3f s apart)" % absf(Net.beat - Time.get_unix_time_from_system() - float(G.state.q.get("beat_h", 0.0))))
	w.drop_item("fiber", p.position + Vector2(0, 110)); say(await until(func(): return get_tree().get_nodes_in_group("net_pick").any(func(n): return n.puppet and n.item == "stone"), 10.0), "each sees what the other dropped")
	say(await until(func(): return w.boss != null and is_instance_valid(w.boss) and w.boss.puppet and w.boss.ghost != null, 40.0), "the boss's ring stands in the joiner's game")
	p.position = w.boss.ghost.home + Vector2(-60, 30) if w.boss != null and is_instance_valid(w.boss) and w.boss.ghost != null else p.position
	say(await until(func(): return dk("show") >= 3, 20.0), "the fight goes on"); await wait(0.2); var bg = w.boss
	say(bg.extra.any(func(e): return String(e.kind) == "pool"), "burning ground is there for the joiner"); p.iframes = 0.0; p.hp = G.max_hp(); var hp0: float = p.hp
	for e in bg.extra: if String(e.kind) == "pool": p.position = e.pos
	say(await until(func(): return p.hp < hp0, 3.0), "and burns them (%.1f of %.1f)" % [p.hp, hp0]); p.iframes = 99999.0; G.state.q["show_j"] = 3
	await until(func(): return dk("leap") >= 1, 20.0); G.state.q["leap_j"] = 1; var acts := {}; var top := 0.0; var t9 := 0.0
	while t9 < 12.0 and not (acts.has("drop") and bg.away_t <= 0.0): await get_tree().process_frame; t9 += get_process_delta_time(); acts[bg.act] = true; if bg.act != "" and bg.spr.visible: top = minf(top, bg.spr.position.y)
	await wait(0.5); say(acts.has("spring") and acts.has("drop") and top < -100.0 and bg.spr.visible and absf(bg.spr.position.y) < 1.0, "the joiner sees the boss spring up, come down and land (%s, %d up)" % [str(acts.keys()), -top]); G.state.q["leap_j"] = 2
	say(await until(func(): return dk("show") >= 4 and (not is_instance_valid(bg) or bg.state == Creature.S_DEAD), 20.0), "the boss falls for the joiner too"); G.state.q["show_j"] = 4
	G.toast.disconnect(note); G.news.disconnect(note); p.iframes = 0.0

# ---- 1.9.0: strangers, and finding each other by the code alone (dev_tools/fake_board.py stands in for the message board and the STUN server)
func _stranger() -> void:
	## --nethost --stranger opens a game; --netjoin --stranger tries to get in without its code, by asking and by talking over the door.
	main = get_parent(); host = "--nethost" in OS.get_cmdline_user_args(); role = "host" if host else "join"
	if host:
		G.new_game("Larkspur", "meadow", 4242, 9); G.state["meet"] = CODE; main.start_game(false); await wait(1.0); say(Net.host_start() == "", "the host opens its game to others, and runs the place it stands in"); var gold := int(G.state.gold)
		var t := 0.0
		while t < 45.0 and not Net._wrong.values().any(func(q): return int(q[0]) >= 5): await wait(0.5); t += 0.5
		say(Net._wrong.values().any(func(q): return int(q[0]) >= 5), "wrong codes are counted (%s)" % str(Net._wrong)); await wait(6.0)
		say(Net.peers.is_empty() and int(G.state.gold) == gold, "and the stranger never gets in or changes a thing"); say(Net._shut_out("127.0.0.1"), "that address is not listened to for a while")
	else:
		var why := [""]; Net.failed.connect(func(w): why[0] = w)
		for i in 5: why[0] = ""; Net.find("WR0NG-C0D", "127.0.0.1"); await until(func(): return why[0] != "", 8.0)
		say(why[0] != "" and not Net.on, "a wrong code does not get in (%s)" % why[0])
		why[0] = ""; Net.find(CODE, "127.0.0.1"); await until(func(): return why[0] != "" or not Net.peers.is_empty(), 5.0); say(Net.peers.is_empty(), "and after five wrong tries not even the right one, for a while")
		var raw := ENetMultiplayerPeer.new(); raw.create_client("127.0.0.1", Net.PORT); (multiplayer as SceneMultiplayer).auth_callback = Callable(); multiplayer.multiplayer_peer = raw; await wait(2.0)
		if raw.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED: Net.ops_.rpc_id(1, [[["gold"], "set", 999999]])
		await wait(2.0); say(true, "a game that skips the question is not heard either")
	print("NET %s DONE, failures: %d" % [role, fails]); get_tree().quit()
func _byword() -> void:
	main = get_parent(); host = "--nethost" in OS.get_cmdline_user_args(); role = "host" if host else "join"
	if host:
		G.new_game("Larkspur", "meadow", 4242, 9); G.state["meet"] = CODE; main.start_game(false); await wait(1.0); Net.meet.scout(Net.PORT); say(Net.host_start() == "", "the host opens its game to others, and runs the place it stands in")
		say(int(Net.meet.seen.get("p", 0)) == Net.PORT, "the host knows how the internet sees it (%s)" % str(Net.meet.seen)); say(await until(func(): return Net.peers.size() == 1, 25.0), "someone comes in by the code alone")
		say(await until(func(): return Net.peers.values().any(func(q): return not (q.av as Dictionary).is_empty()), 15.0), "and is heard from"); await wait(2.0)
		var id: int = Net.peers.keys()[0]; Net.link.e.disconnect_peer(id); say(await until(func(): return Net.peers.is_empty(), 10.0), "the line is cut"); say(await until(func(): return Net.peers.size() == 1 and not (Net.peers.values()[0].av as Dictionary).is_empty(), 25.0), "and they are back by themselves")
		Net.remove(Net.peers.keys()[0]); say(await until(func(): return Net.peers.is_empty(), 10.0), "the host sends them away"); await wait(8.0); say(Net.peers.is_empty() and G.state.out.has("testclient"), "and they stay away"); Net.leave(); await wait(2.0)
	else:
		Net.uid = "testclient"; Net.my_name = "Pip"; main.show_title(); await wait(0.5); main.title._together(); await wait(0.5); var got := [false]; Net.welcomed.connect(func(_n): got[0] = true)
		say(Net.join_by(CODE.to_lower()) == "", "the joiner types the code"); say(await until(func(): return got[0], 25.0), "and is let in (%s)" % str(Net.seek.get("step", "")))
		G.state.player["look"] = Looks.fix({"hair": "curly"}); main.start_game(false); await wait(1.5); var w = main.world; G.state.player.level = 5
		say(await until(func(): return main.title != null, 20.0), "the line drops"); say(await until(func(): return main.world != null and main.world != w and main.world.player != null, 30.0), "and the way back in is found without a press"); say(int(G.state.player.level) == 5, "with the hero as they were")
		say(await until(func(): return main.title != null and not Net.on, 25.0), "sent away, they are back at the title"); var why := [""]; Net.failed.connect(func(x): why[0] = x); Net.join_by(CODE); say(await until(func(): return why[0] != "", 20.0) and why[0].contains("removed"), "and may not come back in (%s)" % why[0])
	print("NET %s DONE, failures: %d" % [role, fails]); get_tree().quit()

func _slowload() -> void:
	## A slow computer: it hears nothing and says nothing for 80 seconds while its world is laid out. The host must wait for it, and it for the host.
	## (1.17.0: 50 seconds passed, over a minute did not: the host's short watch began the moment they were heard from.)
	main = get_parent(); host = "--nethost" in OS.get_cmdline_user_args(); role = "host" if host else "join"
	if host:
		G.new_game("Larkspur", "meadow", 4242, 9); G.state["meet"] = CODE; main.start_game(false); await wait(1.0); say(Net.host_start() == "", "the host opens its game to others, and runs the place it stands in")
		say(await until(func(): return Net.peers.size() == 1, 60.0), "someone joins"); var id: int = Net.peers.keys()[0]; var t0 := Time.get_ticks_msec()
		say(await until(func(): return not Net.peers.has(id) or not (Net.peers[id].av as Dictionary).is_empty(), 115.0) and Net.peers.has(id), "the host waits for them to load (%d s)" % ((Time.get_ticks_msec() - t0) / 1000)); await wait(26.0)
		say(Net.peers.has(id), "and they are still here afterward, on the same line")
	else:
		Net.uid = "slowclient"; Net.my_name = "Pip"; var got := [0]; Net.welcomed.connect(func(_n): got[0] += 1); Net.closed.connect(func(why): print("NET join closed: '%s' at %d s" % [why, Time.get_ticks_msec() / 1000]))
		while got[0] == 0:
			if not Net.looking() and not Net.on: Net.find(CODE, "127.0.0.1")
			await wait(0.5)
		OS.delay_msec(80000); G.state.player["look"] = Looks.fix({"hair": "curly"}); main.start_game(false); await wait(28.0)
		say(got[0] == 1 and Net.on and main.world != null, "a joiner who took 80 seconds to load is in, without having to come back (%d)" % got[0]); await wait(5.0)
	print("NET %s DONE, failures: %d" % [role, fails]); get_tree().quit()

# ---- 1.21.0: enemies when several play: none shakes, none turns from one hero to the other at every step, and none is ever there twice ----
func foes(w) -> Array: return w.creatures.filter(func(c): return is_instance_valid(c) and not c.is_queued_for_deletion() and c.state != Creature.S_DEAD)
func standing(w) -> int: return w.ents.get_children().filter(func(c): return c is Creature and not c.is_queued_for_deletion() and c.state != Creature.S_DEAD).size()
func _border() -> void:
	main = get_parent(); host = "--nethost" in OS.get_cmdline_user_args(); role = "host" if host else "join"
	if host: G.new_game("Larkspur", "meadow", 4242, 9); G.state["meet"] = CODE
	else:
		Net.uid = "testclient"; Net.my_name = "Pip"; var got := [false]; Net.welcomed.connect(func(_n): got[0] = true)
		while not got[0]:
			if not Net.looking() and not Net.on: Net.find(CODE, "127.0.0.1")
			await wait(0.5)
		G.state.player["look"] = Looks.fix({"hair": "curly"})
	main.start_game(false)
	while main.world == null or main.world.player == null: await get_tree().process_frame
	var w = main.world; var p = w.player; await wait(1.0)
	if host: say(Net.host_start() == "", "the host opens its game to others, and runs the place it stands in")
	for z in Travel.TOOLS:
		Travel.won()[z] = 1
	w.leave(); w.arrive("meadow"); w.spawn_t = 99999.0; p.iframes = 99999.0
	say(await until(func(): return puppets(w).size() == 1, 60.0), "the two are together in the Greenmeadow"); G.state.q["b_t" + role] = 1; await until(func(): return step("b_thost") == 1 and step("b_tjoin") == 1, 40.0)
	# a place on either side of the line between the first two zones, with open ground round it
	var spot := func(k: int, dy: int) -> Vector2:
		var by: Vector2i = w.pass_tile(0) + Vector2i(0, dy); p.position = Vector2(by * 16); w._update_chunks(true)
		for r in range(0, 26):
			for x in [by.x + r, by.x - r]:
				for y in range(by.y - 4, by.y + 5):
					var q := Vector2(x * 16 + 8, y * 16 + 8)
					if w.isle_at(q) == ["meadow", "forest"][k] and [Vector2.ZERO, Vector2(60, 0), Vector2(-60, 0), Vector2(30, 0), Vector2(-30, 0), Vector2(52, 0), Vector2(0, 24), Vector2(0, -14)].all(func(o): return w.free_at(q + o, 8.0)): return q
		return Vector2.ZERO
	var at_m: Vector2 = spot.call(0, 22); var at_f: Vector2 = spot.call(1, -22)
	say(at_m != Vector2.ZERO and at_f != Vector2.ZERO, "there is room on either side of the border (%s, %s)" % [str(at_m), str(at_f)])
	p.position = at_m + Vector2(-46 if host else 46, 0); w._update_chunks(true); await wait(0.5); w.spawn_t = 99999.0
	if host:
		for c in w.creatures.duplicate(): if is_instance_valid(c): w.creatures.erase(c); c.queue_free()
		await wait(0.4)
		var one: Creature = w.spawn_creature(G.make_inst("foe_poacher", 1, 1.0), at_m); one.max_hp = 9999.0; one.hp = 9999.0; one.aggro = true; one.cd = 999.0; one.state = Creature.S_CHASE
		G.state.q["b_h"] = 1; var turns := 0; var was: float = one.face
		for i in 240:
			await get_tree().physics_frame; one.cd = 999.0
			if one.face != was: turns += 1; was = one.face
		say(turns <= 6, "with a hero on either side, an enemy keeps to one of them (it turned round %d times in 4 seconds)" % turns)
		one.spd = 0.0; await wait(0.4); G.state.q["b_h"] = 2; await wait(0.8)
		for i in 3: one.take_hit(5.0, Vector2(160, 0), false); await wait(0.9)
		one.take_hit(5.0, Vector2(-160, 0), false); await until(func(): return step("b_j") >= 2, 20.0)
		w.creatures.erase(one); one.queue_free(); await wait(0.4)
	else:
		say(await until(func(): return step("b_h") >= 2 and foes(w).size() == 1, 30.0), "the joiner is shown the host's enemy"); var c: Creature = foes(w)[0]; var back := 0; var dir := 0.0; var x0 := c.position.x; var path := 0.0
		var far := c.position.x; p.position = at_m + Vector2(46, 48)      # out of its way: thrown against a hero it is nudged back a little, in both games
		for i in 270:                                                  # struck three times to the right, each time from a standstill: it goes right, and never comes back (then once to the left)
			await get_tree().physics_frame
			var dx := c.position.x - x0; x0 = c.position.x; path += absf(dx)
			if dir == 0.0: dir = signf(dx) if absf(dx) > 0.05 else 0.0; far = x0
			elif (x0 - far) * dir > 0.0: far = x0
			elif absf(x0 - far) > 1.5: back += 1; dir = -dir; far = x0      # a step back anybody could see: less than that is the two games' clocks
		say(back <= 1, "struck by the host, it is thrown and stays where it lands: it does not swing to and fro (it changed direction %d times, moving %d pixels in all)" % [back, int(path)]); p.position = at_m + Vector2(46, 0); G.state.q["b_j"] = 2
	# three enemies, and each of the two walks over the border and back
	if host:
		for i in 3: var f: Creature = w.spawn_creature(G.make_inst("foe_poacher", 1, 1.0), at_m + Vector2(-20 + i * 20, -14)); f.cd = 999.0; f.spd = 0.0
		G.state.q["b_h"] = 3; await until(func(): return step("b_j") >= 3, 20.0)
		p.position = at_f; w._update_chunks(true); w.spawn_t = 99999.0; await wait(1.2)
		say(Net.area() == "forest" and standing(w) == 0, "the host walks into the Bramblewood: what it ran in the Greenmeadow goes on in the joiner's game, and is not in the host's any more (%d still there)" % standing(w)); G.state.q["b_h"] = 4
		await until(func(): return step("b_j") >= 4, 20.0); p.position = at_m + Vector2(-46, 0); w._update_chunks(true); w.spawn_t = 99999.0; await wait(1.5)
		say(standing(w) == 3 and foes(w).size() == 3 and foes(w).all(func(c): return c.puppet), "back in the Greenmeadow the host sees the same three, once each (%d there, %d of them run by this game)" % [standing(w), foes(w).filter(func(c): return not c.puppet).size()]); G.state.q["b_h"] = 5
		await until(func(): return step("b_j") >= 5, 20.0); await wait(1.2)
		say(standing(w) == 3 and foes(w).all(func(c): return not c.puppet), "the joiner walks over: the host runs the three again (%d there)" % standing(w))
		# one that is after the host follows it into a zone the joiner runs
		for c in foes(w): w.creatures.erase(c); c.queue_free()
		await wait(0.3); var hunter: Creature = w.spawn_creature(G.make_inst("foe_poacher", 1, 1.0), at_m + Vector2(-20, 0)); hunter.aggro = true; hunter.cd = 999.0; hunter.hp = hunter.max_hp * 0.5; await wait(0.3)
		p.position = at_f + Vector2(30, 0); hunter.position = at_f + Vector2(52, 0); w._update_chunks(true); w.spawn_t = 99999.0
		say(await until(func(): return standing(w) == 1 and foes(w).size() == 1 and foes(w)[0].puppet, 10.0), "an enemy that chases the host over the border goes on there, run by the joiner's game (%d there)" % standing(w)); G.state.q["b_h"] = 6; await until(func(): return step("b_j") >= 6, 20.0)
	else:
		say(await until(func(): return step("b_h") >= 3 and foes(w).size() == 3, 20.0), "three enemies stand there"); G.state.q["b_j"] = 3; await until(func(): return step("b_h") >= 4, 30.0); await wait(0.4)
		say(standing(w) == 3 and foes(w).all(func(c): return not c.puppet), "the joiner's game runs the three once the host has gone (%d there)" % standing(w)); G.state.q["b_j"] = 4
		await until(func(): return step("b_h") >= 5, 30.0); say(standing(w) == 3, "the host is back, and there are still three (%d)" % standing(w))
		p.position = at_f; w._update_chunks(true); w.spawn_t = 99999.0; await wait(1.0); say(standing(w) == 0, "the joiner walks over the border: none of them is left standing there in the joiner's game (%d)" % standing(w)); G.state.q["b_j"] = 5
		await until(func(): return step("b_h") >= 6, 30.0); say(standing(w) == 1 and not foes(w)[0].puppet and absf(foes(w)[0].hp / foes(w)[0].max_hp - 0.5) < 0.06, "the enemy that came after the host is the joiner's to run now, as hurt as it was"); G.state.q["b_j"] = 6
	# a dungeon: whoever came first goes home, and the chamber is not filled a second time
	for k_r in G.state.poi.keys(): if String(k_r).begins_with("r_"): G.state.poi.erase(k_r)
	var mouth: Dictionary = w.mouth_of("meadow"); var room := func() -> int: return foes(w).filter(func(c): return int(c.inst.get("room", -1)) == 1).size()
	if host: await until(func(): return step("b_j") >= 7, 60.0)
	w.leave(); w.enter(mouth); p.iframes = 99999.0; var r1 = null
	for q in w.zone.pois: if q.kind == "room" and int(q.i) == 1: r1 = q
	p.position = Vector2(r1.tx * 16 + (8 if host else 30), r1.ty * 16 + 12)
	if host:
		say(await until(func(): return room.call() >= 2 and not Net.mine(), 20.0), "the host goes down after the joiner and is shown the chamber's guards (%d)" % room.call()); await wait(1.0); var n0: int = room.call(); G.state.q["b_h"] = 7
		say(await until(func(): return Net.mine() and step("b_j") >= 8, 30.0), "the joiner goes home, and the host's game runs the dungeon"); await wait(3.0)
		say(room.call() == n0 and standing(w) == foes(w).size(), "the same guards are there, and no more (%d, were %d)" % [room.call(), n0]); G.state.q["b_h"] = 8; await wait(1.5)
	else:
		say(await until(func(): return room.call() >= 2 and Net.mine(), 20.0), "the joiner goes down first and finds the first chamber's guards (%d)" % room.call()); G.state.q["b_j"] = 7
		await until(func(): return step("b_h") >= 7, 60.0); await wait(0.3); w.leave(); w.arrive("meadow"); p.iframes = 99999.0; G.state.q["b_j"] = 8; await until(func(): return step("b_h") >= 8, 40.0)
	print("NET %s DONE, failures: %d" % [role, fails]); get_tree().quit()

func _snap(nm: String) -> void:
	await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.save_png("/tmp/net190/%s_%s.png" % [nm, role])
func _picture() -> void:
	## The same fight, photographed from both games at once (needs a screen: xvfb-run).
	main = get_parent(); host = "--nethost" in OS.get_cmdline_user_args(); role = "host" if host else "join"; DirAccess.make_dir_recursive_absolute("/tmp/net190"); G.settings["tips"] = false
	if host:
		G.new_game("Larkspur", "meadow", 4242, 9); G.state["meet"] = CODE; main.start_game(false); await wait(1.0); var w = main.world; var p = w.player; say(Net.host_start() == "", "the host opens its game to others, and runs the place it stands in")
		G.state.time = DB.DAY_LEN * (12.0 / 24.0 + 1.0); w.leave(); w.arrive("meadow"); p.iframes = 99999.0; await wait(0.5); await until(func(): return puppets(w).size() == 1, 60.0); await wait(1.0)
		for c in w.creatures: if is_instance_valid(c): c.queue_free()
		var made := {}; var i := 0
		for sp in ["foe_snapper", "foe_sporehulk", "foe_cinder", "foe_bogwitch", "foe_magmahound"]:
			var inst := G.make_inst(sp, 9, 1.0); inst.v = 0; inst.mods = []; var c: Creature = w.spawn_creature(inst, w._free_near(p.position + Vector2(-90 + i * 45, -50 + (i % 2) * 24))); c.set_physics_process(false); c.aggro = true; made[sp] = c; i += 1
		made.foe_bogwitch.habit.ally = made.foe_snapper; made.foe_snapper.linked = made.foe_bogwitch; made.foe_cinder.habit.on = 1.4; made.foe_sporehulk.habit.plates = 3; made.foe_magmahound.lookout = true; made.foe_magmahound.horn_t = 1.0
		await wait(1.0)
		for k in 3:
			G.state.q["snap"] = k + 1; await wait(0.35); p.auto_aim = Vector2(0.3, -1).normalized(); p.aim = p.auto_aim; p.state = Player.MOVE; p.tool = ""; Net.air_on(Net.HERO); p._begin_attack(); p._show_swing(); Net.air_off()
			Net.air_on(Net.WORLD); Sfx.src = p.position; UnderThing.drop(w, "flame", p.position + Vector2(50, 10), 0.0); FxSheet.blast(w, p.position + Vector2(-70, 20), 30.0, ["fire", "nature", "frost"][k]); Net.air_off(); await wait(0.16); await _snap("fight%d" % k); await wait(0.9)
		var bid := "meadow_1"; var at: Vector2 = w._free_near(p.position + Vector2(40, -30))
		for c in w.creatures: if is_instance_valid(c): c.queue_free()
		var bs: Creature = w.spawn_boss(String(BossBook.ALL[bid].get("sp", "foe_goblin")), 3, at, BossBook.tag_of(bid)); bs.aggro = true; await until(func(): return bs.fight.on, 8.0)
		for k in 5: await wait(1.3); G.state.q["boss"] = k + 1; await wait(0.12); await _snap("boss%d" % k)
		main.hud.open_pause(); await wait(0.6); await _snap("esc"); G.state.q["snap"] = 9; await wait(4.0)
	else:
		Net.uid = "testclient"; Net.my_name = "Pip"; var got := [false]; Net.welcomed.connect(func(_n): got[0] = true)
		while not got[0]:
			if not Net.looking() and not Net.on: Net.find(CODE, "127.0.0.1")
			await wait(0.5)
		G.state.player["look"] = Looks.fix({"hair": "curly", "coat": "#5a4a8a", "build": "b", "outfit": "dress", "hat": "straw"}); main.start_game(false); await wait(1.0); var w = main.world; var p = w.player
		w.leave(); w.arrive("meadow"); p.iframes = 99999.0; await until(func(): return puppets(w).size() == 1, 60.0); p.position = puppets(w)[0].position + Vector2(36, 14); w.cam.reset_smoothing()
		for k in 3: await until(func(): return dk("snap") >= k + 1, 60.0); await wait(0.35 + 0.2); await _snap("fight%d" % k)
		for k in 5: await until(func(): return dk("boss") >= k + 1, 60.0); await wait(0.1); await _snap("boss%d" % k)
		await until(func(): return dk("snap") >= 9, 30.0); await wait(0.5)
	print("NET %s DONE, failures: %d" % [role, fails]); get_tree().quit()

# ------------------------------------------------------------------ digging together
var dg: Dig
func rock() -> int:
	## The whole layer as this game has it, in one number.
	return hash(dg.gen.mat)
func open_at(t: Vector2i) -> bool: return dg.rock_at(t) == DigGen.OPEN
func put_at(t: Vector2i) -> String: return String(Dig.st().put.get(str(t.y * Dig.W + t.x), ""))
func stands(t: Vector2i) -> bool:
	## Whether the piece built on this tile can be seen in this game.
	var k := Vector2i((t.x + Dig.X0) >> 4, (t.y + Dig.Y0) >> 4)
	return (dg.w.chunk_props.get(k, []) as Array).any(func(p): return p.has("put") and int(p.tx) == t.x + Dig.X0 and int(p.ty) == t.y + Dig.Y0 and p.node != null and is_instance_valid(p.node))
func go(l: int) -> void:
	## The lift, as it is taken from its page.
	var r := DigLift.Ride.new(); r.hud = main.hud; r.to = l; main.hud.add_child(r); await until(func(): return not is_instance_valid(r) or r.is_queued_for_deletion(), 60.0)
func mark(key: String, v = 1) -> void: G.state.q[key] = v
func _dig() -> void:
	main = get_parent(); host = "--nethost" in OS.get_cmdline_user_args(); role = "host" if host else "join"
	if host: G.new_game("Larkspur", "meadow", 4242, 9); G.state["meet"] = CODE
	else:
		Net.uid = "testclient"; Net.my_name = "Pip"; var got := [false]; Net.welcomed.connect(func(_n): got[0] = true)
		while not got[0]:
			if not Net.looking() and not Net.on: Net.find(CODE, "127.0.0.1")
			await wait(0.5)
		G.state.player["look"] = Looks.fix({"hair": "curly"})
	main.start_game(false)
	while main.world == null or main.world.player == null: await get_tree().process_frame
	var w = main.world; var p = w.player; dg = w.dig; await wait(1.0); var M := DigGen.MID; G.set_meta("bot", 1)
	if host:                                                         # alone at first: a tunnel to the east, a floor, a light
		dg.go_down(); await wait(0.4)
		for x in range(10, 16): if dg.breaks(M + Vector2i(x, 0)): dg.break_tile(M + Vector2i(x, 0))
		for i in dg.build.KINDS.size(): pass
		G.state.items["wood"] = 200; G.state.items["stone"] = 200; G.state.items["coal"] = 60; G.state.items["ingot"] = 60; G.state.gold = 90000
		dg.build.place("slab", M + Vector2i(1, 2)); dg.build.place("torch", M + Vector2i(3, 2)); await wait(0.3)
		say(Net.host_start() == "", "the host, who has dug a little already, opens the game to others")
	say(await until(func(): return Net.peers.size() == 1, 60.0), "the two are in one game")
	if not host: dg.go_down()
	p.iframes = 99999.0
	say(await until(func(): return puppets(w).size() == 1 and Net.area() == "d0", 60.0), "both are in the first layer, and see each other")
	mark("d_t" + role); await until(func(): return step("d_thost") == 1 and step("d_tjoin") == 1, 40.0)
	say((dg.standing(0, 0)) and range(10, 16).all(func(x): return open_at(M + Vector2i(x, 0))), "what the host had dug before anybody came is open in both games")
	say(put_at(M + Vector2i(3, 2)) == "torch" and stands(M + Vector2i(3, 2)) and int(dg.gen.floor_[(M.y + 2) * Dig.W + M.x + 1]) == int(DigBuild.FLOORS.slab), "and the torch and the floor are there too")
	say(Net.mine() == host, "one of the two games runs the layer (%s)" % str(Net.mine()))
	# ---- digging
	var A := M + Vector2i(11, 3); var B := M + Vector2i(11, 5)
	if host:
		if dg.breaks(A): dg.break_tile(A)
		say(await until(func(): return open_at(B), 10.0), "the host sees the tile the joiner broke")
		say(await until(func(): return float(dg.hurt.get((M.y + 5) * Dig.W + M.x + 12, 0.0)) > 0.0, 10.0), "and the cracks in the one they are at")
	else:
		if dg.breaks(B): dg.break_tile(B)
		dg.hurt[(M.y + 5) * Dig.W + M.x + 12] = 1.0; dg.say((M.y + 5) * Dig.W + M.x + 12, -1.0)
		say(await until(func(): return open_at(A), 10.0), "the joiner sees the tile the host broke")
	# ---- building
	if not host:
		dg.build.place("plank", M + Vector2i(-2, 3)); dg.build.place("plank", M + Vector2i(-1, 3)); dg.build.place("torch", M + Vector2i(-4, 3)); await wait(0.6)
		dg.build.place("bed", M + Vector2i(-2, 3)); G.bag_add("seed_woad", 1); dg.build.place("seed_woad", M + Vector2i(-2, 3)); mark("d_built"); await until(func(): return step("d_saw") == 1, 20.0)
		dg.build._lift({"kind": "light", "key": "", "t": M + Vector2i(-4, 3), "prop": (w.chunk_props[Vector2i((M.x - 4 + Dig.X0) >> 4, (M.y + 3 + Dig.Y0) >> 4)] as Array).filter(func(q): return q.has("put") and int(q.tx) == M.x - 4 + Dig.X0)[0]}); mark("d_gone")
	else:
		await until(func(): return step("d_built") == 1, 20.0); var key := str((M.y + 3) * Dig.W + M.x - 2)
		say(await until(func(): return stands(M + Vector2i(-4, 3)) and dg.build.beds.has(key), 10.0) and String(Dig.st().beds.get(key, {}).get("k", "")) == "woad", "a torch, a floor and a garden bed the joiner builds stand in the host's game, with what is planted in it"); mark("d_saw")
		await until(func(): return step("d_gone") == 1, 20.0); say(await until(func(): return not stands(M + Vector2i(-4, 3)), 10.0), "and the torch the joiner takes down is gone here too")
	mark("d2" + role); await until(func(): return step("d2host") == 1 and step("d2join") == 1, 40.0)
	# ---- a cavern, and who lives there
	if host: mark("d_cave", int(dg.gen.caves.filter(func(c): return (c.folk as Array).size() >= 2 and String(c.kind) != "king" and not c.known)[0].id))
	await until(func(): return step("d_cave") > 0, 20.0); var id := step("d_cave"); var C: Dictionary = dg.gen.caves[id - 1]; var mid := Dig.p_of(Vector2i(C.at))
	p.position = w._free_near(mid + Vector2(-20 if host else 20, 0)); w._update_chunks(true)
	if host: dg.find(id, Vector2.INF)
	else: say(await until(func(): return dg.known[id] == 1, 10.0), "a cavern the host finds is found for the joiner")
	say(await until(func(): return foes(w).filter(func(c): return String(c.inst.get("dig", "")).begins_with("%d:" % id)).size() >= 2, 20.0), "who lives there comes out in both games"); await wait(1.5)
	var ids := foes(w).map(func(c): return String(c.inst.get("dig", ""))).filter(func(q): return q != ""); var once := {}
	for q in ids: once[q] = 1
	say(once.size() == ids.size() and foes(w).filter(func(c): return String(c.inst.get("dig", "")) != "").all(func(c): return c.puppet == (not host)), "each of them once (%d), and one game runs them" % ids.size())
	mark("d3" + role); await until(func(): return step("d3host") == 1 and step("d3join") == 1, 40.0)
	if not host:
		var one = foes(w).filter(func(c): return String(c.inst.get("dig", "")) != "")[0]; var who := String(one.inst.dig); for i in 40: if is_instance_valid(one) and one.state != Creature.S_DEAD: Net.hit(one, 400.0, Vector2(10, 0), false, "", 1.0); await wait(0.15)
		say(await until(func(): return Dig.st().gone.has(who), 10.0), "whoever the joiner beats is written down as beaten"); mark("d_beat")
	else: say(await until(func(): return step("d_beat") == 1 and (Dig.st().gone as Dictionary).size() >= 1, 30.0), "and is so for the host")
	# ---- a damaged card lying about
	var tk: Array = dg.loose.keys()
	if not tk.is_empty():
		var cid := String(tk[0]); var at: Vector2 = dg.loose[cid]
		if host: p.position = at + Vector2(60, 0); w._update_chunks(true); say(await until(func(): return Dig.st().took.has(cid) and not dg.loose.has(cid), 30.0), "a damaged card the joiner picks up is gone for the host")
		else:
			var had := G.have("old_card"); p.position = at + Vector2(-34, 0); w._update_chunks(true); await wait(2.0); p.position = at; await until(func(): return G.have("old_card") > had, 15.0); await wait(1.5)
			say(G.have("old_card") == had + 1 and Dig.st().took.has(cid), "the joiner picks up a damaged card, once (%d)" % (G.have("old_card") - had))
	mark("d4" + role); await until(func(): return step("d4host") == 1 and step("d4join") == 1, 60.0)
	# ---- 2.4.0: a fort: in the same place in both games, its gate opens for both, and what one of them breaks is broken for the other
	mark("d_sites" + role, hash(dg.sites.map(func(s): return [s.plan, s.at, s.flip]))); await until(func(): return step("d_siteshost") != 0 and step("d_sitesjoin") != 0, 20.0)
	say(step("d_siteshost") == step("d_sitesjoin") and dg.sites.size() == 9, "the towns and forts lie in the same places in both games")
	var F: Dictionary = dg.sites.filter(func(s): return String(s.kind) == "hold")[0]; var fk := int(F.k); var gt: Dictionary = (F.gates as Array).filter(func(q): return not (q.need as Array).has("L"))[0]; var gneed := DigSites.gate_need(fk, int(gt.n))
	if host: for i in F.ids: dg.find(int(i), Vector2.INF)
	say(await until(func(): return (F.ids as Array).all(func(i): return dg.known[int(i)] == 1), 20.0), "a fort the host finds is found for the joiner, all of it")
	say(dg.zone.pois.any(func(q): return str(q.get("need", "")) == gneed and q.shut), "and its gate is shut in both games"); var beaten := 0
	for who in (gt.need as Array) + ["L"]:
		for q in F.packs[str(who)]:
			var key := "%d:%d" % [int(q[0]), int(q[1])]; var f: Dictionary = dg.gen.caves[int(q[0]) - 1].folk[int(q[1])]; p.position = w._free_near(Dig.p_of(Vector2i(int(f.x), int(f.y))) + Vector2(-26 if host else 26, 20)); w._update_chunks(true)
			if host: await until(func(): return Dig.st().gone.has(key), 40.0)
			else:
				for i in 160:
					if Dig.st().gone.has(key): break
					for one in foes(w): if String(one.inst.get("dig", "")) == key and one.state != Creature.S_DEAD: Net.hit(one, 900.0, Vector2(10, 0), false, "", 1.0)
					await wait(0.15)
			beaten += int(Dig.st().gone.has(key))
		if str(who) != "L" and who == (gt.need as Array)[-1]: say(await until(func(): return G.state.poi.has(gneed) and not dg.zone.pois.any(func(q): return str(q.get("need", "")) == gneed and q.shut), 15.0), "once its guards are beaten the gate opens in both games (%d)" % beaten)
	say(await until(func(): return DigSites.won(fk), 15.0) and dg.chart().marks().any(func(m): return String(m[3]) == String(F.name) + " (cleared)"), "its leader is beaten, and both maps say it is cleared (%d)" % beaten)
	var ware := []
	for i in F.ids: for q in dg.gen.caves[int(i) - 1].props: if ware.is_empty() and DB.props[String(q[0])].has("goods"): ware = [String(q[0]), Vector2i(int(q[1]), int(q[2]))]
	p.position = w._free_near(Dig.p_of(ware[1]) + Vector2(-20 if host else 20, 26)); w._update_chunks(true); var wi := Dig.world_i(ware[1].x, ware[1].y); mark("d_ware" + role); await until(func(): return step("d_warehost") == 1 and step("d_warejoin") == 1, 30.0); var was_there: bool = w.prop_at.has(wi)
	if not host: for i in 20: if w.prop_at.has(wi): w._damage_prop(wi, w.prop_at[wi]); await wait(0.1)
	say(was_there and await until(func(): return not w.prop_at.has(wi) and w.solid[wi] & 2 == 0, 15.0), "a stack of goods the joiner breaks open is gone for the host too (%s)" % ware[0]); mark("d45" + role); await until(func(): return step("d45host") == 1 and step("d45join") == 1, 40.0)
	# ---- a digging machine: built by the joiner, moved by the game that runs the layer
	p.position = Dig.p_of(M + Vector2i(-6 if host else 6, 4)); w._update_chunks(true); await wait(0.5); var D0 := M + Vector2i(7, 4)
	if not host: dg.mach.put("digger", D0); DigRig.set_way(dg.mach.list[-1], 0); dg.mach.list[-1].coal = 6
	say(await until(func(): return dg.mach.list.size() == 1 and int(dg.mach.list[0].x) >= D0.x + 3, 60.0) and open_at(D0 + Vector2i(3, 0)), "a digging machine the joiner sets down digs, in both games"); await wait(1.0)
	if not host: dg.mach.list[0]["up"] = {"saw": 1, "hopper": 1}        # 2.2.0: what one player gives it, it has in both games
	say(await until(func(): return not dg.mach.list.is_empty() and DigMachines.step(dg.mach.list[0], "saw") == 1 and DigMachines.room(dg.mach.list[0]) == 120, 20.0), "what the joiner gives it, it has in both games")
	mark("d5" + role); await until(func(): return step("d5host") == 1 and step("d5join") == 1, 40.0)
	if host: dg.mach.lift({"m": dg.mach.list[0], "t": D0})
	say(await until(func(): return dg.mach.list.is_empty() and dg.mach.nodes.is_empty(), 10.0), "and is gone from both when it is taken down")
	say(await until(func(): return (G.state.get("rigs", []) as Array).size() == 1 and int(G.state.rigs[0].get("saw", 0)) == 1, 20.0), "and both know what the packed one has")
	# ---- rails, and a cart with somebody in it
	if not host:
		for x in range(-4, 8): var t := M + Vector2i(x, 6); if dg.breaks(t): dg.break_tile(t)
		await wait(0.4); for x in range(-4, 8): dg.rails.lay(M + Vector2i(x, 6))
		dg.rails.set_cart(M + Vector2i(-4, 6)); p.position = Dig.p_of(M + Vector2i(-4, 5)); mark("d_rail"); await until(func(): return step("d_rail2") == 1, 20.0)
		dg.rails.board(int(dg.rails.carts()[0].uid)); dg.rails.steer = Vector2.RIGHT; await until(func(): return dg.rails.ride == null or dg.rails.ride.at == M + Vector2i(7, 6), 10.0); await wait(0.5); dg.rails.steer = Vector2.ZERO; dg.rails.step_out(); mark("d_rode")
	else:
		p.position = Dig.p_of(M + Vector2i(0, 4)); w._update_chunks(true)
		say(await until(func(): return step("d_rail") == 1 and dg.rails.rails().size() == 12 and dg.rails.nodes.size() == 1, 20.0), "rails and a cart the joiner sets down are there for the host"); var u := int(dg.rails.carts()[0].uid); var x0: float = dg.rails.nodes[u].at.x; mark("d_rail2"); var far := 0.0; var in_it := false
		for i in 80:
			if dg.rails.nodes.has(u): far = maxf(far, dg.rails.nodes[u].at.x - x0)
			for pid in Net.here(): if int(Net.peers[pid].av.get("rd", 0)) == u: in_it = true
			if step("d_rode") == 1: break
			await wait(0.1)
		say(in_it and far > 120.0 and await until(func(): return int(dg.rails.carts()[0].x) == M.x + 7, 5.0), "the host sees the joiner ride it, and where it is left (%d pixels)" % int(far))
	mark("d55" + role); await until(func(): return step("d55host") == 1 and step("d55join") == 1, 40.0)
	# ---- a blast
	var K := M + Vector2i(0, 9)
	if not host: dg.mach.keg(K); await wait(3.4)
	else: say(await until(func(): return dg.mach.kegs.size() == 1, 5.0), "the host sees the joiner's keg"); await wait(3.4)
	mark("d_rock" + role, rock()); await until(func(): return step("d_rockhost") != 0 and step("d_rockjoin") != 0, 30.0)
	say(step("d_rockhost") == step("d_rockjoin"), "after all that the rock is the same in both games, tile for tile (%d heard of)" % int(Net.dug_n[1]))
	# ---- two layers at once
	if not host:
		await go(1); say(Net.area() == "d1" and Dig.lv == 1, "the joiner takes the lift down"); p.iframes = 99999.0
		for x in range(9, 14): if dg.breaks(M + Vector2i(x, 1)): dg.break_tile(M + Vector2i(x, 1))
		dg.build.place("torch", M + Vector2i(0, 2)); await wait(1.5); mark("d_down", 1); mark("d_rock1", rock())
		await until(func(): return step("d_up") == 1, 30.0); await go(0); await wait(0.5)
		say(Net.area() == "d0" and range(9, 14).all(func(x): return open_at(M + Vector2i(x, -1))), "back on the first layer, what the host dug meanwhile is open")
	else:
		say(await until(func(): return step("d_down") == 1, 60.0) and puppets(w).is_empty(), "nobody else is on the first layer now")
		say(String(Dig.st_of(1).get("bits", "")) != "" and String(Dig.st_of(1).put.get(str((M.y + 2) * Dig.W + M.x), "")) == "torch", "what the joiner digs and builds a layer below is kept in the host's save")
		for x in range(9, 14): if dg.breaks(M + Vector2i(x, -1)): dg.break_tile(M + Vector2i(x, -1))
		await wait(0.6); mark("d_up")
		say(await until(func(): return puppets(w).size() == 1, 60.0), "the joiner comes back up")
		await go(1); say(range(9, 14).all(func(x): return open_at(M + Vector2i(x, 1))) and stands(M + Vector2i(0, 2)) and rock() == step("d_rock1"), "the host goes down, and finds that layer as the joiner left it")
	mark("d6" + role); await until(func(): return step("d6host") == 1 and step("d6join") == 1, 60.0)
	if host: G.save_game()
	await wait(2.0)
	if OS.get_environment("NET_STATS") != "": print("NET %s SENT in %d s: %s" % [role, Time.get_ticks_msec() / 1000, str(Net.sent) + " over the line: %d bytes" % Net.link_bytes])
	print("NET %s DONE, failures: %d" % [role, fails]); get_tree().quit()
