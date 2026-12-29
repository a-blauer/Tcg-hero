extends RefCounted
## 1.23.0: does a shot hit what you see it hit? Every enemy, wild creature and boss stands still, and is shot at from eight sides, at points on its picture and just off it, with
## each kind of shot there is. For every shot: did its picture touch the picture of the body (pixel for pixel), and was it a hit?
##   godot --headless --fixed-fps 60 --path . -- --peek --only=ext --file=$PWD/dev_tools/aim.gd      (lines beginning with HARV)
## env: AIM_IDS=foes|wild|bosses|all or a list   AIM_KINDS=bolt,arrow,...   AIM_FAR=84   AIM_LIST=1 (every creature by itself)   AIM_MELEE=1 (swings, too)
var masks := {}
func mask(c) -> Array:
	## What is opaque in the picture it stands in, and where that lies: [Image, the region's corner, where its top left is in the world, flipped, scale]
	var tex: Texture2D = c.spr.texture; var path := tex.resource_path
	if not masks.has(path): masks[path] = Image.load_from_file(ProjectSettings.globalize_path(path)); (masks[path] as Image).convert(Image.FORMAT_RGBA8)
	var r: Rect2 = c.spr.region_rect; var sc: Vector2 = c.spr.scale; return [masks[path], r, c.position + c.spr.position + (c.spr.offset - (r.size * 0.5 if c.spr.centered else Vector2.ZERO)) * sc, c.spr.flip_h, sc]
func solid(m: Array, at: Vector2) -> bool:
	var q: Vector2 = (at - (m[2] as Vector2)) / (m[4] as Vector2); var r: Rect2 = m[1]
	if q.x < 0.0 or q.y < 0.0 or q.x >= r.size.x or q.y >= r.size.y: return false
	if m[3]: q.x = r.size.x - 1.0 - q.x
	return (m[0] as Image).get_pixel(int(r.position.x + q.x), int(r.position.y + q.y)).a > 0.5
func points(m: Array) -> Array:
	var out := []; var r: Rect2 = m[1]
	for y in range(0, int(r.size.y), 2): for x in range(0, int(r.size.x), 2): var at: Vector2 = (m[2] as Vector2) + Vector2(x + 0.5, y + 0.5) * (m[4] as Vector2); if solid(m, at): out.append(at)
	return out
const TIP := {"arrow": 8.0, "bolt": 3.0, "orb": 5.0, "spark": 3.0, "axe": 7.0, "pellet": 1.0, "crossbow": 7.0, "ball": 5.0, "needle": 4.0, "blade": 9.0, "wave": 3.0, "skull": 5.0, "seed": 2.0, "flake": 4.0, "sunball": 6.0, "bigorb": 9.0, "heavybolt": 7.0}
const GIRTH := {"arrow": 1.0, "bolt": 3.0, "orb": 5.0, "spark": 3.0, "axe": 7.0, "pellet": 1.5, "crossbow": 1.0, "ball": 5.0, "needle": 1.0, "blade": 2.0, "wave": 10.0, "skull": 5.0, "seed": 1.5, "flake": 4.0, "sunball": 6.0, "bigorb": 9.0, "heavybolt": 1.0}
func fire(w, p, k: String, a: Vector2):
	var mz: Vector2 = p.position + Vector2(0, -10) + a * 12.0
	match k:
		"crossbow", "heavybolt":
			var had: Array = w.ents.get_children(); p._bolt(a, 1.0, false, k == "heavybolt")
			for n in w.ents.get_children(): if n is Projectile and not had.has(n): return n
			return null
		"arrow": return HeroShot.make(w, p, "arrow", mz, a * 380.0, {"coef": 1.0, "life": 0.6, "look": "arrow"})
		"axe": return HeroShot.make(w, p, "axe", mz, a * 300.0, {"coef": 1.0, "range": 120.0, "back": 0.5, "speed": 300.0, "strip": "actors/wr_axes_1"})
		"pellet": return HeroShot.make(w, p, "pellet", mz, a * 420.0, {"coef": 0.2, "life": 0.4})
		"bolt": return HeroShot.make(w, p, "bolt", mz, a * 330.0, {"coef": 1.0, "life": 0.6, "ramp": "magic_blue"})
		"orb": return HeroShot.make(w, p, "orb", mz, a * 260.0, {"coef": 1.0, "life": 0.7, "r": 30.0, "ramp": "fire", "size": 5.0})
		"bigorb": return HeroShot.make(w, p, "orb", mz, a * 150.0, {"coef": 1.0, "life": 1.15, "r": 54.0, "size": 9.0, "heavy": true, "ramp": "fire"})
		"spark": return HeroShot.make(w, p, "spark", mz, a * 280.0, {"coef": 1.0, "life": 0.7, "ramp": "magic_violet"})
		"ball": return HeroShot.make(w, p, "ball", mz, a * 330.0, {"coef": 1.0, "life": 0.7, "r": 40.0, "heavy": true})
		"needle": return HeroShot.make(w, p, "needle", mz, a * 400.0, {"coef": 1.0, "life": 0.5})
		"blade": return HeroShot.make(w, p, "blade", mz, a * 380.0, {"coef": 1.0, "life": 0.6})
		"skull": return HeroShot.make(w, p, "skull", mz, a * 240.0, {"coef": 1.0, "life": 0.8})
		"wave": return HeroShot.make(w, p, "wave", mz, a * 260.0, {"coef": 1.0, "life": 0.6, "size": 12.0, "pierce": true})
		"seed": return HeroShot.make(w, p, "seed", mz, a * 380.0, {"coef": 1.0, "life": 0.5})
		"flake": return HeroShot.make(w, p, "flake", mz, a * 280.0, {"coef": 1.0, "life": 0.7})
		"sunball": return HeroShot.make(w, p, "sunball", mz, a * 260.0, {"coef": 1.0, "life": 0.7, "r": 21.0, "ramp": "fire"})
	return null
