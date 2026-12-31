class_name Scenes
## 1.18.0: small places in the open country that nobody tells you about, made by hand: data/scenes/<zone>.json, a list of
##   {"id": "meadow_table", "name": "The Long Table", "x": 512, "y": 300,          its middle, in tiles from the zone's north-west corner (as in data/dress.json)
##    "clear": [10, 7],                                                            half the ground it needs, across and down: the zone's own dressing keeps off it
##    "ground": [["soil", dx, dy, rx, ry, 1], ...],                                patches of other ground: soil forest meadow path sand desert barrens swamp autumn volcanic steppe ruin_floor water. 1 (may be left out): a wide patch with easy edges
##    "props": [[dx, dy, "in_x!", ox, oy, 1], ...],                                what stands there; a name ending in "!" cannot be gathered. ox, oy (may be left out): moved by so many pixels; 1: turned round. A fourth word alone, "wet": exactly there, in water too
##    "flat": [["wa_quilt", dx, dy], ...],                                         a picture painted into the ground itself, its middle at dx, dy (parts of a tile are fine): you walk over it (SHEETS)
##    "moves": [["wa_pinwheel", dx, dy, up, 0.12], ...],                           a picture with frames, its foot at dx, dy and up pixels over the ground; seconds a frame if the sheet does not say (SHEETS)
##    "lights": [["lamp", dx, dy, up, 1.0], ...],                                  a light of a kind (Lighting.KINDS), up pixels over the ground, and how far it falls
##    "air": [["smoke", dx, dy, up], ...],                                         what moves in the air: smoke sparks motes drip flies wind zap steam petals notes glints bees (up: how many pixels over the ground it begins; a fifth word: a ramp of the palette to paint it in)
##    "read": [{"at": [dx, dy], "up": 30, "text": "Read the sign", "name": "The sign", "say": ["...", "..."], "sound": "bell"}],      something to read or look at closely: its lines by turns, in a bubble up pixels over the ground
##    "folk": [{"at": [dx, dy], "who": "villager_m07", "frame": 17, "flip": false, "name": "Old Perrin", "say": ["...", "..."]}],                      "sit": "front" or "side" instead of a frame: on a bench or a chair; "up": 20: that far off the ground (on a swing); "far": from how many pixels off you can talk to them (26)
##    "find": {"at": [dx, dy], "text": "Look in the basket", "say": "Somebody left their lunch.", "again": "The basket is empty.", "every": 0, "give": [["food", 1], ["gold", 2]]}}
## Coming to one for the first time says its name and teaches you a little (G.teach). A find is for whoever takes it: once ("every" 0), or again after so many days.
## What it gives is what a small chest does (World.drop_item). Gold is in tenths of a piece for each level of the zone: 3 is what a small chest has in it.
const NEAR := 460.0
const KINDS := ["smoke", "sparks", "motes", "drip", "flies", "wind", "zap", "steam", "petals", "notes", "glints", "bees"]
static var _all := {}
static func of(b: String) -> Array:
	if not _all.has(b):
		var p := "res://data/scenes/%s.json" % b; var d = DB._json(p) if FileAccess.file_exists(p) else []
		_all[b] = d if d is Array else []
	return _all[b]
static func covers(s: Dictionary, x: int, y: int) -> bool:
	var c: Array = s.get("clear", [8, 6]); return pow((x - float(s.x)) / float(c[0]), 2.0) + pow((y - float(s.y)) / float(c[1]), 2.0) <= 1.0
static func taken(b: String, x: int, y: int) -> bool:
	## Whether a tile (in the zone's own measure) is one of these places' ground: the zone's dressing keeps off it.
	for s in of(b): if absi(x - int(s.x)) < 40 and absi(y - int(s.y)) < 40 and covers(s, x, y): return true
	return false
