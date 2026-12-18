extends "res://tests/playbot.gd"
## A critic's playthrough of the opening hours. The bot follows the journal the way a new player would,
## using the keyboard and mouse for everything, and keeps a clock on each step.
##   godot --headless --path . -- --critic

var T0 := 0.0
var deaths := 0
var fights := 0
var hp_lost := 0.0

func gt() -> float: return now() - T0
var beat_ms := 0
var doing := ""
func _process(_d: float) -> void:
	if p == null or Time.get_ticks_msec() - beat_ms < 15000: return
	beat_ms = Time.get_ticks_msec()
	var near = nearest_creature(300.0)
	print("BEAT %.1f min  %s  pos %s hp %d dead %s paused %s window %s  nearest %s  fights %d  ticks/s %d" % [gt() / 60.0, doing, Vector2i(p.position), p.hp, p.dead, get_tree().paused, (world.hud.window.get_script().resource_path.get_file() + " cards %d gold %d" % [G.state.cards.size(), G.state.gold]) if world.hud.window != null else "none", ("%s %dpx state %d aggro %s" % [near.sp.id, near.position.distance_to(p.position), near.state, near.aggro]) if near != null else "-", fights, Engine.physics_ticks_per_second])
func mark(what: String) -> void: say("%5.1f min   %s   (gold %d, level %d, journal step %d, deaths %d, health lost %d, fps %d)" % [gt() / 60.0, what, G.state.gold, G.state.player.level, G.state.journal, deaths, hp_lost, Engine.get_frames_per_second()])

func _alive() -> void:
	if p.dead:
		deaths += 1; release_all(); var near = nearest_creature(200.0)
		say("   (died at %.1f min near %s, level %d creature; %d creatures within sight)" % [gt() / 60.0, G.inst_name(near.inst) if near != null else "nothing", int(near.inst.lvl) if near != null else 0, world.creatures.filter(func(c): return is_instance_valid(c) and c.position.distance_to(p.position) < 240.0).size()])
		while p.dead: await pf(10)
		await pf(20)

func _attacker():
	for c in world.creatures:
		if is_instance_valid(c) and not c.spar and c.aggro and c.state in [Creature.S_CHASE, Creature.S_WINDUP, Creature.S_ATTACK] and c.position.distance_to(p.position) < 110.0: return c
	return null

func collect(t := 3.0) -> void:
	## Walk over whatever was dropped nearby, as a player would.
	var t0 := now()
	while now() - t0 < t:
		var best = null; var bd := 90.0
		for n in world.ents.get_children():
			if n is Pickup and n.position.distance_to(p.position) < bd: bd = n.position.distance_to(p.position); best = n
		if best == null: break
		move_keys((best.position - p.position).normalized() if bd > 6.0 else Vector2.ZERO); await pf(3)
	move_keys(Vector2.ZERO)

var by_level := {}     # danger level -> [fights, health lost, seconds, deaths, potions]

func _mark_hits(t: Dictionary, since := 0.35) -> bool:
	## Is the player standing in this red mark, once it has been on the ground long enough for a person to notice?
	if t.is_empty(): return false
	var prog: float = float(t.t) / float(t.dur) if t.has("dur") and float(t.dur) > 0.0 else float(t.t)
	if prog < since: return false
	if t.kind == "circle": return p.position.distance_to(t.pos) < float(t.r) + 8.0 and p.position.distance_to(t.pos) > float(t.get("r0", 0.0)) - 6.0      # a band of ground: inside its inner edge is safe
	if t.kind == "cone": return p.position.distance_to(t.pos) < float(t.r) + 8.0 and abs(t.dir.angle_to(p.position - t.pos)) < float(t.half) + 0.3
	var rel: Vector2 = p.position - t.pos; var along: float = rel.dot(t.dir)
	return along > -6.0 and along < float(t.len) + 6.0 and abs(rel.dot(t.dir.orthogonal())) < float(t.w) + 9.0

func _threat() -> Dictionary:
	for c in world.creatures:
		if not is_instance_valid(c) or c.spar: continue
		if _in_danger(c): return c.tele
		for e in c.extra:
			if _mark_hits(e): return e
	return {}

func brawl(c, limit := 40.0) -> void:
	## A real fight: nothing is cleared away. Whatever else joins in has to be dealt with too.
	var h0: float = p.hp; var t0 := now(); var frame := 0; var pot0: int = G.carried("potion"); var lvl: int = world.level_at(p.position); fights += 1; doing = "fighting"
	while now() - t0 < limit and not p.dead:
		var tgt = c if is_instance_valid(c) and c.state != Creature.S_DEAD else _attacker()
		if tgt == null: break
		var foe = _attacker()
		if foe != null and foe != tgt and foe.position.distance_to(p.position) < tgt.position.distance_to(p.position) - 20.0: tgt = foe
		var bd: float = p.position.distance_to(tgt.position)
		if world.boss != null and is_instance_valid(world.boss):       # keep the tale of a boss fight: how far down it got, and what hit you
			boss_seen = float(world.boss.hp) / float(world.boss.max_hp)
			if p.hp < hp_prev - 0.5: took.append("%d %s" % [int(hp_prev - p.hp), String(world.boss.atk_kind) if world.boss.state != Creature.S_STUN else "add"])
		hp_prev = p.hp
		mouse_world(tgt.position + Vector2(0, -6)); frame += 1
		if p.hp < G.max_hp() * 0.4 and G.carried("potion") > 0 and p.potion_cd <= 0.0: await tap("potion")
		var th := _threat()
		if th.is_empty(): seen_at = -1.0
		elif seen_at < 0.0: seen_at = now(); slip = randf() < fumble
		if not th.is_empty() and (now() - seen_at < react or slip): th = {}             # a person sees a warning a moment after it appears, and now and then misreads one
		if not th.is_empty() and p.dash_charges > 0 and p.state != Player.DASH:
			var away: Vector2
			if th.kind in ["circle", "cone"]: away = (p.position - th.pos).normalized() if p.position.distance_to(th.pos) > 2.0 else Vector2.RIGHT.rotated(randf() * TAU)
			else: away = th.dir.orthogonal() * (1.0 if (p.position - th.pos).dot(th.dir.orthogonal()) >= 0.0 else -1.0)
			if th.kind == "circle" and float(th.get("r0", 0.0)) > 0.0 and p.position.distance_to(th.pos) - float(th.r0) < float(th.r) - p.position.distance_to(th.pos): away = -away      # nearer the inner edge of a wave: step in behind it
			if not world.free_at(p.position + away * 40.0, 6.0): away = -away if th.kind == "line" else away.rotated(1.2)
			move_keys(away); await pf(1); await tap("dash"); continue
		if not th.is_empty(): move_keys((p.position - th.pos).normalized() if th.kind != "line" else th.dir.orthogonal())
		elif bd > 20.0 + tgt.radius: move_keys((tgt.position - p.position).normalized())
		else: move_keys(Vector2.ZERO)
		if bd < 30.0 + tgt.radius and th.is_empty():
			if frame % 6 == 0: btn(MOUSE_BUTTON_LEFT, true)
			if frame % 6 == 2: btn(MOUSE_BUTTON_LEFT, false)
		await pf(1)
	release_all(); await pf(2)
	var lost: float = max(0.0, h0 - p.hp) if not p.dead else h0
	var used: int = max(0, pot0 - G.carried("potion")); hp_lost += lost + used * 0.0
	if not by_level.has(lvl): by_level[lvl] = [0, 0.0, 0.0, 0, 0]
	by_level[lvl][0] += 1; by_level[lvl][1] += lost; by_level[lvl][2] += now() - t0; by_level[lvl][3] += 1 if p.dead else 0; by_level[lvl][4] += used
	await _alive()

func fight_report(label: String) -> void:
	var ks := by_level.keys(); ks.sort()
	for k in ks:
		var v: Array = by_level[k]
		say("   fights at danger %d (%s): %d fights, %.1f s each, %.0f health lost per fight, %d potions drunk, %d deaths" % [k, label, v[0], v[2] / max(1, v[0]), v[1] / max(1, v[0]), v[4], v[3]])
	by_level.clear()

func use_poi(q: Dictionary) -> bool:
	## Walk up to a landmark and press the interact key.
	var pos := Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 12)
	for off in [Vector2(0, 14), Vector2(0, 4), Vector2(-14, 4), Vector2(14, 4), Vector2(0, -12)]:
		await travel(pos + off, 6.0, 900.0); await pf(6)
		if p.dead: return false
		if String(world.hud.prompt.text) != "": await tap("interact"); await pf(20); return true
	return false

