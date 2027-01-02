class_name Lighting
extends Node
## 0.92.0: how the world is lit, in one place. Three layers over the world, all worked out on each player's own machine from the
## shared clock, place and weather, so a joiner sees exactly what the host sees:
##   1. the light map: a picture at half the screen's size of how much light falls where. It starts as the ambient colour of the
##      place and hour (white at noon, plum and blue at night, near black down a dungeon) and every light adds a soft pool of its
##      own colour. It is smoothed up to the screen and multiplied over the world, so lit things keep their own colours and nothing
##      is ever pushed past its real colour (no washed-out yellow floors). There is no limit on how many lights a sprite takes.
##   2. halos: a small soft bloom added over whatever gives off light (a flame, a lamp, a crystal), above the darkness, so a torch
##      reads as burning even in daylight.
##   3. the grade and vignette (Atmosphere), last, under the HUD, which is never darkened or tinted.
## Anything can give off light: Lighting.spot(parent, "torch", Vector2(0, -12)) puts a torch light on a node; the kinds are in KINDS.
## A prop or fixture can also name its light in its atlas entry ("light": "candle"), which World and Town read when they place it.
## Anything that wants a light of its own shape (light through a window) joins the group "light_painter" and is called with
## paint_light(canvas) while the light map is drawn, in world coordinates, additively.
## 0.92.0 round 2: the maps hold light at half strength (MAP_K), so lights that overlap add up past full light and are then eased back
## under it (SOFT, in the shader), instead of clipping flat: a street of lamps blends into one warm glow, not a patchwork. A second map,
## the warm map, holds each light's own colour near its middle and is laid over the world like a screen (WARM_SHADER): warm light reads
## orange on green grass, where multiplying alone could only make the grass olive. It also carries the lift: a little blue-teal in the
## dark at night, a little rose-violet in the shadows at golden hour. In the dark, creatures get a faint cool rim (RIM_SHADER) so they
## can still be made out beyond the lantern.

const SCALE := 0.5                  # the light map's size against the screen
const CAP := 192                    # the most lights painted in one frame, nearest the middle of the screen first
const MAP_K := 0.5                  # round 2: the maps hold light at this strength; the shaders read it back x 2
const KNEE := 0.72                  # round 2: light past this is eased toward full light (never past it), channel by channel. Round 3: never below the
                                    # ambient itself, so the daylight of golden hour or a room by day is not dimmed by the easing (it took a tenth off)
const REPLACE := 0.8                # round 2: how much of the ambient a light takes away at its middle before adding its own colour
const SPILL := Vector2(1.05, 0.5)   # a window's spill: this much of its reach either side, and above and below its middle (round 3: an oval)
const MUL_K := 0.72                 # round 2: how much a light lifts the light map (the multiply), unless its kind says ("mul"); the warm map does the rest,
                                    # so a warm light reads amber on green grass instead of turning it yellow-green
