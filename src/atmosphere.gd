class_name Atmosphere
extends Node
## Colour and light. Four things, borrowed from how recent pixel-art games are lit:
##   1. a grade over the whole picture, per island and per hour: shadows pulled toward one colour, lights toward another
##      (what Graveyard Keeper does with a colour table for each time of day and zone);
##   2. bloom: whatever is bright bleeds a little into what is beside it, so lava, lamps and crystals glow;
##   3. a sun that moves: everything standing throws a shadow that swings and stretches through the day (Sea of Stars);
##   4. air: shafts of light under trees, fireflies at night, embers on the volcano, dust in the shop's lamplight.
## The sprites themselves are untouched and stay on the pixel grid; all of this is laid over or under them.

const SHADER := """shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform vec3 shade = vec3(1.0);
uniform vec3 light = vec3(1.0);
uniform float sat = 1.0;
uniform float con = 1.0;
uniform float bloom = 0.3;
uniform float cut = 0.7;
uniform float vig = 0.25;
void fragment() {
	vec3 c = textureLod(screen, SCREEN_UV, 0.0).rgb;
	vec3 b = vec3(0.0);
	for (int i = 1; i <= 4; i++) {
		vec3 s = textureLod(screen, SCREEN_UV, float(i) + 0.5).rgb;
		b += s * smoothstep(cut, 1.0, max(s.r, max(s.g, s.b))) * (0.16 + 0.07 * float(i));
	}
	c = 1.0 - (1.0 - c) * (1.0 - clamp(b * bloom, 0.0, 1.0));
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(l), c, sat);
	c = (c - 0.5) * con + 0.5;
	c *= mix(shade, light, smoothstep(0.12, 0.78, l));
	vec2 v = (SCREEN_UV - 0.5) * vec2(1.0, 0.82);
	c *= 1.0 - vig * smoothstep(0.30, 0.78, length(v));
	COLOR = vec4(clamp(c, 0.0, 1.0), 1.0);
}"""

