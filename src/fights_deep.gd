class_name FightsDeep
## The last fight, at the bottom of the shaft: the Hollow King. He has been taking the essence out of the world from below, and with it something of everybody who ever lived on it. So he calls
## up the shadows of the twelve lords you have beaten on the way down, in the order you met them, and each does once more the thing it was known for (_lord). In between he fights with a sword
## of his own size. Four parts: the sword; the crystals he drinks from; the lights going out; and at last the edge of the floor falling away.
## The shadows are drawn from the boss's own list of what is on the ground (BossReach, "shade", "draw"), so that everybody who plays along sees them.
static var _ghosts := {}
static func ghost(id: String) -> ImageTexture:
	## A lord as a shadow: the shape it had, in the colors of the King's cloak, with a thin bright edge.
	if _ghosts.has(id): return _ghosts[id]
	var im: Image = Clay.pic(id, 0, "idle", 3).get_image(); var out := Image.create(im.get_width() + 2, im.get_height() + 2, false, Image.FORMAT_RGBA8); var lo := Color("150b26"); var hi := Color("7a55c8"); var rim := Color("cda8ff"); var W := im.get_width(); var H := im.get_height()
	var full := func(x: int, y: int) -> bool: return x >= 0 and y >= 0 and x < W and y < H and im.get_pixel(x, y).a > 0.5
	for y in range(-1, H + 1):
		for x in range(-1, W + 1):
			if full.call(x, y): var p := im.get_pixel(x, y); out.set_pixel(x + 1, y + 1, Color(lo.lerp(hi, clampf(p.get_luminance() * 1.15, 0.0, 1.0)), 0.90))
			elif full.call(x - 1, y) or full.call(x + 1, y) or full.call(x, y - 1) or full.call(x, y + 1): out.set_pixel(x + 1, y + 1, rim)
	_ghosts[id] = ImageTexture.create_from_image(out); return _ghosts[id]
static func paint(ci: RID, e: Dictionary, from: Vector2, now: float) -> void:
	## A shadow of a lord, as it is just now ("shade"), or the essence running from a crystal to the King ("draw"). Called by BossReach.
	var u := clampf(float(e.t), 0.0, 1.0)
	if String(e.kind) == "draw":
		var a: Vector2 = e.pos + from + Vector2(0, -16); var b: Vector2 = Vector2(0, -64)
		for i in 9:
			var k := fmod(now * 0.55 + i / 9.0 + float(e.get("seed", 0)) * 0.13, 1.0); var p := a.lerp(b, k * k) + Vector2(sin(k * 9.0 + i) * 7.0 * (1.0 - k), -sin(k * PI) * 26.0); var r := 2.4 * (1.0 - k * 0.5)
			FxDraw.disc(ci, p, r + 1.2, r + 1.2, Color(0.45, 0.28, 0.85, 0.35)); FxDraw.disc(ci, p, r, r, Color("e6d4ff"))
		return
	var tx := ghost(String(e.look)); var s := tx.get_size(); var at: Vector2 = (e.pos as Vector2) + from; var al := 1.0; var low := 0.0; var wide := 1.0; var tall := 1.0
	match String(e.how):
		"fall":                                                          # high up until the last moment, then down, and spread on the ground
			var land := float(e.get("land", 0.72))
			if u < land: var k := clampf((u - land + 0.14) / 0.14, 0.0, 1.0); if k <= 0.0: return
			else: low = -(1.0 - k * k) * 300.0
			else: var k2 := clampf((u - land) / 0.10, 0.0, 1.0); wide = 1.0 + 0.24 * sin(k2 * PI); tall = 1.0 - 0.22 * sin(k2 * PI); al = 1.0 - smoothstep(0.88, 1.0, u)
		"run":                                                           # from one side of the ground to the other
			var k := clampf((u - 0.30) / 0.52, 0.0, 1.0); at = (e.pos as Vector2).lerp(e.to, k) + from; low = -absf(sin(u * 34.0)) * 6.0 if k > 0.0 and k < 1.0 else 0.0; al = smoothstep(0.0, 0.12, u) * (1.0 - smoothstep(0.88, 1.0, u))
			for i in 3: var bk := (e.pos as Vector2).lerp(e.to, maxf(0.0, k - 0.05 * (i + 1))) + from; if k > 0.02 and k < 0.98: _put(ci, tx, s, bk, low, 1.0, 1.0, al * (0.34 - i * 0.09), e)
		_:                                                               # it comes up out of the floor, stands there and sinks away again
			var up := smoothstep(0.0, 0.18, u) * (1.0 - smoothstep(0.86, 1.0, u)); low = roundf(sin(now * 2.6) * 1.5) - 3.0; tall = maxf(0.02, up); al = up
	_put(ci, tx, s, at, low, wide, tall, al, e)