func delve(kind: String) -> void:
	## Find the island's dungeon, go in through the camp at its mouth, fight chamber by chamber to the boss, come out.
	var best = null; var bd := 1e9
	for q in world.pois:
		if q.kind == kind and Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 12).distance_to(p.position) < bd: bd = Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 12).distance_to(p.position); best = q
	if best == null: say("   (no %s found)" % kind); return
	var t0 := gt(); var d0 := deaths; var pot0: int = G.carried("potion"); var k0: int = G.state.stats.kills; var g0: int = G.state.gold; var r0: int = G.state.relics.size()
	if not await use_poi(best) or world.zone.is_empty(): say("   (could not get into the %s %.0f tiles away: prompt '%s')" % [kind, bd / 16.0, world.hud.prompt.text]); return
	var t_in := gt(); var zl: int = int(world.zone.level); var boss_line := ""
	var rooms := []
	for q in world.zone.pois:
		if q.kind in ["camp", "room"]: rooms.append(q)
	rooms.sort_custom(func(a, b): return int(a.get("i", 0)) < int(b.get("i", 0)))
	var camps_total := rooms.size(); var camps_done := 0
	for q in rooms:
		if deaths > d0: break
		await travel(Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8), 40.0, 240.0)
		for i in 6:
			var foe = _attacker()
			if foe == null: await pf(20); foe = _attacker()
			if foe == null: break
			await brawl(foe); await collect(1.5)
		if deaths == d0: camps_done += 1
	if deaths == d0:
		for q in world.zone.pois:
			if not (q.kind in ["bossroom", "dboss"]): continue
			await travel(Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8), 90.0, 300.0)
			var w0 := now()
			while world.boss == null and now() - w0 < 8.0 and not p.dead: move_keys((Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8) - p.position).normalized()); await pf(6)
			move_keys(Vector2.ZERO)
			if world.boss == null: boss_line = "the boss never showed"; break
			var bs = world.boss; var bname: String = G.inst_name(bs.inst); var bhp: float = bs.max_hp; var bt := now(); var h0: float = p.hp; var bp: int = G.carried("potion"); var dd := deaths
			await brawl(bs, 300.0)
			boss_line = "%s (level %d, %d health): %s after %.0f s, %d health lost, %d potions drunk" % [bname, int(bs.inst.lvl) if is_instance_valid(bs) else zl, bhp, "KILLED THE PLAYER" if deaths > dd else ("beaten" if not is_instance_valid(bs) or bs.state == Creature.S_DEAD else "still standing with %d%% health" % int(bs.hp / bs.max_hp * 100.0)), now() - bt, max(0.0, h0 - p.hp) if deaths == dd else h0, bp - G.carried("potion")]
			await pf(40); await collect(3.0)
			for r in world.zone.pois:
				if r.kind == "relic": await use_poi(r); await pf(20); await collect(3.0)
	if deaths == d0 and not world.zone.is_empty():
		for q in world.zone.pois:
			if q.kind == "stairs": await use_poi(q)
	say("%s under %s (danger %d), %.0f tiles from where I stood: %.1f min to walk there, %.1f min inside, %d kills, %d potions drunk, %d deaths, gold %+d, relics %d to %d, rooms cleared %d of %d%s" % ["Dungeon" if kind == "mouth" else "Ruin", DB.BIOME[best.biome].name, zl, bd / 16.0, (t_in - t0) / 60.0, (gt() - t_in) / 60.0, G.state.stats.kills - k0, pot0 - G.carried("potion"), deaths - d0, int(G.state.gold) - g0, r0, G.state.relics.size(), camps_done, camps_total, (".  Boss: " + boss_line) if boss_line != "" else ""])

func _free_tile(t: Vector2i) -> Vector2i:
	## The nearest tile a person can stand on.
	for r in 12:
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if max(abs(dx), abs(dy)) == r and world.free_at(Vector2((t.x + dx) * 16 + 8, (t.y + dy) * 16 + 8), 6.0): return t + Vector2i(dx, dy)
	return t

func route(target: Vector2) -> Array:
	## Reads the ground the way a player reads the screen and the map: a path of tile centres round whatever is in the way.
	var a: Vector2i = world.tile_of(p.position); var goal := target
	if p.position.distance_to(target) > 1500.0: goal = p.position + (target - p.position).normalized() * 1500.0      # long trips go in legs
	var z: Vector2i = _free_tile(world.tile_of(goal)); var m := 40
	var reg := Rect2i(min(a.x, z.x) - m, min(a.y, z.y) - m, abs(a.x - z.x) + 2 * m + 1, abs(a.y - z.y) + 2 * m + 1)
	var g := AStarGrid2D.new(); g.region = reg; g.cell_size = Vector2(16, 16); g.offset = Vector2(8, 8); g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; g.update()
	for y in range(reg.position.y, reg.end.y):
		for x in range(reg.position.x, reg.end.x):
			if not world.free_at(Vector2(x * 16 + 8, y * 16 + 8), 6.0): g.set_point_solid(Vector2i(x, y), true)
	g.set_point_solid(a, false)
	var out := []
	for v in g.get_point_path(a, z, true): out.append(Vector2(v))
	return out

func travel(target: Vector2, tol := 10.0, timeout := 240.0) -> bool:
	## Walk there, round whatever is in the way, fighting anything that picks a fight.
	doing = "travel to %s" % Vector2i(target)
	var t0 := now(); var path := []; var at := 0; var last: Vector2 = p.position; var still := 0; var fails := 0; var d_start := deaths
	while p.position.distance_to(target) > tol and now() - t0 < timeout and fails < 4:
		await _alive()
		if deaths > d_start: break                      # died on the way: the errand is over
		var foe = _attacker()
		if foe != null: await brawl(foe); path = []; continue
		if path.is_empty() or at >= path.size():
			path = route(target); at = 1; still = 0
			if path.size() < 2:
				if p.position.distance_to(target) < 40.0: move_keys((target - p.position).normalized()); await pf(6); fails += 1; continue
				fails += 1; move_keys(Vector2.RIGHT.rotated(randf() * TAU)); await pf(30); continue
		var wp: Vector2 = path[at] if at < path.size() - 1 or p.position.distance_to(target) > 60.0 else target
		if p.position.distance_to(wp) < 5.0: at += 1; continue
		move_keys((wp - p.position).normalized()); await pf(2)
		still = still + 1 if p.position.distance_to(last) < 0.6 else 0; last = p.position
		if still > 45: path = []; fails += 1
	move_keys(Vector2.ZERO); await pf(3); return p.position.distance_to(target) <= tol + 8.0

func nearest_creature(r: float, max_tier := 9):
	var best = null; var bd := r
	for c in world.creatures:
		if is_instance_valid(c) and c.state != Creature.S_DEAD and not c.spar and not c.inst.get("boss", false) and int(c.sp.tier) <= max_tier and c.position.distance_to(p.position) < bd: bd = c.position.distance_to(p.position); best = c
	return best

func hunt() -> bool:
	var d_start := deaths
	for tries in 30:
		await _alive()
		if deaths > d_start: return false
		var c = nearest_creature(520.0)
		if c == null: await travel(p.position + Vector2.RIGHT.rotated(randf() * TAU) * 170.0, 14.0, 5.0); continue
		doing = "hunting %s" % c.sp.id
		if c.position.distance_to(p.position) > 60.0: await travel(c.position, 55.0, 14.0)
		if not is_instance_valid(c): continue
		var k0: int = G.state.stats.kills; await brawl(c); await pf(20); await collect()
		if G.state.stats.kills > k0: return true
	return false

func nearest_foe(r: float):
	var best = null; var bd := r
	for c in world.creatures:
		if is_instance_valid(c) and c.is_foe and c.state != Creature.S_DEAD and c.position.distance_to(p.position) < bd: bd = c.position.distance_to(p.position); best = c
	return best

func take_essence(n: int, timeout := 200.0) -> bool:
	## Hunt the island's enemies until n more sealed essence is in the satchel.
	var start: int = ess(); var t0 := now(); var d0 := deaths
	while ess() < start + n and now() - t0 < timeout:
		await _alive()
		if deaths > d0: return false                        # died: that trip is over, and you wake in the shop
		var c = nearest_foe(620.0)
		if c == null: await travel(p.position + Vector2.RIGHT.rotated(randf() * TAU) * 200.0, 14.0, 6.0); continue
		doing = "hunting %s" % c.sp.id
		if c.position.distance_to(p.position) > 70.0: await travel(c.position, 60.0, 15.0)
		if not is_instance_valid(c): continue
		await brawl(c); await pf(30); await collect(1.5)
	return ess() >= start + n

