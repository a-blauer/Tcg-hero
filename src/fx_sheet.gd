class_name FxSheet
extends Node2D
## 1.7.0: plays one drawn effect from assets/fx/fx2.png (made by art_src/art170_fx.py): an explosion, a shockwave, crystals, brambles,
## a claw's rips... The sheet holds only six steps of brightness; the colours come from a palette ramp given here ("fire", "ice",
## "leaf", or the ramp nearest a colour), so one drawing serves every element. Whole pixels, never turned or stretched: an effect with
## a direction is drawn at sixteen angles and the nearest is shown.

const SHADER := "shader_type canvas_item;
uniform vec4 ramp[7]; uniform float thin = 1.0;
void fragment() {
	vec4 t = texture(TEXTURE, UV); int i = int(floor(t.r * 255.0 / 40.0 + 0.5));
	COLOR = vec4(ramp[clamp(i, 0, 6)].rgb, step(0.5, t.a) * thin * COLOR.a);
}"
## The ramp each element's blows are drawn in.
const RAMPS := {"fire": "fire", "frost": "ice", "storm": "magic_gold", "water": "magic_blue", "nature": "magic_green", "crystal": "magic_pink", "shadow": "magic_violet"}
const WAVES := [16, 20, 24, 30, 34, 44, 50, 58, 72, 96]
const FROSTS := [24, 34, 54, 62, 72]
static var _tex: Texture2D
static var _at := {}
static var _mats := {}
static var _code: Shader

var fx := ""
var world = null              # given a world, it holds still through a blow's stop, as its other effects do
var t := 0.0
var fps := 0.0
var hold := 0.0               # how long to keep on with a held or looping effect before its last frames
var loop_a := -1              # a looping effect goes round between these frames until `hold` is up
var loop_b := -1
var angle := 0                # which of its sixteen angles
var flip := false
var rev := false              # played last frame to first
var back := false             # a looping effect goes out by the way it came: its first frames, backwards
var clip := 0                 # 1: only what lies behind the spot it is at (drawn under the figures), 2: only what lies in front
var follow: Node2D = null     # it keeps to this node
var off := Vector2.ZERO
var frame := -1

static func info(nm: String) -> Array:
	if _at.is_empty(): _at = JSON.parse_string(FileAccess.get_file_as_string("res://data/fx2.json")); _tex = load("res://assets/fx/fx2.png")
	return _at.get(nm, [])

static func mat(ramp: String, thin := 1.0) -> ShaderMaterial:
	var key := "%s|%.2f" % [ramp, thin]
	if _mats.has(key): return _mats[key]
	if _code == null: _code = Shader.new(); _code.code = SHADER
	var r := FxDraw.ramp(ramp); var cols := PackedColorArray([r[0]])
	for i in 6: cols.append(r[clampi(int(roundf(i / 5.0 * (r.size() - 1))), 0, r.size() - 1)])
	var m := ShaderMaterial.new(); m.shader = _code; m.set_shader_parameter("ramp", cols); m.set_shader_parameter("thin", thin); _mats[key] = m; return m

static func play(parent: Node, nm: String, pos: Vector2, ramp: String, cfg := {}) -> FxSheet:
	## Start an effect. cfg: fps, hold, loop_a, loop_b, dir (a Vector2, for the ones with angles), flip, thin (see-through), follow, off, world, z.
	var I := info(nm); var s := FxSheet.new(); s.fx = nm; s.position = pos; s.fps = float(cfg.get("fps", I[4])); s.material = mat(ramp, float(cfg.get("thin", 1.0)))
	for k in ["hold", "loop_a", "loop_b", "flip", "follow", "off", "world", "rev", "back", "clip"]:
		if cfg.has(k): s.set(k, cfg[k])
	if cfg.has("dir"): s.angle = posmod(int(roundf((cfg.dir as Vector2).angle() / TAU * int(I[7]))), int(I[7]))
	if cfg.has("z"): s.z_index = int(cfg.z)
	if cfg.has("wait"): s.t = -float(cfg.wait)
	if Net.live():                                                    # 1.9.0: the others who are here see it too
		var w = Net.world()
		if w != null and (parent == w.fx_root or parent == w.floor_fx): Net.show("play", pos, ["fx" if parent == w.fx_root else "floor", nm, ramp, NetShow.clean(cfg)])
	parent.add_child(s); return s

static func nearest(sizes: Array, r: float) -> int:
	var best: int = sizes[0]
	for q in sizes: if absf(q - r) < absf(best - r): best = q
	return best
static func wave(parent: Node, pos: Vector2, r: float, ramp: String, cfg := {}) -> FxSheet: return play(parent, "wave_%d" % nearest(WAVES, r), pos, ramp, cfg)

