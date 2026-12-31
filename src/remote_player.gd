class_name RemotePlayer
extends Node2D
## Another player's tamer, as their game says it looks and stands. It can be struck by what this game's creatures do: the blow is
## sent to that player's own game, which decides what it does to them.
var world
var peer := 0
var label := "Hero"
var dead := false
const ATTACK := Player.ATTACK     # 1.9.0: what an enemy looks for in whoever it is after is the same for every player
const DASH := Player.DASH
var tool := ""
var knock := Vector2.ZERO:        # thrown back: their own game does it, if the blow landed there
	set(v):
		knock = Vector2.ZERO
		if v != Vector2.ZERO and Net.on: Net.shove_.rpc_id(peer, v)
var moving := Vector2.ZERO        # how fast they were going when last heard of
var heard := 0.0                  # and how long ago that was
var hand_to := Vector2.ZERO; var hand2_to := Vector2.ZERO
var velocity := Vector2.ZERO
var vel := Vector2.ZERO
var iframes := 0.0
var state := 0
var channel_t := 0.0
var hp := 1.0
var goal := Vector2.ZERO
var fig: Node2D
var rig: Node2D
# what the ability effects read from the one they belong to (as on Player), sent with the avatar
var snare_t := 0.0; var rage_t := 0.0; var ward_hp := 0.0; var thorn_t := 0.0; var ward_flash := 0.0; var thorn_flash := 0.0; var aim := Vector2.RIGHT; var summons := 0; var cast_kind := ""
var look_now := {}
var worn_now := []
var hand: Node2D; var weapon: Sprite2D; var hand2: Node2D; var weapon2: Sprite2D; var shield: Sprite2D
var arms_b: Node2D; var arms_m: Node2D; var arms_f: Node2D; var gloves_f: Node2D; var lz := [1, -1, -1]
var arm_data := []; var sleeve_col: Array = []; var glove_col: Array = []      # 0.92.0: [line, shade, mid, light], as Player's
var wt_now := ""
var tag: Label
var hit_cd := 0.0

var lantern = null
func _ready() -> void:
	add_child(Looks.shadow(16, 5))      # 0.92.0: drawn, as under the player
	var net_o := NetOver.new(); net_o.who = self; net_o.z_index = 4; net_o.visible = false; add_child(net_o)      # 0.57.0: the net, when one has caught them
	rig = Node2D.new(); add_child(rig); rig.add_child(Node2D.new())      # the figure and all it carries, lifted as one when they ride (as on Player)
	arms_b = Node2D.new(); arms_b.draw.connect(func(): Player.draw_arms(arms_b, arm_data, false, sleeve_col, glove_col)); rig.add_child(arms_b)
	hand = Node2D.new(); rig.add_child(hand); weapon = Sprite2D.new(); weapon.centered = false; hand.add_child(weapon)
	hand2 = Node2D.new(); rig.add_child(hand2); weapon2 = Sprite2D.new(); weapon2.centered = false; hand2.add_child(weapon2)
	arms_f = Node2D.new(); arms_f.draw.connect(func(): Player.draw_arms(arms_f, arm_data, true, sleeve_col, glove_col)); rig.add_child(arms_f)
	gloves_f = Node2D.new(); gloves_f.draw.connect(func(): Player.draw_arms(gloves_f, arm_data, true, sleeve_col, glove_col, 2)); rig.add_child(gloves_f)
	shield = Sprite2D.new(); shield.texture = DB.t("actors/w_shield_g"); shield.hframes = 6; rig.add_child(shield)
	var lamp = world._light(Vector2.ZERO, 2.4, Color(1.0, 0.86, 0.62)); lamp.get_parent().remove_child(lamp); add_child(lamp); lamp.position = Vector2(0, -14); lamp.remove_from_group("night_light"); lamp.add_to_group("lantern_light"); lamp.set_meta("grade", 0); lantern = lamp      # their lantern, as Player's: in the dark below you see a friend coming
	tag = Label.new(); tag.theme = DB.theme; tag.text = label; tag.add_theme_font_override("font", DB.fonts["Jersey10-Regular"]); tag.add_theme_font_size_override("font_size", 16)
	tag.add_theme_color_override("font_color", Color("d8f0ff")); tag.add_theme_color_override("font_outline_color", Color("1a1220")); tag.add_theme_constant_override("outline_size", 3)
	tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; tag.size = Vector2(80, 12); tag.position = Vector2(-40, -44); tag.z_index = 60; add_child(tag)
	kn_b = Node2D.new(); kn_b.z_index = -1; kn_b.draw.connect(func(): Knacks.paint(kn_b, kn_look, kn_t, false)); add_child(kn_b)
	kn_f = Node2D.new(); kn_f.z_index = 2; kn_f.draw.connect(func(): Knacks.paint(kn_f, kn_look, kn_t, true)); add_child(kn_f); wind_ = RunWind.new(); add_child(wind_)
	goal = position

