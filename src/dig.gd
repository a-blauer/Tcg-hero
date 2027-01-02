class_name Dig
extends Node2D
## The dig: the ground under the shop (its lie is worked out by DigGen). This holds it while it is being dug: what is still standing, what has been found,
## and the picture of it.
## The picture is drawn by one shader (GROUND) from two things: `map`, with a pixel for every tile (what it is made of, its floor, what is in it, how cracked
## it is), and for each piece of 16 x 16 tiles a `cover` that says where rock stands, to the pixel. Breaking a tile changes one pixel of the one and four small
## squares of the other, so it is there the same frame.
## Nothing in here grows back. A save keeps what has been dug, found, taken and built (keep), never the ground itself.

const T := 16
const W := DigGen.W
const H := DigGen.H
const X0 := 448                   # where it lies in the world's tiles
const Y0 := DB.OVER + DB.UNDER_WAS
const HP := [0, 2, 5, 4, 9, 999, 999, 3]      # blows to break a tile, by what it is made of, with the first pick; farther down it takes more (DigThemes.T.tough)
const BITE := [1.0, 2.0, 3.0, 4.5, 6.5]        # what a blow with each grade of tools counts for
const FALL := 40.0                # how tall a wall stands

const GROUND := "shader_type canvas_item;
uniform sampler2D cover : filter_nearest, repeat_disable;
uniform sampler2D map : filter_nearest, repeat_disable;
uniform sampler2D tops : filter_nearest, repeat_disable;
uniform sampler2D faces : filter_nearest, repeat_disable;
uniform sampler2D floors : filter_nearest, repeat_disable;
uniform sampler2D laid : filter_nearest, repeat_disable;
uniform vec3 w0; uniform vec3 w1; uniform vec3 w2; uniform vec3 w3;      // this layer's water, from deep to bright
uniform sampler2D stuffs : filter_nearest, repeat_disable;
uniform sampler2D cracks : filter_nearest, repeat_disable;
uniform sampler2D soft : filter_linear, repeat_enable;
uniform vec2 org = vec2(0.0);
uniform float top = 0.62;
uniform bool slimy = false;
const vec2 SIZE = vec2(384.0, 336.0);
float rock(vec2 px) { return texture(cover, (px + vec2(48.0)) / 352.0).r; }
vec4 at(vec2 w) { return texture(map, (floor(w / 16.0) + vec2(0.5)) / SIZE); }
int num(float v) { return int(v * 255.0 + 0.5); }
int same(int k, ivec4 s, vec4 v) { return int(1000.0 * ((s.x == k ? v.x : 0.0) + (s.y == k ? v.y : 0.0) + (s.z == k ? v.z : 0.0) + (s.w == k ? v.w : 0.0))); }
int most(ivec4 s, vec4 v, int skip) {                                                // of four tiles round a point, the kind that has the most of it: borders run smoothly between them, not along the squares
	int b = -1; int bv = -1;
	for (int i = 0; i < 4; i++) { int k = i == 0 ? s.x : (i == 1 ? s.y : (i == 2 ? s.z : s.w)); if (k == skip) { continue; } int n = same(k, s, v); if (n > bv) { bv = n; b = k; } }
	return b;
}
int kind(vec2 w, bool of_rock) {
	vec2 bend = (vec2(texture(soft, w / 135.0).r, texture(soft, w.yx / 142.0 + vec2(0.37)).r) - vec2(0.5)) * 17.0;
	vec2 q = floor(w + bend) / 16.0 - vec2(0.5); vec2 b = floor(q); vec2 f = q - b; vec2 o = b * 16.0 + vec2(8.0);
	vec4 a0 = at(o); vec4 a1 = at(o + vec2(16.0, 0.0)); vec4 a2 = at(o + vec2(0.0, 16.0)); vec4 a3 = at(o + vec2(16.0)); vec4 v = vec4((1.0 - f.x) * (1.0 - f.y), f.x * (1.0 - f.y), (1.0 - f.x) * f.y, f.x * f.y);
	return of_rock ? most(ivec4(num(a0.r), num(a1.r), num(a2.r), num(a3.r)), v, 0) : most(ivec4(num(a0.g), num(a1.g), num(a2.g), num(a3.g)), v, -1);
}
vec3 face(int m, float x, float y) { return texture(faces, vec2((mod(x, 128.0)) / 128.0, (float(m) * 40.0 + y + 0.5) / 320.0)).rgb; }
bool loose(int f) { return f < 6 || (f > 8 && f < 16); }                              // a floor that runs into the next one; the others are laid by hand, tile by tile
void fragment() {
	vec2 px = floor(UV * 256.0) + vec2(0.5); vec2 w = org + px; vec4 here = at(w); vec3 c;
	float tone = 0.86 + 0.28 * texture(soft, w / 900.0).r;
	if (rock(px) > 0.5) {
		int m = num(here.r);
		if (m == 0) { m = num(at(w + vec2(0.0, -9.0)).r); if (m == 0) { m = num(at(w + vec2(9.0, 0.0)).r); } if (m == 0) { m = num(at(w - vec2(9.0, 0.0)).r); } if (m == 0) { m = num(at(w + vec2(0.0, 9.0)).r); } }      // the rounded corner of the rock beside it
		if (m != 6) { int mj = kind(w, true); if (mj > 0 && mj != 6) { m = mj; } }      // one rock runs into the next; laid brick keeps to its squares
		float d = 99.0;
		for (int k = 1; k <= 5; k++) {
			float far = float(k) * 8.0;
			if (rock(px + vec2(0.0, far)) < 0.5) { for (int i = 7; i >= 0; i--) { if (rock(px + vec2(0.0, far - float(i))) < 0.5) { d = far - float(i); break; } } break; }
		}
		bool front = d <= 40.0; float e = 99.0; bool side = false;
		for (int i = 1; i <= 5; i++) {
			float fi = float(i);
			if (rock(px - vec2(0.0, fi)) < 0.5) { e = fi; break; }
			if (rock(px + vec2(fi, 0.0)) < 0.5 || rock(px - vec2(fi, 0.0)) < 0.5) { e = fi; side = true; break; }
		}
		if (front) {
			c = face(m, w.x, 40.0 - d);
			if (e <= 4.0 && !side) { c = face(m, w.x, e - 1.0); }                       // a wall thinner than it is tall: its lip lies where it ends
			if (side && e <= 1.0) { c *= 0.55; }
			c *= tone;
		} else {
			c = texture(tops, vec2((float(m) * 256.0 + mod(w.x, 256.0)) / 2048.0, mod(w.y, 256.0) / 256.0)).rgb * top * tone;
			if (e <= 5.0) { c = face(m, side ? w.y : w.x, 2.0) * (e <= 1.0 ? 0.38 : (e <= 2.0 ? 1.0 : (e <= 4.0 ? 0.80 : 0.5))); }
		}
		int s = num(here.b);
		if (s > 3) {
			vec2 q = mod(w, 16.0); vec4 t = texture(stuffs, vec2((float(s % 4) * 16.0 + q.x) / 64.0, (float(s / 4 - 1) * 16.0 + q.y) / 416.0));
			c = mix(c, t.rgb * (front ? 1.0 : 0.80), t.a);
		}
		int cr = num(here.a) % 8;
		if (cr > 0) { vec2 q = mod(w, 16.0); vec4 t = texture(cracks, vec2((mod(floor(w.x / 16.0) + floor(w.y / 16.0), 4.0) * 16.0 + q.x) / 64.0, (float(cr - 1) * 16.0 + q.y) / 48.0)); c = mix(c, t.rgb, t.a); }
	} else {
		int f = num(here.g); float line = 1.0;
		if (loose(f)) {
			int fj = kind(w, false); if (loose(fj)) { f = fj; }
			if (f != 0 && (f < 9 || f == 15)) { int fu = kind(w - vec2(0.0, 2.0), false); if ((fu < 6 || fu == 15) && fu != f) { line = 0.78; } }
		} else {                                                                     // laid by hand: a dark line round it, and its edge standing a little proud
			vec2 q = mod(w, 16.0);
			if ((q.y > 14.0 && num(at(w + vec2(0.0, 4.0)).g) != f) || (q.x < 1.0 && num(at(w - vec2(4.0, 0.0)).g) != f) || (q.x > 15.0 && num(at(w + vec2(4.0, 0.0)).g) != f) || (q.y < 1.0 && num(at(w - vec2(0.0, 4.0)).g) != f)) { line = 0.5; }
		}
		if (f > 8 && f < 15 && f != 13) {                                              // what flows or yawns: water, lava, mud, a chasm, a flood; and the bank it lies under
			float bank = 99.0; for (int i = 1; i <= 14; i++) { if (kind(w - vec2(0.0, float(i)), false) != f) { bank = float(i); break; } }
			bool rim = kind(w + vec2(0.0, 2.0), false) != f || kind(w + vec2(2.0, 0.0), false) != f || kind(w - vec2(2.0, 0.0), false) != f;
			if (f == 12) {                                                              // a chasm: the wall on its far side, going down into the dark
				c = bank <= 14.0 ? face(2, w.x, 6.0 + bank * 2.2) * (1.0 - bank / 15.0) * 0.9 : vec3(0.030, 0.024, 0.042) + 0.020 * step(0.62, texture(soft, (w + vec2(TIME * 3.0, 0.0)) / 260.0).r);
				if (rim && bank > 3.0) { c = vec3(0.10, 0.085, 0.12); }
				if (bank <= 1.0) { c = vec3(0.03, 0.02, 0.04); }
			} else {
				float sp = f == 10 ? 0.55 : (f == 11 ? 0.22 : 1.0);
				float a = texture(soft, (w + vec2(TIME * 5.0, TIME * 2.0) * sp) / 210.0).r * 0.6 + texture(soft, (w * vec2(1.0, 1.7) - vec2(TIME * 4.0, TIME * -3.0) * sp) / 130.0).r * 0.4;
				vec3 c0 = w0; vec3 c1 = w1; vec3 c2 = w2; vec3 c3 = w3;
				if (f == 10) { c0 = vec3(0.60, 0.13, 0.04); c1 = vec3(0.86, 0.27, 0.05); c2 = vec3(0.98, 0.49, 0.10); c3 = vec3(1.0, 0.82, 0.36); }
				if (f == 11) { c0 = vec3(0.17, 0.12, 0.08); c1 = vec3(0.22, 0.16, 0.10); c2 = vec3(0.28, 0.21, 0.13); c3 = vec3(0.38, 0.30, 0.19); }
				c = a > 0.62 ? c3 : (a > 0.53 ? c2 : (a > 0.40 ? c1 : c0));
				if (f == 14) { c = mix(texture(floors, vec2((mod(w.x, 256.0)) / 1792.0, mod(w.y, 256.0) / 256.0)).rgb * 0.7, c, 0.62); }
				else if (bank <= 4.0) { c = f == 10 ? vec3(0.13, 0.08, 0.09) * (bank <= 1.0 ? 1.6 : 1.0) : vec3(0.24, 0.16, 0.12) * (bank <= 1.0 ? 1.5 : 1.0); } else if (bank <= 5.0) { c = c3 * 1.12; }
				else if (rim) { c = f == 11 ? c2 : c3; }
			}
		} else if (loose(f)) {
			float q = f == 13 || f == 15 ? 6.0 : float(f);
			c = texture(floors, vec2((q * 256.0 + mod(w.x, 256.0)) / 1792.0, mod(w.y, 256.0) / 256.0)).rgb * line * tone;
			if (f == 5 && slimy) {                                                    // slime has got everywhere in the old chamber
				float a = texture(soft, w / 300.0 + vec2(0.2, 0.6)).r; float u = texture(soft, (w - vec2(0.0, 2.0)) / 300.0 + vec2(0.2, 0.6)).r; float hi = texture(soft, w / 90.0).r;
				if (a > 0.60) { c = u > 0.60 ? (hi > 0.62 ? vec3(0.34, 0.66, 0.44) : vec3(0.20, 0.49, 0.36)) : vec3(0.52, 0.86, 0.58); } else if (a > 0.585) { c *= 0.55; }
			}
		} else {
			float q = f < 9 ? float(f) - 6.0 : float(f) - 13.0; c = texture(laid, vec2((q * 256.0 + mod(w.x, 256.0)) / 4096.0, mod(w.y, 256.0) / 256.0)).rgb * line * tone;
		}
		float up = 99.0;
		for (int i = 1; i <= 12; i++) { if (rock(px - vec2(0.0, float(i))) > 0.5) { up = float(i); break; } }
		if (up <= 12.0) { c *= mix(0.40, 1.0, (up - 1.0) / 12.0); }
		if (rock(px + vec2(0.0, 2.0)) > 0.5 || rock(px + vec2(2.0, 0.0)) > 0.5 || rock(px - vec2(2.0, 0.0)) > 0.5) { c *= 0.62; }
		else if (rock(px + vec2(5.0, 0.0)) > 0.5 || rock(px - vec2(5.0, 0.0)) > 0.5) { c *= 0.84; }
	}
	COLOR = vec4(c, 1.0);
}"