func to_camp(isle: String) -> void:
	## Walk to the gate of the camp at the dungeon's mouth: that is where the island's enemies are.
	for q in world.pois:
		if q.kind == "hold" and String(q.biome) == isle: await travel(Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 9 * 16), 60.0, 200.0); say("   (reached the gate of the %s)" % String(q.name)); return

func ess() -> int: return G.bag().packs.size() + (G.state.get("packs", []) as Array).size()      # sealed essence, carried and in stock together

func put_away() -> bool:
	## In the shop: walk to the STOCK hatch and put away what the bag holds, with the key a player would press.
	if not world.in_shop() or G.bag_loose() <= 0: return true
	var n0: int = G.bag_loose(); doing = "putting things away"
	for off in [Vector2(0, 4), Vector2(-14, 6), Vector2(-22, 10)]:
		await travel(world.stock_spot() + off, 7.0, 40.0); await pf(6)
		if String(world.hud.prompt.text).contains("Put away"): break
	await tap("interact"); await pf(12)
	if G.bag_loose() > 0: say("   (could not put things away at the stock hatch: prompt '%s', %d still carried)" % [world.hud.prompt.text, G.bag_loose()])
	else: say("   (put away %d things at the stock hatch)" % n0)
	return G.bag_loose() == 0

func gather(kind: String, need: int, timeout := 240.0) -> void:
	var t0 := now(); var had: int = G.have(kind)
	while G.have(kind) < need and now() - t0 < timeout:
		await _alive(); var best := -1; var bd := 1e9
		for i in world.prop_at:
			var q: Dictionary = world.prop_at[i]
			if q.alive and DB.props[q.id].get("harvest", "") == kind:
				var d: float = Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8).distance_to(p.position)
				if d < bd: bd = d; best = i
		if best < 0 or bd > 900.0: await travel(p.position + Vector2.RIGHT.rotated(randf() * TAU) * 200.0, 14.0, 6.0); continue
		var q2: Dictionary = world.prop_at[best]; var pos := Vector2(int(q2.tx) * 16 + 8, int(q2.ty) * 16 + 8)
		await travel(pos, 22.0, 20.0); var s0 := now()
		while world.prop_at.has(best) and now() - s0 < 8.0:
			mouse_world(pos + Vector2(0, -4)); await click(); await pf(8)
			if p.position.distance_to(pos) > 26.0: move_keys((pos - p.position).normalized()); await pf(6); move_keys(Vector2.ZERO)
		await pf(15); await collect(2.5)
	if G.have(kind) < need: say("   (gathering %s: wanted %d, have %d after %.1f min)" % [kind, need, G.have(kind), (now() - t0) / 60.0])
	elif G.have(kind) > had: say("   (gathered %d %s in %.1f min)" % [G.have(kind) - had, kind, (now() - t0) / 60.0])

func go_out() -> bool:
	## From the shop floor out into the street.
	if not world.in_shop(): return true
	var e: Vector2i = world.zone.entry; doing = "leaving the shop"
	for off in [Vector2(0, 22), Vector2(-8, 22), Vector2(6, 16)]:
		await travel(Vector2(e.x * 16, e.y * 16) + off, 7.0, 40.0); await pf(6)
		if String(world.hud.prompt.text).contains("street"): break
	await tap("interact"); await pf(20)
	if world.in_shop(): say("   (could not leave the shop: prompt '%s')" % world.hud.prompt.text)
	return not world.in_shop()

func go_in() -> bool:
	## From the street in through the shop's front door.
	if world.in_shop(): return true
	if world.isle_at(p.position) != "city": return false
	doing = "walking to the shop door"
	for off in [Vector2(0, 6), Vector2(-8, 10), Vector2(8, 10)]:
		await travel(world.shop_door() + off, 8.0, 120.0); await pf(6)
		if String(world.hud.prompt.text).contains("Enter"): break
	await tap("interact"); await pf(20)
	if not world.in_shop(): say("   (could not enter the shop: prompt '%s', %.0f px from the door)" % [world.hud.prompt.text, p.position.distance_to(world.shop_door())])
	else: await put_away()
	return world.in_shop()

func trip_out(dest: String) -> bool:
	## The first zone is a walk: out of the shop, up Gate Street, through the North Gate. Anywhere else is a flight to a station already found.
	if not await go_out(): return false
	if dest != String(world.order[0]): return await fly(dest)
	var gate: Vector2i = world.gate_tile(); var t0 := gt()
	await travel(Vector2(gate.x * 16 + 8, (gate.y + 5) * 16), 18.0, 300.0); var ok := await travel(Vector2(gate.x * 16 + 8, (gate.y - 9) * 16), 18.0, 120.0)
	say("   (walked from the shop door out of the North Gate in %.1f min)" % ((gt() - t0) / 60.0)); return ok
func trip_home() -> bool:
	if world.in_shop(): await put_away(); return true
	var here: String = world.isle_at(p.position)
	if here == String(world.order[0]):                              # walk back down the road and in at the gate
		var gate: Vector2i = world.gate_tile(); var t0 := gt()
		await travel(Vector2(gate.x * 16 + 8, (gate.y - 6) * 16), 20.0, 900.0); await travel(Vector2(gate.x * 16 + 8, (gate.y + 6) * 16), 18.0, 120.0)
		say("   (walked back to the North Gate in %.1f min)" % ((gt() - t0) / 60.0))
	elif here != "city" and not await fly("home"): return false
	return await go_in()

func build(title: String) -> bool:
	if not world.in_shop(): return false
	var id := ""
	for k in DB.BUILDINGS:
		if DB.BUILDINGS[k].name == title: id = k
	var back: bool = DB.side_of(id) != "front"; var fr: Rect2i = world.back_rect() if back else world.shop_rect(); var n0: int = G.state.buildings.size()
	var sd: Vector2i = world.staff_door()                         # stand just inside the room the piece belongs in, by its door and out of the way
	var stand := Vector2((sd.x + 1) * 16.0, (fr.end.y - 1) * 16.0) if back else Vector2((fr.position.x + fr.size.x / 2) * 16.0, (fr.end.y - 2) * 16.0)
	if not await travel(stand, 20.0, 90.0): say("   (could not walk to the %s to place %s)" % ["back room" if back else "shop floor", title])
	await tap("build"); await pf(10)
	if not (world.hud.window is BuildWindow): say("   (B did not open the fitting-out menu: window %s, placing '%s', in shop %s)" % [world.hud.window, world.town.placing, world.in_shop()]); return false
	for i in BuildWindow.SHELVES.size():                        # find its shelf, click the shelf's tab, then the picture, then Place
		if BuildWindow.SHELVES[i][1].has(id) and BuildWindow.shelf != i: await press_button(world.hud.window, BuildWindow.SHELVES[i][0] + "|"); await pf(8)
	var tile = null
	for t in _tiles(world.hud.window):
		if t.id == id: tile = t
	if tile == null: say("   (no picture for %s on the shelf)" % title); await tap("pause"); await pf(6); return false
	await click_at(tile.get_global_rect().get_center()); await pf(8)
	var pb = _find_button(world.hud.window, "Place it|")
	if pb == null: say("   (could not afford %s: wood %d, stone %d, fiber %d, gold %d)" % [title, G.count("wood"), G.count("stone"), G.count("fiber"), G.state.gold]); await tap("pause"); await pf(6); return false
	await click_at(pb.get_global_rect().get_center()); await pf(8)
	var kind: String = world.town.placing
	if kind == "": say("   (Place did nothing for %s: button disabled %s, wood %d, stone %d, fiber %d, gold %d)" % [title, pb.disabled, G.count("wood"), G.count("stone"), G.count("fiber"), G.state.gold]); await tap("pause"); await pf(6); return false
	var placed := false
	for ty in range(fr.position.y + (1 if back else 3), fr.end.y):        # sweep the pointer across the floor, back wall first, the way you would look for a gap
		for tx in range(fr.position.x + 1, fr.end.x - 1):
			mouse_world(Vector2(tx * 16 + 8, ty * 16 + 8)); await pf(1)
			if world.town.can_place(kind, world.town._place_tile()) == "":
				await pf(2); var hov = get_viewport().gui_get_hovered_control()
				if hov != null: say("   (the pointer is at %s on the screen, over the %s; a click here goes to that, not to the floor)" % [Vector2i(cur), hov.get_path()]); continue
				await click(); await pf(6)
				if G.state.buildings.size() > n0 or world.town.placing == "": placed = true; break
		if placed: break
	if not placed: say("   (found no free spot for %s)" % title)
	if G.state.buildings.size() <= n0: say("   (placing %s: clicked a free spot %s, still placing '%s', buildings %d to %d, window %s, side %s, room %s)" % [title, placed, world.town.placing, n0, G.state.buildings.size(), world.hud.window, "back" if back else "front", fr])
	if world.town.placing != "": await tap("pause"); await pf(6)
	return G.state.buildings.size() > n0