const WARM_R := 0.85                # round 2: the warm wash reaches this much of the light's reach
const OVER_SHADER := "shader_type canvas_item;
render_mode blend_mul;
uniform float knee = 0.72;
uniform vec3 amb = vec3(0.0);
vec3 soft(vec3 x) { vec3 k = min(max(vec3(knee), amb), vec3(0.995)); return mix(x, k + (1.0 - k) * (vec3(1.0) - exp(-(x - k) / (1.0 - k))), step(k, x)); }
void fragment() { COLOR = vec4(soft(texture(TEXTURE, UV).rgb * 2.0), 1.0); }"
const MOST_WASH := 0.42             # 2.4.0: under the shop the washes of several lights never add up to more than this: in a hall full of flames the red of them covered whoever stood at the altar
const WARM_SHADER := "shader_type canvas_item;
render_mode blend_premul_alpha;
uniform float screen = 1.0;
uniform float most = 2.0;
void fragment() {
	vec3 a = texture(TEXTURE, UV).rgb * 2.0;
	a = a / (vec3(1.0) + a * 0.6);
	float m = max(a.r, max(a.g, a.b)); float k = most * 0.8;
	if (m > k) a *= (k + (most - k) * (1.0 - exp(-(m - k) / (most - k)))) / m;
	COLOR = vec4(a, clamp(max(a.r, max(a.g, a.b)) * screen, 0.0, 0.85));
}"
const RIM_SHADER := "shader_type canvas_item;
render_mode blend_add;
uniform sampler2D light_map : filter_linear;
uniform vec4 rect = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec3 rim_col = vec3(0.55, 0.74, 1.0);
uniform float rim_k = 0.0;
float inside(vec2 uv) { return (uv.x < rect.x || uv.y < rect.y || uv.x > rect.z || uv.y > rect.w) ? 0.0 : 1.0; }
void fragment() {
	float a = texture(TEXTURE, UV).a;
	vec3 o = vec3(0.0);
	if (a > 0.5) {
		vec2 px = TEXTURE_PIXEL_SIZE; vec2 u0 = UV - vec2(0.0, px.y); vec2 u1 = UV - vec2(px.x, 0.0); vec2 u2 = UV + vec2(px.x, 0.0);
		float up = 1.0 - step(0.5, texture(TEXTURE, u0).a * inside(u0));
		float lr = max(1.0 - step(0.5, texture(TEXTURE, u1).a * inside(u1)), 1.0 - step(0.5, texture(TEXTURE, u2).a * inside(u2)));
		vec3 L = texture(light_map, SCREEN_UV).rgb * 2.0;
		float dk = 1.0 - smoothstep(0.24, 0.6, dot(L, vec3(0.3, 0.59, 0.11)));
		o = rim_col * max(up, lr * 0.55) * rim_k * dk;
	}
	COLOR = vec4(o, 1.0);
}"
## The kinds of light. color: the light's colour (palette ramps light_warm, light_cool, light_magic, fire); reach: how far it falls,
## in pixels; energy: how much of the dark it lifts at its middle (1 = back to full daylight); flicker and pulse: how it moves;
## glow, glow_a: the halo over the source (radius in pixels, strength); day: how much of the halo still shows in full daylight;
## when: "dark" lights count only as it gets dark, "glow" lights always count a little.
## tint: how strong the warm wash of the light's own colour is at its middle, after dark (the warm map), so a torch reads orange on
## green grass, where light multiplied over the grass alone could only make it olive (0.92.0; round 2: a stronger wash, nearer the middle).
## Round 2: core (a small pool with a bright middle), shape "spill" (a soft rectangle, wider than deep), drop (the pool lies this many
## pixels below the light), glow_up (the halo sits this many pixels above the pool).
const KINDS := {
	"torch": {"color": "ff9c50", "reach": 92.0, "energy": 1.0, "flicker": 0.6, "glow": 9.0, "glow_a": 0.55, "day": 0.35, "tint": 0.58, "when": "dark"},
	"campfire": {"color": "ff8f45", "reach": 124.0, "energy": 1.0, "flicker": 0.75, "glow": 14.0, "glow_a": 0.6, "day": 0.4, "tint": 0.62, "when": "dark"},
	"brazier": {"color": "ff9a4e", "reach": 104.0, "energy": 1.0, "flicker": 0.6, "glow": 11.0, "glow_a": 0.55, "day": 0.35, "tint": 0.58, "when": "dark"},
	"candle": {"color": "ffb877", "reach": 46.0, "energy": 0.85, "flicker": 0.35, "glow": 4.0, "glow_a": 0.5, "day": 0.2, "tint": 0.36, "when": "dark"},
	"lamp": {"color": "ffb46c", "reach": 96.0, "energy": 0.95, "flicker": 0.04, "glow": 8.0, "glow_a": 0.5, "day": 0.0, "tint": 0.42, "mul": 0.85, "when": "dark"},
	"street_lamp": {"color": "ffaa60", "reach": 64.0, "energy": 1.0, "flicker": 0.03, "glow": 7.0, "glow_a": 0.6, "day": 0.0, "tint": 0.5, "when": "dark", "core": true, "glow_up": 22.0},
	"window": {"color": "ffae62", "reach": 44.0, "energy": 0.62, "flicker": 0.0, "glow": 0.0, "glow_a": 0.0, "day": 0.0, "tint": 0.46, "mul": 0.55, "when": "dark", "shape": "spill", "drop": 10.0},
	"hearth": {"color": "ff8a40", "reach": 72.0, "energy": 0.95, "flicker": 0.5, "glow": 9.0, "glow_a": 0.6, "day": 0.5, "tint": 0.56, "when": "glow"},
	"lantern": {"color": "ffca8c", "reach": 150.0, "energy": 0.9, "flicker": 0.04, "glow": 0.0, "glow_a": 0.0, "day": 0.0, "tint": 0.18, "mul": 1.0, "when": "dark"},
	"crystal": {"color": "9ad8ff", "reach": 70.0, "energy": 0.8, "pulse": 0.6, "glow": 8.0, "glow_a": 0.45, "day": 0.5, "tint": 0.32, "when": "glow"},
	"glowshroom": {"color": "7ae8d8", "reach": 54.0, "energy": 0.75, "pulse": 0.5, "glow": 6.0, "glow_a": 0.4, "day": 0.25, "tint": 0.3, "when": "glow"},
	"lava": {"color": "ff7a3a", "reach": 84.0, "energy": 0.9, "pulse": 0.4, "glow": 0.0, "glow_a": 0.0, "day": 0.0, "tint": 0.6, "when": "glow"},
	"magic": {"color": "c89cff", "reach": 60.0, "energy": 0.8, "pulse": 0.5, "glow": 7.0, "glow_a": 0.5, "day": 0.4, "tint": 0.32, "when": "glow"},
	"heat": {"color": "ff7a3a", "reach": 40.0, "energy": 0.75, "pulse": 0.6, "glow": 5.0, "glow_a": 0.42, "day": 0.45, "tint": 0.40, "when": "glow"},      # 1.18.0: a vent or a crack: it warms the stone round it, not half the screen
	"wisp": {"color": "7ae8c8", "reach": 46.0, "energy": 0.75, "pulse": 0.7, "glow": 7.0, "glow_a": 0.5, "day": 0.3, "tint": 0.30, "when": "glow"},      # 1.18.0: marsh light
}
## The colour the dark takes outdoors at night, by zone: a deep blue-teal, so warm lights stand out against it (round 2: was a murky
## green-grey); a little warmer over the barrens, redder over the volcano.
const NIGHT := {"meadow": Color(0.15, 0.24, 0.44), "forest": Color(0.13, 0.22, 0.39), "autumn": Color(0.17, 0.21, 0.40), "coast": Color(0.14, 0.24, 0.45),
	"swamp": Color(0.14, 0.23, 0.35), "fungal": Color(0.12, 0.23, 0.36), "steppe": Color(0.17, 0.23, 0.42), "desert": Color(0.19, 0.23, 0.44),
	"barrens": Color(0.21, 0.20, 0.34), "volcanic": Color(0.20, 0.17, 0.30), "crystal": Color(0.17, 0.18, 0.44), "tundra": Color(0.19, 0.27, 0.48), "city": Color(0.15, 0.21, 0.40)}