var w: World
var gen: DigGen
var zone := {}
var map_img: Image; var map_tex: ImageTexture; var map_dirty := false
var pieces := {}                 # chunk -> {img, tex, dirty}
var known := PackedByteArray()   # a cavern's id -> 1 once it has been found
var hurt := {}                   # tile -> blows it has taken
var life: DigLife; var build: DigBuild; var loose := {}      # damaged cards lying about: which -> where
var sites: Array = []            # 2.4.0: the places where people live who attack you (DigSites)
var plain := false               # (tests: a layer as it is without them)
var map: DigMap                  # made the first time it is looked at
func chart() -> DigMap:
	if map == null and not away: map = DigMap.new(self)
	return map
var under := PackedByteArray()   # the floor as it was before you laid any
static var shader: Shader; static var blank: ImageTexture; static var soft: ImageTexture; static var edge: Image

static var below := false          # whether you are down there now (for the line at the left)
## ---- layers. One of them at a time is here; the others are only what G.state.dig says was done in them (st). lv: 0 the one under the shop, 11 the last, 12 the bottom
static var lv := 0
var th := {}                        # DigThemes of this layer
static func st_of(l: int) -> Dictionary:
	## What is kept of a layer: of the first in G.state.dig itself, as in the first tests, of the others under "layers".
	if l == 0: return G.state.dig
	var all: Dictionary = G.state.dig.get_or_add("layers", {})
	if not all.has(str(l)): all[str(l)] = fresh()
	return all[str(l)]
static func st() -> Dictionary: return st_of(lv)
static func fresh() -> Dictionary: return {"bits": "", "caves": [], "gone": {}, "took": {}, "floor": {}, "put": {}, "beds": {}, "v": 3}
static func pid(kind: String, tail: String) -> String: return "%s%s:%s" % [kind, "" if lv == 0 else str(lv), tail]      # the name of a place in G.state.poi: "dig:4:0", "camp3:12"
static func deep() -> int: return int(G.state.get("dig", {}).get("deep", 0))      # how far down the lift goes
func on() -> bool: return not away and not w.zone.is_empty() and String(w.zone.get("kind", "")) == "dig"      # (never on the way from one layer to another: nothing here can be asked anything then)

static func t_of(p: Vector2) -> Vector2i: return Vector2i(int(floor(p.x / T)) - X0, int(floor(p.y / T)) - Y0)
static func p_of(t: Vector2i) -> Vector2: return Vector2((t.x + X0) * T + 8, (t.y + Y0) * T + 8)
static func world_i(x: int, y: int) -> int: return (y + Y0) * World.N + x + X0
func has_chunk(k: Vector2i) -> bool: return k.y >= Y0 / 16 and k.x >= X0 / 16 and k.x < (X0 + W) / 16
func standing(x: int, y: int) -> bool:
	## Whether there is rock here, as far as anybody can see: a cavern nobody has found looks like rock.
	if x < 0 or y < 0 or x >= W or y >= H: return true
	var i := y * W + x; return int(gen.mat[i]) != DigGen.OPEN or known[int(gen.cav[i])] == 0

# ------------------------------------------------------------------ laying it out
func open(world: World) -> void:
	## Called once, as a save is opened: the first layer is laid out. (A save made far down: what was cut there goes back to its own layer.)
	w = world
	if not G.state.has("dig"): G.state["dig"] = fresh()
	elif int(G.state.dig.get("v", 1)) < 2:                              # a save from the first test: the caverns are laid out anew, larger and with fewer in them. What you dug and built stays
		G.state.dig.merge({"caves": [], "gone": {}, "took": {}, "v": 2}, true)
		for k in (G.state.poi as Dictionary).keys(): if String(k).begins_with("dig:") or String(k).begins_with("camp:") or String(k) == "kgate": G.state.poi.erase(k)
	if int(G.state.dig.get("v", 1)) < 4: _make_room()
	G.state.dig["v"] = 4; lv = int(G.state.dig.get("at", 0)); _put_by()
	lv = 0; G.state.dig["at"] = 0; _pictures(); prepare(0); install()

func _make_room() -> void:
	## A save from the first three tests: the lift stands beside the stairs now. Whatever was built there goes to the shop's stock.
	for nm in ["put", "beds", "floor"]:
		var all: Dictionary = G.state.dig.get(nm, {})
		for k in all.keys():
			var x := int(k) % W - DigGen.MID.x; var y := int(k) / W - DigGen.MID.y
			if x < (1 if nm == "beds" else 2) or x > 6 or y < -5 or y > -4: continue
			var id := "bed" if nm == "beds" else (String(all[k]) if nm == "put" else String(DigBuild.FLOORS.find_key(int(all[k])))); var c: Dictionary = DigBuild.kind_of(id).get("cost", {})
			for m in c: G.add(String(m), int(c[m]))
			all.erase(k)