func take(av: Dictionary) -> void:
	## What the other game last said about its player.
	if lantern != null: lantern.set_meta("grade", clampi(int(av.get("ln", 0)), 0, DB.LANTERNS.size() - 1))
	if av.p != last_av or bool(av.d) != dead: heard = 0.0
	if heard == 0.0: goal = av.p; last_av = av.p
	moving = av.get("v", Vector2.ZERO); state = int(av.get("st", 0)); tool = String(av.get("tl", "")); dead = bool(av.d); hp = float(av.hp); max_hp = maxf(1.0, float(av.get("mh", 1.0)))
	var busy := String(av.get("do", ""))
	var w: Array = (av.w as Array).map(func(x): return maxi(0, int(x)))
	if fig == null or look_now != av.lk or worn_now != w:
		if fig != null: fig.queue_free()
		look_now = (av.lk as Dictionary).duplicate(); worn_now = w.duplicate(); fig = Looks.figure(look_now, worn_now, false); Looks.hang_arms(fig, look_now, worn_now); rig.add_child(fig)
		arms_m = Node2D.new(); arms_m.name = "arms_m"; arms_m.draw.connect(func(): Player.draw_arms(arms_m, arm_data, true, sleeve_col, glove_col, 3)); fig.add_child(arms_m); fig.move_child(arms_m, 3)      # (over their own arms, under the face, the beard and the hair)
	var rest: Array = av.get("ar", []) if av.get("ar", []) is Array else []; fig.get_node("armm").visible = rest.size() > 1 and bool(rest[0]); fig.get_node("armo").visible = rest.size() > 1 and bool(rest[1])
	pose_f = int(av.f); pose_fl = bool(av.fl); Looks.pose(fig, pose_f, pose_fl); fig.position = av.bp; fig.scale = av.bs; fig.visible = true      # (1.28.0: knocked out, they lie where they fell)
	var wt := String(av.wt)
	if wt != "" and wt != wt_now:                                      # 0.92.0: what they hold is a strip of drawn angles, as in their own game
		wt_now = wt; var rel := wt.trim_prefix("res://assets/").trim_suffix(".png"); Looks.held(weapon, rel); Looks.held(weapon2, rel)
	hand_to = av.h[0]; hand2_to = av.h2[0]
	if hand.position.distance_to(hand_to) > 14.0: hand.position = hand_to
	Looks.aim_held(hand, weapon, float(av.h[1]), bool(av.h[2]), int(av.h[5]) if (av.h as Array).size() > 5 else 0); lz[0] = int(av.h[3]); hand.visible = av.h[4] and not dead; _nudged(weapon, av.get("wo"))
	if hand2.position.distance_to(hand2_to) > 14.0: hand2.position = hand2_to
	Looks.aim_held(hand2, weapon2, float(av.h2[1]), bool(av.h2[2]), int(av.h2[5]) if (av.h2 as Array).size() > 5 else 0); lz[1] = int(av.h2[3]); hand2.visible = av.h2[4] and not dead; _nudged(weapon2, av.get("wo2"))
	shield.position = av.sh[0]; shield.visible = av.sh[1] and not dead; lz[2] = int(av.sh[2]); Player._shield_side(shield, (av.sh as Array).size() > 4 and int(av.sh[4]) == 1, int(av.sh[3]) if (av.sh as Array).size() > 3 else 0, (av.sh as Array).size() > 4 and int(av.sh[4]) == 2); shield.flip_h = (av.sh as Array).size() > 5 and bool(av.sh[5])
	arm_data = av.arm; sleeve_col = av.sl; glove_col = av.gl; arms_b.visible = not dead; arms_f.visible = not dead; arms_b.queue_redraw(); arms_f.queue_redraw(); gloves_f.visible = not dead; gloves_f.queue_redraw(); arms_m.position = -fig.position; arms_m.visible = not dead; arms_m.queue_redraw()
	Player.stack(rig, fig, [hand, hand2, shield, arms_b, arms_f, gloves_f], lz)
	var fxs: Array = av.get("fxs", [])
	snare_t = float(fxs[4]) if fxs.size() >= 5 else 0.0
	if fxs.size() >= 9: ward_flash = maxf(ward_flash, float(fxs[5])); thorn_flash = maxf(thorn_flash, float(fxs[6]))
	if fxs.size() >= 4: rage_t = float(fxs[0]); ward_hp = float(fxs[1]); thorn_t = float(fxs[2]); aim = fxs[3]
	var mt: Array = av.get("mt", []); rig.position = mt[0] if mt.size() >= 2 and mt[0] is Vector2 and not dead else Vector2.ZERO; rig.rotation = clampf(float(mt[1]), -0.3, 0.3) if mt.size() >= 2 and not dead else 0.0      # 1.10.0: running, they lean and bound
	charge_av = av.get("cg", [])
	tag.text = "%s  Lv %d" % [label, int(av.lv)] + ("\n" + busy if busy != "" else ""); tag.position.y = -44.0 - (11.0 if busy != "" else 0.0)
	kn_look = av.get("kn", []); if kn_look.size() >= 7: rig.modulate.a = 1.0 - 0.6 * float(kn_look[3])
	queue_redraw()