func stock_and_sell(wait_s := 45.0) -> int:
	## Put every loose card in the Display Case, then mind the shop until customers have bought them.
	if not await open_building("market_stall"): return -1
	if not await press_button(world.hud, "Most valuable"): say("   (no way found to fill the case)")
	await pf(8); await shot("11a_case_stocked"); var stocked: int = G.state.cards.filter(func(c): return c.get("stall", false)).size(); var sold0: int = int(G.state.stats.get("sold", 0))
	await tap("pause"); await pf(8)
	var g0: int = G.state.gold; var t0 := now(); var hc: Vector2 = Vector2(world.town.hall_center()) * 16.0; doing = "minding the shop"
	await travel(hc + Vector2(-40, 40), 16.0, 30.0)
	if not G.state.get("shop_open", false): world.town.flip_sign()
	while now() - t0 < wait_s and G.state.cards.any(func(c): return c.get("stall", false)):
		await pf(10)
		if not world.town.queue.is_empty() and world.town.queue[0].get("ready", false): world.town.serve(world.town.queue[0], int(world.town.queue[0].price), true)      # the owner rings them up
	say("   shop: %d cards put out, %d sold in %.0f s for %d gold" % [stocked, int(G.state.stats.get("sold", 0)) - sold0, now() - t0, int(G.state.gold) - g0])
	return int(G.state.gold) - g0

func _tiles(n: Node) -> Array:
	var out := []
	if n is BuildTile and n.is_visible_in_tree(): out.append(n)
	for c in n.get_children(): out.append_array(_tiles(c))
	return out

func craft(names: Array) -> void:
	await tap("bag"); await pf(10)
	for nm in names:
		for b in _all_buttons(world.hud.window):
			if b.text == "Make" and not b.disabled and b.is_visible_in_tree() and _row_text(b.get_parent()).begins_with(nm): await click_at(b.get_global_rect().get_center()); await pf(4); break
	await tap("pause"); await pf(8)

func open_building(type: String) -> bool:
	var b = null
	for x in G.state.buildings:
		if x.type == type: b = x
	if b == null: return false
	var node: Sprite2D = world.town.nodes[int(b.uid)]
	for off in [Vector2(0, 16), Vector2(-18, 14), Vector2(18, 14), Vector2(0, 26)]:
		await travel(node.position + off, 8.0, 60.0); await pf(6)
		if String(world.hud.prompt.text).contains(DB.BUILDINGS[type].name): break
	await tap("interact"); await pf(10)
	if not (world.hud.window is BuildingWindow): say("   (could not open %s: %.0f px from its door, prompt '%s', paused %s, window %s, placing '%s')" % [type, p.position.distance_to(node.position), world.hud.prompt.text, get_tree().paused, world.hud.window, world.town.placing])
	return world.hud.window is BuildingWindow

func open_all() -> int:
	## At the Card Press: press blanks as needed and tear open everything in the satchel, clicking through each reveal.
	if not await open_building("card_press"): return 0
	var n0: int = G.state.cards.size()
	for round in 40:
		var w = world.hud.window
		if w is PackReveal: await click_at(Vector2(320, 150)); await pf(14); continue
		if not (w is BuildingWindow) or G.state.packs.is_empty(): break
		if G.count("blank_card") < 1:
			if G.count("paper") < 1 or G.count("ink") < 1: say("   (%d essence left sealed: no paper or ink for a blank)" % G.state.packs.size()); break
			await press_button(w, "Press a blank"); await pf(8); continue
		var ob = _find_button(w, "Imbue ")
		if ob == null: ob = _find_button(w, "Imbue|")
		if ob == null: break
		await click_at(ob.get_global_rect().get_center()); await pf(14)
	for i in 30:
		if world.hud.window is PackReveal: await click_at(Vector2(320, 150)); await pf(14)
	if world.hud.window != null: await tap("pause"); await pf(8)
	return G.state.cards.size() - n0

func fly(dest: String) -> bool:
	## Walk to the mooring, open the chart, click the island, pay the fare.
	var here: String = world.isle_at(p.position); var dock: Vector2 = world.dock_pos("home" if here == "city" else here)
	await travel(dock + Vector2(0, 6), 14.0, 240.0); await pf(6); await tap("interact"); await pf(14)
	if not (world.hud.window is BlimpWindow): say("   (could not open the blimp chart: prompt '%s', %.0f px from the mooring)" % [world.hud.prompt.text, p.position.distance_to(dock)]); return false
	var w = world.hud.window; var g0: int = G.state.gold
	w.sel = dest; w.rebuild(); await pf(8)
	if not await press_button(world.hud, "Fly there"): say("   (no Fly there button for %s: gold %d)" % [dest, G.state.gold]); await tap("pause"); return false
	var t0 := now()
	while now() - t0 < 6.0: await pf(10)
	var isle: String = world.isle_at(p.position)
	say("   (flew to %s for %d gold; now standing on %s)" % [dest, g0 - int(G.state.gold), world.isle_title(isle)])
	return isle == ("city" if dest == "home" else dest)

func sell_at(biome: String) -> int:
	var c: Vector2i = world.centers[biome]; var g0: int = G.state.gold
	for off in [Vector2(0, 18), Vector2(-14, 12), Vector2(14, 12)]:
		await travel(Vector2((c.x + 0.5) * 16, (c.y + 1.5) * 16) + off, 9.0, 900.0); await pf(10)
		if String(world.hud.prompt.text).contains("Trade"): break
	await tap("interact"); await pf(12)
	if not (world.hud.window is TradeWindow): say("   (could not open trade: prompt '%s', %.0f px from the trader, window %s)" % [world.hud.prompt.text, p.position.distance_to(Vector2((c.x + 0.5) * 16, (c.y + 1.5) * 16)), world.hud.window]); return -1
	while true:
		var got := false
		for th in _thumbs(world.hud.window):
			if th.kind == "card" and not th.disabled:
				var n0: int = G.state.gold; doing = "selling"
				await click_at(th.get_global_rect().get_center()); await pf(6); got = await press_button(world.hud, "Sell for"); await pf(6)
				if int(G.state.gold) <= n0:
					var names := []
					for b in _all_buttons(world.hud): if b.is_visible_in_tree(): names.append(b.text)
					var sb = _find_button(world.hud, "Sell for"); var hov = get_viewport().gui_get_hovered_control()
					say("   (the Sell button did not sell: button rect %s, window rect %s, pointer %s, under pointer %s '%s', card %s)" % [sb.get_global_rect() if sb != null else "none", world.hud.window.get_global_rect(), cur, hov, hov.text if hov is Button else "", G.inst_name(G.state.cards[0]) if not G.state.cards.is_empty() else "-"]); got = false
				break
		if not got or G.state.cards.is_empty(): break
	await tap("pause"); await pf(8); return int(G.state.gold) - g0