static func lay_ground(w: World, b: String, y0: int) -> void:
	for s in of(b):
		for g in s.get("ground", []):
			var id := int(w.gi[String(g[0])]); var rx := float(g[3]); var ry := float(g[4]); var soft: bool = (g as Array).size() > 5
			for dy in range(-int(ceil(ry)), int(ceil(ry)) + 1):
				for dx in range(-int(ceil(rx)), int(ceil(rx)) + 1):
					var e := sin(dx * 1.7 + float(s.x)) * 0.10 + cos(dy * 2.1 + dx * 0.6 + float(s.y)) * 0.12      # never a clean oval
					if soft: e = sin(dx * 0.55 + float(s.x)) * 0.07 + sin(dy * 0.8 + dx * 0.3 + float(s.y)) * 0.09      # (a sixth word, 1: a wide patch with long, easy edges instead of small teeth)
					if pow(dx / rx, 2.0) + pow(dy / ry, 2.0) > 1.0 + e: continue
					w.dress_g[(y0 + int(s.y) + int(g[2]) + dy) * World.N + int(s.x) + int(g[1]) + dx] = id
static func _strewn(id: String) -> bool:
	for k in ["tree_", "bush_", "rock_", "flower_", "grass", "fern", "mushrooms", "glowshrooms", "reeds", "stump", "fallen_log", "seagrass", "drygrass", "driftwood", "shell"]: if id.begins_with(k) and id != "rock_ore": return true
	return false
static func lay(w: World, b: String, y0: int) -> void:
	for s in of(b):
		IslePlan.cur = "scene " + String(s.id); var c: Array = s.get("clear", [8, 6])
		for y in range(-int(c[1]), int(c[1]) + 1):                     # what the zone's plan strewed here first (trees, rocks, bushes) makes room; ore, ink and anything laid on purpose stays
			for x in range(-int(c[0]), int(c[0]) + 1):
				var i := (y0 + int(s.y) + y) * World.N + int(s.x) + x
				if w.placed.has(i) and covers(s, int(s.x) + x, int(s.y) + y) and _strewn(String(w.placed[i])): w.placed.erase(i)
		for q in s.get("props", []):
			var nm := String(q[2]).trim_suffix("!"); var t := Vector2i(int(s.x) + int(q[0]), y0 + int(s.y) + int(q[1]))
			if IslePlan._put_at(w, nm, t, 2 if (q as Array).size() == 4 else 1) and String(q[2]).ends_with("!") and DB.props[nm].harvest == null: w.scenery[t.y * World.N + t.x] = true
			if (q as Array).size() > 4 or nm.begins_with("wa_"): w.nudges[t.y * World.N + t.x] = [Vector2(float(q[3]), float(q[4])) if (q as Array).size() > 4 else Vector2.ZERO, (q as Array).size() > 5 and int(q[5]) == 1]      # exactly here: World._spawn_prop moves what grows about a little

# ---- what lies flat on the ground of a place, and what moves by itself: pictures of their own (a sheet each, painted by art_src/art280_<sheet>.py)
const SHEETS := ["wilds_a"]             # assets/world/<sheet>.png and data/<sheet>.json: name -> {"at": [x, y, w, h], "n": frames side by side, "t": seconds a frame, or [[frame, seconds], ...]}
static var _art := {}
static var _pics := {}
static func art(nm: String) -> Dictionary:
	if _art.is_empty():
		for sh in SHEETS:
			if not FileAccess.file_exists("res://data/%s.json" % sh): continue
			var d: Dictionary = DB._json("res://data/%s.json" % sh)
			for k in d: _art[k] = (d[k] as Dictionary).merged({"sheet": sh})
	return _art.get(nm, {})
static func paint(w: World, img: Image, tx0: int, ty0: int) -> void:
	## Paints what lies flat into a piece of ground (16 by 16 tiles from tx0, ty0) as it is laid: World._bake.
	for i in w.order.size():
		var y0: int = w.zone_y0(i)
		if ty0 < y0 - 40 or ty0 > y0 + 600: continue
		for s in of(w.order[i]):
			if absi(int(s.x) - tx0 - 8) > 40 or absi(y0 + int(s.y) - ty0 - 8) > 40: continue
			for f in s.get("flat", []):
				var a := art(String(f[0]))
				if a.is_empty(): continue
				var r := Rect2i(int(a.at[0]), int(a.at[1]), int(a.at[2]), int(a.at[3])); var sh := String(a.sheet)
				var at := Vector2i(roundi((int(s.x) + float(f[1]) + 0.5 - tx0) * 16.0) - r.size.x / 2, roundi((y0 + int(s.y) + float(f[2]) + 0.5 - ty0) * 16.0) - r.size.y / 2)
				if not Rect2i(at, r.size).intersects(Rect2i(0, 0, 256, 256)): continue
				if not _pics.has(sh):
					var pic: Image = DB.t("world/" + sh).get_image()
					if pic.is_compressed(): pic.decompress()
					pic.convert(Image.FORMAT_RGBA8); _pics[sh] = pic
				img.blend_rect(_pics[sh], r, at)