## Full daylight, by zone. Light can only take colour away here (1 is a sprite's own colour): a forest's day is a shade greener and dimmer under the leaves.
const DAY := {"forest": Color(0.93, 0.97, 0.92), "fungal": Color(0.90, 0.95, 0.97), "crystal": Color(0.97, 0.95, 1.0), "barrens": Color(1.0, 0.96, 0.93)}      # 1.18.0: Mirefen and Emberfall lie in plain daylight: their colors are in the ground now
const DAWN := Color(0.97, 0.88, 0.84)
const GOLD := Color(1.0, 0.975, 0.95)          # round 3: near daylight, a touch warm: a strong multiply took the green away and turned the grass olive and dim
const SET := Color(0.97, 0.88, 0.84)
const DUSK := Color(0.46, 0.42, 0.62)
const NIGHT_LIFT := Color(0.012, 0.030, 0.068)      # round 2: what the warm map adds everywhere at night: the darks lean blue-teal, never black
const GOLD_LIFT := Color(0.085, 0.045, 0.030)       # and at golden hour (round 3): a peach-gold glow over everything, laid like a screen: it lifts red and green and
                                                    # not blue, so greens grow brighter and richer, not grey (the violet goes into the shadows: Atmosphere)
const DEEP_LIFT := Color(0.006, 0.012, 0.024)
const DEEP := 0.38                  # a dungeon is this much as bright as its DB.DUNGEON "dark" colour, plus DEEP_COOL: torches matter down there (round 2: was 0.24)
const DEEP_COOL := Color(0.04, 0.055, 0.115)     # and the dark leans blue, so a torch's warm pool stands out against it
const LANTERN_DEEP := 1.25          # round 2: underground the hero's lantern reaches this much further
static var lantern_dig := 1.6       # and in the dig under the shop, where there is no other light until you put one up
const RIM_K := 0.55                 # round 2: how bright the cool rim on creatures is in full dark (RIM_SHADER)
const CAVE := Color(0.13, 0.14, 0.20)
const RUIN := Color(0.16, 0.14, 0.15)
const INDOOR_DAY := Color(0.96, 0.93, 0.89)
const INDOOR_NIGHT := Color(0.44, 0.38, 0.36)  # dim and warm, but a room you work in at night: lamps make the pools, the floor stays readable

static var me: Lighting             # the live one: for Lighting.spot and the tests
var world
var vp: SubViewport                 # the light map is drawn here
var base: ColorRect                 # the ambient colour, under the lights
var pool: Node2D                    # draws every light, additively, in world coordinates
var pool_sub: Node2D                # round 2: takes the ambient away under each light first (REPLACE of it), so a warm light is warm, not warm plus moonlight
var over: TextureRect               # the light map, multiplied over the world
var halo_layer: CanvasLayer
var halo: Node2D                    # draws the halos, additively, over the darkness
var falloff: Texture2D              # the shape of a pool of light
var halo_tex: Texture2D             # the shape of a halo: a brighter middle
var falloff_core: Texture2D         # round 2: a small pool with a bright middle (KINDS "core")
var warm_tex: Texture2D             # round 2: the warm wash near a light's middle
var spill_tex: Texture2D            # round 2: a soft rectangle (KINDS shape "spill")
var vpw: SubViewport                # round 2: the warm map (each light's colour near its middle, and the lift)
var wbase: ColorRect
var wpool: Node2D
var wover: TextureRect
var lift := Color(0, 0, 0)          # round 2: added everywhere by the warm map (NIGHT_LIFT, GOLD_LIFT, DEEP_LIFT), eased
var lift_target := Color(0, 0, 0)
var frame_list := []                # round 2: this frame's lights, nearest first: [distance², light, pool centre, reach, strength]
var rims: Array[Sprite2D] = []      # round 2: the cool rims on creatures in the dark
var rim_shader: Shader
var quality := ""                   # round 3: "high" (everything) or "low" (G.settings "lighting": one light map at quarter size, no warm map, no rims,
                                    # no ground tone), for a weak graphics card; each player's own setting
var map_scale := SCALE
var ambient := Color.WHITE          # the light where no light falls, eased toward `target`
var target := Color.WHITE
var dark := 0.0                     # how dark it is here: 0 noon, 1 night or underground
var lit_k := 0.0                    # how much a "dark" light counts: none while the sun is still up, all of it once dusk has gone (eased from dark)
var k_lantern := 0.0                # how much of each older group of lights counts right now
var k_town := 0.0
var k_night := 0.0
var k_glow := 0.0
var stats := {"painted": 0, "culled": 0, "halos": 0, "tints": 0, "rims": 0, "where": ""}
var t := 0.0