static func _nudged(s: Sprite2D, to) -> void:
	## Where the picture of what they hold lies in their hand (Looks.in_fist): as their own game has it, a pixel or two at most from the middle.
	if s.hframes <= 1: return
	var c := s.texture.get_width() / s.hframes; var mid := Vector2(-c / 2, -c / 2); s.offset = (to as Vector2).clamp(mid - Vector2.ONE, mid + Vector2.ONE) if to is Vector2 and (to as Vector2).is_finite() else mid
var glow: ChargeGlow = null; var charge_av: Array = []      # 1.13.0: the attack a friend is charging
var motes: Array = []              # 1.12.0: the motes going round a friend with a wand
var kn_look: Array = []; var kn_t := 0.0; var kn_b: Node2D; var kn_f: Node2D; var wind_: RunWind      # what the powers of their gear look like (Knacks.paint)
var last_av := Vector2.INF
var max_hp := 1.0

# ---- 1.9.0: the trail of their blade, the shadow of their dash, and how they are doing
var trail: BladeTrail
var sw: Array = []              # the swing they are in: [aim, from, to, how long, reach, heavy, all round, wind-up, colours]
var sw_t := 0.0
func swing(a: Array) -> void: sw = a; sw_t = -float(a[7])
func _charging(dt: float) -> void:
	if glow == null: glow = ChargeGlow.new(); add_child(glow); move_child(glow, 1)
	var on: bool = charge_av.size() == 3 and typeof(charge_av[0]) == TYPE_FLOAT and charge_av[1] is Vector2 and typeof(charge_av[2]) == TYPE_STRING and not dead
	glow.show_charge(clampf(float(charge_av[0]), 0.0, 1.0) if on else 0.0, (charge_av[1] as Vector2).limit_length(60.0) if on else Vector2.ZERO, String(charge_av[2]) if on and FxDraw.known(String(charge_av[2])) else "magic_gold", dt); weapon.modulate = Color.WHITE.lerp(Color(1.7, 1.6, 1.25), glow.k); weapon2.modulate = weapon.modulate
