class_name Ambient
extends Node2D
## 0.92.0 (ambient): life in the scene. Small motion everywhere that makes the world feel lived in, as Core Keeper's and Necesse's do,
## without clutter and without getting in the way of play:
##   critters: butterflies over flowers and bees round them by day, dragonflies over the shallows, small flocks of birds that land on
##     open ground and take off when someone walks up (sparrows, crows in the barrens and the vale, gulls on the coast, some gliding over the
##     sea), a fish that leaps now and then and leaves rings on the water;
##   what drifts: leaves under the trees of Thornwood and Emberleaf Vale, petals under blossom trees, sand blowing over the dunes, dust on the
##     steppe and the barrens, snow motes in Frostreach, ash over Emberfall; smoke from the city's lit houses, campfires and braziers, steam off
##     vents; glints that slide across open water;
##   what glows (over the light map, never darkened): fireflies at night (each a tiny glow that lights the ground under it, through Lighting's
##     light painters), embers rising off Emberfall's vents and lava, spores in Sporehollow, glints on crystals;
##   grass, flowers and bushes that lean away from a hero walking through them, a whole pixel at a time (Graveyard Keeper's trick);
##   cloud shadows drifting over the ground by day;
##   and people standing still who look about and shift their weight (idle_pose, used by Town), with the frames their sheets already have.
## Everything is drawn on whole pixels in palette colours (art_src/art92_ambient_life.py draws the sprites, in props.png's "life" band).
## It is all local to each machine and touches nothing in play: critters are never in anyone's way and nothing is sent over the network
## (the cloud shadows follow the shared clock, so players together see the same sky). It costs little: everything is pooled, counts are
## capped for the screen, nothing lives off screen, and the director only looks round a few times a second. Settings > Display > Scene life:
## Full, Low (about half as much, no cloud shadows), Off (the world as it was: the atmosphere's own motes, the town's own chimney smoke).

const MODES := ["full", "low", "off"]
const MODE_NAME := {"full": "Full", "low": "Low", "off": "Off"}
const MODE_NOTE := {"full": "Small animals, drifting leaves, smoke and clouds", "low": "Fewer animals and particles, and no cloud shadows", "off": "No animals or particles"}
## What lives where. Counts are for one screen on Full (Low has about half): butterflies, bees, dragonflies; the flock that lands ("flock",
## how often: "flock_k"); fireflies at night; what drifts down or across ("leaves", "petals" under blossom trees, "sand", "dust", "snow", "ash");
## what glows ("embers", "spores", "glints" on crystals); smoke and steam; fish in the water.
const LIFE := {
	"meadow": {"butterfly": 5, "bee": 3, "dragonfly": 2, "flock": "sparrow", "fireflies": 14, "petals": 10, "fish": 1.0},
	"forest": {"butterfly": 1, "dragonfly": 1, "flock": "sparrow", "flock_k": 0.4, "fireflies": 16, "leaves": ["green", "gold", "green", "gold", "autumn"], "leaf_n": 12, "fish": 0.6},
	"autumn": {"butterfly": 2, "dragonfly": 1, "flock": "crow", "flock_k": 0.6, "fireflies": 10, "leaves": ["autumn", "red", "gold", "autumn"], "leaf_n": 18, "fish": 0.6},
	"coast": {"flock": "gull", "gliders": 2, "fireflies": 5, "fish": 1.0},
	"swamp": {"dragonfly": 5, "fireflies": 22, "fish": 0.8},
	"fungal": {"spores": 22, "fish": 0.3},
	"steppe": {"butterfly": 3, "flock": "sparrow", "flock_k": 0.8, "dust": 10, "fish": 0.5},
	"desert": {"sand": 16},
	"barrens": {"flock": "crow", "dust": 8},
	"volcanic": {"embers": 16, "ash": 14, "steam": true},
	"crystal": {"glints": 9, "sparkle": 8},
	"tundra": {"snow": 24, "fish": 0.3},
	"city": {"butterfly": 2, "petals": 6, "smoke": true},
}
const UNDER := {"volcanic": {"embers": 10}, "fungal": {"spores": 14}, "crystal": {"glints": 6, "sparkle": 8}, "cave": {"sparkle": 6}}      # below ground: only what glows
## Under the shop: what hangs in the air of each layer, what falls in it, and what glows. Only in the open, never over rock (_open_spot).
##   drip: drops from the roof, with a ring where they land      crumb: a little earth or sand coming down
const DIG := {
	"meadow": {"sparkle": 4, "crumb": 1}, "forest": {"leaves": ["green", "gold", "green"], "leaf_n": 5, "fireflies": 6, "spores": 3}, "autumn": {"leaves": ["autumn", "red", "gold", "autumn"], "leaf_n": 9, "sparkle": 3},
	"coast": {"drip": 4, "sparkle": 3}, "swamp": {"fireflies": 9, "drip": 2}, "fungal": {"spores": 18, "sparkle": 4, "drip": 1}, "steppe": {"dust": 9, "crumb": 2}, "desert": {"sand": 7, "crumb": 3, "dust": 3}, "barrens": {"dust": 7, "sparkle": 2},
	"volcanic": {"embers": 16, "ash": 8, "steam": true}, "crystal": {"glints": 9, "sparkle": 14}, "tundra": {"snow": 16, "sparkle": 5}, "deep": {"sparkle": 12}}
const FLOCK := {      # birds in a flock, how near you can come before they go, how big their shadow is (0 small, 1 big), what they land on
	"sparrow": {"n": [3, 5], "flee": 44.0, "big": 0, "speed": 64.0, "on": ""},
	"crow": {"n": [2, 4], "flee": 58.0, "big": 1, "speed": 58.0, "on": ""},
	"gull": {"n": [2, 4], "flee": 52.0, "big": 1, "speed": 52.0, "on": "sand"},
}
const BIRD_F := {"stand": 0, "peck": 1, "hop": 2, "up": 3, "level": 4, "down": 5}
const FLOWER_IDS := ["flower_r", "flower_y", "flower_w", "flower_b", "flowerbed", "pig_marigold", "pig_woad", "pig_madder", "pig_saffron", "planter", "pots"]
const CRYSTAL_IDS := ["crystal_p", "crystal_c", "rock_glim", "tree_crystaltree0", "lm_great_crystal"]
const MARGIN := 48.0                  # how far past the edge of the screen something may go before it is put away
const SHADOW := Color(0.102, 0.078, 0.141, 0.36)      # ART_GUIDE 5: shadow step 0 at 0.36
## Cloud shadows: a soft shape (the texture's alpha) multiplied over the world in the vertex colour, as strongly as the vertex colour's alpha.
const CLOUD := "shader_type canvas_item;
render_mode blend_mul;
varying vec4 vc;
void vertex() { vc = COLOR; }
void fragment() { float a = texture(TEXTURE, UV).a; COLOR = vec4(mix(vec3(1.0), vc.rgb, a * vc.a), 1.0); }"
## Grass that parts: whatever is drawn above `cut` pixels over the foot moves a whole pixel (two, higher up, when the hero is right on it).
const PART := "shader_type canvas_item;
uniform float cut = 3.0;
uniform float push = 1.0;
varying float vy;
varying float lx;
varying float hw;
varying vec4 vc;
void vertex() { vy = VERTEX.y; lx = VERTEX.x; hw = abs(VERTEX.x); vc = COLOR; }
void fragment() {
	float s = vy < -cut ? (vy < -cut - 5.0 ? push : sign(push)) : 0.0;
	if (abs(lx - s) >= hw) { COLOR = vec4(0.0); }
	else { COLOR = texture(TEXTURE, UV - vec2(s * TEXTURE_PIXEL_SIZE.x, 0.0)) * vc; }
}"

static var me: Ambient
static var _fr := {}                  # life_<name> -> its frames (AtlasTexture), cut from props.png's life band

var world
var mode := ""                        # "full", "low" or "off": G.settings "life", each player's own
var place := ""                       # what Atmosphere.where() says: a zone, "city", "cave", "shop"
var outdoors := false
var dark := 0.0                       # Lighting's: 0 noon, 1 night or underground
var crit_root: Node2D                 # the critters, sorted with everything that stands (a child of World.ents)
var floor_node: Node2D                # on the ground, under everything that stands: shadows, glints and rings on the water, leaves that have landed
var air_node: Node2D                  # over everything, under the light map: leaves and petals falling, snow, ash, sand, dust, smoke, steam
var cloud_node: Node2D                # cloud shadows, multiplied over the world (under the light map)
var glow_layer: CanvasLayer           # over the light map (never darkened): fireflies, embers, spores, glints
var glow_node: Node2D
var halo_tex: ImageTexture            # a small soft glow (7 x 7) for what shines
var cloud_tex: GradientTexture2D
var part_mats := {}                   # push (-2..2) -> ShaderMaterial
var pool: Array[Sprite2D] = []        # sprites put away, ready for the next critter
var critters := []                    # {k, s, p, h, v, ...}
var flocks := []                      # {kind, birds: [critter], state, t}
var motes := []                       # air and floor: {k, p, h, v, t, life, ...}
var glows := []                       # glow layer: {k, p, h, v, t, life, ...}
var ripples := []                     # {k: "ripple"/"fish"/"splash", p, t, dir}
var parted := {}                      # sprite instance id -> [sprite, its own material, push, time left]
var scan := {"flowers": [], "trees": [], "blossoms": [], "crystals": [], "vents": [], "open": [], "shore": [], "lava": [], "fires": [], "chimneys": [], "plants": [], "sand": [], "fumes": [], "hots": []}
var scan_t := 0.0
var think_t := 0.0
var part_t := 0.0
var flock_cd := 2.0                   # until the next flock may come
var glider_cd := 1.0
var fish_cd := 3.0
var t := 0.0
var wind := Vector2(5, 0)
var stats := {"critters": 0, "motes": 0, "glows": 0, "ripples": 0, "parted": 0, "usec": 0, "nodes": 0}
var _rng := RandomNumberGenerator.new()