static func few(what: Variant) -> bool: return posmod(hash([int(G.state.seed), what, "few"]), 3) == 0      # one in three, always the same ones
static func few_cards(g: DigGen, l: int) -> void:
	## 2.3.0 ("Damaged cards are found too often in zones"): a layer had about 140 of them: 35 in the rock, 15 lying about and 90 in its chests. One in three of those in the rock and of those
	## lying about is left (and all in the rock near the landing, there are three or four), and only some chests hold one (DigLife.open_chest): about 35 in all. Nothing that DigGen draws lots for changes.
	var st_ = g.stuff
	for i in st_.size(): if int(st_[i]) == DigGen.CARD and Vector2(i % W - DigGen.MID.x, i / W - DigGen.MID.y).length() > 40.0 and not few([l, i]): g.stuff[i] = 0
func prepare(l: int) -> void:
	## Works out a layer: how it lies, what stands in it, what has been done there, and its map and its shade. Touches nothing of the world, so that it can be done aside while the lift is on its way (DigLift).
	lv = l; th = DigThemes.of(l); gen = DigGen.new().make(int(G.state.seed), l); few_cards(gen, l); known = PackedByteArray(); known.resize(256); known.fill(0); known[0] = 1; bits = PackedByteArray(); hurt = {}; fill = {}; dug = 0; loose = {}; map = null; map_dirty = false; depth = PackedByteArray()
	for id in st().caves: if int(id) <= gen.caves.size(): gen.caves[int(id) - 1].known = true
	for c in gen.caves: known[int(c.id)] = 1 if c.known else 0
	DigRooms.furnish(self); DigSites.lay(self); under = gen.floor_.duplicate(); _recall(); DigSites.crossed(self); danger = DigDanger.new(); danger.lay(self)
	map_img = Image.create(W, H, false, Image.FORMAT_RGBA8)
	for y in H:
		for x in W: _dot(x, y)
	_shade_all()
func install() -> void:
	## And here it takes its place in the world.
	var last := lv >= DigThemes.LAST; var zb := gen.z if not last else "crystal"; var b := World.ALLB.find(zb); var gi: Dictionary = w.gi; var gz := gen.z
	var green := int(gi.get({"coast": "sand"}.get(gz, gz), gi.ruin_floor)); var own := int(gi.get({"desert": "sand", "coast": "sand", "tundra": "ice", "forest": "planks"}.get(gz, "soil"), gi.soil)); var rug := int(gi.get("rug", gi.planks))
	ids = [int(gi.get({"desert": "desert", "coast": "sand", "tundra": "tundra"}.get(gz, "soil"), gi.soil)), gi.cave_floor, green, gi.path, gi.swamp if gz in ["meadow", "swamp"] else gi.cave_floor, gi.ruin_floor, gi.planks, gi.tile, gi.soil, 0, 0, gi.swamp, 0, int(gi.get("ice", gi.cave_floor)), gi.swamp, own,
		gi.tile, gi.tile, gi.tile, gi.tile, rug, rug, rug, gi.meadow, gi.planks, gi.planks, gi.cave_floor, gi.planks, gi.tile, gi.tile, gi.tile, gi.tile]
	zone = {"slot": -7, "kind": "dig", "biome": zb, "poi": -7, "rect": Rect2i(X0, Y0, W, H), "level": DigThemes.level(lv), "pois": [], "entry": Vector2i(X0 + DigGen.MID.x, Y0 + DigGen.MID.y - 3), "name": DigThemes.name_of(lv)}
	for y in H:
		var j := (y + Y0) * World.N + X0
		for x in W:
			var i := y * W + x; var f := int(gen.floor_[i]); w.ground[j + x] = int(ids[f]); w.biome[j + x] = b; w.solid[j + x] = 1 if int(gen.mat[i]) != DigGen.OPEN or DigGen.wet(f) else 0
	for cy in range(Y0 / 16, (Y0 + H) / 16):
		for cx in range(X0 / 16, (X0 + W) / 16): w.cgen[cy * World.CW + cx] = 1
	for k in st().get("cut", {}): w.harvested[int(k)] = int(st().cut[k])      # what was felled here stays felled
	map_tex = ImageTexture.create_from_image(map_img); shade_tex = ImageTexture.create_from_image(shade_img); shade_dirty = false; runs_in.clear()
	for q in shades: if is_instance_valid(q): (q as Sprite2D).texture = shade_tex
	if mark == null: mark = DigMark.new()
	mark.dig = self; build = DigBuild.new(); life = DigLife.new(); mach = DigMachines.new(); build.mach = mach; rails = DigRails.new(); build.setup(self); add_child(rails); rails.setup(self); add_child(life); life.setup(self); add_child(build); add_child(mach); mach.setup(self); add_child(danger); danger.start()
var ids: Array = []                 # what a floor of ours is to the rest of the game (footsteps and the like)
var danger: DigDanger               # what is dangerous about this layer
var mach: DigMachines               # what you built that works by itself
var rails: DigRails                 # rails, and the carts on them
var fill := {}                      # tiles that were dug and are full again: sand that ran in, lava that set, a wall you built

func _put_by() -> void:
	## A save from the first tests: what was cut and chipped down here was written down with everything cut above ground. It goes with the layer it belongs to (World.ledger).
	for nm in ["cut", "chips"]:
		var all: Dictionary = G.state.get(nm, {}); var mine: Dictionary = st().get_or_add(nm, {})
		for k in all.keys():
			if ours(int(k)): mine[k] = all[k]; all.erase(k)
static func ours(i: int) -> bool: var y := i / World.N - Y0; var x := i % World.N - X0; return y >= 0 and y < H and x >= 0 and x < W
func leave() -> void:
	## The layer you were in is put away.
	keep(); build.close(); rails.leave(); life.clear(); w._clear_live(); danger.stop()
	for k in w.chunks.keys(): if has_chunk(k): w._drop_chunk(k)
	for k in w.chunk_props.keys(): if has_chunk(k): w.chunk_props.erase(k)
	for q in [w.prop_at, w.once, w.harvested, w.nudges, w.scenery]:
		for i in q.keys(): if ours(int(i)): q.erase(i)
	pieces.clear()
	mach.leave()
	for n in [life, build, danger, mach, rails]: if is_instance_valid(n): n.queue_free()
func turn_to(l: int) -> void:
	## Another layer takes this one's place, all at once. (The lift does the same in three steps: leave, prepare on the side, settle.)
	leave(); prepare(l); settle()
func settle() -> void: G.state.dig["at"] = lv; install(); caught_up.call_deferred()

func _dot(x: int, y: int) -> void:
	## One tile of the map the shader reads.
	var i := y * W + x; var m := int(gen.mat[i]); var s := int(gen.stuff[i]); var open_ := m == DigGen.OPEN
	if open_ and known[int(gen.cav[i])] == 0: m = maxi(1, int(gen.was[i]))
	var cr := 0
	if hurt.has(i): cr = clampi(ceili(3.0 * float(hurt[i]) / hp_of(m)), 1, 3)
	var f := int(gen.floor_[i])
	if danger != null and danger.over.has(i): f = int(danger.over[i])      # what has run in lies over the floor
	map_img.set_pixel(x, y, Color8(m, f, (s * 4 + (x * 7 + y * 13) % 4) if s > 0 and not open_ else 0, cr))
func hp_of(m: int) -> float: return float(HP[m]) * float(th.tough) if m < 5 or m == DigGen.OWN else 999.0

static func _pictures() -> void:
	if shader != null: return
	shader = Shader.new(); shader.code = GROUND
	blank = ImageTexture.create_from_image(Image.create(256, 256, false, Image.FORMAT_L8))
	var n := FastNoiseLite.new(); n.seed = 5; n.frequency = 0.03; n.fractal_octaves = 2; var sm := n.get_seamless_image(128, 128); sm.convert(Image.FORMAT_L8); soft = ImageTexture.create_from_image(sm)
	var src: Image = DB.t("world/masks_fill").get_image(); src.convert(Image.FORMAT_RGBA8); edge = Image.create(256, 64, false, Image.FORMAT_L8)
	for y in 64:
		for x in 256: edge.set_pixel(x, y, Color.WHITE if src.get_pixel(x, y).a > 0.5 else Color.BLACK)