func _init(w = null) -> void:
	world = w; me = self; process_mode = Node.PROCESS_MODE_ALWAYS
	falloff = _radial([[0.0, 1.0], [0.18, 0.92], [0.42, 0.62], [0.68, 0.26], [0.86, 0.07], [1.0, 0.0]], 128)
	halo_tex = _radial([[0.0, 1.0], [0.12, 0.8], [0.35, 0.32], [0.65, 0.08], [1.0, 0.0]], 64)
	falloff_core = _radial(FALL_CORE, 128); warm_tex = _radial(FALL_WARM, 128); spill_tex = _spill(64, 32)
	vp = SubViewport.new(); vp.disable_3d = true; vp.transparent_bg = false; vp.size = Vector2i(320, 180); vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.snap_2d_transforms_to_pixel = false; vp.snap_2d_vertices_to_pixel = false; vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR; add_child(vp)
	base = ColorRect.new(); base.color = Color.WHITE; base.size = Vector2(vp.size); vp.add_child(base)
	var sub := CanvasItemMaterial.new(); sub.blend_mode = CanvasItemMaterial.BLEND_MODE_SUB
	pool_sub = Node2D.new(); pool_sub.material = sub; pool_sub.draw.connect(_paint_sub); pool_sub.modulate = Color(MAP_K, MAP_K, MAP_K); vp.add_child(pool_sub)      # round 2: first the dark is taken away under each light,
	pool = Node2D.new(); pool.material = Atmosphere.add_mat(); pool.draw.connect(_paint); pool.modulate = Color(MAP_K, MAP_K, MAP_K); vp.add_child(pool)              # then the light is added (both at half strength)
	var layer := CanvasLayer.new(); layer.layer = 2; add_child(layer)                # over the world (0), under the air (3), the grade (5) and the HUD (10)
	over = _overlay(vp, OVER_SHADER); layer.add_child(over)
	vpw = SubViewport.new(); vpw.disable_3d = true; vpw.transparent_bg = false; vpw.size = Vector2i(320, 180); vpw.render_target_update_mode = SubViewport.UPDATE_ALWAYS      # round 2: the warm map
	vpw.snap_2d_transforms_to_pixel = false; vpw.snap_2d_vertices_to_pixel = false; vpw.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR; add_child(vpw)
	wbase = ColorRect.new(); wbase.color = Color.BLACK; wbase.size = Vector2(vpw.size); vpw.add_child(wbase)
	wpool = Node2D.new(); wpool.material = Atmosphere.add_mat(); wpool.draw.connect(_paint_warm); wpool.modulate = Color(MAP_K, MAP_K, MAP_K); vpw.add_child(wpool)
	var wl := CanvasLayer.new(); wl.layer = 3; add_child(wl)
	wover = _overlay(vpw, WARM_SHADER); wl.add_child(wover)
	halo_layer = CanvasLayer.new(); halo_layer.layer = 3; halo_layer.follow_viewport_enabled = true; add_child(halo_layer)
	halo = Node2D.new(); halo.material = Atmosphere.add_mat(); halo.draw.connect(_paint_halos); halo_layer.add_child(halo)
	rim_shader = Shader.new(); rim_shader.code = RIM_SHADER

func _overlay(from: SubViewport, code: String) -> TextureRect:
	## A full-screen picture of one of the maps, laid over the world by its shader.
	var o := TextureRect.new(); o.set_anchors_preset(Control.PRESET_FULL_RECT); o.mouse_filter = Control.MOUSE_FILTER_IGNORE
	o.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; o.stretch_mode = TextureRect.STRETCH_SCALE; o.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	var sh := Shader.new(); sh.code = code; var m := ShaderMaterial.new(); m.shader = sh; o.material = m; o.texture = from.get_texture(); return o

static func _spill(w: int, h: int) -> Texture2D:
	## A soft oval, wider than deep, easing to nothing all round (a window's light on the ground). Round 3: was a soft rectangle, which read
	## as a floating box of light when the window itself was off the screen.
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	for y in h:
		for x in w:
			var u := (x + 0.5) / w * 2.0 - 1.0; var v := (y + 0.5) / h * 2.0 - 1.0
			img.set_pixel(x, y, Color(1, 1, 1, spill_k(sqrt(u * u + v * v))))
	return ImageTexture.create_from_image(img)

static func spill_k(r: float) -> float:
	## How much of a spill's light falls at r (0 its middle, 1 its rim).
	var a := 1.0 - smoothstep(0.15, 1.0, r); return a * a

static func _radial(stops: Array, size: int) -> Texture2D:
	## A round, soft shape: white, fading to nothing at its rim along the given stops ([offset, alpha]).
	var g := Gradient.new(); g.set_color(0, Color(1, 1, 1, float(stops[0][1]))); g.set_offset(0, 0.0); g.set_color(1, Color(1, 1, 1, float(stops[-1][1]))); g.set_offset(1, 1.0)
	for i in range(1, stops.size() - 1): g.add_point(float(stops[i][0]), Color(1, 1, 1, float(stops[i][1])))
	var tx := GradientTexture2D.new(); tx.gradient = g; tx.width = size; tx.height = size; tx.fill = GradientTexture2D.FILL_RADIAL
	tx.fill_from = Vector2(0.5, 0.5); tx.fill_to = Vector2(0.5, 0.0); return tx

static func spot(parent: Node, kind: String, at := Vector2.ZERO, k := 1.0, col := Color(0, 0, 0, 0)) -> LightSpot:
	## A light of one of the KINDS, as a child of `parent` at `at` (local). k scales how far it falls; col (with alpha) replaces its colour.
	var d: Dictionary = KINDS[kind]; var l := LightSpot.new(); l.kind = kind; l.position = at
	l.color = col if col.a > 0.0 else Color(String(d.color)); l.texture_scale = float(d.reach) * k / 128.0; l.energy = float(d.energy)
	l.flicker = float(d.get("flicker", 0.0)); l.pulse = float(d.get("pulse", 0.0)); l.glow = float(d.get("glow", 0.0)) * sqrt(k); l.glow_a = float(d.get("glow_a", 0.0)); l.day = float(d.get("day", 0.0))
	l.tint = float(d.get("tint", 0.08)); l.mul = float(d.get("mul", MUL_K)); l.core = bool(d.get("core", false)); l.shape = String(d.get("shape", "")); l.drop = float(d.get("drop", 0.0)) * k; l.glow_up = float(d.get("glow_up", 0.0))
	l.set_meta("when", String(d.get("when", "dark"))); parent.add_child(l); return l