# where: [shadows lean to, lights lean to, saturation, contrast, bloom, shafts of light (alpha), what drifts in the air]
const LOOK := {      # 1.1.3: every zone a mood of its own, pushed well apart (they were all within a few percent of plain daylight)
	"meadow": [Color(0.90, 0.98, 1.08), Color(1.08, 1.05, 0.93), 1.20, 1.05, 0.30, 0.05, "fireflies"],
	"forest": [Color(0.74, 0.94, 0.98), Color(1.08, 1.06, 0.84), 1.10, 1.12, 0.36, 0.20, "fireflies"],
	"desert": [Color(1.02, 0.84, 1.14), Color(1.12, 1.03, 0.84), 1.08, 1.08, 0.30, 0.0, "dust"],
	"tundra": [Color(0.76, 0.90, 1.20), Color(1.02, 1.02, 1.06), 0.90, 1.08, 0.22, 0.0, ""],
	"swamp": [Color(0.78, 0.98, 0.86), Color(0.98, 1.06, 0.82), 0.84, 1.08, 0.32, 0.10, "fireflies"],
	"volcanic": [Color(1.14, 0.74, 0.86), Color(1.16, 0.96, 0.78), 1.10, 1.16, 0.50, 0.0, "embers"],
	"crystal": [Color(0.88, 0.86, 1.12), Color(1.06, 1.00, 1.05), 1.00, 1.10, 0.50, 0.0, "sparkles"],
	"coast": [Color(0.84, 1.00, 1.12), Color(1.08, 1.05, 0.92), 1.16, 1.04, 0.30, 0.0, "fireflies"],
	"autumn": [Color(1.02, 0.82, 1.00), Color(1.14, 1.02, 0.80), 1.16, 1.08, 0.34, 0.14, "fireflies"],
	"fungal": [Color(0.78, 0.80, 1.20), Color(0.90, 1.08, 1.08), 1.14, 1.10, 0.55, 0.08, "spores"],
	"steppe": [Color(0.90, 0.92, 1.08), Color(1.12, 1.05, 0.84), 1.06, 1.06, 0.28, 0.0, "dust"],
	"barrens": [Color(1.04, 0.86, 0.94), Color(1.04, 0.99, 0.90), 0.72, 1.14, 0.26, 0.0, "dust"],
	"city": [Color(0.94, 0.95, 1.05), Color(1.05, 1.02, 0.94), 1.04, 1.03, 0.34, 0.0, ""],
	"shop": [Color(1.03, 0.93, 0.90), Color(1.07, 1.01, 0.88), 1.04, 1.04, 0.42, 0.0, "lamplight"],
	"cave": [Color(0.86, 0.90, 1.14), Color(1.04, 1.00, 0.96), 0.96, 1.08, 0.45, 0.0, "sparkles"],
}
## 1.1.3: how closed-in each zone feels by day (the dark at the edge of the screen), and the haze that lies over it: its color and how thick.
## The haze is two slow layers of soft cloud that stay with the ground (Hud draws it, as it draws fog): mist on the swamp, blown snow on the
## tundra, smoke over the volcano, spore-glow in the fungal wood, heat-dust on the desert.
const MOOD := {"forest": 0.20, "swamp": 0.24, "volcanic": 0.22, "crystal": 0.18, "fungal": 0.24, "barrens": 0.26, "tundra": 0.12, "autumn": 0.14}
const HAZE := {
	"forest": [Color(0.70, 0.92, 0.78), 0.06], "swamp": [Color(0.66, 0.86, 0.70), 0.15], "tundra": [Color(0.92, 0.96, 1.00), 0.13], "volcanic": [Color(0.42, 0.24, 0.24), 0.16],
	"crystal": [Color(0.74, 0.62, 1.00), 0.09], "fungal": [Color(0.42, 0.90, 0.86), 0.11], "desert": [Color(1.00, 0.88, 0.62), 0.07], "barrens": [Color(0.74, 0.70, 0.66), 0.13],
	"autumn": [Color(1.00, 0.80, 0.52), 0.06], "steppe": [Color(1.00, 0.92, 0.70), 0.05], "coast": [Color(0.86, 0.96, 1.00), 0.04]}
func haze() -> Array:
	## The haze where the hero stands, by day and night: [] if there is none here.
	if not world.zone.is_empty(): return []
	var key := where(); return OPEN_HAZE.get(key, HAZE.get(key, []))
## 1.18.0: how Mirefen and Emberfall look under the open sky (their dungeons keep LOOK): the fen cool in its shadows and gold where light falls on
## moss; Emberfall slate and violet, so that the only warm thing in it is fire.
const OPEN := {
	"swamp": [Color(0.84, 0.95, 1.06), Color(1.07, 1.05, 0.90), 1.06, 1.10, 0.36, 0.13, "fireflies"],
	"volcanic": [Color(0.94, 0.90, 1.12), Color(1.07, 1.00, 0.95), 1.12, 1.14, 0.62, 0.0, "embers"]}
const OPEN_HAZE := {"swamp": [Color(0.78, 0.87, 0.90), 0.055], "volcanic": [Color(0.40, 0.38, 0.47), 0.13]}
const AIR := {      # colour, how many, lifetime, drift, rises
	"fireflies": [Color(0.80, 1.00, 0.40), 26, 5.0, 9.0, 0.0], "embers": [Color(1.00, 0.52, 0.16), 44, 3.6, 8.0, -16.0], "sparkles": [Color(0.75, 0.92, 1.00), 30, 3.0, 3.0, -3.0],
	"spores": [Color(0.50, 1.00, 0.88), 36, 6.0, 5.0, -5.0], "dust": [Color(1.00, 0.94, 0.78), 22, 6.0, 12.0, 0.0], "lamplight": [Color(1.00, 0.86, 0.56), 14, 7.0, 3.0, -1.5],
}