static func _moving(m: Array, at: Vector2) -> Sprite2D:
	## One picture with frames, playing over and over. They all go by the same clock, each from its own frame, so a row of them does not move as one.
	var a := art(String(m[0])); var g := Sprite2D.new(); g.texture = DB.t("world/" + String(a.sheet)); var n := int(a.get("n", 1)); var cols := int(a.get("cols", n)); var ww := float(a.at[2]) / cols
	g.region_enabled = true; g.region_rect = Rect2(float(a.at[0]), float(a.at[1]), float(a.at[2]), float(a.at[3])); g.hframes = cols; g.vframes = ceili(float(n) / cols); g.centered = false      # (a long strip goes on in a second row)
	g.position = at; g.offset = Vector2(-floorf(ww / 2.0), -float(a.at[3]) / g.vframes + 2.0 - float(m[3])); var tm = a.get("t", 0.14)
	if tm is float and m.size() > 4: tm = float(m[4])
	var tw := g.create_tween().set_loops()
	if tm is Array:
		var k0 := absi(int(at.x) * 7 + int(at.y) * 3) % (tm as Array).size()
		for k in (tm as Array).size(): var st: Array = tm[(k0 + k) % (tm as Array).size()]; tw.tween_callback(g.set_frame.bind(int(st[0]))); tw.tween_interval(float(st[1]))
	else:
		var from := absi(int(at.x) * 7 + int(at.y) * 3) % n
		for k in n: tw.tween_callback(g.set_frame.bind((from + k) % n)); tw.tween_interval(float(tm))
	return g

static var _live := {}                  # id -> what was set down for it
static func tick(w: World) -> void:
	if w.player == null: return
	var want := {}
	if w.zone.is_empty():
		var at := w.tile_of(w.player.position); var b: String = w.biome_at(w.player.position)
		for z in [b] + ([w.order[w.order.find(b) + 1]] if w.order.find(b) in range(0, 11) else []) + ([w.order[w.order.find(b) - 1]] if w.order.find(b) > 0 else []):
			var y0: int = w.zone_y0(w.order.find(z))
			for s in of(z):
				if absi(at.x - int(s.x)) > 40 or absi(at.y - y0 - int(s.y)) > 34: continue
				var pos := Vector2((int(s.x) + 0.5) * World.T, (y0 + int(s.y) + 0.75) * World.T)
				if pos.distance_to(w.player.position) < NEAR: want[String(s.id)] = [s, pos, z]
	elif w.dig != null and w.dig.on() and not w.dig.away:             # and under the shop: a place in a cavern of its own
		for q in w.dig.life.own.scenes: if (q[1] as Vector2).distance_to(w.player.position) < NEAR: want[String(q[0].id)] = q
	for id in _live.keys():
		if want.has(id) and (_live[id] as Array).all(func(n): return is_instance_valid(n)): continue
		for n in _live[id]: if is_instance_valid(n): n.queue_free()
		_live.erase(id); w.town.things = w.town.things.filter(func(th): return str(th.get("poi", "")) != "scene:" + id)
	for id in want:
		if not _live.has(id): _show(w, id, want[id][0], want[id][1], want[id][2])
		if (want[id][1] as Vector2).distance_to(w.player.position) < 74.0: _found(w, id, want[id][0])
static func seen(id: String) -> bool: return (G.state.get("scenes", {}) as Dictionary).has(id)
static func _found(w: World, id: String, s: Dictionary) -> void:
	if G.state.is_empty() or w.player.hp <= 0.0 or seen(id): return
	if not G.state.has("scenes"): G.state["scenes"] = {}
	G.state.scenes[id] = {"day": int(G.state.day)}; G.teach(0.02); Sfx.play("reward", 0.35)
	G.toast.emit("You found %s." % String(s.name), "map"); G.changed.emit()