func run(pk):
	var fs := GDScript.new(); fs.source_code = FileAccess.get_file_as_string("/tmp/fair.gd" if not FileAccess.file_exists("res://dev_tools/fair.gd") else "res://dev_tools/fair.gd"); fs.reload(); var F = fs.new()
	var w = pk.main.world; var p = w.player; seed(5); G.state.time = DB.DAY_LEN * 0.42; w.spawn_t = 99999.0; w.leave(); w.arrive("meadow"); w.weather = "clear"; w.weather_t = 99999.0; await pk.wait(0.4)
	var at: Vector2 = F.clear_spot(w, Vector2(640, w.zone_y0(0) + 250) * 16.0); p.position = at; w._limits(); w._update_chunks(true); await pk.wait(0.4)
	for y in range(-9, 10): for x in range(-9, 10): var i: int = (w.tile_of(at).y + y) * World.N + w.tile_of(at).x + x; w.prop_at.erase(i); w.solid[i] = 0
	var ids := []; var want := OS.get_environment("AIM_IDS") if OS.get_environment("AIM_IDS") != "" else "foes"
	for id in DB.species:
		var foe: bool = String(id).begins_with("foe_"); var boss: bool = String(id).begins_with("boss_")
		if (want in ["foes", "all"] and foe) or (want in ["wild", "all"] and not foe and not boss) or (want in ["bosses", "all"] and boss) or Array(want.split(",")).has(String(id)): ids.append(id)
	var kinds: Array = Array((OS.get_environment("AIM_KINDS") if OS.get_environment("AIM_KINDS") != "" else "crossbow,arrow,bolt,orb,spark,axe,pellet").split(",")); var far := float(OS.get_environment("AIM_FAR")) if OS.get_environment("AIM_FAR") != "" else 84.0
	var T := {}; var by := {}
	for k in kinds: T[k] = [0, 0, 0, 0]
	p.set_physics_process(false); w.set_physics_process(false)
	for id in ids:
		for cc in w.creatures: if is_instance_valid(cc): cc.free()
		w.creatures.clear(); p.position = at + Vector2(0, 60)
		var ins := G.make_inst(id, 3, 1.0); ins.v = 0; ins.mods = []; if String(id).begins_with("boss_"): ins["boss"] = true
		var c = w.spawn_creature(ins, at); c.position = at; c.set_physics_process(false); c.aggro = true; var row := [0, 0, 0, 0]
		for vw in [0, 1, 2]:
			c.view = vw; c.face = 1.0; c.state = Creature.S_CHASE; c.anim = 0.1; c.act = ""; c._look(0.0, false); var m := mask(c); var P := points(m)
			if P.is_empty(): continue
			var lo := Vector2(1e9, 1e9); var hi := -lo
			for q in P: lo = lo.min(q); hi = hi.max(q)
			for k in kinds:
				for i in 8:
					var from: Vector2 = Vector2(at.x, lerpf(at.y, (lo.y + hi.y) * 0.5, 0.3)) + Vector2.from_angle(i * TAU / 8.0 + 0.2) * (far + (hi.x - lo.x) * 0.25)
					for j in 4:                                       # high on the body, in its middle, low on it, and just off it
						var goal: Vector2 = P[randi() % P.size()] if j == 1 else Vector2.ZERO
						if j == 0: var up := P.filter(func(q): return q.y < lerpf(lo.y, hi.y, 0.3)); goal = up[randi() % up.size()]
						if j == 2: var dn := P.filter(func(q): return q.y > lerpf(lo.y, hi.y, 0.7)); goal = dn[randi() % dn.size()]
						p.position = from; p.dead = false; w.freeze = 0.0      # (a blow holds the picture still for a moment, and nothing here would let go of it)
						if j == 3: var a0: Vector2 = ((lo + hi) * 0.5 - (from + Vector2(0, -13))).normalized(); goal = (lo + hi) * 0.5 + a0.orthogonal() * ((hi - lo).length() * 0.5 + randf_range(2.0, 16.0)) * (1.0 if randf() < 0.5 else -1.0)
						var a: Vector2 = (goal - (from + Vector2(0, -13))).normalized(); p.aim = a; p.auto_aim = a; c.hp = 1e9; c.max_hp = 1e9; c.position = at; c.state = Creature.S_CHASE; c.kv = Vector2.ZERO; var s = fire(w, p, k, a)
						if s == null: continue
						s.set_physics_process(false); var touched := false; var near := 1e9; var tip := float(TIP.get(k, 3.0)); var g := float(GIRTH.get(k, 2.0)); var struck := false
						for f in 70:
							if not is_instance_valid(s) or s.is_queued_for_deletion() or (s is HeroShot and (s.gone or (k == "axe" and s.phase != 0))): break
							s._physics_process(1.0 / 60.0); struck = struck or c.hp < 1e9 - 0.5
							if not is_instance_valid(s): break
							var o: Vector2 = s.position + Vector2(0, -4); var v: Vector2 = s.vel.normalized()
							if not touched:
								for u in [-tip * 0.5, 0.0, tip * 0.5, tip]:
									for z in ([0.0] if g <= 1.0 else [-g * 0.7, 0.0, g * 0.7]): if solid(m, o + v * float(u) + v.orthogonal() * float(z)): touched = true
							if struck: break
						if not touched: for q in P: near = minf(near, absf((q - (from + Vector2(0, -14))).dot(a.orthogonal())) - g)
						var kind := (0 if struck else 1) if touched else ((2 if near > 4.0 else 0) if struck else 3)      # (what ends at the first touch has not been seen to overlap it yet: within four pixels of it is a hit)
						if kind in [1, 2] and OS.get_environment("AIM_SAY") != "": print("HARV   %s %s view %d %s: aimed at %s from %s, nearest %.1f" % [["", "went through", "hit all the same"][kind], id, vw, k, (goal - at).round(), (from - at).round(), near])
						if is_instance_valid(s): s.free()
						T[k][kind] += 1; row[kind] += 1
		by[id] = row
		if is_instance_valid(c): c.free()
		w.creatures.clear()
	var A := [0, 0, 0, 0]
	for k in kinds: for i in 4: A[i] += T[k][i]
	for k in kinds: print("HARV %-10s touched it: hit %d, went through %d (%.0f%%)   never came near: hit all the same %d, missed %d" % [k, T[k][0], T[k][1], 100.0 * T[k][1] / maxf(1.0, T[k][0] + T[k][1]), T[k][2], T[k][3]])
	print("HARV ALL        touched it: hit %d, went through %d (%.0f%%)   never came near: hit all the same %d (%.0f%%), missed %d" % [A[0], A[1], 100.0 * A[1] / maxf(1.0, A[0] + A[1]), A[2], 100.0 * A[2] / maxf(1.0, A[2] + A[3]), A[3]])
	if OS.get_environment("AIM_LIST") != "":
		var L := by.keys(); L.sort_custom(func(x, y): return float(by[x][1]) / maxf(1.0, by[x][0] + by[x][1]) > float(by[y][1]) / maxf(1.0, by[y][0] + by[y][1]))
		var out := ""; for id in L: out += "%s %d%% " % [String(id).trim_prefix("foe_"), int(100.0 * by[id][1] / maxf(1.0, by[id][0] + by[id][1]))]
		print("HARV went through, worst first: ", out)
	pk.get_tree().quit()