func _init(w = null) -> void:
	world = w; me = self; _rng.randomize()

func _ready() -> void:
	crit_root = Node2D.new(); crit_root.y_sort_enabled = true; world.ents.add_child(crit_root)
	floor_node = Node2D.new(); floor_node.z_index = -19; floor_node.draw.connect(_draw_floor); world.add_child(floor_node)
	air_node = Node2D.new(); air_node.z_index = 45; air_node.draw.connect(_draw_air); world.add_child(air_node)
	cloud_node = Node2D.new(); cloud_node.z_index = 39; var csh := Shader.new(); csh.code = CLOUD; var cm := ShaderMaterial.new(); cm.shader = csh; cloud_node.material = cm
	cloud_node.draw.connect(_draw_clouds); cloud_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; world.add_child(cloud_node)
	glow_layer = CanvasLayer.new(); glow_layer.layer = 3; glow_layer.follow_viewport_enabled = true; add_child(glow_layer)
	glow_node = Node2D.new(); glow_node.material = Atmosphere.add_mat(); glow_node.draw.connect(_draw_glow); glow_layer.add_child(glow_node)
	var hi := Image.create(7, 7, false, Image.FORMAT_RGBA8)
	for y in 7:
		for x in 7:
			var d := Vector2(x - 3, y - 3).length() / 3.6; hi.set_pixel(x, y, Color(1, 1, 1, clampf(1.0 - d, 0.0, 1.0) * clampf(1.0 - d, 0.0, 1.0)))
	halo_tex = ImageTexture.create_from_image(hi)
	var g := Gradient.new(); g.set_color(0, Color(1, 1, 1, 1)); g.set_color(1, Color(1, 1, 1, 0)); g.add_point(0.45, Color(1, 1, 1, 0.82)); g.add_point(0.75, Color(1, 1, 1, 0.3))
	cloud_tex = GradientTexture2D.new(); cloud_tex.gradient = g; cloud_tex.width = 64; cloud_tex.height = 64; cloud_tex.fill = GradientTexture2D.FILL_RADIAL
	cloud_tex.fill_from = Vector2(0.5, 0.5); cloud_tex.fill_to = Vector2(0.5, 0.0)
	var sh := Shader.new(); sh.code = PART
	for push in [-2, -1, 1, 2]:
		var m := ShaderMaterial.new(); m.shader = sh; m.set_shader_parameter("push", float(push)); m.set_shader_parameter("cut", 3.0); part_mats[push] = m
	add_to_group("light_painter")       # the fireflies light the ground under them (paint_light)

static func frames(name: String) -> Array:
	## The frames of one of the life band's strips (art_src/art92_ambient_life.py): AtlasTextures, left to right.
	if _fr.has(name): return _fr[name]
	var out := []
	var m: Dictionary = DB.props.get(name, {})
	if not m.is_empty():
		var n := maxi(1, int(m.get("frames", 1))); var fw := int(m.w) / n
		for i in n: out.append(DB.atlas("world/props", Rect2(int(m.x) + i * fw, int(m.y), fw, int(m.h))))
	_fr[name] = out; return out

static func life_mode() -> String:
	var m := String(G.settings.get("life", "full"))
	return m if m in MODES else "full"

static func idle_pose(tm: float, seed: int, row: int) -> Array:
	## [frame, flip or -1]: someone standing still breathes (the sheet's two idle frames), and now and then looks to one side and then the
	## other (1.29.0: a half turn each way), or puts their hands on their hips. row: 0 side, 1 front, 2 back, as they face. With Scene life off, only the breath.
	var breath := int(tm * 1.4) % 2
	if life_mode() == "off" or row == 0: return [row * 17 + breath, -1]
	var per := 9.0 + float(absi(seed) % 5) * 1.1; var c := fmod(tm + float(absi(seed) % 97) * 0.37, per)
	if c > per - 2.8:                                                  # a look round: one way, then the other
		var first := absi(seed) % 2 == 0
		return [Looks.at(3 if row == 1 else 4, breath), 1 if (c < per - 1.4) == first else 0]
	if row == 1 and c > per * 0.30 and c < per * 0.30 + 2.6 and absi(seed) % 3 != 0: return [Looks.last(1, Looks.HIPS), -1]      # hands on the hips
	return [row * 17 + breath, -1]

# ------------------------------------------------------------------ each frame
func _process(dt: float) -> void:
	if world == null or world.player == null or world.cam == null: return
	var t0 := Time.get_ticks_usec()
	var want := life_mode()
	if want != mode: _set_mode(want)
	if mode == "off": return
	t += dt
	place = world.atmos.where() if world.atmos != null else "meadow"
	outdoors = world.zone.is_empty() and place != "shop"
	dark = Lighting.me.dark if Lighting.me != null else 0.0
	wind = Vector2(4.0 + 2.5 * sin(t * 0.13), 0.6 * sin(t * 0.07)) if outdoors else Vector2(0.4 * sin(t * 0.21), 0.0)      # 0.92.1: no wind indoors or underground
	scan_t -= dt
	if scan_t <= 0.0: scan_t = 0.8; _scan()
	think_t -= dt
	if think_t <= 0.0: think_t = 0.25; _think()
	_step_critters(dt); _step_flocks(dt); _step_motes(dt); _step_glows(dt); _step_ripples(dt)
	part_t -= dt
	if part_t <= 0.0: part_t = 0.05; _part(0.05)
	floor_node.queue_redraw(); air_node.queue_redraw(); glow_node.queue_redraw()
	cloud_node.visible = mode == "full" and outdoors and _cloud_k() > 0.01
	if cloud_node.visible: cloud_node.queue_redraw()
	stats.critters = critters.size(); stats.motes = motes.size(); stats.glows = glows.size(); stats.ripples = ripples.size(); stats.parted = parted.size()
	stats.usec = Time.get_ticks_usec() - t0

func _set_mode(m: String) -> void:
	## Switching Scene life: everything is put away, and the old motes and chimney smoke come back on Off.
	mode = m; clear()
	var off := m == "off"
	floor_node.visible = not off; air_node.visible = not off; glow_layer.visible = not off; cloud_node.visible = false
	get_tree().call_group("chimney_smoke", "set_emitting", off)        # the town's own smoke (Town._chimney) only on Off: ours is drawn on whole pixels
	if world.atmos != null: world.atmos.mote_kind = "?"                # the atmosphere looks again at what drifts in the air (takes_air)

func clear() -> void:
	## Puts every critter and mote away (a door, a change of place, a change of setting).
	for c in critters: _free_sprite(c.s)
	critters.clear(); flocks.clear(); motes.clear(); glows.clear(); ripples.clear()
	for id in parted.keys():
		var e: Array = parted[id]
		if is_instance_valid(e[0]): (e[0] as Sprite2D).material = e[1]
	parted.clear()

func takes_air(kind: String) -> bool:
	## Whether this draws the atmosphere's motes of a kind in its own way (fireflies, embers, spores, sparkles, dust), so Atmosphere's
	## older particles stand down. On Off it draws none.
	return mode != "" and mode != "off" and kind in ["fireflies", "embers", "spores", "sparkles", "dust"]

func k_mode() -> float: return 0.5 if mode == "low" else 1.0

func census() -> Dictionary:
	## How many of each thing are about right now (for the tests and the peek): critters by kind, motes and glows by kind.
	var out := {}
	for c in critters: var key := String(c.get("kind", c.k)); out[key] = int(out.get(key, 0)) + 1
	for m in motes: out[String(m.k)] = int(out.get(String(m.k), 0)) + 1
	for m in glows: out[String(m.k)] = int(out.get(String(m.k), 0)) + 1
	for r in ripples: out[String(r.k)] = int(out.get(String(r.k), 0)) + 1
	return out

func view() -> Rect2:
	var ct: Transform2D = world.get_viewport().get_canvas_transform(); var vs: Vector2 = world.get_viewport().get_visible_rect().size
	return ct.affine_inverse() * Rect2(Vector2.ZERO, vs)