func _swing(dt: float) -> void:
	if sw.is_empty(): return
	if trail == null: trail = BladeTrail.new(); add_child(trail); move_child(trail, 1)
	sw_t += dt; var long := maxf(0.01, float(sw[3])); trail.visible = false
	if sw_t < 0.0: return
	var age := 0.0 if sw_t <= long else (sw_t - long) / 0.15
	if age >= 1.0 or dead: sw = []; return
	var e := 1.0 - pow(1.0 - clampf(sw_t / long, 0.0, 1.0), 3.0); var a1: float = float(sw[0]) + lerpf(float(sw[1]), float(sw[2]), e); var a0: float = float(sw[0]) + lerpf(float(sw[1]), float(sw[2]), maxf(0.0, e - (0.95 if sw[5] else 0.8)))
	if sw[6]: a0 = a1 - minf(TAU * 0.96, e * TAU * 1.5)
	if absf(a1 - a0) > 0.05: trail.sweep(Vector2(0, -13), a0, a1, float(sw[4]) * 0.98, float(sw[4]) * (0.40 if sw[5] else 0.34), age, String(sw[8]))
func after_image() -> void:
	if fig == null: return
	var g := Node2D.new(); g.set_meta("net_mirror", true); var f2 = Looks.figure(look_now, worn_now, false); g.add_child(f2); Looks.pose(f2, pose_f, pose_fl); f2.position = fig.position; g.position = position; g.modulate = Color(0.5, 0.95, 1.0, 0.5); world.ents.add_child(g)
	var tw := g.create_tween(); tw.tween_property(g, "modulate:a", 0.0, 0.22); tw.tween_callback(g.queue_free)
var pose_f := 0; var pose_fl := false
func _draw() -> void:
	## Hurt, a friend's health shows over their head, so you can tell who needs a hand.
	if dead or hp >= max_hp - 0.5: return
	var y := tag.position.y - 1.0; draw_rect(Rect2(-13, y, 26, 4), Color("1a1220")); draw_rect(Rect2(-12, y + 1, ceilf(24.0 * clampf(hp / max_hp, 0.0, 1.0)), 2), Color("6ae07a") if hp > max_hp * 0.35 else Color("ff6a5a"))

func _process(dt: float) -> void:
	var before := position; heard += dt; kn_t += dt; kn_b.queue_redraw(); kn_f.queue_redraw()
	if heard < 0.2 and not dead: goal = world.slide(goal, moving * dt, 5.0)      # 1.9.0: they go on as they were going until the next word of them comes: smooth, and with no lag to see
	position = goal if position.distance_to(goal) > 120.0 else position.lerp(goal, 1.0 - exp(-dt * 20.0))
	hand.position = hand.position.lerp(hand_to, 1.0 - exp(-dt * 40.0)); hand2.position = hand2.position.lerp(hand2_to, 1.0 - exp(-dt * 40.0))
	ward_flash = maxf(0.0, ward_flash - dt); thorn_flash = maxf(0.0, thorn_flash - dt); _swing(dt); _charging(dt)
	velocity = (position - before) / maxf(dt, 0.001); vel = velocity; wind_.tick(dt, position, velocity if velocity.length() < 900.0 else Vector2.ZERO, _yes(7), _yes(4), world, state == DASH, velocity.normalized()); hit_cd = maxf(0.0, hit_cd - dt)

func _yes(i: int) -> bool: return kn_look.size() > i and typeof(kn_look[i]) == TYPE_BOOL and kn_look[i] and not dead
func take_hit(dmg: float, from: Vector2, _source = null, status: Dictionary = {}) -> bool:
	## A creature this game runs has struck this tamer: their own game is told, and decides whether they guarded or dodged.
	if dead or hit_cd > 0.0: return false
	var was: Dictionary = Net.shape
	if was.is_empty() and _source is Creature: Net.shape = {"kind": "near", "pos": _source.position, "r": position.distance_to(_source.position) + 14.0}      # they may have got away already, in their own game: it looks again (NetShow.inside)
	hit_cd = 0.12; if _source is Creature: _source.world.hurt_when[get_instance_id()] = World.clock_s()
	Net.hurt(peer, dmg, from, status, _source.net_id if _source is Creature else ""); Net.shape = was; return false