var world: World
var mat: ShaderMaterial
var air: CanvasLayer                 # moves with the camera but is not darkened at night
var rays: Node2D
var motes: CPUParticles2D
var mote_kind := "?"
var cur := [Color.WHITE, Color.WHITE, 1.0, 1.0, 0.3, 0.25]      # shade, light, sat, con, bloom, vignette: eased toward the target
var ray_a := 0.0; var ray_col := Color(1, 0.95, 0.7)
var sun_t := 0.0
var grade_rect: ColorRect
static var halo_mat: CanvasItemMaterial
static var sun := [0.0, -0.5, Color(0.07, 0.05, 0.16, 0.0)]      # the angle, length and darkness every shadow has right now

func _init(w: World) -> void:
	world = w; process_mode = Node.PROCESS_MODE_ALWAYS
	var grade := CanvasLayer.new(); grade.layer = 5; add_child(grade)                    # over the world, under the HUD
	var r := ColorRect.new(); r.set_anchors_preset(Control.PRESET_FULL_RECT); r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new(); sh.code = SHADER; mat = ShaderMaterial.new(); mat.shader = sh; r.material = mat; grade.add_child(r); grade_rect = r
	air = CanvasLayer.new(); air.layer = 3; air.follow_viewport_enabled = true; add_child(air)      # 0.92.0: over Lighting's light map (layer 2), so fireflies and embers are never darkened
	var add := CanvasItemMaterial.new(); add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	rays = Node2D.new(); rays.material = add; rays.draw.connect(_draw_rays); air.add_child(rays)
	motes = CPUParticles2D.new(); motes.material = add; motes.emitting = false; motes.local_coords = false
	motes.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE; motes.emission_rect_extents = Vector2(350, 200); motes.direction = Vector2(1, 0); motes.spread = 180.0; motes.gravity = Vector2.ZERO
	motes.scale_amount_min = 1.0; motes.scale_amount_max = 2.0
	var g := Gradient.new(); g.set_color(0, Color(1, 1, 1, 0)); g.set_color(1, Color(1, 1, 1, 0)); g.add_point(0.25, Color(1, 1, 1, 1)); g.add_point(0.6, Color(1, 1, 1, 0.9)); motes.color_ramp = g
	air.add_child(motes)

static func halo(col: Color, size: float) -> Sprite2D:
	## A soft additive bloom laid over something that gives off light, so it glows by day as well.
	if halo_mat == null: halo_mat = CanvasItemMaterial.new(); halo_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	var s := Sprite2D.new(); s.texture = DB.t("fx/light2"); s.material = halo_mat; s.modulate = Color(col.r, col.g, col.b, 0.30); s.scale = Vector2.ONE * size; return s

static func shadow(tex: Texture2D, off: Vector2, sheet_ := false) -> Sprite2D:
	## The shadow something standing throws: its own shape, laid on the ground. Atmosphere swings every one of them with the sun.
	## 0.92.0 round 3: drawn with smooth filtering, so its edge is soft and its slant has no stair steps (the picture is clipped to its own
	## cell of the atlas, so nothing next to it bleeds in).
	var s := Sprite2D.new(); s.texture = tex; s.centered = false; s.offset = off; s.show_behind_parent = true; s.skew = sun[0]; s.scale = Vector2(1, sun[1]); s.modulate = sun[2]; s.add_to_group("sun_shadow")
	s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	if tex is AtlasTexture: (tex as AtlasTexture).filter_clip = true
	if sheet_: return s
	# 1.10.0: it starts at the middle of the ground the thing covers. It used to start at the lowest row of the picture, so a round bush or a well met
	# its shadow at one point only, with lit ground to either side: they seemed to float.
	var st := stand(tex); s.position.y = off.y + tex.get_height() - st.up - st.half; s.offset.y = off.y - s.position.y
	if st.wide >= 7.0 and st.wide <= 110.0:                            # and the dark right under it, where no light comes from any side
		var c := Sprite2D.new(); c.texture = _under(); c.show_behind_parent = true; c.scale = Vector2((st.wide + 5.0) / 32.0, clampf(st.half * 2.0 + 4.0, 5.0, 30.0) / 16.0); c.modulate = Color("1a1830", 0.62)
		c.position = Vector2(off.x + st.mid, s.position.y + 0.5); s.set_meta("under", c); s.ready.connect(_settle.bind(s, c, off.x * 2.0 + tex.get_width()), CONNECT_ONE_SHOT)
	return s