static func kind_for(id: String, warm := true) -> String:
	## The light a prop gives off, judged from its name, for props whose atlas entry does not name one.
	if id in ["torch", "lm_altar", "lm_ossuary_gate"]: return "torch"
	if id in ["campfire", "d_campfire"]: return "campfire"
	if id in ["brazier", "lm_obsidian_spire", "tree_charred0"]: return "brazier"
	if id in ["lamp", "lantern_post", "lm_lighthouse", "lm_stilt_hut"]: return "lamp"
	if id in ["vent"]: return "lava"
	if id == "vein_gilt": return "candle"
	if id.begins_with("glowshroom") or id.begins_with("flower_glow") or id == "lm_giant_cap" or id == "lm_spore_shrine": return "glowshroom"
	if id.begins_with("crystal") or id.begins_with("rock_glim") or id.begins_with("vein_") or id == "lm_great_crystal" or id == "in_cauldron": return "crystal"
	return "torch" if warm else "magic"

# ------------------------------------------------------------------ how much light there is here, now
func sky(h: float, place: String) -> Color:
	## The ambient light out of doors at an hour, before weather: daylight, the low sun, the blue of night.
	var n: Color = NIGHT.get(place, NIGHT.city); var d: Color = DAY.get(place, Color.WHITE)
	var keys := [[0.0, n], [4.6, n], [5.6, n.lerp(DAWN, 0.45)], [6.4, DAWN], [7.6, d * Color(1.0, 0.97, 0.93)], [9.0, d], [16.8, d], [17.9, d * GOLD], [18.9, d * GOLD], [19.5, SET], [20.3, DUSK], [21.0, n], [24.0, n]]      # round 3: the golden hour holds an hour, near full light
	for i in range(1, keys.size()):
		if h <= float(keys[i][0]):
			var a: Array = keys[i - 1]; var b: Array = keys[i]; var f := (h - float(a[0])) / maxf(0.001, float(b[0]) - float(a[0]))
			return (a[1] as Color).lerp(b[1], smoothstep(0.0, 1.0, f))
	return n

func daylight() -> void:
	## Works out the ambient light and how much each kind of light counts, for where the player is and the hour. World calls it every frame.
	if world == null or world.player == null: return
	world.modulate_node.color = Color.WHITE                          # the light map does the darkening now
	var h := G.hour(); var place: String = world.atmos.where() if world.atmos != null else "meadow"; stats.where = place
	var night_out := clampf((1.0 - _luma(sky(h, "city"))) / (1.0 - _luma(NIGHT.city)), 0.0, 1.0)
	lift_target = Color(0, 0, 0)
	if world.in_shop() or world.in_house() != "":
		target = INDOOR_DAY.lerp(INDOOR_NIGHT, night_out); dark = 0.15 + 0.85 * night_out
		k_lantern = 0.0; k_town = 0.35 + 0.65 * night_out; k_night = 0.3 + 0.7 * night_out; k_glow = 0.3 + 0.5 * night_out
	elif not world.zone.is_empty():
		var kind: String = String(world.zone.get("kind", ""))
		if kind in ["delve", "grotto", "dig"] and DB.DUNGEON.has(String(world.zone.get("biome", ""))): target = (DB.DUNGEON[world.zone.biome].dark as Color) * DEEP + DEEP_COOL
		else: target = CAVE if kind == "cave" else RUIN
		target.a = 1.0; dark = 1.0; k_lantern = 1.0; k_town = 1.0; k_night = 1.0; k_glow = 1.0; lift_target = DEEP_LIFT
	else:
		var isle: String = world.isle_at(world.player.position); var key := isle if NIGHT.has(isle) else "city"
		target = sky(h, key)
		if world.weather in ["rain", "fog", "snow", "ash", "dust"]: target *= Color(0.86, 0.88, 0.92)
		target.a = 1.0
		dark = clampf((1.0 - _luma(target)) / (1.0 - _luma(NIGHT.get(key, NIGHT.city))), 0.0, 1.0)
		var lk := smoothstep(0.25, 0.85, dark)                         # a lantern lit in the golden hour made a pool of noon round the hero: lights wait for dusk
		k_lantern = lk * 0.95; k_town = lk * 0.7; k_night = lk; k_glow = 0.3 + 0.7 * dark      # town lamps and windows stand close together: each is kept gentle
		var gold_w := maxf(0.0, 1.0 - absf(h - 18.6) / 1.3) + 0.6 * maxf(0.0, 1.0 - absf(h - 6.0) / 1.0)      # the glow at the ends of the day (round 3: peak at 18:36)
		lift_target = NIGHT_LIFT * smoothstep(0.35, 1.0, dark) + GOLD_LIFT * minf(1.0, gold_w) * (1.0 - smoothstep(0.5, 1.0, dark))
	lit_k = smoothstep(0.25, 0.85, dark)

static func _luma(c: Color) -> float: return c.r * 0.299 + c.g * 0.587 + c.b * 0.114

func factor(l: PointLight2D) -> float:
	## How much a light counts right now: what kind it is and how dark it is.
	if l is LightSpot and l.kind != "":
		match String(l.get_meta("when", "dark")):
			"glow": return 0.3 + 0.7 * dark
			"always": return 1.0
			_: return lit_k
	if l.is_in_group("lantern_light"): return k_lantern
	if l.is_in_group("town_light"): return k_town
	if l.is_in_group("glow_light"): return k_glow
	if l.is_in_group("night_light"): return k_night
	return 1.0                                                       # a light made by hand and kept out of every group: as bright as its energy says