static func _put(ci: RID, tx: Texture2D, s: Vector2, at: Vector2, low: float, wide: float, tall: float, al: float, e: Dictionary) -> void:
	var z := Vector2(s.x * wide, s.y * tall).round(); var o := (at + Vector2(-z.x / 2.0, low - z.y + 5.0)).round(); FxDraw.disc(ci, at + Vector2(0, 2), s.x * 0.36, s.x * 0.12, Color(0.05, 0.02, 0.10, 0.45 * al * clampf(1.0 + low / 160.0, 0.2, 1.0)))
	RenderingServer.canvas_item_add_texture_rect(ci, Rect2(o if float(e.get("face", 1.0)) > 0.0 else o + Vector2(z.x, 0), z if float(e.get("face", 1.0)) > 0.0 else Vector2(-z.x, z.y)), tx.get_rid(), false, Color(1, 1, 1, al))


class HollowKing extends BossFight:
	## The order he goes through his moves in each of the four parts. The sword leaves him open every time; so does what you break.
	const ORDER := [["cleave", "well", "cleave", "crown"], ["echo", "cleave", "echo", "well", "drink", "crown"], ["dark", "echo", "cleave", "storm", "echo", "drink"], ["echo", "cleave", "storm", "echo", "dark", "crown"]]
	var met := 0; var spots := []; var thirsty := false; var sip := 0.0
	func setup() -> void: stand = 62.0; met = 0
	func roused(ph: int) -> void:
		thirsty = false; plate = 1.0; _dry()
		if ph == 2: at(1.5, func(): drink())
		if ph == 3: at(1.5, func(): dark())
		if ph == 4: at(0.6, func(): for i in 6: pool(rim(i * TAU / 6.0 + 0.1 + (i % 2) * 0.3, 0.86), 33.0, 9999.0, "void", 0.5); w.shake = maxf(w.shake, 6.0); Sfx.play("cave_in", 0.8))      # the floor gives way in six places
	func next() -> void:
		match turn(ORDER[mini(phase, 4) - 1]):
			"well": well()
			"crown": crown()
			"echo": echo()
			"drink": drink()
			"dark": dark()
			"storm": storm()
			_: cleave()
	func tock(dt: float) -> void:
		for e in c.extra.duplicate():
			if String(e.kind) == "shade": e.t += dt / float(e.dur); if e.t >= 1.0: c.extra.erase(e)
			elif String(e.kind) == "draw": e.t = fmod(float(e.t) + dt * 0.2, 1.0)
		if thirsty:
			sip -= dt
			if sip <= 0.0: sip = 0.5; var n := things("yd_crystal_cluster").size(); if n > 0: c.hp = minf(c.max_hp * float([1.0, 0.75, 0.5, 0.25][phase - 1]), c.hp + c.max_hp * 0.0022 * n); w.puff(c.position + Vector2(0, -60), 2, Color("c9a0ff"), 12.0, 0.5)
	func ended() -> void: thirsty = false; plate = 1.0; hide(false)

	# ---- the sword
	func cleave() -> void:
		## From one side, from the other, and straight down through the floor. Later he does not wait for you to come: he is there.
		start("cleave"); var n := 2 if phase < 3 else 3; var tt := 0.0
		for i in n:
			var left := i % 2 == 1
			if phase >= 3 and i > 0: at(tt, func(): var d := toward(); blink(yp() - d * 44.0)); tt += 0.12
			var t0 := tt; var long := 0.85 if i == 0 else 0.66
			at(t0, func(): pose = "cleave_b" if left else "cleave"; wind(long, 0.01); fan(c.position, c.dir, 1.02, 84.0, long, 1.0, {"el": "shadow", "from": 0.0}))
			at(t0 + long, func(): strike(0.24); Sfx.play("swing_heavy", 0.9); w.shake = maxf(w.shake, 2.0)); tt = t0 + long + 0.34
		at(tt, func():
			pose = "fell"; wind(0.95, 0.01); var ln := chord(c.position, c.dir); lane(c.position, c.dir, minf(ln, 250.0), 15.0, 0.95, 1.35, {"el": "shadow"}))
		at(tt + 0.95, func():
			strike(0.3); Sfx.play("boom", 0.9); w.shake = maxf(w.shake, 6.0); var d: Vector2 = c.dir; var p: Vector2 = c.position; var far := minf(chord(p, d), 250.0)
			for i in int(far / 34.0): pool(p + d * (30.0 + i * 34.0), 13.0, 3.6, "void", 0.4)
			if phase >= 2: for s in [-1.0, 1.0]: fissure(p + d * 40.0, d.rotated(0.75 * s), 150.0, "shadow", 0.8))
		end(tt + 1.35, 1.9 if phase < 4 else 1.5)
	func chord(p: Vector2, d: Vector2) -> float:
		## How far it is from a place to the ring, going that way.
		var q := (p - home) / Vector2(rx, ry); var v := d / Vector2(rx, ry); var a := v.dot(v); var b := q.dot(v); var k := q.dot(q) - 0.92; var dd := b * b - a * k; return maxf(20.0, (-b + sqrt(maxf(0.0, dd))) / a)

	# ---- the well: he leans on his sword, and the floor under you gives way toward one place
	func well() -> void:
		start("well"); wind(0.8, 0.01); var q := [Vector2.ZERO]
		at(0.5, func(): q[0] = yp(0.2); mark(q[0], 26.0, 0.55, 0.0, {"el": "shadow"}))
		at(1.05, func(): keep(2.6); pool(q[0], 25.0, 2.7, "void", 0.45); drag(47.0 + 4.0 * phase, 2.6, q[0]); Sfx.play("gather_shadow", 1.0))
		at(2.75, func(): mark(q[0], 98.0, 0.95, 1.5, {"el": "shadow", "push": 220.0}))
		at(3.70, func(): w.shake = maxf(w.shake, 6.0); Sfx.play("blast_shadow", 1.0); strike(0.2)); end(4.1, 2.0)

	# ---- the spikes of his crown, one after another
	func crown() -> void:
		start("crown"); wind(0.7, 0.01); var n := 3 if phase < 4 else 4
		at(0.55, func(): Sfx.play("ready_blade", 0.8); for k in 3: w.fx("ring", 5, c.position + Vector2(0, -86), 0, Color("ffd866"), 10.0 + k * 5.0, 1.6))
		for i in n: at(0.8 + i * 0.72, func(): keep(0.7); var p := yp(0.35); for k in 5: mark(inner(p + (Vector2.ZERO if k == 0 else Vector2.from_angle(k * TAU / 4.0 + i * 0.7) * 48.0), 0.95), 18.0, 0.8, 0.95, {"el": "spark"}))
		end(0.8 + n * 0.72 + 0.5, 1.6)

	# ---- blades of shadow through where you are, turning like the hand of a clock
	func storm() -> void:
		start("storm"); wind(0.7, 0.01); var a := randf() * PI; var way := 1.0 if randf() < 0.5 else -1.0; var n := 5 if phase < 4 else 7
		for i in n: at(0.7 + i * 0.46, func():
			keep(0.5); var d := Vector2.from_angle(a + way * i * 0.62); var p := yp(0.15); var bk := chord(p, -d); lane(p - d * bk, d, bk + chord(p, d), 10.0, 0.82, 1.0, {"el": "shadow"}); Sfx.play("telegraph", 0.35))
		end(0.7 + n * 0.46 + 0.6, 1.6)

	# ---- the lights go out, but for a few
	func dark() -> void:
		start("dark"); wind(0.9, 0.01); at(0.1, func(): Sfx.play("gather_shadow", 0.9))
		at(0.9, func(): Sfx.play("dash", 0.6); w.puff(c.position + Vector2(0, -40), 22, Color("6a46b8"), 34.0, 0.7); hide(true); _lit(3, 2.7))
		at(3.7, func(): _lit(2, 2.2))
		if phase == 4: at(6.0, func(): _lit(1, 2.0))
		var tt := 6.0 if phase < 4 else 8.1
		at(tt, func(): hide(false); c.position = inner(yp() + Vector2.from_angle(randf() * TAU) * 74.0, 0.85); w.puff(c.position + Vector2(0, -40), 22, Color("6a46b8"), 34.0, 0.7); pose = "fell"; wind(0.8, 0.01); fan(c.position, c.dir, 0.9, 92.0, 0.8, 1.1, {"el": "shadow"}))
		at(tt + 0.8, func(): strike(0.3); Sfx.play("swing_heavy", 1.0)); end(tt + 1.2, 2.1)
	func _lit(n: int, secs: float) -> void:
		## n places with light on them. One of them you can always reach.
		spots = []; var a := randf() * TAU
		for i in n:
			var q := inner(yp() + Vector2.from_angle(a) * randf_range(64.0, 104.0), 0.80) if i == 0 else Vector2.INF; var tries := 0
			while q == Vector2.INF or (i > 0 and spots.any(func(o): return (o as Vector2).distance_to(q) < 110.0) and tries < 12): q = rim(randf() * TAU, randf_range(0.15, 0.78)); tries += 1
			spots.append(q)
		shelter(spots, 33.0, secs, 1.7, {"el": "shadow"})
		for q in spots: var l = w._light(q, 2.1, Color(1.0, 0.90, 0.66)); l.energy = 1.2; w.get_tree().create_timer(secs / tempo + 0.2).timeout.connect(func(): if is_instance_valid(l): l.queue_free())

	# ---- he drinks: three crystals come up out of the floor, and as long as one of them stands he mends, and hardly anything hurts him
	func drink() -> void:
		start("drink"); at(0.0, func(): hop(home + Vector2(0, -10), 0.5, 16.0)); at(0.6, func(): wind(0.7, 0.01))
		at(1.3, func():
			thirsty = true; plate = 0.25; var a := randf() * TAU
			for i in 3:
				var q := rim(a + i * TAU / 3.0, 0.62); thing("yd_crystal_cluster", q, 0.011, func(): _broke(q), "none"); c.extra.append({"kind": "draw", "pos": q, "t": 0.0, "dur": 99.0, "seed": i}); w.fx("ring", 5, q, 0, Color("c9a0ff"), 18.0, 1.6)
			Sfx.play("gather_crystal", 1.0); keep(13.0))
		for i in 5: at(3.0 + i * 2.2, func(): if thirsty: spread(3 + phase, 0.9, 92.0, 0.7, "wisp"))
		at(14.0, func(): if thirsty: _burst()); end(14.8, 1.4)
	func _broke(q: Vector2) -> void:
		for e in c.extra.duplicate(): if String(e.kind) == "draw" and (e.pos as Vector2).distance_to(q) < 4.0: c.extra.erase(e)
		w.shake = maxf(w.shake, 4.0)
		if not on or over or not thirsty: return
		if things("yd_crystal_cluster").is_empty(): thirsty = false; plate = 1.0; _dry(); daze(4.6)
	func _dry() -> void: c.extra = c.extra.filter(func(e): return String(e.kind) != "draw"); for t in things("yd_crystal_cluster"): t.on_break = Callable(); guests.erase(t); w.puff(t.position + Vector2(0, -10), 8, Color("c9a0ff"), 16.0, 0.5); w.creatures.erase(t); t.queue_free()
	func _burst() -> void:
		## Nobody stopped him: what is left of the crystals goes off, and he has had his fill.
		thirsty = false; plate = 1.0; for t in things("yd_crystal_cluster"): mark(t.position, 62.0, 0.8, 1.2, {"el": "crystal"})
		_dry()

	# ---- the shadows of the lords
	func echo() -> void:
		start("echo"); wind(0.8, 0.01); cry(0.8); at(0.7, func(): Sfx.play("horn", 0.6, 0.0, 0.75)); var n := 1 if phase < 4 else 2; var tt := 0.8
		for i in n:
			var k := met % 12; met += 1; at(tt, func(): keep(2.0); _lord(k)); tt += 1.7
		end(tt + 1.5, 1.7)
	func shade(k: int, how: String, pos: Vector2, dur: float, o := {}) -> void:
		c.extra.append({"kind": "shade", "look": String(DB.ISLE_BOSS[DB.ZONE_ORDER[k]]), "how": how, "pos": pos, "t": 0.0, "dur": dur / tempo, "face": 1.0}.merged(o, true)); Sfx.src = pos; Sfx.play("summon", 0.7); Sfx.src = Vector2.INF
	func _lord(k: int) -> void:
		var el := "shadow"; var by := inner(yp() + Vector2(randf_range(-70, 70), -92), 0.78)      # by: up in the picture, where you see it
		match k:
			0:                                                              # the Slime King: down on top of you, and what splashes
				var e := mark(yp(), 48.0, 1.55, 1.3, {"follow": 0.5, "pace": 96.0, "el": el}); shade(k, "fall", yp(), 2.15); var s: Dictionary = c.extra.back(); at(1.05, func(): s.pos = e.pos); at(1.56, func(): s.pos = e.pos; w.shake = maxf(w.shake, 5.0); for i in 6: mark(inner(e.pos + Vector2.from_angle(i * TAU / 6.0) * 72.0, 0.95), 16.0, 0.6, 0.7, {"el": el}))
			1:                                                              # the Hollow Stag: across, and across again
				for i in 2: at(i * 0.95, func(): var d := Vector2.from_angle(randf_range(-0.5, 0.5) + (PI if randf() < 0.5 else 0.0) + i * 1.3); var p := yp(0.25); var bk := chord(p, -d); var fw := chord(p, d); lane(p - d * bk, d, bk + fw, 17.0, 0.95, 1.15, {"el": el}); shade(k, "run", p - d * bk, 1.75, {"to": p + d * fw, "face": signf(d.x)}))
			2: shade(k, "stand", by, 2.6); var a := randi() % 3; rows(false, 7, 15.0, 1.25, 1.1, [a, a + 2, a + 4], {"el": el}); at(1.3, func(): rows(false, 7, 15.0, 1.0, 1.1, range(7).filter(func(q): return not q in [a, a + 2, a + 4]), {"el": el}))      # the Harvest Warden: his rows
			3: var q := by; shade(k, "stand", q, 3.2); brim(1.3, "water", ways(4, 0.36), 46.0, q); at(1.3, func(): pour(128.0, 430.0, 0.95))                 # the Tide Mother: one wave, with ways through it
			4: for i in 3: at(i * 0.75, func(): var p := yp(0.2); mark(p, 32.0, 0.85, 1.1, {"el": el, "push": 160.0}); shade(k, "stand", p, 1.5))                                # Old Snapjaw: up from under you
			5: shade(k, "stand", inner(yp() + Vector2(0, -70), 0.8), 3.0); for i in 6: var p := inner(yp(0.2) + (Vector2.ZERO if i == 0 else Vector2.from_angle(i * TAU / 5.0) * 66.0), 0.9); mark(p, 24.0, 0.9, 0.6, {"el": el}); at(0.9, func(): pool(p, 24.0, 4.0, "spore", 0.4, 1.2))      # the Elder Morel: spores that stay
			6: shade(k, "stand", by, 3.0); for i in 7: at(i * 0.30, func(): mark(yp(0.32), 19.0, 0.72, 0.95, {"el": el}))                                    # the Storm Sentinel: lightning that follows you
			7:                                                              # the Buried Colossus: a fist to each side, then one between
				shade(k, "stand", by, 3.4); var p := yp(); var sd := Vector2.RIGHT; for s in [-1.0, 1.0]: mark(inner(p + sd * 74.0 * s, 0.95), 54.0, 1.15, 1.3, {"el": el})
				at(1.2, func(): w.shake = maxf(w.shake, 6.0); mark(yp(0.2), 52.0, 1.0, 1.3, {"el": el}))
			8: var q := inner(yp() + Vector2.from_angle(randf() * TAU) * 120.0, 0.85); shade(k, "stand", q, 2.8); at(0.45, func(): fissures(3, 0.9, 250.0, el, 0.95, q)); at(1.35, func(): fissures(3, 0.9, 250.0, el, 0.95, q))      # the Ossuary Walker: the floor breaks open from its feet
			9: var q := home; shade(k, "stand", q, 3.0); at(0.5, func(): fissures(6, TAU * 5.0 / 6.0, 230.0, el, 0.95, q)); at(1.5, func(): var d := yp() - q; for i in 6: fissure(q, d.normalized().rotated(TAU / 12.0 + i * TAU / 6.0), 230.0, el, 0.95))      # the Cinder Tyrant: fire from the middle, twice
			10: var q := home; var a := toward().angle() + 0.5; var way := 0.55 if randf() < 0.5 else -0.55; shade(k, "stand", q, 4.2); for i in 3: beam(q + Vector2(0, -2), Vector2.from_angle(a + i * TAU / 3.0), 300.0, 5.0, 1.1, 2.7, way, 0.85, "light")      # the Prism Sovereign: three beams, turning
			11: var q := yp(); shade(k, "stand", inner(q + Vector2(0, -60), 0.85), 3.0); band(q, 58.0, 170.0, 1.2, 1.15, {"el": el}); at(1.25, func(): mark(q, 60.0, 0.95, 1.15, {"el": el}))                       # the Glacier Heart: first all round you, then where you stood
