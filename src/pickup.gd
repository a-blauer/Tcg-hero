class_name Pickup
extends Node2D
## A dropped item that flies to the player when they come near.
var world
var item := ""
var inst := {}
var vel := Vector2.ZERO
var age := 0.0
var full_t := 0.0
var spr: Sprite2D
var puppet := false           # playing together: another game holds the real one
var net_id := ""
var asked := false
var net_from := 0             # 1.9.0: which player's game holds it

## 0.92.0: it lies on the ground: a contact shadow drawn at its size under it, the item on it, and now and then a
## glint off it (gold for coin, its rarity's colour for a card, its own for essence). A card lies in a small pool of its rarity's light,
## essence in its own glow, and both give off a little light after dark.
var glint: Node2D
var tag: Label = null
var glint_t := 0.0
var glint_col := Color.WHITE

func _ready() -> void:
	add_to_group("net_pick")
	var sh := Sprite2D.new(); sh.texture = FxDraw.shadow(12.0); sh.z_index = -1; add_child(sh)
	spr = Sprite2D.new(); spr.texture = DB.icon("cards" if item == "card" else ("shield" if item == "gear" else item)); spr.offset = Vector2(0, -6); add_child(spr)
	glint_col = FxDraw.c("foam", 2); glint_t = randf() * 2.0
	if item == "gold": glint_col = FxDraw.c("magic_gold", 4)
	if item == "card":
		spr.modulate = DB.RARITY_COL[inst.v].lightened(0.3); glint_col = DB.AURA_COL[int(inst.v)].lightened(0.3)
		if int(inst.v) >= 1:
			var au := DB.aura_sprite(DB.AURA_COL[int(inst.v)], 20.0, 8.0); au.position = Vector2(0, 0); add_child(au); move_child(au, 0)
			FxDraw.glow(self, Vector2(0, -6), DB.AURA_COL[int(inst.v)], 0.35, 0.5)
	if item == "gear":                                                 # 1.1.0: a piece of zone gear lies in a pool of the zone's own light
		var gid := String(inst.id); var zc: Color = DB.ZONE_COL.get(DB.item_zone(gid), Color.WHITE)
		spr.texture = GearUI.icon_tex(gid); glint_col = zc.lightened(0.4)
		var au3 := DB.aura_sprite(zc, 24.0, 10.0); add_child(au3); move_child(au3, 0); FxDraw.glow(self, Vector2(0, -6), zc, 0.5, 0.6)
		tag = Label.new(); tag.text = G.gear_name(gid) + (": %s" % String(DB.SKILLS[Abil.of(gid)].name) if Abil.of(gid) != "" else ""); tag.add_theme_font_override("font", DB.fonts["Jersey10-Regular"]); tag.add_theme_font_size_override("font_size", 12); tag.add_theme_color_override("font_color", zc.lightened(0.5)); tag.add_theme_color_override("font_outline_color", Color("171320")); tag.add_theme_constant_override("outline_size", 4)      # 1.21.0: its name over it, once you are near enough to go and get it
		add_child(tag); tag.reset_size(); tag.position = Vector2(roundf(-tag.size.x / 2.0), -36); tag.z_index = 30; tag.modulate.a = 0.0; Net.hushed += 1; Sfx.src = global_position; Sfx.play("seal", 0.8); Sfx.src = Vector2.INF; Net.hushed -= 1
	if item == "plans":                                                # 1.7.0: a boss's plans: a sheet of blueprint in a pillar of its own light
		var gv := String(BossBook.ALL[String(inst.boss)].gives[0]); spr.texture = Trophy.icon(gv.get_slice(":", 1), 24) if gv.begins_with("trophy:") else (UIKit.kit("jar_%s" % gv.get_slice(":", 1)) if gv.begins_with("essence:") else DB.t("ui/plans")); glint_col = Color("bfe4ff"); var au4 := DB.aura_sprite(Color("6ab8ff"), 40.0, 18.0); add_child(au4); move_child(au4, 0); FxDraw.glow(self, Vector2(0, -8), Color("7ac0ff"), 0.9, 0.9); FxSheet.play(world.floor_fx, "pillar", position, "crystal_blue")
	if item == "essence":
		var ec: Color = DB.ESSENCE_COL[int(inst.get("g", 1))]
		spr.modulate = ec; glint_col = ec.lightened(0.4)
		var au2 := DB.aura_sprite(ec, 20.0, 8.0); au2.position = Vector2(0, 0); add_child(au2); move_child(au2, 0)
		var l: PointLight2D = world._light(Vector2.ZERO, 0.7, ec); l.get_parent().remove_child(l); add_child(l); l.position = Vector2(0, -6); l.remove_from_group("night_light"); l.energy = 0.7
	glint = Node2D.new(); glint.draw.connect(_draw_glint); add_child(glint)
	vel = Vector2.RIGHT.rotated(randf() * TAU) * randf_range(30, 70)

func _draw_glint() -> void:
	## A glint off the item's top corner: it opens to a small star and closes, every couple of seconds.
	var k := glint_t / 0.32
	if k <= 0.0 or k >= 1.0 or spr.modulate.a < 0.9: return
	var r: int = [1, 2, 3, 2, 1][clampi(int(k * 5.0), 0, 4)]
	FxDraw.star(glint.get_canvas_item(), Vector2(4, roundf(spr.offset.y) - 5), r, glint_col if r < 3 else FxDraw.c("foam", 2), FxDraw.c("foam", 2))