func _run_v14() -> void:
	await get_tree().process_frame; await get_tree().process_frame
	sc = 1.0; await pf(30)
	await press_button(main, "New Game"); await pf(20); await press_button(main, "Next: your character")
	while main.world == null or main.world.player == null: await pf(1)
	world = main.world; p = world.player; await pf(40); var S := 4
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--speed="): S = int(a.split("=")[1])
	if S > 1: OS.low_processor_usage_mode_sleep_usec = 50; Engine.max_fps = 0; Engine.max_physics_steps_per_frame = 1; Engine.physics_ticks_per_second = 60 * S; Engine.time_scale = float(S)
	await pf(4); T0 = now()      # four times faster, with every tick still one sixtieth of a game second
	var home: String = G.state.start_biome
	if "--sellshot" in OS.get_cmdline_user_args():
		for b in world.centers:
			var sp0 := ""
			for id in DB.species: if DB.species[id].biome == b and int(DB.species[id].tier) == 1 and sp0 == "": sp0 = id
			G.state.cards.clear(); G.state.items["blank_card"] = 1; var es := G.make_inst(sp0, 1, 1.0); es.v = 0; G.press_card(es, false)
			world.hud.open(TradeWindow.new(world.hud, b, 0.0)); await pf(10)
			var w = world.hud.window; w.sel = int(G.state.cards[0].uid); w.rebuild(); await pf(10)
			var sb = _find_button(world.hud, "Sell for")
			print("SELL %s window %s  sell button %s" % [b, w.get_global_rect(), sb.get_global_rect() if sb != null else "none"])
			if b == home: await shot("sell_window")
			world.hud.close_window(false); await pf(6)
		get_tree().quit(); return
	if "--clock" in OS.get_cmdline_user_args():
		for i in 4:
			var f0 := Engine.get_physics_frames(); var m0 := Time.get_ticks_msec(); var x0: float = p.position.x; key("move_right", true)
			while Time.get_ticks_msec() - m0 < 1000: await pf(1)
			print("CLOCK ticks per real second ", Engine.get_physics_frames() - f0, " game px/s ", (p.position.x - x0) / ((Engine.get_physics_frames() - f0) / float(Engine.physics_ticks_per_second)) / Engine.time_scale, " state ", p.state, "  walked px ", p.position.x - x0, "  fps ", Engine.get_frames_per_second(), " paused ", get_tree().paused)
		get_tree().quit(); return
	mark("new game begins in the shop; the free blimp run goes to %s" % DB.BIOME[home].name)
	mark("out of the door and landed on the island" if await trip_out(home) else "FAILED to reach the island")
	mark("first essence taken from an enemy (%d carried)" % ess() if await take_essence(1) else "FAILED to take any essence")
	await gather("wood", 75, 240.0); await gather("fiber", 16, 120.0)
	mark("back in the shop" if await trip_home() else "FAILED to get back to the shop")
	mark("Card Press set up" if await build("Card Press") else "FAILED to place the Card Press")
	await craft(["Paper", "Ink"])
	var opened := await open_all(); mark("first essence opened: %d card" % opened if opened > 0 else "FAILED to open essence")
	var got := await stock_and_sell(60.0); mark("first sale over the counter: %d gold with the journal's reward" % got)
	mark("second trip out" if await trip_out(home) else "FAILED the second trip out")
	await take_essence(5, 260.0); mark("%d sealed essence carried" % ess())
	await gather("wood", 110, 420.0); await gather("stone", 60, 300.0); await gather("fiber", 22, 150.0); await gather("berries", 6, 120.0)
	mark("back in the shop" if await trip_home() else "FAILED to get back to the shop")
	var ok1 := await build("Staff Lockers"); var ok2 := await build("Crate Bench"); mark("Staff Lockers and Crate Bench placed" if ok1 and ok2 else "FAILED lockers/crate bench (%s, %s)" % [ok1, ok2])
	await craft(["Paper", "Paper", "Paper", "Paper", "Paper", "Ink", "Ink", "Ink", "Ink", "Ink"])
	opened = await open_all(); mark("opened %d more" % opened)
	got = await stock_and_sell(75.0); mark("sold over the counter: %d gold" % got)
	if await open_building("town_hall"): await press_button(world.hud, "Expand|"); await pf(8); await press_button(world.hud, "Expand the shop"); await pf(6); await tap("pause"); await pf(6)
	mark("shop level %d (%s)" % [G.state.hall_level, G.tier_name()])
	say("opening: %d fights, %.0f health lost in all, %d deaths, %d kills, %d essence taken" % [fights, hp_lost, deaths, G.state.stats.kills, int(G.state.stats.get("essence", 0))])
	# ---- ten minutes of the core loop: fly out, hunt the hunters, fly home, open, sell
	var t1 := gt(); var g1: int = G.state.gold; var c1: int = G.state.stats.pressed; var m1: int = int(G.state.stats.get("essence", 0)); var trips := 0
	while gt() - t1 < 600.0:
		if not await trip_out(home): break
		trips += 1
		await take_essence(5, 150.0)
		if world.in_shop(): continue                               # died out there and woke up at home
		await gather("fiber", 20, 120.0); await gather("berries", 8, 90.0)
		if not await trip_home(): break
		await craft(["Paper", "Paper", "Paper", "Paper", "Paper", "Paper", "Ink", "Ink", "Ink", "Ink", "Ink", "Ink"])
		await open_all(); await stock_and_sell(60.0)
		if int(G.state.hall_level) < 2 and await open_building("town_hall"): await press_button(world.hud, "Expand|"); await pf(8); await press_button(world.hud, "Expand the shop"); await pf(6); await tap("pause"); await pf(6)
	var mins := (gt() - t1) / 60.0
	say("core loop for %.1f min, %d trips: %.1f essence taken a minute, %.1f cards opened a minute, %.0f gold a minute, level %d, shop level %d, deaths so far %d, essence still sealed %d, cards unsold %d" % [mins, trips, (int(G.state.stats.get("essence", 0)) - m1) / mins, (G.state.stats.pressed - c1) / mins, (int(G.state.gold) - g1) / mins, G.state.player.level, G.state.hall_level, deaths, G.state.packs.size(), G.state.cards.size()])
	fight_report("the home-run island"); mark("core loop measured")
	say("totals: %d kills, %d essence taken, %d cards opened, %d sold, %d deaths, player level %d, shop level %d, day %d, gold %d" % [G.state.stats.kills, int(G.state.stats.get("essence", 0)), G.state.stats.pressed, G.state.stats.sold, deaths, G.state.player.level, G.state.hall_level, G.state.day, G.state.gold])
	mark("end of session")
	var f := FileAccess.open("/tmp/play/critic.txt", FileAccess.WRITE); f.store_string("\n".join(lines)); f.close()
	print("PLAY done"); get_tree().quit()


# ====================================================================== the 0.16 playthrough
# The production line is worked by hand at its benches, with the mouse, the way a player would: the bot watches what is on the screen
# (the meters, the marks, the line to cut along) and answers a little late and a little off, as a hand does.
const BO := Vector2(40, 64)                     # where the bench's own field starts on the screen
var clock := {}; var phase_now := ""; var phase_t := 0.0
var bench_log := []
func phase(name: String) -> void:
	if phase_now != "": clock[phase_now] = float(clock.get(phase_now, 0.0)) + now() - phase_t
	phase_now = name; phase_t = now(); doing = name
func bf() -> float:
	await get_tree().process_frame; return minf(get_process_delta_time(), 0.05)
func bm(v: Vector2, wob := 1.5) -> void: mouse(v + BO + Vector2(randf_range(-wob, wob), randf_range(-wob, wob)))
func hold(sec: float) -> void:
	var t := 0.0
	while t < sec: t += await bf()

func _sheet(g) -> void:
	bm(Vector2(170, 184)); var t := 0.0
	while g.thick < g.want - 0.01 and t < 30.0: t += await bf()
	await hold(0.12 * clumsy)                                             # a hand is a little late
	var lifted_at: float = g.thick
	for i in 8: bm(Vector2(170, 184 - (184 - 60) * (i + 1) / 8.0)); await bf()
	t = 0.0
	while g.phase == 0 and t < 6.0: t += await bf()
	t = 0.0; var k := 0.0
	while g.phase == 1 and t < 20.0:
		var d := await bf(); t += d; k += d
		bm(Vector2(170 + (14 if int(k / (0.1 * clumsy)) % 2 == 0 else -14) * clumsy, 60))
	if "--benchonly" in OS.get_cmdline_user_args(): say("      sheet: lifted at %.2f (wanted %.2f, band %.2f), mean at the end %.2f" % [lifted_at, g.want, g.band, g._mean()])
func _stir(g) -> void:
	for i in g.bits.size():
		bm(g.bits[i].home); await bf(); btn(MOUSE_BUTTON_LEFT, true); await bf()
		for st in 6: bm(g.bits[i].home.lerp(g.POT + Vector2(10 * i - 15, 8), (st + 1) / 6.0)); await bf()
		btn(MOUSE_BUTTON_LEFT, false); await bf()
	bm(g.POT + Vector2(30, 0)); await bf(); btn(MOUSE_BUTTON_LEFT, true); var ang := 0.0; var t := 0.0
	while t < 60.0:
		var d := await bf(); t += d
		var aim: Vector2 = g.POT + Vector2.RIGHT.rotated(ang) * 40.0
		if g.crushed() < 1.0:
			for bt in g.bits:
				if int(bt.hp) > 0: aim = bt.p; break
		else: ang += (2.8 + 0.8 * clumsy) * d                              # a careful hand stirs slowly; a hurried one slops it
		bm(aim, 1.0 * clumsy)
		if g.crushed() >= 1.0 and g.shade >= g.want - 0.01: break
	await hold(0.1 * clumsy); btn(MOUSE_BUTTON_LEFT, false); await bf()
	bm(g._button().get_center()); await bf(); btn(MOUSE_BUTTON_LEFT, true); await bf(); btn(MOUSE_BUTTON_LEFT, false); await bf()