# ------------------------------------------------------------------ the picture
const WATER := {"": ["144d69", "1f637d", "338599", "6bbdc7"], "coast": ["0f3f66", "1b5f8f", "2f86b4", "7fd0e0"], "forest": ["123d42", "1c5553", "2f7568", "78b496"], "fungal": ["0f3a4c", "155a66", "1f8c8a", "6ff0d8"], "crystal": ["2a2a72", "3f45a0", "6470d0", "b0c0ff"], "tundra": ["1d4a78", "2f6ea0", "5a9cc8", "c4ecff"], "swamp": ["20301e", "2c4426", "405a30", "7c8f50"]}      # still water, from deep to bright
func bake(k: Vector2i) -> void:
	## One piece of the ground, and whatever stands on it.
	if not w.chunks.has(k): return
	var im := Image.create(352, 352, false, Image.FORMAT_L8); var x0 := k.x * 16 - X0 - 3; var y0 := k.y * 16 - Y0 - 3
	for j in range(-1, 22):
		for i in range(-1, 22): _cell(im, i, j, x0, y0)
	var tex := ImageTexture.create_from_image(im); pieces[k] = {"img": im, "tex": tex, "dirty": false}
	var m := ShaderMaterial.new(); m.shader = shader; m.set_shader_parameter("cover", tex); m.set_shader_parameter("map", map_tex); m.set_shader_parameter("soft", soft); m.set_shader_parameter("org", Vector2(k.x * 256 - X0 * T, k.y * 256 - Y0 * T))
	for q in ["tops", "faces", "floors"]: m.set_shader_parameter(q, DB.t("dig/%s_%s" % [gen.z, q]))
	for q in ["cracks", "laid", "stuffs"]: m.set_shader_parameter(q, DB.t("dig/" + q))
	var wa: Array = WATER.get(gen.z, WATER[""])
	for q in 4: var wc: Color = Color(String(wa[q])); m.set_shader_parameter("w%d" % q, Vector3(wc.r, wc.g, wc.b))
	m.set_shader_parameter("slimy", lv == 0)
	# The shader works a good deal for every pixel, so each piece is drawn once, into a picture of its own at its own size, and again only when something in it
	# has changed; still water is the only thing in it that moves.
	var vp := SubViewport.new(); vp.size = Vector2i(256, 256); vp.disable_3d = true; vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if _wet(k) else SubViewport.UPDATE_ONCE
	var inn := Sprite2D.new(); inn.centered = false; inn.texture = blank; inn.material = m; vp.add_child(inn); w.ground_root.add_child(vp); w.chunks[k].nodes.append(vp); pieces[k]["vp"] = vp
	var sp := Sprite2D.new(); sp.centered = false; sp.texture = vp.get_texture(); sp.position = Vector2(k * 256); w.ground_root.add_child(sp); w.chunks[k].sprite = sp
	if not w.chunk_props.has(k): w.chunk_props[k] = life.props_in(k)
	for p in w.chunk_props[k]:
		if not p.alive: continue
		var n0: int = w.chunks[k].nodes.size(); w._spawn_prop(k, p); dress(p)
		if p.has("put"): p["bits"] = w.chunks[k].nodes.slice(n0)      # (what you put up yourself can be taken down again)
	build.beds_in(k)

func _cell(im: Image, i: int, j: int, x0: int, y0: int) -> void:
	## The square between four tiles: which of them are rock says which of the sixteen shapes it is.
	var c := (1 if standing(x0 + i, y0 + j) else 0) | (2 if standing(x0 + i + 1, y0 + j) else 0) | (4 if standing(x0 + i, y0 + j + 1) else 0) | (8 if standing(x0 + i + 1, y0 + j + 1) else 0)
	im.blit_rect(edge, Rect2i(c * 16, posmod((x0 + i) * 7 + (y0 + j) * 13, 4) * 16, 16, 16), Vector2i(i * 16 + 8, j * 16 + 8))

func dropped(k: Vector2i) -> void: pieces.erase(k)
const FLAT := ["dig_pit", "dig_pit_slate", "grave_open", "furrow1", "furrow4", "in2_rug", "corral"]
func dress(p: Dictionary) -> void:
	## A piece of the caverns, once it stands there: moved to where somebody put it by hand, and with a shadow under its foot so that it stands on the ground.
	if p.get("node") == null or not is_instance_valid(p.node): return
	var i: int = p.ty * World.N + p.tx; var s: Sprite2D = p.node; var m: Dictionary = DB.props[p.id]
	if life != null and life.nudge.has(i): var nd: Array = life.nudge[i]; s.position += nd[0]; s.flip_h = nd[1]
	if (String(p.id).begins_with("rug_") or FLAT.has(String(p.id))): s.z_index = -6      # (it lies under everybody's feet)
	if String(p.id).begins_with("clump_") or String(p.id).begins_with("tree_"): s.flip_h = absi(hash([p.tx, p.ty])) % 2 == 0
	if int(m.w) >= 12 and not m.get("wild", {}).has("lies") and (bool(m.solid) or String(p.id).begins_with("tree_")): var sh := Looks.shadow(int(clampf(float(m.w) * 0.72, 10.0, 60.0)), int(clampf(float(m.w) * 0.16, 4.0, 11.0))); sh.show_behind_parent = true; s.add_child(sh)
func _wet(k: Vector2i) -> bool:
	## Whether there is water in this piece that can be seen.
	for y in range(maxi(0, k.y * 16 - Y0), mini(H, k.y * 16 - Y0 + 16)):
		for x in range(maxi(0, k.x * 16 - X0), mini(W, k.x * 16 - X0 + 16)): if _moves(y * W + x) and not standing(x, y): return true
	return false
func _moves(i: int) -> bool: var f := int(danger.over.get(i, gen.floor_[i])); return f >= DigGen.F_WATER and f <= DigGen.F_FLOOD and f != DigGen.F_ICE
func _again(x: int, y: int) -> void:
	## Something about this tile has changed: every piece that shows it, or the face of the wall it is in, is drawn again.
	for cy in range((y + Y0 - 3) >> 4, ((y + Y0 + 3) >> 4) + 1):
		for cx in range((x + X0 - 2) >> 4, ((x + X0 + 2) >> 4) + 1): if pieces.has(Vector2i(cx, cy)): pieces[Vector2i(cx, cy)]["again"] = true

func _changed(x: int, y: int) -> void:
	## A tile is not what it was: the map, and every piece near enough to show it.
	_dot(x, y); map_dirty = true; _again(x, y); var i := world_i(x, y)
	if map != null and not standing(x, y): map.touch(x, y)
	w.solid[i] = (w.solid[i] & ~1) | (1 if int(gen.mat[y * W + x]) != DigGen.OPEN or DigGen.wet(int(gen.floor_[y * W + x])) else 0)
	for cy in range((y + Y0 - 4) >> 4, ((y + Y0 + 4) >> 4) + 1):
		for cx in range((x + X0 - 4) >> 4, ((x + X0 + 4) >> 4) + 1):
			var k := Vector2i(cx, cy)
			if not pieces.has(k): continue
			var x0 := cx * 16 - X0 - 3; var y0 := cy * 16 - Y0 - 3; var p: Dictionary = pieces[k]
			for j in [y - y0 - 1, y - y0]:
				for i2 in [x - x0 - 1, x - x0]:
					if i2 >= -1 and j >= -1 and i2 < 22 and j < 22: _cell(p.img, i2, j, x0, y0); p.dirty = true

# ------------------------------------------------------------------ digging together
## Playing together, every game has the layer its own player is in. What stays changed (floors, torches, beds, what was taken, who was beaten) is part of the shared save, and reaches the other games
## with everything else in it (Net.ops_, taken over here by `synced`). Only the rock goes a way of its own, tile by tile as it breaks (Net.dug_): there are 129,000 tiles, and a blow has to be
## seen at once. Whoever runs the layer (Net.mine) brings its creatures and moves its machines.
var saying: Array = []              # what this game's player has done to the rock since the last frame: [tile, 0 dug out, more than 0 rock again, less than 0 struck so hard]
var hush := 0                       # above 0: it was a friend who did it, and nobody is told
var late: Array = []                # what came in while the lift was on its way
func say(i: int, what: float) -> void: if Net.on and hush == 0 and not Net.peers.is_empty(): saying.append([i, what])
func crew() -> Array:
	## Where everybody in this layer stands: you, and whoever is down here with you.
	var out := [w.player.position]
	if Net.on: for id in Net.here(): out.append(Net.peers[id].av.p)
	return out
static func others_in(l: int) -> bool: return Net.anyone_in("d%d" % l)
func dug_by(l: int, at: PackedInt32Array, what: PackedFloat32Array) -> void:
	## A friend dug: in this layer, or in another (then it is only written down).
	if away: late.append(["dug", l, at, what]); return
	if l != lv or gen == null: put_away(l, at, what); return
	hush += 1
	for k in at.size():
		var i := at[k]; var v := what[k]
		if i < W or i >= W * (H - 1) or not is_finite(v): continue
		var t := Vector2i(i % W, i / W); var m := rock_at(t); var p := p_of(t); var close := on() and p.distance_to(w.player.position) < 440.0
		if v < 0.0:
			if not breaks(t): continue
			hurt[i] = minf(float(hurt.get(i, 0.0)) + minf(-v, 7.0), hp_of(m) - 0.4); _dot(t.x, t.y); map_dirty = true; _again(t.x, t.y)
			if close: DigChips.burst(w, p, Vector2.ZERO, paint(m), 3, false)
		elif v == 0.0:
			if m == DigGen.OPEN or m == DigGen.BED: continue
			open_up(i); danger.warn.erase(i)
			if close: DigChips.burst(w, p, Vector2.ZERO, paint(m), 9, true)
			for dy in range(-1, 2):
				for dx in range(-1, 2):
					var q := t + Vector2i(dx, dy)
					if DigGen.inside(q.x, q.y) and int(gen.mat[q.y * W + q.x]) == DigGen.OPEN and known[int(gen.cav[q.y * W + q.x])] == 0: find(int(gen.cav[q.y * W + q.x]), p if close else Vector2.INF, true)
		elif m == DigGen.OPEN and v < 8.0: danger.wall_up(i, int(v))
	hush -= 1
