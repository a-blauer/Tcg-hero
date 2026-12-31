class_name NetShow
extends RefCounted
## 1.9.0: everything seen and heard in one player's game is seen and heard by everyone who is there.
## While a game runs something of its own out in the world (its hero, the creatures it runs, the shop's trade: Net.air), the pictures and sounds that
## makes are noted down (Net.show, called from World.fx, puff, spray, number, FxSheet and Sfx) and sent to the others a few times a second. Here they
## are played again, where they happened. Anything every game already works out for itself (an ability's own drawing, the things that roll and fall
## underground, a creature's glitter) is hushed while it is made, so nothing is shown twice.

const LAYERS := ["fx", "floor"]

static func one(w, k: String, at: Vector2, a: Array, from: int) -> void:
	var pr: Dictionary = Net.peers.get(from, {}); var who = pr.get("node")
	Sfx.src = at
	match k:
		"fx": w.fx(String(a[0]), int(a[1]), at, float(a[2]), a[3], float(a[4]), float(a[5]))
		"puff": w.puff(at, mini(int(a[0]), 30), a[1], float(a[2]), float(a[3]))
		"spray": w.spray(at, a[0], mini(int(a[1]), 30), a[2], float(a[3]), float(a[4]))
		"num": w.number(at, String(a[0]).substr(0, 60), a[1], bool(a[2]))
		"play":
			var nm := String(a[1])
			if FxSheet.info(nm).is_empty(): return
			var cfg: Dictionary = (a[3] as Dictionary).duplicate(); cfg["world"] = w
			if cfg.has("fol"):
				var f = who if String(cfg.fol) == "hero" else Net.cre.get(String(cfg.fol)); cfg.erase("fol")
				if is_instance_valid(f): cfg["follow"] = f
			FxSheet.play(w.floor_fx if String(a[0]) == "floor" else w.fx_root, nm, at, String(a[2]), cfg)
		"blast": FxSheet.blast(w, at, float(a[0]), String(a[1]))
		"blow": FxSheet.blow(w, String(a[0]), at, a[1], String(a[2]), bool(a[3]))
		"sfx": Sfx.play(String(a[0]), clampf(float(a[1]), 0.0, 1.5), clampf(float(a[2]), 0.0, 0.6), clampf(float(a[3]), 0.4, 2.0) if a.size() > 3 and is_finite(float(a[3])) else 1.0)
		"shake":
			var d: float = w.player.position.distance_to(at)
			if d < 420.0: w.shake = maxf(w.shake, float(a[0]) * clampf(1.4 - d / 420.0, 0.0, 1.0))
		"toast":
			if not String(a[0]).begins_with(Net.my_name + " sold "): G.toast.emit(String(a[0]), String(a[1]))      # (you were told of your own sale when you made it)
		"news": G.news.emit(String(a[0]), String(a[1]))
		"csay":                                                       # 2.1.0: a customer in the host's shop says something
			var cs = Net.mirror.get(int(a[0])); if is_instance_valid(cs): Speech.after(w.fx_root, cs, String(a[1]).substr(0, 24), String(a[2]).substr(0, 120)).t = -clampf(float(a[3]), 0.0, 2.0) if a.size() > 3 and a[3] is float else 0.0
		"tip":
			if w.player.position.distance_to(at) < 260.0: G.tip(String(a[0]), String(a[1]))
		"struck":                                                     # someone's blow landed on it: it flashes and is knocked back for everyone
			var c = Net.cre.get(String(a[0]))
			if is_instance_valid(c) and c.puppet: c.flash = float(a[1]); c.recoil = float(a[2]); c.recoil_dir = float(a[3]); c.show_bar = 4.0
		"thing":                                                      # a burst or a patch of fire left on the ground: each game has its own, and each player is hurt by the one in theirs
			if String(a[0]) in ["blast", "flame"]: UnderThing.drop(w, String(a[0]), at, float(a[1]), a[2]).mine = false
		"grass":
			for lp in w.lurk_patches: if (lp.at as Vector2).distance_to(at) < 4.0: lp.shake(float(a[0]))
		"bolt":
			var p := Projectile.new(); p.world = w; p.friendly = true; p.shown = true; p.vel = a[0]; p.pierce = bool(a[1]); p.big = a.size() > 2 and bool(a[2]); p.position = at; p.tex = "actors/w_bolt"; w.ents.add_child(p)
		"hshot":                                                      # 1.12.0: what a bow, an axe, a cannon, a staff or a wand sends off
			if typeof(a[1]) == TYPE_VECTOR2 and (a[1] as Vector2).is_finite() and typeof(a[2]) == TYPE_DICTIONARY and is_instance_valid(who):
				var hs := HeroShot.make(w, who, String(a[0]), at, (a[1] as Vector2).limit_length(900.0), HeroShot.safe(a[2]), false)
				if hs != null and hs.kind == "mote": who.motes = who.motes.filter(func(m): return is_instance_valid(m) and not m.gone) + [hs]
		"hpatch":                                                     # 1.13.0: what one leaves on the ground, or calls down
			if typeof(a[1]) == TYPE_DICTIONARY and is_instance_valid(who): HeroPatch.make(w, who, String(a[0]), at, HeroPatch.safe(a[1]), false)
		"motes_go": if is_instance_valid(who): for m in who.motes: if is_instance_valid(m): m.send((a[0] as Vector2).normalized())
		"hbeam": HeroBeam.fire(w, at, a[0], float(a[1]), String(a[2]))
		"clear": Arms.clear_shots(w, at, clampf(float(a[0]), 0.0, 90.0))
		"bit": KnackBit._make(w, String(a[0]), at, a[1])
		"decoy": Decoy._put(w, at, clampf(float(a[0]), 0.0, 4.0), 1.0 if a[1] else 0.0, false, who if a.size() > 2 and bool(a[2]) and is_instance_valid(who) else null)
		"swing": if is_instance_valid(who): who.swing(a)
		"ghost": if is_instance_valid(who): who.after_image()
		"dfall", "dquake", "dbolt", "dblast":                              # what is dangerous under the shop (DigDanger.sight)
			if w.dig != null and w.dig.on() and w.dig.danger != null: w.dig.danger.sight(k, at, a)
		"dkeg": if w.dig != null and w.dig.on(): w.dig.mach.keg(Dig.t_of(at), true)
		"ending": w.hud.show_ending()
		"grand_end": w.hud.show_grand_ending()
		"relic": w.hud.find_relic(String(a[0]))
		"plans": Plans.found(w.hud, a[0])
		"ranked": Ranks.found(w.hud, int(a[0]))