func _press_bench(g) -> void:
	for wi in g.inks.size():                                                 # each plate in turn: load the roller from the slab, roll the plate in two strokes that run off both ends
		bm(g.SLAB.get_center()); await hold(0.08)
		for band_y in [23.0, 61.0]:
			bm(g.PLATE.position + Vector2(-20, band_y)); await hold(0.04)
			for cx in 13: bm(g.PLATE.position + Vector2(-12 + cx * 14, band_y + randf_range(-1.5, 1.5) * clumsy)); await hold(0.03)
			bm(g.PLATE.position + Vector2(-24, 130)); await hold(0.04)
		await hold(0.9)
	bm(g.STACK.get_center()); await bf(); btn(MOUSE_BUTTON_LEFT, true); await bf()
	for st in 10: bm(g.STACK.get_center().lerp(g.PLATE.get_center() + Vector2(1.5, -1.0) * clumsy, (st + 1) / 10.0), 0.5 * clumsy); await bf()
	await hold(1.2); btn(MOUSE_BUTTON_LEFT, false); await hold(0.2)
	for pull_i in g.inks.size():                                             # one pull for each plate
		if g.ending >= 0.0: break
		bm(Vector2(g.LEVER_X, g._knob_y()), 0.5); await bf(); btn(MOUSE_BUTTON_LEFT, true); var t := 0.0; var my: float = g._knob_y(); var seen := 0.0; var lag := 0.0
		while t < 14.0 and g.ending < 0.0 and g.pulls_done <= pull_i:        # watch the knob, and keep easing the hand down to hold it in the green; a hand reads it about eight times a second
			var d := await bf(); t += d; lag += d
			if lag >= 0.12 * clumsy: lag = 0.0; seen = (my - g.REST) - g.pull * (g.FULL - g.REST)      # how far the screw has pushed back, as the eye sees it
			my = move_toward(my, g.REST + 0.74 * (g.FULL - g.REST) + seen + 2.0, 260.0 * d)
			mouse(Vector2(g.LEVER_X, my + randf_range(-1.5, 1.5) * clumsy) + BO)
		btn(MOUSE_BUTTON_LEFT, false); await hold(0.9)
func _cut(g) -> void:
	for k in g.paths.size():
		var pts: PackedVector2Array = g.paths[k]; bm(pts[0], 0.5); await hold(0.1); btn(MOUSE_BUTTON_LEFT, true); await bf()
		for j in range(1, pts.size(), 2 if clumsy > 1.0 else 1): bm(pts[j], 1.2 * clumsy); await bf()
		btn(MOUSE_BUTTON_LEFT, false); await hold(0.25)
# ---- the same benches with better tools fitted: different machines, played their own way
func _sheet_rig(g) -> void:
	bm(g.knob()); await bf(); btn(MOUSE_BUTTON_LEFT, true); await bf(); var t := 0.0
	while t < 8.0 and g.thick < g.want - 0.06: bm(Vector2(g.knob().x, g.PIV.y + 60.0)); t += await bf()
	btn(MOUSE_BUTTON_LEFT, false); await hold(2.6)
func _stir_mill(g) -> void:
	bm(g.handle(), 0.5); await bf(); btn(MOUSE_BUTTON_LEFT, true); await bf(); var a: float = g.ang; var t := 0.0
	while t < 20.0 and g.shade < g.want - 0.01: a += 0.14; bm(g.HUB + Vector2.RIGHT.rotated(a) * 34.0); t += await bf()
	btn(MOUSE_BUTTON_LEFT, false); await bf(); bm(g.TAP + Vector2(0, -8), 0.5); await bf(); btn(MOUSE_BUTTON_LEFT, true); await bf(); btn(MOUSE_BUTTON_LEFT, false); await hold(1.2)
func _press_auto(g) -> void:
	bm(g.STACK.get_center()); await bf(); btn(MOUSE_BUTTON_LEFT, true); await bf()
	for st in 10: bm(g.STACK.get_center().lerp(g.BOARD.get_center(), (st + 1) / 10.0)); await bf()
	await hold(0.3); btn(MOUSE_BUTTON_LEFT, false); await hold(0.4)
	bm(Vector2(g.LEVER_X, g.REST), 0.5); await bf(); btn(MOUSE_BUTTON_LEFT, true); var y: float = g.REST; var t := 0.0
	while t < 6.0 and g.ending < 0.0:
		var d := await bf(); t += d; y = minf(g.FULL + 4.0, y + 118.0 * d); bm(Vector2(g.LEVER_X, y), 0.5)
	btn(MOUSE_BUTTON_LEFT, false); await hold(1.3)
func _cut_shear(g) -> void:
	for c in g.pieces - 1:
		var sc: Vector2 = g.sheet_rect().get_center(); bm(sc); await bf(); btn(MOUSE_BUTTON_LEFT, true); await bf()
		for st in 12: bm(sc + Vector2(220.0 * (st + 1) / 12.0, 0)); await bf()
		btn(MOUSE_BUTTON_LEFT, false); await bf(); bm(g.handle(), 0.5); await bf(); btn(MOUSE_BUTTON_LEFT, true); await bf()
		for st in 16: bm(g.PIV + Vector2.RIGHT.rotated(lerpf(g.UP, 0.0, minf(1.0, (st + 1) / 12.0))) * g.LEN, 0.5); await bf()
		btn(MOUSE_BUTTON_LEFT, false); await hold(0.6)
	await hold(1.0)
func _pour_pump(g) -> void:
	for ing in g.need.size():
		for s in int(g.need[ing]):
			bm(g.knob(), 0.5); await bf(); btn(MOUSE_BUTTON_LEFT, true); await bf()
			for st in 10: bm(Vector2(g.knob().x, g.PIV.y + 80.0)); await bf()
			btn(MOUSE_BUTTON_LEFT, false); await hold(0.6)
		await hold(1.6)
func _crimp_belt(g) -> void:
	for s in 2:
		var t := 0.0
		while t < 14.0 and absf(g.seam_x(s) - g.JX) > 1.5 * clumsy: t += await bf()
		bm(Vector2(100, 100)); btn(MOUSE_BUTTON_LEFT, true); await bf(); btn(MOUSE_BUTTON_LEFT, false); await bf()
	await hold(1.5)

func play_bench() -> int:
	## Plays whichever bench is open through to its result. Returns the grade (0 rough, 1 good, 2 fine), or -1.
	var ww = world.hud.window
	if not (ww is WorkWindow): return -1
	var g = ww.game; var t0 := now(); var m0 := Time.get_ticks_msec()
	if g is WorkSheetRig: await _sheet_rig(g)
	elif g is WorkStirMill: await _stir_mill(g)
	elif g is WorkPressAuto: await _press_auto(g)
	elif g is WorkCutShear: await _cut_shear(g)
	elif g is WorkPourPump: await _pour_pump(g)
	elif g is WorkCrimpBelt: await _crimp_belt(g)
	elif g is WorkSheet: await _sheet(g)
	elif g is WorkStir: await _stir(g)
	elif g is WorkPress: await _press_bench(g)
	elif g is WorkCut: await _cut(g)
	var w0 := Time.get_ticks_msec()
	while ww.grade < 0 and Time.get_ticks_msec() - w0 < 6000: await bf()
	release_all()
	var sc_txt := PackedStringArray()
	for s2 in g.scores: sc_txt.append("%s %d%%" % [String(s2[0]), int(round(float(s2[1]) * 100.0))])
	var line := "%s: %s (%s); made %s; %.0f game s" % [String(ww.job.title), String(WorkWindow.GRADES[ww.grade][0]) if ww.grade >= 0 else "NOT FINISHED", ", ".join(sc_txt), String(ww.made), now() - t0]
	bench_log.append(line); say("   bench  " + line); return ww.grade
func leave_bench() -> void:
	if world.hud.window is WorkWindow:
		if not (await press_button(world.hud, "Stop here") or await press_button(world.hud, "Done") or await press_button(world.hud, "Leave")): await tap("pause")
		await pf(8)
		if world.hud.window is WorkWindow: await tap("pause"); await pf(8)
func work_key(type: String) -> bool:
	var b = null
	for x in G.state.buildings:
		if x.type == type: b = x
	if b == null: return false
	var node: Sprite2D = world.town.nodes[int(b.uid)]
	for off in [Vector2(0, 16), Vector2(-18, 14), Vector2(18, 14), Vector2(0, 26)]:
		await travel(node.position + off, 8.0, 60.0); await pf(6)
		if String(world.hud.prompt.text).contains("by hand"): break
	await tap("work"); await pf(14)
	if not (world.hud.window is WorkWindow): say("   (the work key did nothing at %s: prompt '%s')" % [type, world.hud.prompt.text])
	return world.hud.window is WorkWindow