static func put_away(l: int, at: PackedInt32Array, what: PackedFloat32Array) -> void:
	## The same for a layer nobody here is in: into what the save keeps of it.
	var s := st_of(l); var b := PackedByteArray(); var old := String(s.get("bits", "")); var f: Dictionary = s.get_or_add("fill", {})
	if old != "": b = Marshalls.base64_to_raw(old).decompress(W * H / 8, FileAccess.COMPRESSION_DEFLATE)
	if b.size() != W * H / 8: b.resize(W * H / 8); b.fill(0)
	for k in at.size():
		var i := at[k]
		if i < 0 or i >= W * H or what[k] < 0.0 or not is_finite(what[k]): continue
		if what[k] == 0.0: b[i >> 3] |= 1 << (i & 7); f.erase(i); f.erase(str(i))
		elif what[k] < 8.0: f[i] = int(what[k])
	s["bits"] = Marshalls.raw_to_base64(b.compress(FileAccess.COMPRESSION_DEFLATE))
func synced(ops: Array) -> void:
	## A friend changed something down here that the save keeps (floors, lights, beds, machines, what was taken or found): what is in this layer is made to match it.
	if gen == null: return
	var part := {}
	for op in ops:
		var p: Array = op[0]; var l := int(p[2]) if p.size() > 2 and String(p[1]) == "layers" else 0; var q := p.slice(3) if p.size() > 2 and String(p[1]) == "layers" else p.slice(1)
		if l != lv: continue
		if q.is_empty(): for k in ["floor", "put", "beds", "caves", "took", "cut", "mach", "danger", "rails"]: part[k] = {}      # (the whole layer, the first time)
		else: (part.get_or_add(String(q[0]), {}) as Dictionary)[String(q[1]) if q.size() > 1 else ""] = true
	if part.is_empty(): return
	hush += 1; life.gone = st().gone; danger.st = st().get_or_add("danger", {})
	if part.has("caves"): for id in st().caves.duplicate(): if int(id) <= gen.caves.size() and known[int(id)] == 0: find(int(id), Vector2.INF, true)
	if part.has("floor"):
		var keys: Array = (part.floor as Dictionary).keys() if not (part.floor as Dictionary).has("") and not (part.floor as Dictionary).is_empty() else (st().floor as Dictionary).keys()
		for k in keys: var i := int(k); if i > 0 and i < W * H: lay(Vector2i(i % W, i / W), int(st().floor.get(k, under[i])))
	if part.has("put"): build.match_put()
	if part.has("beds"): build.match_beds()
	if part.has("mach"): mach.match_list()
	if part.has("rails") or part.has("carts"): rails.match_all()
	if part.has("took"): life.match_took()
	if part.has("cut"): w.net_cut(true)
	if part.has("danger"): danger.match_st()
	hush -= 1
func unlocked(keys: Array) -> void:
	## A friend has beaten or opened something: what waited for it is free here too.
	if keys.is_empty() or not on(): return
	for p in zone.pois.duplicate():
		if keys.has(str(p.get("lock", "-"))): w._poi_free(p.id)
		elif String(p.kind) == "kgate" and keys.has(gate_key()):
			for o in [-1, 0, 1]: w.solid[int(p.ty) * World.N + int(p.tx) + o] &= ~3
			w._poi_free(p.id); zone.pois.erase(p); find(2, Vector2.INF, true)
func caught_up() -> void:
	## The lift has arrived: what came in on the way.
	var l := late; late = []
	for q in l: if q[0] == "dug": dug_by(int(q[1]), q[2], q[3])
	for q in l: if q[0] == "ops": Net.take_late(q[1])

var away := false                   # the lift is on its way, and one layer is being changed for another
func _process(dt: float) -> void:
	if away: return
	if not saying.is_empty(): Net.dug(lv, saying); saying = []
	if mark != null and mark.get_parent() == null and w.lighting != null: w.lighting.halo_layer.add_child(mark); shadow_in(w.lighting)
	for q in shades: if is_instance_valid(q): q.visible = on()
	below = on(); mach.idle(dt); if not below: mach.tick_away(dt)
	if on() and not away: _find_near(dt); life.tick(dt); build.tick(dt); danger.tick(dt); mach.tick(dt); rails.tick(dt); DigSites.tick(self, dt); was_on = true
	elif was_on and not away: was_on = false; build.close(); rails.clear(); life.clear(); danger.stop(); mach.hide_all()              # (up the ladder, knocked out, or off to bed)
	# Test 3: only now the map and the light, after everything that can change them this frame: a piece of the ground is drawn again once, in this very frame. It was
	# drawn from the map of the frame before, so the last tile you laid was not to be seen until something else near it changed.
	if map_dirty: map_dirty = false; map_tex.update(map_img)
	if deep_by != G.lantern() and runs_in.is_empty(): _new_lantern()
	if not runs_in.is_empty(): _light_in(dt)
	elif shade_dirty: shade_dirty = false; shade_tex.update(shade_img)
	for k in pieces:
		var pc: Dictionary = pieces[k]
		if pc.dirty: pc.dirty = false; pc["again"] = true; (pc.tex as ImageTexture).update(pc.img)
		if pc.get("again", false):
			pc["again"] = false
			if is_instance_valid(pc.vp) and pc.vp.render_target_update_mode != SubViewport.UPDATE_ALWAYS: pc.vp.render_target_update_mode = SubViewport.UPDATE_ONCE

# ------------------------------------------------------------------ going down and coming up
func go_down() -> void:
	var from_shop := w.in_shop()
	if from_shop: w.return_pos = w.player.position; up_at = w.cellar_spot()
	if lv != 0: turn_to(0)                                          # (the stairs always lead to the first layer)
	w._clear_live(); w.zone = zone; w.player.position = Vector2(zone.entry * T) + Vector2(8, 12); w.player.vel = Vector2.ZERO; w.player.iframes = 0.6
	if int(G.state.stats.caves) == 0: G.state.stats.caves = 1      # (the creatures of the dark are among those essence can teach from now on)
	if not G.tips_seen().has("dighow"): G.tip("dighow", "Hold the left mouse button to dig. Press %s to switch between your tools and your weapon." % G.key_name("tools")); w.hud.tip_now()
	G.state.erase("lookbelow"); G.flag("below"); w._limits(); w._update_chunks(true); Sfx.play("step", 0.8); Sfx.play("ui_open", 0.4); G.changed.emit()
var was_on := false
func go_up() -> void:
	build.close(); rails.clear(); life.clear(); w.enter_shop(false, w.cellar_spot()); Sfx.play("step", 0.8)
	if String(w.hud.tip_label.text).begins_with("Hold the left mouse button to dig"): w.hud.tip_t = minf(w.hud.tip_t, 0.0)      # (no use up here)
func use_hatch() -> void:
	## The way down from the shop: the stairs lead to the first layer. Once the lift goes deeper it asks where to.
	if DigLift.deepest() > 0: w.hud.open(DigLift.new(w.hud))
	else: DoorFade.go(w, go_down, 0.2)
var tuned := 0; var tune_t := 0.0
func tune(p: Vector2) -> String:
	## Which of the layer's two tunes: the quiet one to dig by, the darker one far from the landing and in the halls of whoever lives there. It doesn't change back and forth at an edge.
	var t := t_of(p); var id := int(gen.cav[t.y * W + t.x]) if DigGen.inside(t.x, t.y) else 0; var far := DigGen.far(t.x, t.y)
	var dark := far > (78.0 if tuned == 0 else 70.0) or (id > 0 and String(gen.caves[id - 1].kind) in ["camp", "bigcamp", "chief", "lair", "king", "vault", "hall", "site"])
	if far > 84.0 and not G.tips_seen().has("wayhome"): G.tip("wayhome", "Far from the lift? Open the map (%s) and press Back to the lift to go straight there." % G.key_name("map"))
	if dark != (tuned == 1):
		tune_t += 1.0
		if tune_t > 90.0: tuned = 1 if dark else 0; tune_t = 0.0
	else: tune_t = 0.0
	return String(th.music[tuned])
func rumour() -> String:
	## What a round at the tavern buys: where a chest lies that nobody has found, in the layer you were in last.
	var all: Array = gen.caves.filter(func(c): return not c.known and not Dig.st().get("hints", []).has(int(c.id)) and (c.things as Array).any(func(t): return String(t.kind) == "chest"))
	if all.is_empty(): return "Nobody has any news for you."
	all.sort_custom(func(a, b): return float(a.d) < float(b.d)); var c: Dictionary = all[randi() % mini(4, all.size())]; Dig.st().get_or_add("hints", []).append(int(c.id)); map = null
	var v: Vector2 = (c.at as Vector2) - Vector2(DigGen.MID); var way := ["east", "southeast", "south", "southwest", "west", "northwest", "north", "northeast"]
	return "An old digger marks your map: there's a chest %d steps %s of the lift in %s." % [int(v.length()), String(way[int(round(v.angle() / (PI / 4.0))) & 7]), DigThemes.in_text(lv)]
