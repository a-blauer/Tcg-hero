class_name World
extends Node2D
## Terrain, lazily generated chunk by chunk; landmarks; the underground; collision, spawning and effects.

const N := DB.WORLD                 # tiles across
const OH := DB.OVER                 # rows of the overworld. Everything below row OH is underground or indoors
const NH := OH + DB.UNDER
const T := DB.TILE
const CW := N / 16
const CN := N / 8
const CNH := OH / 8
## The lie of the land. North is up (row 0). From the top: a cold sea, then the twelve zones, the last and hardest first, each ZH rows; then a neck of land
## running down to the city on the south coast. A ridge of rock parts each zone from the next, with one pass through it.
const ZH := 435                     # rows to a zone (0.63.0: 35% less ground than the 622 of 0.49.0, which was half of the 880 drawn; PlanScale)
#const ZH_WAS := 880                     # rows to a zone: with the coasts, about ten times the ground of one of the old islands
const CAP := DB.OVER - 320 - 12 * ZH      # rows of sea north of the last zone. The city stays on the rows it always stood on, so the shorter zones leave more sea to the north
#const CAP_WAS := 208                    # rows of sea north of the last zone
const SY := CAP + 12 * ZH           # the row where the first zone ends and the neck begins
const CITY_MID := Vector2i(N / 2, SY + 150)      # the middle of Inkhaven's square
const WALL_DY := -37                # the city wall runs this many rows north of the square
const GATE_DX := -14                # and the North Gate is in it on this street
const SMALL_AT := {"arena": Vector2i(250, SY + 190), "vault": Vector2i(1030, SY + 190)}      # the tournament isle and the sealed isle lie off the south coast, either side of the city
const PASS_X := [824, 456, 796, 400, 852, 484, 810, 428, 838, 470, 753]      # the column each ridge's pass is in: ridge k parts zone k from zone k + 1, so the road north crosses every zone on a slant
## Where each zone's old heart lies, in tiles from the zone's north-west corner: the crossroads its hand-laid plan is drawn round (IslePlan).
const HEART := [[640, 560], [430, 440], [820, 470], [520, 410], [760, 480], [480, 440], [800, 430], [470, 470], [780, 440], [520, 460], [760, 440], [600, 430]]
## And its blimp station, from the heart: off the road, to be found. The first zone has none: it is a walk from the city gate.
const STATION := [[0, 0], [250, 150], [-260, 130], [270, -150], [-250, 160], [280, 140], [-270, -150], [260, 170], [-260, 150], [270, -160], [-250, 170], [240, 180]]
const LAND_SEED := 4242               # the seed of the land itself: every game is played on the same continent
const BUCKET := 64                  # what is laid by hand is filed by the 64-tile square it touches
const SMALL_R := 46.0               # the tournament isle and the sealed isle
const CITY_R := 84.0                # Inkhaven, where the shop stands: streets, of which you walk the middle
const PLAN_K := 1.0                 # the hand-laid plans are drawn in tiles, as they lie
const SHOP_SLOT := 58               # the shop's own room, kept with the other indoor places
const SHOP_SIZE := [Vector2i(22, 10), Vector2i(22, 10), Vector2i(26, 11), Vector2i(30, 12), Vector2i(36, 13), Vector2i(42, 14), Vector2i(48, 15)]    # the shop floor out front, in tiles, by shop level
const BACK_SIZE := [Vector2i(22, 9), Vector2i(22, 9), Vector2i(26, 10), Vector2i(30, 12), Vector2i(36, 15), Vector2i(42, 18), Vector2i(48, 22)]   # the back room behind it
const WALL_ROWS := 3                # the wall between the two, with the staff door through it
const ALLB := ["meadow", "forest", "desert", "tundra", "swamp", "volcanic", "crystal", "coast", "autumn", "fungal", "steppe", "barrens", "cave", "ruin"]
const LIES_FLAT := ["stairs", "vent", "prayer_flags", "rowboat", "driftwood", "dig_pit", "dig_pit_slate", "ice_hole", "spring", "lily"]      # they lie on the ground or in it: no standing shadow (1.17.0: rugs and pits had one)
const LAKE := [0.60, 0.60, 0.74, 0.54, 0.36, 0.48, 0.62, 0.46, 0.60, 0.50, 0.68, 0.72]      # few chance ponds: the water that matters on each island is laid by hand (IslePlan)
## What is hidden about an island for whoever explores it. The only way underground is the zone's dungeon, behind its camp (IslePlan lays both).
const POI_KINDS := ["den", "den", "spring", "spring", "statue", "chest", "chest", "chest", "chest", "chest", "chest", "chest", "chest"]      # what chance hides in a zone; what is hidden on purpose is in its plan (ZonePlan)
const POI_NAME := {"arena": "Boss", "mouth": "Dungeon", "cave": "Cave", "den": "Alpha den", "spring": "Clear spring", "statue": "Old statue", "chest": "Chest", "vault": "Sealed Vault"}

var gi := {}                        # ground name -> index
var gcol: Array[Color] = []
var ground := PackedByteArray()
var biome := PackedByteArray()
var solid := PackedByteArray()      # bit0 liquid or wall, bit1 prop, bit2 building
var cgen := PackedByteArray()
var coarse := PackedByteArray()
var n_land := FastNoiseLite.new(); var n_lake := FastNoiseLite.new(); var n_det := FastNoiseLite.new()
var _tb := 0
var centers := {}
var order: Array = []               # the zones, first to last (south to north)
var zone_b := PackedByteArray()     # zone number -> region index (ALLB)
var rock_g := PackedInt32Array()    # ridge number -> the ground its rock is
var rock_ids := {}                  # every ground that is ridge rock
var isle_maps := {}                 # zone or place name -> ImageTexture
var stations := {}                  # zone -> top-left tile of its blimp station (none for the first zone)
var passes: Array = []              # the gates in the ridges, as landmarks: passes[k] is the way from zone k to zone k + 1
var plan_n := 0
var pond_off := PackedByteArray()   # region index -> 1 where no pond is left to chance: the zone's water is all laid by hand
var grottos := 0                    # how many secret caves the zones have between them so far: each takes the next underground block (Grotto.FIRST_SLOT on)
var haunts: Array = []              # hunting grounds laid by hand: {pos, r, ...} (see ZonePlan and _spawn_near)
var pass_t := 0.0
var stamps := []
var plan_stamps := {}           # what was laid by hand, filed by 64-tile square: rivers, roads, lakes, fields (see _file)
var dressed := {}               # 1.7.0: the zones dressed by hand (ZonePlan.dressing): nothing solid grows in them by chance
var yards: Array = []             # 1.18.0: the landings' painted ground: [where it lies, in pixels of the world, and its corner in the picture] (Landing.paint)
var trim := {}                    # 1.18.0: a prop set down a few pixels off its tile, or turned round: tile -> [across, down, turned] (Landing.dress)
var pads := {}                  # 1.9.0: the tiles of the blimp landings' yards (Landing): only what stands there on purpose does
var dress_g := {}               # the ground under their fields and woods, by tile
var flat_img: Image = null
var nudges := {}                # 1.18.0: what a hand-made place (Scenes) set down exactly: tile -> [so many pixels aside, turned round]
var flats := {}                 # what lies flat on the ground there (plowed furrows): tile -> prop
var scenery := {}               # tiles whose tree, bush or crop is only to look at: nothing can be taken from it
var gardens := []               # ink plants growing together: {mid, tiles, id}
var garden_of := {}             # tile -> which garden
var once := {}                  # tiles whose tree, rock or plant never grows back once it is taken: the common outside the North Gate (1.10.1)
const NEVER := 1 << 30          # the day such a one is back
var sites := []                 # places to gather, for the chart: {kind, id, tx, ty, biome, name}
var pig_patches := []           # where the ink plants grow, for the chart: {biome, tx, ty, ink 0..3}
var ore_beds := []              # 0.91.0: where ore lies in beds (ZonePlan._ore_beds): {biome, tx, ty, id}
var plan_pois := []             # the places it named, added to the chart after everything older
var post_pois := []             # 0.97.0: the hostiles' outposts (Outpost), added to the chart after everything else, so no older place changes its number
var post_more := []             # 0.98.0: what the outposts' villages hide (a chief's war chest), after the outposts themselves
var placed := {}                # tile index -> prop id, set down by hand
var cleared := {}               # 2 x 2 cell -> true: nothing grows here by chance
var rings: Array = []            # 1.7.0: the floors bosses fight on: [middle, half its width, half its height, ground], in tiles. Nothing is set down on them and no water runs through
func on_ring(t: Vector2i, k := 1.0) -> bool: return rings.any(func(r): return (Vector2(t - (r[0] as Vector2i)) / Vector2(float(r[1]), float(r[2]))).length() < k)
func _lair_floors() -> void:
	## A road stops at a lair's edge: its floor is laid over the end of it.
	for r in rings:
		if r.size() <= 4: continue
		var c: Vector2i = r[0]; var box := Rect2(Vector2(c) - Vector2(float(r[1]), float(r[2])), Vector2(float(r[1]), float(r[2])) * 2.0)
		for key in plan_stamps:
			for st in plan_stamps[key]:
				if String(st.g) == "road" and not st.has("cut_c") and box.intersects(Rect2(st.x0, st.y0, st.x1 - st.x0 + 1, st.y1 - st.y0 + 1)): st["cut_c"] = c; st["cut_r"] = Vector2(float(r[1]) - 0.6, float(r[2]) - 0.6)
func _dry_rings() -> void:
	for r in rings:
		var c: Vector2i = r[0]; var wet := false
		for y in range(-int(r[2]), int(r[2]) + 1):
			for x in range(-int(r[1]), int(r[1]) + 1):
				if on_ring(c + Vector2i(x, y)) and (plan_wet(c + Vector2i(x, y)) or not _land(c + Vector2i(x, y))): wet = true
		if wet: plan_ell(c, float(r[1]) + 1.6, float(r[2]) + 1.6, "land"); plan_ell(c, float(r[1]), float(r[2]), String(r[3]))
var village_rects := []         # 0.99.1: each village's map, in tiles, known before anything of its zone is laid (no drawn boards run through one)
var kept := {}                  # 0.99.0: tile -> true: inside a village, where nothing stands but what its map puts there
var beside := {}                # 1.10.1: tile -> true: under or beside a big ore rock: nothing else is put there
var solid_extra := {}           # tile index -> true: under a landmark
var pois := []
var poi_tiles := {}
var live := {}                      # poi id -> Array of nodes
var blocks := {}                    # underground slot -> info
var zone := {}                      # empty on the surface
var return_pos := Vector2.ZERO
var chunks := {}
var chunk_props := {}
var prop_at := {}
var harvested := {}
var layer_img: Array[Image] = []
var turf := {}                      # 1.7.0: ground -> its four quarters, for the pieces of land (turf_of)
var decal_img: Image; var decals := {}      # 0.83.0: small marks baked into each zone's ground
var rim_img: Array[Image] = []
var mask_fill: Image
var mask_rim: Image
var mask_apron: Image               # 0.92.0 round 2: a 2 px band just outside a ground that fades into the one beneath (data/ground.json "apron")
var apron_img := {}                 # ground index -> its apron colour, ready to blit
var tone_mat: ShaderMaterial        # 0.92.0 round 2: the ground's large lighter and darker patches (TONE)
var tone_lut: ImageTexture
var tone_noise: ImageTexture
var tone_noise_img: Image          # the same, as an image, for tone_at
var n_drift := FastNoiseLite.new()  # 0.92.0 round 2: where the small things on the ground lie thick and where the ground is bare (drift_at)
var map_tex: ImageTexture
var bake_queue: Array[Vector2i] = []
var sway_mat: ShaderMaterial
var sway_tall: ShaderMaterial       # 0.92.0: the same wind for trees: only the crown moves (see SWAY)
var mask_shore: Image               # 0.92.0: the band of shallows off a shore, and the line of foam at its edge (masks_shore, masks_foam)
var mask_foam: Image
var shore_img: Image
var foam_img: Image
var relief_shader: Shader
## In a zone's dungeon the rock stands up out of the floor. `wall` says where the rock is (a little past the edges of the piece of ground being drawn, so the
## pieces meet without a seam). Rock with open floor below it shows its face: lit along the top, dark at the foot. The rest of the rock is its top, and is
## kept dim so the floor is what you look at. The floor is in shadow under a face and has a dark line where it meets rock on its other sides.
## 0.92.0: wind in a plant or a tree. Everything more than `cut` pixels above the foot moves sideways together, by one whole pixel or none,
## so the pixels never smear. A pixel whose source would lie outside the picture is left empty, so nothing from the next picture in the atlas
## bleeds in. The picture must be drawn with its offset centred across (x from -w/2 to w/2), as props are.
const SWAY := "shader_type canvas_item;
uniform float cut = 4.0;
varying float vy;
varying float lx;
varying float hw;
varying float ph;
varying vec4 vc;
void vertex() {
	vy = VERTEX.y; lx = VERTEX.x; hw = abs(VERTEX.x); vc = COLOR;
	ph = MODEL_MATRIX[3].x * 0.031 + MODEL_MATRIX[3].y * 0.017;
}
void fragment() {
	float g = sin(TIME * 0.9 + ph) + 0.35 * sin(TIME * 2.3 + ph * 0.37);
	float s = vy < -cut ? clamp(round(clamp(g, -1.0, 1.0) * 1.2), -1.0, 1.0) : 0.0;
	if (abs(lx - s) >= hw) { COLOR = vec4(0.0); }
	else { COLOR = texture(TEXTURE, UV - vec2(s * TEXTURE_PIXEL_SIZE.x, 0.0)) * vc; }
}"
## 0.92.0 round 2: the ground's tone. Large soft patches, laid in world space so the 128 px tiles never show repeating: in the lighter ones
## every ground colour moves toward the next step up its own ramp (warmer, yellower), in the darker ones toward the next step down (cooler,
## bluer). A colour is looked up in tone_lut (made by tone_table from data/palette.json); a colour that is not on a ground ramp is left alone
## (flowers, old art, the shallows). Same for every machine.
## Round 3: gentler. A patch moves only part of the way to the next step (an in-between tone: the steps are too far apart for this), and a
## 2 px band of a still smaller move runs round its edge, so the edge reads soft at 1x without any dither. The light patches come from one
## large smooth field; the darker ones from a smaller one, fewer and weaker, kept away from the light ones. tone_light and tone_dark:
## (threshold, band width in noise units, move inside, move in the band); tone_scale: (light field's size, dark field's size, how much the
## light field pushes the dark one away) in pixels.
const TONE_GLSL := "uniform sampler2D tone_noise : filter_linear, repeat_enable;
uniform sampler2D tone_lut : filter_nearest, repeat_disable;
uniform float tone_on = 1.0;
uniform vec4 tone_light = vec4(0.70, 0.022, 0.36, 0.14);
uniform vec4 tone_dark = vec4(0.24, 0.03, 0.26, 0.10);
uniform vec3 tone_scale = vec3(2100.0, 900.0, 0.45);
varying vec2 tone_w;
float tone_k(vec2 wp) {
	float n1 = texture(tone_noise, wp / tone_scale.x).r;
	if (n1 > tone_light.x) { float d1 = n1 - tone_light.x; return d1 > 2.0 * tone_light.y ? tone_light.z : (d1 > tone_light.y ? 0.5 * (tone_light.z + tone_light.w) : tone_light.w); }
	float n2 = texture(tone_noise, wp / tone_scale.y + vec2(0.37, 0.71)).r + tone_scale.z * (n1 - 0.5);
	if (n2 < tone_dark.x) { float d2 = tone_dark.x - n2; return d2 > 2.0 * tone_dark.y ? -tone_dark.z : (d2 > tone_dark.y ? -0.5 * (tone_dark.z + tone_dark.w) : -tone_dark.w); }
	return 0.0;
}
vec4 tone(vec4 c, vec2 uv, vec2 texel) {
	if (tone_on < 0.5 || c.a < 0.99) { return c; }
	vec2 tp = floor(uv / texel);
	vec2 wp = floor(tone_w - uv / texel + vec2(0.5)) + tp + vec2(0.5);
	float k = tone_k(wp);
	if (k == 0.0) { return c; }
	ivec3 c8 = ivec3(round(c.rgb * 255.0));
	int key = (c8.r >> 2) * 4096 + (c8.g >> 2) * 64 + (c8.b >> 2);
	vec4 e = texelFetch(tone_lut, ivec2(key % 512 + (k > 0.0 ? 0 : 512), key / 512), 0);
	int ea = int(round(e.a * 255.0));
	if (ea >= 128 && ea - 128 == (c8.r & 3) * 16 + (c8.g & 3) * 4 + (c8.b & 3)) { return vec4(mix(c.rgb, e.rgb, abs(k)), c.a); }
	return c;
}
"
const TONE := "shader_type canvas_item;
" + TONE_GLSL + "varying vec4 tone_c;
void vertex() { tone_w = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; tone_c = COLOR; }
void fragment() { COLOR = tone(texture(TEXTURE, UV), UV, TEXTURE_PIXEL_SIZE) * tone_c; }"
## The ground ramps the tone moves along (data/palette.json); water and foam are left as they are.
const TONE_RAMPS := ["grass_meadow", "grass_forest", "dirt", "sand", "grass_autumn", "grass_swamp", "grass_steppe", "desert", "barrens", "snow", "ash", "mud", "soil", "moss_fungal", "ground_crystal"]

const RELIEF := "shader_type canvas_item;
" + TONE_GLSL + "uniform sampler2D wall : filter_nearest, repeat_disable;
uniform float top = 0.4;
uniform float rim = 0.6;
uniform sampler2D faces : filter_nearest, repeat_disable;
uniform float f_row = 0.0;
uniform float f_n = 1.0;
uniform float f_h = 40.0;
float w_at(vec2 px) { return texture(wall, (px + vec2(48.0)) / 352.0).a; }
vec3 face(float x, float y) { return texture(faces, vec2((mod(x, 128.0)) / 128.0, (f_row * f_h + y + 0.5) / (f_n * f_h))).rgb; }
void vertex() { tone_w = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	vec4 c = tone(texture(TEXTURE, UV), UV, TEXTURE_PIXEL_SIZE);
	vec2 px = floor(UV * 256.0) + vec2(0.5);
	if (w_at(px) > 0.5) {
		float d = 99.0;                              // how far down it is to the foot of this rock: found in strides, then to the pixel
		for (int k = 1; k <= 5; k++) {
			float far = float(k) * 8.0;
			if (w_at(px + vec2(0.0, far)) < 0.5) { for (int i = 7; i >= 0; i--) { if (w_at(px + vec2(0.0, far - float(i))) < 0.5) { d = far - float(i); break; } } break; }
		}
		if (d <= f_h) { c.rgb = tone(vec4(face(px.x, f_h - d), 1.0), UV, TEXTURE_PIXEL_SIZE).rgb; }      // the front of the rock (assets/world/wall_faces.png)
		else {
			c.rgb *= top;
			float e = 99.0; bool side = false;       // 1.8.0: the coping: a hand's breadth of dressed rock along every edge you do not see the front of
			for (int i = 1; i <= 9; i++) {
				float fi = float(i);
				if (w_at(px - vec2(0.0, fi)) < 0.5) { e = fi; break; }
				if (w_at(px + vec2(fi, 0.0)) < 0.5 || w_at(px - vec2(fi, 0.0)) < 0.5) { e = fi; side = true; break; }
			}
			if (e <= 9.0) {
				float along = side ? px.y : px.x; float seam = mod(along + floor(mod(along, 128.0) / 32.0) * 5.0, 16.0);
				float k = e <= 1.0 ? 0.42 : (e <= 3.0 ? 1.45 : (e <= 7.0 ? 1.0 : 0.5));
				if (seam < 1.0 && e > 1.0 && e < 8.0) { k *= 0.6; }
				c.rgb = face(along, 2.0) * rim * k;
			}
		}
	} else {
		float up = 99.0;
		for (int i = 1; i <= 10; i++) { if (w_at(px - vec2(0.0, float(i))) > 0.5) { up = float(i); break; } }
		if (up <= 10.0) { c.rgb *= mix(0.42, 1.0, (up - 1.0) / 10.0); }
		if (w_at(px + vec2(0.0, 2.0)) > 0.5 || w_at(px + vec2(2.0, 0.0)) > 0.5 || w_at(px - vec2(2.0, 0.0)) > 0.5) { c.rgb *= 0.62; }
	}
	COLOR = c;
}"
var delve_map: Image                # the chart of the dungeon you are in: what you have seen of it so far
var delve_tex: ImageTexture
var delve_t := 0.0
var water: Array[Sprite2D] = []
var water_tex := []                 # 0.92.0: [the sea's frame, the fen's frame] for each of the two water frames (see _process)
var water_fen := 0

var ground_root: Node2D
var tele: Node2D
var ents: Node2D
var fx_root: Node2D
var floor_fx: Node2D
var light_root: Node2D
var modulate_node: CanvasModulate
var atmos: Atmosphere
var border: BorderLand      # 1.14.0: what stands along the zones' borders
var lighting: Lighting              # 0.92.0: the light map, halos and ambient light (src/lighting.gd)
var ambient: Ambient                # 0.92.0 (ambient): critters, drifting motes, smoke, cloud shadows, grass that parts (src/ambient.gd)
var player: Player
var town: Town
var dig: Dig                       # what lies under the shop (src/dig.gd)
var cam: Camera2D
var aside := Vector2.ZERO          # 2.1.3: how far the view stands to one side, for a list down the side of the screen (DigMenu)
var look_v := Vector2.ZERO       # how far the view leans toward a boss
var look_t := 0.0
func look_at_boss(who, secs: float) -> void: boss = who; look_t = secs
var creatures: Array = []
var boss = null
var leader = null                # 2.4.0: who leads a town or a fort under the shop, once they are there: their health is shown like a boss's
var freeze := 0.0
var shake := 0.0:                    # 1.9.0: the ground shakes for everyone near it
	set(v):
		if v > shake + 0.2 and Net.air == Net.WORLD and Net.live(): Net.show("shake", Sfx.src, [v])
		shake = v
var kick_v := Vector2.ZERO          # a shove of the camera in the direction of a blow
var spawn_t := 0.0
var poi_t := 0.0
var hud
var _last_dark := -1.0
var weather := "clear"
var spare_t := 20.0
var weather_t := 40.0

func _ready() -> void:
	for i in DB.ground_order.size(): gi[DB.ground_order[i]] = i
	for b in ["3a86b4", "e6cf96", "dcae68", "b4684a", "55683c", "5a5058", "4a3426", "5f7a3a", "b4ac5c", "6cb04e", "9c9440", "3f7a46", "3c6464", "e6eef6", "4c4046", "4a4658", "5a5a6c", "7a3a2c", "8a838a", "8a78b4", "b89a6c", "9a8c62", "8c8e96", "e8641e", "6e4c34", "5c5464", "8c867a", "2a2430", "495162", "4a4652", "3a86b4", "1a1418", "8a5a34", "9a8a70", "7a2430", "6e685c", "c8e6f4", "7a5230"]: gcol.append(Color(b))      # (1.18.0: with the grounds of Mirefen and Emberfall, art_src/art280_land_ground.py, where they stand in ground.json)
	var gimg: Image = DB.t("world/ground").get_image(); gimg.convert(Image.FORMAT_RGBA8)
	while gcol.size() < DB.ground_order.size():                      # the grounds the list above stops short of (the rock of each dungeon, which now also stands as ridges): the chart takes its colour from the picture
		var gx := gcol.size() * 128; var sum := Vector3.ZERO
		for sy in range(8, 128, 16):
			for sx in range(8, 128, 16): var px := gimg.get_pixel(gx + sx, sy); sum += Vector3(px.r, px.g, px.b)
		gcol.append(Color(sum.x / 64.0, sum.y / 64.0, sum.z / 64.0).darkened(0.25))
	for k in ["water", "water2"]:
		var w := Sprite2D.new(); w.texture = ImageTexture.create_from_image(gimg.get_region(Rect2i(gi[k] * 128, 0, 128, 128))); w.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		w.region_enabled = true; w.region_rect = Rect2(0, 0, 1152, 768); w.z_index = -30; add_child(w); water.append(w)
	if ResourceLoader.exists("res://assets/world/water_swamp.png"):      # 0.92.0: Mirefen's still, green water with duckweed on it (art_src/art92_world2_ground.py)
		var ws: Image = DB.t("world/water_swamp").get_image(); ws.convert(Image.FORMAT_RGBA8)
		for i in 2: water_tex.append([water[i].texture, ImageTexture.create_from_image(ws.get_region(Rect2i(i * 128, 0, 128, 128)))])
	ground_root = Node2D.new(); ground_root.z_index = -20; add_child(ground_root)
	tele = Node2D.new(); tele.z_index = -5; tele.set_script(load("res://src/telegraphs.gd")); add_child(tele); tele.world = self
	floor_fx = Node2D.new(); floor_fx.z_index = -4; add_child(floor_fx)      # the parts of ability effects that lie on the ground: over the terrain and the enemies' warnings, under everyone
	ents = Node2D.new(); ents.y_sort_enabled = true; add_child(ents)
	if not G.fell_asleep.is_connected(go_to_bed): G.fell_asleep.connect(go_to_bed)
	light_root = Node2D.new(); light_root.z_index = 40; add_child(light_root)
	fx_root = Node2D.new(); fx_root.z_index = 50; add_child(fx_root)
	var rm := ReachMark.new(); rm.w = self; add_child(rm)            # 1.10.0: what your next swing would gather
	modulate_node = CanvasModulate.new(); add_child(modulate_node)
	atmos = Atmosphere.new(self); add_child(atmos); border = BorderLand.new(self); add_child(border)
	lighting = Lighting.new(self); add_child(lighting)      # 0.92.0
	add_child(LavaGlow.new(self))                                     # 0.92.0: lava lights its own banks (src/lava_glow.gd)
	ambient = Ambient.new(self); add_child(ambient)                    # 0.92.0 (ambient): life in the scene
	var sh := Shader.new()
	# Wind moves the crown one whole pixel at a time, and the crown moves as one piece. A smooth lean would slide every
	# row of pixels separately and draw a line that crawls up and down the tree.
	sh.code = SWAY                                                    # 0.92.0: shifts what is drawn, not the corners of the picture (which sheared it)
	sway_mat = ShaderMaterial.new(); sway_mat.shader = sh; sway_mat.set_shader_parameter("cut", 4.0)
	sway_tall = ShaderMaterial.new(); sway_tall.shader = sh; sway_tall.set_shader_parameter("cut", 22.0)
	relief_shader = Shader.new(); relief_shader.code = RELIEF
	_tone_setup()                                                     # 0.92.0 round 2
	_prepare_images(gimg)

func setup(first_time: bool) -> void:
	generate(int(G.state.seed))
	dig = Dig.new(); add_child(dig); dig.open(self)
	town = Town.new(); town.world = self; add_child(town)
	if G.state.get("relocate", false): _relocate()
	BringIn.all(self)                                                   # 1.25.1: everything you have built stands in the shop, whatever version the save is from
	blocks[SHOP_SLOT] = _gen_shop()
	if first_time:
		var r := shop_rect(); var cx := r.position.x + r.size.x / 2
		G.state.hall = [cx - 2, r.position.y + 1]
		G.state.buildings.append({"uid": G.uid(), "type": "town_hall", "tx": cx - 2, "ty": r.position.y + 1, "lvl": 1})
		G.state.buildings.append({"uid": G.uid(), "type": "market_stall", "tx": r.position.x + 2, "ty": r.position.y + 4, "lvl": 1})
		G.state.player.x = (cx + 0.5) * T; G.state.player.y = (r.position.y + 3.5) * T
		G.town(G.state.start_biome).found = true
	if G.state.get("starter", false):                                  # 1.8.0: a new shop has a press and a cutter already, and enough paper and ink for its first cards
		G.state.erase("starter")
		if not G.state.buildings.any(func(b): return DB.LINE.has(String(b.type))): _add_line(["card_press", "card_cutter"])
		for id in DB.STARTER: G.state.items[id] = int(G.state.items.get(id, 0)) + int(DB.STARTER[id])
		Learn.start()                                                  # 1.26.0: and your grandmother's cards, which you can print from the first day
	if G.count_of("mailbox") == 0: _add_mailbox()
	if G.count_of("imbue_altar") == 0 and not Net.client(): _add_altar()      # 1.0.3: every shop has an Imbuing Altar in its back room
	if not G.state.get("table_given", false) and not Net.client():    # 0.74.0: every shop has a Crafting Table upstairs from the start; a save that has none is given one, once
		G.state["table_given"] = true
		if G.count_of("craft_table") == 0: var ur0 := up_rect(); G.state.buildings.append({"uid": G.uid(), "type": "craft_table", "tx": ur0.position.x + 5, "ty": ur0.position.y, "lvl": 1, "prog": 0.0, "on": true, "rot": 0})
	for k in (G.state.get("cut", {}) as Dictionary):
		if once.has(int(k)): G.state.cut[k] = NEVER
		harvested[int(k)] = int(G.state.cut[k])      # what was felled earlier today stays felled
	town.build_all()
	player = Player.new(); player.world = self; player.position = Vector2(G.state.player.x, G.state.player.y); ents.add_child(player)
	cam = Camera2D.new(); cam.position_smoothing_enabled = true; cam.position_smoothing_speed = 9.0
	cam.process_callback = Camera2D.CAMERA2D_PROCESS_PHYSICS        # 0.92.8: the hero moves on physics ticks; a camera eased on drawn frames made them shiver against it
	player.add_child(cam); cam.make_current(); cam.zoom = Vector2.ONE * G.view_zoom()
	G.settings_changed.connect(_view)
	if G.state.get("rehome", false) and player.position.y < OH * T: player.position = _free_near(dock_pos("home"))      # a save from before the islands were made smaller: nothing out there is where it was
	G.state.erase("rehome")
	if player.position.y >= OH * T:      # saved indoors: the shop is the only indoor place a day can start in
		if shop_side(tile_of(player.position)) == "": player.position = Vector2(blocks[SHOP_SLOT].entry.x * T, blocks[SHOP_SLOT].entry.y * T + 8)
		zone = blocks[SHOP_SLOT]; return_pos = shop_door() + Vector2(0, 10)
	elif not free_at(player.position, 5.0):                              # a save from before the islands were reshaped can leave you standing in the sea
		player.position = _free_near(dock_pos("home"))
	_limits()
	_update_chunks(true)

func _relocate() -> void:
	## A save from before the shop had two rooms (or before there was a shop at all): carry everything indoors. The counter goes
	## against the front room's back wall; customer-facing fixtures are set out in rows in front, the rest in the back room.
	## Floor coverings are refunded; the mooring belongs to the city.
	G.state.items["stone"] = int(G.state.items.get("stone", 0)) + G.state.roads.size(); G.state.roads = []
	G.state.buildings = G.state.buildings.filter(func(b): return b.type != "blimp_dock")
	G.state.hall_level = max(int(G.state.hall_level), 1)
	while int(G.state.hall_level) < 6 and not _pack_shop(false): G.state.hall_level = int(G.state.hall_level) + 1
	_pack_shop(true); blocks[SHOP_SLOT] = _gen_shop()
	var r := shop_rect(); G.state.player.x = (r.position.x + r.size.x / 2 + 0.5) * T; G.state.player.y = (r.position.y + 3.5) * T; G.state.erase("relocate")

func _add_line(types: Array = DB.LINE) -> void:
	## A new shop opens with the beginner's equipment already in the back room, set out left to right in the order a card is made:
	## a washtub to make paper in, a mortar for ink, a proof press, and a knife and rule to cut with.
	var r := back_rect(); var x := r.position.x + 1; var y := r.position.y + 1
	for type in types:
		if types.size() == DB.LINE.size() and G.count_of(type) > 0: continue
		var d: Dictionary = DB.fix(type, 0)
		while true:                                                      # 1.0.3: past anything already standing there (the Imbuing Altar)
			if x + int(d.tw) > r.end.x - 1: x = r.position.x + 1; y += 3
			if y + int(d.th) > r.end.y - 1 or room_free(Rect2i(x, y, int(d.tw), int(d.th))): break
			x += 1
		G.state.buildings.append({"uid": G.uid(), "type": type, "tx": x, "ty": y, "lvl": 1}); x += int(d.tw) + 1

func _add_mailbox() -> void:
	## Every shop has one Letter Box. It stands against the back wall of the shop floor, left of the counter, well clear of both doors.
	var r := shop_rect(); var sd := staff_door(); var cx := r.position.x + r.size.x / 2
	var box := {"uid": 0, "type": "mailbox", "tx": 0, "ty": 0, "lvl": 1}; var taken := BringIn.standing(self)
	for y in range(r.position.y + 1, r.end.y - 2):
		for x in range(r.position.x + 1, r.end.x - 1):
			if absi(x - sd.x) <= 1 or (absi(x - cx) <= 1 and y > r.end.y - 4): continue
			if BringIn.fits(self, box, Vector2i(x, y), taken, 1):         # 1.25.1: by footprint (Town.can_place says no to everything while the shop is being laid out, and that was taken for a yes: it could land on something)
				box.uid = G.uid(); box.tx = x; box.ty = y; G.state.buildings.append(box); return

func _add_altar() -> void:
	## 1.0.3: the Imbuing Altar stands in the back room from the start, against the back wall towards the Finished Cards bin (the beginner's
	## stations are set out from the other end): beside the Card Press in an older save that has one. Nothing is built for it, nothing pays for it.
	## This runs before the town is laid out, so the room is checked here by footprint, not by Town.can_place (which needs you standing in the shop).
	var r := back_rect(); var tw := int(DB.fix("imbue_altar", 0).tw); var th := int(DB.fix("imbue_altar", 0).th)
	var near := Vector2i(card_bin().x - 4, r.position.y)
	for b in G.state.buildings:
		if String(b.type) == "card_press" and r.has_point(Vector2i(int(b.tx), int(b.ty))): near = Vector2i(int(b.tx) + int(DB.fix("card_press", int(b.get("rot", 0))).tw) + 1, int(b.ty))
	var spots := []
	for y in range(r.position.y, r.end.y - th + 1):
		for x in range(r.position.x, r.end.x - tw + 1): spots.append(Vector2i(x, y))
	spots.sort_custom(func(a, c): return [absi(a.y - near.y), absi(a.x - near.x)] < [absi(c.y - near.y), absi(c.x - near.x)])
	var altar := {"uid": 0, "type": "imbue_altar", "tx": 0, "ty": 0, "lvl": 1, "rot": 0}; var taken := BringIn.standing(self)
	for how in 2:                                                    # 1.25.1: where it stands in nobody's way, if there is such a place (in an older shop with a full back wall it stood right in front of the stations)
		for s in spots:
			if room_free(Rect2i(s, Vector2i(tw, th + 1))) and (how > 0 or BringIn.fits(self, altar, s, taken, 0)):      # and a tile in front of it to stand on
				altar.uid = G.uid(); altar.tx = s.x; altar.ty = s.y; G.state.buildings.append(altar); return
	G.state.buildings.append({"uid": G.uid(), "type": "imbue_altar", "tx": r.position.x + 1, "ty": r.end.y - 3, "lvl": 1, "rot": 0})      # a full room: it waits to be moved

func room_free(f: Rect2i) -> bool:
	## 1.0.3: whether a footprint in the back room is clear: inside it, on no other fixture, and clear of the doorway, the Finished Cards bin
	## and the loft stairs. Usable before the town is laid out.
	var r := back_rect(); var sd := staff_door()
	if not r.encloses(f): return false
	for keep in [Rect2i(sd.x - 1, r.end.y - 2, 4, 2), Rect2i(card_bin().x - 1, r.position.y, 4, 2)] + ([Rect2i(loft_door().x - 1, r.position.y, 4, 2)] if has_loft() else []):
		if f.intersects(keep): return false
	for b in G.state.buildings:
		if not DB.BUILDINGS.has(String(b.type)) or String(b.type) in ["road", "cobble"]: continue
		var d: Dictionary = DB.fix(String(b.type), int(b.get("rot", 0)))
		if f.intersects(Rect2i(int(b.tx), int(b.ty), int(d.get("tw", 1)), int(d.get("th", 1)))): return false
	return true

func _pack_shop(apply: bool) -> bool:
	## Lay every fixture out in rows, each in its own room, leaving aisles and both doors clear. Returns false if a room is too small.
	var fr := shop_rect(); var bk := back_rect(); var cx := fr.position.x + fr.size.x / 2; var sd := staff_door(); var ok := true
	for side in ["front", "back"]:
		var room: Rect2i = fr if side == "front" else bk
		var x := room.position.x + 1; var y := room.position.y + (4 if side == "front" else 1); var row_h := 0
		for b in G.state.buildings:
			if apply: b["rot"] = 0                                 # laid out afresh, everything faces the front again
			var d: Dictionary = DB.batlas[b.type]; var tw := int(d.tw); var th := int(d.th)
			if b.type == "town_hall":
				if apply and side == "front": b.tx = cx - 2; b.ty = fr.position.y + 1; G.state.hall = [cx - 2, fr.position.y + 1]
				continue
			if DB.side_of(b.type) != side and not (DB.side_of(b.type) == "any" and side == "back"): continue
			for tries in 3:
				if x + tw > room.end.x - 1: x = room.position.x + 1; y += row_h + 2; row_h = 0
				var clash := false
				if side == "front" and y + th >= room.end.y - 2 and x + tw > cx - 3 and x < cx + 2: clash = true           # the way to the street door
				if side == "back" and y + th >= room.end.y - 1 and x + tw > sd.x - 1 and x < sd.x + 3: clash = true         # the way to the staff door
				if not clash: break
				x = (cx + 2) if side == "front" else (sd.x + 3)
			if y + th > room.end.y - 1: ok = false; break
			if apply: b.tx = x; b.ty = y
			x += tw + 1; row_h = max(row_h, th)
	return ok

func _view() -> void:
	## The game zoom setting changed, or the window did.
	if cam == null or player == null: return
	var z := Vector2.ONE * G.view_zoom()
	if hud != null and hud.decor != null and hud.decor.has_view: hud.decor.keep_zoom = z; hud.decor.hold_view()      # (the Build screen has a zoom of its own)
	elif not cam.zoom.is_equal_approx(z): cam.zoom = z; _limits()

var view_up := false                # the floor of the shop the view is on
func _limits() -> void:
	view_up = in_shop() and player != null and upstairs_at(player.position)
	if hud != null and hud.decor != null and hud.decor.has_view: hud.decor.hold_view(); return      # 2.0.1: the Build screen has the view, and keeps it
	var r := Rect2i(0, 0, N, OH) if zone.is_empty() else zone.rect as Rect2i      # the overworld is one piece: the view stops only at its edges
	var vw: float = 320.0 / cam.zoom.x; var vh: float = 180.0 / cam.zoom.y            # half of what the camera shows
	if in_shop() or in_house() != "":   # a small room sits still in the middle of the screen; a big one scrolls
		var fr := ((up_bounds() if (player != null and upstairs_at(player.position)) else shop_bounds()) if in_shop() else house_rect(in_house())); var cx := (fr.position.x + fr.size.x / 2.0) * T; var cy := (fr.position.y + fr.size.y / 2.0) * T - 8.0
		var hw: float = max(fr.size.x * T / 2.0 + 28.0, vw); var hh: float = max(fr.size.y * T / 2.0 + 104.0, vh)      # room to scroll, so the panels at the top and bottom of the screen never hide a wall for good
		cam.limit_left = int(floor(cx - hw)); cam.limit_right = int(ceil(cx + hw)); cam.limit_top = int(floor(cy - hh)); cam.limit_bottom = int(ceil(cy + hh)); cam.reset_smoothing(); return
	var mx: float = (r.position.x + r.size.x / 2.0) * T; var my: float = (r.position.y + r.size.y / 2.0) * T
	var hx: float = max(r.size.x * T / 2.0, vw); var hy: float = max(r.size.y * T / 2.0, vh)                              # a place smaller than the view sits in the middle of it
	cam.limit_left = int(floor(mx - hx)); cam.limit_top = int(floor(my - hy)); cam.limit_right = int(ceil(mx + hx)); cam.limit_bottom = int(ceil(my + hy))
	cam.reset_smoothing()

# ------------------------------------------------------------------ generation
static func lands() -> int:
	## How many zones are laid out above ground. The digging game has only what lies just outside the town's walls: nobody can go farther, and laying out all twelve
	## took most of the time a save took to open. The tests of the old land still lay out everything.
	var a := OS.get_cmdline_user_args(); return 12 if a.has("--smoke") or a.has("--whole") else 1
func generate(seed_: int) -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = seed_
	for nz in [[n_land, 3, 0.0045, 3], [n_lake, 4, 0.02, 2], [n_det, 5, 0.035, 2]]:
		nz[0].seed = LAND_SEED + nz[1]; nz[0].noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; nz[0].frequency = nz[2]; nz[0].fractal_octaves = nz[3]
	# One continent, and the same one for everybody: the land is built by hand, so its shape does not turn on the save's seed. The seed still decides what
	# chance strews over it: which trees stand where, where the chests are hidden.
	order = DB.ZONE_ORDER.duplicate(); G.zone_order = order.duplicate()
	dressed.clear(); dress_g.clear(); pads.clear(); yards.clear(); trim.clear()                                 # the sites below are chosen on the bare land, whether this is the first game opened today or the third
	pond_off.resize(ALLB.size()); pond_off.fill(0); haunts.clear()
	for b in ZonePlan.ZONES:
		if not ZonePlan.ZONES[b].get("ponds", true): pond_off[ALLB.find(b)] = 1
	zone_b.resize(12); rock_g.resize(11); rock_ids.clear(); isle_maps.clear(); charts.clear(); chart_lines.clear(); chart_stamp += 1; stations.clear(); passes.clear()
	for i in 12: zone_b[i] = ALLB.find(order[i]); G.biome_level[order[i]] = [1, 2, 2, 3, 3, 4, 5, 5, 6, 7, 8, 9][i]
	for k in 11: rock_g[k] = int(gi[String(DB.DUNGEON[order[k]].wall)]); rock_ids[rock_g[k]] = true
	ground.resize(N * NH); biome.resize(N * NH); solid.resize(N * NH); cgen.resize(CW * (NH / 16)); cgen.fill(0); solid.fill(0)
	stamps.clear(); centers.clear(); pois.clear(); poi_tiles.clear(); blocks.clear(); zone = {}
	once.clear(); beside.clear(); plan_stamps.clear(); plan_n = 0; grottos = 0; plan_pois.clear(); post_pois.clear(); post_more.clear(); pig_patches.clear(); ore_beds.clear(); placed.clear(); cleared.clear(); kept.clear(); village_rects.clear(); rings.clear(); solid_extra.clear()
	_build_map()                                                    # the lie of the land, one sample to every eight tiles: the chart, and what can be walked to
	centers["city"] = CITY_MID
	for nm in SMALL_AT: centers[nm] = _find_site(SMALL_AT[nm], 6); stamp_ellipse(centers[nm], 9, 7)
	for i in 12:
		var site := _find_site(Vector2i(roundi(PlanScale.x(HEART[i][0], true)), zone_y0(i) + roundi(PlanScale.y(HEART[i][1], true))), 10); centers[order[i]] = site; stamp_ellipse(site, 9, 7)
	for b in DB.BIOMES: G.biome_center[b] = Vector2(centers[b])
	ZonePlan.lay(self)                                              # the road north, the passes, the stations
	RoadNet.reset(); IslePlan.singles.clear()
	ZonePlan.dress_ground(self)
	for b in DB.BIOMES: IslePlan.lay(self, b, 0)                    # each zone's old heart: its river, its landmarks, the camp at the mouth of its dungeon
	ZonePlan.dress(self, 0)                                         # and the country round each heart, for the zones that have been built out by hand
	_dry_rings()                                                    # 1.7.0: no river laid since runs over a floor that is fought on
	GateCommon.ground(self)
	if G.has_meta("yard"): Yard.ground(self)
	ZonePlan.more_stations(self)                                    # 1.5.0: each zone's other two stations, now its water and rock are known
	RoadNet.lay(self); Landing.dress(self); GateCommon.dress(self); _lair_floors()                               # 0.88.0: then every road off the main one, to what is worth a road, before anything is set down beside them
	for b in DB.BIOMES: if b == "meadow" or not G.has_meta("yard"): IslePlan.lay(self, b, 1)
	ZonePlan.dress(self, 1)
	if G.has_meta("yard"): Yard.dress(self)
	for ia in IslePlan.arranged:                                      # 1.7.0: a road laid since runs where something stood: the road has it
		if placed.has(ia) and not IslePlan.ARCH.has(String(placed[ia])) and plan_hit(Vector2i(int(ia) % N, int(ia) / N), ["road"]):
			var ft = DB.props[String(placed[ia])].get("foot"); placed.erase(ia); solid_extra.erase(ia)
			if ft is Array: for fy in int(ft[1]): for fx in range(-int(ft[0]), int(ft[0]) + 1): solid_extra.erase(int(ia) - fy * N + fx)
	# what is hidden about each zone
	for i in 12:
		var b: String = order[i]; var c: Vector2i = centers[b]; var zr := zone_rect(i)
		for kind in POI_KINDS:
			for tries in 80:
				var t := Vector2i(rng.randi_range(zr.position.x + 56, zr.end.x - 56), rng.randi_range(zr.position.y + 28, zr.position.y + ZH - 28))
				if not _land(t) or Vector2(t - c).length() < 22.0 or not walk_ok(t): continue
				if village_rects.any(func(rc): return (rc as Rect2).grow(3.0).has_point(Vector2(t))): continue      # a village's chests are its own
				if cleared.has((t.y / 2) * N + t.x / 2) or plan_hit(t, ["water", "lava", "road", "rock"]) or plan_hit(t + Vector2i(0, 2), ["water", "lava", "road", "rock"]) or plan_hit(t + Vector2i(0, -2), ["rock"]): continue
				if kind != "chest" and not (_land(t + Vector2i(2, 2)) and _land(t + Vector2i(-2, 2)) and _land(t + Vector2i(0, 3))): continue
				if kind != "chest" and [Vector2i(-4, 0), Vector2i(4, 0), Vector2i(-3, 2), Vector2i(3, 2), Vector2i(0, 3), Vector2i(-3, -1), Vector2i(3, -1)].any(func(o): return plan_hit(t + o, ["road"])): continue      # its pool or plinth keeps off every road
				var clash := false
				for dy in range(-10, 11, 5):
					for dx in range(-10, 11, 5):
						if poi_tiles.has((t.y + dy) / 5 * 100000 + (t.x + dx) / 5): clash = true
				if clash: continue
				var p := {"id": pois.size(), "kind": kind, "tx": t.x, "ty": t.y, "biome": b, "slot": -1}
				pois.append(p); poi_tiles[t.y / 5 * 100000 + t.x / 5] = true
				if kind != "chest": stamp_ellipse(t + Vector2i(0, 1), 3, 2, "")
				break
	var vs: Vector2i = centers["vault"] + Vector2i(0, -5)
	pois.append({"id": pois.size(), "kind": "vault", "tx": vs.x, "ty": vs.y, "biome": G.state.start_biome, "slot": 59}); stamp_ellipse(vs + Vector2i(0, 1), 4, 3, "")
	stamp_ellipse(centers["arena"], 15, 11, "ruin_floor")
	for pp in plan_pois: Landing.aside(self, pp); pp["id"] = pois.size(); pois.append(pp)
	ZonePlan.name_places(self)                                         # 0.78.0: the named places of every zone, after everything older
	for op in post_pois: op["id"] = pois.size(); pois.append(op)       # 0.97.0: and the outposts after those
	for op in post_more: op["id"] = pois.size(); pois.append(op)       # 0.98.0: then what their villages hide
	_place_finds()                                                     # 1.1.0: and last, each zone's card treasures
	Lands.late(self)                                                   # 1.18.0: then Mirefen's water and Emberfall's lava, round everything that is there
	if lands() < 12: ZonePlan.let_go()

func _place_finds() -> void:
	## 1.1.0: three card treasures in each zone (G.FIND_KINDS): each near one of the zone's named places, chosen for the world, a short walk off it
	## on open ground. They are set down after everything older, so no save's other places change their numbers.
	for i in 12:
		var b: String = order[i]; var places: Array = ZonePlan.PLACES.get(b, []).duplicate(); var r := RandomNumberGenerator.new(); r.seed = hash([int(G.state.seed), b, "finds"])
		for k in range(places.size() - 1, 0, -1):
			var j := r.randi_range(0, k); var tmp = places[k]; places[k] = places[j]; places[j] = tmp
		var used := 0
		for kind in G.FIND_KINDS:
			var done := false
			while used < places.size() and not done:
				var pl: Array = places[used]; used += 1
				var c := Vector2i(roundi(PlanScale.x(pl[1], true)), zone_y0(i) + roundi(PlanScale.y(pl[2], true)))
				for tries in 120:
					var t := c + Vector2i(r.randi_range(-26, 26), r.randi_range(-18, 18))
					if Vector2(t - c).length() < 8.0 or not _land(t) or not walk_ok(t) or not _land(t + Vector2i(4, 1)) or not _land(t + Vector2i(-4, 1)) or not _land(t + Vector2i(0, -3)): continue
					if cleared.has((t.y / 2) * N + t.x / 2) or plan_hit(t, ["water", "lava", "road", "rock"]) or plan_hit(t + Vector2i(0, 2), ["water", "lava", "rock"]): continue
					var clash := false
					for dy in range(-10, 11, 5):
						for dx in range(-10, 11, 5):
							if poi_tiles.has((t.y + dy) / 5 * 100000 + (t.x + dx) / 5): clash = true
					for op in pois:                                             # never inside or against a village
						if String(op.kind) == "outpost" and absi(int(op.tx) - t.x) <= int(op.hw) + 12 and absi(int(op.ty) - t.y) <= int(op.hh) + 12: clash = true
					if clash: continue
					pois.append({"id": pois.size(), "kind": kind, "tx": t.x, "ty": t.y, "biome": b, "slot": -1, "find": true}); poi_tiles[t.y / 5 * 100000 + t.x / 5] = true
					stamp_ellipse(t + Vector2i(0, -1), 6 if kind == "wreck" else 2, 4 if kind == "wreck" else 2, ""); done = true; break

func find_open(p: Dictionary) -> void:
	## 1.1.0: a card treasure found: its cards spill out, with what else a crashed supply blimp was carrying. Found once, for good.
	var key := "t%s" % str(p.id)
	if G.state.poi.has(key): return
	var pos := Vector2(p.tx * T + 8, p.ty * T + 12); var b := String(p.biome); var lv := G.level_of(b)
	G.state.poi[key] = int(G.state.day); G.state.stats["finds"] = int(G.state.stats.get("finds", 0)) + 1; Sfx.play("chest"); Sfx.play("reward", 0.6); _poi_free(p.id)
	var cards: Array = G.find_cards(String(p.kind), b, lv)
	for k in cards.size(): drop_item("card", pos + Vector2((k - (cards.size() - 1) / 2.0) * 9.0, 4), cards[k])
	if String(p.kind) == "wreck":                                     # the rest of the cargo: paper and ink for a shop, and a purse
		drop_item("gold", pos + Vector2(-10, 0), {"n": randi_range(3, 6) * lv})
		for k in 3: drop_item(["paper", "ink_k", "ink_c", "ink_m", "ink_y", "wood"][randi() % 6], pos + Vector2(randf_range(-14, 14), randf_range(-3, 5)))
	fx("ring", 5, pos + Vector2(0, -10), 0, Color("ffe08a"), 14.0, 1.4)
	G.toast.emit({"wreck": "Crates from a supply blimp, still sealed.", "binder": "A collector's binder that was lost long ago.", "promo": "A sealed promo tin with a card you can't get anywhere else."}[String(p.kind)], "cards")
	G.changed.emit()

# ------------------------------------------------------------------ zones
func zone_y0(i: int) -> int: return CAP + (11 - i) * ZH             # the top row of zone i (0 is the first, by the city; 11 the last, in the far north)
func zone_rect(i: int) -> Rect2i:
	## A zone's ground. The first runs on down the neck of land to the city wall.
	return Rect2i(0, zone_y0(i), N, ZH) if i > 0 else Rect2i(0, zone_y0(0), N, ZH + 150 + WALL_DY)
func zone_index(b: String) -> int: return order.find(b)
func ridge_y(k: int, x: float) -> float:
	## The middle of ridge k (between zone k and zone k + 1) at a column: it wanders a few rows either side of the line between them.
	return zone_y0(k) + n_det.get_noise_2d(x * 0.3, k * 173.0 + 31.0) * 15.0
## 1.5.0: one land from the city to the far north. Where one region ends and the next begins there is no sea any more but a barrier you cross
## on foot once you have built a way over it: the Wide River (Greenlands to Tidelands), the Sheer Cliffs (Tidelands to Drylands) and the Lava
## Flow (Drylands to the High Reaches). A tool bought in town gets you over (1.14.0: Travel; the other eight borders are BorderLand's).
const BARRIER := {2: "river", 5: "cliff", 8: "lava"}
func barrier_half(k: int, x: float) -> float:
	## Half the width of the barrier between two regions, at a column.
	var nz := n_det.get_noise_2d(x * 0.8, k * 71.0 + 400.0)
	match String(BARRIER.get(k, "")):
		"river": return 6.0 + nz * 1.5
		"cliff": return 4.5 + nz * 1.0
		"lava": return 5.0 + nz * 1.5
	return 0.0
func crossed(k: int, x: int) -> bool:
	## Whether a way has been built over barrier k at this column (each is three tiles wide).
	if G.state.is_empty(): return false
	for c in G.state.get("crossings", []):
		if int(c.k) == k and absi(int(c.x) - x) <= 1: return true
	return false
func barrier_at(t: Vector2i) -> int:
	## Which barrier a tile lies in (2, 5 or 8), or -1.
	for k in BARRIER:
		if absi(t.y - zone_y0(k)) > 40: continue
		if absf(t.y - ridge_y(k, float(t.x))) <= barrier_half(k, float(t.x)): return k
	return -1
func _ridge_half(k: int, x: float) -> float: return 5.0 + n_det.get_noise_2d(x * 1.3, k * 71.0 + 400.0) * 2.5
func pass_tile(k: int) -> Vector2i: return Vector2i(int(PASS_X[k]), roundi(ridge_y(k, float(PASS_X[k]))))
func gate_tile() -> Vector2i: return CITY_MID + Vector2i(GATE_DX, WALL_DY)      # the North Gate, in the city wall
const SAFE_R := 140.0               # 1.27.0: how many tiles from the North Gate nothing hostile is met: the player found enemies standing right at the city's door
func safe_ground(p: Vector2, more_ := 0.0) -> bool:
	## The open country just outside the city. No party comes in here, no animal that attacks on sight, and what follows a hero this far turns back (Creature.turn_back).
	return zone.is_empty() and Vector2(tile_of(p) - gate_tile()).length() < SAFE_R + more_
func _zone_i(x: int, y: int) -> int:
	## Which zone a tile belongs to. The ridge between two zones decides it, not the ruled line.
	if y >= SY: return 0
	if y < CAP: return 11
	var i := 11 - (y - CAP) / ZH; var into := y - zone_y0(i)
	if into < 30 and i < 11 and y < ridge_y(i, x): return i + 1
	if into > ZH - 30 and i > 0 and y >= ridge_y(i - 1, x): return i - 1
	return i
func _neck(y: int) -> float:
	## How far the land has narrowed toward the city: 0 in open country, 1 at the city wall. It begins to draw in a little way inside the first zone.
	var t := clampf((y - (SY - NECK_IN)) / float(NECK_IN + 113), 0.0, 1.0); return t * t * (3.0 - 2.0 * t)
const NECK_IN := 119                # rows inside the first zone where the neck begins (170 at the old size, shrunk with the zone)
func _shore_row(y: int) -> float:
	## The row of the shore's drawing that a row of the world shows. The shore was drawn for zones 622 rows tall, so a shorter zone shows the same bays and
	## headlands squeezed, and everything planned against them (a cove's chest, a jetty) still meets the water where it did.
	return SY - (SY - y) * 622.0 / ZH if y < SY else float(y)      # the city, and so the foot of the first zone, is on the rows it always was
func _west(y: int) -> float:
	## The column the west shore lies in at a row: long bays and headlands, with smaller ones on them.
	var sr := _shore_row(y); var w := 66.0 + n_land.get_noise_2d(7.3, sr * 0.6) * 72.0 + n_land.get_noise_2d(311.0, sr * 2.4) * 22.0
	w = N * 0.5 - (N * 0.5 - maxf(w, 18.0)) * PlanScale.K      # the land is narrower by as much as the zones are shorter
	return lerpf(w, CITY_MID.x - 74.0, _neck(y)) if y > SY - NECK_IN else w
func _east(y: int) -> float:
	var sr := _shore_row(y); var e := 66.0 + n_land.get_noise_2d(91.0, sr * 0.6) * 72.0 + n_land.get_noise_2d(577.0, sr * 2.4) * 22.0
	e = N * 0.5 + (N * 0.5 - maxf(e, 18.0)) * PlanScale.K
	return lerpf(e, CITY_MID.x + 74.0, _neck(y)) if y > SY - NECK_IN else e
func in_city(tx: int, ty: int) -> bool:
	## Inside the city wall.
	return ty >= CITY_MID.y + WALL_DY and absi(tx - CITY_MID.x) < 96 and ty < CITY_MID.y + 96
func next_zone(b: String) -> String:
	var i := order.find(b); return String(order[i + 1]) if i >= 0 and i < 11 else ""

func dock_tile(nm: String, si := 0) -> Vector2i:
	## Top-left tile of a blimp mooring: the one on the city square ("home"), a zone's station, or the landing on one of the two small isles.
	if nm == "home" or nm == "city": return centers["city"] + Vector2i(19, -10)      # 0.55.0: the sky dock has a yard of its own off the north-east corner of the square
	if stations.has(station_key(nm, si)): return stations[station_key(nm, si)]
	if stations.has(nm): return stations[nm]
	if DB.BIOMES.has(nm): return gate_tile() + Vector2i(-1, -9)      # the first zone has no station: its way in is the road from the North Gate
	return centers[nm] + Vector2i(6, 3)

func shop_door() -> Vector2:
	## Where the tamer stands in the street, facing the shop's front door.
	var c: Vector2i = centers["city"]; return Vector2(c.x * T, (c.y - 4.4) * T)

func in_shop() -> bool: return not zone.is_empty() and zone.kind == "shop"

func _shop_mid() -> Vector2i:
	## The tile at the middle of the front room's back wall. Both rooms are measured from here, so when the shop grows the front
	## spreads sideways and toward the street, the back room spreads sideways and away from it, and nothing standing has to move.
	var S := DB.BLOCK; return Vector2i((SHOP_SLOT % (N / S)) * S + S / 2, OH + (SHOP_SLOT / (N / S)) * S + 60)

func shop_rect() -> Rect2i:
	## The shop floor out front, in tiles: counter, display cases, customers.
	var sz: Vector2i = SHOP_SIZE[clampi(int(G.state.hall_level), 1, 6)]; var m := _shop_mid()
	return Rect2i(m.x - sz.x / 2, m.y, sz.x, sz.y)

func back_rect() -> Rect2i:
	## The back room, behind the wall: press, pens, staff and stock.
	var sz: Vector2i = BACK_SIZE[clampi(int(G.state.hall_level), 1, 6)]; var m := _shop_mid()
	return Rect2i(m.x - sz.x / 2, m.y - WALL_ROWS - sz.y, sz.x, sz.y)

const LOFT_ROWS := 9
func has_loft() -> bool: return G.state.get("loft", false)
func loft_rect() -> Rect2i:
	## The loft: a second workroom past the back room, up its own stair.
	var bk := back_rect(); return Rect2i(bk.position.x, bk.position.y - WALL_ROWS - LOFT_ROWS, bk.size.x, LOFT_ROWS)
func keep_loft(old: Rect2i) -> void:
	## 0.90.0: the loft lies beyond the back room, so when the shop grows and the back room deepens, the loft moves back with it,
	## and everything standing in it moves with it, instead of being left in the wall between them.
	if not has_loft(): return
	var dy := loft_rect().position.y - old.position.y
	if dy == 0: return
	for b in G.state.buildings:
		if old.has_point(Vector2i(int(b.tx), int(b.ty))): b["ty"] = int(b.ty) + dy
func loft_door() -> Vector2i: var bk := back_rect(); return Vector2i(bk.position.x + 3, bk.position.y - WALL_ROWS)      # top-left tile of the two-wide stair between the back room and the loft
func room_at(t: Vector2i) -> Rect2i:
	## The room a tile is in: the shop floor, the back room or the loft.
	if shop_rect().has_point(t): return shop_rect()
	if t.y >= _shop_mid().y + UP_DY - 6:
		for i in BEDROOMS:
			if up_bed(i).has_point(t): return up_bed(i)
		return up_rect()
	return loft_rect() if (has_loft() and loft_rect().has_point(t)) else back_rect()
func shop_bounds() -> Rect2i: return shop_rect().merge(back_rect()).merge(loft_rect()) if has_loft() else shop_rect().merge(back_rect())
func staff_door() -> Vector2i: return _shop_mid() + Vector2i(5, -WALL_ROWS)      # top-left tile of the two-wide doorway between the rooms

# ------------------------------------------------------------------ 0.74.0: upstairs. A floor of its own over the shop: one good-sized room in the
# middle that takes benches like the back room, and four bedrooms off it, each with a bed and a chest. It is laid in the same block as the shop, well
# below the front room, so nothing of one floor shows from the other; the stairs marked Upstairs carry you between them.
const UP_DY := 40                   # how far below the shop's middle the upstairs is laid
const UP_SIZE := Vector2i(27, 9)    # the middle room
const BED_SIZE := Vector2i(6, 5)    # each bedroom
const BEDROOMS := 4
func up_bed(i: int) -> Rect2i: var m := _shop_mid(); return Rect2i(m.x - 14 + i * 7, m.y + UP_DY, BED_SIZE.x, BED_SIZE.y)
func up_rect() -> Rect2i: var m := _shop_mid(); return Rect2i(m.x - 14, m.y + UP_DY + BED_SIZE.y + WALL_ROWS, UP_SIZE.x, UP_SIZE.y)
func up_bounds() -> Rect2i: return up_bed(0).merge(up_bed(BEDROOMS - 1)).merge(up_rect())
func up_door(i: int) -> Vector2i: var r := up_bed(i); return Vector2i(r.position.x + 2, r.end.y)      # top-left tile of the two-wide doorway from the middle room into bedroom i
func up_stair() -> Vector2i: var r := up_rect(); return Vector2i(r.end.x - 2, r.end.y - 2)             # top-left tile of the stairwell (two by two) in the middle room's corner
func up_stair_spot() -> Vector2: var s := up_stair(); return Vector2(s.x * T - 9.0, (s.y + 1) * T)     # where you stand to go down
func up_bed_tile(i: int) -> Vector2i: return up_bed(i).position                                       # the bed: two tiles wide, two deep, its head to the back wall
func up_bed_spot(i: int) -> Vector2: var b := up_bed_tile(i); return Vector2((b.x + 2) * T + 9.0, (b.y + 1) * T + 4.0)
func up_chest_tile(i: int) -> Vector2i: var r := up_bed(i); return Vector2i(r.end.x - 2, r.position.y)  # the chest: against the back wall, by the far side
const MIRROR_DOOR := 2                 # 0.92.11: the mirror stands on the right of this bedroom's door, where its lamp was
func mirror_x() -> float: return float((up_door(MIRROR_DOOR).x + 2) * T + 10)                      # the mirror's left edge, against the middle room's back wall
func mirror_spot() -> Vector2: return Vector2(mirror_x() + 9.0, float(up_rect().position.y * T) + 10.0)      # where you stand to look in it
func up_chest_spot(i: int) -> Vector2: var c := up_chest_tile(i); return Vector2((c.x + 0.5) * T, (c.y + 1) * T + 9.0)
func upstairs_at(p: Vector2) -> bool: return tile_of(p).y >= _shop_mid().y + UP_DY - 6
func use_stairs() -> void:
	## Up or down, from wherever you are.
	var up := not upstairs_at(player.position)
	player.position = _free_near(up_stair_spot() if up else bed_spot()); player.vel = Vector2.ZERO; _limits(); bake_view(); Sfx.play("step", 0.8); Sfx.play("ui_open", 0.4); G.changed.emit()      # 0.92.0 round 3: bake_view

func shop_side(t: Vector2i) -> String:
	## Which room a tile belongs to: "front", "back" (the back room, the loft, and the middle room upstairs), "bed" for a bedroom, "door" for a doorway, or "" for wall.
	if shop_rect().has_point(t): return "front"
	if back_rect().has_point(t): return "back"
	if t.y >= _shop_mid().y + UP_DY - 6:
		if up_rect().has_point(t): return "back"
		for i in BEDROOMS:
			if up_bed(i).has_point(t): return "bed"
			if Rect2i(up_door(i), Vector2i(2, WALL_ROWS)).has_point(t): return "door"
		return ""
	if has_loft():
		if loft_rect().has_point(t): return "back"
		if Rect2i(loft_door(), Vector2i(2, WALL_ROWS)).has_point(t): return "door"
	return "door" if Rect2i(staff_door(), Vector2i(2, WALL_ROWS)).has_point(t) else ""

func _gen_shop() -> Dictionary:
	var S := DB.BLOCK; var bx := (SHOP_SLOT % (N / S)) * S; var by := OH + (SHOP_SLOT / (N / S)) * S; var r := shop_rect(); var bk := back_rect()
	for cy in range(by / 16, (by + S) / 16):
		for cxx in range(bx / 16, (bx + S) / 16): cgen[cy * CW + cxx] = 1
	for y in range(by, by + S):
		for x in range(bx, bx + S): _put(x, y, gi.wall_dark, 13, 1 | (solid[y * N + x] & 4))
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x): _put(x, y, gi.planks, 13, solid[y * N + x] & 4)
	for y in range(bk.position.y, bk.end.y):
		for x in range(bk.position.x, bk.end.x): _put(x, y, gi.workfloor, 13, solid[y * N + x] & 4)
	var sd := staff_door()
	for y in range(sd.y, sd.y + WALL_ROWS):
		for x in [sd.x, sd.x + 1]: _put(x, y, gi.planks, 13, 0)
	if has_loft():
		var lf := loft_rect(); var ld := loft_door()
		for y in range(lf.position.y, lf.end.y):
			for x in range(lf.position.x, lf.end.x): _put(x, y, gi.planks, 13, solid[y * N + x] & 4)
		for y in range(ld.y, ld.y + WALL_ROWS):
			for x in [ld.x, ld.x + 1]: _put(x, y, gi.planks, 13, 0)
	var ur := up_rect()                                                 # upstairs: the middle room, the bedrooms off it, and what stands in them for good
	for y in range(ur.position.y, ur.end.y):
		for x in range(ur.position.x, ur.end.x): _put(x, y, gi.planks, 13, solid[y * N + x] & 4)
	var ust := up_stair()
	for y in [ust.y, ust.y + 1]:
		for x in [ust.x, ust.x + 1]: _put(x, y, gi.planks, 13, 1)
	for i in BEDROOMS:
		var br := up_bed(i); var ud := up_door(i)
		for y in range(br.position.y, br.end.y):
			for x in range(br.position.x, br.end.x): _put(x, y, gi.planks, 13, 0)
		for y in range(ud.y, ud.y + WALL_ROWS):
			for x in [ud.x, ud.x + 1]: _put(x, y, gi.planks, 13, 0)
		var bt := up_bed_tile(i); var ct := up_chest_tile(i)
		for y in [bt.y, bt.y + 1]:
			for x in [bt.x, bt.x + 1]: _put(x, y, gi.planks, 13, 1)
		for x in [ct.x, ct.x + 1]: _put(x, ct.y, gi.planks, 13, 1)
		for y in range(br.position.y + 2, br.end.y):                    # a rug by the bed
			for x in range(br.position.x + 2, br.end.x - 1): _put(x, y, gi.rug, 13, 0)
	var dx := r.position.x + r.size.x / 2
	_gen_outside(bx, S)
	for x in range(dx - DOOR_HALF, dx + DOOR_HALF): _put(x, r.end.y, gi.rug, 13, 0); _put(x, r.end.y - 1, gi.rug, 13, solid[(r.end.y - 1) * N + x] & 4)      # 0.90.0: double doors, four tiles wide
	for rd in G.state.roads:
		var rt := Vector2i(int(rd[0]), int(rd[1]))
		if r.has_point(rt) or bk.has_point(rt) or ur.has_point(rt) or (has_loft() and loft_rect().has_point(rt)): _put(rt.x, rt.y, [gi.planks, gi.rug, gi.tile][clampi(int(rd[2]) + 1, 0, 2)], 13, solid[rt.y * N + rt.x] & 4)
	return {"slot": SHOP_SLOT, "kind": "shop", "biome": G.state.start_biome, "poi": -1, "rect": shop_bounds().merge(up_bounds()).grow(16), "level": 0, "vault": false, "entry": Vector2i(dx, r.end.y - 2),
		"pois": [{"id": "shop:exit", "kind": "stairs", "tx": dx, "ty": r.end.y}]}

const DOOR_HALF := 2                # 0.90.0: the street door is twice this wide, either side of the middle of the front wall
const STREET_ROWS := 10             # 0.90.0: how much of the street is laid in front of the shop: the pavement, then the square
const SIDE_ROWS := 14               # 0.90.0: and how far the lanes and gardens beside it reach
func shop_top() -> int:
	## 0.90.0: the top row of the building: the back wall of the loft, or of the back room.
	return (loft_rect().position.y if has_loft() else back_rect().position.y) - WALL_ROWS
func _gen_outside(bx: int, S: int) -> void:
	## 0.90.0: what lies round the shop, seen through its windows and over its walls: the pavement and the square in front, a lane
	## down each side with the neighbours' houses beyond it, and a back lane. All of it is ground to look at; nobody walks there.
	var r := shop_rect(); var top := shop_top(); var y0 := maxi(top - 8, OH + (SHOP_SLOT / (N / S)) * S)
	for y in range(y0, r.end.y + STREET_ROWS + 1):
		for x in range(bx, bx + S):
			var inside := x >= r.position.x - 1 and x <= r.end.x and y >= top and y <= r.end.y
			if inside: continue
			var g: int = gi.meadow; var sq: int = gi.get(CityPlan.SQUARE, gi.tomb_floor); var setts: int = gi.get(CityPlan.SETTS, gi.ruin_floor)      # 0.92.0: the city's own paving
			# 1.1.2: as it really is round the shop: the square in front (flagstones fifteen tiles either side of the door, the lane that
			# bounds it, then the greens), a band of setts along the shop fronts, greens either side where the Guild and the Exchange
			# stand, and North Lane behind
			var mid: int = (r.position.x + r.end.x) / 2; var off: int = absi(x - mid)
			var half: int = maxi(15, r.size.x / 2 + 4)                                 # (a big shop has a square as wide as itself)
			if y > r.end.y + 2: g = sq if off <= half else (setts if off <= half + 3 else gi.meadow)      # the square, and the lane down each side of it
			elif y > r.end.y: g = setts if off <= half + 3 else gi.meadow              # the band of setts along the shop fronts
			elif y >= top - 6 and y < top - 3: g = setts                               # North Lane, behind the row
			_put(x, y, g, 13, 1)

# ------------------------------------------------------------------ the city's shops, inside
const HOUSE_SLOT := 48              # the first of the rooms kept for them, after the caves and ruins
const HOUSE_SIZE := {"arena": Vector2i(30, 16), "hall": Vector2i(34, 14)}      # 0.86.0: bigger rooms. 1.2.0: the Champions' Hall is the biggest. 1.18.0: the shops' are in their plans
const HOUSE_FLOOR := {"bakery": "tile", "apoth": "tile", "smith": "workfloor", "arena": "tile", "hall": "tile"}
## What stands in each, in tiles from the room's top-left corner: ["f", fixture, x, y], ["p", prop, x, y] (one tile), ["i", furniture, x, y] (its own size),
## or ["r", rug, x, y] (lies on the floor and can be walked over). The counter and its keeper are set for all of them; the middle of the room is kept clear from the door to the counter.
const HOUSE_DRESS := {
	# 1.18.0: a room of its own for each (their shapes, doors and counters: data/house_plans.json; the furniture in2_* and the floors: art_src/art280_rooms.py)
	"bakery": [["i", "in_cakes", 13, 4], ["i", "in_cakes", 16, 4], ["i", "in_cooling", 9, 0], ["i", "in2_dough", 12, 1], ["i", "in_sacks", 19, 0], ["i", "in_sacks", 20, 0], ["i", "in_sacks", 21, 1], ["i", "in_cooling", 20, 2],
		["i", "in_table_tea", 3, 4], ["i", "in_table_tea", 1, 7], ["i", "in_table_tea", 10, 8], ["i", "in_bench", 1, 1], ["i", "in_bench", 4, 1], ["i", "in2_wedding", 7, 1], ["i", "in2_breadcart", 14, 7], ["i", "in_basket", 13, 7], ["i", "in_basket", 17, 7], ["i", "in2_menu", 7, 9], ["i", "in_plant", 0, 1], ["i", "in_plant", 0, 10], ["i", "in_plant", 21, 8]],
	"apoth": [["i", "in_cauldron", 7, 5], ["i", "in2_pitcher", 3, 0], ["i", "in_herbrack", 5, 0], ["i", "in2_still", 7, 0], ["i", "in2_glowlog", 12, 0], ["i", "in_jars", 13, 0], ["i", "in_jars", 14, 0], ["i", "in_herbrack", 15, 0],
		["i", "in2_herbbed", 0, 3], ["i", "in2_herbbed", 0, 6], ["i", "in_jars", 19, 3], ["i", "in_jars", 19, 4], ["i", "in_alchemy", 14, 7], ["i", "in2_glowlog", 18, 7], ["i", "in_armchair", 10, 10], ["i", "in_plant", 11, 10], ["i", "in_armchair", 12, 10], ["i", "in2_glowlog", 2, 10], ["i", "in_plant", 17, 10]],
	"smith": [["i", "in2_bellows", 7, 0], ["i", "in_coal", 0, 1], ["i", "in_coal", 0, 2], ["i", "in_anvil", 4, 5], ["i", "in_quench", 7, 3], ["i", "in2_triphammer", 6, 8], ["i", "in_grind", 0, 5], ["i", "in2_ingots", 0, 8], ["p", "barrel", 9, 1],
		["i", "in_armor", 11, 0], ["i", "in_armor", 19, 0], ["i", "in_weapons", 11, 6], ["i", "in_armor", 19, 3], ["i", "in_armor", 19, 5], ["i", "in_weapons", 17, 8], ["i", "in2_swordstone", 11, 9], ["i", "in_chest", 19, 10], ["i", "in_dummy", 17, 5]],
	"outfit": [["i", "in2_booth", 0, 1], ["i", "in2_booth_b", 3, 1], ["i", "in2_threemirror", 9, 0], ["i", "in_bolts", 14, 0], ["i", "in2_loom", 16, 1], ["i", "in_bolts", 18, 3], ["i", "in_hats", 13, 1], ["i", "in_hats", 6, 1],
		["i", "in_sewing", 0, 5], ["i", "in_armchair", 2, 8], ["i", "in_plant", 1, 8], ["i", "in_armchair", 8, 7], ["i", "in_mannequin", 9, 9], ["i", "in_mannequin_b", 11, 9], ["i", "in_mannequin", 13, 9], ["i", "in2_shoes", 17, 7], ["i", "in_plant", 0, 10], ["i", "in_plant", 15, 10]],
	"exchange": [["i", "in2_vault", 3, 0], ["i", "in2_slabs", 15, 0], ["i", "in2_slabs", 17, 0], ["i", "in_packs", 0, 2], ["i", "in_packs", 20, 2], ["i", "in_cardcase", 6, 4], ["i", "in_cardcase", 13, 4], ["i", "in2_island", 4, 7], ["i", "in2_island", 14, 7],
		["i", "in_pedestal", 0, 5], ["i", "in_pedestal", 21, 5], ["i", "in2_album", 0, 7], ["i", "in2_album", 21, 7], ["i", "in2_globe", 7, 1], ["i", "in_rope", 9, 10], ["i", "in_rope", 12, 10], ["i", "in_armchair", 1, 10], ["i", "in_armchair", 20, 10], ["i", "in_plant", 0, 11], ["i", "in_plant", 21, 11]],
	"tavern": [["r", "rug_hide", 1, 2], ["i", "in_counter_tavern", 18, 3], ["i", "in_kegs", 20, 0], ["i", "in_kegs", 22, 0], ["i", "in2_piano", 5, 1], ["i", "in_armchair", 0, 3], ["i", "in_armchair", 3, 3], ["i", "in_stool", 13, 4], ["i", "in_stool", 15, 4], ["i", "in_stool", 18, 4], ["i", "in_stool", 21, 4],
		["i", "in_playtable", 1, 6], ["i", "in_playtable", 19, 6], ["i", "in_playtable", 7, 5], ["i", "in_playtable", 13, 7], ["i", "in_playtable", 5, 9], ["r", "in2_rug", 8, 9], ["i", "in2_dueltable", 9, 10], ["i", "in2_darts", 23, 6], ["i", "in_bench", 2, 12], ["p", "barrel", 23, 10], ["p", "barrel", 22, 10], ["i", "in_plant", 0, 12], ["i", "in_plant", 20, 12]],
	"guild": [["i", "in2_stairs", 6, 0], ["i", "in2_skull", 10, 0], ["i", "in_banner", 9, 0], ["i", "in_banner", 13, 0], ["i", "in2_board", 14, 1], ["i", "in_weapons", 17, 0], ["i", "in_armor", 20, 0], ["i", "in_armor", 21, 0], ["i", "in_chest", 0, 0], ["i", "in_chest", 5, 0],
		["i", "in2_longtable", 0, 7], ["i", "in_bench", 0, 9], ["i", "in_bench", 3, 9], ["i", "in_dummy", 15, 7], ["i", "in_dummy", 20, 9], ["i", "in2_target", 17, 5], ["i", "in2_target", 19, 5], ["i", "in_trophy", 12, 8], ["i", "in_plant", 0, 11], ["i", "in_plant", 21, 11]],
	# 1.2.0: the Champions' Hall: the desk under two bracket boards and the Ring's banners, the prizes on their podium, eight numbered tables
	# in two blocks either side of the aisle, the final's table roped off on a red rug, and benches for those who came to watch
	"arena": [["r", "rug_red", 19, 12], ["r", "rug_blue", 4, 12], ["i", "in_podium", 1, 0], ["i", "in_banner", 5, 0], ["i", "in_bracket", 7, 0], ["i", "in_banner", 12, 0], ["i", "in_banner_red", 17, 0],
		["i", "in_bracket", 19, 0], ["i", "in_banner_red", 24, 0], ["i", "in_cardcase", 26, 0],
		["i", "in_playtable", 2, 4], ["i", "in_playtable", 7, 4], ["i", "in_playtable", 2, 8], ["i", "in_playtable", 7, 8],
		["i", "in_playtable", 18, 4], ["i", "in_playtable", 23, 4], ["i", "in_playtable", 18, 8], ["i", "in_playtable", 23, 8],
		["i", "in_playtable", 20, 12], ["i", "in_rope", 19, 11], ["i", "in_rope", 23, 11], ["i", "in_rope", 18, 13], ["i", "in_rope", 24, 13], ["i", "in_trophy", 26, 12],
		["i", "in_bench", 2, 12], ["i", "in_bench", 5, 12], ["i", "in_bench", 8, 12], ["i", "in_bench", 2, 14], ["i", "in_bench", 5, 14], ["i", "in_bench", 8, 14],
		["i", "in_plant", 0, 15], ["i", "in_plant", 29, 15], ["i", "in_plant", 12, 15], ["i", "in_plant", 17, 15]],
	# 1.14.0: the Grand Card Hall: ropes before the ten best cards, and what each stage has added since: a fifth number is the stage it comes with
	"hall": [["r", "rug_red", 5, 6], ["r", "rug_red", 25, 6], ["i", "in_rope", 1, 1], ["i", "in_rope", 4, 1], ["i", "in_rope", 7, 1], ["i", "in_rope", 10, 1], ["i", "in_rope", 23, 1], ["i", "in_rope", 26, 1], ["i", "in_rope", 29, 1], ["i", "in_rope", 32, 1],
		["i", "in_plant", 0, 13], ["i", "in_plant", 33, 13], ["i", "in_plant", 13, 13], ["i", "in_plant", 20, 13], ["i", "in_bench", 6, 4], ["i", "in_bench", 26, 4],
		["i", "in_chest", 0, 4, 4], ["i", "in_chest", 0, 5, 4], ["i", "in_pedestal", 2, 4, 4], ["f", "card_press", 29, 4, 5], ["i", "in_table_tea", 26, 10, 5], ["i", "in_packs", 0, 8, 6], ["i", "in_packs", 0, 11, 6], ["i", "in_cardcase", 3, 11, 6],
		["i", "in_playtable", 8, 10, 7], ["i", "in_playtable", 23, 8, 7], ["i", "in_table_map", 29, 8, 8], ["i", "in_podium", 6, 7, 9], ["i", "in_trophy", 27, 7, 9], ["i", "in_banner", 14, 1, 10], ["i", "in_banner", 19, 1, 10], ["i", "in_cardcase", 30, 11, 11],
		["i", "in_banner_red", 13, 5, 12], ["i", "in_banner_red", 20, 5, 12], ["i", "in_trophy", 13, 9, 12], ["i", "in_trophy", 20, 9, 12]],
	"rival": [["f", "card_press", 0, 0], ["i", "in_packs", 6, 0], ["i", "in2_standee", 8, 0], ["i", "in2_standee", 12, 0], ["i", "in2_wheel", 14, 1], ["i", "in_packs", 18, 0], ["i", "in2_showtable", 11, 5], ["i", "in2_drape", 8, 3], ["i", "in2_drape", 18, 5],
		["i", "in_pedestal", 0, 6], ["i", "in_pedestal", 0, 8], ["i", "in_cardcase", 2, 6], ["i", "in2_slabs", 4, 9], ["i", "in_rope", 10, 9], ["i", "in_rope", 16, 9], ["i", "in_trophy", 19, 8]]}
## Who else is in, besides the keeper: [x, y in tiles from the room's corner, the frame they stand in, turned the other way, and what they do: "work" at something, "look" along a shelf, or "" sitting still].
const HOUSE_FOLK := {
	"bakery": [["l", "in_table_tea", 0, false, "seat"], ["r", "in_table_tea", 1, false, "seat"], ["l", "in_table_tea", 2, false, "seat"], [13.5, 2.9, 49, false, "work"], [15.5, 6.0, 34, false, "look"]],
	"apoth": [[8.0, 7.9, 49, false, "work"], [1.6, 9.0, 34, false, "look"], [15.6, 8.9, 34, false, "look"], [10.5, 10.9, 0, false, ""]],
	"smith": [[5.0, 6.9, 49, false, "work"], [18.4, 9.8, 34, false, "look"], [12.2, 7.9, 34, false, "look"], [1.0, 6.9, 49, false, "work"]],
	"outfit": [[10.5, 2.4, 34, false, ""], [12.0, 2.9, 49, false, "work"], [1.6, 6.9, 49, false, "work"], [18.0, 8.9, 34, false, "look"], [8.5, 7.9, 0, false, ""]],
	"exchange": [[5.4, 9.9, 34, false, "look"], [7.2, 9.9, 34, false, "look"], [16.4, 9.9, 34, false, "look"], [21.4, 8.8, 34, false, "look"], [14.6, 5.9, 34, false, "look"]],
	"tavern": [[13, 4, 34, false, "stool"], [18, 4, 34, false, "stool"], [21.0, 1.6, 49, false, "work"], [9.2, 2.7, 32, false, "play"], [6.4, 2.9, 49, false, "work"]],      # 0.88.0: those at the tables are the players you can sit down with (TAVERN_SEATS)
	"guild": [[2.0, 9.4, 0, false, ""], [15.5, 8.9, 49, false, "work"], [18.5, 9.6, 34, false, "look"], [15.6, 2.9, 34, false, "look"], [4.4, 6.4, 17, false, ""]],
	"hall": [[3.5, 2.9, 34, false, "look"], [27.5, 2.9, 34, true, "look"], [9.5, 2.9, 34, false, "look"], [30.5, 6.0, 49, false, "work", 5], ["l", "in_playtable", 0, false, "seat", 7], ["r", "in_playtable", 0, false, "seat", 7], ["l", "in_playtable", 1, false, "seat", 7], ["r", "in_playtable", 1, false, "seat", 7], [22.5, 2.9, 34, true, "look", 9], [15.0, 11.0, 34, false, "look", 12]],
	"rival": [["l", "in2_showtable", 0, false, "seat"], ["r", "in2_showtable", 0, false, "seat"], [11.6, 10.0, 34, false, "look"], [13.4, 10.2, 34, false, "look"], [15.0, 10.0, 34, false, "look"], [3.6, 7.9, 34, false, "look"]],
	# 1.2.0: two players at each of six tables, facing each other; a judge walking the aisle; people on the benches and at the bracket
	"arena": [["l", "in_playtable", 0, false, "seat"], ["r", "in_playtable", 0, false, "seat"], ["l", "in_playtable", 1, false, "seat"], ["r", "in_playtable", 1, false, "seat"], ["l", "in_playtable", 2, false, "seat"], ["r", "in_playtable", 2, false, "seat"],
		["l", "in_playtable", 3, false, "seat"], ["r", "in_playtable", 3, false, "seat"], ["l", "in_playtable", 4, false, "seat"], ["r", "in_playtable", 4, false, "seat"], ["l", "in_playtable", 5, false, "seat"], ["r", "in_playtable", 5, false, "seat"],
		[13.0, 6.6, 34, false, "look"], [8.5, 2.0, 34, false, "look"], [21.5, 2.0, 34, true, "look"], [3.0, 12.8, 0, false, ""], [6.0, 12.8, 0, false, ""], [9.0, 14.8, 0, false, ""], [3.0, 14.8, 0, false, ""], [26.5, 14.0, 34, true, "look"]]}
## 0.88.0: the Gilded Hand's five tables, one player at each: [which of its two stools they sit on, the table's top-left tile], in tiles from the room's corner. The other stool is yours.
const TAVERN_SEATS := [["l", 1, 6], ["r", 19, 6], ["l", 7, 5], ["r", 13, 7], ["l", 5, 9]]
## Where the fire is in each room, for its glow: in tiles from the room's corner (a back wall's hearth sits just above the first row).
const HOUSE_GLOW := {"bakery": [[10.0, -0.6]], "smith": [[10.0, -0.4]], "tavern": [[2.0, -0.3]], "apoth": [[4.0, 6.0]]}      # 0.92.0: no longer read: each fire and lamp is lit where it is drawn (ShopRoom, props.json "light")

const LOT_SLOT := 56                # one room serves every property: it is laid out afresh for whichever you walk into
func is_lot(id: String) -> bool: return id.begins_with("lot_")
func lot_of(id: String) -> String: return id.substr(4)
func house_slot(id: String) -> int: return LOT_SLOT if is_lot(id) else (LOT_SLOT + 1 if id == "arena" else (LOT_SLOT + 3 if id == "hall" else HOUSE_SLOT + houses().find(id)))      # (the ninth room would land on the properties' slot)
func house_name(id: String) -> String:
	if id == "hall": return String(DB.HALL_HOST.name)
	if not is_lot(id): return String(DB.SHOPS[id].name)
	var st: Dictionary = G.lot(lot_of(id)); var kind := String(st.get("kind", ""))
	return String(G.lot_def(lot_of(id)).name) if kind == "" else String(DB.WORKS[kind].name)
const LOT_MACHINE := {"paper": "paper_mill", "ink": "ink_vat", "print": "alchemist", "pack": "pack_sealer", "gather": "lumber_camp"}      # 0.86.0: a Gathering Company had none, and walking into one failed      # what each kind of works is full of
const LOT_EXTRA := {"paper": "storehouse", "ink": "alchemist", "print": "storehouse", "pack": "goods_rack", "gather": "storehouse"}      # and the one other thing it keeps
func lot_machines(id: String) -> int:
	## One machine at levels 1 and 2, two at 3 and 4, three at level 5.
	var lvl := int(G.lot(lot_of(id)).get("lvl", 1)); return 1 if lvl <= 2 else (2 if lvl <= 4 else 3)
func lot_bits(id: String) -> Array:
	## What stands in a property: its machines along the back wall (as many, and as good, as its level), the foreman's desk, what the trade needs, and crates by the door.
	var r := house_rect(id); var st: Dictionary = G.lot(lot_of(id)); var kind := String(st.get("kind", "")); var lvl := clampi(int(st.get("lvl", 1)), 1, 5); var out := []
	var add := func(fid: String, fix: bool, x: int, y: int, l: int, role: String) -> void:
		if fix and not DB.fatlas.has(DB.look(fid, l) + "_0"): return
		if not fix and not DB.props.has(fid): return
		var d: Dictionary = DB.fix(fid, 0, l) if fix else {"tw": int(DB.props[fid].get("tw", 1)), "th": int(DB.props[fid].get("th", 1))}
		out.append({"id": fid, "fix": fix, "t": r.position + Vector2i(x, y), "tw": int(d.tw), "th": int(d.th), "lvl": l, "role": role, "rug": fid.begins_with("rug_")})
	for it in [["in_plant", 0, 9], ["in_plant", 17, 9], ["in_chest", 16, 0]]: add.call(String(it[0]), false, int(it[1]), int(it[2]), 1, "")      # 0.86.0: a little more in every property
	if kind == "":                                                      # bought, and nothing made of it yet: what the last owner left behind
		for it in [["crate", 2, 1], ["crate", 3, 1], ["barrel", 12, 1], ["crate", 12, 5], ["in_bench", 14, 8], ["in_sacks", 5, 1]]: add.call(String(it[0]), false, int(it[1]), int(it[2]), 1, "")
		return out
	var trade: Array = {"paper": [["in_bales", 14, 7]], "ink": [["in_vats", 14, 7]], "print": [["in_jars", 14, 7], ["in_jars", 15, 7]], "pack": [["in_packs", 14, 7]], "gather": [["in_sacks", 14, 7], ["in_coal", 15, 7]]}.get(kind, [])
	for it in trade: add.call(String(it[0]), false, int(it[1]), int(it[2]), 1, "")
	add.call("rug_hide", false, 8, 6, 1, "")
	var xs := [1, 5, 11]
	for i in lot_machines(id): add.call(String(LOT_MACHINE[kind]), true, int(xs[i]), 0, lvl, "machine")
	add.call("mail_desk", true, 12, 4, 1, "desk"); add.call(String(LOT_EXTRA[kind]), true, 3, 4, 1, "")
	for i in mini(lvl + 1, 4): add.call("crate", false, [1, 2, 1, 2][i], [6, 6, 5, 5][i], 1, "")
	return out

func houses() -> Array:
	## The shops on the square that you walk into, in the order of their rooms. (A stall trades in the open.)
	return DB.SHOP_ORDER.filter(func(id): return not String(CityPlan.SITES[id][0]).begins_with("npc_stall"))
func in_house() -> String: return String(zone.get("house", "")) if not zone.is_empty() and String(zone.get("kind", "")) == "house" else ""
static var _plans := {}
static func house_plan(id: String) -> Dictionary:
	## 1.18.0: a shop's own shape (data/house_plans.json): its size, where its door is (the right one of the two tiles it takes), where the counter stands, where
	## its sign hangs, and the corners its walls cut off: [x, y, w, h] in tiles.
	if _plans.is_empty(): _plans = DB._json("res://data/house_plans.json")
	return _plans.get(id, {})
func house_door(id: String) -> int: return house_rect(id).position.x + (int(house_plan(id).door) if not house_plan(id).is_empty() else house_rect(id).size.x / 2)
func house_rect(id: String) -> Rect2i:
	var slot := house_slot(id); var S := DB.BLOCK; var pl := house_plan(id); var sz: Vector2i = Vector2i(int(pl.size[0]), int(pl.size[1])) if not pl.is_empty() else HOUSE_SIZE.get(id, Vector2i(18, 10) if is_lot(id) else Vector2i(20, 10))
	return Rect2i((slot % (N / S)) * S + S / 2 - sz.x / 2, OH + (slot / (N / S)) * S + 60, sz.x, sz.y)
func house_bits(id: String) -> Array:
	## Everything that stands in one of these rooms, as {"id", "fix": is it a fixture, "t": top-left tile, "tw", "th"}: the counter first.
	if is_lot(id): return lot_bits(id)
	var r := house_rect(id); var out := [{"id": "town_hall", "fix": true, "t": r.position + Vector2i(r.size.x / 2 - 2, 2), "tw": 4, "th": 1}]
	if id == "hall": var gw := int(DB.props["in_counter_guild"].get("tw", 4)); out = [{"id": "in_counter_guild", "fix": false, "t": r.position + Vector2i(r.size.x / 2 - gw / 2, 2), "tw": gw, "th": 1, "big": true}]
	if DB.props.has("in_counter_" + id):                                # 0.86.0: each trade its own counter: a glass case of pastries, a bar with its taps, the guild's ledger
		var cw := int(DB.props["in_counter_" + id].get("tw", 4)); out = [{"id": "in_counter_" + id, "fix": false, "t": r.position + Vector2i(r.size.x / 2 - cw / 2, 2), "tw": cw, "th": 1, "big": true}]
	if not house_plan(id).is_empty(): out[0].t = r.position + Vector2i(int(house_plan(id).counter[0]), int(house_plan(id).counter[1]))
	for it in HOUSE_DRESS.get(id, []):
		var fix: bool = String(it[0]) == "f"; var kind := String(it[0])
		if it.size() > 4 and GrandHall.stage() < int(it[4]): continue
		if fix and not DB.fatlas.has(String(it[1]) + "_0"): continue
		if not fix and not DB.props.has(String(it[1])): continue
		var d: Dictionary = DB.fix(String(it[1]), 0, 1) if fix else ({"tw": int(DB.props[String(it[1])].get("tw", 1)), "th": int(DB.props[String(it[1])].get("th", 1))} if kind in ["i", "r"] else {"tw": 1, "th": 1}); var t := r.position + Vector2i(int(it[2]), int(it[3]))
		if t.x + int(d.tw) > r.end.x or t.y + int(d.th) > r.end.y: continue
		out.append({"id": String(it[1]), "fix": fix, "t": t, "tw": int(d.tw), "th": int(d.th), "rug": kind == "r", "big": kind == "i"})
	return out
func _gen_house(id: String) -> Dictionary:
	## One room: a floor, a counter with its keeper behind it, the stock of the trade along the walls, and the door back to the street.
	var slot := house_slot(id); var S := DB.BLOCK; var bx := (slot % (N / S)) * S; var by := OH + (slot / (N / S)) * S; var r := house_rect(id)
	for cy in range(by / 16, (by + S) / 16):
		for cxx in range(bx / 16, (bx + S) / 16): cgen[cy * CW + cxx] = 1
	for y in range(by, by + S):
		for x in range(bx, bx + S): _put(x, y, gi.wall_dark, 13, 1)
	var fl: int = gi[String(HOUSE_FLOOR.get(id, "workfloor" if is_lot(id) else "planks"))]; var dx := house_door(id); var pl := house_plan(id)
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x): _put(x, y, fl, 13, 0)
	for q in pl.get("cut", []):                                         # the corners its walls cut off
		for y in range(r.position.y + int(q[1]), r.position.y + int(q[1]) + int(q[3])):
			for x in range(r.position.x + int(q[0]), r.position.x + int(q[0]) + int(q[2])): _put(x, y, gi.wall_dark, 13, 1)
	for y in range(r.end.y if not pl.is_empty() else r.position.y + (r.size.y - 2 if is_lot(id) else 3), r.end.y + 1):      # a runner from the door to the counter; in a works, just a mat at the door
		for x in [dx - 1, dx]: _put(x, y, gi.rug, 13, 0)
	for b in house_bits(id):
		if b.get("rug", false): continue                                # a rug is walked over
		for y in range(b.t.y, b.t.y + int(b.th)):
			for x in range(b.t.x, b.t.x + int(b.tw)): solid[y * N + x] = solid[y * N + x] | 4
	return {"slot": slot, "kind": "house", "house": id, "biome": G.state.start_biome, "poi": -1, "rect": r.grow(16), "level": 0, "vault": false, "entry": Vector2i(dx, r.end.y - 2),
		"pois": [{"id": "house:exit", "kind": "stairs", "tx": dx, "ty": r.end.y}]}

func enter_house(id: String, door: Vector2) -> void:
	## Through the door of one of the city's shops.
	if is_lot(id):
		if not G.lot_owned(lot_of(id)): return
	elif id != "hall" and not houses().has(id): return
	var slot := house_slot(id)
	if not blocks.has(slot) or is_lot(id) or id == "hall": blocks[slot] = _gen_house(id)      # a property is laid out each time: it may have been set up, upgraded or changed since
	return_pos = _free_near(door + Vector2(0, 12)); _clear_live(); zone = blocks[slot]
	player.position = Vector2(zone.entry.x * T, zone.entry.y * T + 8); player.vel = Vector2.ZERO
	_limits(); _update_chunks(true); _house_dress(id); town.room.queue_redraw(); Sfx.play("ui_open", 0.5); G.changed.emit()

func lot_report(id: String) -> String:
	## What the foreman says about the place.
	var st: Dictionary = G.lot(lot_of(id)); var kind := String(st.get("kind", "")); var lvl := clampi(int(st.get("lvl", 1)), 1, 5)
	if kind == "": return "Nothing is set up here yet."
	if not st.get("on", true): return "We're paused. Switch us on and we'll start tomorrow."
	var w: Dictionary = DB.WORKS[kind]; var per := int(w.per[lvl - 1])
	match kind:
		"paper": return "We send %d paper to your door every morning." % per
		"ink": return "We send %d of each ink to your door every morning." % per
		"print":
			return ("We can make up to %d essence per day." % per) if not G.state.relics.is_empty() else "Beat the lord of a layer and we'll gather essence there."
		"pack": return "We seal up to %d packs per day. Each one uses 5 of your spare Commons and a spare Rare." % per
		"gather": return "Our crew brings in %d loads per day from %s." % [per, String(DB.REGION[G.gather_region(lot_of(id))]).replace("The ", "the ")]
	return ""
func _lot_dress(id: String) -> void:
	## A property, inside: its machines with someone at each, the foreman at the desk, crates waiting to go.
	var nodes := []; var r := house_rect(id); var lid := lot_of(id); var st: Dictionary = G.lot(lid); var kind := String(st.get("kind", "")); var on: bool = st.get("on", true); var n_work := 0; var desk := Vector2.ZERO
	for b in house_bits(id):
		var s := Sprite2D.new(); s.centered = false
		if b.fix:
			var d: Dictionary = DB.fix(String(b.id), 0, int(b.lvl)); s.texture = DB.fixture_tex(String(b.id), 0, int(b.lvl)); s.offset = Vector2(-int(d.w) / 2, -int(d.h) + 2); s.position = Vector2((b.t.x + int(d.tw) / 2.0) * T, (b.t.y + int(d.th)) * T)
		elif b.get("rug", false): s.texture = DB.prop_tex(String(b.id)); s.position = Vector2(b.t.x * T, b.t.y * T)
		else:
			var m: Dictionary = DB.props[String(b.id)]; s.texture = DB.prop_tex(String(b.id)); s.offset = Vector2(-int(m.w) / 2, -int(m.h) + 2); s.position = Vector2((b.t.x + int(b.tw) / 2.0) * T, (b.t.y + int(b.th)) * T)
		ents.add_child(s); nodes.append(s)
		if String(b.role) == "machine":                                  # someone works each machine, back to the room; they stop when the place is paused
			var g := Sprite2D.new(); g.texture = DB.t("actors/villager_" + DB.VILLAGERS[(hash(lid) + n_work * 5) % DB.VILLAGERS.size()]); g.hframes = 17; g.vframes = Looks.ROWS; g.offset = Vector2(0, -17); g.frame = 34
			g.position = s.position + Vector2(-6 + n_work * 5, 13); Looks.vary(g, g.texture.resource_path, fmod(0.13 + n_work * 0.29, 1.0)); g.set_meta("net_mirror", true); g.set_meta("worker", true); ents.add_child(g); nodes.append(g); n_work += 1
			if on: var tw := g.create_tween().set_loops(); tw.tween_callback(func(): g.frame = 49 if g.frame != 49 else 50).set_delay(0.34 + n_work * 0.05)
		if String(b.role) == "desk": desk = s.position
	var mid := Vector2((r.position.x + r.size.x / 2.0) * T, (r.position.y + 4.5) * T)
	if desk != Vector2.ZERO:                                           # the foreman, in front of the desk
		var k := Sprite2D.new(); k.texture = DB.t("actors/merchant"); k.hframes = 17; k.vframes = Looks.ROWS; k.offset = Vector2(0, -17); k.frame = 17; k.position = desk + Vector2(-8, 13); Looks.vary(k, "merchant", fmod(float(hash(lid) % 100) / 100.0, 1.0)); k.set_meta("net_mirror", true); k.set_meta("keeper", true)
		ents.add_child(k); nodes.append(k)                              # 0.92.0: the room is lit by its own lamps (ShopRoom), not a light over the foreman
		town.things.append({"pos": k.position + Vector2(0, 6), "r": 28.0, "text": "Talk to the foreman", "cb": town.open_lot.bind(lid), "poi": "house"})
		G.toast.emit("Foreman: %s" % lot_report(id), "house")
	else:
		town.things.append({"pos": mid, "r": 34.0, "text": "Set this building up", "cb": town.open_lot.bind(lid), "poi": "house"})
		G.toast.emit("%s is empty. Set it up as a workshop here." % String(G.lot_def(lid).name), "house")
	live["house"] = nodes

func _house_dress(id: String) -> void:
	## What is in the room: set down each time you come in, and taken up when you leave.
	if is_lot(id): _lot_dress(id); return
	var nodes := []; var sh: Dictionary = DB.HALL_HOST if id == "hall" else DB.SHOPS[id]; var r := house_rect(id)
	for b in house_bits(id):
		var s := Sprite2D.new(); s.centered = false
		if b.fix:
			var d: Dictionary = DB.fix(String(b.id), 0, 1); s.texture = DB.fixture_tex(String(b.id), 0, 1); s.offset = Vector2(-int(d.w) / 2, -int(d.h) + 2); s.position = Vector2((b.t.x + int(d.tw) / 2.0) * T, (b.t.y + int(d.th)) * T)
		elif b.get("rug", false):                                       # flat on the floor: everything standing on it is drawn over it
			s.texture = DB.prop_tex(String(b.id)); s.position = Vector2(b.t.x * T, b.t.y * T)
		else:
			var m: Dictionary = DB.props[String(b.id)]; s.texture = DB.prop_tex(String(b.id)); s.offset = Vector2(-int(m.w) / 2, -int(m.h) + 2); s.position = Vector2((b.t.x + int(b.tw) / 2.0) * T, (b.t.y + int(b.th)) * T)
			s.set_meta("prop", String(b.id))
		ents.add_child(s); nodes.append(s)
	var n_f := 0
	for f in HOUSE_FOLK.get(id, []):                                    # 0.86.0: customers at the shelves and the tables, and someone at work
		if f.size() > 5 and GrandHall.stage() < int(f[5]): continue
		if String(f[4]) in ["seat", "stool"]:                           # 1.10.1: sitting, properly: on a stool of one of the room's tables, or up at the bar
			var sp := Sprite2D.new(); var path := "actors/villager_" + String(DB.VILLAGERS[(hash(id) + n_f * 7) % DB.VILLAGERS.size()])
			if String(f[4]) == "seat":
				var tb: Array = nodes.filter(func(q): return q is Sprite2D and String(q.get_meta("prop", "")) == String(f[1]))
				if int(f[2]) >= tb.size(): sp.free(); n_f += 1; continue
				seat_at(sp, path, tb[int(f[2])], String(f[0]))
			else: perch(sp, path, Vector2((r.position.x + int(f[0]) + 0.5) * T, (r.position.y + int(f[1]) + 1) * T))
			Looks.vary(sp, path, fmod(0.07 + n_f * 0.23, 1.0)); sp.set_meta("net_mirror", true); sp.set_meta("folk", true); ents.add_child(sp); nodes.append(sp); n_f += 1; continue
		var g := Sprite2D.new(); g.texture = DB.t("actors/villager_" + DB.VILLAGERS[(hash(id) + n_f * 7) % DB.VILLAGERS.size()]); g.hframes = 17; g.vframes = Looks.ROWS; g.offset = Vector2(0, -17); g.frame = int(f[2]); g.flip_h = bool(f[3])
		Looks.vary(g, g.texture.resource_path, fmod(0.07 + n_f * 0.23, 1.0)); g.position = Vector2((r.position.x + float(f[0])) * T, (r.position.y + float(f[1])) * T); g.set_meta("net_mirror", true); g.set_meta("folk", true)
		ents.add_child(g); nodes.append(g); n_f += 1
		if String(f[4]) == "work": var tw := g.create_tween().set_loops(); tw.tween_callback(func(): g.frame = 49 if g.frame != 49 else 50).set_delay(0.36 + n_f * 0.04)
		elif String(f[4]) == "play": var tp := g.create_tween().set_loops(); tp.tween_callback(func(): g.frame = 32 if g.frame != 32 else 33).set_delay(0.3)      # 1.18.0: the fiddler on the Gilded Hand's stage
		elif String(f[4]) == "look":                                     # browsing: a step along the shelf and back, now and then
			var tl := g.create_tween().set_loops(); var x0 := g.position.x
			tl.tween_interval(2.0 + n_f * 0.7); tl.tween_property(g, "position:x", x0 + 6.0, 0.6); tl.tween_interval(2.4); tl.tween_property(g, "position:x", x0, 0.6)
	if id == "hall": var hc := HallCards.new(); town.things.append_array(hc.hang(self, r)); add_child(hc); nodes.append(hc); town.things.append_array(Trophy.show_in(self, r, nodes))
	if id == "tavern": nodes.append_array(_tavern_tables(nodes.filter(func(q): return q is Sprite2D and String(q.get_meta("prop", "")) == "in_playtable"))); _duel_table(nodes)
	for s2 in nodes.duplicate():                                         # 0.92.0: what glows in the room lights it (a counter's lamp, the cauldron's brew); the fires and lamps on the back wall are ShopRoom's
		if s2 is Sprite2D and s2.has_meta("prop"):
			var pm: Dictionary = DB.props.get(String(s2.get_meta("prop")), {})
			if Lighting.KINDS.has(String(pm.get("light", ""))): nodes.append(Lighting.spot(light_root, String(pm.light), s2.position + s2.offset + Vector2(float(pm.get("lx", int(pm.w) / 2)), float(pm.get("ly", int(pm.h) / 2)))))
	var ct: Dictionary = house_bits(id)[0]; var mid := float(ct.t.x) + int(ct.tw) / 2.0
	var kp := Vector2(mid * T, (float(ct.t.y) - 0.4) * T)               # the keeper, behind the counter
	var k := Sprite2D.new(); k.texture = DB.t(String(sh.actor)); k.hframes = 17; k.vframes = Looks.ROWS; k.offset = Vector2(0, -17); k.frame = 17; k.position = kp; k.set_meta("net_mirror", true); k.set_meta("keeper", true)
	if float(sh.hue) > 0.0: Looks.vary(k, String(sh.actor), float(sh.hue))      # 0.92.0: in palette colours of its own, not a tint
	ents.add_child(k); nodes.append(k)
	var cp := Vector2(mid * T, (float(ct.t.y) + 1.4) * T)
	town.things.append({"pos": cp, "r": 30.0, "text": "%s: %s" % [String(sh.keeper), String(sh.what).to_lower()], "cb": hud.open_shop.bind(id), "poi": "house"})
	live["house"] = nodes
	Speech.say(k, String(sh.keeper), String(sh.hello))

## Where the hips of someone on a table's left and right stool go, in pixels of the table's picture (art92_cityin_props.py).
const STOOLS := {"in_playtable": [Vector2(5.0, 22.0), Vector2(45.0, 22.0)], "in2_dueltable": [Vector2(5.0, 27.0), Vector2(61.0, 27.0)], "in_table_tea": [Vector2(4.0, 17.0), Vector2(30.0, 17.0)], "in2_showtable": [Vector2(4.0, 16.0), Vector2(62.0, 16.0)]}
func seat_at(s: Sprite2D, path: String, table: Sprite2D, side: String) -> void:
	## Sits someone side on at a table, facing across it: hips on the stool, lap at the table's edge, drawn over it.
	var st := Town.seated_tex(path); var hip: Vector2 = st[1]; var left := side == "r"; var o: Vector2 = STOOLS[String(table.get_meta("prop"))][1 if left else 0]; var at := table.position + table.offset + o
	s.texture = st[0]; s.centered = false; s.flip_h = left; s.position = Vector2(roundf(at.x), table.position.y + 1.0); s.offset = Vector2(-(31.0 - hip.x) if left else -hip.x, roundf(at.y) - s.position.y - hip.y); s.set_meta("seat", side)
func perch(s: Sprite2D, path: String, foot: Vector2) -> void:
	## Someone up on a bar stool, their back to the room: all of them above the hips, set on its cushion. foot: the middle of the stool's tile, at its near edge.
	var cut: Image = Looks.cut(path, Looks.other(2, Looks.SIT)).get_image().get_region(Rect2i(0, 0, 32, int(Looks.d().hip[1]) + 2))
	s.texture = ImageTexture.create_from_image(cut); s.centered = false; s.position = foot + Vector2(0, 1); s.offset = Vector2(-16, -20 - cut.get_height()); s.set_meta("seat", "stool")

func _tavern_tables(tables: Array) -> Array:
	## 0.88.0: today's players at the Gilded Hand, one at each table, with how hard they are written small over their heads. Walk up to a
	## table to see their buy-in and sit down. 1.10.1: they sit on one of its stools, side on, with the cards between you.
	var nodes := []; var r := house_rect("tavern"); var players: Array = G.tavern_tables()
	for i in mini(players.size(), TAVERN_SEATS.size()):
		var pl: Dictionary = players[i]; var st: Array = TAVERN_SEATS[i]; var tier: Array = DB.TAVERN_TIERS[int(pl.tier)]; var g := Sprite2D.new()
		var tb: Array = tables.filter(func(q): return tile_of(q.position - Vector2(0, 4)) == Vector2i(r.position.x + int(st[1]) + 1, r.position.y + int(st[2]) + 1))
		if tb.is_empty(): g.free(); continue
		seat_at(g, String(pl.actor), tb[0], String(st[0])); Looks.vary(g, String(pl.actor), float(pl.hue))
		g.set_meta("net_mirror", true); g.set_meta("folk", true); g.set_meta("table_player", String(pl.name)); ents.add_child(g); nodes.append(g)
		var tag := Label.new(); tag.theme = DB.theme; tag.text = String(tier[0]); tag.add_theme_font_override("font", DB.fonts["Jersey10-Regular"]); tag.add_theme_font_size_override("font_size", 16)
		tag.add_theme_color_override("font_color", tier[2]); tag.add_theme_color_override("font_outline_color", Color("1a1220")); tag.add_theme_constant_override("outline_size", 4)
		tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; tag.size = Vector2(60, 14); tag.position = Vector2(-30, g.offset.y - 13.0); tag.z_index = 40; tag.name = "tier"; g.add_child(tag)
		var at := Vector2((r.position.x + int(st[1]) + 1.5) * T, (r.position.y + int(st[2]) + 1.0) * T)
		town.things.append({"pos": at, "r": 34.0, "text": "Play %s  (%s, %s gold buy-in)" % [String(pl.name), String(tier[0]), Coin.s(int(pl.stake))], "cb": func(): hud.open(TableWindow.new(hud, pl)), "poi": "house", "table": String(pl.name)})
	return nodes

func _duel_table(nodes: Array) -> void:
	## 1.24.0: the back table: whoever plays for the next travel tool, sitting on its left and facing the door, and the tool on the cushion. Once they are beaten they stay until you
	## leave the room, and the next one is there when you come back. With all eleven beaten the table is anybody's.
	var tb: Array = nodes.filter(func(q): return q is Sprite2D and String(q.get_meta("prop", "")) == "in2_dueltable"); var z := ToolDuel.now()
	if tb.is_empty() or z == "": return
	var table: Sprite2D = tb[0]; var g := Sprite2D.new(); seat_at(g, ToolDuel.actor(z), table, "l"); g.set_meta("net_mirror", true); g.set_meta("folk", true); g.set_meta("duel", z); ents.add_child(g); nodes.append(g)
	var ic := Sprite2D.new(); ic.texture = Travel.icon(z, 24); ic.centered = false; ic.name = "prize"; ic.position = table.offset + Vector2(21, -6); table.add_child(ic)
	var tag := Label.new(); tag.theme = DB.theme; tag.text = ToolDuel.who(z); tag.add_theme_font_override("font", DB.fonts["Jersey10-Regular"]); tag.add_theme_font_size_override("font_size", 16); tag.add_theme_color_override("font_color", Color("ffd24a"))
	tag.add_theme_color_override("font_outline_color", Color("1a1220")); tag.add_theme_constant_override("outline_size", 4); tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; tag.size = Vector2(100, 14); tag.position = Vector2(-50, g.offset.y - 13.0); tag.z_index = 40; tag.name = "tier"; g.add_child(tag)
	town.things.append({"pos": table.position + table.offset + Vector2(33, 34), "r": 52.0, "text": "Play %s for the %s" % [ToolDuel.who(z), Travel.name_of(z)], "cb": func(): _duel(z), "poi": "house", "duel": z})
	if not G.changed.is_connected(duel_over): G.changed.connect(duel_over)
func duel_over() -> void:
	## The tool has been won (by whoever plays here): the cushion is empty, and there is only somebody to talk to.
	for g in live.get("house", []):
		if not is_instance_valid(g) or not g.has_meta("duel") or not Travel.mine(String(g.get_meta("duel"))): continue
		for h in live["house"]: if is_instance_valid(h) and h is Node and h.has_node("prize"): h.get_node("prize").visible = false
		for th in town.things: if String(th.get("duel", "")) == String(g.get_meta("duel")): th["text"] = "Talk to %s" % ToolDuel.who(String(g.get_meta("duel")))
func _duel(z: String) -> void:
	if Travel.mine(z): Speech.say(live["house"].filter(func(n): return is_instance_valid(n) and n is Sprite2D and String(n.get_meta("duel", "")) == z)[0], ToolDuel.who(z), String(ToolDuel.foe(z).won)); return      # beaten a moment ago
	hud.open(DuelWindow.new(hud, z))

# ------------------------------------------------------------------ the night
var sleeping := false
func bed_stair() -> Vector2i: return _shop_mid() + Vector2i(-8, -WALL_ROWS)      # top-left tile of the two-wide stair marked Upstairs, in the front room's back wall: up to the bedrooms
func stock_hatch() -> Vector2i: return staff_door() + Vector2i(3, 0)      # top-left tile of the two-wide hatch marked Stock, in the front room's back wall beside the staff door
func cellar_stair() -> Vector2i: return _shop_mid() + Vector2i(-4, -WALL_ROWS)      # top-left tile of the two-wide stair marked Basement, beside the one marked Upstairs: down to the dig (Dig)
func cellar_spot() -> Vector2: var cs := cellar_stair(); return Vector2((cs.x + 1) * T, (cs.y + WALL_ROWS) * T + 10.0)
func card_bin() -> Vector2i: var bkr := back_rect(); return Vector2i(bkr.end.x - 3, bkr.position.y)      # 0.61.1: top-left tile of the two-wide Finished Cards bin, against the back room's far wall
func bin_spot() -> Vector2: var cb := card_bin(); return Vector2((cb.x + 1) * T, cb.y * T + 10.0)      # where you stand to look through it
func stock_spot() -> Vector2: var sh := stock_hatch(); return Vector2((sh.x + 1) * T, (sh.y + WALL_ROWS) * T + 10.0)      # where you stand to put things away
func put_away() -> void:
	## Everything you carry goes through the hatch and into stock: said in words, and shown over the hatch.
	var res := G.put_away(); var n: int = int(res.essence)
	for k in res.items: n += int(res.items[k])
	if n > 0: Sfx.play("place", 0.6); number(stock_spot() + Vector2(0, -34), "+%d in stock" % n, Color("c8f0a0"))
	else: Sfx.play("error", 0.7)
	G.toast.emit(G.put_away_words(res), "house")
	if n == 0 and G.bag_loose() > 0: hud.open(ShelfWindow.new(hud))   # nothing would go in: the stock is full. Open it, so something can be taken out or sold to make room
func bed_spot() -> Vector2: var bs := bed_stair(); return Vector2((bs.x + 1) * T, (bs.y + WALL_ROWS) * T + 10.0)      # where you stand to go up (the stairs marked Upstairs: they were your room's own until 0.74.0)
func go_to_bed(late := false) -> void:
	## Sleep until 6 in the morning: from your bed upstairs, or because it is 2 am and you never went.
	if sleeping or player == null: return
	if Net.on and late:                                               # playing together nobody is carried off to bed: at 2 am the night simply ends for everyone
		G.sleep(false); G.toast.emit("%s. A new day." % G.clock_text(DB.DAY_START), "house"); return
	sleeping = true; hud.close_window(false)
	var sl = Sleep.new(); sl.hud = hud; sl.late = late; hud.root.add_child(sl)
func wait_to_open() -> void:
	## 1.26.0: from the sign on the door: the time until the shop opens goes by at once.
	if sleeping or player == null or Net.client() or not G.before_open() or G.shut_today(): return
	sleeping = true; hud.close_window(false); var ws := WaitScreen.new(); ws.hud = hud; hud.root.add_child(ws)
	if Net.on: Net.air_on(Net.SHOP); Net.show("toast", Vector2.INF, ["%s waited for the shop to open. It's %s." % [Net.my_name, G.clock_text(DB.SHOP_OPEN)], "house"]); Net.air_off()
func skip_weekend() -> void:
	## 2.1.0: straight to Monday morning, from the Today page or the window at the start of the day.
	if sleeping or player == null or Net.client() or not G.weekend(): return
	sleeping = true; hud.close_window(false); var sl = Sleep.new(); sl.hud = hud; sl.through = true; hud.root.add_child(sl)
func bed(late := false, through := false) -> Dictionary:
	## The night itself: wherever you were, you wake at home, rested, at 6. Out on an island at 2 am, the night blimp brings you back, and charges for it.
	if not zone.is_empty() and not in_shop(): leave()
	var off_home: bool = not in_shop() and isle_at(player.position) != "city"
	if off_home: arrive("home")
	var res := G.sleep_through() if through else G.sleep(late and off_home); res["home"] = off_home
	if Net.on: Net.air_on(Net.SHOP); Net.show("toast", Vector2.INF, [("%s skipped the weekend. It's Monday morning." if through else "%s slept through the night. It's morning for everyone.") % Net.my_name, "house"]); Net.air_off()
	if not in_shop(): enter_shop()
	player.position = _free_near(up_bed_spot(0)); player.vel = Vector2.ZERO; player.hp = G.max_hp(); player.mana = G.max_mana(); player.auto_aim = player.auto_aim; _limits(); bake_view()      # 0.74.0: you wake by your own bed, upstairs (0.92.0 round 3: bake_view)
	store_player(); G.save_game(); return res

func enter_shop(at_door := true, at := Vector2.INF) -> void:
	## at: where you find yourself, if not at the door. (1.21.0: it is set before the view is. Knocked out in a cave, the hero was put by the counter after it: the
	## caves that lie on the rows of the room upstairs, or below them, had the view go up there, and it stayed there.)
	if not blocks.has(SHOP_SLOT): blocks[SHOP_SLOT] = _gen_shop()
	return_pos = shop_door() + Vector2(0, 10)
	_clear_live(); zone = blocks[SHOP_SLOT]
	if at_door: player.position = Vector2(zone.entry.x * T, zone.entry.y * T + 8); player.vel = Vector2.ZERO
	if at != Vector2.INF: player.position = at; player.vel = Vector2.ZERO
	_limits(); bake_view(); Sfx.play("ui_open", 0.5); G.changed.emit()      # 0.92.0 round 3: the shop's floor is laid before the first frame inside

func rebuild_shop() -> void:
	## The shop has grown: lay the bigger floor.
	var inside := in_shop()
	if live.has("shop:exit"): _poi_free("shop:exit")           # the door moves with the front wall
	blocks[SHOP_SLOT] = _gen_shop()
	if inside:
		zone = blocks[SHOP_SLOT]
		for k in chunks.keys(): _drop_chunk(k)
		_limits(); _update_chunks(true)
	town.room.queue_redraw()
	if town.front != null: town.front.rebuild()                     # 0.90.0: the street outside moves with the front wall
	town.settle()                                                       # 1.25.1: and so does everything that hangs on a wall or stands past one

func home_way(here: String) -> Vector2:
	## Where the chart in the corner points for the way home from a place: the shop door in the city; in a zone, its blimp station once you have found it,
	## and until then the way you came in (the North Gate, or the pass in the ridge to the south).
	if here == "city": return shop_door()
	if not DB.BIOMES.has(here): return dock_pos(here)
	var best := Vector2.ZERO; var bd := INF                               # 1.5.0: the nearest of the zone's stations you have found
	for si in G.stations_found(here):
		if not stations.has(station_key(here, si)): continue
		var dp := dock_pos(here, si); var dd := dp.distance_to(player.position) if player != null else 0.0
		if dd < bd: bd = dd; best = dp
	if bd < INF: return best
	var i := order.find(here); var t := gate_tile() if i <= 0 else pass_tile(i - 1)
	return Vector2(t.x * T + 8, t.y * T + 8)

const STATION_WORDS := ["Landing", "West Field", "East Field"]      # (not "mooring": the house words avoid it)
static func station_name(b: String, si: int) -> String: return "%s %s" % [String(DB.BIOME[b].name), STATION_WORDS[clampi(si, 0, 2)]]
static func station_key(b: String, si: int) -> String: return b if si <= 0 else "%s#%d" % [b, si]
func zone_stations(b: String) -> Array:
	## The keys of a zone's blimp stations in the stations table, first to third (1.5.0: three in every zone).
	var out := []
	for si in 3:
		if stations.has(station_key(b, si)): out.append(si)
	return out
func dock_pos(nm: String, si := 0) -> Vector2:
	var t := dock_tile(nm, si); return Vector2((t.x + 1.5) * T, (t.y + 2.7) * T)

func arrive(nm: String, si := 0) -> void:
	## Step off the blimp at one of a zone's stations (or at home, or on a small isle).
	if not zone.is_empty(): zone = {}
	_clear_live(); player.position = _free_near(dock_pos(nm, si)); player.vel = Vector2.ZERO; player.iframes = 1.5
	_limits(); _update_chunks(true); weather_t = 0.0; G.state.time += DB.DAY_LEN / 48.0      # a flight takes about half an hour of the day
	var isle: String = "city" if nm == "home" else nm
	G.flag("travel"); G.changed.emit()

func isle_middle(nm: String) -> Vector2i:
	var r := isle_rect(nm); return r.position + r.size / 2

func isle_at(p: Vector2) -> String:
	## Which place a spot on the surface belongs to: a zone, "city", "arena" or "vault".
	var t := tile_of(p)
	if t.y >= CITY_MID.y + WALL_DY:
		for nm in SMALL_AT:
			if Vector2(t - centers.get(nm, SMALL_AT[nm])).length() < SMALL_R + 30.0: return nm
		return "city"
	return String(order[_zone_i(t.x, t.y)]) if not order.is_empty() else String(G.state.start_biome)

func isle_title(nm: String) -> String:
	return "Champions' Isle" if nm == "arena" else ("The Sealed Isle" if nm == "vault" else (DB.CITY if nm == "city" else String(DB.BIOME[nm].name)))

func isle_rect(nm: String) -> Rect2i:
	## The ground a place's chart shows.
	if nm == "city" or nm == "home": return Rect2i(CITY_MID.x - 92, CITY_MID.y - 92, 184, 184)
	if SMALL_AT.has(nm): return Rect2i(SMALL_AT[nm].x - 64, SMALL_AT[nm].y - 64, 128, 128)
	var i := maxi(0, order.find(nm)); var r := zone_rect(i); return Rect2i(r.position.x, r.position.y - 20, r.size.x, r.size.y + 40)

func chart_rect(nm: String) -> Rect2i:
	## The ground the big map shows of a place: for a zone, its land from shore to shore and ridge to ridge, with no margin of open sea.
	if nm.begins_with("region"):                                    # 0.71.0: a whole region: its three zones, one above the other
		var r0 := int(nm.substr(6)); var a := chart_rect(String(order[r0 * 3])); var c := chart_rect(String(order[r0 * 3 + 2]))
		return Rect2i(a.position.x, c.position.y, a.size.x, a.end.y - c.position.y)
	if nm == "city": var up := CITY_MID.y - gate_tile().y + 7; return Rect2i(CITY_MID.x - 45, gate_tile().y - 7, 92, up + 30)      # 1.9.0: the town itself, close enough for every shop to have its name
	if not DB.BIOMES.has(nm): return isle_rect(nm)
	var r := zone_rect(maxi(0, order.find(nm))); var half := int((N * 0.5 - 18.0) * PlanScale.K) + 8
	return Rect2i(N / 2 - half, r.position.y - 12, half * 2, r.size.y + 24)

var charts := {}                    # "name:width" -> ImageTexture (the big map's picture of a place)
var chart_lines := {}               # name -> [[a, b, r, kind]] roads, tracks and walkways, for the map to draw as lines
func tree_like(id: String) -> bool: return id.begins_with("tree") or id.begins_with("cactus") or id.begins_with("shroom_big") or id.begins_with("palm")
func boss_tile(b: String) -> Vector2i:
	## Where a zone's boss is met: its own ground, or the mouth of the dungeon it is at the bottom of.
	for p in pois:
		if String(p.get("biome", "")) == b and p.kind in ["arena", "mouth"]: return Vector2i(int(p.tx), int(p.ty))
	return Vector2i(-1, -1)
func boss_spot(id: String) -> Vector2i:
	## 1.7.0: where one of the thirty-six is found: a chief in his village, a great beast in its lair, a lord on his own ground.
	var b := id.get_slice("_", 0); var rank := int(id.get_slice("_", 1))
	if rank == 3: return boss_tile(b)
	for p in pois:
		if String(p.get("biome", "")) != b: continue
		if rank == 1 and String(p.kind) == "outpost" and String(p.get("key", "")) == String(BossBook.ALL[id].at) and p.has("chief"): return Vector2i(int(p.tx) + int(p.chief[0]), int(p.ty) + int(p.chief[1]))
		if rank == 2 and String(p.kind) == "rare" and BossBook.lair(b, String(p.get("lair", ""))) == id: return Vector2i(int(p.tx), int(p.ty))
	return Vector2i(-1, -1)
func chart_col(g: int) -> Color:
	## The colour a ground has on a map: its own, with water a clear blue and paths a pale sand, so the two things a map is read for stand out.
	if g == gi.water: return Color("3d7fae")
	if g == gi.path or g == gi.bridge: return Color("e8d6a4")
	return gcol[g]
func chart_tex(nm: String, wpx: int) -> ImageTexture:
	## The big map's picture of a place, drawn the first time it is asked for at this width. Ground, water, lakes and rock as they lie; woods as
	## darker ground where trees stand. Roads are not painted in: MapView draws them as lines (chart_roads), so they stay readable however small the scale.
	var key := "%s:%d" % [nm, wpx]
	if charts.has(key): return charts[key]
	var r := chart_rect(nm); var step := float(r.size.x) / float(wpx); var hpx := int(round(r.size.y / step)); var data := PackedByteArray(); data.resize(wpx * hpx * 3)
	var wood := PackedByteArray(); wood.resize(wpx * hpx)
	for i in placed:                                                # where trees stand, counted into the map's pixels
		var tx: int = int(i) % N; var ty: int = int(i) / N
		if tx < r.position.x or ty < r.position.y or tx >= r.end.x or ty >= r.end.y or not tree_like(String(placed[i])): continue
		var o := int((ty - r.position.y) / step) * wpx + int((tx - r.position.x) / step)
		if o >= 0 and o < wood.size(): wood[o] = mini(255, wood[o] + 1)
	var stamps := {}; var todo := []
	for by in range(r.position.y / BUCKET, (r.end.y - 1) / BUCKET + 1):
		for bx in range(r.position.x / BUCKET, (r.end.x - 1) / BUCKET + 1):
			for st in plan_stamps.get(by * 1000 + bx, []):
				if st.g != "land" and st.g != "road" and not stamps.has(st.n): stamps[st.n] = true; todo.append(st)
	todo.sort_custom(func(p, q): return int(p.n) < int(q.n))
	for y in hpx:
		for x in wpx:
			var tx := r.position.x + int((x + 0.5) * step); var ty := r.position.y + int((y + 0.5) * step); var g := _tile(tx, ty); var c := chart_col(g)
			if g != gi.water and g != gi.lava:
				var n_wood: int = wood[y * wpx + x]
				if n_wood > 0: c = c.darkened(minf(0.34, 0.16 + 0.09 * n_wood))
				elif (x + y) % 2 == 0: c = c.darkened(0.03)
			var o := (y * wpx + x) * 3; data[o] = int(c.r * 255.0); data[o + 1] = int(c.g * 255.0); data[o + 2] = int(c.b * 255.0)
	for st in todo:                                                  # lakes, rivers, rock and laid ground, in the order they were laid
		var area: bool = st.g in ["water", "lava", "ice", "rock"]; var sc: Color = gcol[int(st.rk)].darkened(0.2) if st.g == "rock" else chart_col(gi[st.g])
		for y in range(maxi(0, int((st.y0 - r.position.y) / step) - 1), mini(hpx, int((st.y1 - r.position.y) / step) + 2)):
			for x in range(maxi(0, int((st.x0 - r.position.x) / step) - 1), mini(wpx, int((st.x1 - r.position.x) / step) + 2)):
				var tx := r.position.x + int((x + 0.5) * step); var ty := r.position.y + int((y + 0.5) * step)
				if not _plan_in(st, tx, ty) and not (st.k == 1 and (_plan_in(st, tx + 1, ty) or _plan_in(st, tx, ty + 1))): continue
				if not area and not _land(Vector2i(tx, ty)): continue
				var c2 := sc
				if not area and wood[y * wpx + x] > 0: c2 = c2.darkened(minf(0.34, 0.16 + 0.09 * wood[y * wpx + x]))
				var o := (y * wpx + x) * 3; data[o] = int(c2.r * 255.0); data[o + 1] = int(c2.g * 255.0); data[o + 2] = int(c2.b * 255.0)
	charts[key] = ImageTexture.create_from_image(Image.create_from_data(wpx, hpx, false, Image.FORMAT_RGB8, data)); return charts[key]
var chart_stamp := 0                # goes up when the land is laid afresh, so the minimap draws itself again
func props_of(k: Vector2i) -> Array:
	## What stands in a chunk (16 by 16 tiles), worked out the first time anything asks.
	if k.x < 0 or k.y < 0 or k.x >= CW or k.y * 16 >= OH: return []
	_need(k.x * 16, k.y * 16)
	if not chunk_props.has(k): chunk_props[k] = _gen_props(k)
	return chunk_props[k]
func chart_roads(nm: String) -> Array:
	## Every stretch of road, track and walkway in a place: [from, to, half width, over water, tier], in tiles.
	if chart_lines.has(nm): return chart_lines[nm]
	var r := chart_rect(nm); var seen := {}; var out := []
	for by in range(r.position.y / BUCKET, (r.end.y - 1) / BUCKET + 1):
		for bx in range(r.position.x / BUCKET, (r.end.x - 1) / BUCKET + 1):
			for st in plan_stamps.get(by * 1000 + bx, []):
				if st.g != "road" or int(st.k) != 1 or seen.has(st.n): continue
				seen[st.n] = true; var a := Vector2(st.ax, st.ay); var z := a + Vector2(st.vx, st.vy); var tier := int(st.get("t", -1))
				if tier < 0: tier = 0 if float(st.r) >= 1.4 else 2      # 0.88.0: what kind of road: the main road, a road, a footpath, boards (RoadNet.R)
				out.append([a, z, float(st.r), not _land(Vector2i((a + z) * 0.5)), tier])
	chart_lines[nm] = out; return out

func isle_map(nm: String) -> ImageTexture:
	## A chart of one place, drawn the first time it is asked for: one pixel for every four tiles of a zone, every two of anywhere smaller.
	if isle_maps.has(nm): return isle_maps[nm]
	var r := isle_rect(nm); var step := 4 if DB.BIOMES.has(nm) else 2; var w := r.size.x / step; var h := r.size.y / step; var data := PackedByteArray(); data.resize(w * h * 3)
	for y in h:
		for x in w:
			var c: Color = gcol[_tile(r.position.x + x * step, r.position.y + y * step)]
			if (x + y) % 2 == 0: c = c.darkened(0.05)
			var o := (y * w + x) * 3; data[o] = int(c.r * 255.0); data[o + 1] = int(c.g * 255.0); data[o + 2] = int(c.b * 255.0)
	var done := {}; var todo := []                                  # the rivers, the roads and the fields are on the chart too
	for by in range(r.position.y / BUCKET, (r.end.y - 1) / BUCKET + 1):
		for bx in range(r.position.x / BUCKET, (r.end.x - 1) / BUCKET + 1):
			for st in plan_stamps.get(by * 1000 + bx, []):
				if st.g != "land" and not done.has(st.n): done[st.n] = true; todo.append(st)
	todo.sort_custom(func(p, q): return (int(p.n) + (1000000 if p.g == "road" else 0)) < (int(q.n) + (1000000 if q.g == "road" else 0)))      # in the order they were laid, roads last
	for pass_i in 1:
		for pass_j in 1:
			for st in todo:
				var liquid: bool = st.g in ["water", "lava", "ice", "road", "rock"]; var sc: Color = gcol[int(st.rk)] if st.g == "rock" else gcol[gi.path if st.g == "road" else gi[st.g]]
				for ty in range((st.y0 / step) * step, st.y1 + 1, step):
					for tx in range((st.x0 / step) * step, st.x1 + 1, step):
						var mx := (tx - r.position.x) / step; var my := (ty - r.position.y) / step
						if tx < r.position.x or ty < r.position.y or mx >= w or my >= h: continue
						var inside: bool = _plan_in(st, tx, ty) or (st.k == 1 and step > 2 and (_plan_in(st, tx + 2, ty) or _plan_in(st, tx, ty + 2) or _plan_in(st, tx + 2, ty + 2)))      # a road is thinner than a pixel of a zone's chart: it is drawn if it crosses the pixel at all
						if not inside: continue
						var dry := _land(Vector2i(tx, ty))
						if not liquid and not dry: continue
						var c2: Color = sc if (st.g != "road" or dry) else gcol[gi.bridge]
						var o := (my * w + mx) * 3; data[o] = int(c2.r * 255.0); data[o + 1] = int(c2.g * 255.0); data[o + 2] = int(c2.b * 255.0)
	isle_maps[nm] = ImageTexture.create_from_image(Image.create_from_data(w, h, false, Image.FORMAT_RGB8, data)); return isle_maps[nm]

func warp(_nm: String, off: Vector2) -> Vector2: return off      # the plans are drawn as the land lies: there is no coastline to stretch them to any more

func walk_ok(t: Vector2i) -> bool:
	## A spot and the ground just round it are dry land (on the chart's grid of eight tiles): nothing is hidden on a rock out at sea or inside a ridge.
	for d in [Vector2i(0, 0), Vector2i(-8, 0), Vector2i(8, 0), Vector2i(0, -8), Vector2i(0, 8)]:
		var x: int = (t.x + d.x) / 8; var y: int = (t.y + d.y) / 8
		if x < 0 or y < 0 or x >= CN or y >= CNH or coarse[y * CN + x] != 1: return false
	return true

func _land(t: Vector2i) -> bool:
	if t.x < 0 or t.y < 0 or t.x >= N or t.y >= OH: return false
	var g := _tile(t.x, t.y); return g != gi.water and g != gi.lava and not rock_ids.has(g) and g != gi.ruin_wall

func _tile(x: int, y: int) -> int:
	## Pure function of the seed: which ground sits at a tile. Also leaves the region index in _tb.
	if y >= SY: return _tile_south(x, y)
	var wob := n_land.get_noise_2d(x, y) * 9.0
	var d := minf(x - _west(y), _east(y) - x) + wob
	if y < CAP + 120: d = minf(d, y - (CAP - 70.0 + n_land.get_noise_2d(x * 1.6, 913.0) * 30.0) + wob)      # the far north shore
	var i := (11 - (y - CAP) / ZH) if y >= CAP else 11; var into := y - zone_y0(i); var zi := i
	if d < 0.0: _tb = zone_b[i]; return gi.water
	## 0.69.0: no ridges. Inside a region one zone shifts into the next across a ragged band (the line between them wanders with the noise, so the two
	## grounds interleave in patches); between regions lies open sea, and nothing but the blimp crosses it.
	var shore := false; var k := -1
	if into < 34 and i < 11: k = i
	elif into > ZH - 34 and i > 0: k = i - 1
	if k >= 0:
		var ry := ridge_y(k, x)
		if k % 3 == 2:                                               # 1.5.0: a region's border: a barrier, not the sea
			var hw := barrier_half(k, x); var dy := absf(y - ry)
			zi = k + 1 if y < ry else k
			if dy <= hw:
				_tb = zone_b[zi]
				if crossed(k, x): return int({"river": gi.bridge, "cliff": gi.path, "lava": gi.cave_floor}[String(BARRIER[k])])      # a way built over it
				match String(BARRIER[k]):
					"river": return gi.water
					"cliff": return int(rock_g[k])
					"lava": return gi.lava
			if String(BARRIER[k]) == "river": shore = dy <= hw + 2.5
			elif String(BARRIER[k]) == "lava" and dy <= hw + 2.0: _tb = zone_b[zi]; return gi.volcanic      # scorched ground along the flow
		else: zi = k + 1 if y < ry + n_land.get_noise_2d(x * 2.4, y * 2.4 + 700.0) * 11.0 + n_det.get_noise_2d(x * 6.0, y * 6.0) * 6.0 else k
	var b := zone_b[zi]; _tb = b
	if d < 3.5 or shore: return gi.sand
	return _wild(b, x, y)

const UNDER_STAND := {0: "forest", 4: "forest", 8: "forest", 10: "meadow", 7: "meadow"}      # by ALLB number: meadow, swamp, autumn, steppe, coast
const IN_GLADE := {1: "meadow", 2: "sand", 5: "barrens", 9: "swamp", 11: "desert", 10: "desert"}      # forest, desert, volcanic, fungal, barrens, steppe
func _wild(b: int, x: int, y: int) -> int:
	## The ground of open country in a zone, before anything is laid on it by hand.
	if dressed.has(ALLB[b]): return int(dress_g.get(y * N + x, gi[DB.BIOME[ALLB[b]].ground]))
	var lk := n_lake.get_noise_2d(x, y); var dt := n_det.get_noise_2d(x, y)
	if lk > LAKE[b] and pond_off[b] == 0: return gi.lava if b == 5 else gi.water
	if b == 2 and dt > 0.4: return gi.sand
	if b == 7 and dt > 0.3: return gi.meadow
	if b == 0 and dt > 0.5: return gi.forest
	if b == 4 and dt < -0.45: return gi.forest
	if b == 10 and dt > 0.45: return gi.meadow
	if b == 8 and dt > 0.5: return gi.forest
	if b == 11 and dt > 0.45: return gi.desert
	var gvw := grove(x, y)                                             # 1.1.3: the ground is darker under a stand of trees and paler in a glade
	if gvw > GROVE + 0.08 and UNDER_STAND.has(b): return gi[UNDER_STAND[b]]
	if gvw < -GROVE - 0.12 and IN_GLADE.has(b): return gi[IN_GLADE[b]]
	return gi[DB.BIOME[ALLB[b]].ground]

func _tile_south(x: int, y: int) -> int:
	## The south end: the neck of land that narrows down from the first zone, the city inside its wall, and the two small isles in the bay either side.
	var b := zone_b[0]; _tb = b
	var wob := n_land.get_noise_2d(x, y)
	for nm in SMALL_AT:
		var c: Vector2i = SMALL_AT[nm]
		if absi(x - c.x) < 70 and absi(y - c.y) < 70:
			var lv := Vector2(x - c.x, y - c.y).length() / SMALL_R + wob * 0.05
			return gi.water if lv > 0.93 else (gi.sand if lv > 0.90 else int(gi[DB.BIOME[ALLB[b]].ground]))
	var dx := x - CITY_MID.x; var dy := y - CITY_MID.y
	var rc := sqrt(float(dx * dx + dy * dy)) / CITY_R + wob * 0.05
	var dn := minf(x - _west(y), _east(y) - x) + wob * 9.0 * (1.0 - _neck(y))
	var neck: bool = dy <= WALL_DY + 1 and dn >= 0.0
	if not neck and rc > 0.93: return gi.water
	if dy == WALL_DY or dy == WALL_DY + 1: return int(gi.get(CityPlan.SETTS, gi.ruin_floor)) if absi(dx - GATE_DX) <= 1 else gi.ruin_wall      # the city wall, and the gate through it (0.92.0: in the city's setts)
	if dy < WALL_DY: return gi.sand if dn < 3.5 else _wild(b, x, y)      # the country outside the wall
	if rc > 0.90: return gi.sand
	return gi[CityPlan.ground(dx, dy)]                              # the city: streets, the square, and gardens between

func _gen_chunk(ci: int) -> void:
	cgen[ci] = 1
	var x0 := (ci % CW) * 16; var y0 := (ci / CW) * 16
	if y0 >= OH:
		for y in range(y0, y0 + 16):
			for x in range(x0, x0 + 16):
				var i := y * N + x; ground[i] = gi.cave_wall; biome[i] = 12; solid[i] = 1
		return
	for y in range(y0, y0 + 16):
		for x in range(x0, x0 + 16):
			var i := y * N + x; var g := _tile(x, y)
			ground[i] = g; biome[i] = _tb; solid[i] = 1 if (g == gi.water or g == gi.lava) else (5 if (rock_ids.has(g) or g == gi.ruin_wall) else 0)      # rock and the city wall: nothing walks or flies through
	var laid: Array = plan_stamps.get((y0 / BUCKET) * 1000 + x0 / BUCKET, [])
	for roads in [false, true]:                                      # the ground and the water first, then every road over them: so a road bridges a river whichever was drawn first
		for st in laid:
			if (st.g == "road") != roads or st.x1 < x0 or st.x0 > x0 + 15 or st.y1 < y0 or st.y0 > y0 + 15: continue
			_apply_plan(st, x0, y0)
	for st in stamps:
		if st.x1 < x0 or st.x0 > x0 + 15 or st.y1 < y0 or st.y0 > y0 + 15: continue
		_apply_stamp(st, x0, y0)
	if not solid_extra.is_empty():
		for y in range(y0, y0 + 16):
			for x in range(x0, x0 + 16):
				if solid_extra.has(y * N + x): solid[y * N + x] = solid[y * N + x] | 4

# ------------------------------------------------------------------ the hand-laid layer (see IslePlan)
func _file(st: Dictionary) -> void:
	## Files one laid shape under every 64-tile square it touches, in the order they were laid: later ones go over earlier ones.
	st["n"] = plan_n; plan_n += 1
	for by in range(maxi(0, st.y0) / BUCKET, maxi(0, st.y1) / BUCKET + 1):
		for bx in range(maxi(0, st.x0) / BUCKET, maxi(0, st.x1) / BUCKET + 1):
			var key := by * 1000 + bx
			if not plan_stamps.has(key): plan_stamps[key] = []
			plan_stamps[key].append(st)

func plan_ell(c: Vector2i, rx: float, ry: float, g: String) -> void:
	_file({"k": 0, "g": g, "x0": int(c.x - rx - 2), "y0": int(c.y - ry - 2), "x1": int(c.x + rx + 2), "y1": int(c.y + ry + 2), "cx": float(c.x), "cy": float(c.y), "rx": float(rx), "ry": float(ry)})

func plan_rock(a: Vector2, b: Vector2, r: float, zone_i: int) -> void:
	## A wall of rock from a to b, as thick as r: a cliff. Nothing walks or flies through it.
	var v := b - a
	_file({"k": 1, "g": "rock", "rk": int(rock_g[mini(zone_i, 10)]), "x0": int(min(a.x, b.x) - r - 2), "y0": int(min(a.y, b.y) - r - 2), "x1": int(max(a.x, b.x) + r + 2), "y1": int(max(a.y, b.y) + r + 2),
		"ax": a.x, "ay": a.y, "vx": v.x, "vy": v.y, "l2": max(0.001, v.length_squared()), "r": r})

func plan_seg(a: Vector2, b: Vector2, r: float, g: String, cut := false, tier := -1, net := false) -> void:
	## cut (0.67.0): a road that goes through rock laid by hand instead of stopping at it: the trail out of a walled place.
	## tier (0.88.0): which kind of road (RoadNet.R: the main road, a road, a footpath, boards); net: part of the network that every road joins.
	var v := b - a
	_file({"k": 1, "g": g, "cut": cut, "x0": int(min(a.x, b.x) - r - 2), "y0": int(min(a.y, b.y) - r - 2), "x1": int(max(a.x, b.x) + r + 2), "y1": int(max(a.y, b.y) + r + 2),
		"ax": a.x, "ay": a.y, "vx": v.x, "vy": v.y, "l2": max(0.001, v.length_squared()), "r": r, "t": tier, "net": net})

func plan_mask(x0: int, y0: int, w: int, h: int, m: PackedByteArray, g: String, rk := -1) -> void:
	## 0.98.0: ground laid tile by tile from a drawn map (an outpost's village): m holds one byte for each tile of the w by h rect from (x0, y0),
	## and every tile whose byte is not 0 is g. Nothing wanders: what was drawn is what is laid.
	var st := {"k": 2, "g": g, "x0": x0, "y0": y0, "x1": x0 + w - 1, "y1": y0 + h - 1, "w": w, "m": m, "force": true}
	if g == "rock": st["rk"] = rk if rk >= 0 else int(rock_g[0])
	_file(st)

func plan_clear(c: Vector2i, rx: int, ry: int) -> void:
	for y in range(c.y - ry, c.y + ry + 1):
		for x in range(c.x - rx, c.x + rx + 1):
			if pow(float(x - c.x) / (rx + 0.5), 2) + pow(float(y - c.y) / (ry + 0.5), 2) <= 1.0: cleared[(y / 2) * N + x / 2] = true

func _plan_in(st: Dictionary, x: int, y: int) -> bool:
	## Whether a tile falls inside one laid shape. The edges wander a little, so nothing looks ruled.
	if x < st.x0 or x > st.x1 or y < st.y0 or y > st.y1: return false
	if st.has("cut_c") and (Vector2(x - st.cut_c.x, y - st.cut_c.y) / (st.cut_r as Vector2)).length() < 1.0: return false      # 1.7.0: a road stops at a lair
	if st.k == 2: return (st.m as PackedByteArray)[(y - int(st.y0)) * int(st.w) + (x - int(st.x0))] != 0      # 0.98.0: a drawn map, tile by tile
	if st.k == 0:
		var ex: float = (x - st.cx) / st.rx; var ey: float = (y - st.cy) / st.ry
		return ex * ex + ey * ey + n_det.get_noise_2d(x * 2.0, y * 2.0) * 0.2 <= 1.0
	var px: float = x - st.ax; var py: float = y - st.ay
	var t := clampf((px * st.vx + py * st.vy) / st.l2, 0.0, 1.0)
	var dx: float = px - st.vx * t; var dy: float = py - st.vy * t
	var r: float = st.r * (1.0 + n_det.get_noise_2d(x * 1.5 + 50.0, y * 1.5) * 0.3)
	if st.g == "road": r = maxf(r, 0.75)                             # a footpath never thins to where its tiles meet only at the corners: boards over water must be walkable
	return dx * dx + dy * dy <= r * r

func plan_hit(t: Vector2i, kinds: Array) -> bool:
	for st in plan_stamps.get((t.y / BUCKET) * 1000 + t.x / BUCKET, []):
		if kinds.has(st.g) and _plan_in(st, t.x, t.y): return true
	return false

func plan_wet(t: Vector2i) -> bool:
	## Whether what was laid by hand leaves this tile under water or under rock. The shapes are read in the order they were laid, as the ground itself is:
	## a "land" patch laid after a lake is an island in it, and things can stand there.
	var wet := false
	for st in plan_stamps.get((t.y / BUCKET) * 1000 + t.x / BUCKET, []):
		if st.g == "water" or st.g == "lava":
			if not wet and _plan_in(st, t.x, t.y): wet = true
		elif st.g == "land":
			if wet and _plan_in(st, t.x, t.y): wet = false
		elif st.g == "rock":
			if _plan_in(st, t.x, t.y):
				for c2 in plan_stamps.get((t.y / BUCKET) * 1000 + t.x / BUCKET, []):
					if c2.g == "road" and c2.get("cut", false) and _plan_in(c2, t.x, t.y): return false      # a trail cut through the wall here
				return true
	return wet

func _apply_plan(st: Dictionary, x0: int, y0: int) -> void:
	var g: String = st.g
	for y in range(max(st.y0, y0), min(st.y1, y0 + 15) + 1):
		for x in range(max(st.x0, x0), min(st.x1, x0 + 15) + 1):
			if not _plan_in(st, x, y): continue
			var i := y * N + x; var wet := solid[i] & 1 != 0
			match g:
				"water", "lava":
					if solid[i] & 4 == 0: ground[i] = gi[g]; solid[i] = solid[i] | 1
				"ice": ground[i] = gi.ice; solid[i] = solid[i] & ~1
				"rock":                                                # a cliff laid by hand: the same rock as the zone's ridge
					if ground[i] != gi.path and ground[i] != gi.bridge: ground[i] = int(st.get("rk", rock_g[0])); solid[i] = 5
				"land":
					if wet and solid[i] & 4 == 0: ground[i] = gi[DB.BIOME[ALLB[biome[i]]].ground]; solid[i] = solid[i] & ~1
				"road":
					if solid[i] & 4 != 0:                                     # a road stops at rock: it goes through by the pass
						if st.get("cut", false) and not rock_ids.has(_tile(x, y)): ground[i] = gi.path; solid[i] = 0      # unless it was cut through a wall laid by hand (never through a zone's own ridge)
					elif wet: ground[i] = gi.bridge; solid[i] = solid[i] & ~1      # a road that meets water crosses it on boards
					elif ground[i] != gi.bridge and ground[i] != gi.ice: ground[i] = gi.path
				_:
					if not wet and solid[i] & 4 == 0 and (ground[i] != gi.path and ground[i] != gi.bridge or st.get("force", false)): ground[i] = gi[g]      # 0.98.0: a village's drawn ground goes over an old yard's path too

func _apply_stamp(st: Dictionary, x0: int, y0: int) -> void:
	for y in range(max(st.y0, y0), min(st.y1, y0 + 15) + 1):
		for x in range(max(st.x0, x0), min(st.x1, x0 + 15) + 1):
			if st.rx > 0 and pow(float(x - st.cx) / st.rx, 2) + pow(float(y - st.cy) / st.ry, 2) > 1.0: continue
			var i := y * N + x
			if st.g == "":
				if solid[i] & 1 != 0: ground[i] = gi[DB.BIOME[ALLB[biome[i]]].ground]; solid[i] = solid[i] & ~1
			elif st.g == "path":
				if st.rx > 0 or solid[i] & 1 == 0: ground[i] = gi.path; solid[i] = solid[i] & ~1
			elif st.g == "nat":
				var g0 := _tile(x, y)
				ground[i] = g0 if (g0 != gi.water and g0 != gi.lava) else int(gi[DB.BIOME[ALLB[biome[i]]].ground])
			elif solid[i] & 1 == 0: ground[i] = gi[st.g]

func _stamp(st: Dictionary) -> void:
	stamps.append(st)
	for cy in range(st.y0 / 16, st.y1 / 16 + 1):
		for cxx in range(st.x0 / 16, st.x1 / 16 + 1):
			if cgen[cy * CW + cxx] == 1: _apply_stamp(st, cxx * 16, cy * 16)

func stamp_ellipse(c: Vector2i, rx: int, ry: int, g := "path") -> void:
	_stamp({"x0": c.x - rx, "y0": c.y - ry, "x1": c.x + rx, "y1": c.y + ry, "cx": c.x, "cy": c.y, "rx": rx, "ry": ry, "g": g})
func stamp_rect(r: Rect2i, g := "path") -> void:
	_stamp({"x0": r.position.x, "y0": r.position.y, "x1": r.end.x - 1, "y1": r.end.y - 1, "cx": 0, "cy": 0, "rx": 0, "ry": 0, "g": g})

func _find_site(c: Vector2i, r: int) -> Vector2i:
	for ring in range(0, 120):
		for a in range(0, max(1, ring * 6)):
			var ang: float = a * TAU / float(max(1, ring * 6))
			var p := c + Vector2i(int(cos(ang) * ring * 3), int(sin(ang) * ring * 3))
			if p.x - r < 8 or p.y - r < 8 or p.x + r >= N - 8 or p.y + r >= OH - 8: continue
			var ok := true
			for y in range(p.y - r, p.y + r + 1, 3):
				for x in range(p.x - r, p.x + r + 1, 3):
					if not _land(Vector2i(x, y)): ok = false; break
				if not ok: break
			if ok: return p
	return c

func _build_map() -> void:
	## The whole overworld at one sample to every eight tiles: the chart in the corner of the screen is drawn from it, and `coarse` remembers which samples
	## are dry land you could stand on (1) and which are not (0).
	var data := PackedByteArray(); data.resize(CN * CNH * 3); coarse.resize(CN * CNH)
	for y in CNH:
		for x in CN:
			var g := _tile(x * 8 + 4, y * 8 + 4); var c: Color = gcol[g]
			coarse[y * CN + x] = 0 if (g == gi.water or g == gi.lava or rock_ids.has(g) or g == gi.ruin_wall) else 1
			if (x + y) % 2 == 0: c = c.darkened(0.06)
			var o := (y * CN + x) * 3; data[o] = int(c.r * 255.0); data[o + 1] = int(c.g * 255.0); data[o + 2] = int(c.b * 255.0)
	map_tex = ImageTexture.create_from_image(Image.create_from_data(CN, CNH, false, Image.FORMAT_RGB8, data))

func _tone_setup() -> void:
	## 0.92.0 round 2: the ground's tone (TONE): its material, its colour table and its patches.
	tone_lut = ImageTexture.create_from_image(tone_table())
	var nz := FastNoiseLite.new(); nz.seed = LAND_SEED + 17; nz.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; nz.frequency = 0.01; nz.fractal_octaves = 2      # round 3: 512 wide (was 256), so a patch's edge is a smooth curve
	var ni: Image = nz.get_seamless_image(512, 512); ni.convert(Image.FORMAT_RGBA8); tone_noise = ImageTexture.create_from_image(ni); tone_noise_img = ni
	var sh := Shader.new(); sh.code = TONE; tone_mat = ShaderMaterial.new(); tone_mat.shader = sh
	tone_mat.set_shader_parameter("tone_lut", tone_lut); tone_mat.set_shader_parameter("tone_noise", tone_noise)
	n_drift.seed = LAND_SEED + 23; n_drift.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; n_drift.frequency = 0.085; n_drift.fractal_octaves = 2

static func tone_table() -> Image:
	## Every colour of a ground ramp, filed under its top six bits of red, green and blue: on the left the colour one step lighter on its own
	## ramp, on the right one step darker; alpha says the entry is real (128) and holds the two low bits of each channel, so the shader only
	## swaps an exact match.
	var img := Image.create(1024, 512, false, Image.FORMAT_RGBA8)
	var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/palette.json"))
	if not pj is Dictionary: return img
	for rk in TONE_RAMPS + TONE_RAMPS.map(func(q): return q + "_h"):      # and the half steps between (1.7.0)
		var ramp: Array = pj.ramps.get(rk, [])
		for st in ramp.size():
			var c := Color(String(ramp[st])); var r8 := int(round(c.r * 255.0)); var g8 := int(round(c.g * 255.0)); var b8 := int(round(c.b * 255.0))
			var key := (r8 >> 2) * 4096 + (g8 >> 2) * 64 + (b8 >> 2); var low := (r8 & 3) * 16 + (g8 & 3) * 4 + (b8 & 3)
			var up := Color(String(ramp[mini(st + 1, ramp.size() - 1)])); var dn := Color(String(ramp[maxi(st - 1, 0)]))
			img.set_pixel(key % 512, key / 512, Color(up.r, up.g, up.b, float(128 + low) / 255.0)); img.set_pixel(512 + key % 512, key / 512, Color(dn.r, dn.g, dn.b, float(128 + low) / 255.0))
	return img

var tone_enabled := true            # 0.92.0 round 3: off on Lighting's Low setting (set_tone)
func set_tone(on: bool) -> void:
	## 0.92.0 round 3: the ground's tone on or off, on every piece laid so far and every piece to come. Off, the plain pieces lose the shader
	## altogether (the cheapest there is); a piece of dungeon rock keeps its RELIEF shader with the tone in it switched off.
	tone_enabled = on; WaterFx.quiet(not on)
	if tone_mat != null: tone_mat.set_shader_parameter("tone_on", 1.0 if on else 0.0)
	for k in chunks:
		var sp = chunks[k].sprite
		if sp == null or not is_instance_valid(sp): continue
		if on and sp.material == null: sp.material = tone_mat
		elif not on and sp.material == tone_mat: sp.material = null
		elif sp.material is ShaderMaterial and sp.material != tone_mat: (sp.material as ShaderMaterial).set_shader_parameter("tone_on", 1.0 if on else 0.0)

func tone_at(world_px: Vector2i) -> int:
	## Which tone patch a pixel of the ground lies in (1 lighter, -1 darker, 0 neither): for the tests.
	var k := tone_level(world_px); return 1 if k > 0.0 else (-1 if k < 0.0 else 0)

func tone_level(world_px: Vector2i) -> float:
	## How far the tone moves a pixel of the ground toward the next step of its ramp (+ up, - down), worked out as TONE does: for the tests.
	var img: Image = tone_noise_img; var wp := Vector2(world_px) + Vector2(0.5, 0.5); var sz := img.get_width()
	var samp := func(uv: Vector2) -> float:
		var p := uv * float(sz) - Vector2(0.5, 0.5); var x0 := int(floor(p.x)); var y0 := int(floor(p.y)); var fx := p.x - x0; var fy := p.y - y0
		var a := img.get_pixel(posmod(x0, sz), posmod(y0, sz)).r; var b := img.get_pixel(posmod(x0 + 1, sz), posmod(y0, sz)).r
		var c := img.get_pixel(posmod(x0, sz), posmod(y0 + 1, sz)).r; var d := img.get_pixel(posmod(x0 + 1, sz), posmod(y0 + 1, sz)).r
		return lerpf(lerpf(a, b, fx), lerpf(c, d, fx), fy)
	var tl: Vector4 = _tone_param("tone_light", Vector4(0.70, 0.022, 0.36, 0.14)); var td: Vector4 = _tone_param("tone_dark", Vector4(0.24, 0.03, 0.26, 0.10))
	var ts: Vector3 = _tone_param("tone_scale", Vector3(2100.0, 900.0, 0.45))
	var n1: float = samp.call(wp / ts.x)
	if n1 > tl.x: return tl.z if n1 - tl.x > 2.0 * tl.y else ((tl.z + tl.w) * 0.5 if n1 - tl.x > tl.y else tl.w)      # 0.92.1: three steps at the edge, wider (the patches had hard edges on plain ground)
	var n2: float = samp.call(wp / ts.y + Vector2(0.37, 0.71)) + ts.z * (n1 - 0.5)
	if n2 < td.x: return -td.z if td.x - n2 > 2.0 * td.y else (-(td.z + td.w) * 0.5 if td.x - n2 > td.y else -td.w)
	return 0.0

func _tone_param(n: String, dflt):
	var v = tone_mat.get_shader_parameter(n) if tone_mat != null else null
	return v if v != null else dflt

func drift_at(x: int, y: int) -> float:
	## 0.92.0 round 2: how thick the small things lie on a tile: 0 on the bare stretches, up to 1 in the middle of a drift. Large soft drifts,
	## a few tiles across, with open ground between; the same for everybody (seeded from the land).
	return smoothstep(0.02, 0.42, n_drift.get_noise_2d(float(x), float(y)))

func _prepare_images(gimg: Image) -> void:
	mask_fill = DB.t("world/masks_fill").get_image(); mask_fill.convert(Image.FORMAT_RGBA8)
	mask_rim = DB.t("world/masks_rim").get_image(); mask_rim.convert(Image.FORMAT_RGBA8)
	if ResourceLoader.exists("res://assets/world/masks_apron.png"): mask_apron = DB.t("world/masks_apron").get_image(); mask_apron.convert(Image.FORMAT_RGBA8)
	decal_img = DB.t("world/decals").get_image(); decal_img.convert(Image.FORMAT_RGBA8)
	if ResourceLoader.exists("res://assets/world/masks_shore.png"):      # 0.92.0: shallows and foam along every shore
		mask_shore = DB.t("world/masks_shore").get_image(); mask_shore.convert(Image.FORMAT_RGBA8); mask_foam = DB.t("world/masks_foam").get_image(); mask_foam.convert(Image.FORMAT_RGBA8)
		var sc: Dictionary = DB.ground_shore if not DB.ground_shore.is_empty() else {"shallow": "6ea2c9", "foam": "e4f6fa"}
		shore_img = Image.create(272, 272, false, Image.FORMAT_RGBA8); shore_img.fill(Color(String(sc.shallow), 0.42)); foam_img = Image.create(272, 272, false, Image.FORMAT_RGBA8); foam_img.fill(Color(String(sc.foam), 0.85))
	var dj = JSON.parse_string(FileAccess.get_file_as_string("res://data/decals.json")); decals = dj if dj is Dictionary else {}
	for g in DB.ground_order.size():
		var li := Image.create(272, 272, false, Image.FORMAT_RGBA8)
		for a in 4:
			for b in 4: li.blit_rect(gimg, Rect2i(g * 128, 0, 128, 128), Vector2i(a * 128 - 120, b * 128 - 120))
		layer_img.append(li)
		var ri := Image.create(272, 272, false, Image.FORMAT_RGBA8)
		var rc = DB.ground_rim[DB.ground_order[g]]
		ri.fill(Color(rc) if rc != null else Color.WHITE); rim_img.append(ri)
		var apc = DB.ground_apron.get(DB.ground_order[g])                 # 0.92.0 round 2
		if apc != null and mask_apron != null:
			var ai := Image.create(272, 272, false, Image.FORMAT_RGBA8); ai.fill(Color(String(apc))); apron_img[g] = ai
	var tj = JSON.parse_string(FileAccess.get_file_as_string("res://data/turf.json"))      # 1.7.0: the natural grounds, painted (art171_ground.py): pieces 512 px wide, so no repeat shows on screen
	if tj is Dictionary and int(tj.get("size", 0)) == 512:
		var ti: Image = DB.t("world/turf").get_image(); ti.convert(Image.FORMAT_RGBA8); DB.tex.erase("world/turf")      # (it is only ever cut up here: the graphics card need not keep it)
		for nm in tj.at:
			var o := Vector2i(int(tj.at[nm][0]), int(tj.at[nm][1])) * 512; var four := []
			for q in 4:
				var pi := Image.create(272, 272, false, Image.FORMAT_RGBA8); var from := Vector2i(q % 2, q / 2) * 256 - Vector2i(8, 8)
				for a in 3:
					for b in 3: pi.blit_rect(ti, Rect2i(o, Vector2i(512, 512)), Vector2i(a - 1, b - 1) * 512 - from)
				four.append(pi)
			turf[int(gi[nm])] = four

# ------------------------------------------------------------------ tiles and collision
func tile_of(p: Vector2) -> Vector2i: return Vector2i(int(floor(p.x / T)), int(floor(p.y / T)))
func in_world(t: Vector2i) -> bool: return t.x >= 0 and t.y >= 0 and t.x < N and t.y < NH
func _need(tx: int, ty: int) -> void:
	var ci := (ty >> 4) * CW + (tx >> 4)
	if cgen[ci] == 0: _gen_chunk(ci)
## 1.17.0: what a step sounds like, by what is underfoot (art_src/sfx90/sounds_steps.py). What is not here is packed earth.
const UNDERFOOT := {"meadow": "step_grass", "forest": "step_grass", "autumn": "step_grass", "steppe": "step_grass", "fungal": "step_grass", "sand": "step_sand", "desert": "step_sand", "tundra": "step_snow", "swamp": "step_wet", "ice": "step_stone",
	"crystal": "step_stone", "cobble": "step_stone", "tile": "step_stone", "ruin_floor": "step_stone", "tomb_floor": "step_stone", "cave_floor": "step_stone", "wet_rock": "step_stone", "planks": "step_wood", "workfloor": "step_wood", "bridge": "step_wood",
	"fen_mud": "step_wet", "fen_moss": "step_wet", "fen_peat": "step_grass", "causeway": "step_stone", "crust": "step_stone", "ashfall": "step_sand", "black_flags": "step_stone"}
func tread(p: Vector2) -> String:
	if in_shop():
		if upstairs_at(p): return "step_wood"
		var f := ShopRoom.finish_of(String(shop_side(tile_of(p))), "floor")
		return "step_stone" if f in ["checker", "flag", "terra", "blue_tile", "slate"] else ("step" if f.ends_with("carpet") else "step_wood")
	return String(UNDERFOOT.get(DB.ground_order[clampi(ground_at(tile_of(p)), 0, DB.ground_order.size() - 1)], "step"))
func ground_at(t: Vector2i) -> int:
	if not in_world(t): return 0
	_need(t.x, t.y); return ground[t.y * N + t.x]
func biome_at(p: Vector2) -> String:
	var t := tile_of(p)
	if not in_world(t): return "meadow"
	_need(t.x, t.y); return ALLB[biome[t.y * N + t.x]]
func zone_name(p: Vector2) -> String:
	if zone.is_empty(): return isle_title(isle_at(p))
	if in_shop(): return String(G.state.town_name)
	if in_house() != "": return house_name(in_house())
	if zone.kind == "delve": return String(DB.DUNGEON[zone.biome].name)
	if zone.kind == "dig" and dig != null: var here := DigSites.at(dig, Dig.t_of(p)); if not here.is_empty(): return String(here.name)      # 2.4.0: a town or a fort has a name of its own
	if zone.kind in ["grotto", "dig"]: return String(zone.name)
	return ("Caverns under " if zone.kind == "cave" else "Ruins under ") + DB.BIOME[zone.biome].name
var last_wind := 0                 # the frame someone last began to wind up a blow
func attack_slot(c) -> bool:
	## Enemies take turns: only so many may be winding up or striking at you at once, fewer in the gentler zones. The rest hang back and wait.
	if player == null: return true
	if absi(Engine.get_physics_frames() - last_wind) < 16: return false      # 1.10.0: and never two in the same breath: the blows of a crowd come one after another, so each can be read
	var at: Vector2 = _set_upon(c); var cap := front_cap(level_at(at)); var busy := 0
	for o in creatures:
		if is_instance_valid(o) and o != c and not o.is_boss and o.aggro and o.state in [Creature.S_WINDUP, Creature.S_ATTACK] and o.position.distance_to(at) < 170.0: busy += 1
	return busy < cap

# ---- 1.22.0: a crowd you can read ----
## Two may close with a hero at a time, three in the harder zones; the others keep out and circle (Creature.RING). Their blows on one hero land well apart, so that
## each can be seen and answered; whoever has just been hit gets a breath; and nothing strikes from where the hero cannot see it.
const THIN := 0.34                 # how much is left of a tree that hides somebody in a fight
var thin := {}                     # {the instance id of something tall: [its picture, how much of it is left]}
var thin_want := {}; var thin_t := 0.0
func _thin_tick(dt: float) -> void:
	## Nobody fights behind a tree: while there is a fight, whatever tall stands before the hero, or before an enemy that is after one, thins out and lets them
	## be seen; and grows back when they are gone from behind it.
	thin_t -= dt
	if thin_t <= 0.0:
		thin_t = 0.1; thin_want.clear(); var any := false
		for c in creatures:
			if not is_instance_valid(c) or not c.aggro or c.state == Creature.S_DEAD or c.away_t > 0.0 or absf(c.position.x - player.position.x) > 330.0 or absf(c.position.y - player.position.y) > 200.0: continue
			any = any or c.position.distance_to(player.position) < 190.0; _before(c.position, c.drawn_h)
		if any or (dig != null and dig.on()): _before(player.position, 34.0)      # (2.4.0: under the shop always: the towns there are full of houses, and it is dark)
	for id in thin_want: if not thin.has(id): thin[id] = [thin_want[id], 1.0]
	for id in thin.keys():
		var e: Array = thin[id]
		if not is_instance_valid(e[0]): thin.erase(id); continue
		e[1] = move_toward(float(e[1]), THIN if thin_want.has(id) else 1.0, dt * 4.5); (e[0] as Sprite2D).self_modulate.a = float(e[1])
		if float(e[1]) >= 1.0: thin.erase(id)
func _before(at: Vector2, tall: float) -> void:
	## Everything tall that is drawn over whoever stands here.
	var body := Rect2(at.x - 8.0, at.y - tall * 0.9, 16.0, tall * 0.75); var seen := {}
	for dx in [-60.0, 60.0]:
		for dy in [2.0, 100.0]:
			var k := Vector2i(int(floor((at.x + dx) / (T * 16.0))), int(floor((at.y + dy) / (T * 16.0))))
			if seen.has(k) or not chunks.has(k): continue
			seen[k] = true
			for n in chunks[k].nodes:
				if not is_instance_valid(n) or not (n is Sprite2D) or n.position.y <= at.y + 1.0 or n.position.y > at.y + 130.0 or absf(n.position.x - at.x) > 90.0 or n.has_meta("veil"): continue
				var r: Rect2 = n.get_rect()
				if r.size.y < 34.0: continue
				r = Rect2(n.position + r.position + Vector2(r.size.x * 0.12, 0.0), Vector2(r.size.x * 0.76, r.size.y)); var over := r.intersection(body)
				if over.get_area() > body.get_area() * 0.3: thin_want[n.get_instance_id()] = n

static func front_cap(lv: int) -> int: return 2 if lv <= 5 else 3
static func beat_gap(lv: int) -> float: return 0.8 if lv <= 2 else (0.68 if lv <= 5 else 0.56)      # seconds between one blow and the next
var beats := {}                    # {an enemy's instance id: [when its blow lands, on whom (instance id), the enemy]}
var hurt_when := {}                # {a hero's instance id: when they were last hit}
static func clock_s() -> float: return Engine.get_physics_frames() / float(Engine.physics_ticks_per_second)
func beat_for(c, lands: float) -> float:
	## c means to land a blow in so many seconds. Says how much longer it has to hold it to keep clear of the others' (0: not at all; -1: too long, let it wait).
	var hero = c.whom(); var hid: int = hero.get_instance_id(); var now := clock_s(); var gap := beat_gap(level_at(hero.position)); var taken := []
	for k in beats.keys():
		var b: Array = beats[k]
		if not is_instance_valid(b[2]) or now - float(b[0]) > 1.5: beats.erase(k); continue
		if k == c.get_instance_id() or int(b[1]) != hid or (float(b[0]) > now and not (b[2].state in [Creature.S_WINDUP, Creature.S_ATTACK])): continue      # (its own last one; another hero's; one that was broken off)
		taken.append(float(b[0]))
	if hurt_when.has(hid): taken.append(float(hurt_when[hid]) + 0.3)
	taken.sort(); var at := now + lands
	for t in taken:
		if absf(at - t) < gap: at = t + gap
	var wait := maxf(0.0, at - now - lands)
	if c.is_boss: wait = 0.0
	if wait > 0.55: return -1.0
	beats[c.get_instance_id()] = [now + lands + wait, hid, c]; return wait
func front_room(c) -> bool:
	## Whether one more may close with the hero c is after.
	var hero = c.whom(); var n := 0
	for o in creatures:
		if is_instance_valid(o) and o != c and o.place and not o.is_boss and o.aggro and not o._ranged() and o.state != Creature.S_DEAD and o.whom() == hero and o.position.distance_to(hero.position) < 150.0: n += 1
	return n < front_cap(level_at(hero.position))
func others_wait(c) -> bool:
	## Whether somebody else is waiting for a turn at the same hero.
	var hero = c.whom()
	for o in creatures:
		if is_instance_valid(o) and o != c and not o.place and o.out_t <= 0.0 and not o.is_boss and not o.spar and o.aggro and not o._ranged() and o.state in [Creature.S_CHASE] and o.whom() == hero and o.position.distance_to(hero.position) < 200.0: return true
	return false
func in_sight(c) -> bool:
	## Whether the hero it is after can see it: nothing strikes or shoots from off the screen. (Another player's screen is taken at its narrowest.)
	var hero = c.whom(); var o: Vector2 = c.position - hero.position; var half := Vector2(320.0, 180.0) / (G.view_zoom() if hero == player else 2.0)
	return absf(o.x) < half.x - 12.0 and o.y > 24.0 - half.y and o.y < half.y - 6.0
func _set_upon(c) -> Vector2: return c.whom().position if Net.on else player.position      # 1.21.0: they take turns at whoever they are after. It went by the player whose game runs the zone: round everyone else they could all strike at once
func ability_slot(c) -> bool:
	## Only so many enemies may be marking the ground with a warning at once: one, and two in the far north (1.10.0: it was up to three).
	if player == null: return true
	var at: Vector2 = _set_upon(c); var lv := level_at(at); var cap := 1 if lv <= 7 else 2; var busy := 0
	for o in creatures:
		if is_instance_valid(o) and o != c and not o.is_boss and (o.loud() or (o.state == Creature.S_ATTACK and not o.atk_kind in ["bite", "sting", "spit"])) and o.position.distance_to(at) < 220.0: busy += 1
	return busy < cap

func turf_of(l: int, k: Vector2i) -> Image:
	## The picture of a ground for one piece of the land.
	return turf[l][posmod(k.x, 2) + 2 * posmod(k.y, 2)] if turf.has(l) else layer_img[l]

func foe_near(at: Vector2, r: float) -> bool: return creatures.any(func(c): return is_instance_valid(c) and c.state != Creature.S_DEAD and (c.aggro or DB.species[c.inst.sp].get("enemy", false)) and c.position.distance_to(at) < r)      # 1.26.0: whether anything hostile is about
func level_at(p: Vector2) -> int:
	if dig != null and dig.on(): return dig.level_at(p)
	return int(zone.level) if not zone.is_empty() else G.level_of(biome_at(p))

func blocked(p: Vector2, fly := false) -> bool:
	var tx := int(floor(p.x / T)); var ty := int(floor(p.y / T))
	if tx < 0 or ty < 0 or tx >= N or ty >= NH: return true
	var ci := (ty >> 4) * CW + (tx >> 4)
	if cgen[ci] == 0: _gen_chunk(ci)
	var s := solid[ty * N + tx]
	if ty < OH:
		if tx < 6 or tx >= N - 6 or ty < 6: return true                  # the edge of the world: nothing flies off it
	if fly: return (s & 4) != 0 or (ty >= OH and (s & 1) != 0)
	return s != 0

func on_boards(pos: Vector2) -> bool: var t := tile_of(pos); return ground[t.y * N + t.x] == gi.bridge or ground[t.y * N + t.x] == gi.planks
func on_ice(pos: Vector2) -> bool:
	if zone.is_empty() or not (String(zone.get("kind", "")) in ["delve", "grotto"]): return false
	var t := tile_of(pos); return ground[t.y * N + t.x] == gi.ice
func free_at(p: Vector2, r: float, fly := false) -> bool:
	return not (blocked(p + Vector2(-r, -r), fly) or blocked(p + Vector2(r, -r), fly) or blocked(p + Vector2(-r, r), fly) or blocked(p + Vector2(r, r), fly))

func slide(pos: Vector2, d: Vector2, r: float, fly := false) -> Vector2:
	var steps: int = max(1, int(ceil(d.length() / 6.0))); var st := d / steps
	for i in steps:
		var nx := pos + Vector2(st.x, 0)
		if free_at(nx, r, fly): pos = nx
		var ny := pos + Vector2(0, st.y)
		if free_at(ny, r, fly): pos = ny
	return pos

func led(was: Vector2, now: Vector2, go: Vector2, r: float) -> Vector2:
	## Whoever walks against the edge of a doorway, or of a tunnel just as wide as he is, is led into it. (go: how far he meant to come in this step.)
	for ax in 2:
		var o := 1 - ax
		if absf(go[ax]) < 0.3 or absf(go[o]) > absf(go[ax]) * 0.5 or absf(now[ax] - was[ax]) > absf(go[ax]) * 0.3: continue      # not going that way, or steering himself, or nothing in the way
		for off in [0.0, -6.0, 6.0]:                                     # the row he is in, and then the ones he stands halfway in
			var ahead := now; ahead[ax] += signf(go[ax]) * (r + 4.0); ahead[o] += off
			if blocked(ahead): continue
			var by := Vector2.ZERO; var mid: float = (floorf(ahead[o] / T) + 0.5) * T; by[o] = clampf(mid - now[o], -absf(go[ax]), absf(go[ax])); return slide(now, by, r)
	return now

# ------------------------------------------------------------------ frame
func _process(dt: float) -> void:
	if player == null: return
	_update_chunks(false)
	if not bake_queue.is_empty() and not (dig != null and dig.away): _bake(bake_queue.pop_front())
	_chart_tick(dt)
	_daylight(); Lands.tick(self); _thin_tick(dt)
	spare_t -= dt
	if spare_t <= 0.0: spare_t = 20.0; DB.spare()
	var wp := (player.position / 128.0).floor() * 128.0
	var flip := int(Time.get_ticks_msec() / 700) % 2
	for i in 2: water[i].position = wp; water[i].visible = i == flip and zone.is_empty()
	if not water_tex.is_empty():                                     # 0.92.0: in the fen the water is the fen's own
		var fen := 1 if zone.is_empty() and isle_at(player.position) == "swamp" else 0
		if fen != water_fen:
			water_fen = fen
			for i in 2: water[i].texture = water_tex[i][fen]
	kick_v = kick_v.lerp(Vector2.ZERO, 1.0 - exp(-dt * 16.0))
	var lean := Vector2.ZERO                                         # 1.7.0: in a boss's fight the view leans toward it; as the fight begins it goes most of the way there
	if boss != null and is_instance_valid(boss) and ((boss.fight != null and boss.fight.on) or boss.ghost != null) and boss.state != Creature.S_DEAD and not player.dead:
		look_t = maxf(0.0, look_t - dt); lean = ((boss.position - player.position) * (0.75 if look_t > 0.0 else 0.24)).limit_length(130.0 if look_t > 0.0 else 44.0)
	elif zone.is_empty() and town != null and town.grand != null and is_instance_valid(town.grand): lean = town.grand_view(player.position)      # 1.14.0: before the Grand Card Hall it looks up, to take in all of it
	look_v = look_v.lerp(lean, 1.0 - exp(-dt * (4.0 if look_t > 0.0 else 2.4)))
	var sk: float = float(G.settings.get("shake_k", 1.0)) if G.settings.shake else 0.0
	if shake > 0.0:
		shake = max(0.0, shake - dt * 16.0)
		cam.offset = (Vector2(randf_range(-1, 1), randf_range(-1, 1)) * minf(shake, 5.0) * 0.5 * sk + kick_v * 0.5 * sk + look_v).round()      # 1.13.1: half of what it was, never more than a few pixels, and as much as you like (Settings, Effects)
	else: cam.offset = (kick_v * 0.5 * sk + look_v).round()
	if aside != Vector2.ZERO: cam.offset += (aside / cam.zoom.x).round()

func _physics_process(dt: float) -> void:
	if player == null or get_tree().paused: return
	if freeze > 0.0: freeze -= dt; return
	G.tick(dt)
	if in_shop() and hud != null and hud.decor == null and upstairs_at(player.position) != view_up: _limits(); bake_view()      # 1.21.0: whatever moved the hero, the view is on the floor they are on
	spawn_t -= dt
	if spawn_t <= 0.0: spawn_t = 0.5; _spawn_tick()
	weather_t -= dt
	if weather_t <= 0.0: _roll_weather()
	poi_t -= dt
	if poi_t <= 0.0: poi_t = 0.35; _poi_tick()

func _update_chunks(force: bool) -> void:
	if dig != null and dig.away: return                              # (the lift is on its way: one layer is being taken out from under us, and the next is not there yet)
	var at := [[Vector2i(player.position / (T * 16.0)), 2]]; var want := {}
	if hud != null and hud.decor != null and cam != null: at.append([Vector2i((player.position + cam.position) / (T * 16.0)), maxi(2, ceili((320.0 / cam.zoom.x + 24.0) / (T * 16.0)))])      # 2.0.1: in the Build screen you look about without walking there: the ground is laid where you look, too
	for q in at:
		for y in range(q[0].y - q[1], q[0].y + q[1] + 1):
			for x in range(q[0].x - q[1], q[0].x + q[1] + 1):
				if x < 0 or y < 0 or x >= CW or y >= NH / 16: continue
				var k := Vector2i(x, y); want[k] = true
				if not chunks.has(k):
					chunks[k] = {"sprite": null, "nodes": []}
					if force: _bake(k)
					else: bake_queue.append(k)
	for k in chunks.keys():
		if not want.has(k) and at.all(func(q): return absi(k.x - q[0].x) > q[1] + 1 or absi(k.y - q[0].y) > q[1] + 1): _drop_chunk(k)
	if not force and not bake_queue.is_empty(): _bake_seen()           # 0.92.0 round 3

func bake_view() -> void:
	## 0.92.0 round 3: lay every piece of ground the camera can see, now. Called on going through a door, up a stair, home to bed or out of a
	## dungeon (and each frame, through _update_chunks), so no dark or unbaked block ever shows; the ring beyond the screen still bakes a
	## piece a frame, as before.
	_update_chunks(false)

func _bake_seen() -> void:
	## Bakes at once every queued piece that lies on screen, round the hero or round the camera (it may not have caught up yet).
	if player == null: return
	var half: Vector2 = get_viewport().get_visible_rect().size * 0.5 / (cam.zoom if cam != null else Vector2.ONE) + Vector2(24.0, 24.0)
	var views := [Rect2(player.position - half, half * 2.0)]
	if cam != null: views.append(Rect2(cam.get_screen_center_position() - half, half * 2.0))
	for k in bake_queue.duplicate():
		var r := Rect2(Vector2(k) * float(T * 16), Vector2(T * 16, T * 16))
		for v in views:
			if r.intersects(v): bake_queue.erase(k); _bake(k); break

func _drop_chunk(k: Vector2i) -> void:
	var ch = chunks[k]
	if ch.sprite: ch.sprite.queue_free()
	for n in ch.nodes:
		if is_instance_valid(n): n.queue_free()
	for p in chunk_props.get(k, []): p.node = null
	chunks.erase(k); bake_queue.erase(k)
	if dig != null: dig.dropped(k)

func rebake(r: Rect2i) -> void:
	for cy in range((r.position.y - 2) / 16, (r.end.y + 2) / 16 + 1):
		for cxx in range((r.position.x - 2) / 16, (r.end.x + 2) / 16 + 1):
			var k := Vector2i(cxx, cy)
			if chunks.has(k): _drop_chunk(k); chunks[k] = {"sprite": null, "nodes": []}; _bake(k)

const DECAL_RATE := 0.07                                             # 0.83.0: how many tiles of open ground carry a mark. 1.20.0: a third of what it was, and none outside the drifts: they were read as dust
const FLOWER_SHARE := 12                                             # 0.92.0 round 2: of the marks in a drift, this many in 100 are flowers
func _decals(img: Image, tx0: int, ty0: int, g: PackedByteArray) -> void:
	## Flowers, leaves, shells, cracks, drifts and shards, baked into the ground of open country. Each lies on its own zone's ground only (not on
	## roads, water or patches of another ground), and which and where is worked out from the tile, so it is the same for everyone and every visit.
	## 0.92.0 round 2: they lie in drifts (drift_at), thick in places and absent in others, not evenly; the flowers of one drift are all one kind;
	## the forest floor carries its fallen leaves and ferns and the road its stones and weeds wherever they lie; and the ring of tiles round the
	## piece is laid too, so a mark that crosses into the next piece is whole on both.
	for j in range(-1, 17):
		for i in range(-1, 17):
			var x := tx0 + i; var y := ty0 + j
			if x < 0 or y < 0 or x >= N or y >= OH: continue
			if in_city(x, y): continue
			var h: int = abs((x * 73856093) ^ (y * 19349663) ^ 0x5bd1e995) % 100000
			var b: String = ALLB[biome[y * N + x]]; var gv: int = g[(j + 1) * 18 + i + 1]; if rock_ids.has(gv) and DB.BIOME.has(b): gv = int(gi.get(String(DB.BIOME[b].ground), -1))      # (1.17.0: the top of a rise too)
			var l: Array = []; var lo := 0.0; var hi := 2.6
			if decals.has(b) and DB.BIOME.has(b) and gv == int(gi.get(String(DB.BIOME[b].ground), -1)): l = decals[b]
			elif gv == int(gi.get("forest", -1)) and decals.has("forest"): l = decals["forest"]; lo = 0.2; hi = 2.0      # a patch of woodland floor always has a few leaves and ferns
			elif gv == int(gi.get("path", -1)) and decals.has("ground:path"): l = decals["ground:path"]; lo = 0.3; hi = 3.0
			if l.is_empty(): continue
			if float(h % 1000) >= DECAL_RATE * 1000.0 * (lo + hi * drift_at(x, y)): continue      # about as many marks in all as before, but in drifts
			var flowers := []; var rest := []
			for e in l: (flowers if (e as Array).size() > 4 else rest).append(e)
			var r: Array
			if not flowers.is_empty() and ((h / 13) % 100 < FLOWER_SHARE or rest.is_empty()): r = flowers[absi(hash([x / 6, y / 6, 31])) % flowers.size()]
			else: r = rest[(h / 1000) % rest.size()]
			var px := i * 16 + 8 - int(r[2]) / 2 + ((h / 7) % 9) - 4; var py := j * 16 + 8 - int(r[3]) / 2 + ((h / 11) % 9) - 4
			img.blend_rect(decal_img, Rect2i(int(r[0]), int(r[1]), int(r[2]), int(r[3])), Vector2i(px, py))
const PLAIN := ["fen_mud", "fen_peat", "fen_moss", "fen_path", "basalt", "causeway", "crust", "ashfall", "cinder", "black_flags", "sand", "desert", "barrens", "swamp", "steppe", "meadow", "autumn", "forest", "fungal", "tundra", "volcanic", "crystal", "path", "soil", "cave_floor", "ruin_floor", "tomb_floor", "wet_rock"]
var plain := {}                     # the ids of the open grounds
func _bake(k: Vector2i) -> void:
	if dig != null and dig.has_chunk(k): dig.bake(k); return
	if not chunks.has(k): return
	if plain.is_empty(): for nm in PLAIN: plain[int(gi[nm])] = true
	var tx0 := k.x * 16; var ty0 := k.y * 16
	var img := Image.create(256, 256, false, Image.FORMAT_RGBA8)
	var g := PackedByteArray(); g.resize(18 * 18); var present := {}
	for q in 9: _need(clampi(tx0 + (q % 3 - 1) * 16, 0, N - 1), clampi(ty0 + (q / 3 - 1) * 16, 0, NH - 1))
	var skins: Dictionary = Lands.skins(self) if ty0 < OH else {}; var fen := false      # 1.18.0: Mirefen and Emberfall have a look of their own for the grounds every zone has
	var strip: PackedByteArray = Lands.strip(self, tx0, ty0) if ty0 < OH and (Lands.border(self, ty0 - 1) >= 0 or Lands.border(self, ty0 + 16) >= 0) else PackedByteArray()      # and round their borders the ground goes by the barrier, not by whose tile it is
	for j in 18:
		for i in 18:
			var x := clampi(tx0 + i - 1, 0, N - 1); var y := clampi(ty0 + j - 1, 0, NH - 1)
			var v := ground[y * N + x]; var bz := biome[y * N + x]
			if not strip.is_empty() and Lands.border(self, y) >= 0: v = strip[j * 18 + i]; fen = fen or ALLB[Lands.look(self, y * N + x)] == "swamp"
			elif skins.has(bz) and x > 0 and y > 0 and x < N - 1 and y < NH - 1:      # 1.18.0: drawn as something of its own, and alone among tiles that are drawn alike: as they are
				fen = fen or ALLB[bz] == "swamp"; v = (skins[bz] as PackedByteArray)[v]
				if plain.has(v): v = Lands.alone(self, y * N + x, v)
			elif x > 0 and y > 0 and x < N - 1 and y < NH - 1 and plain.has(v):      # 1.17.0: one odd tile on its own drew as a little diamond: it is laid as what lies all round it
				var a := ground[y * N + x - 1]
				if a != v and plain.has(a) and ground[y * N + x + 1] == a and ground[(y - 1) * N + x] == a and ground[(y + 1) * N + x] == a: v = a
			g[j * 18 + i] = v; present[v] = true
	var wet: bool = present.has(0) or present.has(gi.lava); var decks: bool = present.has(gi.bridge); var g0 := g
	if decks:                                                        # 1.17.0: boards are laid last, over whatever they cross: to the other grounds they are water
		g0 = g.duplicate(); g = g.duplicate(); present.erase(gi.bridge); wet = true
		for q in g.size():
			if g[q] == gi.bridge: g[q] = Lands.under_boards(self, tx0 + q % 18 - 1, ty0 + q / 18 - 1); present[int(g[q])] = true      # 1.18.0: water, or in Emberfall the lava it crosses
	var layers := present.keys(); layers.sort()
	var vars := DB.mask_variants
	var rock := -1; var built := false                                # a zone's dungeon: its rock is drawn standing up (see RELIEF)
	var uz := under_zone(tx0, ty0)
	if uz != "" and DB.DUNGEON.has(uz):                               # 1.8.0: the caves too (their rock used to lie flat)
		var dd: Dictionary = DB.DUNGEON[uz]; rock = int(gi[String(dd.wall)]); built = String(dd.style) == "halls" and _in_delve(tx0, ty0)
		if not present.has(rock): rock = -1
	elif ty0 < OH:                                                    # out of doors: a ridge between two zones, or the city wall
		if ty0 >= SY and present.has(gi.ruin_wall): rock = gi.ruin_wall; built = true
		else:
			for rk in rock_ids:
				if present.has(rk): rock = int(rk)
	var masks := {}; var rims := {}; var aprons := {}                  # 1.17.0: every ground's outline first, as the banks need them all before any ground is laid
	for l in layers:
		if l == 0: continue
		var mask := Image.create(272, 272, false, Image.FORMAT_RGBA8); var rim := Image.create(272, 272, false, Image.FORMAT_RGBA8)
		var am: Image = Image.create(272, 272, false, Image.FORMAT_RGBA8) if apron_img.has(l) else null      # 0.92.0 round 2
		for j in 17:
			for i in 17:
				var c := (1 if g[j * 18 + i] >= l else 0) | (2 if g[j * 18 + i + 1] >= l else 0) | (4 if g[(j + 1) * 18 + i] >= l else 0) | (8 if g[(j + 1) * 18 + i + 1] >= l else 0)
				if c == 0: continue
				var v := ((tx0 + i) * 7 + (ty0 + j) * 13) % vars
				mask.blit_rect(mask_fill, Rect2i(c * 16, v * 16, 16, 16), Vector2i(i * 16, j * 16))
				if g[j * 18 + i] != l and g[j * 18 + i + 1] != l and g[(j + 1) * 18 + i] != l and g[(j + 1) * 18 + i + 1] != l: continue      # 1.7.0: none of this ground here, only one laid over it, which has an edge of its own (a road through sand had a rim of grass wherever there was grass nearby)
				if c != 15: rim.blit_rect(mask_rim, Rect2i(c * 16, v * 16, 16, 16), Vector2i(i * 16, j * 16))
				if am != null and c != 15: am.blit_rect(mask_apron, Rect2i(c * 16, v * 16, 16, 16), Vector2i(i * 16, j * 16))
		masks[l] = mask; rims[l] = rim
		if am != null: aprons[l] = am
	if present.has(0):
		var ends := _ends(g)                                            # which grounds end above the water, and where
		for l in layers: if ends.has(l) and l != 0 and l != rock and l != gi.lava: _bank(img, masks[l], DB.ground_order[l], ends[l])
	for l in layers:
		if l == 0: continue
		if aprons.has(l): img.blit_rect_mask(apron_img[l], aprons[l], Rect2i(8, 8, 256, 256), Vector2i.ZERO)
		if l == gi.lava: _hole(img, masks[l], _span(g, l)); continue                # 1.17.0: it lies lower than the ground round it, and moves
		img.blit_rect_mask(turf_of(l, k) if l != rock or ty0 >= OH or built else top_of(l, k, tx0, ty0), masks[l], Rect2i(8, 8, 256, 256), Vector2i.ZERO)
		if l != rock: img.blit_rect_mask(rim_img[l], rims[l], Rect2i(8, 8, 256, 256), Vector2i.ZERO)
	if rock >= 0 and built:                                          # a built place has straight walls: the rock, and the floor right against it, are laid square
		for j in 16:
			for i in 16:
				var v := g[(j + 1) * 18 + i + 1]; var by_rock: bool = v == rock
				if not by_rock:
					for o in [-19, -18, -17, -1, 1, 17, 18, 19]:
						if g[(j + 1) * 18 + i + 1 + o] == rock: by_rock = true; break
				if by_rock: img.blit_rect(turf_of(v, k), Rect2i(8 + i * 16, 8 + j * 16, 16, 16), Vector2i(i * 16, j * 16))
	if ty0 < OH and not decals.is_empty(): _decals(img, tx0, ty0, g)
	if Country.marks.has(k): Country.paint(img, k)                    # 1.18.0: drifts of flowers, long grass, dunes: what lies flat in the open country
	if ty0 < OH and not flats.is_empty():                             # 1.7.0: plowed furrows, painted into the ground itself
		if flat_img == null:
			flat_img = (load("res://assets/world/props.png") as Texture2D).get_image()
			if flat_img.is_compressed(): flat_img.decompress()
			flat_img.convert(Image.FORMAT_RGBA8)
		for j in 16:
			for i in range(-3, 16):
				var fq := (ty0 + j) * N + tx0 + i
				if tx0 + i >= 0 and flats.has(fq): var fm: Dictionary = DB.props[flats[fq]]; img.blend_rect(flat_img, Rect2i(int(fm.x), int(fm.y), int(fm.w), int(fm.h)), Vector2i(i * 16, j * 16))
	if ty0 < OH: Scenes.paint(self, img, tx0, ty0)                   # 1.18.0: and what lies flat in a hand-made place: a quilt, a dance floor
	if ty0 < OH: Landing.paint(self, img, tx0, ty0)                    # 1.18.0: the blimp landings' own ground
	if ty0 >= OH:                         # indoors, floors meet walls and carpets in straight lines
		for j in 16:
			for i in 16:
				var v := g[(j + 1) * 18 + i + 1]
				if v == gi.planks or v == gi.rug or v == gi.tile or v == gi.wall_dark or v == gi.workfloor: img.blit_rect(layer_img[v], Rect2i(8 + i * 16, 8 + j * 16, 16, 16), Vector2i(i * 16, j * 16))
	if Lands.marks.has(k): Lands.paint(img, k)
	if decks: _deck(img, g0, tx0, ty0)
	var sp := Sprite2D.new(); sp.centered = false; sp.texture = ImageTexture.create_from_image(img); sp.position = Vector2(tx0 * T, ty0 * T)
	sp.material = tone_mat if tone_enabled else null                  # 0.92.0 round 2: the ground's tone (a chunk with rock gets RELIEF, which has it too)
	ground_root.add_child(sp); chunks[k].sprite = sp
	if wet:                                                          # 1.17.0: the water itself, under the ground (WaterFx)
		var here: String = "" if ty0 < OH else (uz if uz in ["fungal", "swamp", "coast"] else "cave")
		if present.has(0): var ws := WaterFx.sheet(self, k, [0], here); ws.position -= sp.position; ws.show_behind_parent = true; ws.z_index = 0; sp.add_child(ws)
		if present.has(gi.lava): var ls := WaterFx.sheet(self, k, [int(gi.lava)], "lava"); ls.position -= sp.position; ls.show_behind_parent = true; ls.z_index = 0; sp.add_child(ls)
	if rock >= 0: _relief(k, sp, rock, built)
	if fen:
		var ms := Lands.mist(self, k)
		if ms != null: sp.add_child(ms)
	Lands.light_up(self, k)
	if not chunk_props.has(k): chunk_props[k] = _gen_props(k)
	for p in chunk_props[k]:
		if p.alive: _spawn_prop(k, p)

static var _solid := {}
static func solid_img(hex: String) -> Image:
	if not _solid.has(hex): var im := Image.create(272, 272, false, Image.FORMAT_RGBA8); im.fill(Color(hex)); _solid[hex] = im
	return _solid[hex]
func _ends(g: PackedByteArray) -> Dictionary:
	## The part of a piece (in its own pixels) where each ground has water below it or beside it: only there does it need a bank.
	var out := {}
	for j in range(1, 18):
		for i in 18:
			if g[j * 18 + i] != 0: continue
			for o in [[-1, -18], [-1, -19], [-1, -17], [0, -1], [0, 1]]:
				if (i == 0 and int(o[1]) in [-19, -1]) or (i == 17 and int(o[1]) in [-17, 1]): continue
				var nb := g[j * 18 + i + int(o[1])]
				if nb == 0: continue
				var r := Rect2i(i - 2, j - 2, 3, 3); out[nb] = (out[nb] as Rect2i).merge(r) if out.has(nb) else r      # in tiles of the piece
	for nb in out: var q: Rect2i = out[nb]; out[nb] = Rect2i(q.position * 16, q.size * 16).intersection(Rect2i(0, 0, 256, 256))
	return out
func _span(g: PackedByteArray, l: int) -> Rect2i:
	var a := Vector2i(99, 99); var b := Vector2i(-99, -99)
	for q in g.size(): if g[q] == l: a = Vector2i(mini(a.x, q % 18 - 2), mini(a.y, q / 18 - 2)); b = Vector2i(maxi(b.x, q % 18 + 1), maxi(b.y, q / 18 + 1))
	return Rect2i(a * 16, (b - a) * 16).intersection(Rect2i(0, 0, 256, 256))
func _bank(img: Image, mask: Image, ground_name: String, r: Rect2i) -> void:
	## 1.17.0: what a ground shows to the water where it ends above it: the ground's own outline laid again a few pixels lower, a row at a time,
	## in earth (or wet sand, ice, basalt). The grounds themselves are laid over it, so only the part that hangs below the edge is seen.
	var b: Array = WaterFx.bank(ground_name); var beach := ground_name in ["sand", "desert"]
	var rows: Array = [String(b[1]), String(b[1]), String(b[2])] if beach else [String(b[2]), String(b[0]), String(b[1]), String(b[1]), String(b[2])]
	if r.size.x <= 0 or r.size.y <= 0: return
	img.blit_rect_mask(solid_img("0a1a3448"), mask, Rect2i(r.position + Vector2i(8, 8 - rows.size() - 2), r.size), r.position)      # and its shade on the water
	for q in range(rows.size(), 0, -1): img.blit_rect_mask(solid_img(rows[q - 1]), mask, Rect2i(r.position + Vector2i(8, 8 - q), r.size), r.position)
func _hole(img: Image, mask: Image, r: Rect2i) -> void:
	## 1.17.0: a pool cut into the ground: its far edge shows a bank of scorched rock, and the rest is open to what lies under the ground.
	if r.size.x <= 0 or r.size.y <= 0: return
	var at := Rect2i(r.position + Vector2i(8, 8), r.size); img.blit_rect_mask(solid_img("231e26"), mask, at, r.position)
	for q in [[2, "4a3038"], [4, "35222c"], [6, "00000000"]]:
		var both := Image.create(272, 272, false, Image.FORMAT_RGBA8); var up := Rect2i(at.position - Vector2i(0, int(q[0])), at.size)
		both.blit_rect_mask(mask.get_region(up), mask.get_region(at), Rect2i(Vector2i.ZERO, r.size), Vector2i.ZERO)      # (a mask must be as large as the picture it is laid through)
		img.blit_rect_mask(solid_img(String(q[1])), both, Rect2i(Vector2i.ZERO, r.size), r.position)
func top_of(l: int, k: Vector2i, tx0: int, ty0: int) -> Image:
	## 1.17.0: out of doors a rise is topped with the zone's own ground, not with bare dark rock: that read as a pit with a rim, or a boat.
	var b: String = ALLB[Lands.look(self, clampi(ty0 + 8, 0, NH - 1) * N + clampi(tx0 + 8, 0, N - 1))]
	return turf_of(Lands.base_of(self, b), k) if DB.BIOME.has(b) and gi.has(String(DB.BIOME[b].ground)) else turf_of(l, k)
var deck_img: Image
func _is_deck(x: int, y: int) -> bool: return x >= 0 and y >= 0 and x < N and y < NH and ground[y * N + x] == gi.bridge
func _run_of(x: int, y: int, dx: int, dy: int) -> int:
	var n := 0
	while n < 7 and _is_deck(x + dx * (n + 1), y + dy * (n + 1)): n += 1
	return n
func _deck(img: Image, g: PackedByteArray, tx0: int, ty0: int) -> void:
	## 1.17.0: bridges and boardwalks (art_src/art270_deck.py): boards laid across the way you walk, a curb and posts along the water, a beam and
	## piles under the front edge, and a last board where it comes ashore. It was one tile of boards, laid like bricks.
	if deck_img == null: deck_img = DB.t("world/deck").get_image(); deck_img.convert(Image.FORMAT_RGBA8)
	var at := func(i: int, j: int) -> int: return g[(j + 1) * 18 + i + 1]
	var own := Lands.deck_of(self, tx0, ty0); var pic: Image = own[0] if own else deck_img; var ox: int = own[1] if own else 0      # 1.18.0: Mirefen and Emberfall have boards and slabs of their own
	for j in 16:
		for i in 16:
			var x := tx0 + i; var y := ty0 + j; var c := Vector2i(i * 16, j * 16)
			if at.call(i, j) != gi.bridge:
				if at.call(i, j - 1) == gi.bridge and at.call(i, j) in [0, int(gi.lava)]: img.blend_rect(pic, Rect2i(ox + (16 if posmod(x, 3) == 0 and (at.call(i, j) == 0 or ox > 0) else 0), 64, 16, 16), c)
				continue
			var across := _run_of(x, y, 1, 0) + _run_of(x, y, -1, 0) >= _run_of(x, y, 0, 1) + _run_of(x, y, 0, -1)      # which way it runs: the longer of the two
			var v := posmod(hash([x if across else y, 270 if across else 271]), 4)
			img.blit_rect(pic, Rect2i(ox + v * 16, 0 if across else 16, 16, 16), c)
			for q in [[0, 0, -1, 2], [1, 0, 1, 3], [2, -1, 0, 0], [3, 1, 0, 1]]:
				var nb: int = at.call(i + int(q[1]), j + int(q[2])); var over: bool = nb in [0, int(gi.lava)]
				if over: img.blend_rect(pic, Rect2i(ox + int(q[0]) * 16, 48 if posmod(x + y * 2, 3) == 0 else 32, 16, 16), c)
				elif nb != gi.bridge: img.blend_rect(pic, Rect2i(ox + int(q[3]) * 16, 80, 16, 16), c)

func _shore(img: Image, g: PackedByteArray, tx0: int, ty0: int, vars: int) -> void:
	## 0.92.0: where land meets open water, a band of paler shallows and a line of foam just off the land. Laid down before the grounds, which
	## cover their own part of it; the masks come from the same edge shapes as the land's, so the foam follows the shore pixel for pixel.
	var sm := Image.create(272, 272, false, Image.FORMAT_RGBA8); var fm := Image.create(272, 272, false, Image.FORMAT_RGBA8); var any := false
	for j in 17:
		for i in 17:
			var c := (1 if g[j * 18 + i] != 0 else 0) | (2 if g[j * 18 + i + 1] != 0 else 0) | (4 if g[(j + 1) * 18 + i] != 0 else 0) | (8 if g[(j + 1) * 18 + i + 1] != 0 else 0)
			if c == 0 or c == 15: continue
			var v := ((tx0 + i) * 7 + (ty0 + j) * 13) % vars; any = true
			sm.blit_rect(mask_shore, Rect2i(c * 16, v * 16, 16, 16), Vector2i(i * 16, j * 16)); fm.blit_rect(mask_foam, Rect2i(c * 16, v * 16, 16, 16), Vector2i(i * 16, j * 16))
	if not any: return
	img.blit_rect_mask(shore_img, sm, Rect2i(8, 8, 256, 256), Vector2i.ZERO); img.blit_rect_mask(foam_img, fm, Rect2i(8, 8, 256, 256), Vector2i.ZERO)

var wall_rows := {}                 # which strip of wall_faces.png is whose
func _wall_name(rock: int, ty0: int, tx0: int) -> String:
	## The face a piece of rock has: its own, or in a place somebody built (a dungeon of the "halls" style), what they built it of.
	var b := under_zone(tx0, ty0)
	if b != "" and DB.DUNGEON.has(b) and String(DB.DUNGEON[b].style) == "halls" and (wall_rows.order as Array).has("built_" + b) and _in_delve(tx0, ty0): return "built_" + b
	return String(DB.ground_order[rock])
func _in_delve(tx: int, ty: int) -> bool: return ty >= OH and ty < OH + 2 * DB.DELVE_H and tx < DB.DELVE_ROW * DB.DELVE_W
func under_zone(tx: int, ty: int) -> String:
	## The zone whose dungeon or cave a tile underground belongs to, or "".
	if ty < OH: return ""
	if _in_delve(tx, ty): return String(DB.BIOMES[((ty - OH) / DB.DELVE_H) * DB.DELVE_ROW + tx / DB.DELVE_W])
	var bl = blocks.get(((ty - OH) / DB.BLOCK) * (N / DB.BLOCK) + tx / DB.BLOCK)
	return String(bl.get("biome", "")) if bl is Dictionary and String(bl.get("kind", "")) == "grotto" else ""
func _relief(k: Vector2i, sp: Sprite2D, rock: int, built: bool) -> void:
	## Tells the ground under a dungeon where its rock is, so it can be drawn standing up. The picture reaches 16 pixels past the piece on every side.
	## 1.8.0: 48 pixels past the piece, as a wall stands 40 tall and its foot may lie in the next one.
	var tx0 := k.x * 16; var ty0 := k.y * 16; var g := PackedByteArray(); g.resize(24 * 24)
	var own := Rect2i(0, 0, N, NH)                                    # the place this piece belongs to: past its edge there is only rock (the next one down has a wall of its own there)
	if ty0 >= OH: own = Rect2i(tx0 / DB.DELVE_W * DB.DELVE_W, OH + (ty0 - OH) / DB.DELVE_H * DB.DELVE_H, DB.DELVE_W, DB.DELVE_H) if _in_delve(tx0, ty0) else Rect2i(tx0 / DB.BLOCK * DB.BLOCK, OH + (ty0 - OH) / DB.BLOCK * DB.BLOCK, DB.BLOCK, DB.BLOCK)
	for j in 24:
		for i in 24: g[j * 24 + i] = 1 if not own.has_point(Vector2i(tx0 + i - 4, ty0 + j - 4)) or ground[clampi(ty0 + j - 4, 0, NH - 1) * N + clampi(tx0 + i - 4, 0, N - 1)] == rock else 0
	var cover: Image
	if built:
		cover = Image.create(352, 352, false, Image.FORMAT_RGBA8)
		for j in range(1, 23):
			for i in range(1, 23):
				if g[j * 24 + i] == 1: cover.fill_rect(Rect2i((i - 1) * 16, (j - 1) * 16, 16, 16), Color.WHITE)
	else:
		var mask := Image.create(368, 368, false, Image.FORMAT_RGBA8); var vars := DB.mask_variants
		for j in 23:
			for i in 23:
				var c := g[j * 24 + i] | (g[j * 24 + i + 1] << 1) | (g[(j + 1) * 24 + i] << 2) | (g[(j + 1) * 24 + i + 1] << 3)
				if c != 0: mask.blit_rect(mask_fill, Rect2i(c * 16, posmod((tx0 + i - 3) * 7 + (ty0 + j - 3) * 13, vars) * 16, 16, 16), Vector2i(i * 16, j * 16))
		cover = mask.get_region(Rect2i(8, 8, 352, 352))
	var m := ShaderMaterial.new(); m.shader = relief_shader; m.set_shader_parameter("wall", ImageTexture.create_from_image(cover)); sp.material = m
	m.set_shader_parameter("tone_lut", tone_lut); m.set_shader_parameter("tone_noise", tone_noise); m.set_shader_parameter("tone_on", 1.0 if tone_enabled else 0.0)      # 0.92.0 round 2: the same tone as the open ground
	if wall_rows.is_empty(): wall_rows = JSON.parse_string(FileAccess.get_file_as_string("res://data/wall_faces.json"))
	m.set_shader_parameter("faces", DB.t("world/wall_faces")); m.set_shader_parameter("f_n", float((wall_rows.order as Array).size())); m.set_shader_parameter("f_h", float(wall_rows.h)); m.set_shader_parameter("f_row", float(maxi(0, (wall_rows.order as Array).find(_wall_name(rock, ty0, tx0)))))
	if ty0 < OH: m.set_shader_parameter("top", 1.10); m.set_shader_parameter("rim", 1.18)      # out of doors the top of the rock is in daylight: a ridge you look down on, not a ceiling

## 0.92.0 round 2: the small plants that grow in drifts (thick where drift_at is high, sparse between), with about as many in all as before.
const DRIFTERS := {"grass": true, "flower_r": true, "flower_y": true, "flower_w": true, "flower_b": true}
const GROVE := 0.24                 # 1.1.3: grove() above this is a stand of trees, below its negative a glade
func grove(tx: int, ty: int) -> float: return n_det.get_noise_2d(tx * 0.42 + 917.0, ty * 0.42 - 431.0) + 0.35 * n_det.get_noise_2d(tx * 1.3 - 77.0, ty * 1.3 + 211.0)
const DRIFT_LOW := 0.3
const DRIFT_K := 2.6                 # drift_at averages about 0.27 over a zone, so 0.3 + 2.6 x that is about 1: as many as before
const DRIFT_MAX := 2.9
func _gen_props(k: Vector2i) -> Array:
	if dig != null and dig.has_chunk(k): return dig.life.props_in(k)
	var out := []; var rng := RandomNumberGenerator.new(); rng.seed = hash([int(G.state.seed), k.x, k.y])
	for ty in range(k.y * 16, k.y * 16 + 16):
		for tx in range(k.x * 16, k.x * 16 + 16):
			var i := ty * N + tx; var gr := ground[i]
			var roll := rng.randf(); var pick := rng.randf(); var thin := rng.randf()
			if placed.has(i):                                           # set down by hand: always there, exactly there
				if harvested.has(i) and int(harvested[i]) >= int(G.state.day): continue
				var pm: Dictionary = DB.props[placed[i]]
				if pm.has("picks") and ty < OH and (solid_extra.has(i) or gr == gi.water or gr == gi.water2 or gr == gi.path or gr == gi.bridge or gr == gi.cobble or gr == gi.ruin_floor or gr == gi.planks): continue      # 1.20.0: no clump of flowers comes up through a road or a floor, or out of water laid later
				var pp := {"id": placed[i], "tx": tx, "ty": ty, "hp": 1 if garden_of.has(i) and int(pm.solid) == 0 else int(pm.hp), "alive": true, "node": null}; out.append(pp)
				if int(pm.solid) == 1 and (pm.get("foot") == null or pm.harvest != null): solid[i] = solid[i] | 2
				if pm.harvest != null and not scenery.has(i): prop_at[i] = pp
				for o in across(pm): var j := i + int(o); solid[j] = solid[j] | (2 if int(pm.solid) == 1 else 0); prop_at[j] = pp      # 1.18.0: a crag, a thicket or a fallen trunk is struck and stood against on every tile of it
				if pm.has("chips"):                                      # 1.10.1: a big ore rock: three tiles wide, and as worn down as it was left today
					var left: Array = (G.state.get("chips", {}) as Dictionary).get(str(i), [])
					if left.size() == 2 and int(left[0]) == int(G.state.day): pp.hp = clampi(int(left[1]), 1, int(pm.hp))
				continue
			if beside.has(i): continue
			if ty < OH and cleared.has((ty / 2) * N + tx / 2): continue
			if ty < OH and in_city(tx, ty): continue                       # nothing grows wild in town: its gardens are planted by hand
			if ty < OH and (gr == gi.water or gr == gi.water2) and roll < 0.12 and ALLB[biome[i]] == "swamp" and not in_city(tx, ty) and not (harvested.has(i) and int(harvested[i]) >= int(G.state.day)):      # 0.83.0: lilies on the swamp's still water by the shore
				var shore := false
				for o in [-1, 1, -N, N]:
					var gn: int = ground[i + o] if i + o >= 0 and i + o < ground.size() else 0
					if gn != gi.water and gn != gi.water2: shore = true
				if shore:
					var pl := {"id": "lily", "tx": tx, "ty": ty, "hp": int(DB.props.lily.hp), "alive": true, "node": null}; out.append(pl); prop_at[i] = pl; continue
			if solid[i] != 0 or gr == gi.path or gr == gi.bridge or gr == gi.ice or gr == gi.soil or gr == gi.planks or gr == gi.rug or gr == gi.tile or gr == gi.wall_dark or gr == gi.workfloor or (ty < OH and gr == gi.ruin_floor): continue
			if harvested.has(i) and int(harvested[i]) >= int(G.state.day): continue
			var b: String = ALLB[biome[i]]
			if ty >= OH and not DB.UNDERGROUND.has(b): continue          # a zone's dungeon: everything in it was placed when it was dug (_gen_delve)
			if gr == gi.sand and b != "coast" and b != "desert": b = "coast"
			if ty < OH and poi_tiles.has(ty / 5 * 100000 + tx / 5): continue
			var d: Dictionary = DB.UNDERGROUND[b] if ty >= OH else DB.BIOME[b]
			var table: Dictionary = d.props; var dens := float(d.density)
			if ty < OH and dressed.has(b): continue                       # 1.7.0: everything here was put here
			# 1.1.3: the open country has shape. Set pieces stand through it (Sights), with clear ground round each; and what grows by chance
			# grows in stands and leaves glades: where grove() is high the trees stand thick, where it is low nothing stands that you
			# cannot walk through.
			var gv := 0.0; var near_sight := false
			if ty < OH and DB.BIOME.has(b) and not in_city(tx, ty):
				var sg := Sights.at(b, tx, ty, LAND_SEED)
				if sg != "" and sg != "-":
					var sm: Dictionary = DB.props[sg]; var sp := {"id": sg, "tx": tx, "ty": ty, "hp": int(sm.hp), "alive": true, "node": null}; out.append(sp)
					if int(sm.solid) == 1: solid[i] = solid[i] | 2
					if sm.harvest != null: prop_at[i] = sp
					continue
				near_sight = sg == "-"; gv = grove(tx, ty)
				if gv > GROVE: dens *= 1.9
				elif gv < -GROVE: dens *= 1.7                                 # a glade is thick with the small things
			if ty < OH and d.has("props2") and n_det.get_noise_2d(tx * 0.45 + 300.0, ty * 0.45) > 0.28 and gv <= GROVE: table = d.props2; dens *= 1.5
			if roll > dens * DRIFT_MAX: continue
			var total := 0.0
			for id in table: total += float(table[id])
			var r := pick * total; var chosen := ""
			for id in table:
				r -= float(table[id])
				if r <= 0.0: chosen = id; break
			if chosen == "" or chosen == "lily": continue
			if gv > GROVE and not chosen.begins_with("tree_") and thin < 0.7:      # in a stand, most of what grows is the zone's trees (or, where it has none, its rocks)
				var stand: Array = table.keys().filter(func(k): return String(k).begins_with("tree_"))
				if stand.is_empty(): stand = table.keys().filter(func(k): return String(k).begins_with("rock_") or String(k).begins_with("crystal_") or k == "icespike" or k == "cactus")
				if not stand.is_empty(): chosen = String(stand[int(pick * 977.0) % stand.size()])
			if (near_sight or gv < -GROVE) and int(DB.props[chosen].solid) == 1: continue      # a glade, and the ground round a set piece: only what you can walk through
			if roll > dens * (DRIFT_LOW + DRIFT_K * drift_at(tx, ty) if ty < OH and DRIFTERS.has(chosen) else 1.0): continue      # 0.92.0 round 2: grass and flowers in drifts, about as many as before
			if chosen == "rock_ore": chosen = String(DB.ORE_NODE[region_here(Vector2(tx * T + 8, ty * T + 8))])      # 0.91.0: a cave's ore is the region's own node
			var m: Dictionary = DB.props[chosen]
			# open ground to walk and fight on: most trees and rocks stay, half the bushes, and only a scatter of flowers and grass
			if ty < OH and gv <= GROVE and thin > (0.72 if (m.harvest != null and int(m.hp) >= 3) else (0.5 if m.harvest != null else 0.34)): continue      # 0.83.0: a little more of the small things (was 0.26)
			if ty < OH and chosen.begins_with("tree_") and thin > (0.36 if gv <= GROVE else 0.66): continue      # 0.63.0: half the trees that used to stand: the zones were hard to see across
			var p := {"id": chosen, "tx": tx, "ty": ty, "hp": int(m.hp), "alive": true, "node": null}
			out.append(p)
			if int(m.solid) == 1: solid[i] = solid[i] | 2
			if m.harvest != null: prop_at[i] = p
	return out

var magic_show := false
func node_magic(i: int, id: String) -> int:
	## 0.65.0: whether the tree, rock or plant on a tile is enchanted today, and how far (0 not, 1 Uncommon to 4 Mythic). Only out in the zones. It is
	## worked out from the tile and the day, not kept: the same ones are enchanted for everybody playing, and tomorrow it is others.
	if not zone.is_empty() or i / N >= OH: return 0
	var m: Dictionary = DB.props.get(id, {})
	if m.get("harvest") == null or String(m.harvest) == "loot": return 0
	if garden_of.has(i):                                               # 1.7.0: one plant in every ink garden is in bloom each day
		var gt: Array = gardens[int(garden_of[i])].tiles; var hb := absi(hash([LAND_SEED, int(garden_of[i]), int(G.state.day), 41]))
		if gt[hb % gt.size()] == i: return 2 if hb % 100 < 25 else 1
		return 0
	if magic_show: return 1 + absi(hash(i)) % 4                       # for looking at them: every one enchanted, the four rarities mixed
	if float(absi(hash([LAND_SEED, i, int(G.state.day), 6151])) % 100000) / 100000.0 >= float(DB.NODE_ENCHANTED): return 0      # one in 100 is enchanted
	return G.rare_split(float(absi(hash([LAND_SEED, i, int(G.state.day), 977])) % 100000) / 100000.0)                              # and that one rolls its rarity
func _spawn_prop(k: Vector2i, p: Dictionary) -> void:
	if p.ty < OH and Fences.stand(self, k, p): return                 # 1.18.0: fences, walls and hedges: their picture is chosen by what stands next to them
	var m: Dictionary = DB.props[p.id]; var n0: int = chunks[k].nodes.size()
	var s := Sprite2D.new(); s.texture = DB.prop_tex(p.id, absi(hash([p.ty, p.tx, 171]))) if not m.has("chips") else chip_tex(p); s.centered = false; s.offset = Vector2(-int(m.w) / 2, -int(m.h) + 2)
	s.position = Vector2(p.tx * T + 8, p.ty * T + 13); var at_i: int = p.ty * N + p.tx
	if m.has("ox"): s.offset = Vector2(int(m.ox), int(m.oy))          # 1.18.0: a picture that says for itself where it hangs, and one that lies flat under everyone's feet
	if m.has("ox") and m.has("flat"): s.z_index = -6
	if m.has("ox") and m.has("anim"): s.add_child(Landing.Stir.new(s, m))
	if trim.has(at_i):                                               # 1.18.0: set down by hand to the pixel (Landing)
		var tr: Array = trim[at_i]; s.position += Vector2(int(tr[0]), int(tr[1]))
		if bool(tr[2]): s.flip_h = true; s.offset.x = -s.offset.x - int(m.w)
	elif p.ty < OH and nudges.has(at_i): var nd: Array = nudges[at_i]; s.position += nd[0]; s.flip_h = nd[1]      # 1.18.0: and so in a small place (Scenes)
	elif p.ty < OH and not pads.has(at_i) and dressed.has(ALLB[biome[at_i]]) and not String(p.id).begins_with("hedge") and not String(p.id).begins_with("crop_") and p.id != "field_gate" and not m.has("wild") and (int(m.solid) == 0 or String(p.id).begins_with("tree_")) and (int(m.w) < 64 or (m.has("sheet") and String(p.id).begins_with("tree_"))) and not m.has("still"):
		var hj := absi(hash([p.tx, p.ty, 170])); s.position += Vector2(hj % 11 - 5, (hj / 11) % 9 - 4 if int(m.solid) == 0 else (hj / 11) % 5 - 2); s.flip_h = (hj / 101) % 2 == 0 and int(m.w) < 40      # 1.7.0: nothing that grows stands on a grid
	if m.sway: s.material = sway_tall if int(m.h) >= 40 else sway_mat      # 0.92.0: a tree's crown moves, its trunk does not
	ents.add_child(s); p.node = s; chunks[k].nodes.append(s)
	if p.ty < OH and int(m.h) >= 15 and not (p.id in LIES_FLAT) and not (m.has("ox") and m.has("flat")) and not m.has("noshade") and not m.has("lies") and not String(p.id).begins_with("rug_") and not Scenes.shadowless(m): s.add_child(Atmosphere.shadow(s.texture, s.offset))      # whatever stands up throws a shadow
	if m.has("wild"): Scenes.fit(self, s, m, chunks[k].nodes)              # 1.18.0: a piece made for one of the small places (Scenes)
	var idx: int = p.ty * N + p.tx
	p["magic"] = node_magic(idx, p.id) if m.harvest != null and not scenery.has(idx) else 0
	if String(p.id).begins_with("ore_"): s.add_child(SeamGlint.make(self, idx))
	if int(p.magic) > 0:                                             # enchanted: a pool of light under it in its rarity's color, slowly breathing
		var au := DB.aura_sprite(DB.AURA_COL[int(p.magic)], clampf(float(m.w) * 1.9, 38.0, 76.0), clampf(float(m.w) * 0.95, 19.0, 36.0)); au.position = Vector2(0, -2); au.z_index = 0; au.show_behind_parent = true; s.add_child(au)      # after the shadow, so the light lies on it
		var tw := au.create_tween().set_loops(); tw.tween_property(au, "modulate:a", 0.62, 1.3).set_trans(Tween.TRANS_SINE); tw.tween_property(au, "modulate:a", 0.95, 1.3).set_trans(Tween.TRANS_SINE)
		var nl := _light(s.position + Vector2(0, -6), 0.5, DB.AURA_COL[int(p.magic)]); chunks[k].nodes.append(nl)
	if m.glow or m.has("light"):
		var warm: bool = p.id in ["d_campfire", "vent", "tree_charred0", "torch", "brazier", "lamp", "campfire", "lantern_post", "lm_altar", "lm_obsidian_spire", "lm_stilt_hut", "lm_lighthouse", "lm_ossuary_gate", "vein_gilt"]
		var up: float = {"lm_lighthouse": 128.0, "lm_great_crystal": 70.0, "lm_giant_cap": 14.0, "lantern_post": 30.0, "mouth_autumn": 22.0, "lm_hollow_tree": 16.0}.get(p.id, int(m.h) / 2.0 if not m.has("ly") else int(m.h) - 2.0 - float(m.ly))      # 0.92.0: the Barrow's door torches, the Hollow King's glowing hall (1.18.0: "lx", "ly": where in the picture its light is)
		# 0.92.0: a light of a named kind (Lighting.KINDS), with its halo over the darkness. An atlas entry can name its own ("light": "candle").
		var kind: String = String(m.get("light", "")) if m.get("light") != null else ""
		if kind == "": kind = Lighting.kind_for(String(p.id), warm)
		var side := (float(m.lx) - int(m.w) / 2) * (-1.0 if s.flip_h else 1.0) if m.has("lx") else 0.0
		var lit = m.lit_of[posmod(absi(hash([p.ty, p.tx, 171])), (m.lit_of as Array).size())] if m.has("lit_of") else m.get("lit"); var over := Vector2(side, -up)
		if m.has("ox"): over = Vector2(s.offset.x + (float(m.lx) if not s.flip_h else float(m.w) - float(m.lx)), s.offset.y + float(m.ly))
		elif lit != null: over = Vector2(float(lit[0]) * (-1.0 if s.flip_h else 1.0), -float(lit[1]))      # 1.18.0: "lit": how far across from its middle and over its foot the light is, and how far it falls
		var l := Lighting.spot(light_root, kind, s.position + over, float(lit[2]) if lit != null else (2.0 if p.id.begins_with("lm_") else float(m.get("far", 1.0))))
		chunks[k].nodes.append(l)
		for q in m.get("lits", []): chunks[k].nodes.append(Lighting.spot(light_root, kind, s.position + Vector2(float(q[0]), -float(q[1])), float(q[2])))
	if m.has("veil"): Lands.veil(s, m)                                # 1.18.0: something you walk under: it thins out while you are there
	if m.has("anim") and not m.has("ox"): Lands.play(s, m)                                # 1.18.0: what moves of itself (a mill's sails, a fall of lava)
	if chunks[k].nodes.size() > n0 + 1: p["shine"] = chunks[k].nodes.slice(n0).filter(func(n): return n is LightSpot)      # the light it gives goes when it goes (take_away)
func take_away(p: Dictionary) -> void:
	## A thing of the land is not there any more: its picture goes, and the light it gave. 2.0.0 ("i destroyed the torches but the light is still there"): the light of whatever had not been put
	## up by the player stayed behind, a torch's as well as a glowcap's or a crystal's, until that piece of the land was laid out again.
	if is_instance_valid(p.get("node")): p.node.queue_free()
	for l in p.get("shine", []): if is_instance_valid(l): l.queue_free()
	p.erase("shine")


# ------------------------------------------------------------------ 1.10.1: the big ore rocks. One rock in place of a row of small ones: it is
# worn down where it stands, in five states (art_src/art211_ore.py), and gives its ore a piece at a time as it comes apart.
static func chip_stage(p: Dictionary) -> int:
	## 0 whole, to 4 a stump.
	var m: Dictionary = DB.props[p.id]; var n := int(m.chips); return clampi(n - ceili(float(p.hp) * n / float(m.hp)), 0, n - 1)
static func chip_tex(p: Dictionary) -> AtlasTexture:
	var m: Dictionary = DB.props[p.id]; var st := chip_stage(p); var key := "p:%s:s%d" % [p.id, st]
	if not DB.tex.has(key): DB.tex[key] = DB.atlas("world/props", Rect2(int(m.x) + st * (int(m.w) + 1), m.y, m.w, m.h))
	return DB.tex[key]
func _chip(i: int, p: Dictionary, shown: bool) -> void:
	## A piece of the rock comes away: the next state of it, a burst of stone, and that piece's ore.
	var pos := Vector2(p.tx * T + 8, p.ty * T + 6); var kind := String(DB.props[p.id].harvest); var side := 1.0 if chip_stage(p) % 2 == 1 else -1.0
	if p.node != null and is_instance_valid(p.node):
		var s: Sprite2D = p.node; s.texture = chip_tex(p)
		for c in s.get_children():
			if c is SeamGlint: c.move()
			elif c is Sprite2D and (c as Sprite2D).show_behind_parent: c.queue_free()      # its shadow, thrown again by what is left
		s.add_child(Atmosphere.shadow(s.texture, s.offset))
	FxSheet.play(floor_fx, "dust_big", pos + Vector2(14.0 * side, 6), FxDraw.ground_ramp(self, pos)); FxSheet.play(fx_root, "rubble", pos + Vector2(12.0 * side, -8), "stone", {"flip": side < 0.0}); Sfx.play("thud", 0.5)
	if shown: return
	for k in ore_bite(): drop_item(kind, pos + Vector2(randf_range(4, 18) * side, randf_range(2, 10)), {}, true)
func ore_bite() -> int:
	## What one piece of a big rock gives: about three, more with a better pick or the harvest relic.
	return (3 if randf() < 0.6 else 2) * (2 if G.has_relic("autumn") else 1) + (1 if randf() < DB.TOOL_YIELD * G.tool_grade() else 0)
func _pocket(pos: Vector2, kind: String) -> void:
	## The last of a big rock: the region's rare material was at its heart, with a last handful of ore.
	drop_item(String(IslePlan.VEIN_ITEM[IslePlan.VEIN_REGION[region_here(pos)]]), pos + Vector2(0, 4), {}, true)
	for k in 3: drop_item(kind, pos + Vector2(randf_range(-10, 10), randf_range(0, 8)), {}, true)
	FxSheet.play(fx_root, "crit", pos + Vector2(0, -8), "magic_gold"); FxSheet.play(fx_root, "gleam", pos + Vector2(0, -12), "magic_gold", {"wait": 0.2}); number(pos, "You hit a rich pocket", Color("ffe08a"), true); Sfx.play("reward", 0.7)

static func tick_s() -> float: return Time.get_ticks_msec() / 1000.0
func glinting(i: int) -> bool:
	## An ore's crack catches the light for a moment every second and a half: strike it then and the blow bites deeper and shakes a piece loose.
	return fposmod(tick_s() + float(absi(hash(i)) % 100) * 0.015, 1.5) < 0.5

func site_done(st: Dictionary) -> float:
	## How much of a gathering place has been taken today, 0 to 1. Its tiles are kept once found.
	if not st.has("tiles"):
		var L: Array = []; var tr: bool = String(st.kind) == "timber"
		for y in range(int(st.ty) - 14, int(st.ty) + 15):
			for x in range(int(st.tx) - 18, int(st.tx) + 19):
				var i := y * N + x
				if placed.has(i) and not scenery.has(i) and (String(placed[i]).begins_with("tree_") if tr else String(placed[i]) == String(st.id)): L.append(i)
		st["tiles"] = L
	var gone := 0
	for i in st.tiles: if harvested.has(i) and int(harvested[i]) >= int(G.state.day): gone += 1
	return gone / maxf(1.0, (st.tiles as Array).size())

func _light(pos: Vector2, scale_: float, col: Color) -> PointLight2D:
	## A real light: it gives things back their own colours in the dark, instead of laying a pale disc over them.
	## 0.92.0: a LightSpot, painted into Lighting's light map; its energy is its own strength and Lighting scales it by how dark it is (factor).
	var l := LightSpot.new(); l.position = pos; l.texture_scale = scale_ * 0.5; l.color = col; l.energy = 1.0      # reaches 64 px x scale_, as before
	l.add_to_group("glow_light" if col.b > col.r else "night_light"); light_root.add_child(l); return l

func _town_light(pos: Vector2, scale_: float, col: Color) -> PointLight2D:
	## Windows and street lamps stand close together, so each one is kept gentle: a street of them should glow, not bleach the paving.
	var l := _light(pos, scale_, col); l.remove_from_group("night_light"); l.add_to_group("town_light"); return l

func clear_props(rect: Rect2i) -> void:
	for ty in range(rect.position.y, rect.end.y):
		for tx in range(rect.position.x, rect.end.x):
			_need(tx, ty)
			var i := ty * N + tx
			solid[i] = solid[i] & ~2
			var k := Vector2i(tx / 16, ty / 16)
			if not chunk_props.has(k): chunk_props[k] = _gen_props(k)
			for p in chunk_props[k]:
				if p.tx == tx and p.ty == ty and p.alive:
					p.alive = false; harvested[i] = 1 << 30
					take_away(p)
			prop_at.erase(i)

func prop_ahead(origin: Vector2, dir: Vector2, reach: float, half_angle: float) -> String:
	## What the nearest thing to gather in front of a point gives ("wood", "stone", ...), or "" if there is nothing there.
	var j := prop_index(origin, dir, reach, half_angle); return "" if j < 0 else String(DB.props[prop_at[j].id].get("harvest", ""))

func prop_index(origin: Vector2, dir: Vector2, reach: float, half_angle: float) -> int:
	## The tile of the nearest thing to gather in front of a point, or -1.
	var best := -1; var bd := 1e9; var c := tile_of(origin); var rt := int(ceil(reach / T)) + 1
	for ty in range(c.y - rt, c.y + rt + 1):
		for tx in range(c.x - rt, c.x + rt + 1):
			if tx < 0 or ty < 0 or tx >= N or ty >= NH: continue
			var i := ty * N + tx
			if not prop_at.has(i) or not prop_at[i].alive: continue
			var to := Vector2(tx * T + 8, ty * T + 8) - origin
			if to.length() > reach + 6.0 or (to.length() > 10.0 and abs(dir.angle_to(to)) > half_angle + 0.25): continue
			var d := to.length() + (14.0 if int(DB.props[prop_at[i].id].solid) == 0 else 0.0)      # 1.10.0: a tree or a rock before the grass at its foot
			if d < bd: bd = d; best = i
	return best

func _stores(m: Dictionary, pos: Vector2) -> void:
	## 2.4.0: a stack of somebody's goods in a town or a camp under the shop has come apart (DB.STORES).
	var kind := String(m.harvest); var lv := level_at(pos); G.state.stats["gathered"] = int(G.state.stats.get("gathered", 0)) + 1
	if kind == "gold": drop_item("gold", pos, {"n": randi_range(8, 12) * lv}); return
	for q in int(m.yields) + randi_range(0, 1) + (lv / 4 if kind in ["wood", "stone", "fiber", "coal", "ore"] else 0):
		var id := kind
		match kind:
			"ingot": id = String(DB.INGOTS[region_here(pos)])
			"ink": id = ["ink_c", "ink_m", "ink_y", "ink_k"][randi() % 4]
			"thread": id = String(DB.REGION_THREAD[region_here(pos)]) if region_here(pos) > 0 else "fiber"
			"store": id = ["paper", "paper", "ink_c", "ink_m", "ink_y", "ink_k", "fiber", "wood", "coal", "food", "food", "potion"][randi() % 12]
		drop_item(id, pos + Vector2(randf_range(-10, 10), randf_range(-4, 8)))
static func across(m: Dictionary) -> Array:
	## The tiles either side of its own that a wide thing to gather lies on: a big ore rock, and ("across" in its entry) the great pieces of the open country.
	return [-1, 1] if m.has("chips") else m.get("across", [])
const OPENS := ["loot", "store", "hide", "ingot", "paper", "ink", "thread", "gold", "food", "soul"]      # 2.4.0: crates, sacks and stacks of goods break under any blow
static func needs_tool(kind: String) -> String:
	## 2.1.3: what it takes to gather this: "axe", "pick", or "" for anything at all ("wood is still able to be harvested with a weapon- it should require an axe"). A crate or a jar breaks under any blow.
	return "" if kind in OPENS else String(Player.TOOL_FOR.get(kind, ""))
var dull_at := -9999
func _dull(i: int) -> void:
	## A weapon has struck what only a tool brings down: it shakes, and says what it takes.
	var p: Dictionary = prop_at[i]; var need := needs_tool(String(DB.props[p.id].get("harvest", ""))); var pos := Vector2(p.tx * T + 8, p.ty * T + 6); Sfx.src = pos; Sfx.play("thud", 0.3, 0.1, 1.4); Sfx.src = Vector2.INF
	if Time.get_ticks_msec() - dull_at < 1400: return
	dull_at = Time.get_ticks_msec(); number(pos + Vector2(0, -16), "Needs %s" % ("an axe" if need == "axe" else "a pickaxe"), Color("ffd0a0"))
	if dig != null and dig.on(): G.tip("needtool", "Weapons don't cut wood or break rock. Press %s to take out your tools." % G.key_name("tools"))
func hit_props(origin: Vector2, dir: Vector2, reach: float, half_angle: float, by_tool := false) -> bool:
	## by_tool: with the axe, the pick or the sickle in hand, and not with a weapon.
	var struck := false if zone.is_empty() else _strike_things(origin, dir, reach, half_angle)
	if dig != null and dig.on() and dig.danger != null and dig.danger.cut(origin, dir, reach, half_angle): struck = true
	var hit_big := []; var dull := -1; var c := tile_of(origin); var rt := int(ceil(reach / T)) + 1
	for ty in range(c.y - rt, c.y + rt + 1):
		for tx in range(c.x - rt, c.x + rt + 1):
			if tx < 0 or ty < 0 or tx >= N or ty >= NH: continue
			var i := ty * N + tx
			if not prop_at.has(i): continue
			var p: Dictionary = prop_at[i]
			if not p.alive: continue
			var pos := Vector2(tx * T + 8, ty * T + 8); var to := pos - origin
			if to.length() > reach + 6.0: continue
			if to.length() > 10.0 and abs(dir.angle_to(to)) > half_angle + 0.25: continue
			if not by_tool and needs_tool(str(DB.props[p.id].get("harvest", ""))) != "": dull = i; continue
			if not across(DB.props[p.id]).is_empty():                    # once a swing, however many of its tiles are in reach
				if hit_big.has(p.ty * N + p.tx): continue
				hit_big.append(p.ty * N + p.tx)
			struck = true; _damage_prop(i, p)
	if dull >= 0 and not struck: _dull(dull)
	return struck

func fell_near(at: Vector2, r: float) -> void:
	## 1.12.0: the Woodcutter Greataxe's charged chop: every tree in reach comes down in the one blow.
	var c := tile_of(at); var rt := int(ceil(r / T)) + 1; var done := {}
	for ty in range(c.y - rt, c.y + rt + 1):
		for tx in range(c.x - rt, c.x + rt + 1):
			if tx < 0 or ty < 0 or tx >= N or ty >= NH or not prop_at.has(ty * N + tx): continue
			var p: Dictionary = prop_at[ty * N + tx]
			if not p.alive or Vector2(tx * T + 8, ty * T + 8).distance_to(at) > r + 6.0 or done.has(p.ty * N + p.tx): continue
			done[p.ty * N + p.tx] = true; var n := 0; var tree: bool = String(DB.props[p.id].get("harvest", "")) == "wood"
			_damage_prop(ty * N + tx, p)
			while tree and p.alive and n < 14: n += 1; _damage_prop(ty * N + tx, p)
# ---- 1.23.0: what stops a shot. A trunk, a rock, a barrel does, and only where it stands: data/stops.json says how wide each is at the height a shot
# flies. Nothing soft does (grass, wheat, bushes, crops, hay): until now whatever could be gathered took the arrow meant for the enemy behind it.
static var _stops := {}
var _stop_memo := {}
static func stops(id: String) -> Array:
	if _stops.is_empty(): var q = JSON.parse_string(FileAccess.get_file_as_string("res://data/stops.json")); _stops = q if q is Dictionary else {"": []}
	return _stops.get(id, [])
static func soft(id: String) -> bool:
	## Something to gather that a shot goes straight through.
	var h = DB.props[id].get("harvest"); return h != null and String(h) != "" and stops(id).is_empty()
func stops_near(t: Vector2i) -> Array:
	## What stops a shot around a tile: [[the ground it stands on, its tile], ...]. Looked up afresh five times a second.
	var now := Engine.get_physics_frames(); var m = _stop_memo.get(t)
	if m != null and now - int(m[0]) < 12 and now >= int(m[0]): return m[1]
	var out := []; var had := {}
	for ty in range(maxi(0, t.y - 1), mini(NH, t.y + 3)):
		for tx in range(maxi(0, t.x - 4), mini(N, t.x + 5)):
			var i := ty * N + tx
			if not prop_at.has(i): continue
			var p: Dictionary = prop_at[i]; var at: int = p.ty * N + p.tx
			if had.has(at) or not p.alive: continue
			had[at] = true; var w: Array = stops(String(p.id))
			if w.is_empty(): continue
			var foot := Vector2(p.tx * T + 8, p.ty * T + 13); var x0 := float(w[0]); var x1 := float(w[1])
			if p.node != null and is_instance_valid(p.node) and p.node is Sprite2D: foot = p.node.position; if p.node.flip_h: var q := x0; x0 = -x1; x1 = -q
			var deep := 6.0 if String(p.id).begins_with("tree_") else 10.0; out.append([Rect2(foot.x + x0, foot.y - deep, x1 - x0, deep + 2.0), at])
	if _stop_memo.size() > 500: _stop_memo.clear()
	_stop_memo[t] = [now, out]; return out
func shot_meets(a: Vector2, b: Vector2, r := 1.0) -> Array:
	## The first trunk or rock a shot meets, going over the ground from a to b: [how far along (0 to 1), its tile], or [].
	var best := []
	for q in stops_near(tile_of(b)):
		var k := HurtShape._cut((q[0] as Rect2).grow(r), a, b - a)
		if k <= 1.0 and (best.is_empty() or k < float(best[0])) and prop_at.has(int(q[1])) and prop_at[int(q[1])].alive: best = [k, int(q[1])]
	return best
func shot_strikes(i: int) -> void:
	## It is struck as a blow would strike it: you can chop and mine from afar.
	if prop_at.has(i) and prop_at[i].alive: _damage_prop(i, prop_at[i])
func brushed(at: Vector2) -> int:
	## The tile of something soft that grows where a shot flies over, or -1.
	var c := tile_of(at); var i := c.y * N + c.x
	return i if c.x >= 0 and c.y >= 0 and c.x < N and c.y < NH and prop_at.has(i) and prop_at[i].alive and soft(String(prop_at[i].id)) else -1

static func ledger(nm: String, i: int) -> Dictionary:
	## Where it is written down what was felled or mined ("cut") or chipped ("chips") on this tile: under the shop, with the layer it lies in. (All layers lie in the
	## same place, and two people can be in two of them.)
	return Dig.st().get_or_add(nm, {}) if Dig.ours(i) and G.state.has("dig") else G.state.get_or_add(nm, {})
func net_cut(below := false) -> void:
	## Playing together, or loading a day already begun: what has been felled or mined today is gone here too.
	var cut: Dictionary = G.state.get("cut", {}) if not below else Dig.st().get("cut", {})
	for k in cut:
		var i := int(k); var d := int(cut[k])
		if int(harvested.get(i, -1)) >= d: continue
		harvested[i] = d
		if prop_at.has(i):
			var p: Dictionary = prop_at[i]; p.alive = false; prop_at.erase(i); solid[i] = solid[i] & ~2
			for o in across(DB.props[p.id]): prop_at.erase(i + int(o)); solid[i + int(o)] = solid[i + int(o)] & ~2
			take_away(p)
			puff(Vector2(p.tx * T + 8, p.ty * T + 6), 6, Color("e8dcc0"))

func poi_refresh() -> void:
	## A chest another player has opened stands open here too.
	for id in live.keys():
		if G.state.poi.has("c%s" % str(id)):
			if not (live[id] as Array).any(func(n): return is_instance_valid(n) and n.has_meta("open")): _poi_free(id)      # it is put back, open, the next time the ground is looked over

static var _prop_ramps := {}
static func prop_ramp(id: String, tex: Texture2D, upper: bool, among: Array) -> String:
	## Which palette ramp a prop's own picture is nearest to (its crown or its foot), so what flies off it is made of it. Worked out once a prop.
	var key := id + ("u" if upper else "l")
	if _prop_ramps.has(key): return _prop_ramps[key]
	var best := String(among[0]); var img: Image = tex.get_image() if tex != null else null
	if img != null:
		if img.is_compressed(): img.decompress()
		var w := img.get_width(); var h := img.get_height(); var sum := Vector3.ZERO; var n := 0
		for y in range(0 if upper else h * 3 / 4, h / 2 if upper else h, 2):
			for x in range(0, w, 2):
				var q := img.get_pixel(x, y)
				if q.a > 0.9 and q.get_luminance() > 0.12: sum += Vector3(q.r, q.g, q.b); n += 1
		if n > 0:
			sum /= n; var bd := 9.0
			for nm in among:
				var m := FxDraw.at(nm, 0.55); var d := (Vector3(m.r, m.g, m.b) - sum).length()
				if d < bd: bd = d; best = nm
	_prop_ramps[key] = best; return best

const LEAF_RAMPS := ["leaf", "leaf_dark", "leaf_blossom", "leaf_autumn", "leaf_red", "leaf_gold", "leaf_teal", "reed", "moss_fungal", "snow", "crystal_pink"]
const ROCK_RAMPS := ["stone", "stone_warm", "sandstone", "basalt", "slate", "coal", "rust", "copper", "gold", "crystal_blue", "crystal_violet", "crystal_pink", "salt", "obsidian", "ice", "snow", "magic_teal"]
func prop_fx(p: Dictionary, kind: String, gone: bool, from: Vector2) -> void:
	## 1.7.0: what gathering throws up, made of the thing itself: chips off a trunk and leaves out of its crown, rubble off a rock, a plant's own leaves.
	var pos := Vector2(p.tx * T + 8, p.ty * T + 8); var tex: Texture2D = p.node.texture if p.node and is_instance_valid(p.node) and p.node is Sprite2D else null; var side := pos.x < from.x
	var goods: bool = DB.props[p.id].has("goods")                       # 2.4.0: a stack of goods: boards and sacks, whatever was in it
	if kind in ["wood", "loot", "soot"] or (goods and not kind in ["stone", "coal", "ore", "crystal"]):
		FxSheet.play(fx_root, "chips", pos + Vector2(0, -4), "wood_light", {"flip": side})
		if tex != null and tex.get_height() > 36 and not goods:
			var lf := prop_ramp(String(p.id), tex, true, LEAF_RAMPS); FxSheet.play(fx_root, "leaves", pos + Vector2(0, -tex.get_height() * 0.45), lf, {"flip": side})
			if gone: _topple(p, tex, 1.0 if not side else -1.0, lf)
	elif kind in ["fiber", "berries", "frostberry", "woad", "marigold", "madder", "saffron", "mushroom", "glowcap", "pumpkin", "lotus", "wheat", "barley", "coconut", "chili", "yam", "starfruit", "pear", "food"]:
		FxSheet.play(fx_root, "leaves", pos + Vector2(0, -6), prop_ramp(String(p.id), tex, true, LEAF_RAMPS + ["petal_blue", "petal_red", "petal_yellow", "wheat", "berry"]), {"flip": side, "fps": 24.0})
	elif kind == "soul": FxSheet.play(fx_root, "soul", pos, "magic_teal")
	else:
		var rk := prop_ramp(String(p.id), tex, false, ROCK_RAMPS); FxSheet.play(fx_root, "rubble", pos + Vector2(0, -2), rk, {"flip": side}); FxSheet.play(fx_root, "burst", pos + Vector2(signf(from.x - pos.x) * 5.0, -9), "magic_gold", {"fps": 40.0})
		if gone: FxSheet.play(fx_root, "rubble", pos + Vector2(0, -8), rk, {"flip": not side, "wait": 0.03})
	if gone and solid_kind(kind): FxSheet.play(floor_fx, "dust", pos + Vector2(0, 3), FxDraw.ground_ramp(self, pos))

static func solid_kind(kind: String) -> bool: return kind in ["wood", "loot", "soot", "stone", "ore", "crystal", "coal", "mithril_ore", "adamant_ore", "salt", "sulphur"]
func _topple(p: Dictionary, tex: Texture2D, way: float, lf: String) -> void:
	## A felled tree goes over away from whoever felled it, and is gone in a burst of leaves where its crown comes down.
	var src: Sprite2D = p.node; var at := Vector2(p.tx * T + 8, p.ty * T + 12); var piv := Node2D.new(); piv.position = at; ents.add_child(piv)
	var sp := Sprite2D.new(); sp.texture = tex; sp.centered = false; sp.flip_h = src.flip_h; sp.modulate = src.modulate; sp.position = Vector2(-tex.get_width() / 2, -tex.get_height() + 2); piv.add_child(sp)
	var tw := piv.create_tween(); tw.tween_property(piv, "rotation", way * 1.42, 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		var c := at + Vector2(way * tex.get_height() * 0.7, 0); shake = maxf(shake, 1.6); Sfx.play("thud", 0.5, 0.2); FxSheet.play(floor_fx, "dust_big", c + Vector2(0, 4), FxDraw.ground_ramp(self, c)); FxSheet.play(fx_root, "leaves", c, lf); FxSheet.play(fx_root, "leaves", c + Vector2(-way * 14.0, -4), lf, {"flip": true}))
	tw.tween_property(sp, "modulate:a", 0.0, 0.16); tw.tween_callback(piv.queue_free)

func _damage_prop(i: int, p: Dictionary, shown := false) -> void:
	## shown: another player struck it. It shakes and wears down here as it does for them; what falls from it falls in their game.
	var m: Dictionary = DB.props[p.id]; var bite := 1 if shown else 1 + G.tool_grade()      # a better axe or pick takes more off with every blow
	i = p.ty * N + p.tx; var was := chip_stage(p) if m.has("chips") else 0      # (struck on one of the tiles beside its own)
	if not shown and String(p.id).begins_with("ore_") and glinting(i):    # 1.7.0: struck on the glint
		bite += 2; var gp := Vector2(p.tx * T + 8, p.ty * T); drop_item(String(m.harvest), gp + Vector2(randf_range(-6, 6), 8), {}, true); FxSheet.play(fx_root, "gleam", gp, "magic_gold", {"fps": 30.0}); Sfx.play("glint", 0.8); hitstop(0.05, 1.5)
	p.hp -= bite
	if not shown:
		for k_chop in bite: Net.chop(i)
	var kind: String = m.harvest; var broke: bool = m.has("goods"); Net.hushed += 1                      # (every game here plays the blow itself: Net.chop)
	if kind == "soul": Sfx.play("glint", 0.7)
	else: Sfx.play("chop" if kind in ["wood", "loot", "soot"] or (broke and not kind in ["stone", "coal", "ore", "crystal"]) else ("mine" if kind in ["stone", "ore", "crystal", "gilt_leaf", "prism_glass", "moonsilver", "starglass", "azurite", "sulphur", "coal", "lapis", "jet", "carmine", "mithril_ore", "adamant_ore", "salt"] else "rustle"), 0.7)
	if p.node and is_instance_valid(p.node):
		var n: Sprite2D = p.node; var tw := create_tween()
		tw.tween_property(n, "rotation", 0.09, 0.04); tw.tween_property(n, "rotation", -0.06, 0.06); tw.tween_property(n, "rotation", 0.0, 0.06)
	var pos := Vector2(p.tx * T + 8, p.ty * T + 6)
	prop_fx(p, kind, p.hp <= 0, player.position if player != null and not shown else pos + Vector2(-8, 0)); Net.hushed -= 1
	if m.has("chips") and p.hp > 0:
		for q in range(was, chip_stage(p)): _chip(i, p, shown)
		ledger("chips", i)[str(i)] = [int(G.state.day), int(p.hp)]
	if p.hp <= 0:
		for o in across(m): prop_at.erase(i + int(o)); solid[i + int(o)] = solid[i + int(o)] & ~2
		if m.has("chips"): ledger("chips", i).erase(str(i))
		p.alive = false; prop_at.erase(i); solid[i] = solid[i] & ~2; harvested[i] = NEVER if once.has(i) else int(G.state.day)
		take_away(p)
		if shown: return
		if m.has("chips"): _pocket(pos, kind)
		ledger("cut", i)[str(i)] = int(harvested[i])                         # kept with the shop, so it is gone for everyone until tomorrow
		if kind == "soul":                                             # 0.97.0: a soul jar. What the poachers took from a wild creature, free again: essence to make a card with
			var jb := biome_at(pos); var jg := G.essence_strength(G.level_of(jb), 2)
			drop_item("essence", pos + Vector2(0, -2), {"b": jb, "g": jg}); FxSheet.play(fx_root, "soul", pos, FxDraw.near_ramp(DB.ESSENCE_COL[jg])); Sfx.play("seal", 0.7)
			return
		if m.has("goods"): _stores(m, pos); return
		if kind == "loot":
			drop_item("gold", pos, {"n": randi_range(1, 2) * level_at(pos)})
			if kept.has(i):                                              # 1.7.0: a village's stores are worth breaking open: what its people have been hoarding
				var rg := region_here(pos); var store: Array = ["wood", "stone", "fiber", String(DB.props[DB.ORE_NODE[rg]].harvest), String(DB.PIGMENT_TIER[mini(2, rg)][randi() % 4])]
				for q in randi_range(2, 3): drop_item(store[randi() % store.size()], pos + Vector2(randf_range(-8, 8), randf_range(-2, 8)))
			if randf() < 0.25: drop_item(["potion", "berries", "paper", "soot", "food", "dust"][randi() % 6], pos)
			return
		## 0.87.0: food you pick (a pumpkin, a mushroom, a handful of berries, an ear of wheat) is one of it: no more, and no tool shakes more loose; a tuft of grass gives one fiber.
		var picked: bool = DB.CROPS.has(kind) or kind in ["berries", "mushroom", "glowcap", "lotus", "frostberry", "pear"] or int(m.hp) <= 1
		var lode := String(p.id).begins_with("ore_")                       # 0.91.0: an ore node gives its own material, two or three of it
		var n := (1 if picked else (randi_range(1, 2) if kind in ["wood", "stone", "fiber"] else ((3 if randf() < 0.3 else 2) if DB.PIGMENT.has(kind) or lode else (2 if randf() < 0.3 else 1)))) * (2 if G.has_relic("autumn") else 1)      # an ink plant gives two or three
		if not picked and (kind in ["wood", "stone", "fiber"] or DB.PIGMENT.has(kind)): n += (level_at(pos) - 1) / 3        # the further from home, the more there is in everything
		if not picked and randf() < DB.TOOL_YIELD * G.tool_grade(): n += 1        # and a better axe or pick shakes one more piece loose now and then
		if m.has("yields"): n = int(m.yields) + randi_range(0, 1) + (level_at(pos) - 1) / 3 + (1 if randf() < DB.TOOL_YIELD * G.tool_grade() else 0)      # 1.18.0: a crag, a thicket, a fallen giant: more of it than a stone or a bush has
		elif m.has("picks"): n = int(m.picks) * (2 if G.has_relic("autumn") else 1)      # 1.20.0: a clump of plants gives what the single ones that stood there gave
		elif kind == "wood" and not picked: n += 1                         # 1.10.0: every tree can be felled now, so each gives a little, not an armful
		G.state.stats["gathered"] = int(G.state.stats.get("gathered", 0)) + 1
		if garden_of.has(i): n = maxi(1, n - 1)                            # a garden has many plants in it
		var mg := int(p.get("magic", 0))
		if mg > 0:                                                         # an enchanted one gives several times as much (1.5.0: a tree too; there are no magic logs)
			n *= int(DB.NODE_MORE[mg])
			fx("sparkle", 8, pos + Vector2(0, -8), 0, DB.AURA_COL[mg], 16.0); Sfx.play("seal", 0.6)
		for j in n: drop_item(kind, pos + Vector2(randf_range(-8, 8), randf_range(-4, 8)), {}, lode)
		if kind == "wood" and randf() < 0.15: drop_item("fiber", pos)
		if kind == "fiber" and region_here(pos) > 0:
			for q_t in int(m.get("picks", 1)): if randf() < DB.THREAD_CHANCE: drop_item(String(DB.REGION_THREAD[region_here(pos)]), pos)      # 0.80.0: the region's own thread
		if kind == "stone" and randf() < 0.08: drop_item("ore", pos)
		if dig != null and dig.on(): dig.build.seed_from(kind, String(p.id), pos)
		var here: String = String(zone.get("biome", "")) if not zone.is_empty() and String(zone.get("biome", "")) != "" else biome_at(pos)
		if not zone.is_empty() and String(zone.get("kind", "")) in ["delve", "dig"]: here = "cave"      # underground, rock is rock: coal, whichever island lies above
		var extra: Array = DB.NODE_EXTRA.get(kind, {}).get(here, [])                # what this island's trees and rocks give besides
		if not extra.is_empty() and randf() < float(extra[1]): drop_item(String(extra[0]), pos)

# ------------------------------------------------------------------ spawning
func _spawn_tick() -> void:
	creatures = creatures.filter(func(c): return is_instance_valid(c))
	_lurk_sweep()
	for c in creatures:
		if not c.puppet and prey_of(c.position, true).position.distance_to(c.position) > 640.0 and c.state != Creature.S_TAMING and not c.inst.get("boss", false): c.queue_free()
	if Net.on and not Net.mine(): return                             # another game runs this place: what lives here is theirs to bring
	quiet = quiet.filter(func(q): return float(q.t) > 0.0)
	for q in quiet: q.t = float(q.t) - 0.5
	var been: Array = []; var all_here := players_here(); all_here.shuffle()
	for pl in all_here:                                               # 1.21.0: heroes who keep together meet as much as one alone would. (It went once for each of them: with four of you a party that fell was made up for four times as fast.) Whoever goes off on their own has things come in round them
		if not is_instance_valid(pl) or been.any(func(o): return o.position.distance_to(pl.position) < 520.0): continue
		been.append(pl); _spawn_near(pl, is_quiet(pl.position))

const QUIET := [8.0, 13.0, 17.0, 20.0]      # 1.21.0: for this many seconds after an enemy falls out in the open, no new party comes in round there: longer the more of you there are, for the faster they fall
var quiet: Array = []               # {at, t}
func hushed_by(pos: Vector2) -> void:
	var t: float = QUIET[mini(crowd(), QUIET.size()) - 1]
	for q in quiet:
		if (q.at as Vector2).distance_to(pos) < 110.0: q.t = t; return
	quiet.append({"at": pos, "t": t})
func is_quiet(pos: Vector2) -> bool: return quiet.any(func(q): return float(q.t) > 0.0 and (q.at as Vector2).distance_to(pos) < 430.0)
func took_over() -> void:
	## 1.21.0: this game runs this place from now on, as someone else's did until now. What is here already is not brought in a second time: the guards of a
	## dungeon's chambers, a village's people, a boss. (A chamber used to be filled again on top of whoever was still in it.)
	var tags := {}; var rooms := {}
	for c in creatures:
		if not is_instance_valid(c) or c.state == Creature.S_DEAD: continue
		if String(c.inst.get("tag", "")) != "": tags[String(c.inst.tag)] = true
		if c.inst.has("room"): rooms[int(c.inst.room)] = int(rooms.get(int(c.inst.room), 0)) + 1
	for p in (pois if zone.is_empty() else zone.pois):
		var pos := Vector2(p.tx * T + 8, p.ty * T + 12)
		match String(p.kind):
			"room":
				var n := int(rooms.get(int(p.i), 0))
				if n > 0 and p.get("done", false) and int(p.get("n", 0)) - int(p.get("k", 0)) == n: continue      # as this game left it
				p["done"] = n > 0
				if n > 0: p["k"] = 0; p["n"] = n
			"outpost": p["out"] = poi_day("o%d" % p.id) >= int(G.state.day) and _near_any(pos, float(maxi(int(p.hw), int(p.hh))) * T + 760.0)
			"hold": p["out"] = poi_day("h%d" % p.id) >= int(G.state.day) and _near_any(pos, 700.0)
			"arena": p["out"] = tags.has("isle_" + String(p.biome))
			"den": p["out"] = tags.has("k%s" % str(p.id))
			"rare":
				var beast := BossBook.lair(String(p.get("biome", "")), String(p.get("lair", p.get("name", ""))))
				p["out"] = tags.has(BossBook.tag_of(beast)) if beast != "" else tags.has("rare%s" % str(p.id))

func _spawn_near(player: Node2D, rest := false) -> void:
	## New creatures come in out of sight of one tamer. (Named as it is so the rest of this reads as it did when there was only one.) rest: no party that hunts,
	## for now: something has just been fought here (QUIET).
	if not zone.is_empty(): return                                   # underground, who is there is set by the place: a dungeon's chambers, the Vault's rooms
	var near: Array = creatures.filter(func(c): return is_instance_valid(c) and c.position.distance_to(player.position) < 660.0)      # 1.21.0: the limits below are for what is round these heroes, however many of them stand together (there was room for a party more for each of you)
	if near.size() >= 26 or creatures.size() >= 26 + 14 * (crowd() - 1) or not DB.BIOMES.has(isle_at(player.position)): return
	var ang := randf() * TAU; var pos = player.position + Vector2.RIGHT.rotated(ang) * randf_range(330.0, 440.0)
	if pos.y > (OH - 2) * T or not free_at(pos, 8.0): return
	var t := tile_of(pos)
	if ground_at(t) == gi.path or town.near_any_town(t, 18): return
	var foes := 0; var parties := {}
	for c in near:
		if c.is_foe: foes += 1; parties[int(c.inst.get("party", 0))] = true
	var b := biome_at(pos); var stray := G.wild_foe(b) if not rest else ""
	if _camp_near(pos, 420.0): return                                # nothing wanders in round the camp: who stands there is its garrison
	var danger := int(G.biome_level.get(b, 1)); var pack := more((2 if danger <= 2 else randi_range(2, 3)) + (1 if danger >= 6 else 0))      # 0.48.0: smaller parties, and fewer of them (was 2 to 3, and 4 from the fifth zone)
	var hh := {}                                                      # a hunting ground laid by hand decides who is met there
	for h in haunts:
		if (h.pos as Vector2).distance_to(pos) < float(h.r): hh = h; break
	var safe := safe_ground(pos, 6.0)                                 # (a party stands a few tiles round the place it comes in at)
	if hh.get("calm", false) or safe: stray = ""                       # a quiet place, or the ground outside the city: nothing hunts here
	elif not hh.is_empty():
		if not rest and parties.size() < 2 and foes <= more(10) and randf() < 0.45:
			var kind := G.zone_foe(b, String(hh.get("foe", "mA"))); var nn: Array = hh.get("n", [2, 3]); var party_h := 1 + randi() % 1000000
			var many := more(maxi(2, randi_range(int(nn[0]), int(nn[1])) - 1));      # one fewer than the plan says (0.48.0)
			var wide := 30.0 + 3.0 * many; var made_h: Array = []
			for i in many:
				var hp_pos = pos + Vector2(randf_range(-wide, wide), randf_range(-wide, wide)) * (1 if i > 0 else 0)
				if free_at(hp_pos, 8.0):
					var hi := G.make_inst(kind, G.level_of(b) + int(hh.get("up", 0)) + (1 if i == 0 else 0), 1.0); hi.v = 0; hi.mods = ["elder"] if (hh.get("elder", false) or i == 0) else []; hi["party"] = party_h; made_h.append(spawn_creature(hi, hp_pos))
			group_plan(made_h, pos, b, player)
			return
		stray = ""                                                    # and nothing else hunts there: the open country's parties keep out of it
	if parties.size() < 4 and foes <= more(10) and stray != "" and randf() < 0.3:      # 0.97.0: the zone's own folk hold the country now: more of their parties, and closer together      # open country is hunted: up to three parties in reach of you at a time, and more come as those fall                 # the overland is for walking and gathering. What hunts it hunts together: one party at a time, two or three strong (four on the worse islands), and
		var party_id := 1 + randi() % 1000000; var greater := G.zone_foe(b, "mB"); var lead_big: bool = int(DB.species[greater].tier) < 3 and randf() < (0.15 if danger <= 2 else 0.35)
		if randf() < 0.6 and G.zone_foe(b, "f1") != "":                  # 0.97.0: most parties out in the open are the zone's poachers, a second-rank one leading
			stray = G.zone_foe(b, "f1"); greater = G.zone_foe(b, "f2"); lead_big = greater != stray      # the first of them is the one to watch: an old one, a level up, or one of the island's greater monsters
		var made: Array = []
		for i in pack:
			var sp_pos = pos + Vector2(randf_range(-26, 26), randf_range(-26, 26)) * (1 if i > 0 else 0) * (1.0 + 0.1 * pack)
			if free_at(sp_pos, 8.0):
				var si := G.make_inst(greater if i == 0 and lead_big else stray, G.level_of(b) + (1 if i == 0 and danger >= 3 else 0), 1.0); si.v = 0; si.mods = ["elder"] if i == 0 and not lead_big and danger >= 3 else []; si["party"] = party_id; made.append(spawn_creature(si, sp_pos))
		group_plan(made, pos, b, player)
		return
	if near.size() - foes >= more(3): return                            # 0.97.0: the wild creatures that are left are few, a herd or two in reach: the rest of the room is for those who hunt them
	var sp := G.roll_species(b)
	if safe and String(DB.species[sp].get("temper", "")) == "hostile": return
	if String(DB.species[sp].get("temper", "")) == "hostile":      # of the creatures that attack on sight, no more than two in reach of one tamer at a time (0.48.0)
		var fierce := 0
		for c in near:
			if not c.is_foe and String(c.sp.get("temper", "")) == "hostile": fierce += 1
		if fierce >= 2: return
	var luck := G.luck_bonus() * (1.0 + (0.5 if G.is_night() else 0.0) + (0.6 if b == "crystal" else 0.0) + (0.35 if weather != "clear" else 0.0))
	var s = DB.species[sp]; var n := 1
	if int(s.tier) <= 2 and randf() < 0.45: n = 2                       # 0.97.0: a pair at most, where there were herds of three
	n = mini(n, more(3) - (near.size() - foes))                    # and never past the few the zone keeps
	for i in n:
		var p = pos + Vector2(randf_range(-26, 26), randf_range(-26, 26)) * (1 if i > 0 else 0)
		if free_at(p, 8.0):
			var wi := G.wild_inst(sp, G.level_of(b), luck)
			if safe: (wi.mods as Array).erase("feral")                 # nor one that has gone wild
			spawn_creature(wi, p)

# ---- 1.1.0: smarter groups. A party that comes into the open country is one of four things: a hunting party as before, a patrol walking a round, an
# ambush lying in tall grass, or a party with a lookout posted apart from it. (Creature has what each of them does.)
const GROUP_ODDS := {"patrol": 0.40, "ambush": 0.22, "lookout": 0.05}      # the rest hunt as they always did
var horn_rest := 0.0               # 1.7.0: after a lookout is met, no wandering party posts another for ten minutes (the clock it is compared with is Time)
var group_force := ""               # for the tests and the screenshots: every party is this
var lurk_patches: Array = []
func group_plan(made: Array, pos: Vector2, b: String, pl: Node2D) -> String:
	made = made.filter(func(c): return c != null and is_instance_valid(c) and not c.puppet)
	if made.is_empty() or (Net.on and not Net.mine()): return ""
	var r := randf(); var kind := group_force
	if kind == "":
		kind = "patrol" if r < float(GROUP_ODDS.patrol) else ("ambush" if r < float(GROUP_ODDS.patrol) + float(GROUP_ODDS.ambush) else ("lookout" if r < float(GROUP_ODDS.patrol) + float(GROUP_ODDS.ambush) + float(GROUP_ODDS.lookout) else "hunt"))
	if kind == "ambush" and (made.any(func(c): return c.fly) or int(G.biome_level.get(b, 1)) < 2 and group_force == ""): kind = "patrol"      # nothing that flies lies in grass; and Greenmeadow is spared
	if kind == "lookout" and (made.size() < 2 or not made.any(func(c): return c.can_horn()) or (group_force == "" and Time.get_ticks_msec() / 1000.0 < horn_rest)): kind = "patrol"      # 1.7.0: a beast has no horn; and it is a rare thing out in the open
	match kind:
		"patrol":
			var route := patrol_route(pos)
			if route.size() < 3: return "hunt"
			made[0].route = route; made[0].home = route[0]
			for i in range(1, made.size()): made[i].lead = made[0]; made[i].form_off = Vector2(13.0 * ((i + 1) / 2) + 2.0, (7.0 if i % 2 == 1 else -7.0) * (1 if i > 0 else 0))
		"ambush":
			var patch := LurkPatch.make(self, pos, b); lurk_patches.append(patch)
			for i in made.size(): made[i].position = pos + Vector2((i - (made.size() - 1) / 2.0) * 13.0, (i % 2) * 5.0 - 2.0); made[i].home = made[i].position; made[i].hide_in(patch)
		"lookout":
			var able: Array = made.filter(func(c): return c.can_horn()); var lk: Creature = able[-1]; horn_rest = Time.get_ticks_msec() / 1000.0 + 600.0; var to_pl: Vector2 = (pl.position - pos).normalized()
			for tries in 12:
				var lp := pos + to_pl.rotated(randf_range(-0.9, 0.9)) * randf_range(64.0, 96.0)
				if free_at(lp, 8.0): lk.position = lp; break
			lk.lookout = true; lk.home = lk.position; lk.roam = 0.0; lk.resident = true
			for c in made:
				if c != lk: c.roam = 34.0; c.resident = true; c.home = c.position
	return kind

func patrol_route(pos: Vector2) -> Array:
	## A round for a patrol to walk: four to six open spots about a middle, joined by open ground. Empty if the country here is too broken for one.
	var out: Array = [pos]; var n := randi_range(4, 6); var a0 := randf() * TAU; var mid := pos + Vector2.RIGHT.rotated(a0) * 120.0; var turn := 1.0 if randf() < 0.5 else -1.0
	for i in range(1, n):
		var a := a0 + PI + turn * TAU * float(i) / n
		for tries in 16:
			var p := mid + Vector2(cos(a) * randf_range(70.0, 150.0), sin(a) * randf_range(45.0, 95.0))
			if free_at(p, 8.0) and ground_at(tile_of(p)) != gi.water and not town.near_any_town(tile_of(p), 14) and not safe_ground(p) and _walk_clear(out[-1], p): out.append(p); break
	return out if out.size() >= 3 else []
func _walk_clear(a: Vector2, b: Vector2) -> bool:
	var n := int(a.distance_to(b) / 12.0) + 1
	for i in range(1, n):
		if not free_at(a.lerp(b, float(i) / n), 6.0): return false
	return true

func alarm(c: Creature) -> void:
	## 1.1.0: a lookout has blown its horn. Every enemy in earshot comes, hidden ones too, and above ground a few more come in from out of sight.
	var here := c.position; var woke := 0
	for o in creatures:
		if is_instance_valid(o) and o != c and o.state != Creature.S_DEAD and (o.is_foe or o.temper == "hostile") and not o.is_boss and not o.aggro and o.position.distance_to(here) < 380.0:
			o.aggro = true; o.show_bar = 3.0; woke += 1
			if o.state in [Creature.S_IDLE, Creature.S_WANDER]: o.state = Creature.S_CHASE
	c.aggro = true; shake = max(shake, 2.0)
	for i in 3: fx("ring", 5, here + Vector2(0, -12), 0, Color("ffd24a"), 30.0 + 22.0 * i, 1.6)
	if zone.is_empty() and (not Net.on or Net.mine()):
		var b := biome_at(here); var id := G.zone_foe(b, "f1"); var pl = prey_of(here); var more_n := more(2); var party := int(c.inst.get("party", 1 + randi() % 1000000))
		if id == "": id = G.wild_foe(b)
		for i in more_n:
			if id == "": break
			for tries in 14:
				var p: Vector2 = pl.position + (here - pl.position).normalized().rotated(randf_range(-1.1, 1.1)) * randf_range(250.0, 320.0)
				if free_at(p, 8.0):
					var inst := G.make_inst(id, G.level_of(b), 1.0); inst.v = 0; inst.mods = []; inst["party"] = party
					var rc := spawn_creature(inst, p); rc.aggro = true; rc.state = Creature.S_CHASE; woke += 1; break
	G.toast.emit("The alarm went off. More enemies are coming." if woke > 0 else "The horn blows, but no one comes.", "paw")
	G.state.stats["alarms"] = int(G.state.stats.get("alarms", 0)) + 1

func net_lurk(list: Array) -> void:
	## 1.9.0: the ambushes' cover in a place another game runs: the same patches, in the same spots.
	for lp in lurk_patches.duplicate():
		if not list.any(func(g): return (g[0] as Vector2).distance_to(lp.at) < 2.0): lp.free_all(); lurk_patches.erase(lp)
	for g in list:
		if not lurk_patches.any(func(lp): return (g[0] as Vector2).distance_to(lp.at) < 2.0): lurk_patches.append(LurkPatch.again(self, g[0], g[1]))

func _lurk_sweep() -> void:
	## A patch of tall grass with no one left lying in it is let go once it is well out of sight.
	if Net.on and not Net.mine(): return
	for lp in lurk_patches.duplicate():
		if creatures.any(func(c): return is_instance_valid(c) and c.lurk_grass == lp and c.lurk): continue
		if not _near_any(lp.at, 520.0): lp.free_all(); lurk_patches.erase(lp)

func spawn_creature(inst: Dictionary, pos: Vector2) -> Creature:
	if not inst.has("crowd"): inst["crowd"] = crowd()                # how many tamers it is built for: everyone in the place as it appears (Creature._ready gives it the health)
	var c = Creature.new(); c.world = self; c.inst = inst; c.position = pos
	if Net.on and not Net.mine():                                    # playing together, in a place another game runs: that game is asked to bring it. What is handed back here never enters the world
		Net.ask_spawn(inst, pos); c.puppet = true; c.queue_free(); return c
	ents.add_child(c); creatures.append(c); return c

var crowd_as := 0                   # for the tests: count this many tamers here, whoever is
func crowd() -> int:
	## How many tamers the enemies of this place are counted and built for: everyone in it. Above ground a place is a zone; below, one dungeon or cave.
	return clampi(crowd_as if crowd_as > 0 else players_here().size(), 1, 6)
func more(n: int) -> int:
	## How many of something there are when more than one tamer is here: half as many again for each after the first (DB.CROWD).
	return n + int(round(float(n) * float(DB.CROWD.n) * (crowd() - 1)))

func players_here() -> Array:
	## Every tamer in this place: this game's own, and whoever else is playing here.
	var out := [player]
	if Net.on:
		for id in Net.here():
			var n = Net.peers[id].get("node")
			if is_instance_valid(n): out.append(n)
	return out

var decoys: Array = []
func prey_of(pos: Vector2, real := false):
	## The tamer a creature at pos goes for: the nearest one still standing.
	for d in decoys:                                                  # 1.9.0: a scarecrow left near it is what it goes for
		if is_instance_valid(d) and not real and not d.dead and d.position.distance_to(pos) < 130.0: return d
	var best = player; var bd := INF
	if not Net.on: return best
	for p in players_here():
		var d: float = p.position.distance_to(pos)
		if not p.dead and d < bd: bd = d; best = p
	return best

const WEATHER_SLOT := 240.0         # 0.92.0: the weather holds for this many seconds of the clock
func _roll_weather() -> void:
	## Weather is local colour with one real effect: rarer forms come out in bad weather.
	## 0.92.0: worked out from the clock and the zone, not rolled at random, so everyone playing together has the same sky and the same light.
	var slot := int(float(G.state.time) / WEATHER_SLOT); weather_t = WEATHER_SLOT - fmod(float(G.state.time), WEATHER_SLOT) + 0.25
	var b := biome_at(player.position); var wr := RandomNumberGenerator.new(); wr.seed = hash([LAND_SEED, slot, b, 7717]); var r := wr.randf()
	var bad: String = {"tundra": "snow", "volcanic": "ash", "desert": "dust", "barrens": "dust", "fungal": "spores", "autumn": "leaves", "crystal": "motes"}.get(b, "rain")
	var was := weather; weather = "clear" if r < 0.55 else ("fog" if r < 0.68 else bad)

func spawn_spar(pos: Vector2) -> void:
	for c in creatures:
		if is_instance_valid(c) and c.spar: c.queue_free()
	var c = spawn_creature({"sp": "pasture_ram", "v": 0, "mods": [], "lvl": 1, "spar": true}, pos); c.home = pos
	G.tip("spar", "Hold right mouse to block. Tap it just before a hit to parry." if String(Arsenal.now().special) == "guard" else String(Arsenal.now().desc))

func _tell_all(text: String, icon: String) -> void:
	## Something to tell everyone who is here, from the game that runs the place.
	Net.air_on(Net.WORLD); G.toast.emit(text, icon); Net.air_off()
func _warm(p: Dictionary) -> void:
	## 1.28.0: you are getting near a boss: its pictures are fetched before it is there.
	var b := String(p.get("biome", ""))
	match String(p.kind):
		"arena", "dboss": Clay.warm(String(DB.ISLE_BOSS.get(b, "")))
		"rare": if BossBook.lair(b, String(p.get("lair", p.get("name", "")))) != "": Clay.warm("beasts/" + b)
		"outpost": Clay.warm("chiefs/" + String(p.get("key", "")))
		"bossroom": Clay.warm(cave_boss())
func cave_boss() -> String:
	## Who is at the bottom of this one. (The zones' own bosses stay in their zones.)
	var ids: Array = DB.by_biome["boss"].filter(func(x): return x != "boss_final" and not DB.ISLE_BOSS.values().has(x)); return "boss_final" if zone.get("vault", false) else String(ids[int(zone.poi) % ids.size()])
func spawn_boss(sp: String, lvl: int, pos: Vector2, tag: String) -> Creature:
	var inst := {"sp": sp, "v": max(2, G.roll_variant(4.0)), "mods": ["elder"] if DB.species[sp].boss else ["giant", "elder"], "lvl": lvl, "boss": true, "tag": tag}
	if tag.begins_with("isle_"): inst["look"] = 0
	if tag.begins_with("beast_") and Clay.has("beasts/" + tag.trim_prefix("beast_")): inst["art"] = "beasts/" + tag.trim_prefix("beast_")      # 1.7.0: each great beast its own drawing
	boss = spawn_creature(inst, pos); give_fight(boss, pos); var was_src := Sfx.src; Sfx.src = pos; Net.air_on(Net.WORLD); Sfx.play("boom", 0.8); shake = 4.0; Net.air_off(); Sfx.src = was_src; return boss
func give_fight(who: Creature, at: Vector2) -> void:
	## 1.7.0: one of the thirty-six (BossBook) fights by a script of its own, on the ground round this spot.
	var id := BossBook.by_tag(String(who.inst.get("tag", "")))
	if id == "" or who.puppet: return
	var pg := BossBook.page(id)
	if zone.has("boss_rx"): pg["rx"] = float(zone.boss_rx); pg["ry"] = float(zone.boss_ry)
	who.inst["title"] = String(pg.name); who.fight = BossFight.make(who, self, pg, at)

# ------------------------------------------------------------------ landmarks
func poi_day(key: String) -> int: return int(G.state.poi.get(key, -99))
func route_goal(isle: String) -> Dictionary:
	## Where an island's road leads next, as {"t": tile, "text": what to do there}: the camp at the mouth of its dungeon, until the boss at the bottom is beaten. Empty once the road is done.
	if not DB.ISLE_BOSS.has(isle): return {}
	if (G.state.get("routes", []) as Array).has(isle):                # the boss is beaten: the road leads on through the pass, until you have walked it
		var nz := next_zone(isle)
		if nz == "" or G.town(nz).found: return {}
		var k := order.find(isle); var pb := pass_tile(k); var on := String(DB.BIOME[nz].name)      # 1.14.0: what stands along the border, and the tool that gets you through it
		var bank := Vector2(pb.x, pb.y + (barrier_half(k, float(pb.x)) if BARRIER.has(k) else BorderLand.HALF) + 3.0)
		if not Travel.mine(nz): return {"t": bank, "text": "Win the %s at %s" % [Travel.name_of(nz), ToolDuel.place().replace("The ", "the ")], "short": "On to %s" % on}
		return {"t": bank, "text": "Go north through %s into %s" % [String(Travel.TOOLS[nz].what), on], "short": "On to %s" % on}
	var m := mouth_of(isle)
	if m.is_empty():                                                 # 0.68.0: an optional boss: the road leads to its ground, once you are a match for it; before that, to where its zone's enemies hunt
		if int(G.state.player.level) < G.rec_level(G.level_of(isle)) + 2:
			var best := {}; var bd := 1e12
			for h in haunts:
				if String(h.biome) != isle or h.get("calm", false): continue
				var dd: float = (h.pos as Vector2).distance_squared_to(Vector2(centers[isle]) * 16.0)
				if dd < bd: bd = dd; best = h
			if not best.is_empty(): return {"t": (best.pos as Vector2) / 16.0, "text": "Hunt the enemies of %s" % String(DB.BIOME[isle].name), "short": "Enemies"}
		for ap in pois:
			if ap.kind == "arena" and String(ap.biome) == isle: return {"t": Vector2(ap.tx, ap.ty + 12), "text": "Beat %s in its arena" % String(DB.ISLE_BOSS_NAME[isle]), "short": "Beat %s" % String(DB.ISLE_BOSS_NAME[isle])}
		return {}
	## "short" is the same in a few words, for the mark on the chart.
	if not G.state.poi.has("lead_" + isle): return {"t": Vector2(m.tx, m.ty), "text": "Fight through %s to its leader" % String(DB.DUNGEON[isle].name), "short": "Beat %s" % String(DB.species[G.zone_foe(isle, "f3")].name)}
	return {"t": Vector2(m.tx, m.ty), "text": "Beat %s at the end of %s" % [String(DB.ISLE_BOSS_NAME[isle]), String(DB.DUNGEON[isle].name)], "short": "Beat %s" % String(DB.ISLE_BOSS_NAME[isle])}

func places_in(isle: String) -> int: return pois.filter(func(p): return p.kind == "sight" and String(p.get("biome", "")) == isle and String(p.get("name", "")) != "").size()
func places_found(isle: String) -> int: return pois.filter(func(p): return p.kind == "sight" and String(p.get("biome", "")) == isle and String(p.get("name", "")) != "" and G.state.poi.has("f%d" % int(p.id))).size()
func mouth_of(isle: String) -> Dictionary:
	## The way into a zone's dungeon.
	for p in pois:
		if p.kind == "mouth" and String(p.biome) == isle: return p
	return {}

func _camp_near(pos: Vector2, r: float) -> bool:
	for p in pois:
		if p.kind == "hold" and Vector2(p.tx * T + 8, p.ty * T + 12).distance_to(pos) < r: return true
		if p.kind == "outpost" and Vector2(p.tx * T + 8, p.ty * T + 8).distance_to(pos) < float(maxi(int(p.hw), int(p.hh))) * T + 260.0: return true      # 0.97.0: nor round an outpost
	return false

func _near_any(pos: Vector2, r: float) -> bool:
	## True if any tamer in this place is within r of a spot. What a place does when someone comes close, it does for whoever comes.
	for pl in players_here():
		if is_instance_valid(pl) and pl.position.distance_to(pos) < r: return true
	return false

func open_passes() -> Array:
	var out := []
	for p in passes:
		if not p.get("shut", false): out.append(int(p.k))
	return out

func pass_open(k: int, say := false, tell := true) -> void:
	## The gate in ridge k comes down: the way from zone k to the next stands open, for everyone here.
	if k < 0 or k >= passes.size() or not passes[k].get("shut", false): return
	var p: Dictionary = passes[k]; p["shut"] = false
	for t in p.tiles:
		var i := int(t.y) * N + int(t.x); solid_extra.erase(i)
		if cgen[(int(t.y) >> 4) * CW + (int(t.x) >> 4)] == 1: solid[i] = solid[i] & ~4
	if p.has("id") and live.has(p.id): _poi_free(p.id)
	if say: G.news.emit("The pass to %s is open." % String(DB.BIOME[order[k + 1]].name), "map"); Sfx.play("ui_open", 0.8)
	if tell: Net.passes_tell(open_passes())

var barrier_thing := {}             # 1.5.0: the prompt at the bank of a barrier you are standing by
func _barrier_tick() -> void:
	## Standing at the edge of a region's barrier, with no way over it here: say what it is and what gets you over, and let you build it.
	var want := {}
	if zone.is_empty() and player != null:
		var tt := tile_of(player.position)
		for k in BARRIER:
			if absi(tt.y - zone_y0(k)) > 40: continue
			var ry := ridge_y(k, float(tt.x)); var hw := barrier_half(k, float(tt.x)); var dy := float(tt.y) - ry
			if absf(dy) <= hw or absf(dy) > hw + 4.5 or crossed(k, tt.x): continue
			var spot := Vector2(tt.x * T + 8, (ry + signf(dy) * (hw + 1.2)) * T)
			want = {"pos": spot, "r": 44.0, "text": barrier_text(k), "cb": _use_barrier.bind(k, tt.x), "barrier": k}
		var kb: int = border.near(player.position) if border != null else -1      # 1.14.0: and at the edge of a border you have no tool for
		if kb >= 0:
			var zb := Travel.tool_at(kb); var eb := BorderLand.edge(self, kb, player.position.x)
			if not Travel.mine(zb) and player.position.y - eb > -3.0 and player.position.y - eb < 46.0: want = {"pos": Vector2(player.position.x, eb - 6.0), "r": 60.0, "text": String(Travel.TOOLS[zb].what).trim_prefix("the "), "cb": func(): G.toast.emit(Travel.need_line(zb), "lock"); Sfx.play("error"), "barrier": kb}
	if not barrier_thing.is_empty(): town.things.erase(barrier_thing); barrier_thing = {}
	if not want.is_empty(): barrier_thing = want; town.things.append(want)
func barrier_text(k: int) -> String:
	var z := String(Travel.BUILDS[k])
	return String(Travel.TOOLS[z].verb) if Travel.mine(z) else String(Travel.TOOLS[z].what).trim_prefix("the ").capitalize()
func _use_barrier(k: int, x: int) -> void:
	var z := String(Travel.BUILDS[k])
	if not G.build_crossing(k, x): G.toast.emit(Travel.need_line(z), "lock"); Sfx.play("error"); return
	lay_crossing(k, x)
	G.toast.emit("%s. It stays there permanently." % String(Travel.TOOLS[z].built), "map"); Sfx.play("build"); Sfx.play("confirm", 0.7)
	fx("sparkle", 14, Vector2(x * T + 8, ridge_y(k, float(x)) * T), 0, Color("f6ecd2"), 30.0)
	_barrier_tick()
func lay_crossing(k: int, x: int) -> void:
	## Puts a way built over barrier k into the ground that is already laid, and draws it again. (Ground laid later reads G.state.crossings.)
	var hw := barrier_half(k, float(x)) + 1.0; var ry := ridge_y(k, float(x)); var y0 := int(floor(ry - hw)) - 1; var y1 := int(ceil(ry + hw)) + 1
	for y in range(y0, y1 + 1):
		for xx in range(x - 1, x + 2):
			if xx < 0 or xx >= N or y < 0 or y >= OH: continue
			if cgen[(y >> 4) * CW + (xx >> 4)] != 1: continue
			if absf(y - ridge_y(k, float(xx))) > barrier_half(k, float(xx)): continue      # only the barrier itself: the banks keep what was laid on them
			var i := y * N + xx; var g := _tile(xx, y); ground[i] = g
			solid[i] = 1 if (g == gi.water or g == gi.lava) else (5 if rock_ids.has(g) else 0)      # as the ground was first laid: built over, it is open; taken away (a test), it shuts again
	rebake(Rect2i(x - 2, y0 - 1, 5, y1 - y0 + 3))

func _poi_tick() -> void:
	var list: Array = pois if zone.is_empty() else zone.pois
	_barrier_tick(); Scenes.tick(self); Landing.tick(self)
	var pp := player.position
	pass_t -= 0.35
	if pass_t <= 0.0: pass_t = 6.0; Net.passes_tell(open_passes())  # said again every few seconds, so whoever joins late hears it
	if zone.is_empty():                                              # setting foot in a zone is what makes it known to you
		var here := isle_at(pp)
		if DB.BIOMES.has(here) and not G.town(here).found: G.town(here).found = true; G.flag("travel"); G.changed.emit()
	for p in list:
		var pos := Vector2(p.tx * T + 8, p.ty * T + 12); var d := pos.distance_to(pp); var id = p.id
		var far := float(p.get("reach", 460.0))
		if d < far and not live.has(id): _poi_spawn(p, pos)
		elif d > far + 180.0 and live.has(id): _poi_free(id)
		if d < 150.0 and zone.is_empty() and not G.state.poi.has("f%d" % p.id) and p.kind != "chest": G.state.poi["f%d" % p.id] = 1
		if p.kind == "sight" and String(p.get("name", "")) != "" and zone.is_empty() and pos.distance_to(player.position) < 150.0 and not (G.state.player.get("places", []) as Array).has(int(p.id)):      # 0.79.0: each player hears a place's name once, and has the experience for it, whoever found it first
			if not G.state.player.has("places"): G.state.player["places"] = []
			G.state.player.places.append(int(p.id))
			if true:      # 0.78.0: a place with a name: it is said the first time you come to it, and that is worth a little
				var px_n: int = int(DB.PLACE_XP) * maxi(1, G.level_of(String(p.biome))); G.add_xp(px_n); G.state.stats["places"] = int(G.state.stats.get("places", 0)) + 1
				hud.place(String(p.name), String(DB.LORE[String(p.name)]) if DB.LORE.has(String(p.name)) else ("%d of %d places in %s" % [places_found(String(p.biome)), places_in(String(p.biome)), String(DB.BIOME[String(p.biome)].name)]))      # 0.84.0: a landmark says what it is; Sfx.play("reward", 0.35)
		if d < 760.0 and p.kind in ["arena", "rare", "outpost", "dboss", "bossroom"]: _warm(p)
		if p.kind == "arena" and zone.is_empty() and (not Net.on or Net.mine()):      # 0.68.0: an optional boss on its own ground. It is there unless it was beaten in the last three days
			var ab := String(p.biome)
			if _near_any(pos, 230.0) and not p.get("out", false) and poi_day("isle_" + ab) + 3 <= int(G.state.day) and (boss == null or not is_instance_valid(boss)):
				p["out"] = true; spawn_boss(String(DB.ISLE_BOSS[ab]), G.level_of(ab) + 2, pos, "isle_" + ab); _tell_all("%s appears!" % String(DB.ISLE_BOSS_NAME[ab]), "paw")
			elif not _near_any(pos, 900.0) and p.get("out", false):                # everyone has left: it settles, healed, for whoever comes next
				p["out"] = false
				if boss != null and is_instance_valid(boss) and String(boss.inst.get("tag", "")) == "isle_" + ab: boss.queue_free(); boss = null
		if p.kind == "outpost" and zone.is_empty():                       # 0.97.0: an outpost of the zone's folk. On the map once you have been inside its wall; manned once a day
			var reach := float(maxi(int(p.hw), int(p.hh)))
			if d < (reach + Outpost.FOUND_R) * T and not G.state.poi.has("f%d" % p.id): G.state.poi["f%d" % p.id] = 1
			if not Net.on or Net.mine():
				if _near_any(pos, reach * T + 230.0) and not p.get("out", false):
					p["out"] = true
					if poi_day("o%d" % p.id) < int(G.state.day): G.state.poi["o%d" % p.id] = int(G.state.day); _post_guard(p, pos)
				elif not _near_any(pos, reach * T + 760.0): p["out"] = false
			continue
		if p.kind == "hold" and p.get("arena", false): continue                    # a boss's ground has no garrison
		if p.kind == "hold" and zone.is_empty() and (not Net.on or Net.mine()):      # the camp at the dungeon's mouth is manned once a day; walk up and they are home
			if _near_any(pos, 260.0) and not p.get("out", false):
				p["out"] = true
				if poi_day("h%d" % p.id) < int(G.state.day): G.state.poi["h%d" % p.id] = int(G.state.day); _garrison(p, pos)
			elif not _near_any(pos, 700.0): p["out"] = false
		if p.kind == "room": _room_tick(p, pos)
		if p.kind == "dgate" and p.get("shut", false) and gate_free(p):      # their leader is down: the way to the boss stands open, for everyone here (1.1.0: and the two inner gates, each with its own key)
			_gate_open(p); G.toast.emit(String(p.get("opened", "The gate is open.")), "map"); Sfx.play("ui_open")
		if p.kind == "dboss": _boss_room_tick(p, pos, d)
		if p.kind == "pass" and p.get("shut", false) and (G.state.get("routes", []) as Array).has(String(p.biome)): pass_open(int(p.k), true)
		if p.kind == "station" and d < 130.0 and not G.station_found(String(p.biome), int(p.get("si", 0))):
			G.find_station(String(p.biome), int(p.get("si", 0))); G.news.emit("Blimp station found: %s." % String(p.get("name", "a blimp station")), "map"); Sfx.play("confirm", 0.7)
		var beast := BossBook.lair(String(p.get("biome", "")), String(p.get("lair", p.get("name", "")))) if p.kind == "rare" and zone.is_empty() else ""
		if beast != "" and (not Net.on or Net.mine()):                   # 1.7.0: one of the great beasts, in its lair: there until it is beaten, back in three days
			var bt := BossBook.tag_of(beast)
			if _near_any(pos, 260.0) and not p.get("out", false) and poi_day(bt) + 3 <= int(G.state.day) and (boss == null or not is_instance_valid(boss)):
				p["out"] = true; spawn_boss(String(BossBook.ALL[beast].get("sp", p.sp)), G.level_of(String(p.biome)) + 1, pos, bt)
			elif not _near_any(pos, 900.0) and p.get("out", false):
				p["out"] = false
				if boss != null and is_instance_valid(boss) and String(boss.inst.get("tag", "")) == bt: boss.queue_free(); creatures.erase(boss); boss = null
			continue
		if p.kind == "rare" and _near_any(pos, 190.0) and poi_day("rare%s" % str(id)) + 3 <= int(G.state.day) and not p.get("out", false) and (not Net.on or Net.mine()):
			p["out"] = true; var rb = spawn_boss(String(p.sp), G.level_of(String(p.biome)) + 2, pos + Vector2(0, -10), "rare%s" % str(id))
			if rb != null: rb.inst["title"] = String(p.name)
		if p.kind == "den" and _near_any(pos, 130.0) and poi_day("k%s" % str(id)) + 2 <= int(G.state.day) and not p.get("out", false) and (not Net.on or Net.mine()):
			p.out = true; var ids: Array = DB.by_biome[p.biome].duplicate(); ids.sort_custom(func(a, c): return int(DB.species[a].tier) > int(DB.species[c].tier))
			spawn_boss(ids[randi() % 2], G.level_of(p.biome) + 1, pos + Vector2(0, -14), "k%s" % str(id))
			_tell_all("An Alpha comes out of its den!", "paw")
		if p.kind == "camp" and _near_any(pos, 150.0) and not p.done and (not Net.on or Net.mine()):
			p.done = true
			for i in int(p.n):
				for tries in 10:
					var cp := pos + Vector2(randf_range(-44, 44), randf_range(-32, 32))
					if free_at(cp, 8.0):
						var c = spawn_creature(G.wild_inst(G.roll_species("ruin"), int(zone.level), G.luck_bonus() * 1.5), cp); c.aggro = true; break
		if p.kind == "bossroom" and _near_any(pos, 170.0) and not p.done and (not Net.on or Net.mine()) and poi_day("d%d" % int(zone.poi)) + 3 <= int(G.state.day):
			p.done = true
			spawn_boss(cave_boss(), int(zone.level) + 1, pos, "vault" if zone.get("vault", false) else "d%d" % int(zone.poi))

func posts_in(b: String) -> int: return pois.filter(func(q): return String(q.kind) == "outpost" and String(q.biome) == b).size()
func posts_found(b: String) -> int: return pois.filter(func(q): return String(q.kind) == "outpost" and String(q.biome) == b and G.state.poi.has("f%d" % int(q.id))).size()

func _post_guard(p: Dictionary, pos: Vector2) -> void:
	## 0.97.0: who holds an outpost: its own list of the zone's folk and monsters (Outpost.LAYOUTS), more of them for more tamers. The first of
	## them leads, one level up. They stand about inside the wall until they see you.
	if p.get("village", false): _village_folk(p); return
	var b := String(p.biome); var lvl := G.level_of(b); var who: Array = (p.guard as Array).duplicate()
	for i in more(who.size()) - who.size(): who.append(who[1 + i % maxi(1, who.size() - 1)])
	var hw := float(p.hw) * T - 30.0; var hh := float(p.hh) * T - 30.0; var party := 1 + randi() % 1000000
	for k in who.size():
		var id := G.zone_foe(b, String(who[k]))
		if id == "": continue
		for tries in 20:
			var cp := pos + Vector2(randf_range(-hw, hw), randf_range(-hh, hh))
			if free_at(cp, 8.0):
				var inst := G.make_inst(id, lvl + (1 if k == 0 else 0), 1.0); inst.v = 0; inst.mods = ["elder"] if k == 0 else []; inst["party"] = party
				var c = spawn_creature(inst, cp); c.home = cp; break

func _village_folk(p: Dictionary) -> void:
	## 0.98.0: the folk who live in an outpost's village, each at home where its map puts them: guards about their work, sentries at their
	## posts, the monsters they keep. A sentry is of the second rank. They are in parties by the part of the village they live in, so walking
	## into one yard does not bring the whole village down on you. More tamers, a few more of them. The chief is at the hall (_village_chief).
	var b := String(p.biome); var lvl := G.level_of(b); var folk: Array = p.get("folk", []); var base := 1 + randi() % 1000000
	var extra := more(folk.size()) - folk.size(); var posts: Array = []
	for k in folk.size() + extra:
		var f: Array = folk[k % folk.size()]; var role := String(f[2])
		var id := G.zone_foe(b, "mA" if role == "M" else ("f2" if role == "s" else "f1"))
		if id == "": continue
		var cp := Vector2((int(p.tx) + int(f[0])) * T + 8, (int(p.ty) + int(f[1])) * T + 10)
		if k >= folk.size(): cp += Vector2(randf_range(-20, 20), randf_range(-12, 12))
		if not free_at(cp, 6.0):
			for tries in 12:
				var q := cp + Vector2(randf_range(-24, 24), randf_range(-16, 16))
				if free_at(q, 6.0): cp = q; break
		if role == "s":                                                     # 1.18.0: a gate's second pair of sentries stood half inside the first: each has room of its own, or is not there
			var room := func(q: Vector2) -> bool: return posts.all(func(o): return absf(o.x - q.x) > 26.0 or absf(o.y - q.y) > 50.0)
			if not room.call(cp):
				var to: Variant = null
				for dy in [24.0, -24.0, 40.0, -40.0, 56.0, -56.0]: if to == null and room.call(cp + Vector2(0, dy)) and free_at(cp + Vector2(0, dy), 6.0): to = cp + Vector2(0, dy)
				if to == null: continue
				cp = to
			posts.append(cp)
		var inst := G.make_inst(id, lvl, 1.0); inst.v = 0; inst.mods = []; inst["party"] = base + (int(f[0]) + 64) / 12 * 100 + (int(f[1]) + 64) / 10
		var c = spawn_creature(inst, cp); c.home = cp; c.resident = true; c.roam = float(Outpost.V_FOLK.get(role, 26.0))
		if role == "s": c.lookout = c.can_horn()                               # 1.1.0: a sentry at its post has a horn, and the whole village in earshot
	# 1.1.0: and a patrol walks the ring of stakes round the village, a second-rank one leading
	var prx := (float(p.hw) + 5.5) * T; var pry := (float(p.hh) + 4.5) * T; var mid := Vector2(int(p.tx) * T + 8, int(p.ty) * T + 8); var route: Array = []; var a0 := randf() * TAU
	for i in 10:
		var rp := mid + Vector2(cos(a0 + TAU * i / 10.0) * prx, sin(a0 + TAU * i / 10.0) * pry)
		if free_at(rp, 8.0): route.append(rp)
	if route.size() >= 5:
		var made: Array = []; var pid := base + 990000
		for k in more(3):
			var pin := G.make_inst(G.zone_foe(b, "f2" if k == 0 else "f1"), lvl + (1 if k == 0 else 0), 1.0); pin.v = 0; pin.mods = ["elder"] if k == 0 else []; pin["party"] = pid
			var pc := spawn_creature(pin, route[0] + Vector2(k * 12.0, (k % 2) * 8.0))
			if pc != null and is_instance_valid(pc) and not pc.puppet: made.append(pc)
		if not made.is_empty():
			made[0].route = route; made[0].home = route[0]
			for i in range(1, made.size()): made[i].lead = made[0]; made[i].form_off = Vector2(13.0 * ((i + 1) / 2) + 2.0, 7.0 if i % 2 == 1 else -7.0)
	_village_chief(p)

func _village_chief(p: Dictionary) -> void:
	## 0.98.0: a village's chief: a boss of the zone's folk, home at the hall, back three days after being beaten.
	if not p.has("chief"): return
	var ch: Array = p.chief; var tag := "chief_" + String(p.key)
	if poi_day(tag) + 3 > int(G.state.day): return
	var b := String(p.biome); var id := G.zone_foe(b, String(ch[2]))
	if id == "": return
	var cp := Vector2((int(p.tx) + int(ch[0])) * T + 8, (int(p.ty) + int(ch[1])) * T + 10)
	var inst := {"sp": id, "v": maxi(2, G.roll_variant(4.0)), "mods": ["giant", "elder"], "lvl": G.level_of(b) + 2, "boss": true, "tag": tag, "title": String(ch[3])}
	if Clay.has("chiefs/" + String(p.key)): inst["art"] = "chiefs/" + String(p.key)      # 1.0: each chief its own drawing
	var c = spawn_creature(inst, cp)
	if boss == null or not is_instance_valid(boss): boss = c
	c.home = cp; c.resident = true; c.roam = 20.0; give_fight(c, cp)

func _garrison(p: Dictionary, pos: Vector2) -> void:
	## Who guards the mouth of a zone's dungeon: its folk, more of them on the more dangerous islands. Their leader keeps to his hall below.
	var b := String(p.biome); var lvl := G.level_of(b); var danger := int(G.biome_level.get(b, 1))
	var party: Array = [G.zone_foe(b, "f1"), G.zone_foe(b, "f1"), G.zone_foe(b, "f1" if danger <= 1 else "f2")]
	if danger >= 3: party.append(G.zone_foe(b, "f1"))
	if danger >= 6: party.append(G.zone_foe(b, "f2"))
	for i in more(party.size()) - party.size(): party.append(G.zone_foe(b, "f1"))      # a bigger guard for more tamers
	for id in party:
		if id == "": continue
		for tries in 14:
			var cp := pos + Vector2(randf_range(-110, 110), randf_range(-64, 64))
			if free_at(cp, 8.0):
				var inst := G.make_inst(id, lvl, 1.0); inst.v = 0; inst.mods = []; inst["delve"] = true; spawn_creature(inst, cp); break

# ------------------------------------------------------------------ inside a zone's dungeon
func _room_tick(p: Dictionary, pos: Vector2) -> void:
	## One band of a dungeon's enemies and the ground it keeps. It is there once a day: beat them all and that ground stays empty until morning, so each trip
	## takes you deeper. Only the game that runs this place decides: everyone else is shown what it brings.
	var key := "r_%s_%d" % [String(zone.biome), int(p.i)]
	if poi_day(key) >= int(G.state.day):
		if p.get("held", false):                                       # it was held when this game last looked: say so, whoever struck the last blow
			p["held"] = false; Sfx.play("pickup", 0.5)
		return
	p["held"] = true
	if Net.on and not Net.mine(): return
	if not p.get("done", false):
		if _near_any(pos, float(p.get("see", 230.0))): p["done"] = true; p["k"] = 0; p["n"] = _room_spawn(p, pos)
		return
	var alive := 0
	for c in creatures:
		if is_instance_valid(c) and int(c.inst.get("room", -1)) == int(p.i) and c.state != Creature.S_DEAD: alive += 1
	if int(p.k) >= int(p.n) and alive == 0: G.state.poi[key] = int(G.state.day); _ward_check(p)
	elif alive == 0: p["done"] = false                              # they were left behind, not beaten: they will be back when you are

func _ward_check(p: Dictionary) -> void:
	## 1.1.0: a band that keeps one of a dungeon's inner gates has been beaten. When every band that keeps that gate is down today, it is open for good.
	if not p.has("ward"): return
	var wk := String(p.ward)
	if G.state.poi.has(wk): return
	G.state.poi[_lock_key(p)] = int(G.state.day)                    # this keeper is down for good, whatever day the others fall
	for q in zone.pois:
		if String(q.get("ward", "")) == wk and not G.state.poi.has(_lock_key(q)): return
	G.state.poi[wk] = int(G.state.day); Sfx.play("reward", 0.7); G.changed.emit()

func band_alert(c: Creature) -> void:
	## One of a band has seen you: so have the rest of it, if they are near enough to hear. A dungeon's bands and the hunting parties above ground both.
	var key := "room" if c.inst.has("room") else ("party" if c.inst.has("party") else "")
	if key == "": return
	for o in creatures:
		if is_instance_valid(o) and o != c and not o.aggro and o.inst.has(key) and int(o.inst[key]) == int(c.inst[key]) and o.state != Creature.S_DEAD and o.position.distance_to(c.position) < 170.0: o.aggro = true

var band_pay := float(DB.PACE.band_pay)      # how often a band below ground pays (tests set it)
func room_kill(i: int) -> int:
	## One of a band has fallen. Says how much essence it had on it: none, unless it was the last of its band. A band always pays: that is why the
	## dungeon, and not the open country, is where essence is made.
	if zone.is_empty(): return 0
	for p in zone.pois:
		if p.kind == "room" and int(p.i) == i:
			p["k"] = int(p.get("k", 0)) + 1
			# Never more than one from any one enemy. The last of the band has it; with more tamers the band was bigger, and the last one for each
			# tamer has one. A champion's band always pays, any other band two times in three (0.48.0: it was one or two every time, and more on top).
			if int(p.k) > int(p.get("n", 99)) - crowd() and int(p.k) <= int(p.get("n", 99)):
				if not p.has("pays"): p["pays"] = p.get("elite", false) or p.get("chief", false) or randf() < band_pay
				return 1 if p.pays else 0
	return 0

const HIDES := {"bones": ["bone_pile", "bones", "skull"], "scarecrow": ["scarecrow_post", "pumpkin", "hay_bale"], "mushrooms": ["glowshrooms", "mushrooms", "glowshrooms"], "snow": ["rock_snow", "icespike", "frostgrass"]}      # 1.8.0: what an ambush waits behind
func _room_spawn(p: Dictionary, pos: Vector2) -> int:
	var b := String(zone.biome); var n := 0; var who: Array = (p.who as Array).duplicate(); var made: Array = []
	for i in more(who.size()) - who.size(): who.append(who[1 + i % maxi(1, who.size() - 1)] if who.size() > 1 else who[0])      # more tamers, a bigger band: more of its rank and file
	for what in who:
		var id := G.zone_foe(b, String(what))
		if id == "": continue
		for tries in 24:
			var cp := pos + Vector2(randf_range(-1.0, 1.0) * float(p.rx) * 13.0, randf_range(-1.0, 1.0) * float(p.ry) * 12.0)
			if free_at(cp, 8.0) and (tries > 16 or made.all(func(o): return not is_instance_valid(o) or absf(o.position.x - cp.x) > 24.0 or absf(o.position.y - cp.y) > 18.0)):      # 1.8.0: with room between them
				var inst := G.make_inst(id, int(zone.level) + int(p.up), 1.0); inst.v = 0; inst.mods = ["giant"] if p.get("elite", false) and n == 0 else []; inst["room"] = int(p.i); inst["delve"] = true
				if p.get("warden", false) and n == 0: inst.mods = ["giant", "elder"]; inst["title"] = String(p.get("title", "Warden"))
				var c = spawn_creature(inst, cp); c.home = cp; n += 1; made.append(c); break
	made = made.filter(func(c): return is_instance_valid(c) and not c.puppet)
	if not made.is_empty():                                          # 1.1.0: what kind of band it is
		match String(p.get("plan", "")):
			"lookout":
				if made.size() >= 2 and made[-1].can_horn(): made[-1].lookout = true; made[-1].roam = 0.0
			"lurk":
				if not made.any(func(c): return c.fly):
					var patch := LurkPatch.rubble(self, pos, HIDES.get(String(p.get("hide", "")), ["bone_pile", "bones", "skull"] if int(p.get("vermin", 0)) > 0 else ["crate", "barrel", "urn"])); lurk_patches.append(patch)
					for i in made.size(): made[i].position = pos + Vector2((i - (made.size() - 1) / 2.0) * 13.0, (i % 2) * 5.0 - 2.0); made[i].home = made[i].position; made[i].hide_in(patch)
			"patrol":
				var route: Array = []
				for q in p.get("route", []): route.append(Vector2(int(q.x) * T + 8, int(q.y) * T + 8))
				if route.size() >= 2:
					made[0].route = route
					for i in range(1, made.size()): made[i].lead = made[0]; made[i].form_off = Vector2(13.0 * ((i + 1) / 2) + 2.0, 7.0 if i % 2 == 1 else -7.0)
	if int(p.get("vermin", 0)) > 0:                                  # a den has vermin of the deep in it too: what used to live in the caves. They are not the band's own, and do not have to be beaten
		for k in randi_range(1, 2):
			for tries in 10:
				var vp := pos + Vector2(randf_range(-1.0, 1.0) * float(p.rx) * 14.0, randf_range(-1.0, 1.0) * float(p.ry) * 12.0)
				if free_at(vp, 8.0): spawn_creature(G.wild_inst(G.roll_species("cave"), int(zone.level), G.luck_bonus()), vp); break
	return n

func gate_free(p: Dictionary) -> bool:
	## Whether a dungeon's gate should stand open: the boss's when the leader is down; an inner one when its keepers are (or the leader, for a
	## dungeon already won before the inner gates were built).
	var b := String(zone.biome)
	return (not p.has("dig") and G.state.poi.has("lead_" + b)) or (p.has("need") and G.state.poi.has(String(p.need)))

func _gate_open(p: Dictionary) -> void:
	p["shut"] = false
	for t in p.tiles:
		solid[int(t.y) * N + int(t.x)] = 0
		if p.has("dig") and dig != null and dig.life != null: dig.life.bars.erase(Vector2i(int(t.x) - Dig.X0, int(t.y) - Dig.Y0))
	_poi_free(p.id)

func _boss_room_tick(p: Dictionary, pos: Vector2, d: float) -> void:
	## The end of a zone's dungeon. Its boss is there unless it was beaten in the last three days; once it is down, what it guarded and a way straight out are left behind.
	var b := String(zone.biome); var tag := "isle_" + b; var back := poi_day(tag) + 3 - int(G.state.day)
	if back > 0 and not zone.get("spoils", false):                   # beaten, by anyone playing: the reliquary and the way out are there for everyone
		zone["spoils"] = true; var t := Vector2i(int(p.tx), int(p.ty))
		zone.pois.append({"id": "relic", "kind": "relic", "tx": t.x, "ty": t.y - 3, "biome": b})
		zone.pois.append({"id": "%d:out" % int(zone.slot), "kind": "stairs", "tx": t.x, "ty": t.y + 3})
	if Net.on and not Net.mine(): return
	if _near_any(pos, 200.0) and not p.get("done", false) and G.state.poi.has("lead_" + b):      # nobody is in here before the gate opens
		p["done"] = true
		if back <= 0 and (boss == null or not is_instance_valid(boss)):
			spawn_boss(String(DB.ISLE_BOSS[b]), int(zone.level) + 2, pos + Vector2(0, -16), tag); _tell_all("%s appears!" % String(DB.ISLE_BOSS_NAME[b]), "paw")
		elif back > 0 and d < 200.0: G.toast.emit("%s will be back in %s." % [String(DB.ISLE_BOSS_NAME[b]), "%d days" % back if back > 1 else "a day"], "map")

func _poi_spawn(p: Dictionary, pos: Vector2) -> void:
	var nodes := []; var key := "c%s" % str(p.id)
	var tex = {"cave": "cave_mouth", "dungeon": "dungeon_gate", "vault": "boss_door", "den": "den", "spring": "spring", "statue": "statue", "chest": "chest", "stairs": "stairs", "relic": "chest"}.get(p.kind, "")
	if p.kind in ["chest", "relic"] and G.state.poi.has(key): tex = "chest_open"
	if p.kind == "chest" and p.has("look"): tex = String(p.look) + ("_open" if G.state.poi.has(key) else "")      # 0.98.0: a chief's war chest
	if p.kind in G.FIND_KINDS: tex = String(p.kind) + ("_open" if G.state.poi.has("t%s" % str(p.id)) else "")      # 1.1.0: a card treasure
	if p.kind == "stairs" and not zone.is_empty() and not in_shop() and in_house() == "":      # the way out of a cave or a ruin: a ladder up a shaft of daylight, lit and labelled, so it is never hunted for
		var ld := Sprite2D.new(); ld.texture = DB.t("world/exit_ladder"); ld.centered = false; ld.offset = Vector2(-13, -47); ld.position = pos; ents.add_child(ld); nodes.append(ld)
		var beam := Sprite2D.new(); beam.texture = DB.t("world/exit_shaft"); beam.centered = false; beam.offset = Vector2(-20, -94); beam.material = Atmosphere.add_mat(); ld.add_child(beam)
		var tw := beam.create_tween().set_loops(); tw.tween_property(beam, "modulate:a", 0.7, 1.6).set_trans(Tween.TRANS_SINE); tw.tween_property(beam, "modulate:a", 1.0, 1.6).set_trans(Tween.TRANS_SINE)
		var tag := Label.new(); tag.theme = DB.theme; tag.text = "Exit" if not p.has("dig") else "Shop"; tag.add_theme_font_override("font", DB.fonts["Jersey10-Regular"]); tag.add_theme_font_size_override("font_size", 16)
		tag.add_theme_color_override("font_color", Color("fff2c0")); tag.add_theme_color_override("font_outline_color", Color("1a1220")); tag.add_theme_constant_override("outline_size", 4)
		tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; tag.size = Vector2(60, 14); tag.position = Vector2(-30, -66); tag.z_index = 40; ld.add_child(tag)
		var day := _light(pos + Vector2(0, -12), 3.4, Color(1.0, 0.93, 0.74)); day.energy = 1.1; day.remove_from_group("night_light"); nodes.append(day)
		town.things.append({"pos": pos + Vector2(0, 2), "r": 30.0, "text": _poi_text(p), "cb": _poi_use.bind(p), "poi": p.id}); live[p.id] = nodes; return
	if p.kind == "mouth":                                              # the way down: the mouth itself is part of the camp (IslePlan sets it there), this is the step in front of it
		nodes.append(_light(pos + Vector2(0, -14), 1.6, Color(1.0, 0.82, 0.6)))
		town.things.append({"pos": pos, "r": 30.0, "text": _poi_text(p), "cb": _poi_use.bind(p), "poi": p.id}); live[p.id] = nodes; return
	if p.kind == "pass":                                               # the gate in a ridge: there until the zone's boss is beaten
		if not p.get("shut", false): live[p.id] = nodes; return
		var ps := Sprite2D.new(); ps.texture = DB.prop_tex("dgate"); ps.centered = false; ps.offset = Vector2(-28, -42); ps.position = pos + Vector2(0, 4); ents.add_child(ps); nodes.append(ps)
		nodes.append(_light(pos + Vector2(0, -10), 1.4, Color(1.0, 0.82, 0.6)))
		town.things.append({"pos": pos + Vector2(0, 18), "r": 36.0, "text": _poi_text(p), "cb": _poi_use.bind(p), "poi": p.id}); live[p.id] = nodes; return
	if p.kind == "kgate":                                              # the gate of the Slime King's chamber (Dig)
		var kg := Sprite2D.new(); kg.texture = DB.prop_tex("dgate"); kg.centered = false; kg.offset = Vector2(-28, -42); kg.position = pos + Vector2(0, 2); ents.add_child(kg); nodes.append(kg)
		town.things.append({"pos": pos + Vector2(0, 16), "r": 34.0, "text": _poi_text(p), "cb": _poi_use.bind(p), "poi": p.id}); live[p.id] = nodes; return
	if p.kind == "outpost" and zone.is_empty():                        # 1.1.0: a village is seen from a long way off by the smoke standing over it
		var sm := CPUParticles2D.new(); sm.texture = DB.t("fx/puff"); sm.amount = 26; sm.lifetime = 7.0; sm.position = pos + Vector2(0, -30); sm.direction = Vector2(0.3, -1); sm.spread = 10.0; sm.z_index = 30
		sm.initial_velocity_min = 22.0; sm.initial_velocity_max = 34.0; sm.gravity = Vector2(4, -3); sm.scale_amount_min = 0.57; sm.scale_amount_max = 1.29; sm.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE; sm.emission_sphere_radius = 10.0
		var ramp := Gradient.new(); ramp.set_color(0, Color(0.16, 0.14, 0.17, 0.55)); ramp.set_color(1, Color(0.36, 0.34, 0.38, 0.0)); sm.color_ramp = ramp; sm.preprocess = 7.0; add_child(sm); nodes.append(sm)
	if p.kind in ["station", "sight", "hold", "rare", "outpost"] and zone.is_empty(): live[p.id] = nodes; return
	if p.kind == "dgate":                                              # the gate before the boss: there while their leader lives
		if not p.get("shut", false): live[p.id] = nodes; return
		var gs := Sprite2D.new(); gs.texture = DB.prop_tex(String(p.look) if p.has("look") and DB.props.has(String(p.look)) else "dgate"); gs.centered = false; gs.offset = Vector2(-28, -42); gs.position = pos; ents.add_child(gs); nodes.append(gs)
		town.things.append({"pos": pos + Vector2(0, 14), "r": 34.0, "text": _poi_text(p), "cb": _poi_use.bind(p), "poi": p.id}); live[p.id] = nodes; return
	if p.kind == "trap":                                               # 1.1.0: a spike plate
		var tr := Trap.new(); tr.world = self; tr.position = pos + Vector2(0, -4); tr.dmg = float(p.dmg); tr.phase = float(p.get("phase", 0.0)); floor_fx.add_child(tr)
		nodes.append(tr); live[p.id] = nodes; return
	if p.kind in ["roller", "puff", "icicle", "switch"]:               # 1.8.0: what moves, bursts, falls and is switched
		var ut := UnderThing.new(); ut.world = self; ut.kind = String(p.sort) if p.kind == "switch" else String(p.kind); ut.p = p; ut.dmg = float(p.get("dmg", 0.0)); ut.position = pos; ents.add_child(ut); nodes.append(ut)
		if p.kind == "switch" and not G.state.poi.has(String(p.key)) and not G.state.poi.has(String(p.ward)): town.things.append({"pos": pos + Vector2(0, 4), "r": 30.0, "text": _poi_text(p), "cb": _poi_use.bind(p), "poi": p.id})
		live[p.id] = nodes; return
	if p.kind in ["room", "dboss"]: live[p.id] = nodes; return
	if str(p.id).ends_with(":exit"):                                   # the shop's front door: no stairs, just the doorway
		town.things.append({"pos": pos + Vector2(-8, -6), "r": 22.0, "wide": 24.0 if in_shop() else 8.0, "text": _poi_text(p), "cb": _poi_use.bind(p), "poi": p.id}); live[p.id] = nodes; return      # (wide: the shop's doors are four tiles across, and any part of them will do)
	if tex != "":
		var m: Dictionary = DB.props[tex]
		var s := Sprite2D.new(); s.texture = DB.prop_tex(tex); s.centered = false; s.offset = Vector2(-int(m.w) / 2, -int(m.h) + 2); s.position = pos
		if p.kind == "cave": s.texture = DB.atlas("world/caves", Rect2(72 * maxi(0, DB.ZONE_ORDER.find(String(p.get("biome", "")))), 0, 72, 58)); s.offset = Vector2(-36, -56)      # 1.17.0: in its zone's own rock (art270_caves.py)
		if p.kind == "stairs": s.z_index = -2
		if tex == "chest_open": s.set_meta("open", true)
		ents.add_child(s); nodes.append(s)
		if zone.is_empty() and p.kind != "stairs": s.add_child(Atmosphere.shadow(s.texture, s.offset))
		if p.kind in ["spring", "dungeon", "relic"]: nodes.append(_light(pos + Vector2(0, -8), 1.0, Color(0.7, 1.0, 0.95)))
		if p.kind in G.FIND_KINDS and not G.state.poi.has("t%s" % str(p.id)):      # 1.1.0: an unfound treasure gives itself away from a distance: smoke off a wreck, a glint off a tin
			if p.kind == "wreck":
				var sm := CPUParticles2D.new(); sm.texture = DB.t("fx/puff"); sm.amount = 9; sm.lifetime = 3.2; sm.position = Vector2(8, -50); sm.amount = 14; sm.direction = Vector2(0.25, -1); sm.spread = 14.0
				sm.initial_velocity_min = 8.0; sm.initial_velocity_max = 14.0; sm.gravity = Vector2(3, -2); sm.scale_amount_min = 0.29; sm.scale_amount_max = 0.57; sm.color = Color(0.32, 0.3, 0.34, 0.55)
				var ramp := Gradient.new(); ramp.set_color(0, Color(0.32, 0.3, 0.34, 0.6)); ramp.set_color(1, Color(0.5, 0.48, 0.52, 0.0)); sm.color_ramp = ramp; s.add_child(sm)
			else: nodes.append(_light(pos + Vector2(0, -10), 0.7, Color(1.0, 0.86, 0.5) if p.kind == "promo" else Color(0.85, 0.75, 1.0)))
		if p.kind in ["chest", "relic"] and G.state.poi.has(key): live[p.id] = nodes; return      # 2.4.0: an empty chest asks for nothing (it went on saying "Open the chest")
		var th := {"pos": pos + Vector2(0, 4), "r": 26.0 if p.kind in ["chest", "binder", "promo"] else (52.0 if p.kind == "wreck" else 34.0), "text": _poi_text(p), "cb": _poi_use.bind(p), "poi": p.id}
		town.things.append(th)
	live[p.id] = nodes

func _poi_free(id) -> void:
	if not live.has(id): return
	for n in live[id]:
		if is_instance_valid(n): n.queue_free()
	live.erase(id); town.things = town.things.filter(func(th): return not (th.has("poi") and str(th.poi) == str(id)))      # (1.18.0: as words: a small place marks its things "scene:...")

func _poi_text(p: Dictionary) -> String:
	match p.kind:
		"kgate": return dig.life.gate_text()
		"mouth": return "Enter %s  (level %d and up)" % [String(DB.DUNGEON[p.biome].name), G.rec_level(G.level_of(p.biome))]
		"cave": return "Go down into the cave"
		"switch": return "Wake up the glowcap" if String(p.sort) == "glowcap" else "Put out the grave light"
		"dgate": return String(p.why) if p.has("why") else "Locked. Beat %s to open it." % String(DB.species[G.zone_foe(String(zone.biome), "f3")].name)
		"pass": return "The gate to %s is closed. Beat %s to open it." % [String(DB.REGION[mini(3, G.region_of(String(p.biome)) + 1)]), String(DB.ISLE_BOSS_NAME[String(p.biome)])]
		"stairs" when p.has("dig"): return "Climb up to the shop"
		"stairs": return "Leave to the street" if (in_shop() or in_house() != "") else "Climb out to the surface"
		"vault": return "Open the Sealed Vault" if G.gate_relics() >= 4 else "The Sealed Vault  (%d of 4 region relics)" % G.gate_relics()
		"spring": return "The spring is dry until tomorrow" if (not zone.is_empty() and String(zone.get("kind", "")) == "delve" and poi_day("sp_" + String(zone.biome)) >= int(G.state.day)) else "Drink from the spring"
		"statue" when p.has("dig"): return "Touch the old statue" if not G.state.poi.has("s%s" % str(p.id)) else "Old statue"
		"statue": return "Leave an offering" if not G.state.poi.has("s%s" % str(p.id)) else "Old statue"
		"den": return "Alpha den"
		"relic": return "Open the reliquary"
		"wreck": return "A wrecked supply blimp" if G.state.poi.has("t%s" % str(p.id)) else "Search the wrecked supply blimp"
		"binder": return "A hollow log" if G.state.poi.has("t%s" % str(p.id)) else "Take the binder from the log"
		"promo": return "An empty tin" if G.state.poi.has("t%s" % str(p.id)) else "Open the sealed tin"
	if p.has("lock") and p.has("dig"): return "Open the big chest" if G.state.poi.has(String(p.lock)) else "Big chest  (locked)"
	if p.has("lock") and not G.state.poi.has(String(p.lock)): return "%s's war chest  (locked)" % String(p.get("lock_name", "Chief"))      # 0.98.0
	if p.has("lock"): return "Open %s's war chest" % String(p.get("lock_name", "the chief"))
	return "Open the chest"

func _poi_use(p: Dictionary) -> void:
	var pos := Vector2(p.tx * T + 8, p.ty * T + 12); var key := "c%s" % str(p.id)
	match p.kind:
		"mouth", "cave": enter(p)
		"kgate": dig.life.use_gate(p)
		"switch":
			_switch_use(p)
			town.things = town.things.filter(func(th): return str(th.get("poi", "")) != str(p.id))
		"pass": G.toast.emit("The way north is closed. Beat %s in %s to open it." % [String(DB.ISLE_BOSS_NAME[String(p.biome)]), String(DB.DUNGEON[String(p.biome)].name)], "lock"); Sfx.play("error")
		"dgate": G.toast.emit(_poi_text(p), "lock"); Sfx.play("error")
		"vault":
			if G.gate_relics() >= 4: enter(p)
			else: G.toast.emit("Four slots, one for each region relic. You have %d." % G.gate_relics(), "lock"); Sfx.play("error")
		"stairs": DoorFade.go(self, leave, DoorFade.HOLD if dig == null or not dig.on() else 0.2)
		"wreck", "binder", "promo": find_open(p)
		"spring":
			if not zone.is_empty() and String(zone.get("kind", "")) == "delve":      # the one in a dungeon fills you up once a day
				if poi_day("sp_" + String(zone.biome)) >= int(G.state.day): G.toast.emit("The spring is dry until tomorrow.", "map"); Sfx.play("error"); return
				G.state.poi["sp_" + String(zone.biome)] = int(G.state.day)
			player.hp = G.max_hp(); player.mana = G.max_mana(); Sfx.play("heal"); FxSheet.play(fx_root, "heal", player.position, "magic_teal", {"loop_a": 7, "loop_b": 22, "hold": 1.4, "follow": player}); puff(pos + Vector2(0, -8), 10, Color("8af0e0"), 18.0, 0.6); number(pos, "Restored", Color("8af0e0"))
		"statue":
			if G.state.poi.has("s%s" % str(p.id)): G.toast.emit("The statue has nothing more to give.", "star"); return
			G.state.poi["s%s" % str(p.id)] = 1
			var opts := [["hp", 6, "+6 max health"], ["mana", 4, "+4 max mana"], ["crit", 1, "+1% critical chance"], ["atk", 2, "+2% attack"]]; var o: Array = opts[int(p.id) % 4]
			for oo in opts:
				if String(oo[0]) == String(p.get("boon", "")): o = oo
			G.state.boons[o[0]] = int(G.state.boons[o[0]]) + int(o[1]); G.recalc(); Sfx.play("reward", 0.7); FxSheet.play(floor_fx, "pillar", pos, "magic_gold")
			G.toast.emit("The statue grants you %s permanently." % o[2], "star"); _poi_free(p.id)
		"chest", "relic":
			if G.state.poi.has(key): return
			if p.has("lock") and not G.state.poi.has(String(p.lock)):      # 0.98.0: a village chief's war chest: locked until the chief has been beaten
				G.toast.emit("Locked. %s has the key." % String(p.get("lock_name", "Chief")) if not p.has("dig") else String(p.get("lock_say", "It's locked.")), "lock"); Sfx.play("error"); return
			G.state.poi[key] = int(G.state.day); G.state.stats.chests += 1; Sfx.play("chest"); _poi_free(p.id)
			if p.has("dig"): dig.life.open_chest(p, pos); return
			if p.get("ambush", false) and not zone.is_empty() and (not Net.on or Net.mine()):      # 1.1.0: bait. Whoever was waiting for the lid to lift is on you
				var foe := G.zone_foe(String(zone.biome), "f1"); var party := 1 + randi() % 1000000
				for i in more(3):
					for tries in 14:
						var ap := pos + Vector2.RIGHT.rotated(randf() * TAU) * randf_range(46.0, 78.0)
						if foe != "" and free_at(ap, 8.0):
							var ai := G.make_inst(foe, int(zone.level) + 1, 1.0); ai.v = 0; ai.mods = []; ai["party"] = party
							var ac := spawn_creature(ai, ap); ac.aggro = true; ac.state = Creature.S_CHASE; ac.cd = 0.7; fx("dust", 4, ap, 0, Color.WHITE, 16.0, 1.4); break
				G.toast.emit("The chest was a trap!", "paw"); Sfx.play("horn", 0.6); shake = max(shake, 2.0)
			var lv := level_at(pos); var cache := int(p.get("cache", 0))
			# What a chest in the open holds is for making cards with, not for selling: a little gold, materials, and now and then sealed essence. Printing is
			# where the money is. A chest hidden on purpose (a cache) always has essence in it, more and stronger the better it is hidden.
			drop_item("gold", pos, {"n": int(chest_gold(lv, p.kind == "relic", cache) * randf_range(0.6, 1.4))})
			for i in randi_range(1, 3) + cache: drop_item(["wood", "stone", "ore", "paper", "ink_k", "food", "hide", "crystal", "dust", "potion", "gel", "paper"][randi() % 12], pos + Vector2(randf_range(-10, 10), 0))
			if p.kind == "chest" and (zone.is_empty() or cache > 0):  # in the open, or hidden on purpose (a secret cave's chests are)
				var eb: String = p.get("biome", biome_at(pos))
				if cache > 0 or randf() < 0.3:
					for i in maxi(1, cache): drop_item("essence", pos + Vector2(randf_range(-9, 9), randf_range(-4, 4)), {"b": eb, "g": G.essence_strength(lv + cache, 2 if cache >= 2 else 1)})
				if cache >= 2: drop_item("potion", pos + Vector2(6, 2))
			var gz := String(p.get("biome", zone.get("biome", biome_at(pos)) if not zone.is_empty() else biome_at(pos)))      # 1.1.0: a piece of the zone's gear, not often
			for q_g in crowd():
				var gid := G.roll_gear(gz, "boss" if p.kind == "relic" else ("cache" if cache > 0 or not zone.is_empty() else "chest"))
				if gid != "": drop_item("gear", pos + Vector2(randf_range(-10, 10) + (q_g - (crowd() - 1) / 2.0) * 12.0, 4), {"id": gid})
			if p.kind == "relic":
				var b: String = p.get("biome", biome_at(pos)); var inst := G.make_inst(G.roll_species(b if DB.by_biome.has(b) else "cave"), lv, 1.0); inst.v = max(int(inst.v), 2); drop_item("card", pos, inst)
			elif randf() < G.chest_card_odds(p.kind == "chest" and zone.is_empty() and cache == 0, cache):      # 1.1.0: now and then one of the zone's own cards, as rare as its essence
				drop_item("card", pos + Vector2(randf_range(-8, 8), 3), G.chest_card(String(p.get("biome", biome_at(pos))), lv))
			if p.kind == "relic" and not G.state.relics.has(zone.biome):
				G.state.relics.append(zone.biome); G.recalc(); Sfx.play("tame_ok")
				Net.show("relic", player.position, [String(zone.biome)]); hud.find_relic(String(zone.biome)); G.flag("")

func boss_fell(c) -> void:
	var tag: String = c.inst.get("tag", ""); G.state.poi[tag] = int(G.state.day); G.state.stats.bosses += 1; boss = null
	var bid := BossBook.by_tag(tag)
	if bid != "" and bid != "deep_3" and not Plans.beaten(bid): Plans.drop(self, bid, c.position + Vector2(0, 6))      # 1.7.0: the plans it carried
	if tag == "vault":
		G.state.ended = true; G.flag("vault"); Net.show("ending", c.position, []); hud.show_ending(); return
	if tag.begins_with("isle_"):                                     # the boss at the bottom of a zone's dungeon
		var ib := tag.substr(5); var done: Array = G.state.get("routes", [])
		if zone.is_empty() or (dig != null and dig.on()):            # 0.68.0: beaten on its own ground: its relic is yours there and then, with a rare card and a potion
			for ap in pois:
				if ap.kind == "arena" and String(ap.biome) == ib: ap["out"] = false
			if not G.state.relics.has(ib): G.state.relics.append(ib); G.recalc(); Net.show("relic", c.position, [ib]); hud.find_relic(ib)
			var ri := G.make_inst(G.roll_species(ib), G.level_of(ib), 1.0); ri.v = maxi(int(ri.v), 2); drop_item("card", c.position, ri); drop_item("potion", c.position + Vector2(8, 0))
		else: G.state.stats.dungeons += 1; G.flag("dungeon"); G.state.poi.erase("crelic")      # the reliquary it guarded is shut again (and set down for everyone here by _boss_room_tick)
		if not done.has(ib):
			done.append(ib); G.state["routes"] = done; G.add_rep(80)
			G.toast.emit("You beat %s! That's %d of %d lords." % [String(DB.ISLE_BOSS_NAME[ib]), done.size(), DB.ISLE_BOSS.size()], "star")
		else: G.toast.emit("You beat %s again. It left something behind." % String(DB.ISLE_BOSS_NAME[ib]), "star")
		return
	if tag.begins_with("chief_"):                                     # 0.98.0: a village's chief: the war chest in the hall opens, and the chief is back in three days
		G.state.stats["chiefs"] = int(G.state.stats.get("chiefs", 0)) + 1; drop_item("potion", c.position + Vector2(8, 0))
		G.toast.emit("You beat %s. The big chest is unlocked." % String(c.inst.get("title", "Chief")), "star"); return
	if tag.begins_with("beast_"):                                     # 1.7.0: a great beast: its lair stands empty for three days
		for p in pois:
			if String(p.kind) == "rare" and BossBook.lair(String(p.biome), String(p.get("lair", ""))) == bid: p["out"] = false
		G.state.stats["rares"] = int(G.state.stats.get("rares", 0)) + 1; drop_item("potion", c.position + Vector2(8, 0)); G.toast.emit("You beat %s." % String(c.inst.get("title", "The beast")), "star"); return
	if tag.begins_with("rare"):                                       # a named beast: its lair stands empty for three days
		for p in pois:
			if "rare%s" % str(p.id) == tag: p["out"] = false
		G.state.stats["rares"] = int(G.state.stats.get("rares", 0)) + 1; drop_item("potion", c.position + Vector2(8, 0)); return
	if tag.begins_with("d") and not zone.is_empty():
		G.state.stats.dungeons += 1; G.flag("dungeon")
		var t := tile_of(c.position); var rp := {"id": "relic", "kind": "relic", "tx": t.x, "ty": t.y, "biome": zone.biome}
		G.state.poi.erase("crelic"); zone.pois.append(rp)
		G.toast.emit("You cleared the ruins. There is something left behind.", "crystal")
	else:
		for p in pois:
			if "k%d" % p.id == tag: p.out = false
		G.toast.emit("You beat the Alpha. Its den stays empty for two days.", "paw")

# ------------------------------------------------------------------ the underground
func enter(p: Dictionary) -> void:
	var slot := int(p.slot)
	if not blocks.has(slot): blocks[slot] = _gen_delve(p) if p.kind == "mouth" else (_gen_grotto(p) if p.kind == "cave" else _gen_block(p))
	return_pos = player.position + Vector2(0, 14)
	_clear_live(); zone = blocks[slot]
	for q in zone.pois:
		if q.kind in ["camp", "bossroom", "room", "dboss"]: q.done = false; q["held"] = false
		if q.kind == "dgate" and q.get("shut", false) and gate_free(q): _gate_open(q)
	zone.pois = zone.pois.filter(func(q): return str(q.id) != "relic" and not str(q.id).ends_with(":out")); zone["spoils"] = false
	player.position = _beside(Vector2(zone.entry.x * T + 8, zone.entry.y * T + 8)); player.vel = Vector2.ZERO; player.iframes = 1.0
	if p.kind in ["cave", "mouth"]: _chart_start(); G.state.stats.caves += 1; G.flag("cave")      # 1.13.2: a small cave counts as going underground too, not only a dungeon
	if p.kind == "mouth":
		G.tip("delve", "Beat the leader to open the boss gate. Follow the gold marker.")
	G.tip("under", "The lit ladder is the way out.")
	_limits(); _update_chunks(true); Sfx.play("ui_open"); G.changed.emit()

func charted() -> bool:
	## Whether the place you are in has a chart: a zone's dungeon and a secret cave do.
	return not zone.is_empty() and String(zone.get("kind", "")) in ["delve", "grotto"] and zone.has("plan") and delve_tex != null

func _chart_start() -> void:
	## The chart of a dungeon or a cave. The whole lie of the place is on it from the first step, drawn dim: every hall and every passage, so the way on and
	## the way back can be read off it. What you have walked through is drawn bright, and stays bright for the rest of the sitting.
	var r: Rect2i = zone.rect; delve_map = Image.create(r.size.x, r.size.y, false, Image.FORMAT_RGBA8); delve_tex = ImageTexture.create_from_image(delve_map); delve_t = 0.0
	var plan0: PackedByteArray = zone.plan; var hot0: bool = String(DB.DUNGEON[String(zone.biome)].pool) == "lava"
	for y in r.size.y:
		for x in r.size.x:
			var v0 := plan0[y * r.size.x + x]
			if v0 > 0: delve_map.set_pixel(x, y, (Color("6a3222") if hot0 else Color("2c3a56")) if v0 == 3 else Color("5a5064"))
	if not zone.has("seen"): var sn := PackedByteArray(); sn.resize((r.size.x / 4) * (r.size.y / 4)); sn.fill(0); zone["seen"] = sn
	var seen: PackedByteArray = zone.seen
	for i in seen.size():
		if seen[i] == 1: _chart_cell(i % (r.size.x / 4), i / (r.size.x / 4))
	delve_tex.update(delve_map)

func _chart_cell(cx: int, cy: int) -> void:
	var r: Rect2i = zone.rect; var plan: PackedByteArray = zone.plan; var hot: bool = String(DB.DUNGEON[String(zone.biome)].pool) == "lava"
	for y in range(cy * 4, cy * 4 + 4):
		for x in range(cx * 4, cx * 4 + 4):
			var v := plan[y * r.size.x + x]
			if v > 0: delve_map.set_pixel(x, y, (Color("c8562a") if hot else Color("46689a")) if v == 3 else Color("b8a8c2"))

func _chart_tick(dt: float) -> void:
	## What is within sight of anyone down here goes on the chart.
	if not charted() or delve_map == null or not zone.has("seen"): return
	delve_t -= dt
	if delve_t > 0.0: return
	delve_t = 0.2; var r: Rect2i = zone.rect; var cw := r.size.x / 4; var ch := r.size.y / 4; var seen: PackedByteArray = zone.seen; var new := false
	for pl in players_here():
		if not is_instance_valid(pl): continue
		var pc := (tile_of(pl.position) - r.position) / 4
		for cy in range(maxi(0, pc.y - 4), mini(ch, pc.y + 5)):
			for cx in range(maxi(0, pc.x - 6), mini(cw, pc.x + 7)):
				if seen[cy * cw + cx] == 0: seen[cy * cw + cx] = 1; _chart_cell(cx, cy); new = true
	if new: zone["seen"] = seen; delve_tex.update(delve_map)

func chart_seen(t: Vector2i) -> bool:
	## Has this tile of the dungeon you are in been seen yet?
	if zone.is_empty() or not zone.has("seen"): return false
	var r: Rect2i = zone.rect; var c := (t - r.position) / 4
	return c.x >= 0 and c.y >= 0 and c.x < r.size.x / 4 and c.y < r.size.y / 4 and (zone.seen as PackedByteArray)[c.y * (r.size.x / 4) + c.x] == 1

func task_here() -> String:
	## What the Task line says instead of the journal's goal: in a dungeon, what the dungeon wants of you. Empty anywhere else.
	if zone.is_empty() or String(zone.get("kind", "")) != "delve": return ""
	var b := String(zone.biome)
	if not G.state.poi.has("lead_" + b):
		var low: bool = not G.state.poi.has("ward1_" + b); var wk := ("ward1_" if low else "ward2_") + b
		if not G.state.poi.has(wk):
			var l := locks_left(wk)
			match String(zone.get("locks", "keepers")):
				"glowcap": return "Glowcaps awake: %d of %d" % l
				"gravelight": return "Grave lights out: %d of %d" % l
			return "Beat both Gate Captains to open the inner gates" if low else "Beat the Warden in the middle chamber"
		return "Beat %s. Follow the gold marker" % String(DB.species[G.zone_foe(b, "f3")].name)
	if poi_day("isle_" + b) + 3 <= int(G.state.day): return "Beat %s, behind the gate" % String(DB.ISLE_BOSS_NAME[b])
	return "Beat the enemies that are left for more essence"

func delve_goal() -> Vector2i:
	## Where the dungeon you are in wants you next: its leader's hall, then its boss. (-1, -1) once both are beaten.
	if zone.is_empty() or String(zone.get("kind", "")) != "delve": return Vector2i(-1, -1)
	var b := String(zone.biome)
	if not G.state.poi.has("lead_" + b):
		var q := _next_lock()                                          # 1.1.0: first what holds the nearer lock
		if not q.is_empty(): return Vector2i(int(q.tx), int(q.ty))
		return zone.hall
	if poi_day("isle_" + b) + 3 <= int(G.state.day): return zone.lair
	return Vector2i(-1, -1)

func exit_pos() -> Vector2:
	## Where the way out of the place you are in stands.
	return Vector2(zone.entry.x * T + 8, zone.entry.y * T + 8) if not zone.is_empty() else Vector2.ZERO

func leave() -> void:
	if dig != null and dig.on(): dig.go_up(); return
	Plans.settle(hud)
	var from_shop := in_shop(); var from_house := in_house() != ""
	_clear_live(); zone = {}; player.position = return_pos; player.vel = Vector2.ZERO; _limits(); bake_view(); Sfx.play("ui_close"); G.changed.emit()      # 0.92.0 round 3: out of a dungeon or cave too
	if from_house: _update_chunks(true); town.room.queue_redraw()
	if from_shop: _update_chunks(true); G.tip("city", "Win booster packs at the Gilded Hand, on the square. Press %s for the map." % G.key_name("map"))

func _beside(pos: Vector2) -> Vector2:
	## A free spot a step away from something you have just come down or out of, so you stand next to it and not on it.
	for ring in [20.0, 28.0, 36.0]:
		for a in [PI * 0.5, PI * 0.25, PI * 0.75, 0.0, PI, -PI * 0.25, -PI * 0.75, -PI * 0.5]:
			var q = pos + Vector2.from_angle(a) * ring
			if free_at(q, 6.0): return q
	return _free_near(pos)

func _free_near(pos: Vector2) -> Vector2:
	for ring in range(1, 6):
		for a in 8:
			var q := pos + Vector2.UP.rotated(a * TAU / 8.0) * ring * 14.0
			if free_at(q, 6.0): return q
	return pos

func _clear_live() -> void:
	for id in live.keys(): _poi_free(id)
	for c in creatures:
		if is_instance_valid(c): c.queue_free()
	creatures.clear(); boss = null
	for lp in lurk_patches: lp.free_all()
	lurk_patches.clear(); decoys.clear()
	for k in chunks.keys(): _drop_chunk(k)

func _put(x: int, y: int, g: int, b: int, s: int) -> void:
	var i := y * N + x; ground[i] = g; biome[i] = b; solid[i] = s

func _gen_block(p: Dictionary) -> Dictionary:
	var slot := int(p.slot); var S := DB.BLOCK
	var bx := (slot % (N / S)) * S; var by := OH + (slot / (N / S)) * S
	var rng := RandomNumberGenerator.new(); rng.seed = hash([int(G.state.seed), "block", slot])
	var cave: bool = p.kind == "cave"; var is_vault: bool = p.kind == "vault"; var wall: int = gi.cave_wall if cave else gi.ruin_wall; var floor_: int = gi.cave_floor if cave else gi.ruin_floor
	for cy in range(by / 16, (by + S) / 16):
		for cxx in range(bx / 16, (bx + S) / 16): cgen[cy * CW + cxx] = 1
	for y in range(by, by + S):
		for x in range(bx, bx + S): _put(x, y, wall, 12 if cave else 13, 1)
	var info := {"slot": slot, "kind": p.kind, "biome": p.biome, "poi": int(p.id), "rect": Rect2i(bx, by, S, S), "level": (11 + 4 * int(G.state.ngplus)) if is_vault else G.level_of(p.biome) + (1 if cave else 2), "vault": is_vault, "pois": [], "entry": Vector2i(bx + S / 2, by + S - 10)}
	var open := PackedByteArray(); open.resize(S * S); open.fill(0)
	if cave:
		var M := 76
		for y in range(6, M - 6):
			for x in range(6, M - 6): open[y * S + x] = 1 if rng.randf() < 0.56 else 0
		for it in 5:
			var nxt := open.duplicate()
			for y in range(6, M - 6):
				for x in range(6, M - 6):
					var n := 0
					for dy in range(-1, 2):
						for dx in range(-1, 2): n += open[(y + dy) * S + x + dx]
					nxt[y * S + x] = 1 if n >= 5 else 0
			open = nxt
		# keep the region connected to the middle
		var seen := PackedByteArray(); seen.resize(S * S); seen.fill(0); var start := Vector2i(M / 2, M / 2)
		for r in 30:
			if open[start.y * S + start.x] == 1: break
			start += Vector2i(rng.randi_range(-2, 2), rng.randi_range(-2, 2))
		open[start.y * S + start.x] = 1
		var stack: Array[Vector2i] = [start]; seen[start.y * S + start.x] = 1; var cells: Array[Vector2i] = []
		while not stack.is_empty():
			var c: Vector2i = stack.pop_back(); cells.append(c)
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var q: Vector2i = c + d
				if q.x > 4 and q.y > 4 and q.x < M - 4 and q.y < M - 4 and open[q.y * S + q.x] == 1 and seen[q.y * S + q.x] == 0: seen[q.y * S + q.x] = 1; stack.append(q)
		var ox := bx + (S - M) / 2; var oy := by + (S - M) / 2
		for c in cells: _put(ox + c.x, oy + c.y, floor_, 12, 0)
		var low := cells[0]
		for c in cells:
			if c.y > low.y: low = c
		info.entry = Vector2i(ox + low.x, oy + low.y)
		for i in 4:
			var far := cells[rng.randi_range(0, cells.size() - 1)]
			for tries in 12:
				var c2 := cells[rng.randi_range(0, cells.size() - 1)]
				if Vector2(c2 - low).length() > Vector2(far - low).length(): far = c2
			info.pois.append({"id": "%d:c%d" % [slot, i], "kind": "chest", "tx": ox + far.x, "ty": oy + far.y, "biome": p.biome})
	else:
		var rooms: Array[Rect2i] = [Rect2i(S / 2 - 6, S - 22, 12, 10), Rect2i(S / 2 - 11, 8, 22, 17)]
		for tries in 220:
			if rooms.size() >= 11: break
			var r := Rect2i(rng.randi_range(8, S - 26), rng.randi_range(30, S - 36), rng.randi_range(10, 17), rng.randi_range(9, 13)); var ok := true
			for o in rooms:
				if r.grow(4).intersects(o): ok = false
			if ok: rooms.append(r)
		var mid := rooms.slice(2); mid.sort_custom(func(a, b): return a.position.y > b.position.y)
		var chain: Array[Rect2i] = [rooms[0]]; chain.append_array(mid); chain.append(rooms[1])
		for r in chain:
			for y in range(r.position.y, r.end.y):
				for x in range(r.position.x, r.end.x): _put(bx + x, by + y, floor_, 13, 0)
		for i in chain.size() - 1:
			var a := chain[i].get_center(); var b := chain[i + 1].get_center()
			for x in range(min(a.x, b.x) - 2, max(a.x, b.x) + 2):
				for w in range(-2, 2): _put(bx + x, by + a.y + w, floor_, 13, 0)
			for y in range(min(a.y, b.y) - 2, max(a.y, b.y) + 2):
				for w in range(-2, 2): _put(bx + b.x + w, by + y, floor_, 13, 0)
		info.entry = Vector2i(bx + chain[0].get_center().x, by + chain[0].end.y - 2)
		for i in range(1, chain.size() - 1):
			var c := chain[i].get_center()
			info.pois.append({"id": "%d:m%d" % [slot, i], "kind": "camp", "tx": bx + c.x, "ty": by + c.y, "n": rng.randi_range(3, 5), "done": false})
			if i % 3 == 0: info.pois.append({"id": "%d:c%d" % [slot, i], "kind": "chest", "tx": bx + chain[i].position.x + 1, "ty": by + chain[i].position.y + 1, "biome": p.biome})
		var bc := chain[-1].get_center()
		info.pois.append({"id": "%d:boss" % slot, "kind": "bossroom", "tx": bx + bc.x, "ty": by + bc.y, "done": false})
	info.pois.append({"id": "%d:exit" % slot, "kind": "stairs", "tx": info.entry.x, "ty": info.entry.y})
	return info

# ------------------------------------------------------------------ a secret cave
func _gen_grotto(p: Dictionary) -> Dictionary:
	## A small cave under the zone, dug to one of the twelve plans of UnderPlans.CAVES in the zone's own rock and furnished the way its dungeon is. Each
	## plan is used by two zones, the second time the other way round. Four bands, the last a champion's, are back each morning and pay as a dungeon's do.
	## The two chests are there once.
	var slot := int(p.slot); var S := DB.BLOCK; var bx := (slot % (N / S)) * S; var by := OH + (slot / (N / S)) * S
	var b := String(p.biome); var bi := ALLB.find(b); var rng := RandomNumberGenerator.new(); rng.seed = hash([int(G.state.seed), "grotto", slot])
	var k0 := slot - Grotto.FIRST_SLOT; var P: Dictionary = UnderPlans.CAVES[k0 % UnderPlans.CAVES.size()]; var flip := k0 >= UnderPlans.CAVES.size()
	var at := func(q: Array) -> Vector2i: return Vector2i(S - 1 - int(q[0]) if flip else int(q[0]), int(q[1]))
	_dw = S; _dh = S; _dg = PackedByteArray(); _dg.resize(S * S); _dg.fill(0); _dflip = flip
	var salt := float(rng.randi_range(0, 999)); var boards := _dig_plan(P.dig, salt); var entry: Vector2i = at.call(P.entry)
	var hoard_t := _back_of(at.call(P.hoard), 13, 9); var less_t := _back_of(at.call(P.less), 8, 7)
	var info := {"slot": slot, "kind": "grotto", "biome": b, "poi": int(p.id), "rect": Rect2i(bx, by, S, S), "level": G.level_of(b) + 1, "vault": false, "pois": [], "entry": Vector2i(bx + entry.x, by + entry.y),
		"name": String(p.get("name", "A hidden cave")), "spoils": false, "hoard": Vector2i(bx + hoard_t.x, by + hoard_t.y + 1), "foes": 0, "shape": String(P.name), "rooms": []}
	info["plan"] = _lay_under(b, bx, by, slot, boards, [], bi)
	# ---- who is in it: four bands, the last the champion's
	var big_b: bool = int(DB.species[G.zone_foe(b, "mB")].tier) >= 3; var kb := 9000 + slot * 10; var spots: Array = []
	for q in P.bands: spots.append(_dug_near(at.call(q), 1, 8)); info.rooms.append({"c": Vector2i(bx, by) + _dug_near(at.call(q), 1, 8), "name": "band%d" % spots.size()})
	var band := func(k: int, who: Array, up: int, more_: Dictionary = {}) -> void:
		var c: Vector2i = spots[k - 1]
		var q := {"id": "%d:r%d" % [slot, k], "kind": "room", "i": kb + k, "tx": bx + c.x, "ty": by + c.y, "who": who, "up": up, "rx": 3.0, "ry": 2.4, "done": false, "see": 300.0}
		q.merge(more_); info.pois.append(q); info.foes = int(info.foes) + who.size()
	band.call(1, ["mA", "mA"], 0, {"vermin": 1})
	band.call(2, ["mA", "mA", "mA"], 0, {"plan": "lurk", "hide": "bones"})
	var rt: Array = []
	for q in P.route: rt.append(Vector2i(bx, by) + _dug_near(at.call(q), 1, 6))
	band.call(3, ["mB", "mA"] if big_b else ["mB", "mA", "mA"], 1, {"plan": "patrol", "route": rt})
	band.call(4, ["mB", "mA", "mA"] if big_b else ["mB", "mB", "mA"], 1, {"elite": true, "warden": true, "title": "Cave Champion", "vermin": 1})
	# ---- the hoard at the back of the last chamber, the lesser chest in a place of its own; spike plates in the ways, and whatever else the zone's caves have
	info.pois.append({"id": "%d:c0" % slot, "kind": "chest", "tx": bx + hoard_t.x, "ty": by + hoard_t.y, "biome": b, "cache": 3})
	info.pois.append({"id": "%d:c1" % slot, "kind": "chest", "tx": bx + less_t.x, "ty": by + less_t.y, "biome": b, "cache": 1})
	info.rooms.append({"c": Vector2i(bx + less_t.x, by + less_t.y + 1), "name": "less"})
	var dmg: float = G.c_atk(G.make_inst(G.zone_foe(b, "mA"), G.level_of(b) + 1, 1.0)) * 0.9
	_trap_rows(info, P.traps, dmg)
	var used: Dictionary = {hoard_t: true, less_t: true}
	var ob: Vector2i = at.call(P.ore); info.rooms.append({"c": Vector2i(bx, by) + _dug_near(ob, 1, 8), "name": "ore"})
	for k in 3: var ot := _back_of(ob + Vector2i(k * 3 - 3, 0), 3, 6); used[ot] = true; _deco(bx + ot.x, by + ot.y, String(DB.ORE_NODE[G.region_of(b)]))
	var thing := String(UnderPlans.CAVE_THINGS.get(b, ""))
	if thing != "":
		var n := 0
		for tries in 260:
			var q := Vector2i(rng.randi_range(8, S - 9), rng.randi_range(12, S - 16))
			if _dg[q.y * S + q.x] != 1 or used.has(q) or (q - entry).length() < 9.0 or (q - hoard_t).length() < 6.0: continue
			var ok := true
			for u in used:
				if (Vector2i(u) - q).length() < 9.0: ok = false; break
			if not ok: continue
			used[q] = true; n += 1; info.pois.append({"id": "%d:%s%d" % [slot, thing, n], "kind": thing, "tx": bx + q.x, "ty": by + q.y, "dmg": dmg})
			if n >= 11: break
	_dress_under(info, b, false, used, rng)
	info.pois.append({"id": "%d:exit" % slot, "kind": "stairs", "tx": info.entry.x, "ty": info.entry.y})
	return info

# ------------------------------------------------------------------ digging and furnishing any place underground (1.8.0)
var _dflip := false                 # the plan being dug is laid the other way round
func _dig_plan(ops: Array, salt: float) -> Array:
	## Digs a plan of UnderPlans into _dg, stroke by stroke. Gives back the tiles of its boardwalks.
	var boards := []; var k := 0; var W := _dw
	var fx_ := func(x: float) -> float: return W - 1 - x if _dflip else x
	for o in ops.filter(func(q): return String(q[0]) != "b") + ops.filter(func(q): return String(q[0]) == "b"):      # the boardwalks last: they reach from shore to shore
		k += 1; var s := salt + k * 7.3; var what := String(o[0])
		match what:
			"r", "h": _dig_room(Vector2i(int(fx_.call(o[1])), int(o[2])), int(o[3]), int(o[4]), what == "h", s)
			"w":
				for i in (o[1] as Array).size() - 1: _dig_way(Vector2(fx_.call(o[1][i][0]), o[1][i][1]), Vector2(fx_.call(o[1][i + 1][0]), o[1][i + 1][1]), false, s + i * 1.9, float(o[2]))
			"s", "b":
				var hw := 1 if what == "b" else int(round(float(o[2])))
				for i in (o[1] as Array).size() - 1:
					var a := Vector2(fx_.call(o[1][i][0]), o[1][i][1]); var z := Vector2(fx_.call(o[1][i + 1][0]), o[1][i + 1][1]); var n := maxi(1, int(maxf(absf(a.x - z.x), absf(a.y - z.y))))
					for j in n + 1:
						var q := Vector2i(a.lerp(z, j / float(n)).round())
						for dy in range(-hw, hw + 1):
							for dx in range(-hw, hw + 1):
								var x := q.x + dx; var y := q.y + dy
								if x < 3 or y < 3 or x >= W - 3 or y >= _dh - 3: continue
								if what == "b" and _dg[y * W + x] == 3: boards.append(Vector2i(x, y))
								_dig(x, y, 2 if what == "b" or hw == 1 or maxi(absi(dx), absi(dy)) == 0 else 1)
			"o", "@":
				var turns := float(o[7]) if what == "@" else (float(o[7]) - float(o[6])) / 360.0; var a0 := 90.0 if what == "@" else float(o[6]); var n := int(520.0 * maxf(0.2, turns)); var wide := float(o[8]) if what == "@" else float(o[5]); var ir := int(ceil(wide)) + 1
				for i in n + 1:
					var t := i / float(n); var rx := lerpf(float(o[3]), float(o[5]), t) if what == "@" else float(o[3]); var ry := lerpf(float(o[4]), float(o[6]), t) if what == "@" else float(o[4])
					var an := deg_to_rad(a0 + 360.0 * turns * t); var q := Vector2(fx_.call(float(o[1]) + cos(an) * rx), float(o[2]) + sin(an) * ry); var rr := wide + (0.0 if what == "o" and wide >= 5.0 else 0.8 * sin(t * 40.0 + salt))
					for dy in range(-ir, ir + 1):
						for dx in range(-ir, ir + 1):
							var dd := Vector2(dx, dy).length()
							if dd <= rr: _dig(int(round(q.x)) + dx, int(round(q.y)) + dy, 2 if dd <= 1.0 else 1)
			"p", "P", "x":
				var c := Vector2i(int(fx_.call(o[1])), int(o[2])); var prx := float(o[3]); var pry := float(o[4])
				for y in range(c.y - int(pry) - 3, c.y + int(pry) + 4):
					for x in range(c.x - int(prx) - 3, c.x + int(prx) + 4):
						if x < 4 or y < 4 or x >= W - 4 or y >= _dh - 4: continue
						var ex := float(x - c.x) / prx; var ey := float(y - c.y) / pry
						if ex * ex + ey * ey > 1.0 + 0.28 * n_det.get_noise_2d(x * 3.0 + salt, y * 3.0): continue
						if what == "p":
							if _dg[y * W + x] != 1: continue
							var near_way := false
							for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1)]:
								if _dg[(y + d.y) * W + x + d.x] == 2: near_way = true
							if near_way and (x - c.x) * (x - c.x) + (y - c.y) * (y - c.y) > 8: continue
						_dg[y * W + x] = 0 if what == "x" else 3
	return boards

func _lay_under(b: String, bx: int, by: int, slot: int, boards: Array, ice: Array, bi: int) -> PackedByteArray:
	## Turns what has been dug into ground: the zone's rock, its floor, a worn way down the middle of it, its water. Gives back the chart: rock, floor, way, pool.
	var D: Dictionary = DB.DUNGEON[b]; var W := _dw; var H := _dh; var wall: int = gi[String(D.wall)]; var fl: int = gi[String(D.floor)]; var alt: int = gi[String(D.alt)]; var liquid: int = gi[String(D.pool)] if String(D.pool) != "" else gi.water
	for cy in range(by / 16, (by + H) / 16):
		for cxx in range(bx / 16, (bx + W) / 16): cgen[cy * CW + cxx] = 1
	var laid := int(gi[{"autumn": "ruin_floor", "barrens": "tomb_floor"}[b]]) if W == DB.DELVE_W and b in ["autumn", "barrens"] else -1; var way := PackedByteArray(); way.resize(W * H)
	if laid >= 0:
		for y in range(2, H - 2):
			for x in range(2, W - 2):
				if _dg[y * W + x] == 2:
					for dy in range(-1, 2):
						for dx in range(-1, 2): way[(y + dy) * W + x + dx] = 1
	for y in H:
		for x in W:
			var v := _dg[y * W + x]; placed.erase((by + y) * N + bx + x)
			if v == 0: _put(bx + x, by + y, wall, bi, 1); continue
			if v == 3: _put(bx + x, by + y, liquid, bi, 1); continue
			var n := n_det.get_noise_2d((bx + x) * 2.6, (by + y) * 3.4 + slot * 31.0) + 0.12 * n_det.get_noise_2d((bx + x) * 8.0, (by + y) * 8.0)
			var g := alt if n > 0.30 else fl
			if laid >= 0 and way[y * W + x] == 1 and n_det.get_noise_2d((bx + x) * 11.0, (by + y) * 11.0) > -0.30: g = laid      # a built place has a paved way down the middle of it, with gaps worn in it
			_put(bx + x, by + y, g, bi, 0)
	for q in ice:
		for y in range(int(q[1]) - int(q[3]) - 2, int(q[1]) + int(q[3]) + 3):
			for x0 in range(int(q[0]) - int(q[2]) - 3, int(q[0]) + int(q[2]) + 4):
				var x: int = W - 1 - x0 if _dflip else x0; var ex := (x0 - int(q[0])) / float(q[2]); var ey := (y - int(q[1])) / float(q[3])
				if x > 3 and x < W - 4 and _dg[y * W + x] in [1, 2] and ex * ex + ey * ey <= 1.0 + 0.35 * n_det.get_noise_2d(x * 3.0, y * 3.0): ground[(by + y) * N + bx + x] = gi.ice
	for t in boards: ground[(by + t.y) * N + bx + t.x] = gi.bridge
	return _dg.duplicate()

func _back_of(c: Vector2i, rx: int, ry: int) -> Vector2i:
	## The middle of the wall at the back of a chamber: floor with rock behind it. c itself if there is none.
	var best := Vector2i(-1, -1)
	for y in range(maxi(5, c.y - ry - 3), c.y + 2):
		for x in range(maxi(5, c.x - rx), mini(_dw - 5, c.x + rx + 1)):
			if _dg[y * _dw + x] in [1, 2] and _dg[(y - 1) * _dw + x] == 0 and _dg[(y + 1) * _dw + x] in [1, 2] and (best.x < 0 or absi(x - c.x) < absi(best.x - c.x)): best = Vector2i(x, y)
		if best.x >= 0 and absi(best.x - c.x) <= 2: break
	return best if best.x >= 0 else c

func _trap_rows(info: Dictionary, rows: Array, dmg: float) -> void:
	## Rows of spike plates right across a passage: [x, y, "h" side by side, or "v" one above another].
	var r: Rect2i = info.rect; var n := 0
	for q in rows:
		var c := _dug_near(Vector2i(_dw - 1 - int(q[0]) if _dflip else int(q[0]), int(q[1])), 2, 6); var sd := Vector2i(1, 0) if String(q[2]) == "h" else Vector2i(0, 1)
		for k in range(-3, 4):
			var t := c + sd * k
			if _dg[t.y * _dw + t.x] in [1, 2] and not placed.has((r.position.y + t.y) * N + r.position.x + t.x):
				info.pois.append({"id": "%d:t%d" % [int(info.slot), n], "kind": "trap", "tx": r.position.x + t.x, "ty": r.position.y + t.y, "dmg": dmg, "phase": 0.32 * (k + 3)}); n += 1

func _dress_under(info: Dictionary, b: String, halls: bool, used: Dictionary, rng: RandomNumberGenerator) -> void:
	## Furnishes what has been dug: lights on the back walls, all the way through; what the zone keeps underground against them; pointed rocks along the sides
	## of a dug place, pillars down a built one; and what lies about on the floor, in drifts.
	var D: Dictionary = DB.DUNGEON[b]; var bx: int = info.rect.position.x; var by: int = info.rect.position.y; var W := _dw; var H := _dh; var stand: Array = D.stand
	var lamp := UnderPlans.sconce(b); var stal := String(UnderPlans.STALAG[b]); var clear := {}
	for q in info.pois:
		if String(q.kind) in ["chest", "trap", "dgate", "stairs", "switch", "puff", "spring"]:
			for dy in range(-1, 2):
				for dx in range(-1, 2): clear[Vector2i(int(q.tx) - bx + dx, int(q.ty) - by + dy)] = true
	for q in info.pois:                                                # and nothing in the track of a stone
		if String(q.kind) == "roller":
			for i in (q.path as Array).size() - 1:
				var a := Vector2(Vector2i(q.path[i]) - Vector2i(bx, by)); var z := Vector2(Vector2i(q.path[i + 1]) - Vector2i(bx, by))
				for j in int(a.distance_to(z)) + 1:
					var m := Vector2i(a.lerp(z, j / maxf(1.0, a.distance_to(z))).round())
					for dy in range(-1, 2):
						for dx in range(-1, 2): clear[m + Vector2i(dx, dy)] = true
	var backs: Array[Vector2i] = []; var sides: Array[Vector2i] = []; var open: Array[Vector2i] = []
	for y in range(5, H - 5):
		for x in range(5, W - 5):
			var v := _dg[y * W + x]
			if v != 1 and v != 2: continue
			var t := Vector2i(x, y)
			if clear.has(t) or used.has(t): continue
			if _dg[(y - 1) * W + x] == 0:
				if _dg[(y + 1) * W + x] in [1, 2] and _dg[(y - 2) * W + x] == 0 and _dg[(y - 3) * W + x] == 0: backs.append(t)
			elif v == 1 and (_dg[y * W + x - 1] == 0 or _dg[y * W + x + 1] == 0) and _dg[(y + 1) * W + x] in [1, 2]: sides.append(t)
			elif v == 1: open.append(t)
	var lit: Array[Vector2i] = []; var gap := 8 if halls else 9
	for t in backs:                                                    # a light every so often along every wall that faces you
		var ok := true
		for u in lit:
			if absi(u.x - t.x) + absi(u.y - t.y) * 2 < gap: ok = false; break
		if ok and _deco(bx + t.x, by + t.y, lamp): lit.append(t)
	for t in backs:
		if placed.has((by + t.y) * N + bx + t.x) or rng.randf() > 0.17: continue
		_deco(bx + t.x, by + t.y, String(stand[rng.randi_range(0, stand.size() - 1)]))
	for t in sides:
		if rng.randf() < (0.05 if halls else 0.2): _deco(bx + t.x, by + t.y, stal if not halls else ["urn", "crate", "barrel"][rng.randi_range(0, 2)])
	var strew: Dictionary = D.strew; var total := 0.0
	for id in strew: total += float(strew[id])
	for t in open:
		if rng.randf() > (0.15 if n_det.get_noise_2d((bx + t.x) * 5.0, (by + t.y) * 5.0) > 0.22 else 0.007): continue
		var r := rng.randf() * total
		for id in strew:
			r -= float(strew[id])
			if r <= 0.0: _deco(bx + t.x, by + t.y, String(id)); break

# ------------------------------------------------------------------ digging a zone's dungeon
var _dg := PackedByteArray()        # the block being dug: 0 rock, 1 floor, 2 floor on the way through (kept clear), 3 a pool
var _dw := 0; var _dh := 0          # and how many tiles wide and tall it is

func _dig(x: int, y: int, v: int) -> void:
	if x < 3 or y < 3 or x >= _dw - 3 or y >= _dh - 3: return
	if _dg[y * _dw + x] < v or _dg[y * _dw + x] == 3: _dg[y * _dw + x] = v      # 1.8.0: a stroke of floor goes over water: an island, a boardwalk

func _dig_room(c: Vector2i, rx: int, ry: int, halls: bool, salt: float) -> void:
	## One chamber. A built one is square with its corners cut off; a dug one is round, with bays and bulges.
	var cut := 3 if rx >= 12 else 2
	var mx := rx / 6 + 3; var my := ry / 6 + 3
	for y in range(c.y - ry - my, c.y + ry + my + 1):
		for x in range(c.x - rx - mx, c.x + rx + mx + 1):
			if halls:
				var ax := absi(x - c.x); var ay := absi(y - c.y)
				if ax <= rx and ay <= ry and (rx - ax) + (ry - ay) >= cut: _dig(x, y, 1)
			else:
				var dx := float(x - c.x) / float(rx); var dy := float(y - c.y) / float(ry)
				if dx * dx + dy * dy <= 0.86 + 0.20 * n_det.get_noise_2d(x * 2.3 + salt, y * 2.3 - salt) + 0.22 * n_det.get_noise_2d(x * 0.55 - salt, y * 0.55 + salt): _dig(x, y, 1)
	for y in range(c.y - 2, c.y + 3):
		for x in range(c.x - 2, c.x + 3): _dig(x, y, 2)

func _dig_way(a: Vector2, z: Vector2, halls: bool, salt: float, wide := 3.6) -> void:
	## The opening from one chamber to the next: wide enough to fight in. Built places run straight, along and then up; dug ones wander, and swell and narrow as they go.
	if halls:
		var hw := int(round(wide))
		for x in range(int(minf(a.x, z.x)) - hw, int(maxf(a.x, z.x)) + hw):
			for w in range(-hw, hw): _dig(x, int(a.y) + w, 2 if w in [-1, 0] else 1)
		for y in range(int(minf(a.y, z.y)) - hw, int(maxf(a.y, z.y)) + hw):
			for w in range(-hw, hw): _dig(int(z.x) + w, y, 2 if w in [-1, 0] else 1)
		return
	var n := maxi(2, int(a.distance_to(z) * 2.0)); var side := (z - a).normalized().orthogonal(); var amp := clampf(a.distance_to(z) * 0.07, 2.0, 6.0)
	for i in n + 1:
		var t := i / float(n); var q := a.lerp(z, t) + side * sin(t * PI * 3.0 + salt) * amp * sin(t * PI)
		var rr := wide + (0.9 if wide < 4.0 else 2.4) * sin(t * PI * 5.0 + salt * 1.3); rr = maxf(rr, 1.5); var ir := int(ceil(rr)) + 1      # the great openings of a cave are galleries in their own right
		for dy in range(-ir, ir + 1):
			for dx in range(-ir, ir + 1):
				var dd := Vector2(dx, dy).length()
				if dd <= rr: _dig(int(q.x) + dx, int(q.y) + dy, 2 if dd <= 1.3 else 1)

func _dug_near(c: Vector2i, want: int, reach := 12) -> Vector2i:
	## The nearest tile to c that was dug as `want` (1 open floor, 2 the way through). c itself if there is none within reach.
	for r in reach + 1:
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if maxi(absi(dx), absi(dy)) != r: continue
				var x := c.x + dx; var y := c.y + dy
				if x >= 4 and y >= 4 and x < _dw - 4 and y < _dh - 4 and _dg[y * _dw + x] == want: return Vector2i(x, y)
	return c

func _deco(tx: int, ty: int, id: String) -> bool:
	## Sets one thing down in a dungeon, exactly here. False if there is no room for it.
	var i := ty * N + tx
	if not DB.props.has(id) or placed.has(i) or solid[i] != 0: return false
	var m: Dictionary = DB.props[id]
	if m.get("foot") != null and m.harvest == null:
		var fw := int(m.foot[0]); var x0 := tx - (fw - 1) / 2
		for xx in range(x0, x0 + fw):
			if solid[ty * N + xx] != 0 or placed.has(ty * N + xx): return false
		for xx in range(x0, x0 + fw): solid[ty * N + xx] = 4
	placed[i] = id; return true

func _gen_delve(p: Dictionary) -> Dictionary:
	## A zone's dungeon. 1.8.0: each of the four is its own place, drawn by hand (UnderPlans.DELVES): a ring barrow, a lake of islands, a church of bones,
	## a frozen gorge. All are won the same way: two parts below, each with half of a lock; the middle, past two gates; the upper part, past two more, with
	## the leader's hall at its head; and past the last gate, barred until the leader has been beaten, the zone's boss. Off to one side is a strongroom
	## with a champion before its chest; off to the other, a spring; and two vaults off the upper part.
	var slot := int(p.slot); var W := DB.DELVE_W; var H := DB.DELVE_H; var bx := (slot % DB.DELVE_ROW) * W; var by := OH + (slot / DB.DELVE_ROW) * H
	var b := String(p.biome); var P: Dictionary = UnderPlans.DELVES.get(b, UnderPlans.DELVES.autumn); var D: Dictionary = DB.DUNGEON[b]; var rng := RandomNumberGenerator.new(); rng.seed = hash([int(G.state.seed), "delve", b])
	var bi := ALLB.find(b); var halls: bool = String(D.style) == "halls"; var salt := float(rng.randi_range(0, 999)); var flip := rng.randf() < 0.5
	var at := func(q: Array) -> Vector2i: return Vector2i(W - 1 - int(q[0]) if flip else int(q[0]), int(q[1]))
	_dw = W; _dh = H; _dg = PackedByteArray(); _dg.resize(W * H); _dg.fill(0); _dflip = flip
	var boards := _dig_plan(P.dig, salt); var entry: Vector2i = at.call(P.entry); var boss_c: Vector2i = at.call(P.boss); var rooms: Array[Vector2i] = []; var size: Array[Vector2i] = []; var theme: Array = []
	for q in P.rooms: rooms.append(at.call(q)); size.append(Vector2i(int(q[2]), int(q[3]))); theme.append(String(q[4]))
	for q in P.gates:                                                  # each gate stands in a neck three wide, with rock to either side of it for its lights to hang on
		var gc: Vector2i = at.call(q)
		for y in range(gc.y - 2, gc.y + 2):
			for x in range(gc.x - 5, gc.x + 6):
				if absi(x - gc.x) > 1 and _dg[y * W + x] != 3: _dg[y * W + x] = 0
	var plan := _lay_under(b, bx, by, slot, boards, P.get("ice", []), bi); var alt: int = gi[String(D.alt)]
	# 1.7.0: the boss's chamber has a floor somebody laid: a paved oval with a worn band about it, just as wide as the ring that closes there
	var pave: int = gi.tomb_floor if b in ["barrens", "desert"] else gi.ruin_floor
	for y in range(boss_c.y - 11, boss_c.y + 12):
		for x in range(boss_c.x - 16, boss_c.x + 17):
			var er := Vector2((x - boss_c.x) / 12.6, (y - boss_c.y) / 8.7).length() + 0.03 * n_det.get_noise_2d(x * 9.0, y * 9.0)
			if _dg[y * W + x] in [1, 2] and er < 1.14: ground[(by + y) * N + bx + x] = pave if er < 1.0 or absi(x - boss_c.x) < 2 else alt
	# ---- who is down here. A camp is held by the zone's folk (f1, f2), a den by its monsters (mA the lesser, mB the greater); the middle chamber has both.
	# Their leader (f3) keeps the hall with his guard. Bands stand in the chambers and at posts all along the ways between them.
	var danger := int(G.biome_level.get(b, 1)); var big_b: bool = int(DB.species[G.zone_foe(b, "mB")].tier) >= 3; var more: bool = danger >= 4
	var info := {"slot": slot, "kind": "delve", "biome": b, "poi": int(p.id), "rect": Rect2i(bx, by, W, H), "level": G.level_of(b), "vault": false, "pois": [], "entry": Vector2i(bx + entry.x, by + entry.y), "spoils": false,
		"hall": Vector2i(bx + rooms[5].x, by + rooms[5].y), "lair": Vector2i(bx + boss_c.x, by + boss_c.y), "plan": plan, "rooms": [], "foes": 0, "locks": String(P.locks)}
	for i in 6: info.rooms.append({"c": Vector2i(bx + rooms[i].x, by + rooms[i].y), "rx": size[i].x, "ry": size[i].y, "theme": theme[i]})
	var band := func(t: Vector2i, who: Array, up: int, more_: Dictionary = {}) -> void:
		var n: int = info.pois.size() + 1
		var q := {"id": "%d:r%d" % [slot, n], "kind": "room", "i": n, "tx": bx + t.x, "ty": by + t.y, "who": who, "up": up, "rx": 3.0, "ry": 2.4, "done": false, "see": 340.0}
		q.merge(more_); info.pois.append(q); info.foes = int(info.foes) + who.size()
	var ward1 := "ward1_" + b; var ward2 := "ward2_" + b; var keepers := String(P.locks) == "keepers"; var hide := String(P.hide)
	for i in 6:
		var c: Vector2i = rooms[i]; var side := Vector2i(int(size[i].x * 0.55) * (1 if rng.randf() < 0.5 else -1), int(size[i].y * 0.4) * (1 if rng.randf() < 0.5 else -1)); var there := _dug_near(c + side, 1, 7); var mid := _dug_near(c, 1, 5)
		if i < 2:                                                      # each lower chamber has a captain, who keeps half the lock where it is a keeper's
			var how := {"in": i, "elite": true, "warden": true, "title": "Gate Captain" if keepers else ("Grave Keeper" if b == "barrens" else "Isle Keeper")}
			if keepers: how["ward"] = ward1
			band.call(mid, ["f2", "f1", "f1"] if theme[i] == "camp" else ["mB", "mA"], 0, how)
			band.call(there, (["f1", "f1", "f1"] if more else ["f1", "f1"]) if theme[i] == "camp" else ["mA", "mA"], 0, {"in": i, "plan": "lookout"} if theme[i] == "camp" else {"in": i, "plan": "lurk", "hide": hide, "vermin": 1})
		elif i == 2:                                                   # the middle chamber: its warden, and a patrol that walks round it
			var how := {"in": i, "elite": true, "warden": true, "title": "Warden of %s" % String(D.name)}
			if keepers: how["ward"] = ward2
			band.call(mid, ["mB", "f2", "f1"] if big_b else ["mB", "mB", "f2"], 2, how); var rt: Array = []
			for q in 6: rt.append(Vector2i(bx, by) + _dug_near(c + Vector2i(int(cos(q * TAU / 6.0) * size[i].x * 0.66), int(sin(q * TAU / 6.0) * size[i].y * 0.62)), 1, 6))
			band.call(there, ["f2", "f1", "f1"], 0, {"in": i, "plan": "patrol", "route": rt})
		elif i < 5:
			var camp: bool = theme[i] == "camp"
			band.call(mid, ["f2", "f2", "f1"] if camp else (["mB", "mA"] if big_b else ["mB", "mB"]), 1, {"in": i, "vermin": 0 if camp else 1})
			band.call(there, ["f1", "f1", "f1"] if camp else ["mA", "mA", "mA"], 1, {"in": i, "plan": "lookout"} if camp else {"in": i, "plan": "lurk", "hide": hide})
		else:                                                          # the leader stands in the middle of his hall, his guard to either side
			band.call(mid, ["f3", "f2", "f1", "f1"], 1, {"in": i, "chief": true})
			for sgn in [-1, 1]: band.call(_dug_near(c + Vector2i(int(size[i].x * 0.62) * sgn, 1), 1, 7), ["f2", "f1", "f2"] if more else ["f2", "f1"], 1, {"in": i})
	for q in P.posts:
		var t := _dug_near(at.call(q), 1, 8); var up := 0 if t.y > int(P.gates[0][1]) or (b == "autumn" and (t - Vector2i(W / 2, 118)).length() > 64.0) else 1; var how := {"in": -1}; var who: Array = ["f2", "f1"] if up > 0 or more else ["f1", "f1"]
		if String(q[2]) == "den": who = ["mA", "mA", "mA"] if up > 0 else ["mA", "mA"]
		if String(q[3]) != "": how["plan"] = String(q[3])
		if String(q[3]) == "lurk": how["hide"] = hide; who = ["mA", "mA", "mA"] if String(q[2]) == "den" else ["f1", "f1", "f1"]
		band.call(t, who, up, how)
	var nook: Vector2i = at.call(P.nook); var well: Vector2i = at.call(P.well); var va: Vector2i = at.call(P.vaults[0]); var vb: Vector2i = at.call(P.vaults[1])
	band.call(nook + Vector2i(0, 1), ["mB"] if big_b else ["f2", "f2"], 1, {"in": -2, "elite": true})    # the champion, in front of the chest
	band.call(va + Vector2i(0, 1), ["f2", "f1", "f1"], 1, {"in": -3, "plan": "lookout"})             # the vaults are kept: one by a guard with a lookout, the other by what lies among its crates
	band.call(vb + Vector2i(0, 1), ["mA", "mA", "mA"], 1, {"in": -4, "plan": "lurk"})
	# ---- the gates, and what opens them
	var words: Array = {"keepers": ["Locked. Beat both Gate Captains to open it.", "Locked. Beat the Warden to open it."], "glowcap": ["Overgrown. Wake up the 3 glowcaps on this side.", "Overgrown. Wake up the 3 glowcaps on this side."],
		"gravelight": ["Sealed by the dead. Put out the 3 grave lights.", "Sealed by the dead. Put out the 3 grave lights."]}[String(P.locks)]
	for q in P.gates:
		var gt: Vector2i = at.call(q); var wn := int(q[2]); var tiles := []
		for x in range(gt.x - 1, gt.x + 2): tiles.append(Vector2i(bx + x, by + gt.y)); solid[(by + gt.y) * N + bx + x] = 1
		var g := {"id": "%d:ward%d_%d" % [slot, wn, gt.x], "kind": "dgate", "tx": bx + gt.x, "ty": by + gt.y, "tiles": tiles, "shut": true, "look": "gate_" + b}
		if wn == 3: g["id"] = "%d:gate" % slot; continue_boss = g; continue
		g["need"] = ward1 if wn == 1 else ward2; g["why"] = words[wn - 1]; g["opened"] = "The inner gates are open." if wn == 1 else "The upper gates are open."; info.pois.append(g)
	var n_sw := 0
	for q in P.get("switches", []):
		var t := _dug_near(at.call(q), 1, 6); var wk := ward1 if int(q[2]) == 1 else ward2; n_sw += 1
		info.pois.append({"id": "%d:s%d" % [slot, n_sw], "kind": "switch", "tx": bx + t.x, "ty": by + t.y, "ward": wk, "key": "%s_s%d" % [wk, n_sw], "sort": String(P.locks)})
	var hurt: float = G.c_atk(G.make_inst(G.zone_foe(b, "f1"), G.level_of(b), 1.0)) * 0.9; var n_th := 0
	_trap_rows(info, P.traps, hurt)
	for q in P.things:
		n_th += 1
		if String(q[0]) == "roller":
			var path: Array = []
			for w in q[1]: path.append(Vector2i(bx, by) + _dug_near(at.call(w), 2, 5))
			var m: Vector2i = path[path.size() / 2]; info.pois.append({"id": "%d:h%d" % [slot, n_th], "kind": "roller", "tx": m.x, "ty": m.y, "path": path, "rest": float(q[2]), "dmg": hurt * 1.7, "reach": 760.0})
		else: var t := _dug_near(at.call([q[1], q[2]]), 1, 4); info.pois.append({"id": "%d:h%d" % [slot, n_th], "kind": String(q[0]), "tx": bx + t.x, "ty": by + t.y, "dmg": hurt * (1.2 if String(q[0]) == "icicle" else 0.9)})
	info["wards"] = [ward1, ward2]; info["mid"] = Vector2i(bx + rooms[2].x, by + rooms[2].y); info["low"] = [Vector2i(bx + rooms[0].x, by + rooms[0].y), Vector2i(bx + rooms[1].x, by + rooms[1].y)]
	info.pois.append(continue_boss)
	info.pois.append({"id": "%d:boss" % slot, "kind": "dboss", "tx": bx + boss_c.x, "ty": by + boss_c.y, "done": false})
	info.pois.append({"id": "%d:exit" % slot, "kind": "stairs", "tx": info.entry.x, "ty": info.entry.y})
	info.pois.append({"id": "%d:spring" % slot, "kind": "spring", "tx": bx + well.x, "ty": by + well.y, "biome": b})
	# ---- its three chests, then what each kind of chamber has in it, then the rest of the place
	var used := {}
	for q in [[nook, 0], [va, 1], [vb, 2]]:
		var t := _back_of(q[0], 9, 8); used[t] = true; var ch := {"id": "%d:c%d" % [slot, int(q[1])], "kind": "chest", "tx": bx + t.x, "ty": by + t.y, "biome": b}
		if int(q[1]) > 0: ch["cache"] = 1; ch["ambush"] = int(q[1]) == 2
		info.pois.append(ch)
	var put := func(t: Vector2i, id: String) -> bool:
		if used.has(t) or not (_dg[t.y * W + t.x] in [1, 2]) or not _deco(bx + t.x, by + t.y, id): return false
		used[t] = true; return true
	for k in 12:                                                       # 1.7.0: pillars and fires by turns, standing round the laid floor of the boss's chamber
		var pa := (k + 0.5) * TAU / 12.0; var pq := boss_c + Vector2i(roundi(cos(pa) * 15.6), roundi(sin(pa) * 10.4))
		if absi(pq.x - boss_c.x) > 3: put.call(pq, "brazier" if k % 2 == 0 else ("ice_pillar" if b == "tundra" else ("tree_shroomtree0" if b == "fungal" else "pillar_" + b)))
	for k in 5: put.call(_back_of(boss_c + Vector2i(k * 7 - 14, 0), 3, 14), "banner_" + b)
	var tomb := {"autumn": "tomb_autumn", "barrens": "tomb_barrens"}.get(b, "") as String
	for q in P.cells:                                                  # a burial cell: the dead in their boxes, a light at the back
		var c: Vector2i = at.call(q); put.call(_back_of(c, 5, 6), "sconce_skull")
		for off in [Vector2i(-2, 0), Vector2i(2, 0), Vector2i(0, 2)]: put.call(c + off, tomb if off.y == 0 else "bones")
	if P.has("aisle"):                                                 # the church: pillars down both sides, benches between them, and an altar at the head of each part
		var nx := int(P.aisle[0][0]); nx = W - 1 - nx if flip else nx
		for y in range(int(P.aisle[0][1]), int(P.aisle[0][2]) + 1, 6):
			for sgn in [-1, 1]: put.call(Vector2i(nx + sgn * 9, y), "pillar_" + b); put.call(Vector2i(nx + sgn * 5, y + 3), "pew")
		put.call(Vector2i(nx, 172), "bone_altar"); put.call(Vector2i(nx, 112), "bone_altar")
		for x in range(nx - 68, nx + 69, 8):
			if absi(x - nx) > 18:
				for y in [144, 153]: put.call(Vector2i(x, y), "pillar_" + b)
	for i in 6:
		var c: Vector2i = rooms[i]; var sz: Vector2i = size[i]
		if halls and i in [3, 4, 5, 0, 1]:
			for ox in range(5, sz.x - 2, 6):
				for sgn in [-1, 1]:
					for sy in [-1, 1]: put.call(c + Vector2i(sgn * ox, sy * int(sz.y * 0.55)), "pillar_" + b)
		if theme[i] in ["camp", "hall"]:
			for k in (3 if i == 5 else 2): put.call(_back_of(c + Vector2i(k * 8 - 8, 0), 4, sz.y + 2), "tent_" + b); put.call(_back_of(c + Vector2i(k * 8 - 4, 0), 3, sz.y + 2), "banner_" + b)
			for off in [Vector2i(4, 2), Vector2i(-4, 2), Vector2i(4, -2)]:
				if put.call(c + off, "campfire"): break
			if i == 5: put.call(_back_of(c + Vector2i(12, 0), 5, sz.y + 2), "cage")
		else:
			for heap in 2:                                               # what it has eaten, in heaps to the sides
				var hc := c + Vector2i((1 if heap == 0 else -1) * rng.randi_range(sz.x / 2, sz.x - 4), rng.randi_range(-sz.y / 2, sz.y / 2))
				for k in 5: put.call(hc + Vector2i(rng.randi_range(-2, 2), rng.randi_range(-1, 2)), ["bone_pile", "bones", "skull", "bones", "bones"][k])
		var big: Array = {"autumn": ["grain_sacks", "millstone", "hay_bale", "scarecrow_post"], "fungal": ["tree_shroomtree0", "tree_shroomtree1", "glowshrooms", "rock_moss"], "barrens": ["tomb_barrens", "tomb_knight", "urn", "sword_grave"], "tundra": ["frozen_troll", "ice_pillar", "icespike", "cairn"]}.get(b, ["crate"])
		for k in (6 if sz.x >= 14 else 3): put.call(c + Vector2i(rng.randi_range(-sz.x + 3, sz.x - 3), rng.randi_range(-sz.y + 3, sz.y - 3)), String(big[k % big.size()]))
		if i != 2: put.call(_back_of(c + Vector2i(-sz.x / 2, 0), 4, sz.y + 2), String(DB.ORE_NODE[G.region_of(b)]))      # every dungeon has ore in its walls: its region's own (0.91.0)
	if b == "tundra":                                                  # what froze here, and never thawed
		for q in [[78, 224], [126, 228], [96, 199], [66, 150], [142, 160], [60, 108], [148, 108], [66, 77], [142, 77]]: put.call(_dug_near(at.call(q), 1, 4), ["frozen_troll", "ice_pillar"][int(q[0]) % 2])
	elif b == "autumn":
		for k in 26:
			var a := k * TAU / 26.0; var q := Vector2i(roundi(W / 2 + cos(a) * 78.0), roundi(118 + sin(a) * 88.0)); put.call(q, ["pillar_autumn", "hay_bale", "tomb_autumn", "scarecrow_post"][k % 4])
	elif b == "fungal":
		for y in range(70, 224, 7):
			for x in range(14, W - 14, 9):
				var q := Vector2i(x + (y / 7) % 2 * 4, y)
				if _dg[q.y * W + q.x] == 3 and _dg[(q.y + 1) * W + q.x] == 3 and rng.randf() < 0.1: placed[(by + q.y) * N + bx + q.x] = "tree_shroomtree%d" % rng.randi_range(0, 1)      # and great caps standing in the lake itself
	for q in [va, vb]:
		for k in 4: put.call(_back_of(q + Vector2i([-5, 5, -3, 3][k], 0), 2, 7), ["urn", "crate", "barrel"][k % 3])
	_dress_under(info, b, halls, used, rng)
	return info
var continue_boss := {}             # the boss's gate, put on the list after the others

func _next_lock() -> Dictionary:
	## In a dungeon: the nearest keeper or switch that still holds the lock you are at. Empty when both locks are open.
	var b := String(zone.biome); var best := {}
	for wk in ["ward1_" + b, "ward2_" + b]:
		if G.state.poi.has(wk): continue
		for q in zone.pois:
			if String(q.get("ward", "")) != wk or G.state.poi.has(_lock_key(q)): continue
			if best.is_empty() or Vector2(int(q.tx), int(q.ty)).distance_to(Vector2(tile_of(player.position))) < Vector2(int(best.tx), int(best.ty)).distance_to(Vector2(tile_of(player.position))): best = q
		if not best.is_empty(): return best
	return best
func _lock_key(q: Dictionary) -> String: return String(q.key) if q.has("key") else "%s_%d" % [String(q.ward), int(q.i)]
func locks_left(wk: String) -> Array:
	## [how many of what holds this lock are done, how many there are]
	var n := 0; var all := 0
	for q in zone.pois:
		if String(q.get("ward", "")) == wk: all += 1; n += 1 if G.state.poi.has(_lock_key(q)) else 0
	return [n, all]
func _switch_use(p: Dictionary) -> void:
	## A glowcap is woken, or a grave light put out.
	if G.state.poi.has(String(p.key)) or G.state.poi.has(String(p.ward)): return
	G.state.poi[String(p.key)] = int(G.state.day); Sfx.play("glint" if String(p.sort) == "glowcap" else "blink", 0.8)
	for n in live.get(p.id, []):
		if n is UnderThing: n.switched()
	var l := locks_left(String(p.ward))
	if int(l[0]) >= int(l[1]): G.state.poi[String(p.ward)] = int(G.state.day); Sfx.play("reward", 0.7)
	else: G.toast.emit("%d of %d %s." % [int(l[0]), int(l[1]), "glowcaps awake" if String(p.sort) == "glowcap" else "grave lights out"], "map")
	G.changed.emit()
func _strike_things(origin: Vector2, dir: Vector2, reach: float, half: float) -> bool:
	## What a blow finds underground besides enemies: a glowcap, a grave light, a puffball.
	var hit := false
	for p in zone.pois:
		if not (String(p.kind) in ["switch", "puff"]) or not live.has(p.id): continue
		var to := Vector2(int(p.tx) * T + 8, int(p.ty) * T + 6) - origin
		if to.length() > reach + 14.0 or (to.length() > 12.0 and absf(dir.angle_to(to)) > half + 0.3): continue
		hit = true
		if p.kind == "switch": _switch_use(p)
		else:
			for n in live[p.id]:
				if n is UnderThing: n.burst()
	return hit
var risen := 0
func fell(c: Creature) -> void:
	## Something has died underground. By a burning grave light it does not stay down: it is up again in a moment, at half its strength and with nothing on it.
	if zone.is_empty() or String(zone.get("locks", "")) != "gravelight" or c.is_boss or int(c.sp.tier) >= 3 or c.puppet: return
	var light := {}
	for p in zone.pois:
		if p.kind == "switch" and not G.state.poi.has(String(p.key)) and not G.state.poi.has(String(p.ward)) and Vector2(int(p.tx) * T + 8, int(p.ty) * T + 8).distance_to(c.position) < 260.0: light = p; break
	if light.is_empty() or risen >= 6: return
	var where := c.position; var inst := c.inst.duplicate(true); inst.erase("room"); inst.erase("title"); inst["mods"] = []; inst["risen"] = true; var here: int = int(zone.slot); risen += 1
	G.tip("risen", "The dead rise near a lit grave light. Put it out.")
	get_tree().create_timer(3.2, false).timeout.connect(func() -> void:
		risen -= 1
		if zone.is_empty() or int(zone.get("slot", -1)) != here or G.state.poi.has(String(light.key)) or G.state.poi.has(String(light.ward)): return
		Net.air_on(Net.WORLD); FxSheet.play(floor_fx, "pillar", where, "magic_green"); Net.air_off(); var r := spawn_creature(inst, where)
		if r != null and is_instance_valid(r): r.hp = r.max_hp * 0.5; r.aggro = true)

# ------------------------------------------------------------------ effects
func fx(sheet: String, frames: int, pos: Vector2, rot := 0.0, col := Color.WHITE, fps := 24.0, scale_ := 1.0, parent: Node = null) -> Node2D:
	## 0.92.0: drawn in code at the size and angle it is shown, in whole pixels and palette colours (FxBurst): the old sheets were
	## stretched and turned to fit, which broke their pixels. Dust still lies on the ground (0.59.1): under trees, bushes and everyone.
	if Net.live() and parent == null: Net.show("fx", pos, [sheet, frames, rot, col, fps, scale_]); Net.hushed += 1; var out := fx(sheet, frames, pos, rot, col, fps, scale_); Net.hushed -= 1; return out      # 1.9.0: for everyone who is here
	if sheet == "dust" and parent == null: return FxSheet.play(floor_fx, "dust_big" if scale_ >= 1.3 else "dust", pos + Vector2(0, 3), FxDraw.ground_ramp(self, pos), {"flip": randf() < 0.5})      # 1.7.0: a drawn puff of the ground here
	var b := FxBurst.spawn(self, sheet, pos, col, {"life": frames / maxf(1.0, fps), "size": scale_, "rot": rot})
	if parent != null and b.get_parent() != parent: b.reparent(parent)
	return b

func puff(pos: Vector2, n: int, col: Color, spread := 14.0, life := 0.35) -> void:
	Net.show("puff", pos, [n, col, spread, life])
	FxBurst.spawn(self, "puff", pos, col, {"size": float(n), "length": spread, "life": life})      # 0.92.0: motes in whole pixels that fade down their own colour (they were stretched squares going see-through)

func number(pos: Vector2, text: String, col: Color, big := false) -> void:
	if Net.live():
		if Net.air != Net.HERO or text.left(1) in ["+", "-", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "L"]: Net.show("num", pos, [text, col, big])      # ("No mana" is for the one who has none)
	else: Net.tell("num", [pos, text, col, big])
	if not G.settings.numbers and text.is_valid_int(): return
	var l := Label.new(); l.text = text; l.theme = DB.theme; l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color("1a1220")); l.add_theme_constant_override("outline_size", 3)
	if big: l.add_theme_font_override("font", DB.fonts["Jersey15-Regular"]); l.add_theme_font_size_override("font_size", 19)
	l.position = pos + Vector2(randf_range(-6, 6) - text.length() * 3, -22); fx_root.add_child(l)
	var tw := l.create_tween().set_parallel(true)
	tw.tween_property(l, "position:y", l.position.y - 18, 0.6).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	l.pivot_offset = Vector2(text.length() * 3, 8); l.scale = Vector2(1.7, 1.7) if big else Vector2(1.3, 1.3)
	tw.tween_property(l, "scale", Vector2.ONE, 0.16).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tw.tween_property(l, "modulate:a", 0.0, 0.25).set_delay(0.4)
	tw.chain().tween_callback(l.queue_free)

func kick(dir: Vector2, amount: float) -> void:
	kick_v += dir.normalized() * amount
	if kick_v.length() > 9.0: kick_v = kick_v.normalized() * 9.0

func spray(pos: Vector2, dir: Vector2, n: int, col: Color, speed := 90.0, arc := 0.8) -> void:
	## Sparks thrown the way the blow was going: a cone, fast at first, gone in a third of a second.
	Net.show("spray", pos, [dir, n, col, speed, arc])
	FxBurst.spawn(self, "spray", pos, col, {"size": float(n), "dir": dir.normalized() if dir != Vector2.ZERO else Vector2.RIGHT, "rot": arc, "length": speed, "life": 0.36})      # 0.92.0: each spark a short streak along its flight, in whole pixels

func slashmark(pos: Vector2, dir: Vector2, length: float, col := Color.WHITE) -> void:
	## The cut itself: a bright line across the target for three frames. 0.92.0: a blade of light pointed at both ends, in whole pixels (it was a smooth Line2D).
	FxSheet.play(fx_root, "hit" if length >= 20.0 else "hit_s", pos, "foam" if col.s < 0.1 else FxDraw.near_ramp(col), {"dir": dir if dir != Vector2.ZERO else Vector2.RIGHT, "world": self})      # 1.7.0: a drawn cut with its sparks

var stopped := 0                     # when the picture last froze for a blow
func hitstop(t: float, shake_amt := 2.0, whole := false) -> void:
	## A blow lands: the picture holds for a frame or three. 1.13.1: never longer than that, and not again at once: a string of hits, or one on a crowd, used to
	## add up to slow motion. whole: a boss's own moment, held as long as it says.
	var now := Time.get_ticks_msec()
	if whole: freeze = maxf(freeze, t)
	elif now - stopped > 260: freeze = maxf(freeze, minf(t * 0.45, 0.05)); stopped = now
	shake = maxf(shake, shake_amt)

func region_here(pos: Vector2) -> int:
	## Which of the four regions a place belongs to: a dungeon or cave to the zone above it, the city to the first.
	var b: String = String(zone.get("biome", "")) if not zone.is_empty() and String(zone.get("biome", "")) != "" else biome_at(pos)
	return G.region_of(b) if DB.BIOMES.has(b) else 0
static func chest_gold(lv: int, relic: bool, cache := 0) -> float:
	## The gold in a chest, on average (tenths of a gold piece). 1.13.0: out in the zones there is little of it: gold is made with cards.
	return 20.0 * lv if relic else 3.0 * lv + 4.0 * cache
func drop_item(id: String, pos: Vector2, inst := {}, exact := false) -> void:
	## exact (0.91.0): drop just this, as a node does; otherwise ore, hide and scale become the region's own.
	if DB.REGION_RAW.has(id) and not exact: id = String(DB.REGION_RAW[id][region_here(pos)])      # 0.80.0: ore, hide and scale are the region's own
	if id == "gold":                                                  # coins on the ground are whole gold: a few tenths are a chance of one piece (Coin.roll)
		inst = inst.duplicate(); inst["n"] = Coin.roll(int(inst.get("n", 1)))
		if int(inst.n) <= 0: return
	var p := Pickup.new(); p.world = self; p.item = id; p.inst = inst; p.position = pos; ents.add_child(p)

func _daylight() -> void:
	lighting.daylight()                                              # 0.92.0: ambient light and how much each light counts, by place and hour (src/lighting.gd)

func store_player() -> void:
	var pos := player.position if zone.is_empty() or in_shop() else return_pos
	G.state.player.x = pos.x; G.state.player.y = pos.y; G.state.player.hp = player.hp
