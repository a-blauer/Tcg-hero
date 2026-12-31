class_name DigRails
extends Node2D
## Rails and mine carts: the layers are large, and a tunnel gets long. Rails are laid tile by tile from the build bar and join up by themselves (DigBuild, "rail"); a cart stands on them ("cart") and
## you ride it: hold a direction to go and to choose the way where the rails part, hold the other way to brake and to turn back, E to step out. Whatever stands on the rails is run over.
## Kept in the layer's part of the save: `rails` {tile: 1} and `carts` [{uid, x, y}]. The pictures are assets/dig/rails.png (art_src/art551_rails.py).
## Playing together: rails and carts are part of the shared save (match_all); who is riding which cart goes with the riders themselves (Net._avatar, "rd").
const UP := 5.0                    # how high over the rails you stand in it
const FAST := 262.0; const PULL := 210.0; const BRAKE := 560.0
const N4 := [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)]      # north, east, south, west: bits 1, 2, 4, 8
var d: Dig; var w: World; var nodes := {}      # a cart's number -> {far, near, at, side, roll}
var ride = null                   # {m: the cart, at: its tile, a: the side it came in by, b: the side it goes out by, u: how far through the tile (0 to 1), v, want, want_t, hit}
var clack := 0.0

func setup(dig: Dig) -> void: d = dig; w = d.w; z_as_relative = false; z_index = -6; Dig.st().get_or_add("rails", {}); Dig.st().get_or_add("carts", []); queue_redraw()
static func key(t: Vector2i) -> String: return str(t.y * Dig.W + t.x)
func rails() -> Dictionary: return Dig.st().get_or_add("rails", {})
func carts() -> Array: return Dig.st().get_or_add("carts", [])
func has(t: Vector2i) -> bool: return rails().has(key(t))
func cart_on(t: Vector2i) -> Dictionary:
	for m in carts(): if int(m.x) == t.x and int(m.y) == t.y: return m
	return {}
func joins(t: Vector2i) -> int:
	## Which of its neighbors a rail is joined to.
	var k := 0
	for n in 4: if has(t + N4[n]): k |= 1 << n
	return k

# ------------------------------------------------------------------ laying them
func why_not(id: String, p: Vector2i) -> String:
	if id == "rail": return "There is a rail here already" if has(p) else ("Something is in the way" if d.build._taken(p) else ("Build a way over it first" if DigGen.wet(int(d.gen.floor_[p.y * Dig.W + p.x])) else ""))
	return "A cart goes on rails" if not has(p) else ("There is a cart here already" if not cart_on(p).is_empty() else "")
func lay(p: Vector2i) -> void: rails()[key(p)] = 1; _drawn(p)
func take(p: Vector2i) -> void: rails().erase(key(p)); _drawn(p)
func _drawn(p: Vector2i) -> void:
	queue_redraw()
	if d.map != null and not d.standing(p.x, p.y): d.map.touch(p.x, p.y)
func set_cart(p: Vector2i) -> void: carts().append({"uid": G.uid(), "x": p.x, "y": p.y}); G.tip("cart", "Press %s by the cart to get in. Hold a direction to ride, and the other way to brake." % G.key_name("interact"))
func drop_cart(m: Dictionary) -> void: _forget(int(m.uid)); carts().erase(m)
func match_all() -> void:
	## Playing together: what a friend laid, set down or took away.
	queue_redraw(); var here := carts().map(func(m): return int(m.uid))
	for u in nodes.keys(): if not here.has(int(u)): _forget(u)
	if d.map != null: for k in rails(): var i := int(k); if not d.standing(i % Dig.W, i / Dig.W): d.map.touch(i % Dig.W, i / Dig.W)