func low() -> bool: return quality == "low"

func _apply_quality() -> void:
	## Round 3: High lights everything; Low keeps the one light map (at a quarter of the screen's size) and the halos and drops the warm map,
	## the rims and the ground's tone, which cost a full-screen pass, a second map and a shader on every piece of ground.
	quality = "low" if String(G.settings.get("lighting", "high")) == "low" else "high"
	map_scale = SCALE * (0.5 if low() else 1.0)
	if world != null and world.has_method("set_tone"): world.set_tone(not low())
	if low():
		wover.visible = false; vpw.render_target_update_mode = SubViewport.UPDATE_DISABLED
		for g in rims: g.visible = false

func _process(dt: float) -> void:
	if world == null or world.player == null or world.cam == null: return
	if String(G.settings.get("lighting", "high")) != quality: _apply_quality()
	t += dt
	var k := 1.0 - exp(-dt * 3.0)
	ambient = ambient.lerp(target, k); ambient.a = 1.0; lift = lift.lerp(lift_target, k); lift.a = 1.0
	var vs: Vector2 = world.get_viewport().get_visible_rect().size
	var want := Vector2i(maxi(16, int(vs.x * map_scale)), maxi(16, int(vs.y * map_scale)))
	if vp.size != want: vp.size = want; base.size = Vector2(want); vpw.size = want; wbase.size = Vector2(want)
	base.color = Color(ambient.r * MAP_K, ambient.g * MAP_K, ambient.b * MAP_K); wbase.color = Color(lift.r * MAP_K, lift.g * MAP_K, lift.b * MAP_K)
	(over.material as ShaderMaterial).set_shader_parameter("amb", Vector3(ambient.r, ambient.g, ambient.b))      # round 3: the easing starts above the ambient
	var ct: Transform2D = Transform2D.IDENTITY.scaled(Vector2(map_scale, map_scale)) * world.get_viewport().get_canvas_transform(); pool.transform = ct; pool_sub.transform = ct; wpool.transform = ct
	var lit := _luma(ambient) < 0.995 or dark > 0.01
	over.visible = lit; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if lit else SubViewport.UPDATE_DISABLED
	var warm := lit and (dark > 0.02 or _luma(lift) > 0.002) and not low()
	wover.visible = warm; vpw.render_target_update_mode = SubViewport.UPDATE_ALWAYS if warm else SubViewport.UPDATE_DISABLED
	if warm: (wover.material as ShaderMaterial).set_shader_parameter("most", MOST_WASH if String(world.zone.get("kind", "")) == "dig" else 2.0)
	if lit: _collect(); pool.queue_redraw(); pool_sub.queue_redraw()
	if warm: wpool.queue_redraw()
	else: stats.tints = 0
	halo.queue_redraw()
	if not low(): _sync_rims()

func _collect() -> void:
	## This frame's lights, nearest the middle of the screen first, at most CAP: [distance², light, pool centre, reach, strength].
	var view := _view_rect(160.0); var mid := view.get_center(); var list := []; var culled := 0
	for n in get_tree().get_nodes_in_group("light_spot"):
		var l := n as PointLight2D
		if l == null or not l.is_visible_in_tree(): continue
		var f := factor(l) * l.energy
		if f <= 0.01: continue
		var ls := l as LightSpot; var p: Vector2 = l.global_position + l.offset + Vector2(0.0, ls.drop if ls != null else 0.0); var r := reach_of(l)
		if not view.grow(r).has_point(p): culled += 1; continue
		list.append([p.distance_squared_to(mid), l, p, r, f])
	if list.size() > CAP:
		list.sort_custom(func(a, b): return float(a[0]) < float(b[0])); culled += list.size() - CAP; list.resize(CAP)
	frame_list = list; stats.painted = list.size(); stats.culled = culled

func reach_of(l: PointLight2D) -> float:
	## How far a light falls right now: its own reach; underground the hero's lantern reaches further (round 2).
	var r: float = (l as LightSpot).reach() if l is LightSpot else 128.0 * l.texture_scale
	if dark > 0.99 and world != null and not world.zone.is_empty() and l.is_in_group("lantern_light"): r *= LANTERN_DEEP if String(world.zone.get("kind", "")) != "dig" else lantern_dig * float(DB.LANTERNS[int(l.get_meta("grade"))].reach if l.has_meta("grade") else DB.LANTERNS[G.lantern()].reach)      # (a friend's: as good as the one they carry)
	return r

func _view_rect(pad: float) -> Rect2:
	var ct: Transform2D = world.get_viewport().get_canvas_transform(); var vs: Vector2 = world.get_viewport().get_visible_rect().size
	return (ct.affine_inverse() * Rect2(Vector2.ZERO, vs)).grow(pad)

func _wobble(l: LightSpot) -> float:
	var w := 1.0
	if l.flicker > 0.0: w += l.flicker * (0.08 * sin(t * 9.3 + l.seed) + 0.05 * sin(t * 23.7 + l.seed * 2.1) + 0.03 * sin(t * 4.1 + l.seed * 0.7))
	if l.pulse > 0.0: w += l.pulse * 0.14 * sin(t * 1.7 + l.seed)
	return w