func _process(dt: float) -> void:
	if world != null and is_instance_valid(world) and world.freeze > 0.0: dt *= 0.3
	t += dt
	if follow != null:
		if not is_instance_valid(follow): queue_free(); return
		position = follow.position + off
	var n := int(info(fx)[3]); var f := int(floorf(t * fps))
	if loop_a >= 0 and f > loop_b:                                    # round and round until its time is up, then on to the end
		var one := loop_b - loop_a + 1; var end := hold - (loop_a if back else n - 1 - loop_b) / fps
		if t < end: f = loop_a + posmod(f - loop_a, one)
		elif back:
			f = loop_a - 1 - int((t - end) * fps)
			if f < 0: queue_free(); return
		else: f = loop_b + 1 + int((t - end) * fps)
	if f >= n: queue_free(); return
	if rev and f >= 0: f = n - 1 - f
	if f != frame: frame = f; queue_redraw()

func _draw() -> void:
	if frame < 0: return
	var I := info(fx); var w := int(I[1]); var h := int(I[2]); var k := frame + angle * int(I[3]); var per := int(I[6])
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self)
	var foot := int(I[5]); var y0 := foot if clip == 2 else 0; var y1 := foot if clip == 1 else h
	var dst := Rect2(-w / 2, y0 - foot, w, y1 - y0)
	if flip: dst = Rect2(-w / 2, y0 - foot, -w, y1 - y0)      # (a negative width mirrors a picture where it stands)
	draw_texture_rect_region(_tex, dst, Rect2((k % per) * w, int(I[0]) + (k / per) * h + y0, w, y1 - y0))

# ------------------------------------------------------------------ what each element does to the ground it strikes
static func both(world_, nm: String, pos: Vector2, ramp: String, cfg := {}) -> void:
	## An effect people can stand inside: its far half is drawn beneath the figures and its near half over them.
	var a: Dictionary = cfg.duplicate(); a["clip"] = 1; play(world_.floor_fx, nm, pos, ramp, a)
	var b: Dictionary = cfg.duplicate(); b["clip"] = 2; play(world_.fx_root, nm, pos, ramp, b)

static func spots(r: float, each: float, most: int, seed_v: int) -> Array:
	## Places spread over a circle, a little uneven: enough to fill it and no more.
	var out := []; var rng := RandomNumberGenerator.new(); rng.seed = seed_v
	var rings := maxi(1, int(r / each))
	for q in rings:
		var rr := r * (q + 0.62) / rings; var n := maxi(1 if rr < 6.0 else 3, int(TAU * rr / each))
		for i in n: out.append(Vector2.RIGHT.rotated((i + rng.randf() * 0.5 + q * 0.4) * TAU / n) * rr * rng.randf_range(0.9, 1.04))
	while out.size() > most: out.remove_at(rng.randi() % out.size())
	return out

static func stand(world_, nm: String, pos: Vector2, ramp: String, cfg := {}) -> FxSheet:
	## Something that stands up out of the ground: behind the hero if it is behind them, before them if not.
	var behind: bool = world_.player == null or pos.y < world_.player.position.y
	return play(world_.floor_fx if behind else world_.fx_root, nm, pos, ramp, cfg)

static func blast(world_, pos: Vector2, r: float, el: String) -> void:
	## A patch of ground going off, by element.
	Net.show("blast", pos, [r, el]); Net.hushed += 1; _blast(world_, pos, r, el); Net.hushed -= 1