static func ready(id: String, s: Dictionary) -> bool:
	var f: Dictionary = s.get("find", {}); var got := int(((G.state.get("scenes", {}) as Dictionary).get(id, {}) as Dictionary).get("got", -99))
	return got < 0 or (int(f.get("every", 0)) > 0 and int(G.state.day) - got >= int(f.every))
static func take(w: World, id: String, s: Dictionary, pos: Vector2, z: String) -> void:
	var f: Dictionary = s.find
	if not ready(id, s): G.toast.emit(String(f.get("again", "There is nothing more here.")), "map"); return
	if not G.state.has("scenes"): G.state["scenes"] = {}
	var had: Dictionary = (G.state.scenes.get(id, {"day": int(G.state.day)}) as Dictionary).duplicate(); had["got"] = int(G.state.day); G.state.scenes[id] = had
	Sfx.play("chest", 0.6); G.toast.emit(String(f.get("say", "You found something.")), "map"); var k := 0; var lv := G.level_of(z)
	for g in f.get("give", []):
		if String(g[0]) == "gold": w.drop_item("gold", pos, {"n": int(g[1]) * lv}); continue
		for i in int(g[1]): w.drop_item(String(g[0]), pos + Vector2(randf_range(-10, 10), randf_range(-2, 5)), {"b": G.ESS, "g": G.essence_strength(lv, 1)} if String(g[0]) == "essence" else {}); k += 1
	G.changed.emit()
static func _show(w: World, id: String, s: Dictionary, pos: Vector2, z: String) -> void:
	var nodes := []; var spot := func(q: Array) -> Vector2: return pos + Vector2(float(q[0]), float(q[1])) * World.T
	if not w.zone.is_empty():                                        # down in the dig what lies flat is not baked into the ground
		for f in s.get("flat", []):
			var a := art(String(f[0]))
			if a.is_empty(): continue
			var g := Sprite2D.new(); g.texture = DB.atlas("world/" + String(a.sheet), Rect2(float(a.at[0]), float(a.at[1]), float(a.at[2]), float(a.at[3]))); g.position = spot.call([f[1], f[2]]) + Vector2(0, -4); w.floor_fx.add_child(g); nodes.append(g)
	for a in s.get("air", []): var e := _air(String(a[0]), float(a[3]) if (a as Array).size() > 3 else 0.0, String(a[4]) if (a as Array).size() > 4 else ""); e.position = spot.call([a[1], a[2]]); w.ents.add_child(e); nodes.append(e)
	for l in s.get("lights", []): nodes.append(Lighting.spot(w.light_root, String(l[0]), spot.call([l[1], l[2]]) + Vector2(0, -float(l[3])), float(l[4]) if (l as Array).size() > 4 else 1.0))
	for m in s.get("moves", []):
		if art(String(m[0])).is_empty(): continue
		var g2 := _moving(m, spot.call([m[1], m[2]])); w.ents.add_child(g2); nodes.append(g2)
	for r in s.get("read", []):
		var o := Node2D.new(); o.position = spot.call(r.at); w.ents.add_child(o); nodes.append(o)
		w.town.things.append({"pos": o.position + Vector2(0, 6), "r": 26.0, "text": String(r.text), "cb": _read.bind(o, r), "poi": "scene:" + id})
	var n := 0
	for f in s.get("folk", []):
		var g := Sprite2D.new(); var path := "actors/" + String(f.who); g.texture = DB.t(path); g.hframes = 17; g.vframes = Looks.ROWS; g.offset = Vector2(0, -17 - float(f.get("up", 0))); g.frame = int(f.get("frame", 17)); g.flip_h = bool(f.get("flip", false)); g.position = spot.call(f.at)
		Looks.vary(g, g.texture.resource_path, float(f.get("hue", fmod(absf(float(hash(id))) * 0.0137, 1.0)))); _sit(g, String(f.get("sit", ""))); w.ents.add_child(g); if not f.has("up"): g.add_child(Looks.shadow(16, 5))
		nodes.append(g); var lines: Array = f.get("say", []); var nm := String(f.get("name", "")); n += 1
		if int(f.get("frame", 17)) == 49 or int(f.get("frame", 17)) == 32: var tw := g.create_tween().set_loops(); var f0 := g.frame; tw.tween_callback(func(): g.frame = f0 if g.frame != f0 else f0 + 1).set_delay(0.36 + n * 0.04)
		if not lines.is_empty(): w.town.things.append({"pos": g.position + Vector2(0, 8), "r": float(f.get("far", 26.0)), "text": "Talk to %s" % nm, "cb": func(): if is_instance_valid(g): Speech.say(g, nm, String(lines[(int(G.state.day) + g.get_meta("said", 0)) % lines.size()])); g.set_meta("said", int(g.get_meta("said", 0)) + 1), "poi": "scene:" + id})
	if s.has("find"): var f2: Dictionary = s.find; var fp: Vector2 = spot.call(f2.get("at", [0, 0])); w.town.things.append({"pos": fp + Vector2(0, 6), "r": 26.0, "text": String(f2.get("text", "Look here")), "cb": func(): take(w, id, s, fp + Vector2(0, 8), z), "poi": "scene:" + id})
	_live[id] = nodes
