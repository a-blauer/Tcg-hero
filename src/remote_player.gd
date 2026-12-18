class_name RemotePlayer
extends Node2D
## Another player's tamer, as their game says it looks and stands. It can be struck by what this game's creatures do: the blow is
## sent to that player's own game, which decides what it does to them.
var world
var peer := 0
var label := "Hero"
var dead := false
var velocity := Vector2.ZERO
var vel := Vector2.ZERO
var iframes := 0.0
var state := 0
var channel_t := 0.0
var hp := 1.0
var goal := Vector2.ZERO
var fig: Node2D
var rig: Node2D
var mount_spr: Sprite2D
var mount_back: Sprite2D
# what the ability effects read from the one they belong to (as on Player), sent with the avatar
var snare_t := 0.0; var rage_t := 0.0; var ward_hp := 0.0; var thorn_t := 0.0; var ward_flash := 0.0; var thorn_flash := 0.0; var aim := Vector2.RIGHT; var summons := 0; var cast_kind := ""
var seat_legs: Node2D
var leg_cols := [[], []]          # 0.92.0: tones of the trousers and the boots
var mount_row := 0
var mount_flip := false
var mount_id := ""
var riding := false
var look_now := {}
var worn_now := []
var hand: Node2D; var weapon: Sprite2D; var hand2: Node2D; var weapon2: Sprite2D; var shield: Sprite2D
var arms_b: Node2D; var arms_f: Node2D; var gloves_f: Node2D; var lz := [1, -1, -1]
var arm_data := []; var sleeve_col: Array = []; var glove_col: Array = []      # 0.92.0: [line, shade, mid, light], as Player's
var wt_now := ""
var tag: Label
var hit_cd := 0.0

func _ready() -> void:
	add_child(Looks.shadow(16, 5))      # 0.92.0: drawn, as under the player
	var net_o := NetOver.new(); net_o.who = self; net_o.z_index = 4; net_o.visible = false; add_child(net_o)      # 0.57.0: the net, when one has caught them
	mount_back = Sprite2D.new(); mount_back.region_enabled = true; mount_back.visible = false; add_child(mount_back)
	rig = Node2D.new(); add_child(rig); rig.add_child(Node2D.new())      # the figure and all it carries, lifted as one when they ride (as on Player)
	arms_b = Node2D.new(); arms_b.draw.connect(func(): Player.draw_arms(arms_b, arm_data, false, sleeve_col, glove_col)); rig.add_child(arms_b)
	hand = Node2D.new(); rig.add_child(hand); weapon = Sprite2D.new(); weapon.centered = false; hand.add_child(weapon)
	hand2 = Node2D.new(); rig.add_child(hand2); weapon2 = Sprite2D.new(); weapon2.centered = false; hand2.add_child(weapon2)
	arms_f = Node2D.new(); arms_f.draw.connect(func(): Player.draw_arms(arms_f, arm_data, true, sleeve_col, glove_col)); rig.add_child(arms_f)
	gloves_f = Node2D.new(); gloves_f.draw.connect(func(): Player.draw_arms(gloves_f, arm_data, true, sleeve_col, glove_col, 2)); rig.add_child(gloves_f)
	shield = Sprite2D.new(); shield.texture = DB.t("actors/w_shield_g"); shield.hframes = 6; rig.add_child(shield)
	mount_spr = Sprite2D.new(); mount_spr.region_enabled = true; mount_spr.visible = false; add_child(mount_spr)
	seat_legs = Node2D.new(); seat_legs.visible = false; seat_legs.draw.connect(func(): Player.draw_seat(seat_legs, mount_row, mount_flip, mount_id, leg_cols)); add_child(seat_legs)
	tag = Label.new(); tag.theme = DB.theme; tag.text = label; tag.add_theme_font_override("font", DB.fonts["Jersey10-Regular"]); tag.add_theme_font_size_override("font_size", 16)
	tag.add_theme_color_override("font_color", Color("d8f0ff")); tag.add_theme_color_override("font_outline_color", Color("1a1220")); tag.add_theme_constant_override("outline_size", 3)
	tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; tag.size = Vector2(80, 12); tag.position = Vector2(-40, -44); tag.z_index = 60; add_child(tag)
	goal = position