# ------------------------------------------------------------------ looking round (a few times a second)
func _scan() -> void:
	## What is on screen that life gathers round: flowers, trees, crystals, vents, open water and shallows, lava, fires, chimneys, plants.
	for k in scan: (scan[k] as Array).clear()
	if not outdoors and place == "shop":                               # 0.92.1: indoors, the stoves and furnaces smoke, the alchemist's bench steams, and dust drifts in the lamplight
		scan["hearths"] = []; scan["stills"] = []; scan["lamps"] = []
		var vi := view().grow(32.0)
		for n0 in get_tree().get_nodes_in_group("light_spot"):
			var l0 := n0 as LightSpot
			if l0 == null or not l0.is_visible_in_tree() or not vi.has_point(l0.global_position): continue
			if l0.kind == "hearth": scan.hearths.append(l0.global_position)
			elif l0.kind == "magic": scan.stills.append(l0.global_position)
			elif l0.kind in ["lamp", "candle", "window"]: scan.lamps.append(l0.global_position)
		return
	var v := view().grow(32.0)
	var ids := _id_map()
	for n in world.ents.get_children():
		var s := n as Sprite2D
		if s == null or not s.visible or not v.has_point(s.position): continue
		var id: String = ids.get(s.texture, "")
		if id == "": continue
		var m: Dictionary = DB.props[id]
		if id in FLOWER_IDS or blooms(id): scan.flowers.append(s.position + Vector2(0, -int(m.h) * 0.5 + 2))
		if id.begins_with("tree_") and not id in ["tree_dead0", "tree_charred0", "tree_snag0", "tree_crystaltree0"]: scan.trees.append([s.position, int(m.w), int(m.h), id])
		if id == "tree_blossom0": scan.blossoms.append([s.position, int(m.w), int(m.h)])
		if id in CRYSTAL_IDS: scan.crystals.append([s, int(m.w), int(m.h)])
		if id == "vent": scan.vents.append(s.position)
		if m.has("fume"): var fm: Array = m.fume; var fs := -1.0 if s.flip_h else 1.0; scan.fumes.append([s.position + Vector2(float(fm[1]) * fs, -float(fm[2])), String(fm[0]), float(fm[3])])      # 1.18.0: what smokes or steams of itself: [smoke or steam, across, up, how thick]
		if m.get("hot", false): scan.hots.append(s.position + Vector2(0, -4))
		if _parts.has(id): scan.plants.append(s)
	if world.zone.is_empty():
		var t0: Vector2i = world.tile_of(v.position); var t1: Vector2i = world.tile_of(v.end)
		var gw: int = int(world.gi.water); var gw2: int = int(world.gi.water2); var gl: int = int(world.gi.get("lava", -1)); var gs: int = int(world.gi.get("sand", -1))
		for ty in range(maxi(1, t0.y), mini(World.NH - 1, t1.y + 1)):
			for tx in range(maxi(1, t0.x), mini(World.N - 1, t1.x + 1)):
				var i: int = ty * World.N + tx; var g: int = world.ground[i]
				if g == gw or g == gw2:
					var open := true
					for o in [-1, 1, -World.N, World.N, -World.N - 1, -World.N + 1, World.N - 1, World.N + 1]:
						var gn: int = world.ground[i + o]
						if gn != gw and gn != gw2: open = false; break
					if open: scan.open.append(Vector2i(tx, ty))
					else: scan.shore.append(Vector2i(tx, ty))
				elif g == gl: scan.lava.append(Vector2i(tx, ty))
				elif g == gs and (tx + ty) % 2 == 0: scan.sand.append(Vector2i(tx, ty))
	if below():
		var a0 := Dig.t_of(v.position); var a1 := Dig.t_of(v.end)
		for ty in range(maxi(1, a0.y), mini(Dig.H - 1, a1.y + 1)):
			for tx in range(maxi(1, a0.x), mini(Dig.W - 1, a1.x + 1)):
				var gi_: int = ty * Dig.W + tx; if int(world.dig.danger.over.get(gi_, world.dig.gen.floor_[gi_])) == DigGen.F_LAVA and not world.dig.standing(tx, ty): scan.lava.append(Vector2i(tx + Dig.X0, ty + Dig.Y0))
	for n in get_tree().get_nodes_in_group("light_spot"):
		var l := n as LightSpot
		if l != null and l.kind in ["campfire", "brazier"] and l.is_visible_in_tree() and v.has_point(l.global_position): scan.fires.append(l.global_position)
	if place == "city" and world.town != null:
		var tw = world.town; var lit: Array = tw.get("chimney_lit") if tw.get("chimney_lit") != null else []
		for i in (tw.chimneys as Array).size():
			var cp: Vector2 = tw.chimneys[i]
			if v.grow(24.0).has_point(cp) and (i >= lit.size() or bool(lit[i])): scan.chimneys.append(cp)

static var _ids := {}
static var _parts := {}
static func blooms(id: String) -> bool: return id.begins_with("clump_") and not id.split("_")[2] in ["grass", "fern", "cap", "glowcap", "heap", "thorn", "cactus"]      # 1.20.0: a clump in flower
static func _id_map() -> Dictionary:
	## Each prop picture the life gathers round, by the texture it is drawn with (DB.prop_tex keeps one per prop), and which plants part
	## (_parts: low plants that sway and nothing can stand on, and flowers and ferns).
	if not _ids.is_empty(): return _ids
	for id in DB.props:
		var m: Dictionary = DB.props[id]
		var sid := String(id)
		var part: bool = (bool(m.get("sway", false)) and int(m.h) < 40 and not bool(m.get("solid", 0))) or sid.begins_with("flower_") or sid in ["fern", "pig_marigold", "pig_woad", "pig_madder", "pig_saffron"]
		if part: _parts[sid] = true
		if part or sid in FLOWER_IDS or blooms(sid) or sid.begins_with("tree_") or sid in CRYSTAL_IDS or sid == "vent" or m.has("fume") or m.get("hot", false):
			for lk in maxi(1, (m.get("looks", []) as Array).size()): _ids[DB.prop_tex(sid, lk)] = sid
	return _ids

func below() -> bool: return world.dig != null and world.dig.on()
func _open_spot(v: Rect2) -> Vector2:
	## Somewhere on screen that is open and that somebody has found, in the dig under the shop. INF if there is hardly any of that.
	for i in 8:
		var p := v.position + Vector2(randf() * v.size.x, randf() * v.size.y); var tt := Dig.t_of(p)
		if not world.dig.standing(tt.x, tt.y): return p
	return Vector2.INF
func _think() -> void:
	## What should be about here, now, and bringing in what is missing (a few at a time, so nothing pops in all at once).
	if not outdoors and world.zone.is_empty():
		if place == "shop": _indoors(view())
		return
	var dug := below(); var L: Dictionary = (LIFE.get(place, {}) if outdoors else (DIG.get(DigThemes.zone(Dig.lv), {}) if dug else UNDER.get(place, {})))
	var k := k_mode(); var h: float = G.hour(); var w: String = world.weather
	var day := outdoors and dark < 0.35 and h > 5.8 and h < 20.2; var night := dark > 0.55 or not outdoors
	var wet := w in ["rain", "snow", "ash"]; var calm := 0.35 if w == "fog" else (0.0 if wet else 1.0)
	var v := view()
	if not day or calm <= 0.0:                                         # night, or rain: what flies by day goes (up and away), and the flocks lift
		for c in critters:
			if c.k in ["butterfly", "bee", "dragonfly"]: c.leave = true
		for f in flocks: f.t = minf(float(f.t), 0.0)
	# critters by day
	if day and calm > 0.0:
		_fill("butterfly", int(round(float(L.get("butterfly", 0)) * k * calm)), scan.flowers.size() > 0)
		_fill("bee", int(round(float(L.get("bee", 0)) * k * calm)), scan.flowers.size() > 0)
		_fill("dragonfly", int(round(float(L.get("dragonfly", 0)) * k * calm)), scan.shore.size() > 4)
		flock_cd -= 0.25
		if L.has("flock") and flock_cd <= 0.0 and flocks.size() < (2 if mode == "full" else 1):
			flock_cd = randf_range(9.0, 20.0) / (float(L.get("flock_k", 1.0)) * k)
			if randf() < float(L.get("flock_k", 1.0)): _new_flock(String(L.flock), v)
		glider_cd -= 0.25
		if int(L.get("gliders", 0)) > 0 and glider_cd <= 0.0 and scan.open.size() > 30:
			glider_cd = randf_range(2.0, 5.0)
			if _count("glider") < int(round(float(L.gliders) * k)): _new_glider(v)
	# fish and glints on the water
	if outdoors and not scan.open.is_empty():
		fish_cd -= 0.25
		if fish_cd <= 0.0 and L.has("fish") and not wet:
			fish_cd = randf_range(3.0, 8.0) / (float(L.fish) * k)
			_new_fish()
		var gw := int(round((10.0 if not night else 4.0) * k * clampf(scan.open.size() / 60.0, 0.25, 1.0)))
		for i in 2:
			if _count_m("glint_w") < gw: _new_mote("glint_w", v)
	# what drifts
	for kind in ["leaves", "petals", "sand", "dust", "snow", "ash", "drip", "crumb"]:
		if not L.has(kind): continue
		var n: float = float(L.get("leaf_n", 0)) if kind == "leaves" else float(L[kind])
		if kind == "petals": n = minf(n, 4.0 * scan.blossoms.size())
		if kind in ["sand", "dust"] and not dug and (night or wet or w == "fog"): n = 0.0
		if kind == "leaves" and scan.trees.is_empty() and not dug: n *= 0.3
		if kind == "snow" and w == "snow" and not dug: n *= 0.4
		if kind == "ash" and w == "ash" and not dug: n *= 0.4
		var want := int(round(n * k))
		for i in 2:
			if _count_m(kind) < want: _new_mote(kind, v)
	# smoke and steam
	if L.get("smoke", false) or not scan.fires.is_empty() or not scan.fumes.is_empty() or (L.get("steam", false) and not scan.vents.is_empty()): _smoke(v)
	# what glows
	var ff := int(round(float(L.get("fireflies", 0)) * k * (1.0 if w == "clear" or dug else 0.4))) if night and (outdoors or dug) else 0
	for i in 2:
		if _count_g("firefly") < ff: _new_glow("firefly", v)
	for kind in ["embers", "spores", "glints", "sparkle"]:
		if not L.has(kind): continue
		var n2 := int(round(float(L[kind]) * k * (1.0 if kind != "spores" else lerpf(0.7, 1.2, dark))))
		if kind == "glints": n2 = mini(n2, scan.crystals.size() * 2)
		for i in 2:
			if _count_g(kind) < n2: _new_glow(kind, v)

func _count(kind: String) -> int:
	var n := 0
	for c in critters:
		if c.k == kind: n += 1
	return n
func _count_m(kind: String) -> int:
	var n := 0
	for m in motes:
		if m.k == kind: n += 1
	return n
func _count_g(kind: String) -> int:
	var n := 0
	for m in glows:
		if m.k == kind: n += 1
	return n

# ------------------------------------------------------------------ critters
func _sprite(fr: Array) -> Sprite2D:
	var s: Sprite2D = pool.pop_back() if not pool.is_empty() else null
	if s == null: s = Sprite2D.new(); s.centered = false; crit_root.add_child(s)
	s.texture = fr[0]; s.visible = true; s.flip_h = false; s.modulate = Color.WHITE; return s

func _free_sprite(s: Sprite2D) -> void:
	if is_instance_valid(s): s.visible = false; pool.append(s)