static func _read(o: Node2D, r: Dictionary) -> void:
	if not is_instance_valid(o): return
	var words: Array = r.say; var k := int(o.get_meta("said", 0)); o.set_meta("said", k + 1)
	if r.has("sound"): Sfx.play(String(r.sound), 0.7)
	Speech.say(o, String(r.get("name", "")), String(words[k % words.size()]), float(r.get("up", 30)))
static func _air(kind: String, up: float, ramp := "") -> Node2D:
	## Smoke from a fire, sparks, motes of dust in the light, drops from something wet, small flies. Each is a few pixels that move by themselves.
	var h := Node2D.new(); var p := CPUParticles2D.new(); p.position = Vector2(0, -up); h.add_child(p); p.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE; var c0 := Color.WHITE; var c1 := Color.WHITE; var cm := Color(0, 0, 0, 0)
	match kind:
		"smoke": p.amount = 10; p.lifetime = 3.2; p.direction = Vector2(0.15, -1); p.spread = 10.0; p.gravity = Vector2(3, -4); p.initial_velocity_min = 7.0; p.initial_velocity_max = 11.0; p.scale_amount_min = 2.0; p.scale_amount_max = 4.0; p.emission_sphere_radius = 2.0; c0 = FxDraw.c("smoke", 3, 0.55); c1 = FxDraw.c("smoke", 5, 0.0)
		"sparks": p.amount = 7; p.lifetime = 1.5; p.direction = Vector2(0, -1); p.spread = 26.0; p.gravity = Vector2(0, -10); p.initial_velocity_min = 10.0; p.initial_velocity_max = 22.0; p.emission_sphere_radius = 4.0; c0 = FxDraw.c("fire", 4, 1.0); c1 = FxDraw.c("ember", 2, 0.0)
		"motes": p.amount = 9; p.lifetime = 4.0; p.direction = Vector2(0, -1); p.spread = 180.0; p.gravity = Vector2(0, -1); p.initial_velocity_min = 1.5; p.initial_velocity_max = 4.0; p.emission_sphere_radius = 26.0; c0 = FxDraw.c("magic_gold", 3, 0.8); c1 = FxDraw.c("magic_gold", 2, 0.0)
		"bees": p.amount = 9; p.lifetime = 2.6; p.direction = Vector2(1, 0); p.spread = 180.0; p.gravity = Vector2.ZERO; p.initial_velocity_min = 8.0; p.initial_velocity_max = 18.0; p.emission_sphere_radius = 22.0; p.orbit_velocity_min = -0.35; p.orbit_velocity_max = 0.35; p.scale_amount_min = 1.0; p.scale_amount_max = 2.0; c0 = FxDraw.c("magic_gold", 2, 1.0); c1 = FxDraw.c("magic_gold", 0, 0.9)
		"drip": p.amount = 3; p.lifetime = 0.9; p.direction = Vector2(0, 1); p.spread = 2.0; p.gravity = Vector2(0, 90); p.initial_velocity_min = 0.0; p.initial_velocity_max = 2.0; p.emission_sphere_radius = 1.0; c0 = FxDraw.c("water", 5, 0.95); c1 = FxDraw.c("water", 5, 0.7)
		"wind": p.amount = 5; p.lifetime = 1.7; p.texture = _mark("wind"); p.direction = Vector2(1, 0.03); p.spread = 1.0; p.gravity = Vector2.ZERO; p.initial_velocity_min = 80.0; p.initial_velocity_max = 130.0; p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE; p.emission_rect_extents = Vector2(70, 24); c0 = FxDraw.c("smoke", 6, 0.0); cm = FxDraw.c("smoke", 6, 0.5); c1 = FxDraw.c("smoke", 6, 0.0)
		"zap": p.amount = 3; p.lifetime = 0.34; p.texture = _mark("zap"); p.explosiveness = 0.35; p.randomness = 1.0; p.gravity = Vector2.ZERO; p.initial_velocity_min = 0.0; p.initial_velocity_max = 3.0; p.spread = 180.0; p.angle_min = -180.0; p.angle_max = 180.0; p.emission_sphere_radius = 9.0; c0 = FxDraw.c("foam", 2, 1.0); c1 = FxDraw.c("magic_blue", 3, 0.0)
		"steam": p.amount = 7; p.lifetime = 2.4; p.direction = Vector2(0.1, -1); p.spread = 12.0; p.gravity = Vector2(2, -3); p.initial_velocity_min = 5.0; p.initial_velocity_max = 9.0; p.scale_amount_min = 1.0; p.scale_amount_max = 3.0; p.emission_sphere_radius = 2.0; c0 = FxDraw.c("foam", 2, 0.65); c1 = FxDraw.c("foam", 1, 0.0)
		"petals": p.amount = 10; p.lifetime = 4.4; p.direction = Vector2(0.4, 1); p.spread = 26.0; p.gravity = Vector2(2, 2); p.initial_velocity_min = 5.0; p.initial_velocity_max = 12.0; p.scale_amount_min = 1.0; p.scale_amount_max = 2.0; p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE; p.emission_rect_extents = Vector2(52, 4); c0 = FxDraw.c("cloth_pink", 3, 1.0); cm = FxDraw.c("cloth_pink", 4, 1.0); c1 = FxDraw.c("cloth_pink", 3, 0.0)
		"notes": p.amount = 4; p.lifetime = 3.0; p.texture = _mark("note"); p.direction = Vector2(0.35, -1); p.spread = 24.0; p.gravity = Vector2(0, -2); p.initial_velocity_min = 8.0; p.initial_velocity_max = 14.0; p.emission_sphere_radius = 14.0; c0 = FxDraw.c("cloth_white", 4, 0.0); cm = FxDraw.c("cloth_white", 4, 0.95); c1 = FxDraw.c("cloth_white", 4, 0.0)
		"glints": p.amount = 5; p.lifetime = 0.9; p.texture = _mark("glint"); p.randomness = 1.0; p.gravity = Vector2.ZERO; p.initial_velocity_min = 0.0; p.initial_velocity_max = 0.0; p.emission_sphere_radius = 24.0; c0 = FxDraw.c("foam", 2, 0.0); cm = FxDraw.c("foam", 2, 1.0); c1 = FxDraw.c("foam", 2, 0.0)
		_: p.amount = 6; p.lifetime = 2.2; p.direction = Vector2(1, 0); p.spread = 180.0; p.gravity = Vector2.ZERO; p.initial_velocity_min = 5.0; p.initial_velocity_max = 12.0; p.emission_sphere_radius = 9.0; p.orbit_velocity_min = -0.4; p.orbit_velocity_max = 0.4; c0 = Color("1f1a28"); c1 = Color(0.12, 0.1, 0.16, 0.0)
	if ramp != "": var t0 := FxDraw.c(ramp, -2); var t1 := FxDraw.c(ramp, -3); c0 = Color(t0, c0.a); cm = Color(t0, cm.a); c1 = Color(t1, c1.a)
	var g := Gradient.new(); g.set_color(0, c0); g.set_color(1, c1); if cm.a > 0.0: g.add_point(0.4, cm)
	p.color_ramp = g; p.preprocess = p.lifetime; h.y_sort_enabled = false; return h