static func _settle(s: Sprite2D, c: Sprite2D, across: float) -> void:
	var p := s.get_parent()
	if p == null: c.queue_free(); return
	if p is Sprite2D and (p as Sprite2D).flip_h: s.flip_h = true; c.position.x = across - c.position.x      # a thing turned round has its shadow turned round
	p.add_child.call_deferred(c)
static var _blot: Texture2D
static func _under() -> Texture2D:
	if _blot == null:
		var img := Image.create(32, 16, false, Image.FORMAT_RGBA8)
		for y in 16: for x in 32: var d := Vector2((x + 0.5) / 16.0 - 1.0, (y + 0.5) / 8.0 - 1.0).length(); img.set_pixel(x, y, Color(1, 1, 1, clampf((1.0 - d) * 2.6, 0.0, 1.0)))
		_blot = ImageTexture.create_from_image(img)
	return _blot
static var _stands := {}
static func stand(tex: Texture2D) -> Dictionary:
	## The ground a thing covers, read off its picture: `up` rows of nothing under it, then a base `wide` across with its middle at `mid`, whose front half is `half` rows deep.
	if _stands.has(tex): return _stands[tex]
	var up := _foot(tex); var img: Image = tex.get_image() if not (tex is AtlasTexture) else _pics.get((tex as AtlasTexture).atlas); var r := Rect2i(Vector2i.ZERO, Vector2i(tex.get_size()))
	if tex is AtlasTexture: r = Rect2i((tex as AtlasTexture).region)
	var wide := 0.0; var mid := r.size.x / 2.0; var half := 0; var still := 0
	if img != null and not img.is_compressed():
		for k in range(0, mini(26, r.size.y - up)):
			var y := r.end.y - 1 - up - k; var a := -1; var b := -1
			for x in range(r.position.x, r.end.x): if img.get_pixel(x, y).a > 0.8: b = x; if a < 0: a = x
			if a < 0: break
			var w := float(b - a + 1)
			if k > 1 and k > 0.23 * maxf(wide, w): break
			if w > wide + 0.5: wide = w; mid = (a + b + 1) / 2.0 - r.position.x; half = k; still = 0
			else:
				still += 1
				if still >= 3: break
	_stands[tex] = {"up": up, "wide": wide, "mid": mid, "half": half}; return _stands[tex]
static var _feet := {}
static var _pics := {}
static func _foot(tex: Texture2D) -> int:
	## How many empty (or only shaded) rows lie under the lowest solid row of a picture.
	if _feet.has(tex): return _feet[tex]
	var img: Image; var r := Rect2i(Vector2i.ZERO, Vector2i(tex.get_size()))
	if tex is AtlasTexture:
		var at: Texture2D = (tex as AtlasTexture).atlas; r = Rect2i((tex as AtlasTexture).region)
		if not _pics.has(at): _pics[at] = at.get_image()
		img = _pics[at]
	else: img = tex.get_image()
	var n := 0
	if img != null and not img.is_compressed():
		for y in range(r.end.y - 1, r.position.y - 1, -1):
			var solid := false
			for x in range(r.position.x, r.end.x): if img.get_pixel(x, y).a > 0.8: solid = true; break
			if solid: break
			n += 1
	_feet[tex] = n; return n

func where() -> String:
	if world.in_shop() or world.in_house() != "": return "shop"
	if not world.zone.is_empty(): return String(world.zone.biome) if String(world.zone.get("kind", "")) in ["delve", "grotto"] else "cave"      # a zone's dungeon keeps the zone's own air: embers under Emberfall, spores under Sporewald
	var isle := world.isle_at(world.player.position)
	return isle if LOOK.has(isle) else ("city" if isle == "city" else String(G.state.start_biome))