func thing_at(at: Vector2) -> Dictionary:
	for m in carts():
		var n = nodes.get(int(m.uid)); if n == null or not is_instance_valid(n.near): continue
		if Rect2(n.at + Vector2(-15, -20), Vector2(30, 26)).has_point(at): return {"kind": "cart", "id": "cart", "key": str(m.uid), "t": Vector2i(int(m.x), int(m.y)), "name": "Mine Cart", "node": n.near, "cost": DigBuild.kind_of("cart").cost, "m": m}
	return {}

# ------------------------------------------------------------------ the picture
func _draw() -> void:
	if d == null or not d.on(): return
	var tex := DB.t("dig/rails")
	for k in rails(): var i := int(k); var t := Vector2i(i % Dig.W, i / Dig.W); draw_texture_rect_region(tex, Rect2(Dig.p_of(t) - Vector2(8, 8), Vector2(16, 16)), Rect2(joins(t) * 16, 0, 16, 16))
func _forget(u) -> void:
	var n = nodes.get(u); nodes.erase(u)
	if n == null: return
	for q in [n.far, n.near]: if is_instance_valid(q): q.queue_free()
	w.town.things = w.town.things.filter(func(th): return str(th.get("poi", "")) != "cart:%d" % int(u))
func _show(m: Dictionary, at: Vector2, side: bool, roll: float, busy: bool) -> void:
	var u := int(m.uid); var n = nodes.get(u)
	if n == null:
		n = {}
		for h in 2: var s := Sprite2D.new(); s.texture = DB.t("dig/rails"); s.region_enabled = true; s.centered = false; w.ents.add_child(s); n["far" if h == 0 else "near"] = s
		nodes[u] = n; w.town.things.append({"pos": at, "r": 30.0, "text": "Ride the mine cart", "cb": board.bind(u), "poi": "cart:%d" % u})
	n["at"] = at; var v := 0 if side else 4; var turn := int(roll / 5.0) % 2
	n.far.region_rect = Rect2((v + turn) * 32, 16, 32, 28); n.far.position = at + Vector2(0, -7); n.far.offset = Vector2(-16, -15)      # the far side stands behind whoever rides, the near side before them
	n.near.region_rect = Rect2((v + 2 + turn) * 32, 16, 32, 28); n.near.position = at + Vector2(0, 2); n.near.offset = Vector2(-16, -24)
	for th in w.town.things: if str(th.get("poi", "")) == "cart:%d" % u: th["pos"] = at if not busy else Vector2(-9999, -9999)
func tick(dt: float) -> void:
	var pp: Vector2 = w.player.position; var riders := {}
	if Net.on: for id in Net.here(): if int(Net.peers[id].av.get("rd", 0)) > 0 and is_instance_valid(Net.peers[id].get("node")): riders[int(Net.peers[id].av.rd)] = Net.peers[id].node
	for m in carts():
		var u := int(m.uid); var at := Dig.p_of(Vector2i(int(m.x), int(m.y))); var j := joins(Vector2i(int(m.x), int(m.y))); var side := (j & 10) != 0 or j == 0
		if ride != null and int(ride.m.uid) == u: _show(m, _at(), absf(_way().x) >= absf(_way().y), float(ride.roll), true); continue
		if riders.has(u):
			var f = riders[u]; var q: Vector2 = f.position + Vector2(0, UP); var was: Vector2 = nodes[u].at if nodes.has(u) else q; var go := q - was; var n0 = nodes.get(u); var rl: float = float(n0.get("roll", 0.0)) + go.length() if n0 != null else 0.0
			_show(m, q, absf(go.x) >= absf(go.y) if go.length() > 0.2 else bool(n0.get("side", side)) if n0 != null else side, rl, true); nodes[u]["roll"] = rl; nodes[u]["side"] = absf(go.x) >= absf(go.y) if go.length() > 0.2 else nodes[u].get("side", side); continue
		if at.distance_to(pp) <= 520.0: _show(m, at, side, 0.0, false)
		elif nodes.has(u): _forget(u)