func _paint() -> void:
	## The lights, each a soft pool of its own colour, added together over the ambient colour (at MAP_K: OVER_SHADER eases the sum).
	for e in frame_list:
		var l: PointLight2D = e[1]; if not is_instance_valid(l): continue
		var f: float = e[4]; var r: float = e[3]; var ls := l as LightSpot
		if ls != null: f *= _wobble(ls); r *= 1.0 + 0.02 * ls.flicker * sin(t * 7.1 + ls.seed)
		var c := l.color * (f * mul_of(l)); c.a = 1.0
		pool.draw_texture_rect(_tex_of(ls), _rect_of(ls, e[2], r), false, c)
	for n in get_tree().get_nodes_in_group("light_painter"):
		if n.has_method("paint_light") and (not n is CanvasItem or (n as CanvasItem).is_visible_in_tree()): n.paint_light(pool)

func _paint_sub() -> void:
	## Round 2: under each light, take away REPLACE of the ambient (as far as the light reaches, as strongly as it shines), so where a light
	## is strong the light map holds the light's own colour and not the light plus the blue of the night.
	var amb := Color(ambient.r * REPLACE, ambient.g * REPLACE, ambient.b * REPLACE)
	for e in frame_list:
		var l: PointLight2D = e[1]; if not is_instance_valid(l): continue
		var f := minf(1.0, float(e[4])); var ls := l as LightSpot
		pool_sub.draw_texture_rect(_tex_of(ls), _rect_of(ls, e[2], float(e[3])), false, Color(amb.r * f, amb.g * f, amb.b * f))

func mul_of(l: PointLight2D) -> float:
	## How much a light lifts the light map (round 2): its kind's "mul"; the hero's lantern and lights made by hand in full. On Low (round 3)
	## every light lifts it in full, since there is no warm map to carry the rest of its light.
	if low(): return 1.0
	if l is LightSpot and (l as LightSpot).mul >= 0.0: return (l as LightSpot).mul
	return 1.0 if l.is_in_group("lantern_light") else MUL_K

func _tex_of(ls: LightSpot) -> Texture2D:
	if ls != null and ls.shape == "spill": return spill_tex
	return falloff_core if ls != null and ls.core else falloff

func _rect_of(ls: LightSpot, at: Vector2, r: float) -> Rect2:
	## Where a light's pool lies: a circle of its reach, or for a spill a rectangle SPILL.x x its reach either side and SPILL.y x above and below.
	if ls != null and ls.shape == "spill": var hs := Vector2(r * SPILL.x, r * SPILL.y); return Rect2(at - hs, hs * 2.0)
	return Rect2(at - Vector2(r, r), Vector2(r, r) * 2.0)

func _paint_warm() -> void:
	## Round 2: the warm map: each light's own colour near its middle (tint), only as it gets dark, for WARM_SHADER to lay over the world.
	var n_t := 0; var gate := 0.25 + 0.75 * dark
	for e in frame_list:
		var l: PointLight2D = e[1]; if not is_instance_valid(l): continue
		var ls := l as LightSpot; var a := tint_of(l) * float(e[4]) * gate
		if a <= 0.004: continue
		if ls != null: a *= _wobble(ls)
		var r: float = float(e[3]) * WARM_R
		wpool.draw_texture_rect(spill_tex if ls != null and ls.shape == "spill" else warm_tex, _rect_of(ls, e[2], r), false, Color(l.color.r * a, l.color.g * a, l.color.b * a)); n_t += 1
	stats.tints = n_t

func tint_of(l: PointLight2D) -> float:
	## How much of a light's colour is laid over the dark round it (KINDS "tint"); lights made by hand go by their group.
	if l is LightSpot and (l as LightSpot).tint >= 0.0: return (l as LightSpot).tint
	if l.is_in_group("lantern_light"): return 0.18                  # round 2: as the lantern kind
	if l.is_in_group("glow_light"): return 0.28                     # crystals, auras: their own cool colour round them
	return 0.34                                                      # lamps, hearths and torches set up by hand: warm round them

func _paint_halos() -> void:
	## The bloom over what gives off light: on top of the darkness, so a flame reads as burning by day and glows by night.
	var view := _view_rect(40.0); var n_h := 0
	for n in get_tree().get_nodes_in_group("light_spot"):
		var l := n as LightSpot
		if l == null or l.glow <= 0.0 or not l.is_visible_in_tree(): continue
		var p: Vector2 = l.global_position + l.offset - Vector2(0.0, l.glow_up)
		if not view.has_point(p): continue
		var a := l.glow_a * lerpf(l.day, 1.0, dark) * _wobble(l) * minf(1.0, l.energy)
		if a <= 0.01: continue
		var g := l.glow * (1.0 + 0.04 * l.flicker * sin(t * 11.0 + l.seed))
		halo.draw_texture_rect(halo_tex, Rect2(p - Vector2(g, g), Vector2(g, g) * 2.0), false, Color(l.color.r, l.color.g, l.color.b, a)); n_h += 1
	stats.halos = n_h