# ------------------------------------------------------------------ pieces made for these places (art_src/art280_wb_kit.py): what an entry of data/props.json says of itself under "wild"
static func shadowless(m: Dictionary) -> bool:
	## What lies on the ground, is cut into it ("sunk"), or hangs over it, does not throw the shadow of something that stands on it.
	var d: Dictionary = m.get("wild", {}); return d.has("lies") or d.has("bob") or d.has("sunk")
static func fit(w: World, s: Sprite2D, m: Dictionary, nodes: Array) -> void:
	## "lies": it is part of the ground, under everyone's feet. "lights": [[kind, x, y, size], ...], where they are in the picture. "bob": it hangs in the air, and rises and sinks by so many pixels. "moves": parts of it with pictures of their own (_part).
	var d: Dictionary = m.wild
	if d.has("lies"): s.z_index = -8
	for q in d.get("lights", []): nodes.append(Lighting.spot(w.light_root, String(q[0]), s.position + s.offset + Vector2(float(q[1]), float(q[2])), float(q[3]) if (q as Array).size() > 3 else 1.0))
	for q in d.get("moves", []): _part(s, q)
	if d.has("bob"):
		var o := s.offset; var n := int(d.bob); var tw := s.create_tween().set_loops(); var rest := 0.24 + fposmod(s.position.x * 0.013, 0.12)
		for k in range(1, n * 2 + 1): var y := float(k if k <= n else n * 2 - k); tw.tween_callback(func(): s.offset = o - Vector2(0, y)).set_delay(rest * (2.0 if k == 1 or k == n + 1 else 1.0))