func lift_spot() -> Vector2: return p_of(DigGen.MID + (Vector2i(4, -3) if lv == 0 else (Vector2i(5, -3) if lv >= DigThemes.LAST else Vector2i(0, -3))))      # in front of the lift
func home_why() -> String:
	## What keeps you from going straight back to the lift, or nothing.
	var p = w.player
	if not on() or p.dead: return "Only while you are below."
	if p.position.distance_to(lift_spot()) < 96.0: return "The lift is right here."
	if w.boss != null and is_instance_valid(w.boss) and w.boss.state != Creature.S_DEAD and w.boss.position.distance_to(p.position) < 460.0: return "Not in the middle of a fight."
	return "Not while somebody is after you." if w.creatures.any(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD and c.aggro and c.position.distance_to(p.position) < 240.0) else ""
func go_home() -> void:
	## Back to the lift through your own tunnels, without walking it all again: a layer is 380 tiles across. It gets dark for a moment, and you hear yourself run.
	if home_why() != "": Sfx.play("error", 0.4); return
	var p = w.player; p.hands_off = true; build.close(); rails.clear(); var dk := ColorRect.new(); dk.color = Color(0.03, 0.02, 0.05, 0.0); dk.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); dk.z_index = 20; w.hud.root.add_child(dk)
	var tw := dk.create_tween(); tw.tween_property(dk, "color:a", 1.0, 0.25)
	tw.tween_callback(func(): p.position = lift_spot(); p.vel = Vector2.ZERO; p.knock = Vector2.ZERO; p.iframes = maxf(p.iframes, 0.8); p.aim = Vector2.DOWN; w._limits(); w._update_chunks(true); w.cam.reset_smoothing())
	for q in 4: tw.tween_callback(func(): Sfx.play("step_stone", 0.45, 0.2)); tw.tween_interval(0.13)
	tw.tween_callback(func(): p.hands_off = false); tw.tween_property(dk, "color:a", 0.0, 0.35); tw.tween_callback(dk.queue_free)
func arrive() -> void:
	## Out of the lift: from another layer, or straight from the shop.
	if w.in_shop(): w.return_pos = w.player.position; up_at = w.cellar_spot()
	if lv < DigThemes.LAST: G.town(gen.z)["found"] = true             # (its creatures are among those essence can teach from now on)
	w._clear_live(); w.zone = zone; w.player.position = lift_spot(); w.player.vel = Vector2.ZERO; w.player.iframes = 0.8; w.player.aim = Vector2.DOWN; G.flag("below"); w._limits(); w._update_chunks(true); G.changed.emit()
var up_at := Vector2.INF          # where you come out in the shop

# ------------------------------------------------------------------ what a save keeps
var bits := PackedByteArray()     # a bit for every tile that has been dug out
func gone_bit(i: int) -> void:
	if bits.is_empty(): bits.resize(W * H / 8); bits.fill(0)
	bits[i >> 3] |= 1 << (i & 7)
func keep() -> void:
	## Called as the game is saved.
	if gen == null or away: return
	if not bits.is_empty(): st()["bits"] = Marshalls.raw_to_base64(bits.compress(FileAccess.COMPRESSION_DEFLATE))
	st()["fill"] = fill; danger.keep()
func _recall() -> void:
	## A save is opened: what had been dug is open, what had been taken with it is gone.
	var s := String(st().get("bits", ""))
	if s != "": bits = Marshalls.base64_to_raw(s).decompress(W * H / 8, FileAccess.COMPRESSION_DEFLATE)
	for q in bits.size():
		var b := bits[q]
		if b == 0: continue
		for n in 8: if b & (1 << n): var i := q * 8 + n; gen.mat[i] = DigGen.OPEN; gen.cav[i] = 0; gen.stuff[i] = 0; dug += 1
	for k in st().floor: gen.floor_[int(k)] = int(st().floor[k])
	for k in st().get("fill", {}): var fi := int(k); fill[fi] = int(st().fill[k]); gen.mat[fi] = int(st().fill[k]); gen.cav[fi] = 0
func lay(t: Vector2i, f: int) -> void:
	## A floor is laid (or taken up again).
	gen.floor_[t.y * W + t.x] = f; w.ground[world_i(t.x, t.y)] = int(ids[f]); var wi := world_i(t.x, t.y); w.solid[wi] = (w.solid[wi] & ~1) | (1 if DigGen.wet(f) or int(gen.mat[t.y * W + t.x]) != DigGen.OPEN else 0); _dot(t.x, t.y); map_dirty = true; _again(t.x, t.y)
	if map != null: map.touch(t.x, t.y)
func level_at(p: Vector2) -> int:
	## How dangerous it is here: 1 round the basement, 4 out by the edge.
	var t := t_of(p); var d := DigGen.far(t.x, t.y)
	if gen != null and DigGen.inside(t.x, t.y):                         # 2.4.0: a town or a fort has one level, wherever in it you stand
		var id := int(gen.cav[t.y * W + t.x])
		if id > 0 and gen.caves[id - 1].has("far"): d = float(gen.caves[id - 1].far)
	return clampi(1 + int((d - 26.0) / 36.0), 1, 4) if lv == 0 else DigThemes.level(lv) + (0 if d < 62.0 else (1 if d < 112.0 else 2))

# ------------------------------------------------------------------ how far light gets into the rock
## A light falls on open ground and on the face of the rock, and hardly at all on what lies behind: how much of it gets so many tiles in, for each lantern you can carry.
## 2.1.3: two tiles or so with the first ("there's too much terrain revealed around you from your light by default"), and with the best about what everybody saw before. Past that it is dark.
const DEEPS := [[1.0, 0.86, 0.46, 0.12, 0.0], [1.0, 0.88, 0.56, 0.24, 0.06, 0.0], [1.0, 0.90, 0.65, 0.36, 0.15, 0.04, 0.0], [1.0, 0.92, 0.73, 0.48, 0.27, 0.11, 0.03, 0.0], [1.0, 0.94, 0.80, 0.61, 0.42, 0.25, 0.12, 0.04, 0.0]]
const IN := 7                      # tiles in, at most
var deep_by := 0                   # which lantern the shade was worked out for
func _lit(j: int, d: int) -> float:
	## How light a tile is that lies d tiles from open ground. A cavern nobody has found is dark, however near: it was drawn as solid rock, and then the wall broke and there was an opening
	## ("its misleading though because a solid wall can break revealing an opening that wasnt shown").
	if d > 0 and int(gen.mat[j]) == DigGen.OPEN and known[int(gen.cav[j])] == 0: return 0.0
	var l: Array = DEEPS[deep_by]; return float(l[mini(d, l.size() - 1)])
func _new_lantern() -> void:
	## A better one in your hand: the same ground, lit deeper.
	deep_by = G.lantern(); var by := PackedByteArray(); by.resize(W * H)
	for j in W * H: by[j] = int(_lit(j, int(depth[j])) * 255.0)
	shade_img = Image.create_from_data(W, H, false, Image.FORMAT_L8, by); shade_dirty = true
var shade_img: Image; var shade_tex: ImageTexture; var shade_dirty := false; var shades: Array = []; var depth := PackedByteArray()
func _shade_all() -> void:
	deep_by = G.lantern(); depth.resize(W * H); depth.fill(IN + 1); shade_img = Image.create(W, H, false, Image.FORMAT_L8); shade_img.fill(Color.BLACK)
	for y in range(1, H - 1):
		for x in range(1, W - 1):
			if standing(x, y): continue
			if standing(x - 1, y) or standing(x + 1, y) or standing(x, y - 1) or standing(x, y + 1): _shade_at(x, y)
			else: depth[y * W + x] = 0; shade_img.set_pixel(x, y, Color.WHITE)      # in the middle of the open: nothing round it to light
func _shade_at(x: int, y: int) -> void:
	## This tile is open now: so much light gets to those round it.
	for dy in range(-IN, IN + 1):
		for dx in range(-IN, IN + 1):
			var d := int(round(sqrt(float(dx * dx + dy * dy)))); var j := (y + dy) * W + x + dx
			if d > IN or x + dx < 0 or y + dy < 0 or x + dx >= W or y + dy >= H or int(depth[j]) <= d: continue
			depth[j] = d; var v := _lit(j, d); shade_img.set_pixel(x + dx, y + dy, Color(v, v, v))
	shade_dirty = true
## When a wall gives way the light doesn't stand in the whole cavern at once: it runs in from the hole, INTO tiles in a second.
const INTO := 30.0
var runs_in: Array = []            # {t: how long ago the wall gave way, l: [[x, y, how far from the hole, how light it was, how light it will be]]}
func _lets_in(was: Image, box: Rect2i, at: Vector2) -> void:
	var h := (at / T) - Vector2(X0, Y0) - Vector2(0.5, 0.5); var l := []; box = box.grow(IN).intersection(Rect2i(0, 0, W, H))
	for y in range(box.position.y, box.end.y):
		for x in range(box.position.x, box.end.x):
			var a := was.get_pixel(x, y).r; var b := shade_img.get_pixel(x, y).r
			if b - a > 0.02: l.append([x, y, Vector2(x, y).distance_to(h), a, b])
	if not l.is_empty(): runs_in.append({"t": 0.0, "l": l})