func take(av: Dictionary) -> void:
	## What the other game last said about its player.
	goal = av.p; dead = bool(av.d); hp = float(av.hp)
	var w: Array = (av.w as Array).map(func(x): return maxi(0, int(x)))
	if fig == null or look_now != av.lk or worn_now != w:
		if fig != null: fig.queue_free()
		look_now = (av.lk as Dictionary).duplicate(); worn_now = w.duplicate(); fig = Looks.figure(look_now, worn_now, false); rig.add_child(fig)
	Looks.pose(fig, int(av.f), bool(av.fl)); fig.position = av.bp; fig.scale = av.bs; fig.visible = not dead
	var wt := String(av.wt)
	if wt != "" and wt != wt_now:                                      # 0.92.0: what they hold is a strip of drawn angles, as in their own game
		wt_now = wt; var rel := wt.trim_prefix("res://assets/").trim_suffix(".png"); Looks.held(weapon, rel); Looks.held(weapon2, rel)
	hand.position = av.h[0]; Looks.aim_held(hand, weapon, float(av.h[1]), bool(av.h[2])); lz[0] = int(av.h[3]); hand.visible = av.h[4] and not dead
	hand2.position = av.h2[0]; Looks.aim_held(hand2, weapon2, float(av.h2[1])); lz[1] = int(av.h2[3]); hand2.visible = av.h2[4] and not dead
	shield.position = av.sh[0]; shield.visible = av.sh[1] and not dead; lz[2] = int(av.sh[2]); shield.frame = clampi(int(av.sh[3]) if (av.sh as Array).size() > 3 else 0, 0, 5); Player._shield_side(shield, (av.sh as Array).size() > 4 and bool(av.sh[4]))
	arm_data = av.arm; sleeve_col = av.sl; glove_col = av.gl; arms_b.visible = not dead; arms_f.visible = not dead; arms_b.queue_redraw(); arms_f.queue_redraw(); gloves_f.visible = not dead; gloves_f.queue_redraw()
	Player.stack(rig, fig, [hand, hand2, shield, arms_b, arms_f, gloves_f], lz)
	var fxs: Array = av.get("fxs", [])
	snare_t = float(fxs[4]) if fxs.size() >= 5 else 0.0
	if fxs.size() >= 4: rage_t = float(fxs[0]); ward_hp = float(fxs[1]); thorn_t = float(fxs[2]); aim = fxs[3]
	var mt: Array = av.get("mt", []); riding = mt.size() >= 6 and String(mt[0]) != "" and not dead      # their mount, as their own game draws it
	if riding:
		mount_id = String(mt[0]); mount_row = int(mt[2]); mount_flip = bool(mt[3]); Player.mount_pose(mount_back, mount_spr, mount_id, int(mt[1]), mount_row, mount_flip); mount_spr.position = mt[5]; mount_back.position = mt[5]
		if mt.size() >= 7: leg_cols = mt[6]
		seat_legs.position = Vector2(mt[4]) + Vector2(0, -6); seat_legs.queue_redraw()
	else: mount_spr.visible = false; mount_back.visible = false
	seat_legs.visible = riding
	rig.position = mt[4] if mt.size() >= 6 and not dead else Vector2.ZERO
	tag.text = "%s  Lv %d" % [label, int(av.lv)]

func _process(dt: float) -> void:
	var before := position
	position = goal if position.distance_to(goal) > 120.0 else position.lerp(goal, 1.0 - exp(-dt * 16.0))
	velocity = (position - before) / maxf(dt, 0.001); vel = velocity; hit_cd = maxf(0.0, hit_cd - dt)

func take_hit(dmg: float, from: Vector2, _source = null, status: Dictionary = {}) -> bool:
	## A creature this game runs has struck this tamer: their own game is told, and decides whether they guarded or dodged.
	if dead or hit_cd > 0.0: return false
	hit_cd = 0.12; Net.hurt(peer, dmg, from, status); return false