static func clean(cfg: Dictionary) -> Dictionary:
	## An effect's settings, without what means nothing in another game: what it follows is sent as a name.
	var out := {}
	for k in cfg:
		if k == "world": continue
		if k == "follow":
			var f = cfg[k]
			if f is Player: out["fol"] = "hero"
			elif f is Creature: out["fol"] = f.net_id
			continue
		out[k] = cfg[k]
	return out

static func warn(e: Dictionary) -> Dictionary:
	## A warning on the ground as it is sent: without what only the game that runs it can use.
	var out := {}
	for k in e:
		if not (k in ["cb", "hit", "tick"]): out[k] = e[k]
	return out

static func inside(e: Dictionary, q: Vector2) -> bool:
	## Whether a spot lies in what is going off. A blow is worked out in the game that runs the creature, where the others stand a moment behind where they
	## really are: so whoever it seems to strike looks again, in their own game, and is only hurt if they are still in it there.
	var r: Vector2 = q - Vector2(e.pos)
	match String(e.get("kind", "")):
		"circle": return r.length() < float(e.r) + 3.0 and r.length() > float(e.get("r0", 0.0)) - 2.0
		"line": var a := r.dot(e.dir); return a > -4.0 and a < float(e.len) + 4.0 and absf(r.dot((e.dir as Vector2).orthogonal())) < float(e.w) + 4.0
		"beam": var b := r.dot(e.dir); return b > 0.0 and b < float(e.len) + 2.0 and absf(r.dot((e.dir as Vector2).orthogonal())) < float(e.w) + 6.0
		"cone": return r.length() < float(e.r) + 4.0 and (r.length() < 9.0 or absf((e.dir as Vector2).angle_to(r)) < float(e.half) + 0.06)
		"pool": return Vector2(r.x, r.y * 1.25).length() < float(e.r)
		"near": return r.length() < float(e.r)
	return true