func _light_in(dt: float) -> void:
	var seen: Image = shade_img.duplicate(); shade_dirty = false
	for r in runs_in:
		r.t += dt; var gone: float = INTO * float(r.t) * (0.6 + 0.6 * float(r.t)); var left := []      # (slow at the hole, quicker farther in)
		for q in r.l:
			var k := smoothstep(0.0, 1.0, (gone - float(q[2])) / 6.0)
			if k < 1.0: left.append(q); var v := lerpf(q[3], q[4], k); seen.set_pixel(q[0], q[1], Color(v, v, v))
		r.l = left
	runs_in = runs_in.filter(func(r): return not (r.l as Array).is_empty() and float(r.t) < 3.0); shade_tex.update(seen); shade_dirty = runs_in.is_empty()
func shadow_in(l: Lighting) -> void:
	## Laid over both light maps, where all the lights have been drawn.
	for v in [[l.vp, l.pool], [l.vpw, l.wpool]]:
		var s := DigShade.new(); s.follow = v[1]; s.texture = shade_tex; s.centered = false; s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		var m := CanvasItemMaterial.new(); m.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL; s.material = m; s.visible = false; (v[0] as SubViewport).add_child(s); shades.append(s)

# ------------------------------------------------------------------ digging
const REACH := 31.0
const SOFT_OWN := ["desert", "autumn", "swamp", "fungal", "steppe", "barrens"]      # where a layer's own ground is something soft
static func paint(m: int) -> Array: return DigThemes.look(DigThemes.zone(lv)).chips[m]      # the three colors of what flies off a kind of rock
var mark: DigMark; var dug := 0; var told_hard := 0.0

static func gate_key() -> String: return "kgate" if lv == 0 else "kgate%d" % lv
func rock_at(t: Vector2i) -> int: return int(gen.mat[t.y * W + t.x]) if DigGen.inside(t.x, t.y) else DigGen.BED
func look(p) -> Array:
	## The tile the next blow would strike: the first rock on the way from where you stand to the pointer (or the way a controller points). One tile, as wide as
	## you are, whatever you dig with (test 2: it was two and three, and the player found it too much). [] when there is none in reach.
	var from: Vector2 = p.position; var dir: Vector2 = p.aim
	if p.pad_aim == Vector2.ZERO and p.auto_aim == Vector2.ZERO:
		var m := w.get_global_mouse_position() - from
		if m.length() > 2.0: dir = m.normalized()
	return along(from, dir)
func along(from: Vector2, dir: Vector2) -> Array:
	## From tile to tile over their edges, never across a corner: what is dug one tile at a time can always be walked, slantwise too.
	var q := t_of(from); var in_ := from - Vector2((q + Vector2i(X0, Y0)) * T)      # where in its tile that is
	if rock_at(q) != DigGen.OPEN: return [q]
	var sx := 1 if dir.x > 0.0 else -1; var sy := 1 if dir.y > 0.0 else -1; var ex: float = (T - in_.x) if sx > 0 else in_.x; var ey: float = (T - in_.y) if sy > 0 else in_.y
	if absf(dir.x) > 0.36 and absf(dir.y) > 0.36 and ex < 8.0 and ey < 8.0:      # pushing into a corner: the tunnel goes on by steps, one across and one up
		var a := q + Vector2i(sx, 0); var b := q + Vector2i(0, sy); var oa := rock_at(a) == DigGen.OPEN; var ob := rock_at(b) == DigGen.OPEN
		if oa != ob and rock_at(q + Vector2i(sx, sy)) != DigGen.OPEN: return [q + Vector2i(sx, sy)]
		if not oa and not ob:
			var cx := rock_at(q - Vector2i(sx, 0)) == DigGen.OPEN; var cy := rock_at(q - Vector2i(0, sy)) == DigGen.OPEN; var first := a if (cy if cx != cy else absf(dir.x) >= absf(dir.y)) else b
			if not breaks(first): first = b if first == a else a
			return [first]
	var nx := ex / maxf(absf(dir.x), 0.0001); var ny := ey / maxf(absf(dir.y), 0.0001)      # how far it is to the next edge either way
	while true:
		if nx <= ny:
			if nx > REACH: return []
			q.x += sx; nx += T / maxf(absf(dir.x), 0.0001)
		else:
			if ny > REACH: return []
			q.y += sy; ny += T / maxf(absf(dir.y), 0.0001)
		if rock_at(q) != DigGen.OPEN: return [q]
	return []
func breaks(t: Vector2i) -> bool: var m := rock_at(t); return m != DigGen.OPEN and m != DigGen.BED and m != DigGen.BRICK and (m != DigGen.SLATE or G.tool_grade() >= int(th.hard))
func tool_for(tiles: Array) -> String: return "" if tiles.is_empty() else ("axe" if rock_at(tiles[0]) == DigGen.ROOT else "pick")

func strike(p, dir: Vector2) -> void:
	## The pick comes down.
	var tiles := look(p)                                              # (just what is marked)
	if tiles.is_empty(): return
	var m := rock_at(tiles[0]); var at := p_of(tiles[0]); var g := G.tool_grade(); Sfx.src = at
	if not breaks(tiles[0]):
		Sfx.play("dig_stone", 0.9, 0.05, 1.5); w.spray(at - dir * 7.0, -dir, 5, Color("ffe6a8"), 70.0, 1.0); w.kick(dir, 0.8)
		if m == DigGen.SLATE: G.tip("slate%d" % int(th.hard), "%s is too hard for your pick. You need %s: make them at a Crafting Table." % [String(th.rock[4]), String(DB.TOOLS[int(th.hard)].name).to_lower()])
		elif m == DigGen.BRICK: G.tip("brick", "Nothing breaks this old brick. There must be a way in somewhere.")
		elif m == DigGen.BED: G.tip("bedrock", "This is bedrock. Nothing gets through it.")
		Sfx.src = Vector2.INF; return
	var broke := 0; var gem := false; var hollow := _hollow(tiles[0], dir)
	for t in tiles:
		var mt := rock_at(t)
		if not breaks(t): continue
		var i: int = t.y * W + t.x; hurt[i] = float(hurt.get(i, 0.0)) + float(BITE[mini(g, BITE.size() - 1)]); say(i, -float(BITE[mini(g, BITE.size() - 1)]))
		if float(hurt[i]) >= hp_of(mt) - 0.01: gem = int(gen.stuff[i]) in [DigGen.ESS, DigGen.ESS_U, DigGen.ESS_R, DigGen.ESS_E, DigGen.GEODE, DigGen.NUGGET, DigGen.STAR, DigGen.MOON, DigGen.PRISM] or gem; broke += 1; break_tile(t, dir)
		else: _dot(t.x, t.y); map_dirty = true; _again(t.x, t.y); DigChips.burst(w, p_of(t), dir, paint(mt), 3, false)
	if broke > 0:
		Sfx.play({DigGen.SOIL: "dig_break", DigGen.ROOT: "chop", DigGen.OWN: "dig_break" if gen.z in SOFT_OWN else "dig_crack"}.get(m, "dig_crack"), 0.9 if m != DigGen.ROOT else 0.7)
		if gem: Sfx.play("dig_gem", 0.9)
		w.kick(dir, 1.0 if m == DigGen.SOIL else 1.8)
	else:
		Sfx.play("dig_hollow" if hollow else {DigGen.SOIL: "dig_soil", DigGen.ROOT: "chop", DigGen.OWN: "dig_soil" if gen.z in SOFT_OWN else "dig_stone"}.get(m, "dig_stone"), 0.9 if m != DigGen.ROOT else 0.5); w.kick(dir, 0.6)
	Sfx.src = Vector2.INF
func _hollow(t: Vector2i, dir: Vector2) -> bool:
	## Whether a cavern nobody has found lies close behind this wall: you can hear it.
	for s in [1.0, 2.0, 3.0]:
		var q := Vector2i((Vector2(t) + Vector2(0.5, 0.5) + dir * s).floor())
		if DigGen.inside(q.x, q.y) and rock_at(q) == DigGen.OPEN and known[int(gen.cav[q.y * W + q.x])] == 0: return true
	return false

func open_up(i: int) -> void:
	## A tile that is rock no more.
	fill.erase(i); gone_bit(i); gen.mat[i] = DigGen.OPEN; gen.cav[i] = 0; gen.stuff[i] = 0; hurt.erase(i); _changed(i % W, i / W); _shade_at(i % W, i / W); say(i, 0.0)
func break_tile(t: Vector2i, dir := Vector2.ZERO) -> void:
	## One tile comes down, and what was in it is yours.
	var i := t.y * W + t.x; var m := int(gen.mat[i]); var s := int(gen.stuff[i]); var at := p_of(t)
	var again_ := fill.has(i); dug += 0 if again_ else 1; open_up(i)
	if not again_ and holding == null: G.state.stats["dug"] = int(G.state.stats.get("dug", 0)) + 1; G.note("dug")
	DigChips.burst(w, at, dir, paint(m), 9, true); w.puff(at, 3, Color(String(paint(m)[0])).lightened(0.12), 9.0, 0.3); if not again_: _give(at, m, s)
	danger.broke(t, m, s)
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var q := t + Vector2i(dx, dy)
			if not DigGen.inside(q.x, q.y): continue
			var c := int(gen.cav[q.y * W + q.x])
			if int(gen.mat[q.y * W + q.x]) == DigGen.OPEN and known[c] == 0: find(c, at)