func _fill(kind: String, want: int, can: bool) -> void:
	if not can or _count(kind) >= want: return
	match kind:
		"butterfly":
			var home: Vector2 = scan.flowers[randi() % scan.flowers.size()]
			var col: String = ["white", "yellow", "orange", "blue", "white", "yellow"][randi() % 6] if place != "steppe" else ["yellow", "orange", "white"][randi() % 3]
			var c := {"k": kind, "fr": frames("life_butterfly_" + col), "home": home, "p": home + Vector2(randf_range(-40, 40), randf_range(-20, 20)), "h": randf_range(8, 16), "v": Vector2.ZERO, "turn": 0.0, "st": "fly", "rest": randf_range(3.0, 9.0), "ph": randf() * 6.0}
			c.s = _sprite(c.fr); critters.append(c)
		"bee":
			var home2: Vector2 = scan.flowers[randi() % scan.flowers.size()]
			var c2 := {"k": kind, "fr": frames("life_bee"), "home": home2, "p": home2, "h": 6.0, "v": Vector2.ZERO, "ang": randf() * TAU, "st": "orbit", "next": randf_range(3.0, 7.0), "ph": randf() * 6.0}
			c2.s = _sprite(c2.fr); critters.append(c2)
		"dragonfly":
			var at: Vector2i = scan.shore[randi() % scan.shore.size()]; var p := Vector2(at) * 16.0 + Vector2(8, 8)
			var c3 := {"k": kind, "fr": frames("life_dragonfly_" + ("red" if randf() < 0.35 else "blue")), "p": p, "h": randf_range(9, 14), "v": Vector2.ZERO, "st": "hover", "t": randf_range(0.3, 1.5), "goal": p, "ph": randf() * 6.0}
			c3.s = _sprite(c3.fr); critters.append(c3)

func _step_critters(dt: float) -> void:
	var v := view().grow(MARGIN); var hero: Vector2 = world.player.position
	for i in range(critters.size() - 1, -1, -1):
		var c: Dictionary = critters[i]
		if c.k in ["bird", "glider"]: continue                         # flocks and gliders move in _step_flocks
		c.ph += dt
		if c.get("leave", false):                                      # off up and away (dusk, rain): gone once high or off the screen
			c.p += Vector2(14.0 if not c.s.flip_h else -14.0, -6.0) * dt; c.h = float(c.h) + 16.0 * dt; c.s.texture = c.fr[int(c.ph * 14.0) % c.fr.size()]
			if float(c.h) > 60.0: c.gone = true
		else:
			match String(c.k):
				"butterfly": _butterfly(c, dt, hero)
				"bee": _bee(c, dt, hero)
				"dragonfly": _dragonfly(c, dt, hero)
		if not v.has_point(c.p) or c.get("gone", false):
			_free_sprite(c.s); critters.remove_at(i); continue
		_place(c)

func _place(c: Dictionary) -> void:
	## A critter's sprite: its ground point is its place (so it sorts with what stands), drawn up by its height, on whole pixels.
	var s: Sprite2D = c.s; var tx: AtlasTexture = s.texture
	s.position = (c.p as Vector2).round()
	s.offset = Vector2(-floorf(tx.region.size.x / 2.0), -tx.region.size.y - roundf(float(c.h)) + 1.0)

func _butterfly(c: Dictionary, dt: float, hero: Vector2) -> void:
	var to_hero: Vector2 = (c.p as Vector2) - hero
	if c.st == "rest":
		c.rest -= dt; c.s.texture = c.fr[0 if fmod(c.ph, 1.6) < 1.1 else 2]           # wings open in the sun, folded now and then
		if c.rest <= 0.0 or to_hero.length() < 26.0: c.st = "fly"; c.rest = randf_range(4.0, 10.0); c.turn = 0.0
		return
	c.turn -= dt
	if c.turn <= 0.0:                                                  # a new heading every moment or so: the wandering flight
		c.turn = randf_range(0.25, 0.8); var to_home: Vector2 = (c.home as Vector2) - (c.p as Vector2)
		var dir := Vector2.from_angle(randf() * TAU)
		if to_home.length() > 36.0: dir = (dir + to_home.normalized() * 1.4).normalized()
		c.v = dir * randf_range(9.0, 17.0)
	if to_hero.length() < 30.0: c.v = (c.v as Vector2).lerp(to_hero.normalized() * 30.0, 0.2); c.h = minf(26.0, float(c.h) + dt * 14.0)      # shy: off and up
	c.p += c.v * dt
	c.h = clampf(float(c.h) + sin(c.ph * 5.0) * dt * 10.0 + randf_range(-4.0, 4.0) * dt, 6.0, 24.0)
	c.s.texture = c.fr[[0, 1, 2, 1][int(c.ph * 13.0) % 4]]
	c.s.flip_h = (c.v as Vector2).x < 0.0
	c.rest -= dt
	if c.rest <= 0.0 and (c.p as Vector2).distance_to(c.home) < 10.0 and to_hero.length() > 40.0:      # settles on the flower a while
		c.st = "rest"; c.rest = randf_range(2.0, 5.0); c.p = (c.home as Vector2) + Vector2(randf_range(-2, 2), 4); c.h = 6.0

func _bee(c: Dictionary, dt: float, hero: Vector2) -> void:
	c.next -= dt
	if c.st == "orbit":
		c.ang += dt * 3.2; var home: Vector2 = c.home
		c.p = home + Vector2(cos(c.ang) * 5.0, sin(c.ang) * 2.5); c.h = 5.0 + sin(c.ph * 3.0) * 1.5
		c.s.flip_h = cos(c.ang + PI / 2.0) < 0.0
		if (c.next <= 0.0 or (c.p as Vector2).distance_to(hero) < 18.0) and scan.flowers.size() > 0:
			var near := []
			for f in scan.flowers:
				if (f as Vector2).distance_to(home) < 70.0 and (f as Vector2).distance_to(home) > 4.0: near.append(f)
			if not near.is_empty(): c.home = near[randi() % near.size()]; c.st = "go"
			c.next = randf_range(3.0, 7.0)
	else:
		var to: Vector2 = (c.home as Vector2) - (c.p as Vector2)
		if to.length() < 3.0: c.st = "orbit"
		else: c.p += to.normalized() * minf(to.length(), 28.0 * dt); c.s.flip_h = to.x < 0.0; c.h = lerpf(float(c.h), 8.0, dt * 3.0)
	c.s.texture = c.fr[int(c.ph * 24.0) % 2]

func _dragonfly(c: Dictionary, dt: float, hero: Vector2) -> void:
	c.t -= dt
	if c.st == "hover":
		c.h = 11.0 + sin(c.ph * 4.0) * 1.2; c.s.texture = c.fr[int(c.ph * 18.0) % 2]
		if c.t <= 0.0 or (c.p as Vector2).distance_to(hero) < 24.0:
			var goal: Vector2 = c.p
			if not scan.shore.is_empty():
				for k in 6:
					var at: Vector2i = scan.shore[randi() % scan.shore.size()]; var cand := Vector2(at) * 16.0 + Vector2(randf_range(2, 14), randf_range(2, 14))
					if cand.distance_to(c.p) > 24.0 and cand.distance_to(c.p) < 110.0 and cand.distance_to(hero) > 30.0: goal = cand; break
			c.goal = goal; c.st = "dart"; c.t = 1.5
	else:
		var to: Vector2 = (c.goal as Vector2) - (c.p as Vector2)
		c.s.texture = c.fr[1]; c.s.flip_h = to.x < 0.0
		if to.length() < 2.0 or c.t <= 0.0: c.st = "hover"; c.t = randf_range(0.6, 2.4)
		else: c.p += to.normalized() * minf(to.length(), 80.0 * dt)

# ------------------------------------------------------------------ birds
func _land_spot(v: Rect2, on: String) -> Vector2:
	## Open ground in view for a flock to come down on: on land, nothing standing there, not near anyone, not at the very edge.
	var hero: Vector2 = world.player.position; var inner := v.grow(-28.0)
	if inner.size.x < 40.0 or inner.size.y < 40.0: return Vector2.INF
	for k in 16:
		var p := Vector2(randf_range(inner.position.x, inner.end.x), randf_range(inner.position.y, inner.end.y))
		if p.distance_to(hero) < 80.0 or world.blocked(p) or world.blocked(p + Vector2(12, 0)) or world.blocked(p - Vector2(12, 0)): continue
		if on == "sand" and not scan.sand.is_empty() and world.ground_at(world.tile_of(p)) != int(world.gi.get("sand", -1)): continue
		var near := false
		for o in _others():
			if p.distance_to(o) < 70.0: near = true
		if not near: return p
	return Vector2.INF

func _others() -> Array:
	## Where everyone playing stands (the birds keep away from all of them).
	var out := [world.player.position]
	for id in Net.peers:
		var n = (Net.peers[id] as Dictionary).get("node")
		if is_instance_valid(n) and (n as Node2D).visible: out.append((n as Node2D).position)
	return out

func _new_flock(kind: String, v: Rect2) -> void:
	var land := _land_spot(v, String(FLOCK[kind].on))
	if land == Vector2.INF: return
	var f := {"kind": kind, "birds": [], "st": "in", "t": randf_range(18.0, 40.0)}
	var from_left := randf() < 0.5; var fr := frames("life_" + kind)
	var n: int = randi_range(int(FLOCK[kind].n[0]), int(FLOCK[kind].n[1]))
	if mode == "low": n = maxi(2, n - 1)
	for i in n:
		var goal := land + Vector2(randf_range(-16, 16), randf_range(-8, 8))
		if world.blocked(goal): goal = land
		var start := Vector2(v.position.x - 20.0 if from_left else v.end.x + 20.0, goal.y + randf_range(-40, 10))
		var b := {"k": "bird", "kind": kind, "fr": fr, "p": start, "h": randf_range(50, 75), "goal": goal, "st": "in", "t": randf_range(0.0, 0.6), "ph": randf() * 3.0, "v": Vector2.ZERO, "vh": 0.0, "act": 0.0}
		b.h0 = b.h; b.d0 = maxf(1.0, start.distance_to(goal)); b.s = _sprite(fr); b.s.flip_h = not from_left
		critters.append(b); f.birds.append(b)
	flocks.append(f)