func _sync_rims() -> void:
	## Round 2: in the dark, a faint cool rim along the top and sides of every creature on screen, so they can be made out beyond the lantern.
	## Each rim is a copy of the creature's own frame, drawn over the darkness; RIM_SHADER keeps only its edge, and only where it is dark.
	var k := RIM_K * smoothstep(0.5, 1.0, dark); var list := []
	if k > 0.01 and world != null:
		var view := _view_rect(48.0); var cands := []
		for c in world.creatures:
			if is_instance_valid(c) and (c as Node2D).is_visible_in_tree(): cands.append(c.get("spr"))
		# 0.92.8: not the heroes: a hero is several layers (body, armour, weapon, shield), and a rim traced round the body alone cut
		# across the gear. A hero carries a lantern and is never lost in the dark anyway.
		for sp in cands:
			if sp is Sprite2D and (sp as Sprite2D).texture != null and (sp as Sprite2D).is_visible_in_tree() and view.has_point((sp as Sprite2D).global_position): list.append(sp)
	while rims.size() < list.size():
		var g := Sprite2D.new(); var m := ShaderMaterial.new(); m.shader = rim_shader; m.set_shader_parameter("light_map", vp.get_texture()); g.material = m; halo_layer.add_child(g); rims.append(g)
	for i in rims.size():
		var g := rims[i]; g.visible = i < list.size()
		if not g.visible: continue
		var s: Sprite2D = list[i]; var tx := s.texture; g.texture = tx; g.region_enabled = s.region_enabled; g.region_rect = s.region_rect
		g.flip_h = s.flip_h; g.flip_v = s.flip_v; g.offset = s.offset; g.centered = s.centered; g.hframes = s.hframes; g.vframes = s.vframes; g.frame = s.frame
		g.global_transform = s.get_global_transform(); g.modulate = Color(1, 1, 1, s.modulate.a * (s.get_parent() as CanvasItem).modulate.a)
		var ts := Vector2(tx.get_size()); var rr := Rect2(Vector2.ZERO, ts)
		if s.region_enabled: rr = s.region_rect
		elif s.hframes > 1 or s.vframes > 1: var cs := ts / Vector2(s.hframes, s.vframes); rr = Rect2(Vector2(s.frame % s.hframes, s.frame / s.hframes) * cs, cs)
		var m := g.material as ShaderMaterial; m.set_shader_parameter("rect", Vector4(rr.position.x / ts.x, rr.position.y / ts.y, rr.end.x / ts.x, rr.end.y / ts.y)); m.set_shader_parameter("rim_k", k)
	stats["rims"] = list.size()

const FALL := [[0.0, 1.0], [0.18, 0.92], [0.42, 0.62], [0.68, 0.26], [0.86, 0.07], [1.0, 0.0]]      # the falloff's stops (offset, strength), as drawn
const FALL_CORE := [[0.0, 1.0], [0.10, 0.95], [0.26, 0.58], [0.5, 0.22], [0.78, 0.06], [1.0, 0.0]]      # round 2: a bright middle, a quick falloff
const FALL_WARM := [[0.0, 1.0], [0.2, 0.8], [0.45, 0.45], [0.7, 0.16], [1.0, 0.0]]                       # round 2: the warm wash

static func soft(x: float, amb := 0.0) -> float:
	## Light past KNEE (or past the ambient, if that is higher) eased toward 1, as OVER_SHADER does.
	var k := minf(maxf(KNEE, amb), 0.995)
	return x if x <= k else k + (1.0 - k) * (1.0 - exp(-(x - k) / (1.0 - k)))

func light_at(world_pos: Vector2) -> Color:
	## The light falling on a spot of the world, worked out the same way the light map is painted (without flicker or light painters):
	## the ambient colour plus each light's pool, eased under full light as the shader does. Works without a screen, for the tests and
	## for gameplay checks.
	var c := ambient; var taken := 0.0
	for n in get_tree().get_nodes_in_group("light_spot"):
		var l := n as PointLight2D
		if l == null or not l.is_visible_in_tree(): continue
		var f := factor(l) * l.energy
		if f <= 0.01: continue
		var ls := l as LightSpot; var r := reach_of(l); var at: Vector2 = l.global_position + l.offset + Vector2(0.0, ls.drop if ls != null else 0.0)
		var q := (world_pos - at) / maxf(1.0, r); var d := q.length(); var stops: Array = FALL_CORE if ls != null and ls.core else FALL
		var s := 0.0
		if ls != null and ls.shape == "spill":
			var u := absf(q.x) / SPILL.x; var v := absf(q.y) / SPILL.y; var rr := sqrt(u * u + v * v)
			if rr >= 1.0: continue
			s = spill_k(rr)
		else:
			if d >= 1.0: continue
			for i in range(1, stops.size()):
				if d <= float(stops[i][0]): var a: Array = stops[i - 1]; var b: Array = stops[i]; s = lerpf(float(a[1]), float(b[1]), (d - float(a[0])) / (float(b[0]) - float(a[0]))); break
		c += l.color * (f * s * mul_of(l)); taken += minf(1.0, f) * s * REPLACE
	c = Color(maxf(0.0, c.r - ambient.r * minf(taken, 1.0)), maxf(0.0, c.g - ambient.g * minf(taken, 1.0)), maxf(0.0, c.b - ambient.b * minf(taken, 1.0)))      # round 2: _paint_sub (clamped as the map is)
	return Color(soft(c.r, ambient.r), soft(c.g, ambient.g), soft(c.b, ambient.b), 1.0)

func sample(world_pos: Vector2) -> Color:
	## The light falling on a spot of the world, read back from the light map (slow: for the tests and the peek).
	var img: Image = vp.get_texture().get_image()
	var sp: Vector2 = (Transform2D.IDENTITY.scaled(Vector2(map_scale, map_scale)) * world.get_viewport().get_canvas_transform()) * world_pos
	var x := clampi(int(sp.x), 0, img.get_width() - 1); var y := clampi(int(sp.y), 0, img.get_height() - 1); var px := img.get_pixel(x, y)
	return Color(soft(px.r / MAP_K, ambient.r), soft(px.g / MAP_K, ambient.g), soft(px.b / MAP_K, ambient.b), 1.0)      # round 2: the map holds light at MAP_K