func _process(dt: float) -> void:
	if world.player == null or world.cam == null: return
	grade_rect.visible = bool(G.settings.get("grade", true))          # the one part of this that costs a full-screen pass: it can be switched off
	var key := where(); var h := G.hour(); var out: bool = world.zone.is_empty(); var L: Array = OPEN[key] if out and OPEN.has(key) else LOOK[key]
	var shade: Color = L[0]; var light: Color = L[1]; var sat: float = L[2]; var con: float = L[3]; var bloom: float = float(L[4]) * 0.6; var vig: float = float(MOOD.get(key, 0.10)) if out else 0.16
	var night := 0.0; var gold := 0.0                              # how far into the night, and how near sunrise or sunset
	if out:
		night = clampf((h - 19.0) / 2.0, 0.0, 1.0) if h > 12.0 else clampf((6.0 - h) / 1.5, 0.0, 1.0)
		gold = max(0.0, 1.0 - absf(h - 18.6) / 1.6) + max(0.0, 1.0 - absf(h - 6.2) / 1.2) * 0.7
		shade = shade.lerp(Color(0.98, 0.97, 1.10), minf(gold, 1.0)); light = light.lerp(Color(1.16, 1.06, 0.94), minf(gold, 1.0)); sat = lerpf(sat, sat + 0.09, minf(gold, 1.0))         # the low sun: peach-gold on what it reaches, violet where it does not (0.92.0 round 3: brighter and richer)
		bloom += 0.10 * minf(gold, 1.0); vig = lerpf(vig, 0.07, minf(gold, 1.0))                                                    # and a little glow round what is bright
		shade = shade.lerp(Color(0.92, 0.99, 1.08), night); light = light.lerp(Color(1.03, 1.00, 0.97), night)                   # moonlight: blue-teal in the dark, and lamps keep their own warm colour (round 2)
		sat = lerpf(sat, 0.82, night); bloom = lerpf(bloom, bloom + 0.03, night); vig = lerpf(vig, 0.18, night)
		if world.weather in ["rain", "fog", "snow", "ash", "dust"]: sat *= 0.9; bloom *= 0.8
	var k := 1.0 - exp(-dt * 2.2)
	cur[0] = (cur[0] as Color).lerp(shade, k); cur[1] = (cur[1] as Color).lerp(light, k)
	cur[2] = lerpf(cur[2], sat, k); cur[3] = lerpf(cur[3], con, k); cur[4] = lerpf(cur[4], bloom, k); cur[5] = lerpf(cur[5], vig, k)
	mat.set_shader_parameter("shade", Vector3(cur[0].r, cur[0].g, cur[0].b)); mat.set_shader_parameter("light", Vector3(cur[1].r, cur[1].g, cur[1].b))
	mat.set_shader_parameter("sat", cur[2]); mat.set_shader_parameter("con", cur[3]); mat.set_shader_parameter("bloom", cur[4]); mat.set_shader_parameter("vig", cur[5]); mat.set_shader_parameter("cut", lerpf(0.70, 0.84, night))
	# shafts of light, by day, under trees
	var want_rays: float = float(L[5]) * 0.45 * (1.0 - night) * (1.0 + gold) * (0.3 if world.weather != "clear" else 1.0) if out else 0.0
	ray_a = lerpf(ray_a, want_rays, k); ray_col = Color(0.6, 1.0, 0.95) if key == "fungal" else Color(1.0, 0.93, 0.66).lerp(Color(1.0, 0.72, 0.42), gold)
	rays.position = world.cam.get_screen_center_position(); rays.scale = Vector2.ONE / world.cam.zoom; rays.visible = ray_a > 0.004; rays.queue_redraw()
	# what drifts in the air: most of it only comes out at night
	var kind: String = L[6]
	if kind == "fireflies" and night < 0.5: kind = ""
	if kind == "dust" and (night > 0.5 or world.weather != "clear"): kind = ""
	if kind != "" and world.ambient != null and world.ambient.takes_air(kind): kind = ""      # 0.92.0 (ambient): Ambient draws these on whole pixels (Scene life Full or Low)
	if kind != mote_kind:
		mote_kind = kind; motes.emitting = kind != ""
		if kind != "":
			var a: Array = AIR[kind]; motes.color = a[0]; motes.amount = int(a[1]); motes.lifetime = float(a[2]); motes.initial_velocity_min = float(a[3]) * 0.4; motes.initial_velocity_max = float(a[3]); motes.gravity = Vector2(0, float(a[4])); motes.restart()
	motes.position = world.cam.get_screen_center_position(); motes.emission_rect_extents = Vector2(350, 200) / world.cam.zoom
	sun_t -= dt
	if sun_t <= 0.0: sun_t = 0.5; _sun(h, out, night)