static func _blast(world_, pos: Vector2, r: float, el: String) -> void:
	var w0 := {"world": world_}; var seed_v := int(pos.x * 7.0 + pos.y * 13.0); var col := {"fire": "fire", "frost": "ice", "storm": "magic_gold", "water": "crystal_blue", "nature": "leaf", "crystal": "magic_pink", "shadow": "magic_violet"}.get(el, "") as String
	match el:
		"fire":
			both(world_, "wave_%d" % nearest(WAVES, r), pos, "fire", w0)
			for p in ([Vector2.ZERO] if r < 40.0 else spots(r * 0.8, 30.0, 6, seed_v)):
				var nm := "boom_s" if r < 24.0 else "boom"; var d: float = p.length() / 260.0
				play(world_.fx_root, nm + "_smoke", pos + p + Vector2(0, -8), "soot", {"wait": d, "thin": 0.85}); play(world_.fx_root, nm, pos + p + Vector2(0, -5), "fire", {"wait": d, "world": world_})
		"frost", "crystal":
			if el == "frost": play(world_.floor_fx, "frost_%d" % nearest(FROSTS, r), pos, "ice", w0)
			else: both(world_, "wave_%d" % nearest(WAVES, r), pos, col, w0)
			for p in spots(r * 0.86, 17.0, 14, seed_v): stand(world_, "spike_%d" % (randi() % 4), pos + p, "ice" if el == "frost" else "crystal_pink", {"wait": p.length() / 420.0, "flip": randf() < 0.5})
		"nature":
			both(world_, "wave_%d" % nearest(WAVES, r), pos, "leaf", w0)
			for p in spots(r * 0.82, 18.0, 10, seed_v): stand(world_, "vine_%d" % (randi() % 5), pos + p, "leaf", {"wait": p.length() / 420.0, "flip": randf() < 0.5, "loop_a": 6, "loop_b": 12, "hold": 0.8, "back": true, "fps": 20.0})
		"storm":
			play(world_.fx_root, "bolt_%d" % (randi() % 2), pos, "magic_gold", w0); both(world_, "wave_%d" % nearest(WAVES, r), pos, "magic_gold", w0)
			FxDraw.flash(world_.fx_root, pos + Vector2(0, -10), FxDraw.c("magic_gold", 4), 1.2, 0.25, 1.2)
		"slime":                                                         # 1.13.2: a great weight of jelly coming down: gobs of it thrown up all round the edge
			both(world_, "wave_%d" % nearest(WAVES, r), pos, "goo", w0)
			for i in (3 if r < 26.0 else 7): var a := i * TAU / (3.0 if r < 26.0 else 7.0) + 0.3; stand(world_, "splat", pos + Vector2(cos(a), sin(a) * 0.72) * r * 0.92, "goo", {"wait": 0.02 * (i % 3), "flip": cos(a) < 0.0})
		"web":                                                           # 1.18.0: threads whip up out of the ground and fall slack
			both(world_, "wave_%d" % nearest(WAVES, r), pos, "snow", w0); play(world_.fx_root, "dust_big" if r > 26.0 else "dust", pos + Vector2(0, 2), FxDraw.ground_ramp(world_, pos))
			for p in spots(r * 0.82, 20.0, 7, seed_v): stand(world_, "vine_%d" % (randi() % 5), pos + p, "snow", {"wait": p.length() / 420.0, "flip": randf() < 0.5, "back": true, "fps": 24.0})
		"water":
			both(world_, "wave_%d" % nearest(WAVES, r), pos, "crystal_blue", w0)
			for p in ([Vector2.ZERO] if r < 34.0 else spots(r * 0.7, 26.0, 6, seed_v)): play(world_.fx_root, "splat", pos + p, "crystal_blue", {"wait": p.length() / 380.0, "flip": randf() < 0.5})
		"shadow":
			both(world_, "wave_%d" % nearest(WAVES, r), pos, "magic_violet", w0)
			for p in spots(r * 0.7, 22.0, 6, seed_v): stand(world_, "soul", pos + p, "magic_violet", {"wait": p.length() / 420.0 + randf() * 0.08, "fps": 26.0, "flip": randf() < 0.5})
		_:
			var g := FxDraw.ground_ramp(world_, pos); both(world_, "wave_%d" % nearest(WAVES, r), pos, g, w0); play(world_.fx_root, "dust_big" if r > 26.0 else "dust", pos + Vector2(0, 2), g)

## 1.22.0: how far ahead of its middle each stroke is drawn, and how far _blow moves it: so a stroke can be laid with its outer edge where the blow ends.
const EDGE := {"slash": [27.0, -8.0], "slash_big": [43.0, -8.0], "claw": [14.0, 3.0], "stab": [27.0, 3.0], "bite": [21.0, 5.0], "splat": [21.0, 8.0], "fist": [15.0, 6.0], "crit": [18.0, 6.0]}
static func swing(world_, how: String, from: Vector2, dir: Vector2, far: float, el: String, big := false) -> void:
	## An enemy's blow that reaches `far` from where it stands: what is drawn is what it hits.
	var k := how if EDGE.has(how) else "slash"
	if big and k == "slash": k = "slash_big"
	elif big and k == "fist": k = "crit"
	blow(world_, how, from + dir * (far - float(EDGE[k][0]) - float(EDGE[k][1])), dir, el, big)

static func blow(world_, how: String, pos: Vector2, dir: Vector2, el: String, big := false) -> void:
	## An enemy's blow, by how it strikes: claws, jaws, a point, a blade, a fist.
	Net.show("blow", pos, [how, dir, el, big]); Net.hushed += 1; _blow(world_, how, pos, dir, el, big); Net.hushed -= 1
static func _blow(world_, how: String, pos: Vector2, dir: Vector2, el: String, big: bool) -> void:
	var ramp: String = RAMPS.get(el, "sand"); var c := {"dir": dir, "world": world_}
	match how:
		"bite": play(world_.fx_root, "bite", pos + dir * 5.0, "foam" if el in ["", "earth"] else ramp, {"world": world_})
		"claw": play(world_.fx_root, "claw", pos + dir * 3.0, ramp, c)
		"stab": play(world_.fx_root, "stab", pos + dir * 3.0, ramp, c)
		"fist":
			play(world_.fx_root, "crit" if big else "burst", pos + dir * 6.0, ramp, {"world": world_}); play(world_.floor_fx, "dust_big" if big else "dust", pos + dir * 8.0 + Vector2(0, 10), FxDraw.ground_ramp(world_, pos))
		"splat": play(world_.fx_root, "splat", pos + dir * 8.0 + Vector2(0, 6), ramp, {"flip": dir.x < 0.0})
		_: play(world_.fx_root, "slash_big" if big else "slash", pos - dir * 8.0, ramp, c)