func _new_glider(v: Rect2) -> void:
	## A gull gliding in wide circles over the sea, now and then beating its wings.
	var at: Vector2i = scan.open[randi() % scan.open.size()]; var c := Vector2(at) * 16.0 + Vector2(8, 8)
	var fr := frames("life_gull")
	var g := {"k": "glider", "fr": fr, "c": c, "r": randf_range(40.0, 80.0), "ang": randf() * TAU, "w": randf_range(0.35, 0.55) * (1.0 if randf() < 0.5 else -1.0), "h": randf_range(36.0, 56.0), "ph": randf() * 5.0, "life": randf_range(14.0, 30.0)}
	g.p = c + Vector2(cos(g.ang), sin(g.ang) * 0.6) * float(g.r); g.s = _sprite(fr); critters.append(g)

func _step_flocks(dt: float) -> void:
	var v := view(); var vm := v.grow(MARGIN); var people := _others()
	for fi in range(flocks.size() - 1, -1, -1):
		var f: Dictionary = flocks[fi]; f.t -= dt
		var flee: float = float(FLOCK[f.kind].flee); var spook := Vector2.INF
		for b in f.birds:
			for o in people:
				if (b.p as Vector2).distance_to(o) < flee and b.st != "away": spook = o
		if (spook != Vector2.INF or f.t <= 0.0) and f.st != "away":          # someone walked up (or they have had their fill): all of them go at once
			f.st = "away"
			for b in f.birds:
				var from: Vector2 = spook if spook != Vector2.INF else (b.p as Vector2) + Vector2(randf_range(-1, 1), 1)
				b.st = "away"; b.v = ((b.p as Vector2) - from).normalized().rotated(randf_range(-0.5, 0.5)) * float(FLOCK[f.kind].speed) * randf_range(1.1, 1.4); b.vh = randf_range(34.0, 48.0); b.t = randf_range(0.0, 0.25)
			if spook != Vector2.INF and spook.distance_to(world.player.position) < 1.0: Sfx.play("rustle", 0.22, 0.3)
		var alive := []
		for b in f.birds:
			if _bird(b, dt, vm): alive.append(b)
			else: _free_sprite(b.s); critters.erase(b)
		f.birds = alive
		if alive.is_empty(): flocks.remove_at(fi)
	for i in range(critters.size() - 1, -1, -1):
		var g: Dictionary = critters[i]
		if g.k != "glider": continue
		g.ph += dt; g.life -= dt; g.ang += float(g.w) * dt * 30.0 / float(g.r)
		var p: Vector2 = (g.c as Vector2) + Vector2(cos(g.ang), sin(g.ang) * 0.6) * float(g.r)
		if g.life < 0.0: g.c += Vector2(signf(float(g.w)) * 40.0, -20.0) * dt; g.h += dt * 6.0      # drifts off
		var dx := p.x - (g.p as Vector2).x; g.p = p
		var beat := fmod(g.ph, 4.5) < 1.0
		g.s.texture = g.fr[[3, 4, 5, 4][int(g.ph * 9.0) % 4]] if beat else g.fr[4]
		if absf(dx) > 0.01: g.s.flip_h = dx < 0.0
		if g.life < -12.0 or not vm.grow(60.0).has_point(p): _free_sprite(g.s); critters.remove_at(i); continue
		_place(g)

func _bird(b: Dictionary, dt: float, vm: Rect2) -> bool:
	## One bird of a flock: flying in and settling, pecking and hopping about, or off and away. False once it has gone.
	b.ph += dt
	if not vm.grow(200.0).has_point(b.p) and (b.st != "in" or not vm.grow(200.0).has_point(b.goal)): return false      # left far behind (a door, a flight)
	match String(b.st):
		"in":
			b.t -= dt
			if b.t > 0.0: b.s.visible = false; return true
			b.s.visible = true
			var to: Vector2 = (b.goal as Vector2) - (b.p as Vector2); var step := minf(to.length(), float(FLOCK[b.kind].speed) * dt)
			b.p += to.normalized() * step; b.h = float(b.h0) * clampf(to.length() / float(b.d0), 0.0, 1.0)
			b.s.flip_h = to.x < 0.0
			b.s.texture = b.fr[BIRD_F.level] if to.length() < 22.0 else b.fr[[3, 4, 5, 4][int(b.ph * 11.0) % 4]]      # beats its wings, then glides in
			if to.length() < 0.5: b.st = "ground"; b.h = 0.0; b.act = randf_range(0.3, 1.2); b.s.texture = b.fr[BIRD_F.stand]
		"ground":
			b.act -= dt
			if b.get("hop", 0.0) > 0.0:
				b.hop -= dt; b.p += Vector2(-1.0 if b.s.flip_h else 1.0, 0.0) * 22.0 * dt; b.h = 2.0 * sin(clampf(1.0 - float(b.hop) / 0.18, 0.0, 1.0) * PI)
				if b.hop <= 0.0: b.h = 0.0; b.s.texture = b.fr[BIRD_F.stand]
			elif b.act <= 0.0:
				var r := randf()
				if r < 0.45: b.s.texture = b.fr[BIRD_F.peck]; b.act = randf_range(0.2, 0.45)
				elif r < 0.72:
					var ahead: Vector2 = (b.p as Vector2) + Vector2(-5.0 if b.s.flip_h else 5.0, 0.0)
					if not world.blocked(ahead): b.hop = 0.18; b.s.texture = b.fr[BIRD_F.hop]
					b.act = randf_range(0.3, 0.9)
				elif r < 0.86: b.s.flip_h = not b.s.flip_h; b.s.texture = b.fr[BIRD_F.stand]; b.act = randf_range(0.4, 1.2)
				else: b.s.texture = b.fr[BIRD_F.stand]; b.act = randf_range(0.5, 1.6)
		"away":
			b.t -= dt
			if b.t > 0.0: return true
			b.p += b.v * dt; b.h += float(b.vh) * dt; b.s.flip_h = (b.v as Vector2).x < 0.0
			b.s.texture = b.fr[[3, 4, 5, 4][int(b.ph * 14.0) % 4]]
			if not vm.has_point(b.p) or float(b.h) > 160.0: return false
	_place(b); return true

# ------------------------------------------------------------------ water: fish, rings, glints
func _new_fish() -> void:
	var at: Vector2i = scan.open[randi() % scan.open.size()]; var p := Vector2(at) * 16.0 + Vector2(randi_range(3, 12), randi_range(4, 12))
	var dir := 1.0 if randf() < 0.5 else -1.0
	ripples.append({"k": "fish", "p": p, "t": 0.0, "dir": dir})
	ripples.append({"k": "ripple", "p": p, "t": 0.0})

func _step_ripples(dt: float) -> void:
	for i in range(ripples.size() - 1, -1, -1):
		var r: Dictionary = ripples[i]; r.t += dt
		if r.k == "fish" and float(r.t) >= 0.62 and not r.get("in", false):
			r["in"] = true; var at: Vector2 = (r.p as Vector2) + Vector2(10.0 * float(r.dir), 0.0)
			ripples.append({"k": "ripple", "p": at, "t": 0.0}); ripples.append({"k": "splash", "p": at, "t": 0.0})
		var life: float = {"fish": 0.62, "ripple": 1.5, "splash": 0.4}[r.k]
		if float(r.t) > life: ripples.remove_at(i)

# ------------------------------------------------------------------ motes: what drifts
func _new_mote(kind: String, v: Rect2) -> void:
	var m := {"k": kind, "t": 0.0, "h": 0.0, "v": Vector2.ZERO, "vh": 0.0, "ph": randf() * TAU}
	var top := v.position.y; var w := v.size.x; var at_ := Vector2.INF
	if below():
		at_ = _open_spot(v)
		if at_ == Vector2.INF: return
	match kind:
		"drip", "crumb":
			m.h = randf_range(46.0, 66.0); m.vh = 0.0; m.life = 6.0; m["drip"] = kind == "drip"; m["n"] = 1 if kind == "drip" else randi_range(3, 6); m.p = Vector2.ZERO
		"leaves":
			var cols: Array = ((LIFE.get(place, {}) if at_ == Vector2.INF else DIG.get(DigThemes.zone(Dig.lv), {})) as Dictionary).get("leaves", ["green"])
			m.fr = frames("life_leaf_" + String(cols[randi() % cols.size()]))
			if not scan.trees.is_empty():
				var tr: Array = scan.trees[randi() % scan.trees.size()]; var tp: Vector2 = tr[0]
				m.p = tp + Vector2(randf_range(-0.4, 0.4) * float(tr[1]), randf_range(0.0, 12.0)); m.h = randf_range(0.45, 0.8) * float(tr[2])
			else: m.p = Vector2(v.position.x + randf() * w, top + randf() * v.size.y); m.h = randf_range(30.0, 70.0)
			m.vh = -randf_range(7.0, 11.0); m.life = 30.0
		"petals":
			var bt: Array = scan.blossoms[randi() % scan.blossoms.size()] if not scan.blossoms.is_empty() else [v.get_center(), 50, 70]
			m.fr = frames("life_petal"); m.p = (bt[0] as Vector2) + Vector2(randf_range(-0.4, 0.4) * float(bt[1]), randf_range(-2.0, 14.0)); m.h = randf_range(0.45, 0.75) * float(bt[2])
			m.vh = -randf_range(4.0, 7.0); m.life = 30.0
		"snow":
			m.p = Vector2(v.position.x + randf() * w, top + randf() * v.size.y); m.h = randf_range(20.0, 90.0); m.vh = -randf_range(5.0, 9.0); m.life = randf_range(6.0, 11.0); m.big = randf() < 0.2
		"ash":
			m.p = Vector2(v.position.x + randf() * w, top + randf() * v.size.y); m.h = randf_range(20.0, 90.0); m.vh = -randf_range(3.5, 6.0); m.life = randf_range(6.0, 11.0); m.big = randf() < 0.25
		"sand":
			m.p = Vector2(v.end.x + randf_range(-0.3, 0.05) * w, top + randf() * v.size.y); m.h = randf_range(0.0, 6.0); m.v = Vector2(-randf_range(55.0, 85.0), randf_range(-3.0, 3.0)); m.life = randf_range(0.8, 1.6); m.len = randi_range(2, 4)
		"dust":
			m.p = Vector2(v.position.x + randf() * w, top + randf() * v.size.y); m.h = randf_range(3.0, 22.0); m.v = Vector2(randf_range(5.0, 12.0), randf_range(-2.0, 2.0)); m.life = randf_range(3.0, 6.0)
		"glint_w":
			if scan.open.is_empty(): return
			var at: Vector2i = scan.open[randi() % scan.open.size()]
			m.p = Vector2(at) * 16.0 + Vector2(randi_range(1, 13), randi_range(1, 14)); m.life = randf_range(1.4, 3.0); m.len = randi_range(2, 3); m.v = Vector2(randf_range(2.0, 4.0), 0.0)
	if at_ != Vector2.INF:
		m.p = at_
		if kind == "leaves": m.h = randf_range(30.0, 60.0)
		if kind == "sand": m.v = Vector2(-randf_range(16.0, 30.0), randf_range(-2.0, 5.0)); m.life = randf_range(0.8, 1.6)
	motes.append(m)