func _physics_process(dt: float) -> void:
	age += dt
	spr.offset.y = roundf(-5.0 - (sin(age / 0.32 * PI) * 7.0 if age < 0.32 else (sin((age - 0.32) / 0.16 * PI) * 2.0 if age < 0.48 else 0.0)))      # 1.29.0: it drops, bounces once and lies there (it went on bobbing over its shadow, as if it floated)
	glint_t -= dt
	if glint_t < -1.6 - randf() * 0.4: glint_t = 0.32
	if glint != null: glint.queue_redraw()
	if tag != null: tag.modulate.a = move_toward(tag.modulate.a, 1.0 if position.distance_to(world.player.position) < 210.0 and age > 0.25 else 0.0, dt * 4.0)
	var d: Vector2 = world.player.position - position
	var room := _room()
	## 0.66.6: something you have no room for stays where it lies. It used to fly to you, bounce off and try again, with a message and a sound every
	## four seconds, for as long as you stood near it. Now it lies still and dim, and you are told once: not again for that kind of thing until you
	## have made room. Come back with space and it jumps to you as usual.
	spr.modulate.a = 1.0 if room else 0.5
	if not room:
		spr.offset.y = -5
		if age > 0.35 and d.length() < 26.0 and not world.player.dead and not told.has(item): told[item] = true; _full()
		vel = vel.lerp(Vector2.ZERO, 6.0 * dt); position += vel * dt
		if age > 120.0 and not inst.has("dig"): queue_free()
		return
	told.erase(item)
	if item == "plans" and age > 14.0 and not puppet and _collect(): return      # left lying, they come to you all the same
	if age > 0.35 and (comes or d.length() < (128.0 if G.knacks.has("Magnet") else 64.0)) and not world.player.dead:
		vel = vel.lerp(d.normalized() * 240.0, 12.0 * dt)
		if d.length() < 9.0:
			if puppet:                                                    # ask the game that holds it: it comes to whoever asked first
				if not asked: asked = true; visible = false; Net.take(self)
				return
			_collect(); return
	else: vel = vel.lerp(Vector2.ZERO, 6.0 * dt)
	position += vel * dt
	if age > 120.0 and not inst.has("dig"): queue_free()

func _room() -> bool:
	## Whether the one walking over it can carry it: there is always room for gold and old cards.
	if item == "essence": return G.bag().packs.size() < G.essence_cap()
	if item == "gear": return G.gear_free() > 0 or G.has_gear(String(inst.id)) or G.zw_owned().has(String(inst.id))      # 1.1.1: it needs a slot, unless it is one you have (that is sold where it lies)
	if item in ["gold", "card", "plans"]: return true
	return G.bag_room(item) > 0
var comes := false             # test 3: it comes to you from wherever it lies (what something you took down was made of)
static var told := {}          # the kinds of thing the player has already been told there is no room for, until there is room again
func _full() -> void:
	if age > full_t:
		full_t = age + 4.0; Sfx.play("error", 0.5)
		G.toast.emit("Your essence pouch is full. Store it in your shop." if item == "essence" else "Your bag is full: no room for %s." % (G.gear_name(String(inst.id)) if item == "gear" else String(DB.ITEMS[item][0]).to_lower()), "shield" if item == "gear" else item)

func _collect() -> bool:
	var was_src := Sfx.src; Sfx.src = position; Net.air_on(Net.HERO); var out := _collected(); Net.air_off(); Sfx.src = was_src; return out
func _collected() -> bool:
	if item == "card":
		var got := G.make_card(inst); world.hud.find_card(got)          # 1.7.0: special finds have the middle of the screen to themselves (Treasure): no line at the side as well
	elif item == "gear":                                               # 1.1.0: a piece of the zone's gear: yours if you lack it, sold off for gold if you have one
		var gid := String(inst.id); var gname := G.gear_name(gid); var zc: Color = DB.ZONE_COL.get(DB.item_zone(gid), Color.WHITE)
		if G.gain_gear(gid): world.hud.find_gear(gid); Sfx.play("equip", 0.7); FxSheet.play(world.fx_root, "crit", position + Vector2(0, -8), FxDraw.near_ramp(zc))
		else: var sc := G.gear_scrap(gid); G.gain(sc); world.hud.got("gold", sc); G.toast.emit("You already have %s, so it sold for %s gold." % [gname, Coin.s(sc)], "gold")
	elif item == "plans": Plans.take(String(inst.boss), world.hud); Sfx.play("reward", 0.9); FxSheet.play(world.fx_root, "gleam", position + Vector2(0, -8), "crystal_blue")
	elif item == "gold": G.gain(int(inst.get("n", 1))); world.hud.got("gold", int(inst.get("n", 1)))
	elif item == "essence":
		if not G.add_essence(inst.get("b", G.state.start_biome), int(inst.get("g", 1))): _full(); return false
		if world.dig != null and world.dig.on(): world.dig.life.picked_essence()
		if int(inst.get("g", 1)) >= (3 if world.dig != null and world.dig.on() else 2): world.hud.find_essence(String(inst.get("b", G.state.start_biome)), int(inst.get("g", 1)))
		else: world.hud.got("essence", 1, G.essence_name(String(inst.get("b", G.state.start_biome)), int(inst.get("g", 1))), DB.ESSENCE_COL[int(inst.get("g", 1))])
		world.puff(position, 6, DB.ESSENCE_COL[int(inst.get("g", 1))], 12.0, 0.4)
	else:
		if G.bag_add(item, 1) < 1: _full(); return false
		if inst.has("dig"): world.dig.life.took(String(inst.dig))
		world.hud.got(item, 1)
	Sfx.play("coin" if item == "gold" else "pickup", 0.5); queue_free(); return true