func work(type: String, times := 1) -> Array:
	## Works a station by hand `times` times running. Returns the grades.
	var out := []
	if not await work_key(type): return out
	for i in times:
		out.append(await play_bench())
		if i < times - 1:
			await get_tree().create_timer(WorkWindow.NEXT_WAIT + 0.6).timeout                # the next piece sets itself up
			if not (world.hud.window is WorkWindow) or world.hud.window.grade >= 0: break
			await pf(10)
	await leave_bench(); return out
func grind_all() -> int:
	## At the Ink Mill's own window: grind every ink there is pigment for, once each.
	var n := 0
	for i in 6:
		if not await open_building("ink_vat"): break
		var bs := []; _btns_with(world.hud, "Grind", bs)
		if i >= bs.size(): await tap("pause"); await pf(6); break
		await scroll_to(bs[i])
		await click_at(bs[i].get_global_rect().get_center()); await pf(12)
		if world.hud.window is WorkWindow: await play_bench(); await leave_bench(); n += 1
		else: await tap("pause"); await pf(6)
	return n
func scroll_to(c: Control) -> void:
	## Turns the mouse wheel over a list until the thing wanted is in view, as a player would.
	var sc0: Node = c.get_parent()
	while sc0 != null and not (sc0 is ScrollContainer): sc0 = sc0.get_parent()
	if sc0 == null: return
	var view: Rect2 = (sc0 as ScrollContainer).get_global_rect()
	for i in 30:
		var r := c.get_global_rect()
		if r.position.y >= view.position.y and r.end.y <= view.end.y: return
		if i == 0: scrolled += 1
		mouse(view.get_center()); await pf(1); btn(MOUSE_BUTTON_WHEEL_DOWN if r.end.y > view.end.y else MOUSE_BUTTON_WHEEL_UP, true); await pf(1); btn(MOUSE_BUTTON_WHEEL_DOWN if r.end.y > view.end.y else MOUSE_BUTTON_WHEEL_UP, false); await pf(2)
var boss_seen := 1.0
var hp_prev := 0.0
var took := []
var react := 0.0                 # seconds between a warning appearing and the bot answering it
var fumble := 0.0                # the share of warnings it misreads altogether
var seen_at := -1.0
var slip := false
var scrolled := 0
var leg_boss_hp := -1.0
var clumsy := 1.0                # 1 a steady hand; 3 a hurried one; 5 a careless one
func bench_trial() -> void:
	## Each bench five times over with a steady, a hurried and a careless hand: how forgiving are they?
	var fake := {"uid": -5, "type": "paper_mill", "fit": [], "lvl": 1}
	var demo := []
	for dsp in ["ember_drake", "meadow_hopper", "sea_serpent"]: demo.append({"sp": dsp, "v": 0})
	var jobs := [["sheet", {}], ["stir", {}], ["press", {"cards": demo}], ["cut", {"stuff": "cards", "cards": demo}]]
	for cl in [1.0, 3.0, 5.0]:
		clumsy = cl
		for j in jobs:
			var tally := [0, 0, 0, 0]
			for k in 5:
				world.hud.open(WorkWindow.new(world.hud, fake, {"title": String(j[0]), "game": j[0], "uses": {}, "makes": {}, "opts": j[1], "can": func() -> bool: return true, "make": func(_g: int) -> String: return "it"})); await pf(12)
				var m0 := bench_log.size(); var gr := await play_bench(); bench_log.resize(m0); tally[gr + 1] += 1
				world.hud.close_window(false); await pf(6)
			say("   bench trial, %s hand, %s: fine %d, good %d, rough %d, not finished %d" % [{1.0: "steady", 3.0: "hurried", 5.0: "careless"}[cl], String(j[0]), tally[3], tally[2], tally[1], tally[0]])
	clumsy = 1.0
func _btns_with(nd: Node, text: String, out: Array) -> void:
	if nd is Button and nd.is_visible_in_tree() and not nd.disabled and String(nd.text).begins_with(text): out.append(nd)
	for c in nd.get_children(): _btns_with(c, text, out)
func imbue_all() -> int:
	var n := 0
	for i in 12:
		if G.state.packs.is_empty() or G.count("paper") <= 0: break
		if not await open_building("card_press"): break
		var ok := await press_button(world.hud, "Imbue"); await pf(30)
		if world.hud.window is PackReveal or not (world.hud.window is BuildingWindow):
			for k in 40:
				if world.hud.window == null: break
				if await press_button(world.hud, "To the press"): await pf(10); break
				await click_at(Vector2(320, 200)); await pf(12)
		if world.hud.window != null: await tap("pause"); await pf(8)
		if not ok: break
		n += 1
	return n
func make_cards() -> void:
	## The whole line, by hand: paper if short, ink if short, imbue, print, cut.
	phase("making: paper")
	var need_paper: int = maxi(0, G.state.packs.size() - G.count("paper"))
	if need_paper > 0 and G.count("fiber") >= 3: await work("paper_mill", mini(4, need_paper))
	phase("making: ink"); await grind_all()
	phase("making: imbue"); var im := await imbue_all()
	phase("making: print")
	for i in 8:
		if G.line_at(0).is_empty(): break
		if not await work_key("card_press"): break
		await play_bench(); await leave_bench()
	phase("making: cut")
	for i in 8:
		if G.line_at(1).is_empty(): break
		if not await work_key("card_cutter"): break
		await play_bench(); await leave_bench()
	phase("")
func state_line() -> String:
	var its := PackedStringArray()
	for k in ["fiber", "paper", "ink_c", "ink_m", "ink_y", "ink_k", "woad", "madder", "marigold", "soot"]: its.append("%s %d" % [k, G.count(k)])
	return "gold %d, cards %d, essence %d, proofs %d, printed %d | %s" % [G.state.gold, G.state.cards.size(), G.state.packs.size(), G.line_at(0).size(), G.line_at(1).size(), ", ".join(its)]