func _smoke(v: Rect2) -> void:
	## Puffs from every lit chimney on screen (Town.chimneys), every campfire and brazier, and steam off vents. A puff rises, drifts with the
	## wind, grows a size every so often (each size is drawn: nothing is scaled) and fades.
	var k := k_mode(); var cap := int(70 * k)
	var srcs := []
	for c in scan.chimneys: srcs.append([c, "smoke", 0.9])
	for f in scan.fires: srcs.append([(f as Vector2) + Vector2(0, -10), "smoke", 0.7])
	if (LIFE.get(place, {}) as Dictionary).get("steam", false):
		for vp in scan.vents:
			if absi(hash(Vector2i(vp))) % 3 == 0: srcs.append([(vp as Vector2) + Vector2(0, -6), "steam", 0.7])      # a third of the vents are steaming at any time
	srcs.append_array(scan.fumes)                                     # 1.18.0
	for s in srcs:
		if motes.size() >= cap + 40: break
		if randf() > float(s[2]) * k * 0.5: continue                     # about a puff a second from each on Full
		var steam: bool = s[1] == "steam"
		var m := {"k": s[1], "p": (s[0] as Vector2) + Vector2(randf_range(-1.5, 1.5), 0.0), "h": 0.0, "v": Vector2(randf_range(-1.0, 1.0), -randf_range(7.0, 10.0) if not steam else -randf_range(10.0, 14.0)), "vh": 0.0,
			"t": 0.0, "life": randf_range(2.6, 3.6) if not steam else randf_range(1.4, 2.0), "fr": frames("life_" + String(s[1])), "a": randf_range(0.28, 0.38) if not steam else randf_range(0.26, 0.36), "ph": randf() * TAU}
		motes.append(m)

func _indoors(v: Rect2) -> void:
	## 0.92.1: life in the shop: a thin smoke from each stove and furnace (the hearth lights), a little steam off the alchemist's bench, and
	## dust hanging in the light of the lamps, candles and windows. All of it under the light map, so it shows where the light falls.
	var k := k_mode()
	for hp in scan.get("hearths", []):
		if randf() < 0.35 * k:
			motes.append({"k": "smoke", "p": (hp as Vector2) + Vector2(randf_range(-2.0, 2.0), -12.0), "h": 0.0, "v": Vector2(randf_range(-0.6, 0.6), -randf_range(6.0, 8.0)), "vh": 0.0,
				"t": 0.0, "life": randf_range(1.8, 2.6), "fr": frames("life_smoke"), "a": randf_range(0.18, 0.26), "ph": randf() * TAU})
	for sp in scan.get("stills", []):
		if randf() < 0.25 * k:
			motes.append({"k": "steam", "p": (sp as Vector2) + Vector2(randf_range(-2.0, 2.0), -8.0), "h": 0.0, "v": Vector2(randf_range(-0.6, 0.6), -randf_range(8.0, 11.0)), "vh": 0.0,
				"t": 0.0, "life": randf_range(1.0, 1.5), "fr": frames("life_steam"), "a": randf_range(0.2, 0.28), "ph": randf() * TAU})
	var lamps: Array = scan.get("lamps", [])
	if not lamps.is_empty():
		var want := int(round(minf(18.0, 3.0 * lamps.size()) * k))
		for i in 2:
			if _count_m("dust_in") >= want: break
			var lp: Vector2 = lamps[randi() % lamps.size()]
			motes.append({"k": "dust_in", "p": lp + Vector2(randf_range(-26.0, 26.0), randf_range(-8.0, 30.0)), "h": randf_range(0.0, 10.0), "v": Vector2.ZERO, "vh": 0.0,
				"t": 0.0, "life": randf_range(4.0, 8.0), "ph": randf() * TAU})

func _step_motes(dt: float) -> void:
	var vm := view().grow(MARGIN); var dug := below()
	for i in range(motes.size() - 1, -1, -1):
		var m: Dictionary = motes[i]; m.t += dt; m.ph += dt
		match String(m.k):
			"leaves", "petals":
				if float(m.h) > 0.0:
					var sw := 9.0 if m.k == "leaves" else 12.0
					m.h = maxf(0.0, float(m.h) + float(m.vh) * dt); m.p += Vector2(cos(float(m.ph) * 1.7) * sw + wind.x * 0.8, 0.0) * dt
					if m.h <= 0.0: m.rest = randf_range(1.5, 3.0); m.life = float(m.t) + float(m.rest) + 1.0
			"snow", "ash":
				m.h = float(m.h) + float(m.vh) * dt; m.p += Vector2(wind.x * (1.0 if m.k == "snow" else 0.6) + sin(float(m.ph) * 1.3) * 3.0, 0.0) * dt
				if float(m.h) < 0.0: m.life = 0.0
			"sand", "dust", "glint_w":
				m.p += m.v * dt
			"drip", "crumb":
				if float(m.h) > 0.0:
					m.vh = float(m.vh) + 260.0 * dt * (1.0 if m.drip else 0.55); m.h = maxf(0.0, float(m.h) - float(m.vh) * dt)
					if m.h <= 0.0: m.life = float(m.t) + (0.42 if m.drip else 0.30); m["land"] = float(m.t)
			"dust_in":                                                     # 0.92.1: dust in the shop's lamplight, turning slowly as it hangs in the air
				m.p += Vector2(cos(float(m.ph) * 0.7) * 2.0, sin(float(m.ph) * 0.9) * 1.2 - 0.6) * dt
			"smoke", "steam":
				m.p += (m.v + Vector2(wind.x * 0.9, 0.0) * clampf(float(m.t) / 1.2, 0.0, 1.0)) * dt; m.v = (m.v as Vector2) * (1.0 - 0.1 * dt)
		if float(m.t) >= float(m.life) or not vm.has_point(m.p): motes.remove_at(i)
		elif dug and String(m.k) in ["leaves", "sand", "dust", "snow", "ash"]:      # nothing blows through rock
			var tt := Dig.t_of(m.p); if world.dig.standing(tt.x, tt.y): motes.remove_at(i)

# ------------------------------------------------------------------ glows: fireflies, embers, spores, glints
func _new_glow(kind: String, v: Rect2) -> void:
	var m := {"k": kind, "t": 0.0, "v": Vector2.ZERO, "ph": randf() * TAU}
	var p := Vector2(v.position.x + randf() * v.size.x, v.position.y + randf() * v.size.y)
	if below():
		p = _open_spot(v)
		if p == Vector2.INF: return
	match kind:
		"firefly":
			m.p = p; m.h = randf_range(4.0, 18.0); m.life = randf_range(8.0, 16.0); m.on = randf_range(0.0, 2.0); m.turn = 0.0
		"embers":
			var src := p
			var r := randf()
			var hv: Array = scan.vents + scan.hots
			if r < 0.45 and not hv.is_empty(): src = (hv[randi() % hv.size()] as Vector2) + Vector2(randf_range(-4, 4), -4)
			elif r < 0.8 and not scan.lava.is_empty(): src = Vector2(scan.lava[randi() % scan.lava.size()]) * 16.0 + Vector2(randf() * 16.0, randf() * 16.0)
			m.p = src; m.h = 0.0 if src != p else randf_range(0.0, 40.0); m.v = Vector2(randf_range(-3.0, 3.0), 0.0); m.vh = randf_range(12.0, 20.0); m.life = randf_range(1.4, 2.8)
		"spores":
			m.p = p; m.h = randf_range(0.0, 30.0); m.vh = randf_range(2.5, 5.5); m.life = randf_range(4.0, 7.0)
		"glints":
			if scan.crystals.is_empty(): return
			var cr: Array = scan.crystals[randi() % scan.crystals.size()]
			if not is_instance_valid(cr[0]): return                        # 0.99.0: a crystal's sprite can be gone (its chunk let go) before the scan is redone
			var s: Sprite2D = cr[0]
			var tx := s.texture as AtlasTexture; var img: Image = _atlas_img(tx)
			var got := false
			for k in 10:                                                  # a lit pixel of the crystal itself, in its upper part
				var lx := randi_range(1, int(cr[1]) - 2); var ly := randi_range(1, int(float(cr[2]) * 0.7))
				if img != null and img.get_pixel(int(tx.region.position.x) + lx, int(tx.region.position.y) + ly).a > 0.9:
					m.p = s.position + s.offset + Vector2(lx, ly); got = true; break
			if not got: return
			m.h = 0.0; m.life = randf_range(0.5, 0.8)
		"sparkle":
			m.p = p; m.h = randf_range(0.0, 20.0); m.vh = randf_range(-1.0, 2.0); m.life = randf_range(1.6, 3.0)
	glows.append(m)