const RARES := [DigGen.GILT, DigGen.PRISM, DigGen.MOON, DigGen.STAR]
static func yield_of(s: int) -> int:
	## How much comes out of one tile of a vein: ore now and then two; what glows (gilt leaf, prism glass, moonsilver, starglass) two or three. Better tools now and then shake out one more.
	var n := randi_range(2, 3) if s in RARES else (1 + int(randf() < 0.35) if s in [DigGen.IRON, DigGen.MITHRIL, DigGen.ADAMANT, DigGen.COAL] else 1); return n + int(randf() < 0.05 * G.tool_grade())
func loot(m: int, s: int) -> Array:
	## What a tile gives, for a machine that keeps it: [[what, how many, how rare], ...].
	var out := []; var e := {DigGen.ESS: 1, DigGen.ESS_U: 2, DigGen.ESS_R: 3, DigGen.ESS_E: 4}
	if e.has(s): out.append(["essence", 1, int(e[s])])
	elif s == DigGen.CARD: out.append(["old_card", 1, 0])
	elif s == DigGen.NUGGET: out.append(["gold", 14 + 16 * DigThemes.level(lv), 0])
	elif s == DigGen.GEODE: out.append_array([["crystal", 3, 0]] + ([["essence", 1, 3]] if randf() < 0.45 else []))
	elif DigGen.ITEM_OF.has(s): out.append([String(DigGen.ITEM_OF[s]), yield_of(s), 0])
	if m in [DigGen.STONE, DigGen.SLATE] and randf() < 0.45: out.append(["stone", 1, 0])
	elif m == DigGen.ROOT and randf() < 0.55: out.append(["wood", 1, 0])
	elif m == DigGen.OWN and OWN_GIVES.has(gen.z) and randf() < float(OWN_GIVES[gen.z][1]): out.append([String(OWN_GIVES[gen.z][0]), 1, 0])
	return out
var holding = null                  # a machine that keeps what the next tile gives, in place of the ground
func _give(at: Vector2, m: int, s: int) -> void:
	if holding != null:
		for q in loot(m, s): holding.keep(q)
		return
	if s > 0: G.teach(float(DB.LEARN.dug_card) if s == DigGen.CARD else (float(DB.LEARN.dug_ess) * [1.0, 2.0, 5.0][s - DigGen.ESS] if s in [DigGen.ESS, DigGen.ESS_U, DigGen.ESS_R] else float(DB.LEARN.dig)))
	if s in [DigGen.ESS, DigGen.ESS_U, DigGen.ESS_R]: w.drop_item("essence", at, {"b": G.ESS, "g": s - DigGen.ESS + 1})
	elif s == DigGen.ESS_E: w.drop_item("essence", at, {"b": G.ESS, "g": 4})
	elif s == DigGen.CARD: w.drop_item("old_card", at, {}, true)
	elif s == DigGen.NUGGET: w.drop_item("gold", at, {"n": int((14 + 16 * DigThemes.level(lv)) * randf_range(0.7, 1.4))})
	elif s == DigGen.GEODE:                                         # hollow, and full of crystals: now and then with something better in it
		for q in randi_range(2, 4): w.drop_item("crystal", at + Vector2(randf_range(-5, 5), randf_range(-3, 3)), {}, true)
		if randf() < 0.45: w.drop_item("essence", at, {"b": G.ESS, "g": 3 if randf() < 0.8 else 4})
	elif DigGen.ITEM_OF.has(s): for q in yield_of(s): w.drop_item(String(DigGen.ITEM_OF[s]), at + Vector2(randf_range(-3, 3) * int(q > 0), randf_range(-2, 2) * int(q > 0)), {}, true)
	if m in [DigGen.STONE, DigGen.SLATE] and randf() < 0.45: w.drop_item("stone", at, {}, true)
	elif m == DigGen.ROOT and randf() < 0.55: w.drop_item("wood" if gen.z != "barrens" or randf() < 0.5 else "stone", at, {}, true)
	elif m == DigGen.OWN and OWN_GIVES.has(gen.z) and randf() < float(OWN_GIVES[gen.z][1]): w.drop_item(String(OWN_GIVES[gen.z][0]), at, {}, true)
const OWN_GIVES := {"forest": ["wood", 0.8], "autumn": ["fiber", 0.35], "coast": ["shell", 0.16], "swamp": ["coal", 0.12], "fungal": ["mushroom", 0.14], "steppe": ["flint", 0.08], "volcanic": ["coal", 0.14], "crystal": ["crystal", 0.30]}

# ------------------------------------------------------------------ caverns
func find(id: int, at := Vector2.INF, theirs := false, way := Vector2.INF) -> void:
	## A wall has given way and there is a cavern behind it: all of it can be seen from now on. (at: where; without it, it was walked into, and nothing is said.
	## theirs: a friend found it, whose game has written it down. way: where it opens into a cavern you know, when it was not dug into: the light comes in from there.)
	if known[id] == 1: return
	var room: bool = gen.caves[id - 1].has("site") and DigSites.found(self, gen.caves[id - 1])      # 2.4.0: (one more room of a fort you have found already counts for nothing)
	known[id] = 1; var c: Dictionary = gen.caves[id - 1]; c.known = true; var hole := at if at != Vector2.INF else way; var was: Image = shade_img.duplicate() if hole != Vector2.INF else null
	if not theirs and not st().caves.any(func(q): return int(q) == id):
		st().caves.append(id)
		if id > 1 and not room: G.state.stats["caverns"] = int(G.state.stats.get("caverns", 0)) + 1; G.note("caves")
	G.teach(float(DB.LEARN.cave) if id > 1 and not room else 0.0); var x0 := W; var y0 := H; var x1 := 0; var y1 := 0
	var bx := int(maxf(c.r.x, 3.0) * 1.6) + 4; var by := int(maxf(c.r.y, 3.0) * 1.6) + 9; var box := Rect2i(Vector2i(c.at) - Vector2i(bx, by), Vector2i(bx, by) * 2)
	if c.has("line"):
		for q in c.line: box = box.merge(Rect2i(Vector2i(q) - Vector2i(4, 4), Vector2i(8, 8)))
	for y in range(maxi(1, box.position.y), mini(H - 1, box.end.y)):
		for x in range(maxi(1, box.position.x), mini(W - 1, box.end.x)):
			if int(gen.cav[y * W + x]) != id: continue
			_dot(x, y); x0 = mini(x0, x); y0 = mini(y0, y); x1 = maxi(x1, x); y1 = maxi(y1, y)
			if standing(x - 1, y) or standing(x + 1, y) or standing(x, y - 1) or standing(x, y + 1): _shade_at(x, y)
			elif int(depth[y * W + x]) > 0: depth[y * W + x] = 0; shade_img.set_pixel(x, y, Color.WHITE)
	map_dirty = true; shade_dirty = true
	if was != null and on(): _lets_in(was, Rect2i(x0, y0, x1 - x0 + 1, y1 - y0 + 1), hole)
	for k in pieces:
		if not Rect2i(k.x * 16 - X0 - 4, k.y * 16 - Y0 - 4, 24, 24).intersects(Rect2i(x0, y0, x1 - x0 + 1, y1 - y0 + 1)): continue
		var p: Dictionary = pieces[k]
		for j in range(-1, 22):
			for i in range(-1, 22): _cell(p.img, i, j, k.x * 16 - X0 - 3, k.y * 16 - Y0 - 3)
		p.dirty = true
		if _wet(k) and is_instance_valid(p.vp): p.vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	if map != null: for q in c.tiles: if not standing(q.x, q.y): map.touch(q.x, q.y)
	life.found(c); danger.found(c, at, theirs)
	if at != Vector2.INF:
		Sfx.src = at; Sfx.play("cave_in", 0.9); Sfx.src = Vector2.INF; w.shake = maxf(w.shake, 3.0); w.puff(at, 14, Color("8a6a4c"), 26.0, 0.7)
		for q in 3: DigChips.burst(w, at + Vector2(randf_range(-10, 10), randf_range(-8, 8)), Vector2.ZERO, paint(1), 8, true)
var near_t := 0.0
func _find_near(dt: float) -> void:
	## A cavern that opens into one you know is found before you come to it, out beyond the light.
	near_t -= dt
	if near_t > 0.0: return
	near_t = 0.15; var here := t_of(w.player.position)
	for l in gen.links:
		var a := int(l[0]); var b := int(l[1])
		if known[a] == known[b] or ((a == 2 or b == 2) and not G.state.poi.has(gate_key())): continue      # (the Slime King's chamber lies behind its gate)
		var near: int = mini(int(gen.caves[a - 1].get("near", 14)), int(gen.caves[b - 1].get("near", 14)))      # 2.4.0: (the next room of a fort is found at its door, not through the wall)
		for q in l[2]:
			if (q as Vector2i - here).length_squared() < near * near: find(a if known[a] == 0 else b, Vector2.INF, false, p_of(q)); break

class DigShade extends Sprite2D:
	var follow: Node2D
	func _process(_dt: float) -> void: transform = follow.transform * Transform2D(0.0, Vector2(16, 16), 0.0, Vector2(X0 * T, Y0 * T))