func _sun(h: float, out: bool, night: float) -> void:
	## Shadows point away from the sun: long and to the west at dawn, short at noon, long and to the east at dusk. The moon throws a faint one.
	var day := clampf((h - 5.5) / 14.0, 0.0, 1.0); var low := pow(absf(day * 2.0 - 1.0), 1.6)
	var ang := lerpf(0.8, -1.2, day) - 0.35 * (1.0 - low); var length := 0.28 + 0.92 * low;      # 0.92.0 final pass: by day they lean down and to the right, as the sprites are lit from the top left, and are short at noon (straight down, a tree's shadow read as its reflection)
	var a := (0.34 - 0.08 * low) * (1.0 - night) * (0.55 if world.weather != "clear" else 1.0)      # 0.92.0 round 3: longer and lighter as the sun goes down
	var up := 1.0 - smoothstep(0.12, 0.55, absf(ang)); length *= 1.0 - 0.5 * up; a *= 1.0 - 0.3 * up      # 1.17.0: while a shadow points straight at us (about 8 to 11 in the morning) it is short and pale: at full length a tree's read as its mirror picture
	if night > 0.5: ang = -0.4; length = 0.5; a = (0.0 if where() == "city" else 0.05) * night      # 0.92.0: a fainter moon shadow, none in town (long ones drew stripes across the lamplit streets)
	if not out: a = 0.0
	var low_sun := clampf(maxf(1.0 - absf(h - 18.4) / 1.6, 1.0 - absf(h - 6.4) / 1.2), 0.0, 1.0)      # 0.92.0 round 2: the long shadows of a low sun are violet
	var sc := Color(0.07, 0.05, 0.16).lerp(Color(0.17, 0.07, 0.30), low_sun); sc.a = a
	sun = [ang, -length, sc]
	var tree := get_tree(); tree.call_group("sun_shadow", "set_skew", ang); tree.call_group("sun_shadow", "set_scale", Vector2(1.0, -length)); tree.call_group("sun_shadow", "set_modulate", sc)

func _draw_rays() -> void:
	if ray_a <= 0.004: return
	var cx: float = rays.position.x; var t := Time.get_ticks_msec() / 1000.0
	for i in 7:
		var x := fposmod(i * 131.0 - cx * 0.35 + t * 3.0 + sin(t * 0.21 + i) * 14.0, 860.0) - 430.0; var w := 16.0 + (i * 37 % 30); var a := ray_a * (0.6 + 0.4 * sin(t * 0.5 + i * 1.7))
		var top := Color(ray_col.r, ray_col.g, ray_col.b, a); var bot := Color(ray_col.r, ray_col.g, ray_col.b, 0.0)
		rays.draw_polygon(PackedVector2Array([Vector2(x, -200), Vector2(x + w, -200), Vector2(x + w - 150, 200), Vector2(x - 150, 200)]), PackedColorArray([top, top, bot, bot]))

static var _add_mat: CanvasItemMaterial
static func add_mat() -> CanvasItemMaterial:
	## Light laid over what is under it: for beams and glows.
	if _add_mat == null: _add_mat = CanvasItemMaterial.new(); _add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	return _add_mat