static var _img_cache := {}
static func _atlas_img(tx: AtlasTexture) -> Image:
	## The atlas's picture, read once, for finding a crystal's own pixels.
	if tx == null or tx.atlas == null: return null
	if not _img_cache.has(tx.atlas):
		var im: Image = tx.atlas.get_image()
		if im != null and im.is_compressed(): im.decompress()
		_img_cache[tx.atlas] = im
	return _img_cache[tx.atlas]

func _step_glows(dt: float) -> void:
	var vm := view().grow(MARGIN)
	for i in range(glows.size() - 1, -1, -1):
		var m: Dictionary = glows[i]; m.t += dt; m.ph += dt
		match String(m.k):
			"firefly":
				m.turn -= dt
				if m.turn <= 0.0: m.turn = randf_range(0.6, 1.6); m.v = Vector2.from_angle(randf() * TAU) * randf_range(3.0, 8.0)
				m.p += m.v * dt; m.h = clampf(float(m.h) + sin(float(m.ph) * 0.9) * dt * 3.0, 3.0, 22.0)
			"embers":
				m.h = float(m.h) + float(m.vh) * dt; m.p += Vector2(sin(float(m.ph) * 4.0) * 6.0 + wind.x * 0.5, 0.0) * dt
			"spores", "sparkle":
				m.h = float(m.h) + float(m.vh) * dt; m.p += Vector2(sin(float(m.ph) * 0.8) * 3.0 + wind.x * 0.2, 0.0) * dt
		if float(m.t) >= float(m.life) or not vm.has_point(m.p): glows.remove_at(i)

func _firefly_k(m: Dictionary) -> float:
	## A firefly's light now: it glows for a second or two, goes dark a while, glows again (and fades in and out at the ends of its life).
	var c := fmod(float(m.t) + float(m.on), 3.4)
	var k := smoothstep(0.0, 0.5, c) * (1.0 - smoothstep(1.4, 2.1, c))
	return k * clampf(float(m.t) / 1.0, 0.0, 1.0) * clampf((float(m.life) - float(m.t)) / 1.0, 0.0, 1.0)

func paint_light(canvas: CanvasItem) -> void:
	## Lighting's light painter: each firefly lights a little of the ground under it, as it glows.
	if mode == "off" or Lighting.me == null: return
	var tex: Texture2D = Lighting.me.falloff
	for m in glows:
		if m.k != "firefly": continue
		var k := _firefly_k(m) * Lighting.me.lit_k
		if k < 0.05: continue
		var p: Vector2 = m.p; var r := 9.0
		canvas.draw_texture_rect(tex, Rect2(p - Vector2(r, r), Vector2(r, r) * 2.0), false, Color(0.40 * k, 0.46 * k, 0.16 * k))
	if outdoors or scan.lava.is_empty(): return
	for q in scan.lava:                                                  # lava lights the rock on both sides of it, breathing slowly
		var c: Vector2i = q
		if (c.x + c.y * 2) % 3 != 0: continue
		var pp := Vector2(c) * 16.0 + Vector2(8, 8); var b := 0.30 + 0.06 * sin(t * 1.3 + c.x * 0.9 + c.y * 0.6); var rr := 40.0; canvas.draw_texture_rect(tex, Rect2(pp - Vector2(rr, rr), Vector2(rr, rr) * 2.0), false, Color(1.0 * b, 0.42 * b, 0.12 * b))

# ------------------------------------------------------------------ grass that parts
func _part(dt: float) -> void:
	## Plants under someone's feet lean away from them, a whole pixel (two if right on top); when they step off, the plant springs back past
	## upright for a moment, then the wind has it again.
	var walkers := _others()
	var touched := {}
	for s in scan.plants:
		if not is_instance_valid(s) or not (s as Sprite2D).visible: continue
		var sp := s as Sprite2D; var best := 99.0; var dir := 0
		for o in walkers:
			var d: Vector2 = sp.position - (o as Vector2)
			if absf(d.y) > 7.0: continue
			var half: float = absf(sp.offset.x) * 0.6 + 4.0
			if absf(d.x) < half and absf(d.x) < best: best = absf(d.x); dir = 1 if d.x >= 0.0 else -1
		if dir == 0: continue
		var push: int = dir * (2 if best < absf(sp.offset.x) * 0.35 + 1.0 else 1)
		var id := sp.get_instance_id(); touched[id] = true
		if not parted.has(id): parted[id] = [sp, sp.material, push, 0.0]
		var e: Array = parted[id]; e[2] = push; e[3] = 0.0
		sp.material = part_mats[push]
	for id in parted.keys():
		if touched.has(id): continue
		var e: Array = parted[id]
		if not is_instance_valid(e[0]): parted.erase(id); continue
		var sp: Sprite2D = e[0]; e[3] = float(e[3]) + dt
		if float(e[3]) < 0.16: sp.material = part_mats[-signi(int(e[2]))]      # the spring back
		else: sp.material = e[1]; parted.erase(id)

# ------------------------------------------------------------------ cloud shadows
func _cloud_k() -> float:
	## How strong the cloud shadows are now: by day, out of doors, under a clear sky (none in fog, rain or snow, which are overcast).
	if not outdoors or place == "cave" or world.weather != "clear": return 0.0
	return clampf(1.0 - dark * 2.2, 0.0, 1.0)

func _draw_clouds() -> void:
	## Large soft shadows drifting with the wind, laid out on a grid in world space and moved by the shared clock, so everyone playing sees the
	## same ones. Each is a few overlapping soft ovals; multiplied over the world, they dim it by a few percent at most.
	var k := _cloud_k(); if k <= 0.01: return
	var v := view().grow(300.0); var drift := Vector2(float(G.state.time) * 5.0, float(G.state.time) * 1.2)
	var cell := Vector2(430.0, 300.0)
	var c0 := ((v.position - drift) / cell).floor(); var c1 := ((v.end - drift) / cell).ceil()
	for cy in range(int(c0.y), int(c1.y) + 1):
		for cx in range(int(c0.x), int(c1.x) + 1):
			var hsh := absi(hash(Vector2i(cx, cy) * 7 + Vector2i(1291, 337)))
			if hsh % 100 >= 65: continue                                 # about two cells in three hold a cloud: a fifth of the ground or so lies in shadow
			var mid := Vector2(cx + 0.2 + float(hsh % 61) / 100.0, cy + 0.2 + float((hsh / 61) % 61) / 100.0) * cell + drift
			var sz := Vector2(210.0 + float((hsh / 3721) % 160), 110.0 + float((hsh / 7) % 80))
			for j in 3:
				var o := Vector2(float((hsh >> (j * 4)) % 9 - 4) * sz.x * 0.09, float((hsh >> (j * 4 + 2)) % 7 - 3) * sz.y * 0.10)
				var s := sz * (1.0 - 0.18 * j)
				cloud_node.draw_texture_rect(cloud_tex, Rect2(mid + o - s / 2.0, s), false, Color(0.80, 0.84, 0.93, 0.5 * k))

# ------------------------------------------------------------------ drawing
func _draw_rings() -> void:
	## Where a drop from the roof has landed: a small ring going out.
	for m in motes:
		if String(m.k) != "drip" or not m.has("land"): continue
		var u := clampf((float(m.t) - float(m.land)) / 0.42, 0.0, 1.0); var r := 1.0 + 4.0 * u; var p: Vector2 = (m.p as Vector2).round(); var c := Color("bfe4f4", 0.75 * (1.0 - u))
		for q in 8: floor_node.draw_rect(Rect2((p + Vector2.from_angle(q * TAU / 8.0) * Vector2(r, r * 0.55)).round(), Vector2(1, 1)), c)