static func _part(s: Sprite2D, q: Array) -> void:
	## A part of a piece that moves by itself ("moves"): [x, y of it in the piece's picture, x, y of its first picture on the sheet world/wilds, the size of one, how many, how many of them side by side, seconds each or [[which, seconds], ...]].
	var g := Sprite2D.new(); var n := int(q[6]); g.texture = DB.t("world/wilds"); g.hframes = int(q[7]); g.vframes = ceili(float(n) / g.hframes); g.region_enabled = true; g.region_rect = Rect2(float(q[2]), float(q[3]), float(q[4]) * g.hframes, float(q[5]) * g.vframes)
	g.centered = false; g.position = s.offset + Vector2(float(q[0]), float(q[1])); s.add_child(g)
	var tm: Array = q[8] if q[8] is Array else range(n).map(func(k): return [k, q[8]]); var k0 := absi(int(s.position.x) * 7 + int(s.position.y) * 3) % tm.size(); var tw := g.create_tween().set_loops()
	for k in tm.size(): var st: Array = tm[(k0 + k) % tm.size()]; tw.tween_callback(g.set_frame.bind(int(st[0]))); tw.tween_interval(float(st[1]))
static func _sit(g: Sprite2D, how: String) -> void:
	## Somebody sitting down, made from their standing picture: "front" on a bench, facing us; "side" on a chair, facing right.
	if how == "": return
	var sheet := g.texture.resource_path; g.texture = TownLife.bench_tex(sheet) if how == "front" else Town.seated_tex(sheet)[0]; g.hframes = 1; g.vframes = 1; g.frame = 0
static var _marks := {}
static func _mark(kind: String) -> Texture2D:
	## The small shapes some of what moves in the air is made of, a pixel at a time.
	if _marks.has(kind): return _marks[kind]
	var rows: Array = {"wind": ["..............#######", "#############......."], "zap": ["..#", ".#.", "###", ".#.", "#.."], "note": ["..##.", "..#.#", "..#..", "###..", "###.."], "glint": ["..#..", "..#..", "##+##", "..#..", "..#.."]}[kind]
	var img := Image.create((rows[0] as String).length(), rows.size(), false, Image.FORMAT_RGBA8)
	for y in rows.size(): for x in (rows[y] as String).length(): if rows[y][x] != ".": img.set_pixel(x, y, Color.WHITE)
	_marks[kind] = ImageTexture.create_from_image(img); return _marks[kind]