# ------------------------------------------------------------------ riding
func board(u: int) -> void:
	for m in carts():
		if int(m.uid) != u or ride != null or w.player.dead: continue
		if Net.on and Net.here().any(func(id): return int(Net.peers[id].av.get("rd", 0)) == u): G.toast.emit("Somebody is in it already.", "lock"); return
		var t := Vector2i(int(m.x), int(m.y)); ride = {"m": m, "at": t, "a": Vector2i.ZERO, "b": Vector2i.ZERO, "u": 0.5, "v": 0.0, "want": Vector2i.ZERO, "want_t": 0.0, "hit": {}, "roll": 0.0}
		w.player.position = Dig.p_of(t) + Vector2(0, -UP); w.player.vel = Vector2.ZERO; Sfx.play("step", 0.7); Sfx.play("thud", 0.35); return
func step_out() -> void:
	if ride == null: return
	var m: Dictionary = ride.m; var t: Vector2i = ride.at; m.x = t.x; m.y = t.y; ride = null; var p := Dig.p_of(t)
	for o in [Vector2(0, 17), Vector2(17, 0), Vector2(-17, 0), Vector2(0, -17), Vector2(14, 14), Vector2(-14, 14)]: if w.free_at(p + o, Player.RADIUS): p += o; break
	w.player.position = p; w.player.vel = Vector2.ZERO; Sfx.play("step", 0.8); G.changed.emit()
func _way() -> Vector2: return Vector2(ride.b if float(ride.u) >= 0.5 else -(ride.a as Vector2i)) if ride.b != Vector2i.ZERO else Vector2.RIGHT * (1.0 if (joins(ride.at) & 10) != 0 or joins(ride.at) == 0 else 0.0) + Vector2.DOWN * (1.0 if (joins(ride.at) & 10) == 0 and joins(ride.at) != 0 else 0.0)
func _at() -> Vector2:
	## Where the cart is: straight through its tile, or round the bend.
	var c := Dig.p_of(ride.at); var a := Vector2(ride.a); var b := Vector2(ride.b); var u := float(ride.u)
	if a == Vector2.ZERO: return c
	if a == -b or a == b or b == Vector2.ZERO: return c + (a * 8.0).lerp(-a * 8.0, u)
	var k := c + (a + b) * 8.0; var s := -b; var e := -a; return k + s.slerp(e, u) * 8.0      # a quarter of a circle round the corner between the two sides
func _len() -> float: return 16.0 if ride.a == -ride.b or ride.a == ride.b or ride.a == Vector2i.ZERO or ride.b == Vector2i.ZERO else 12.6
func _next(at: Vector2i, a: Vector2i) -> Vector2i:
	## Which side a cart that came in by side a leaves this tile by: the way you hold, straight on, or the only way there is. Zero: the rails end here.
	var want: Vector2i = ride.want
	if want != Vector2i.ZERO and want != a and has(at + want): ride.want_t = 0.0 if want != -a else ride.want_t; return want
	if has(at - a): return -a
	var other := N4.filter(func(n): return n != a and has(at + n)); return other[0] if other.size() > 0 else Vector2i.ZERO