func _draw_floor() -> void:
	_draw_rings()
	## On the ground: the shadows of what flies or stands, glints and rings on the water, leaves and petals that have come down.
	var n := floor_node
	for c in critters:
		if not (c.s as Sprite2D).visible: continue
		var h: float = c.h; var p: Vector2 = (c.p as Vector2).round()
		if c.k in ["bee", "dragonfly"] or h > 48.0: continue
		var big: bool = c.k in ["bird", "glider"] and int(FLOCK.get(c.get("kind", ""), {}).get("big", 0)) == 1
		var a := SHADOW.a * clampf(1.0 - h / 60.0, 0.35, 1.0)
		var col := Color(SHADOW.r, SHADOW.g, SHADOW.b, a)
		if c.k == "butterfly": n.draw_rect(Rect2(p + Vector2(-1, 0), Vector2(3, 1)), col)
		elif big: n.draw_rect(Rect2(p + Vector2(-3, -1), Vector2(7, 1)), col); n.draw_rect(Rect2(p + Vector2(-2, 0), Vector2(5, 1)), col)
		else: n.draw_rect(Rect2(p + Vector2(-2, -1), Vector2(5, 1)), col); n.draw_rect(Rect2(p + Vector2(-1, 0), Vector2(3, 1)), col)
	var night := dark > 0.55
	for m in motes:
		var p2: Vector2 = (m.p as Vector2).round()
		match String(m.k):
			"glint_w":
				var a2 := sin(clampf(float(m.t) / float(m.life), 0.0, 1.0) * PI)
				var core := Color("e4f6fa") if not night else Color("a8c0ff"); var edge := Color("92c1e0") if not night else Color("7c9cff")
				var ln: int = m.len
				n.draw_rect(Rect2(p2, Vector2(ln, 1)), Color(core, a2 * (0.85 if not night else 0.5)))
				if ln >= 3: n.draw_rect(Rect2(p2 + Vector2(1, -1), Vector2(1, 1)), Color(edge, a2 * 0.5))
			"leaves", "petals":
				if float(m.h) <= 0.0:
					var fa := clampf((float(m.life) - float(m.t)) / 1.0, 0.0, 1.0); var tx: AtlasTexture = m.fr[0]
					n.draw_texture(tx, p2 - Vector2(2, 2), Color(1, 1, 1, fa))
	for r in ripples:
		var p3: Vector2 = (r.p as Vector2).round(); var tt: float = r.t
		match String(r.k):
			"ripple":
				var rf: Array = frames("life_ripple"); var fi := clampi(int(tt / 1.5 * 4.0), 0, 3)
				n.draw_texture(rf[fi], p3 - Vector2(7, 3), Color(1, 1, 1, 0.85 * (1.0 - tt / 1.5) + 0.1))
			"splash":
				var sf: Array = frames("life_splash"); n.draw_texture(sf[0 if tt < 0.2 else 1], p3 - Vector2(3, 6), Color(1, 1, 1, 1.0 - tt / 0.4 * 0.6))
			"fish":
				var ff: Array = frames("life_fish"); var u := clampf(tt / 0.62, 0.0, 1.0)
				var fx := p3 + Vector2(roundf(10.0 * u * float(r.dir)), -roundf(sin(u * PI) * 9.0))
				var tx2: AtlasTexture = ff[0 if u < 0.33 else (1 if u < 0.66 else 2)]
				if float(r.dir) < 0.0: n.draw_set_transform(fx + Vector2(3, -5), 0.0, Vector2(-1, 1)); n.draw_texture(tx2, Vector2(-3, 0)); n.draw_set_transform(Vector2.ZERO)
				else: n.draw_texture(tx2, fx - Vector2(3, 5))

func _draw_air() -> void:
	## Over everything that stands, under the light map: what falls and blows, and smoke.
	var n := air_node
	for m in motes:
		var p: Vector2 = (m.p as Vector2).round(); var hgt := roundf(float(m.h)); var u := clampf(float(m.t) / float(m.life), 0.0, 1.0)
		match String(m.k):
			"leaves", "petals":
				if float(m.h) <= 0.0: continue
				var fr: Array = m.fr; var sw := cos(float(m.ph) * 1.7)
				var fi := 0 if absf(sw) > 0.75 else (2 if absf(sw) < 0.25 else (1 if sw > 0.0 else 3))
				if m.k == "petals": fi = 0 if absf(sw) > 0.4 else 1
				var a := clampf(float(m.t) / 0.6, 0.0, 1.0)
				n.draw_texture(fr[fi % fr.size()], p - Vector2(2, 2 + hgt), Color(1, 1, 1, a))      # (a 5 x 4 cell)
			"drip": if float(m.h) > 0.0: n.draw_rect(Rect2(p - Vector2(0, hgt + 2.0), Vector2(1, 3)), Color("bfe4f4", 0.85))
			"crumb":
				var cc: Array = Dig.paint(1); var land := float(m.get("land", -1.0))
				for q in int(m.n):
					var off := Vector2(((q * 5 + int(m.ph * 10.0)) % 5) - 2, 0)
					if land < 0.0: n.draw_rect(Rect2(p + off - Vector2(0, hgt + q * 3.0), Vector2(1, 1 + q % 2)), Color(cc[q % cc.size()]))
					else: var uu := (float(m.t) - land) / 0.30; n.draw_rect(Rect2((p + off * (1.0 + uu * 1.6) - Vector2(0, sin(uu * PI) * 3.0)).round(), Vector2(1, 1)), Color(cc[q % cc.size()], 1.0 - uu))
			"snow":
				var a2 := clampf(float(m.t) / 0.8, 0.0, 1.0) * clampf((float(m.life) - float(m.t)) / 0.8, 0.0, 1.0)
				var col := Color("e8f2fb"); col.a = a2 * 0.95
				n.draw_rect(Rect2(p - Vector2(0, hgt), Vector2(1, 1)), col)
				n.draw_rect(Rect2(p - Vector2(0, hgt - 1), Vector2(1, 1)), Color(Color("99a2af"), a2 * 0.55))      # its shaded underside: a flake reads over snow too, not only over dark things
				if m.get("big", false): n.draw_rect(Rect2(p - Vector2(-1, hgt), Vector2(1, 1)), Color(Color("ccd8e6"), a2 * 0.8))
			"ash":
				var a3 := clampf(float(m.t) / 0.8, 0.0, 1.0) * clampf((float(m.life) - float(m.t)) / 0.8, 0.0, 1.0)
				n.draw_rect(Rect2(p - Vector2(0, hgt), Vector2(2 if m.get("big", false) else 1, 1)), Color(Color("8a838a") if int(m.ph * 10.0) % 2 == 0 else Color("746c74"), a3 * 0.85))
			"sand":
				var a4 := sin(u * PI) * 0.7; var ln: int = m.len
				n.draw_rect(Rect2(p - Vector2(0, hgt), Vector2(ln, 1)), Color(Color("eecea3"), a4))
			"dust", "dust_in":
				var a5 := sin(u * PI) * (0.6 if m.k == "dust" else 0.5)
				n.draw_rect(Rect2(p - Vector2(0, hgt), Vector2(1, 1)), Color(Color("d6c39b") if place != "barrens" else Color("c59f81"), a5))
			"smoke", "steam":
				var fr2: Array = m.fr; var fi2 := clampi(int(u * 4.6), 0, 3)
				var a6: float = float(m.a) * clampf(u * 6.0, 0.0, 1.0) * (1.0 - smoothstep(0.45, 1.0, u))
				n.draw_texture(fr2[fi2], p - Vector2(4, 4), Color(1, 1, 1, a6))

func _draw_glow() -> void:
	## Over the light map, added: each a pixel of light with a small soft glow round it. After dark, smoke and steam catch a little moonlight
	## here too (under the light map alone they went the colour of the night and could not be seen against it).
	var n := glow_node
	var moon := smoothstep(0.45, 0.9, dark) if outdoors else 0.0
	if moon > 0.01:
		for m in motes:
			if m.k == "ash":                                               # 0.92.1: ash catches the moonlight too (at night it went the colour of the dark)
				var ua := clampf(float(m.t) / float(m.life), 0.0, 1.0); var aa := clampf(float(m.t) / 0.8, 0.0, 1.0) * clampf((float(m.life) - float(m.t)) / 0.8, 0.0, 1.0)
				n.draw_rect(Rect2((m.p as Vector2).round() - Vector2(0, roundf(float(m.h))), Vector2(2 if m.get("big", false) else 1, 1)), Color(0.42, 0.40, 0.46, 0.55 * aa * moon))
				continue
			if not m.k in ["smoke", "steam"]: continue
			var u0 := clampf(float(m.t) / float(m.life), 0.0, 1.0); var fr0: Array = m.fr
			var a0: float = float(m.a) * clampf(u0 * 6.0, 0.0, 1.0) * (1.0 - smoothstep(0.45, 1.0, u0)) * moon
			n.draw_texture(fr0[clampi(int(u0 * 4.6), 0, 3)], (m.p as Vector2).round() - Vector2(4, 4), Color(0.26, 0.31, 0.46, a0))
	for m in glows:
		var p: Vector2 = ((m.p as Vector2) - Vector2(0, float(m.get("h", 0.0)))).round(); var u := clampf(float(m.t) / float(m.life), 0.0, 1.0)
		match String(m.k):
			"firefly":
				var k := _firefly_k(m)
				if k < 0.03: continue
				n.draw_texture(halo_tex, p - Vector2(3, 3), Color(0.74, 0.82, 0.44, 0.55 * k))
				n.draw_rect(Rect2(p, Vector2(1, 1)), Color(0.83, 0.82, 0.56, k))
				if k > 0.6: n.draw_rect(Rect2(p + Vector2(-1, 0), Vector2(3, 1)), Color(0.74, 0.82, 0.44, 0.35 * k)); n.draw_rect(Rect2(p + Vector2(0, -1), Vector2(1, 3)), Color(0.74, 0.82, 0.44, 0.35 * k))
			"embers":
				var k2 := clampf(u * 8.0, 0.0, 1.0) * (1.0 - smoothstep(0.55, 1.0, u))
				var core := Color("ffdc78").lerp(Color("f08a2c"), u)
				n.draw_texture(halo_tex, p - Vector2(3, 3), Color(0.89, 0.42, 0.15, 0.35 * k2))
				n.draw_rect(Rect2(p, Vector2(1, 1)), Color(core, k2))
			"spores":
				var k3 := sin(u * PI) * (0.55 + 0.45 * sin(float(m.ph) * 2.0)) * lerpf(0.6, 1.0, dark)
				n.draw_texture(halo_tex, p - Vector2(3, 3), Color(0.28, 0.86, 0.80, 0.35 * k3))
				n.draw_rect(Rect2(p, Vector2(1, 1)), Color(Color("7beed9"), 0.8 * k3))
			"glints":
				var k4 := sin(u * PI)
				n.draw_rect(Rect2(p, Vector2(1, 1)), Color(Color("d0deff"), k4))
				if u > 0.3 and u < 0.7: n.draw_rect(Rect2(p + Vector2(-1, 0), Vector2(3, 1)), Color(Color("a8c0ff"), 0.6 * k4)); n.draw_rect(Rect2(p + Vector2(0, -1), Vector2(1, 3)), Color(Color("a8c0ff"), 0.6 * k4))
			"sparkle":
				var k5 := sin(u * PI) * (0.5 + 0.5 * sin(float(m.ph) * 5.0))
				n.draw_rect(Rect2(p, Vector2(1, 1)), Color(Color("d0deff") if place != "volcanic" else Color("ffdc78"), 0.7 * k5))