func _run() -> void:
	await get_tree().process_frame; await get_tree().process_frame
	sc = 1.0; await pf(30); await shot("01_title")
	await press_button(main, "New Game"); await pf(20); await shot("02_new_game")
	await press_button(main, "Next: your character"); await pf(20); await shot("03_your_mark")
	await press_button(main, "Next: shop logo"); await pf(20)
	await press_button(main, "Open the shop"); await pf(10)
	while main.world == null or main.world.player == null: await pf(1)
	world = main.world; p = world.player; await pf(40); var S := 4
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--speed="): S = int(a.split("=")[1])
	if S > 1: OS.low_processor_usage_mode_sleep_usec = 50; Engine.max_fps = 0; Engine.max_physics_steps_per_frame = 1; Engine.physics_ticks_per_second = 60 * S; Engine.time_scale = float(S)
	await pf(4); T0 = now(); var home: String = G.state.start_biome
	G.toast.connect(func(t, _i = null): say("      says: " + String(t)))
	await shot("04_first_look")
	for a2 in OS.get_cmdline_user_args():
		if a2.begins_with("--react="): react = float(a2.split("=")[1])
		if a2.begins_with("--fumble="): fumble = float(a2.split("=")[1])
		if a2.begins_with("--level="):                                 # start the boss run as a tamer of this level, to see how the fight changes
			G.state.player.level = int(a2.split("=")[1]); G.state.items["potion"] = 3; p.hp = G.max_hp()
	if "--benchonly" in OS.get_cmdline_user_args(): await bench_trial(); get_tree().quit(); return
	if "--boss" in OS.get_cmdline_user_args(): await _boss_run(home); return
	mark("new game: standing in the shop. The journal says: '%s'. %s" % [String(DB.JOURNAL[int(G.state.journal)][1]), state_line()])
	# ---- the first trip
	phase("travel"); var out_ok := await trip_out(home); mark("landed on %s" % DB.BIOME[home].name if out_ok else "FAILED to reach the island"); await shot("05_island")
	phase("travel"); await to_camp(home)
	phase("fighting"); var e_ok := await take_essence(2, 240.0); mark("first essence carried: %d" % ess() if e_ok else "FAILED to take essence (%d)" % G.state.packs.size()); await shot("06_after_fight")
	phase("gathering"); await gather("fiber", 18, 150.0)
	phase("travel"); mark("back in the shop" if await trip_home() else "FAILED to get home"); say("   " + state_line())
	# ---- the first card, every step by hand
	phase("making: paper"); var pg := await work("paper_mill", 2); mark("paper pulled by hand, grades %s" % str(pg)); await shot("07_paper_done")
	phase("making: ink"); var ng := await grind_all(); mark("ink ground: %d batches" % ng); say("   " + state_line())
	phase("making: imbue"); var im := await imbue_all(); mark("imbued %d sheets" % im)
	phase("making: print")
	if await work_key("card_press"): await shot("08_press_bench"); await play_bench(); await shot("09_press_result"); await leave_bench()
	mark("printed: %d waiting for the knife" % G.line_at(1).size()); say("   " + state_line())
	phase("making: cut")
	if await work_key("card_cutter"): await play_bench(); await shot("10_cut_result"); await leave_bench()
	mark("FIRST CARD: %d in the binder" % G.state.cards.size() if G.state.cards.size() > 0 else "NO CARD after the whole line")
	for c in G.state.cards: say("   card: %s, %s work, worth %d" % [G.inst_name(c), String(DB.QUALITY[clampi(int(c.get("q", 3)), 1, 5)]), G.card_value(c)])
	phase("selling"); var got := await stock_and_sell(120.0); mark("first sale: %d gold in" % got); await shot("11_shop_open")
	# ---- three rounds of the loop
	for round_i in 4:
		var g0: int = G.state.gold; var t0 := gt(); var made0: int = int(G.state.stats.get("made", 0))
		phase("travel"); if not await trip_out(home): break
		phase("fighting"); await take_essence(4, 200.0)
		if world.in_shop(): mark("died on round %d and woke in the shop" % (round_i + 1)); continue
		phase("gathering"); await gather("fiber", 18, 120.0)
		for pig in ["woad", "berries", "marigold", "soot"]:
			if G.count(pig) < 3: await gather(pig, 5, 90.0)
		phase("travel"); if not await trip_home(): break
		await make_cards()
		phase("selling"); await stock_and_sell(180.0); phase("")
		mark("round %d: %.1f min, %d cards made, %+d gold. %s" % [round_i + 1, (gt() - t0) / 60.0, int(G.state.stats.get("made", 0)) - made0, int(G.state.gold) - g0, state_line()])
	fight_report("home island")
	# ---- what the next steps cost
	var costs := PackedStringArray()
	for b in G.state.buildings:
		if DB.MODELS.has(b.type): costs.append("%s -> %s: %s%s" % [G.model_name(b), G.next_model(b), G.cost_words(G.model_cost(b)), ("  [" + G.model_why(b) + "]") if G.model_why(b) != "" else ""])
	say("   next models: " + "; ".join(costs))
	say("   to expand the shop: %s. To hire the first hand: %d gold. A customer comes every %.0f s. Tickets in the binder: %s" % [G.cost_words(DB.HALL_UPGRADES[int(G.state.hall_level) + 1].cost), G.hire_cost(), G.customer_gap(), str(G.state.cards.map(func(c): return G.ticket(c)))])
	# ---- the island's road: the leader, then the boss
	phase("travel")
	if await trip_out(home):
		for leg in 2:
			var goal: Dictionary = world.route_goal(home)
			if goal.is_empty(): break
			phase("road"); mark("the road says: %s" % String(goal.text)); var d0 := deaths
			await travel(Vector2(goal.t) * 16.0 + Vector2(8, 28), 170.0, 240.0); await pf(10); await shot("12_road_%d" % leg)
			if deaths > d0 or world.in_shop(): mark("killed on the way there"); break
			var t1 := now(); var hp1: float = p.hp; var pot1: int = G.carried("potion")
			while now() - t1 < 240.0 and deaths == d0 and not world.in_shop() and world.route_goal(home).get("text", "") == goal.text:
				var c = world.boss if world.boss != null and is_instance_valid(world.boss) and world.boss.state != Creature.S_DEAD else nearest_foe(260.0)
				if c == null: await travel(Vector2(goal.t) * 16.0 + Vector2(8, 28), 24.0, 10.0); await pf(30); continue
				if c == world.boss and leg_boss_hp < 0.0: leg_boss_hp = float(c.hp); await shot("12b_boss")
				await brawl(c, 90.0); await collect(1.0)
			var done: bool = world.route_goal(home).get("text", "") != goal.text
			mark("%s: %s after %.0f s; %d deaths, %d potions drunk%s" % [String(goal.text), "DONE" if done else "NOT done", now() - t1, deaths - d0, pot1 - G.carried("potion"), ("; the boss had %d health and was left on %d" % [int(leg_boss_hp), int(world.boss.hp) if world.boss != null and is_instance_valid(world.boss) else 0]) if leg_boss_hp >= 0.0 else ""])
			if deaths > d0 or world.in_shop(): break
		fight_report("the road")
		phase("travel"); await trip_home()
	# ---- another island
	var isles: Array = world.centers.keys().filter(func(k): return k != home and DB.BIOME.has(k)); isles.sort_custom(func(a, b): return int(G.biome_level.get(a, 1)) < int(G.biome_level.get(b, 1)))
	if not isles.is_empty():
		var dest: String = isles[0]; phase("travel")
		if await trip_out(dest):
			mark("landed on %s (danger %d)" % [DB.BIOME[dest].name, int(G.biome_level.get(dest, 1))]); await shot("13_second_island")
			phase("fighting"); await take_essence(2, 180.0); fight_report(String(DB.BIOME[dest].name))
			phase("travel"); await trip_home()
	phase("")
	if world.in_shop() or await trip_home(): await bench_trial()
	say("------ where the time went (game minutes)")
	for k in clock: say("   %-18s %5.1f" % [k, float(clock[k]) / 60.0])
	say("------ totals: %.1f game minutes, %d fights, %d deaths, %d kills, %d cards made, %d sold, gold %d, level %d, journal step %d ('%s')" % [gt() / 60.0, fights, deaths, G.state.stats.kills, int(G.state.stats.get("made", 0)), int(G.state.stats.get("sold", 0)), G.state.gold, G.state.player.level, G.state.journal, String(DB.JOURNAL[mini(int(G.state.journal), DB.JOURNAL.size() - 1)][1])])
	say("------ stats: %s" % str(G.state.stats)); say("------ lists the bot had to scroll to reach a button: %d" % scrolled)
	var f := FileAccess.open("/tmp/play/critic16.txt", FileAccess.WRITE); f.store_string("\n".join(lines)); f.close()
	get_tree().quit()


func _back_on_feet() -> void:
	## After a collapse: wait until you are standing in the shop again.
	var t0 := now()
	while (p.dead or not world.in_shop()) and now() - t0 < 30.0: await pf(10)
	await pf(120)
func _boss_run(home: String) -> void:
	## Straight down the island's road: hunt to the level it asks, beat the leader, then the boss. Then a first look at the next island.
	mark("the road of %s" % DB.BIOME[home].name)
	for attempt in 3:
		if world.route_goal(home).is_empty(): break
		if not await trip_out(home): await _back_on_feet(); continue
		var d0 := deaths
		if attempt == 0: phase("fighting"); await take_essence(6, 300.0); mark("warmed up: level %d, %d potions" % [G.state.player.level, G.carried("potion")])
		phase("road"); mark("the road says: %s" % String(world.route_goal(home).get("text", "nothing")))
		await delve("mouth")
		if deaths > d0: await _back_on_feet()
	fight_report("the road")
	mark("the road is %s" % ("cleared" if world.route_goal(home).is_empty() else "not cleared"))
	if not world.in_shop(): await trip_home()
	var isles: Array = world.centers.keys().filter(func(k): return k != home and DB.BIOME.has(k)); isles.sort_custom(func(a, b): return int(G.biome_level.get(a, 1)) < int(G.biome_level.get(b, 1)))
	for dest in isles.slice(0, 2):
		var d1 := deaths
		if await trip_out(dest):
			mark("landed on %s (danger %d) at level %d" % [DB.BIOME[dest].name, int(G.biome_level.get(dest, 1)), G.state.player.level]); await shot("13_island_%s" % dest)
			phase("fighting"); await take_essence(3, 200.0); fight_report(String(DB.BIOME[dest].name))
			if deaths > d1: await _back_on_feet()
			else: await trip_home()
	say("------ totals: %.1f game minutes, %d fights, %d deaths, %d kills, gold %d, level %d" % [gt() / 60.0, fights, deaths, G.state.stats.kills, G.state.gold, G.state.player.level])
	var f := FileAccess.open("/tmp/play/critic16_boss.txt", FileAccess.WRITE); f.store_string("\n".join(lines)); f.close()
	get_tree().quit()