func drive(dt: float, locked: bool) -> void:
	## Called by the hero every step in place of walking.
	var p: Player = w.player; var inp := Input.get_vector("move_left", "move_right", "move_up", "move_down") if not locked else Vector2.ZERO
	if steer != Vector2.ZERO: inp = steer
	var now := Vector2i.ZERO
	if inp.length() > 0.4: now = Vector2i(int(signf(inp.x)), 0) if absf(inp.x) > absf(inp.y) else Vector2i(0, int(signf(inp.y)))
	if now != Vector2i.ZERO: ride.want = now; ride.want_t = 0.4
	else:
		ride.want_t = maxf(0.0, float(ride.want_t) - dt); if float(ride.want_t) <= 0.0: ride.want = Vector2i.ZERO
	if not has(ride.at): step_out(); return                            # (somebody took the rail from under it)
	if float(ride.v) <= 0.0:                                            # standing: which way?
		if now != Vector2i.ZERO and has(ride.at + now) and cart_on(ride.at + now).is_empty(): ride.a = -now; ride.b = now; ride.u = 0.5; ride.v = 24.0; Sfx.play("cart_go", 0.6)
	else:
		var go := _way(); var along := Vector2(now).dot(go.normalized()) if now != Vector2i.ZERO else 0.0
		if along < -0.5:
			ride.v = maxf(0.0, float(ride.v) - BRAKE * dt)
			if float(ride.v) <= 0.0: var o: Vector2i = ride.a; ride.a = ride.b; ride.b = o; ride.u = 1.0 - float(ride.u); ride.v = 24.0
		elif now != Vector2i.ZERO: ride.v = minf(FAST, float(ride.v) + PULL * dt)
		else: ride.v = maxf(60.0, float(ride.v) - 26.0 * dt)              # (let go, and it rolls on by itself, slower and slower)
		var far := float(ride.v) * dt; ride.roll = float(ride.roll) + far; clack += far
		if clack > 32.0: clack = 0.0; Sfx.play("cart_roll", 0.16 + 0.22 * float(ride.v) / FAST, 0.08, 0.86 + 0.24 * float(ride.v) / FAST)
		while far > 0.0 and ride != null and float(ride.v) > 0.0:
			var L := _len(); var left := (1.0 - float(ride.u)) * L; var end_: bool = ride.b == Vector2i.ZERO
			if end_: left = maxf(0.0, 0.5 - float(ride.u)) * L          # the last tile: to its middle, and no farther
			if far < left: ride.u = float(ride.u) + far / L; break
			far -= left
			if end_: ride.u = 0.5; _bump(); break
			var t: Vector2i = ride.at + ride.b
			if not cart_on(t).is_empty() and int(cart_on(t).uid) != int(ride.m.uid): ride.u = 0.5; ride.b = Vector2i.ZERO; _bump(); break
			var a: Vector2i = -(ride.b as Vector2i); ride.at = t; ride.a = a; ride.b = _next(t, a); ride.u = 0.0; ride.m.x = t.x; ride.m.y = t.y
	if ride == null: return
	p.position = _at() + Vector2(0, -UP); p.vel = Vector2.ZERO; p.iframes = maxf(p.iframes, 0.12) if float(ride.v) > 150.0 else p.iframes
	if float(ride.v) > 8.0: p.aim = _way()
	_ram(p)
func _bump() -> void: Sfx.play("thud", 0.3 + 0.4 * float(ride.v) / FAST); w.shake = maxf(w.shake, 2.2 * float(ride.v) / FAST); w.puff(_at() + _way() * 10.0, 4, Color("8a7a6a"), 9.0, 0.3); ride.v = 0.0
func _ram(p: Player) -> void:
	## Whatever is on the rails.
	if float(ride.v) < 90.0: return
	var now := Time.get_ticks_msec()
	for c in w.creatures:
		if not HurtShape.hittable(c) or c.position.distance_to(p.position) > 17.0 + c.radius * 0.5 or now - int((ride.hit as Dictionary).get(c.get_instance_id(), -9999)) < 700: continue
		ride.hit[c.get_instance_id()] = now; c.take_hit((16.0 + 11.0 * d.level_at(p.position)) * float(ride.v) / FAST, _way() * 230.0, float(ride.v) > 220.0); Sfx.play("hit", 0.8); w.shake = maxf(w.shake, 2.5); ride.v = float(ride.v) * 0.82
var steer := Vector2.ZERO           # for tests: the way that is held
func near() -> Dictionary: return {"pos": w.player.position, "r": 60.0, "text": "Step out", "cb": step_out} if ride != null else {}
func clear() -> void:
	if ride != null: step_out()
	for u in nodes.keys(): _forget(u)
func leave() -> void: clear()
