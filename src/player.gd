class_name Player
extends Node2D
## The tamer. Movement and combat follow the Sephiria model: mouse-aimed combo swings,
## limited dash charges with brief invulnerability, guard and parry on the special button,
## and defensive moves that cancel into stronger follow-ups.

enum { MOVE, ATTACK, DASH, GUARD, CHARGE, STANCE, CHANNEL, DEAD, CAST }
const RADIUS := 5.0
const SPEED := 92.0
const DASH_SPEED := 340.0
const DASH_TIME := 0.16
const IFRAME := 0.22
const PARRY_WINDOW := 0.20
const HEAVY_KNOCK := 142.0       # what makes a blow a heavy one to whoever it lands on (FoeHabit.struck, Creature.take_hit: 140)

var world
var hp := 100.0
var mana := 50.0
var state := MOVE
var vel := Vector2.ZERO
var knock := Vector2.ZERO
var aim := Vector2.RIGHT
var dead := false
var iframes := 0.0
var dash_charges := 2
var dash_max := 2
var dash_cd := 0.0
var dash_t := 0.0
var dash_dir := Vector2.RIGHT
var since_dash := 9.0
var ghost_t := 0.0
var combo := 0
var combo_reset := 0.0
var atk_t := 0.0
var atk := []
var atk_dir := Vector2.RIGHT
var atk_coef := 1.0
var atk_hit := []
var atk_props_done := false
var atk_full := false
var buffered := 0.0
var guard_t := 0.0
var charge_t := 0.0
var charge_by := ""            # 1.11.0: what is being charged: "" the right button's move (a whirlwind, a volley), "hold" the attack button's heavy attack
var held_on := false           # the attack button has been down since the swing (or shot) it made
var charged := false           # the blow under way is a charged one
var thrust := false            # ... and it is a thrust, not a cut: the point goes where you aim
var slam := false              # ... or a slam: it strikes the ground, and all round where it lands
var stance_t := 0.0
var empower := 0.0
var fury := 0.0
var zw_haste := 0.0           # 1.1.0: quickened by a steppe weapon's blow
var ammo := 3
var reload := 0.0
var potion_cd := 0.0
var channel_t := 0.0
var channel_target = null
var quake := false
var swing_from := 0.0
var swing_to := 0.0
var atk_wind := 0.0          # the wind-up before a swing: short, but it is what gives the blow its weight
var smear_t := 9.0           # time since the swing ended, for the fading blade trail
var smear_reach := 40.0
var smear_heavy := false
var landed := 0.0            # 1 at the moment a blow lands, falling to 0: the body recoils with it
var spin := 0.0
var anim_t := 0.0
var hurt_t := 0.0
var unhurt := 0.0               # seconds since the last blow landed: after a while out of harm you catch your breath
var step_t := 0.0
var respawn_t := 0.0
var pad_aim := Vector2.ZERO
var last_mp := Vector2.ZERO
var parries := 0            # counters read by the playtest bot
var blocks := 0
var hits_taken := 0
var burn_t := 0.0
var burn_dmg := 0.0
var chill_t := 0.0
var snare_t := 0.0              # netted: you can barely move
var dash_from := Vector2.ZERO
var last_dash_len := 0.0
var auto_aim := Vector2.ZERO      # set by the automated playtest in place of the mouse

# ---- abilities: the three on the bar, their cooldowns, and what is left of anything they put on you
var skill_cd := {}              # ability id -> seconds until it can be used again
var abil_was: Array = G.abil.duplicate()
var cast_kind := ""             # the ability being carried out, while it holds the body: "rush" or "slam"
var cast_t := 0.0
var cast_len := 0.0
var cast_dir := Vector2.RIGHT
var cast_from := Vector2.ZERO
var cast_dmg := 0.0
var cast_hit := []
var cast_hop := 0.0             # how far off the ground a leap has the body, in pixels
var rage_t := 0.0               # War Cry
var ambush_t := 0.0; var ambush_more := 0.0      # Shadowstep: the next blow is a sure critical one, and this much heavier
var blade_t := 0.0              # Spellblade: an ability has just been used, and the next blow carries it
var thorn_t := 0.0; var thorn_dmg := 0.0; var thorn_flash := 0.0      # Thorn Guard
var hold_t := 0.0; var hold_v := 0.0                                # 1.1.1: Hold the Line
var summons := 0                # how many of your own are out: the wolf, the totem
var rage_mult := 1.0
var ward_hp := 0.0              # Ward: damage it will still take for you
var ward_t := 0.0
var ward_flash := 0.0
var ember_t := 0.0

var body: Sprite2D
var rig: Node2D                 # everything of the tamer that is drawn, bar the shadow: moved as one when they run
var running := false            # 1.10.0: hold the dash key to run
var run_k := 0.0                # how far into a run you are, 0 to 1: it takes a stride or two to get going, and less to stop
var stuck_t := 0.0             # 1.29.0: how long you have been walking against something that does not give way: you stand there then, and no steps are heard
var run_wait := 0.0             # a blow breaks your stride: a moment before you can run again
var hoof_t := 0.0
var hand: Node2D
var weapon: Sprite2D
var shield: Sprite2D
var lantern: PointLight2D
# The arms are not part of the body's picture: they are drawn every frame from each shoulder to wherever that hand is,
# and the hands are put on the grips of what they hold. A weapon is never loose in the air beside the body.
var tool := ""            # "axe" or "pick" while you are gathering: the weapon is put up and the tool is out
var tool_hold := 0.0      # how much longer the tool stays out after the last blow
const TOOL_FOR := {"wood": "axe", "loot": "axe", "stone": "pick", "ore": "pick", "crystal": "pick", "gilt_leaf": "pick", "prism_glass": "pick", "moonsilver": "pick", "starglass": "pick", "azurite": "pick", "sulphur": "pick", "coal": "pick", "mithril_ore": "pick", "adamant_ore": "pick", "salt": "pick", "lapis": "pick", "jet": "pick", "carmine": "pick", "soot": "axe"}
const GRIP := {"w_axe": [5.0, 0.0], "w_pick": [5.0, 0.0], "w_sword": [4.5, 0.0], "w_greatsword": [9.0, 4.5], "w_dagger": [3.5, 0.0], "w_crossbow": [5.0, 11.0]}      # where the hands close on each weapon: main, second (0: one-handed)
const ARM := 5.0                 # length of the upper arm and of the forearm, as drawn (after Looks.scale()). 1.5.1: 5, not 6: the whole arm is as long as a cut reaches, so it is straight at the hit and never stretches past its length
const HANG := 6.0                # 0.92.0: how far below its shoulder a hanging hand is, before Looks.scale(): seven pixels, as the townsfolk's hands hang
var sway_f := -1; var sway_now := Vector2.ZERO; var sway_was := Vector2.ZERO      # 2.1.4: how what hangs on your back goes with your shoulders (HoldPose.sway)
var hand2: Node2D                # the other hand's weapon: the second dagger
var weapon2: Sprite2D
var arms_b: Node2D
var arms_m: Node2D              # 2.0.1: sleeves that lie under the beard and the hair: a child of the figure
var arms_f: Node2D
var gloves_f: Node2D            # the front hands again, over what they hold: a fist closes around a grip
var lz := [1, -1, -1]            # in front of the body (1) or behind it (-1): weapon, second weapon, shield. Never a z_index: the whole figure must sort as one thing against trees and walls
var arm_data := []               # for each arm: shoulder, hand, in front of the body?, in shade?
var at_rest := [false, false]    # 1.29.0: which arms (the main one, the other) hang and swing by themselves: they are drawn with the figure, as everybody's in town are. The rest the game draws, from the shoulder to whatever the hand holds
var arm_mat: ShaderMaterial      # (an armored sleeve or a glove has a color of its own)
var calm_t := 0.0                # time since the weapon was last used
var body_shadow: Sprite2D
var worn_spr := {}
var worn_now := [-1, -1, -1, -1]      # body, head, feet, hands grades last drawn
var sleeve_col: Array = []; var glove_col: Array = []      # 0.92.0: [line, shade, mid, light] of the sleeves and the hands, from the palette
var look := {}                   # what this tamer looks like: hair, beard and colours (see Looks)
const SLEEVE_RAMP := ["", "wood_dark", "iron", "steel", "mithril", "leaf_dark", "adamant"]      # 0.92.0: armored sleeves and gloves by grade, in the grade's own metal (adamant is dark green; starglass the violet ramp named "adamant")
const GLOVE_RAMP := ["", "wood_dark", "iron", "steel", "mithril", "leaf_dark", "adamant"]
const INK := Color("1f1a28")     # the line round an arm, as round the figure (the palette's ink)

var kn := Knacks.new(self)        # 1.9.0: the powers of what you wear
var kn_b: Node2D; var kn_f: Node2D; var wind_: RunWind
func _ready() -> void:
	kn_b = Node2D.new(); kn_b.z_index = -1; kn_b.draw.connect(func(): Knacks.paint(kn_b, kn.look(), anim_t, false)); add_child(kn_b)
	kn_f = Node2D.new(); kn_f.z_index = 2; kn_f.draw.connect(func(): Knacks.paint(kn_f, kn.look(), anim_t, true)); add_child(kn_f); wind_ = RunWind.new(); add_child(wind_)
	add_child(Looks.shadow(16, 5))      # 0.92.0: a drawn contact shadow, not a scaled blob
	var net_o := NetOver.new(); net_o.who = self; net_o.z_index = 4; net_o.visible = false; add_child(net_o)      # 0.57.0: the net, when one has caught them
	if look.is_empty(): look = Looks.fix(G.state.player.get("look", {}))
	rig = Node2D.new(); add_child(rig); rig.add_child(Node2D.new())      # a blank first child, where the shadow is in the list stack() sorts
	body = Sprite2D.new(); body.texture = DB.t("actors/hero_body_0"); body.hframes = 17; body.vframes = Looks.ROWS; body.offset = Vector2(0, -17); body.material = Looks.material(look); rig.add_child(body)
	arm_mat = Looks.material(look)
	for nm in ["armo", "armm"] + Looks.FACE_ORDER + ["hair", "beard", "boots", "helm", "hat"]:      # the face, hair, and what is worn on the feet and the head, are laid over the body, frame for frame, and take its colours
		var o := Sprite2D.new(); o.hframes = 17; o.vframes = Looks.ROWS; o.offset = body.offset; o.visible = false; o.use_parent_material = not nm in ["armo", "armm"]; body.add_child(o); worn_spr[nm] = o
		if nm == "armm": arms_m = Node2D.new(); arms_m.draw.connect(func(): draw_arms(arms_m, arm_data, true, sleeve_col, glove_col, 3)); body.add_child(arms_m)      # 2.0.1: sleeves at your sides, under the beard and the hair
		if not o.use_parent_material: o.material = arm_mat
	hand = Node2D.new(); hand.position = Vector2(0, -9); rig.add_child(hand)
	weapon = Sprite2D.new(); weapon.centered = false; hand.add_child(weapon)
	hand2 = Node2D.new(); rig.add_child(hand2); weapon2 = Sprite2D.new(); weapon2.centered = false; hand2.add_child(weapon2)
	arms_b = Node2D.new(); arms_b.draw.connect(_draw_arms.bind(false)); rig.add_child(arms_b)
	arms_f = Node2D.new(); arms_f.draw.connect(_draw_arms.bind(true)); rig.add_child(arms_f)
	gloves_f = Node2D.new(); gloves_f.draw.connect(func(): draw_arms(gloves_f, arm_data, true, sleeve_col, glove_col, 2)); rig.add_child(gloves_f)
	shield = Sprite2D.new(); shield.texture = DB.t("actors/w_shield_g"); shield.hframes = 6; shield.position = Vector2(0, -8); rig.add_child(shield)      # after the arms: it is strapped over the forearm (0.92.0: one picture per grade)
	body_shadow = Atmosphere.shadow(body.texture, body.offset, true); body_shadow.centered = true; body_shadow.hframes = 17; body_shadow.vframes = Looks.ROWS; body.add_child(body_shadow)
	lantern = world._light(Vector2.ZERO, 2.4, Color(1.0, 0.86, 0.62)); lantern.get_parent().remove_child(lantern); add_child(lantern); lantern.position = Vector2(0, -14); lantern.remove_from_group("night_light"); lantern.add_to_group("lantern_light")
	hp = min(float(G.state.player.hp), G.max_hp()); mana = G.max_mana()
	if hp <= 0.0: hp = G.max_hp()
	refresh_weapon()
	G.level_up.connect(_on_level)

func _wear() -> void:
	## Shows what is worn: the body armour is the body's own picture, helm and boots are laid over it, gloves and sleeves are colours.
	var t := []
	for slot in ["body", "head", "feet", "hands"]:
		var gid := G.worn(slot); t.append(DB.gear_no(gid) if gid != "" else 0)
	for i in 4:                                                        # 1.1.0: a zone's piece has its own picture where one is drawn (Looks.zone_art), else its grade's
		if int(t[i]) >= 100 and not Looks.zone_art(["body", "helm", "boots", "hands"][i], int(t[i]), look): t[i] = DB.gear_art(int(t[i]))
	if t == worn_now: return
	worn_now = t; body.texture = DB.t(Looks.body_path(look, int(t[0]))); body_shadow.texture = body.texture; Looks.paint(body.material, Looks.in_boots(look, t))
	worn_spr.hat.visible = Looks.hat_on(look, int(t[1]))
	if worn_spr.hat.visible: worn_spr.hat.texture = DB.t("actors/hero_hat_" + String(look.hat))
	worn_spr.helm.visible = t[1] > 0; worn_spr.boots.visible = t[2] > 0 and not Looks.long_clothes(look, int(t[0]))
	if t[1] > 0: worn_spr.helm.texture = DB.t("actors/hero_helm_%d" % t[1])
	if t[2] > 0: worn_spr.boots.texture = DB.t(Looks.boots_path(look, int(t[2])))
	worn_spr.hair.visible = look.hair != "bald"; worn_spr.beard.visible = look.beard != "none"
	if look.hair != "bald": worn_spr.hair.texture = DB.t(Looks.hair_path(look, int(t[1])))      # under a helm or a hat only what hangs below its rim shows
	if look.beard != "none": worn_spr.beard.texture = DB.t("actors/hero_beard_" + String(look.beard))
	var fp := Looks.face_parts(look, int(t[1]))                        # 1.27.0: the whole face is laid on, part by part (0.92.11: it was the eyes, a mark and glasses)
	for part in Looks.FACE_ORDER:
		worn_spr[part].visible = fp.has(part)
		if fp.has(part): worn_spr[part].texture = DB.t(String(fp[part]))
	var ap := Looks.arm_paths(look, int(t[0])); worn_spr.armm.texture = DB.t(ap[0]); worn_spr.armo.texture = DB.t(ap[1]); Looks.paint(arm_mat, Looks.arm_look(look, t))
	sleeve_col = Looks.look_tones(look, Looks.sleeve(look)) if t[0] == 0 else Looks.metal_tones(int(t[0]), SLEEVE_RAMP); glove_col = Looks.look_tones(look, "skin") if t[3] == 0 else Looks.metal_tones(int(t[3]), GLOVE_RAMP)

func set_look(l: Dictionary) -> void:
	## Changes what the tamer looks like, at once.
	look = Looks.fix(l); Looks.paint(body.material, look); worn_now = [-1, -1, -1, -1]; _wear()

func _draw_arms(front: bool) -> void:
	draw_arms(arms_f if front else arms_b, arm_data, front, sleeve_col, glove_col)

static func _shield_side(s: Sprite2D, back: bool, fr: int, turned := false) -> void:
	## 0.92.11: the shield's face, or its back: the same six grades, frame for frame. 1.12.0: or, from 100 up, a wand's tome (art220_arms.py: six
	## pictures to a row, a row for each grade and each zone's).
	if fr >= 200:                                                      # (and from 200 up the quiver on an archer's back: three pictures to a row, a row for each grade)
		var qt := DB.t("actors/w_quiver")
		if s.texture != qt: s.frame = 0; s.hframes = 1; s.vframes = 1; s.texture = qt; s.hframes = 3; s.vframes = 6
		s.frame = clampi(fr - 200, 0, 17); return
	var tx := DB.t("actors/w_tome") if fr >= 100 else DB.t("actors/w_shield_back_g" if back else "actors/w_shield_g")
	if turned: tx = DB.t("actors/w_shield_turn_g")
	if s.texture != tx: s.frame = 0; s.hframes = 1; s.vframes = 1; s.texture = tx; s.hframes = 6; s.vframes = 12 if fr >= 100 else 1
	s.frame = clampi(fr - 100, 0, 71) if fr >= 100 else clampi(fr, 0, 5)

static func stack(root: Node2D, body_n: Node, parts: Array, lz: Array) -> void:
	## Puts the pieces of a figure in drawing order by their place among the children. parts: weapon, second weapon, shield, back arms, front arms, front gloves.
	var order := []
	if int(lz[0]) < 0: order.append(parts[0])
	if int(lz[1]) < 0: order.append(parts[1])
	if int(lz[2]) <= -2: order.append(parts[2])                         # 0.92.11: behind the body and under the arm: a shield seen from behind, the hand on its grip
	order.append(parts[3])
	if int(lz[2]) == -1: order.append(parts[2])
	order.append(body_n); order.append(parts[4])
	for i in 2: if int(lz[i]) in [0, 1]: order.append(parts[i])
	order.append(parts[5])
	for i in 2: if int(lz[i]) >= 2: order.append(parts[i])              # 2.0.0: the head of an axe that points at us is nearer than the hand
	if int(lz[2]) >= 0: order.append(parts[2])
	var at := 1                                                           # the shadow stays first
	for n in order:
		if n == null: continue
		if n.get_index() != at: root.move_child(n, at)
		at += 1

static func draw_arms(node: Node2D, arm_data: Array, front: bool, sleeve_col: Array, glove_col: Array, part := 0) -> void:
	## Two straight pieces from shoulder to hand, bent at an elbow that hangs down; then the fist, closed on whatever it holds.
	## 0.92.0: drawn as pixel art, worked out every frame: a sleeve two pixels wide, its lit pixel on the side the light comes from, a
	## one-pixel line round it in the ink the figure is outlined in, and a fist of nine pixels (three by three). part 2: the fist alone, drawn again over what it holds.
	## 2.0.1: part 3: only what lies under the beard and the hair, as the figure's own arms do ("the arms look like they're above my character's body"): drawn inside the figure, before them.
	## An arm: [shoulder, hand, before the body, in shade, which side is away from the body, hangs, hinge, at ease, how much is under the beard (0 none, 1 all, 2 the upper arm), which way the
	## handle in the fist runs (INF: none)].
	if sleeve_col.size() < 4 or glove_col.size() < 4: return
	for a in arm_data:
		if bool(a[2]) != front: continue
		var under := int(a[8]) if a.size() > 8 else 0
		if part == 3 and under == 0: continue
		var s := Vector2i((a[0] as Vector2).round()); var h := Vector2i((a[1] as Vector2).round()); var out := float(a[4]) if a.size() > 4 else 0.0
		var hung: int = signi(int(signf(out))) if a.size() > 5 and bool(a[5]) else 0      # 1.29.0: seen from the front or from behind an arm at somebody's side hangs beside the body: no line between the two, only shade (with a line all round it stood out in front)
		var e := Vector2i(elbow_at(Vector2(s), Vector2(h), float(a[6]) if a.size() > 6 else 0.0, out, a.size() > 5 and bool(a[5]), a.size() > 7 and bool(a[7])).round())
		var px := {}; var side := -1 if hung < 0 and out < -0.9 else 1      # px: a pixel of the sleeve: 1 lit, 0 not, and 2 more on the forearm. (Facing us or away, the sleeve on the left lies beside the body, as the figure's own does)
		_limb_px(px, s, e, side, 0); _limb_px(px, e, h, side, 2)
		var fist := []                                                     # 0.92.0 (round 2): a chunky fist of nine pixels round the grip, as the townsfolk's hands
		for fy in [-1, 0, 1]:
			for fx in [-1, 0, 1]: fist.append(h + Vector2i(fx, fy))
		for f in fist: px.erase(f)
		var all := px.duplicate()
		for f in fist: all[f] = 4
		var dk := 1 if bool(a[3]) else 0                                    # the far arm, in shade
		var mine := func(q: Vector2i) -> bool:                              # whether this part draws that pixel, and the line beside it
			var v := int(all[q])
			if part == 2: return v == 4
			var low: bool = under == 1 and v < 4 or under == 2 and v < 2; return low == (part == 3)
		var grip := Vector2.from_angle(float(a[9])).orthogonal() if a.size() > 9 and is_finite(float(a[9])) else Vector2.ZERO
		for q in all:
			if not mine.call(q): continue
			var v := int(all[q])
			for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var n: Vector2i = q + o
				if all.has(n) or (hung != 0 and ((o.x == -hung and (v < 2 or absf(out) > 0.9)) or (o.y == -1 and q.y <= s.y))): continue
				if part == 2 and grip != Vector2.ZERO and absf(Vector2(n - h).dot(grip)) < 1.0: continue      # 2.0.1: no line where the handle goes into the fist
				node.draw_rect(Rect2(Vector2(n), Vector2.ONE), INK)
		if part != 2:
			for q in px: if mine.call(q): node.draw_rect(Rect2(Vector2(q), Vector2.ONE), sleeve_col[(3 if int(px[q]) % 2 == 1 else 2) - dk if hung == 0 else (3 if hung < 0 else 1) - (0 if int(px[q]) % 2 == 1 else signi(-hung))])
			if part == 3: continue
		for i in 9:
			var dd: int = (i % 3) + (i / 3)                                     # lit on its upper left, in shade on its lower right
			node.draw_rect(Rect2(Vector2(fist[i]), Vector2.ONE), glove_col[maxi(1, (3 if dd <= 1 else (1 if dd >= 4 else 2)) - dk)])

static func elbow_at(s: Vector2, h: Vector2, hinge: float, outw := 0.0, straight := false, easy := false) -> Vector2:
	## Where the elbow is, for a shoulder at s and a hand at h. 1.5.1: the elbow is a hinge, and a hinge folds one way only. Side on
	## (hinge = 1 facing left, -1 facing right) the arm folds in the one plane we see it in: a hand held out ahead has its elbow below and
	## behind, a hand raised over the head has its elbow ahead and up, a hand hanging down has it behind, and it never flips from one side of
	## the arm to the other as the hand goes round. Facing us or away (hinge 0) the elbow goes out to the side and down, never across the chest.
	## 2.0.1: easy: an arm with nothing to do. Its upper arm hangs from the shoulder and the forearm goes on to the hand; a hand right below the shoulder is at the end of a straight arm. From the
	## one to the other it goes by degrees. ("the arm bends unnaturally": the elbow folded in over the belly at the top of every step.)
	var d := h - s; var dist: float = minf(d.length(), ARM * 2.0 - 0.05); var bend := sqrt(maxf(0.0, ARM * ARM - dist * dist / 4.0))
	if easy and d.y > 0.0:
		var hang := s + Vector2(0.3 * outw if hinge == 0.0 else 0.4 * hinge, minf(ARM, d.y + 0.4)); var over := h.distance_to(hang) - ARM
		if over > 0.0: hang = hang.move_toward(h, over)
		return (s + d * 0.5).lerp(hang, smoothstep(0.18, 0.5, absf(d.x) / d.y))
	var n := d.normalized().orthogonal()
	if hinge != 0.0:
		n *= hinge
		if d.y > 0.0 and absf(d.x) < d.y * 0.7: bend = minf(bend, 1.5)    # a hand hanging at the side: the arm hangs nearly straight, the elbow a little behind
	else:
		if n.y < 0.0: n = -n
		if d.y > 0.0 and absf(d.x) < d.y * 0.6:                           # an arm hanging down: its elbow goes outward, away from the body, and it hardly bends
			if outw != 0.0: n = Vector2(outw, 0.0); bend = minf(bend, 1.5)
			if straight: bend = 0.0                                          # seen from the front or the back a hanging arm is a straight line: its swing is toward us and away, so it only shortens
		elif outw != 0.0 and signf(n.x) != signf(outw) and absf(n.x) > 0.3 and (absf(outw) > 0.9 or n.y < 0.25): n = -n      # (raised, it still bends outward; 1.29.1: at a slant, where outw is a half, only if that does not lift the elbow to your chin)
	return s + d * 0.5 + n * bend

static func _limb_px(px: Dictionary, a: Vector2i, b: Vector2i, side := 1, more := 0) -> void:
	## The pixels of a limb from a to b: a line one pixel wide, doubled across it (1: the pixel toward the light, 0: the other). side: which way it is doubled; more: added to every number.
	var d := b - a; var steep := absi(d.y) >= absi(d.x); var n := maxi(absi(d.x), absi(d.y)); var lit := 1 if side > 0 or not steep else 0
	for i in n + 1:
		var p := a + Vector2i((Vector2(d) * (float(i) / maxf(1.0, n))).round())
		if more == 0 or not px.has(p) or int(px[p]) == 0: px[p] = lit + more
		var q := p + (Vector2i(side, 0) if steep else Vector2i(0, 1))
		if not px.has(q): px[q] = 1 - lit + more

func wdef() -> Dictionary: return Arsenal.now()                      # 1.12.0: as this very weapon handles, not only its kind

func held_path() -> String:
	## 0.92.0: the strip of angles of the weapon in hand, in its grade: each grade is drawn in its own metal (art_src/art92_people_gear.py).
	if G.zw_hand() != "" and ResourceLoader.exists("res://assets/%s.png" % String(G.weapon_now().strip)): return String(G.weapon_now().strip)      # 1.1.0: a zone weapon's own strip
	return "actors/wr_%s_%d" % [String(wdef().tex).trim_prefix("w_"), clampi(int(G.weapon_now().grade), 1, 6)]

func refresh_weapon() -> void:
	Looks.held(weapon, held_path())                                    # 0.92.0: a finer grade shows its metal in the picture itself, not by a tint
	Looks.held(weapon2, held_path()); hand2.visible = G.state.player.weapon in ["dagger", "axes"]
	shield.visible = G.state.player.weapon == "sword"; shield_fr = clampi(int(G.weapon_now().grade), 1, 6) - 1
	if arms.shoots() and int(G.state.stats.get("kills", 0)) > 0 and world != null and world.hud != null: G.tip("arm_" + String(wdef().type), String(DB.WEAPONS[String(wdef().type)].desc))      # 1.12.0: the first time you take up a kind of weapon, how it works
	combo = 0; arms.reset(); ammo = arms.full_ammo(); reload = 0.0; state = MOVE if not dead else DEAD
	if tool != "": _take_tool(tool)                                    # 1.29.3: you change what you wear or carry with your tools out: they stay in your hand (the hero went on digging with his sword)

func _on_level(l: int) -> void:
	FxSheet.play(world.floor_fx, "pillar", position, "magic_gold", {"follow": self}); FxSheet.both(world, "wave_44", position, "magic_gold"); world.number(position, "Level %d" % l, Color("ffe08a"), true); Sfx.play("level_up"); G.toast.emit(("Level %d! You have %d stat points and a passive to pick." if l % int(DB.PASSIVE_EVERY) == 0 else "Level %d! You have %d stat points to spend.") % [l, int(DB.STAT_POINTS)], "star")

func on_road() -> bool:
	## 0.72.0: a road is quicker going than open country.
	if not world.zone.is_empty(): return false
	var g: int = world.ground_at(world.tile_of(position)); return g == world.gi.path or g == world.gi.bridge
const ROAD_PACE := 1.12
var dig_pace := 1.0              # under the shop: mud, brambles, a flood (DigDanger)
func speed() -> float: return SPEED * dig_pace * kn.pace() * (1.15 if zw_haste > 0.0 else 1.0) * (ROAD_PACE if on_road() else 1.0) * (1.0 + G.bonus.speed / 100.0) * (1.0 + G.skill_v("swift") / 100.0) * (0.7 if chill_t > 0.0 else 1.0) * (0.2 if snare_t > 0.0 else 1.0) * lerpf(1.0, G.run_pace(), run_k)

# ---- running (1.10.0) ----
func _run_tick(dt: float, inp: Vector2, locked: bool) -> void:
	## Tap the dash key to dash. Keep it held and you come out of the dash running, and run for as long as you hold it. An attack, a guard or an ability
	## slows you to a walk while it lasts; a blow breaks your stride.
	run_wait = maxf(0.0, run_wait - dt); var held: bool = not locked and not dead and Input.is_action_pressed("dash") and inp.length() > 0.1
	running = held and state == MOVE and run_wait <= 0.0 and snare_t <= 0.0 and stuck_t < 0.12
	if state == DASH: run_k = 0.75 if held else 0.0
	else: run_k = move_toward(run_k, 1.0 if running else 0.0, dt * (3.4 if running else 7.0))

func _run_draw(row: int) -> void:
	## 1.28.0: a run is drawn as a run, leaning and all; nothing is tilted or bounced any more.
	rig.position = Vector2.ZERO; rig.rotation = 0.0

func haste() -> float: return (1.6 if fury > 0.0 else 1.0) * (1.0 + G.skill_v("quick") / 100.0) * (1.0 + G.wm("quick") / 100.0) * (1.25 if arms.quick_t > 0.0 else 1.0) * arms.more.haste()
func crit_chance() -> float: return 5.0 + float(G.bonus.crit) + G.skill_v("precision")
func on_kill() -> void:
	## Something you were fighting has gone down.
	if dead: return
	kn.kill()
	if G.skill_rank("thirst") > 0: hp = min(G.max_hp(), hp + G.max_hp() * G.skill_v("thirst") / 100.0)
	if G.skill_rank("tap") > 0: mana = min(G.max_mana(), mana + G.skill_v("tap"))
	if G.wm("siphon") > 0.0: mana = min(G.max_mana(), mana + G.wm("siphon"))
func spot_under(point: Vector2) -> Vector2:
	## 1.23.0: the place on the ground you mean: where the pointer is, or, with the pointer on somebody, where he stands.
	var on = HurtShape.pointed(world, point); return on.position if on != null else point
func _aimed_enemy(point: Vector2, reach: float):
	## The living creature you are pointing at, or the one nearest to where you point, if it is within reach of you.
	var on = HurtShape.pointed(world, point); if on != null and position.distance_to(on.position) < reach + on.radius: return on
	var best = null; var bd := 70.0
	for c in world.creatures:
		if is_instance_valid(c) and c.state != Creature.S_DEAD and position.distance_to(c.position) < reach + c.radius and c.position.distance_to(point) - c.radius < bd: bd = c.position.distance_to(point) - c.radius; best = c
	return best

# ------------------------------------------------------------------ frame
func _physics_process(dt: float) -> void:
	if not Net.on: _tick(dt); return
	Net.air_on(Net.HERO); _tick(dt); Net.air_off()                   # 1.9.0: what you do is seen and heard by whoever is with you
func _tick(dt: float) -> void:
	Sfx.ear = global_position      # everything out in the world is heard from where you stand
	if tool != "" and state != ATTACK and not tooled():         # the tool goes back on the belt a moment after the last blow
		tool_hold -= dt
		if tool_hold <= 0.0 or dead: _put_tool_away()
	if world.freeze > 0.0 or world.hud == null:
		if world.hud != null and not world.hud.blocking():             # 1.10.2: a key pressed in the beat a blow holds the picture still counts once it moves again (it was lost)
			for a in ["attack", "special", "dash"]: if Input.is_action_just_pressed(a): late[a] = true
		return
	var held_back := late; late = {}; var ease := at_ease()
	var pressed := func(a: String) -> bool: return (held_back.has(a) or Input.is_action_just_pressed(a)) and not ((hands_off or ease) and a in ["attack", "special"])
	var locked: bool = world.hud.blocking()
	iframes = max(0.0, iframes - dt); potion_cd = max(0.0, potion_cd - dt); empower = max(0.0, empower - dt); fury = max(0.0, fury - dt); zw_haste = max(0.0, zw_haste - dt)
	dash_max = 2 + (1 if kn.has("Long Road") > 0 else 0) + (1 if int(G.state.player.level) >= 8 else 0) + (1 if G.has_study("wind") else 0) + (1 if G.has_relic("steppe") else 0)
	snare_t = max(0.0, snare_t - dt); chill_t = max(0.0, chill_t - dt); rage_t = max(0.0, rage_t - dt); ward_flash = max(0.0, ward_flash - dt)
	ambush_t = max(0.0, ambush_t - dt); blade_t = max(0.0, blade_t - dt); thorn_t = max(0.0, thorn_t - dt); hold_t = max(0.0, hold_t - dt); thorn_flash = max(0.0, thorn_flash - dt)
	for k in skill_cd: skill_cd[k] = max(0.0, float(skill_cd[k]) - dt)
	if G.abil != abil_was:                                             # 2.2.0: what you have just put on is not ready at once: nobody changes helmets in a fight for a second War Cry
		for a in G.abil:
			if String(a) == "" or abil_was.has(a): continue
			skill_cd[a] = maxf(float(skill_cd.get(a, 0.0)), 0.5 * float(DB.SKILLS[a].cd))
			if not G.state.player.has("yard"): G.tip("abil", "%s is yours while you wear your %s. Press %d to use it." % [String(DB.SKILLS[a].name), G.gear_name(G.worn(Abil.place_of(a))).to_lower(), Abil.key_of(a)])
		abil_was = G.abil.duplicate()
	if ward_t > 0.0:
		ward_t -= dt
		if ward_t <= 0.0: ward_hp = 0.0
	if rage_t > 0.0:                                                   # the anger shows: embers rise off you while it lasts
		ember_t -= dt
		if ember_t <= 0.0: ember_t = 0.09; world.puff(position + Vector2(randf_range(-6, 6), -4 - randf() * 16.0), 1, Color("ffb050") if randf() < 0.6 else Color("ff7a30"), 5.0, 0.4)
	if burn_t > 0.0 and not dead:
		burn_t -= dt; hp -= burn_dmg * dt
		if hp <= 0.0: hp = 1.0; burn_t = 0.0
	buffered = max(0.0, buffered - dt); since_dash += dt; hurt_t = max(0.0, hurt_t - dt); combo_reset -= dt
	unhurt += dt
	if not dead and hp > 0.0:                                         # catching your breath: slowly, up to two thirds, once nothing has hit you for a while and no boss is on the field. In the shop you rest properly
		var boss_up: bool = world.boss != null and is_instance_valid(world.boss) and world.boss.state != Creature.S_DEAD
		if world.in_shop() or world.in_house() != "": hp = min(G.max_hp(), hp + G.max_hp() * 0.08 * dt)
		elif unhurt > 8.0 and not boss_up and hp < G.max_hp() * 0.66: hp = min(G.max_hp() * 0.66, hp + G.max_hp() * 0.025 * dt)
	if combo_reset <= 0.0 and not state in [ATTACK, CHARGE]: combo = 0
	if dash_charges < dash_max:
		dash_cd -= dt * (1.5 if kn.has("Long Road") == 2 else 1.0) * (1.0 + G.bonus.speed / 200.0) * (1.0 + G.skill_v("fleet") / 100.0)
		if dash_cd <= 0.0: dash_charges += 1; dash_cd = 0.95
	mana = min(G.max_mana(), mana + G.mana_regen() * dt * (0.0 if state == GUARD else 1.0))
	if float(G.bonus.get("mend", 0.0)) > 0.0 and not dead and hp > 0.0 and hp < G.max_hp(): hp = minf(G.max_hp(), hp + float(G.bonus.mend) * dt)      # 0.79.0: a meal today: a little health back each second
	if reload > 0.0:
		reload -= dt
		if reload <= 0.0: ammo = arms.full_ammo()
	arms.tick(dt)
	if flit_t > 0.0 and not dead:                                      # and the second cut, a beat after you are past
		flit_t -= dt
		if flit_t <= 0.0: _flit_back()
	if dead:
		respawn_t -= dt; _fallen()
		if respawn_t <= 0.0 and not DoorFade.busy(): DoorFade.go(world, _respawn, 0.25, 0.4)
		return
	if ease: _lay_by()
	if world.dig != null and world.dig.on() and world.dig.rails != null and world.dig.rails.ride != null:      # in a mine cart: it carries you (DigRails)
		state = MOVE; buffered = 0.0; world.dig.rails.drive(dt, locked)
		if not locked and Input.is_action_just_pressed("dash"): world.dig.rails.step_out()
		_animate(dt, Vector2.ZERO); return
	var inp := Vector2.ZERO
	if not locked:
		inp = Input.get_vector("move_left", "move_right", "move_up", "move_down")
		aim = (get_global_mouse_position() - (global_position + Vector2(0, -13)))
		aim = aim.normalized() if aim.length() > 1.0 else Vector2.RIGHT
		var stick := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
		if stick.length() > 0.35: pad_aim = stick.normalized()
		var mp := get_viewport().get_mouse_position()
		if stick.length() <= 0.35 and mp.distance_to(last_mp) > 3.0: pad_aim = Vector2.ZERO      # the mouse moved: it takes aim back from the stick
		last_mp = mp
		if pad_aim != Vector2.ZERO: aim = pad_aim
		if auto_aim != Vector2.ZERO: aim = auto_aim
		if pressed.call("attack"): buffered = 0.18; press_age = 0.0; held_on = true      # 1.13.0: whether this is a tap or the start of a charge is known when it is let go (_still_down)
		if pressed.call("dash") and state != CHANNEL: _try_dash(inp)
		if not laying():                                              # (with the build menu open down there, these keys are its own: Q and E turn its pages, a number picks from the page)
			if Input.is_action_just_pressed("potion"): _potion()
			for i in G.BAR: if Input.is_action_just_pressed("skill%d" % (i + 1)): try_skill(i)
			if Input.is_action_just_pressed("swap") and state == MOVE and not tooled(): _swap()
			if Input.is_action_just_pressed("interact") and state == MOVE: world.town.interact()
			if Input.is_action_just_pressed("work") and state == MOVE: world.town.work_here()
	kn.tick(dt, inp); _run_tick(dt, inp, locked); _tools_tick(dt, locked)
	var special: bool = not locked and Input.is_action_pressed("special") and not (ease or hands_off and state == MOVE)
	var sp_kind: String = wdef().special
	var move_mult := 1.0
	atk_owed = maxf(0.0, atk_owed - dt); sp_no = maxf(0.0, sp_no - dt)
	for sk in sp_cds: sp_cds[sk] = maxf(0.0, float(sp_cds[sk]) - dt)
	if (state == ATTACK or (state == CHARGE and charge_by == "hold")) and not locked and sp_kind in ["guard", "parry"] and pressed.call("special") and (sp_kind == "guard" or sp_ready("parry")): _break_off(sp_kind)
	var hold: bool = not locked and Input.is_action_pressed("attack") and not (ease or hands_off and state == MOVE)
	press_age += dt; last_foe_t += dt
	if not hold:
		dig_hold = false
		if held_on and state == ATTACK and atk_t >= 0.0: buffered = 0.18      # tapped during a swing: the next one follows it
		held_on = false
	if tool != "" and tooled() and state == MOVE and not locked and (special or pressed.call("special")): _put_tool_away(); tool_wait = 0.4      # the right button is for fighting: the tool makes room for it
	match state:
		MOVE:
			if pressed.call("special") and not locked and arms.on_tap(sp_kind): arms.special(sp_kind)
			elif special and sp_kind == "motes" and sp_ready("motes", pressed.call("special")): state = CHARGE; charge_t = 0.0; charge_by = ""; arms.mote_t = 0.0
			elif special and sp_kind == "guard": state = GUARD; guard_t = 0.0
			elif special and sp_kind == "whirl" and sp_ready("whirl", pressed.call("special")): state = CHARGE; charge_t = 0.0; charge_by = ""
			elif not locked and pressed.call("special") and sp_kind == "parry" and sp_ready("parry"): _parry_up()
			elif (buffered > 0.0 or (hold and held_on)) and atk_owed <= 0.0: _next_attack()
		CHARGE when charge_by == "hold": move_mult = _charge_tick(dt, hold, special, sp_kind)
		ATTACK:
			move_mult = arms_move(); _attack_tick(dt)
			if state == ATTACK and atk_t > 0.0 and not locked and pressed.call("special") and arms.on_tap(sp_kind): arms.special(sp_kind)
		DASH:
			dash_t -= dt; ghost_t -= dt
			if ghost_t <= 0.0: ghost_t = 0.03; _ghost()
			position = world.slide(position, dash_dir * DASH_SPEED * kn.reach() * float(G.settings.dash) * dt, RADIUS)
			if dash_t <= 0.0: kn.dashed(); state = MOVE; since_dash = 0.0; vel = dash_dir * speed(); last_dash_len = position.distance_to(dash_from)
		GUARD:
			guard_t += dt; move_mult = 0.45
			if buffered > 0.0 and mana >= 15.0 and atk_owed <= 0.0: buffered = 0.0; mana -= 15.0; _begin_sweep(2.5, 46.0)
			elif not special: state = MOVE
		CHARGE when sp_kind == "motes":                                  # 1.12.0: a wand gathers motes while the button is held, and sends them when it is let go
			charge_t = minf(1.0, charge_t + dt); move_mult = 0.6; arms.gather_tick(dt)
			if not special: state = MOVE; arms.send_motes()
		CHARGE:
			charge_t = min(1.0, charge_t + dt / 0.7); move_mult = 0.35
			if not special:
				if sp_kind == "whirl":
					if charge_t > 0.15: mana -= sp_need(); sp_used("whirl"); quake = charge_t >= 1.0 and G.has_perk("quake"); _begin_sweep(1.8 + 3.0 * charge_t, 60.0)
					else: state = MOVE
				else: state = MOVE
		STANCE:
			stance_t += dt; move_mult = 0.0
			if stance_t > 0.44: state = MOVE
		CAST:
			move_mult = 0.0; cast_t -= dt; var k := 1.0 - cast_t / cast_len
			if cast_kind == "rush":                                        # carried forward faster than a dash, cutting whatever the path crosses
				ghost_t -= dt
				if ghost_t <= 0.0: ghost_t = 0.02; _ghost()
				position = world.slide(position, cast_dir * 96.0 / cast_len * dt, RADIUS)
				for c in world.creatures:
					if not cast_hit.has(c) and HurtShape.hittable(c) and passing(c, 13.0):
						cast_hit.append(c); _skill_strike(c, cast_dmg, cast_dir, true)
			elif cast_kind == "flit":                                      # 1.11.0: the daggers' charged attack: through them, a cut as you pass
				ghost_t -= dt
				if ghost_t <= 0.0: ghost_t = 0.03; _ghost()
				position = world.slide(position, cast_dir * 88.0 / cast_len * dt, RADIUS)
				for c in world.creatures:
					if not cast_hit.has(c) and HurtShape.hittable(c) and passing(c, 14.0):
						cast_hit.append(c); charged = true; _strike(c, cast_dmg, cast_dir, true); charged = false
			elif cast_kind == "hop":                                       # 1.12.0: back out of reach, shooting as you go
				cast_hop = sin(k * PI) * 9.0; position = world.slide(position, cast_dir * 62.0 / cast_len * dt, RADIUS)
			elif cast_kind == "pounce":
				cast_hop = sin(k * PI) * 17.0; position = world.slide(position, cast_dir * cast_far / cast_len * dt, RADIUS); ghost_t -= dt
				if ghost_t <= 0.0: ghost_t = 0.05; _ghost()
			elif ArmsMore.CASTS.has(cast_kind): Net.air_on(Net.HERO); arms.more.cast_tick(dt, k); Net.air_off()
			elif cast_kind == "slam": cast_hop = sin(clampf(k / 0.55, 0.0, 1.0) * PI) * 16.0      # up, and down again as the blow lands
			if cast_t <= 0.0:
				if cast_kind == "rush":
					vel = cast_dir * speed(); since_dash = 0.0
					if G.skill_rank("rush") >= 3 and not cast_hit.is_empty(): empower = 1.5
				if cast_kind == "flit": vel = cast_dir * speed() * 0.5; since_dash = 9.0; flit_again = cast_hit.duplicate(); flit_t = 0.11
				var was_cast := cast_kind; cast_hop = 0.0; cast_kind = ""; state = MOVE
				if was_cast == "pounce": arms.pounced()
				elif ArmsMore.CASTS.has(was_cast): arms.more.cast_done(was_cast)
		CHANNEL:
			move_mult = 0.0; channel_t -= dt
			if not is_instance_valid(channel_target) or channel_target.state == Creature.S_DEAD: state = MOVE
			elif channel_t <= 0.0: state = MOVE
	if state != DASH:
		var target := inp * speed() * move_mult
		vel = vel.lerp(target, min(1.0, (2.6 if world.on_ice(position) else 18.0) * dt))      # 1.8.0: ice underground: you slide
		knock = knock.lerp(Vector2.ZERO, min(1.0, 9.0 * dt))
		var was_at := position; position = world.slide(position, (vel + knock) * dt, RADIUS)
		if inp != Vector2.ZERO: position = world.led(was_at, position, inp * speed() * move_mult * dt, RADIUS)
		_held_up(was_at, inp, dt)
	_animate(dt, inp)

# ------------------------------------------------------------------ abilities
func at_ease() -> bool:
	## 1.27.0: in your shop, and in every other house, the weapon stays on your back: no attacks, no blocking and no abilities until you are outside again.
	return world.in_shop() or world.in_house() != ""
func _lay_by() -> void:
	## Whatever was under way as you came in at the door is over.
	buffered = 0.0; held_on = false
	if state in [ATTACK, CHARGE, GUARD, STANCE, CAST, CHANNEL]: state = MOVE; cast_kind = ""; cast_hop = 0.0; charge_by = ""; charge_t = 0.0; atk_full = false; charged = false; smear_t = 9.0; flit_t = 0.0
	if tool != "": _put_tool_away()
func try_skill(i: int) -> bool:
	## Use the ability on key i of the bar, if there is one, it is ready, and there is the mana for it.
	var id := String(G.skill_bar()[i]); var r := G.skill_rank(id) if id != "" else 0
	if r <= 0 or dead or state in [DASH, CAST, CHANNEL]: return false
	if at_ease(): world.number(position, "Not indoors", Color("ffd0a0")); Sfx.play("error", 0.25); return false
	var d: Dictionary = DB.SKILLS[id]
	if float(skill_cd.get(id, 0.0)) > 0.0: Sfx.play("error", 0.25); return false
	if mana < float(d.mana): world.number(position, "No mana", Color("8ab4ff")); Sfx.play("error", 0.25); return false
	var point: Vector2 = get_global_mouse_position() if (pad_aim == Vector2.ZERO and auto_aim == Vector2.ZERO) else position + aim * 90.0
	if id in ["spark", "starfall", "vines"]: point = spot_under(point)
	var foe = _aimed_enemy(point, 150.0) if id in ["step", "mark"] else null
	if id == "mark" and foe == null: world.number(position, "No target", Color("ff8a7a")); Sfx.play("error", 0.25); return false
	mana -= float(d.mana); skill_cd[id] = float(d.cd); kn.cast(id); calm_t = 0.0; buffered = 0.0
	if state in [ATTACK, GUARD, CHARGE, STANCE]: state = MOVE
	var v := G.skill_v(id); var power := G.weapon_damage(true, String(d.stat)) * (1.0 + G.skill_v("potency") / 100.0) * (1.0 + float(G.bonus.get("spell", 0.0)) / 100.0) * (rage_mult if rage_t > 0.0 else 1.0) * (1.0 + G.skill_v("kin") / 100.0 if summons > 0 else 1.0) * (1.0 + G.skill_v("frenzy") / 100.0 if hp < G.max_hp() * 0.5 else 1.0)
	var wild := power * (1.0 + G.skill_v("pack") / 100.0)
	if G.skill_rank("spellblade") > 0: blade_t = 6.0
	match id:
		"rush":
			state = CAST; cast_kind = "rush"; cast_len = 0.15; cast_t = cast_len; cast_dir = aim; cast_from = position; cast_dmg = power * v; cast_hit = []; iframes = max(iframes, 0.3); knock = Vector2.ZERO
			SkillFx.cast(world, "rush", position, {"to": position, "owner_p": self})      # the smear is drawn from the first frame and grows behind you (0.54.0: it used to appear whole once the charge was over)
			Sfx.play("swing3", 0.9); world.fx("dust", 4, position, 0, Color.WHITE, 18.0, 1.4); world.kick(aim, 2.0)
		"slam":
			state = CAST; cast_kind = "slam"; cast_len = 0.4; cast_t = cast_len; iframes = max(iframes, 0.24); vel = Vector2.ZERO
			SkillFx.cast(world, "slam", position, {"rank": r, "dmg": power * v, "radius": [44.0, 50.0, 58.0][r - 1]})
		"cry":
			rage_t = 8.0; rage_mult = 1.0 + v / 100.0; SkillFx.cast(world, "cry", position, {"owner_p": self})
		"firebolt":
			SkillFx.cast(world, "firebolt", position + aim * 8.0, {"rank": r, "dmg": power * v, "dir": aim}); knock = -aim * 34.0; landed = 0.6
		"nova":
			SkillFx.cast(world, "nova", position, {"rank": r, "dmg": power * v, "radius": [54.0, 62.0, 72.0][r - 1]})
		"spark":
			SkillFx.cast(world, "spark", position, {"rank": r, "dmg": power * v, "to": position + (point - position).limit_length(130.0)}); knock = -aim * 20.0
		"starfall":
			SkillFx.cast(world, "starfall", position + (point - position).limit_length(140.0), {"rank": r, "dmg": power * v}); Sfx.play("swing_heavy", 0.5, 0.6)
		"mend":
			SkillFx.cast(world, "mend", position, {"owner_p": self, "dmg": v})
		"ward":
			ward_hp = G.max_hp() * v / 100.0; ward_t = 6.0; SkillFx.cast(world, "ward", position, {"owner_p": self})
		"blink":
			var want: Vector2 = (point - position).limit_length(v); var dest := position; var steps := int(ceil(want.length() / 5.0))
			for sidx in range(1, steps + 1):                                   # as far toward the point as there is open ground
				var q: Vector2 = position + want * float(sidx) / float(max(1, steps))
				if world.free_at(q, RADIUS): dest = q
			SkillFx.cast(world, "blinkout", position); position = dest; iframes = max(iframes, 0.3); vel = Vector2.ZERO; knock = Vector2.ZERO; world.cam.reset_smoothing()
			SkillFx.cast(world, "blinkin", position, {"radius": 26.0 if r >= 3 else 16.0})
			if r >= 3:
				for c in world.creatures:
					if is_instance_valid(c) and c.state != Creature.S_DEAD and c.position.distance_to(position) < 26.0 + c.radius: _skill_strike(c, power * 1.2, (c.position - position).normalized(), false)
		"hook":
			SkillFx.cast(world, "hook", position + aim * 6.0, {"rank": r, "dmg": power * v, "dir": aim, "owner_p": self}); Sfx.play("shoot", 0.6, 0.5); knock = -aim * 16.0
		"bash":                                                            # 1.1.1: the Knight's opener: everything in front of you is struck and stunned
			var struck := 0
			for c in world.creatures.duplicate():
				if HurtShape.hittable(c) and ((c.position.distance_to(position) < 30.0 + c.radius and (c.position - position).normalized().dot(aim) > 0.2) or blade_meets(c, aim, 32.0, 1.1)):
					_skill_strike(c, power * v, aim, true); struck += 1
					if is_instance_valid(c) and c.state != Creature.S_DEAD: c.stun(1.5)
			knock = aim * 60.0; world.fx("dust", 4, position + aim * 10.0, 0, Color.WHITE, 20.0, 1.4); world.fx("ring", 5, position + aim * 14.0 + Vector2(0, -8), 0, Color("ffe9a8"), 20.0, 1.2)
			Sfx.play("swing_heavy", 0.8); if struck > 0: Sfx.play("block", 0.7, 0.2)
		"hold":                                                            # and his wall: six seconds of taking far less and giving no ground
			hold_t = 6.0; hold_v = v; knock = Vector2.ZERO; world.fx("ring", 5, position + Vector2(0, -8), 0, Color("a8d0ff"), 30.0, 1.6); world.fx("sparkle", 8, position + Vector2(0, -9), 0, Color("d8ecff"), 18.0); Sfx.play("block", 0.9, 0.3)
		"whirl":                                                           # the Berserker's spin: two turns, each hitting everything round you
			_whirl_turn(power * v, 0); get_tree().create_timer(0.22).timeout.connect(_whirl_turn.bind(power * v, 1)); iframes = max(iframes, 0.2)
		"thorns":
			thorn_t = 5.0; thorn_dmg = power * v; SkillFx.cast(world, "thorns", position, {"owner_p": self})
		"step":
			var dest := position; var steps := 12
			if foe != null:                                                    # behind it if there is room there, beside it if not
				var away: Vector2 = (foe.position - position).normalized(); if away == Vector2.ZERO: away = aim
				for ang in [0.0, 0.8, -0.8, 1.6, -1.6, PI]:
					var q: Vector2 = foe.position + away.rotated(ang) * (foe.radius + 13.0)
					if world.free_at(q, RADIUS): dest = q; break
			else:                                                              # nothing to step behind: a short step forward, as far as there is open ground
				for sidx in range(1, steps + 1):
					var q: Vector2 = position + aim * 60.0 * float(sidx) / float(steps)
					if world.free_at(q, RADIUS): dest = q
			SkillFx.cast(world, "blinkout", position); position = dest; iframes = max(iframes, 0.3); vel = Vector2.ZERO; knock = Vector2.ZERO; world.cam.reset_smoothing()
			SkillFx.cast(world, "stepin", position); ambush_t = 3.0; ambush_more = v / 100.0
		"knives":
			SkillFx.cast(world, "knives", position, {"rank": r, "dmg": power * v, "dir": aim}); knock = -aim * 22.0
		"smoke":
			SkillFx.cast(world, "smoke", position, {"rank": r, "dmg": v, "radius": 62.0})
		"mark":
			SkillFx.cast(world, "mark", foe.position, {"owner_c": foe, "dmg": v / 100.0})
		"wolf":
			SkillFx.cast(world, "wolf", world._free_near(position + aim * 16.0), {"rank": r, "dmg": wild * v, "owner_p": self})
		"vines":
			SkillFx.cast(world, "vines", position + (point - position).limit_length(130.0), {"rank": r, "dmg": wild * v, "radius": [38.0, 44.0, 50.0][r - 1]})
		"totem":
			SkillFx.cast(world, "totem", world._free_near(position + aim * 14.0), {"rank": r, "dmg": wild * v, "owner_p": self})
		"stampede":
			SkillFx.cast(world, "stampede", position, {"rank": r, "dmg": wild * v, "dir": aim}); knock = -aim * 30.0
	return true

func _whirl_turn(dmg: float, turn: int) -> void:
	Net.air_on(Net.HERO); _whirl(dmg, turn); Net.air_off()
func _whirl(dmg: float, turn: int) -> void:
	if dead or not is_inside_tree(): return
	for c in world.creatures.duplicate():
		if HurtShape.hittable(c) and (c.position.distance_to(position) < 40.0 + c.radius or blade_meets(c, aim, 40.0, PI)): _skill_strike(c, dmg, (c.position - position).normalized(), false)
	for q in 2: FxSheet.play(world.fx_root, "slash_big", position + Vector2(0, -8), "foam", {"dir": Vector2.RIGHT.rotated(turn * 1.3 + q * PI), "world": world})
	FxSheet.both(world, "wave_44", position, FxDraw.ground_ramp(world, position)); Sfx.play("swing3", 0.9, 0.1 * turn)

func _skill_strike(c, dmg: float, dir: Vector2, heavy: bool) -> void:
	last_foe = c; last_foe_t = 0.0
	## A blow from an ability that the body itself delivers: the same freeze, sparks and kick as a sword cut.
	var crit: bool = randf() * 100.0 < crit_chance()
	c.take_hit(dmg * (1.6 if crit else 1.0), dir * (170.0 if heavy else 110.0), crit)
	var at: Vector2 = where_struck(c) if is_instance_valid(c) else position
	if crit: FxSheet.play(world.fx_root, "crit", at, "magic_gold", {"world": world})
	world.slashmark(at, dir, 26.0, Color("fff6d0") if crit else Color.WHITE)
	world.spray(at, dir, 10, Color.WHITE, 150.0); world.hitstop(0.07 + (0.03 if crit else 0.0), 2.0); world.kick(dir, 3.0); Sfx.play("crit" if crit else "hit", 0.8)

# ------------------------------------------------------------------ attacks
## ---- Test 2: under the shop there are two ways to go about, and only R goes from one to the other. With your tools out you dig, chop and gather, whoever is near, and a
## blow at somebody hurts only a little; with your weapon out you fight. (The pick turned into the weapon by itself when an enemy came close, and the player stood behind a bit of
## earth that he could not clear.) A shield, a spell or an ability takes the tool out of your hand for a moment, and then it is back.
const TOOL_HIT := 0.35           # what a blow with a tool does to somebody who is after you, in parts of the weapon's own
var tools_out := true
var tool_wait := 0.0
var tools_key := 0.0             # the key was pressed in the middle of something: it counts as soon as that is over
func tooled() -> bool: return tools_out and world.dig != null and world.dig.on()
func take_up(tools: bool) -> void:
	tools_out = tools; dig_hold = false; held_on = false; buffered = 0.0; smear_t = 9.0; tool_wait = 0.0; tools_key = 0.0
	if state == ATTACK or (state == CHARGE and charge_by == "hold"): state = MOVE; charge_by = ""; charge_t = 0.0; charged = false; atk_full = false
	if tools: _take_tool("pick")
	elif tool != "": _put_tool_away()
	Sfx.play("equip", 0.45)
func _tools_tick(dt: float, locked: bool) -> void:
	tools_key = maxf(0.0, tools_key - dt)
	if not locked and Input.is_action_just_pressed("tools") and not laying():      # (R turns what you are placing, while you build)
		if world.dig == null or not world.dig.on(): world.number(position, "Only in the basement", Color("ffd0a0")); Sfx.play("error", 0.25)
		else: tools_key = 0.5
	if tools_key > 0.0 and state in [MOVE, ATTACK, CHARGE] and not dead and not atk_full: take_up(not tools_out)
	if tool != "" and tool_pic != _tool_pic(tool): _take_tool(tool)      # (a better one, just made)
	if not tooled(): return
	if state == MOVE:
		tool_wait -= dt
		if tool == "" and tool_wait <= 0.0 and not dead: _take_tool("pick")
	elif state != ATTACK and state != DASH: tool_wait = 0.3; if tool != "": _put_tool_away()
var digging := false            # the tool in hand is striking the rock itself (Dig)
var dig_hold := false           # the button has been held down since a blow at the rock: it goes on digging, and never turns into a charged attack
func dig_ready() -> bool:
	## Whether a click now would dig: you are down there with your tools out.
	return tooled()
func _tool_wanted() -> String:
	## The tool for what is in front of you, if this swing is for gathering: there is something to chop or mine there, and nothing alive within reach.
	digging = false
	if world.dig != null and world.dig.on():
		if not tools_out: return "sickle" if arms.shoots() and _plant_at_hand() else ""      # (somebody with a bow or a staff cuts plants by hand, as anywhere)
		var j0: int = world.prop_index(position + Vector2(0, -6), aim, 22.0, 0.6)
		if j0 >= 0: var k0: String = world.prop_ahead(position + Vector2(0, -6), aim, 22.0, 0.9); return "axe" if k0 in World.OPENS and String(world.prop_at[j0].id) != "gd_cabbages" else String(TOOL_FOR.get(k0, "sickle"))
		var dt: String = world.dig.tool_for(world.dig.look(self)); digging = dt != ""; return dt
	for c in world.creatures:
		if is_instance_valid(c) and c.state != Creature.S_DEAD and position.distance_to(c.position) < 44.0 + c.radius: return ""
	var got := String(TOOL_FOR.get(world.prop_ahead(position + Vector2(0, -6), aim, 22.0, 0.9), "")); return got if got != "" or not arms.shoots() or not _plant_at_hand() else "sickle"
func _plant_at_hand() -> bool:
	## 1.23.0: what you shoot goes through grass, wheat and bushes now, so somebody with a bow or a staff cuts them by hand: the plant the pointer is on (with a
	## controller, the one you squarely face), if it is in reach and nothing is after you.
	for c in world.creatures: if is_instance_valid(c) and c.state != Creature.S_DEAD and c.aggro and position.distance_to(c.position) < 210.0: return false
	var j: int = ReachMark.under(world, self, get_global_mouse_position()) if pad_aim == Vector2.ZERO and auto_aim == Vector2.ZERO else world.prop_index(position + Vector2(0, -6), aim, 18.0, 0.3)
	return j >= 0 and World.soft(String(world.prop_at[j].id))

func _begin_tool_swing(tw: String) -> void:
	## An overhead blow with the axe or the pick, down and forward onto what is in front of you.
	if tool != tw: _take_tool(tw)
	charged = false; thrust = false; slam = false      # (nothing is charged with a tool in hand)
	if digging or tooled(): dig_hold = true
	else: held_on = false
	tool_hold = 0.7; atk = [0.0, 0.16 * float(G.settings.swing), 0.22 * float(G.settings.swing), 26.0, 0.0, 70.0]; atk_coef = TOOL_HIT if tooled() else 0.0; atk_wind = 0.12; atk_t = -atk_wind; atk_dir = aim; atk_hit = []; atk_props_done = false; atk_full = false
	state = ATTACK; combo = 0; combo_reset = 0.6; swing_from = -1.5 * (1.0 if aim.x >= 0.0 else -1.0); swing_to = 0.5 * (1.0 if aim.x >= 0.0 else -1.0); smear_reach = 22.0; smear_heavy = true; smear_t = 9.0
	if Net.on: _show_swing.call_deferred()
	var side_on := Looks.way(aim, side_v)
	if side_on in [1, 2]: swing_from = 1.5; swing_to = -0.5              # 0.94.0: facing us or away, the tool starts out wide on its own hand's side and comes in to what it strikes (it went from the chest outward)
	elif side_on > 2: swing_from = (-2.35 if side_on == 3 else -1.75) * _over(aim); swing_to = 0.45 * _over(aim)      # 1.29.0: at a slant it comes down from over the shoulder, as it does side on
	if tw == "sickle":                                                 # a sweep across, low and quick. 1.24.0: as wide as a sword's, so an archer clears a patch as fast as anyone
		var way := 1.0 if aim.x >= 0.0 else -1.0; swing_from = -1.35 * way; swing_to = 0.62 * way; smear_heavy = false
		atk[1] = 0.13 * float(G.settings.swing); atk[2] = 0.18 * float(G.settings.swing); atk[3] = 34.0; atk[5] = 120.0; atk_wind = 0.09; atk_t = -atk_wind
	if digging: var qk: float = [1.0, 1.0, 0.82, 0.70, 0.60][mini(G.tool_grade(), 4)]; atk[1] = 0.10 * qk * float(G.settings.swing); atk[2] = 0.09 * qk * float(G.settings.swing); atk_wind = 0.075 * qk; atk_t = -atk_wind; tool_hold = 1.1; Sfx.play("tool_swing", 0.32, 0.1, 1.15); return      # short and quick: it goes on as long as you hold the button
	Sfx.play("tool_swing", 0.42, 0.1, 1.0 if tw != "sickle" else 1.25)      # 1.29.0: barely heard: what is struck does the talking (a greatsword's swing went with every blow)

func _tool_pic(t: String) -> String: return "actors/wr_" + t + ("_%d" % G.tool_grade() if t in ["pick", "axe"] else "")
var tool_pic := ""               # the picture of the tool in hand
func _take_tool(t: String) -> void:
	tool = t; tool_hold = 0.7; tool_pic = _tool_pic(t); Looks.held(weapon, tool_pic)

func _put_tool_away() -> void:
	tool = ""; Looks.held(weapon, held_path())

func _begin_attack() -> void:
	buffered = 0.0
	var tw := _tool_wanted()
	if tw == "" and tooled(): tw = tool if tool != "" else "pick"      # at nothing, or at somebody: the tool all the same
	if tw != "": _begin_tool_swing(tw); return                # a tree or a rock and nothing to fight: out comes the axe or the pick, for an overhead blow
	if tool != "": _put_tool_away()
	if arms.lent(): return                                             # (it is out there, on its way back)
	quake = false; charged = false; thrust = false; slam = false; arms.snip = false; arms.snip_pose = false; arms.axe_chop = false; arms.fire_seeds = false; arms.chain.clear(); face = Vector2.ZERO; combo_was = combo; told = false
	var w := wdef(); var dash_attack := since_dash < 0.22; atk_dash = dash_attack
	if arms.shoots(): arms.begin(dash_attack); return
	var steps: Array = w.combo
	twin = (dash_attack and kn.has("Twin Fangs") > 0) or bool(w.get("twice", false)); row_as = 0
	if dash_attack:
		atk = [float(w.dash) * 1.25, 0.10, 0.16, float(steps[0][3]) + 14.0, 230.0, 50.0]; combo = 1
	else:
		atk = steps[combo].duplicate(); combo = (combo + 1) % steps.size(); row_as = int(atk[6]) if atk.size() > 6 else 0
	atk[1] = float(atk[1]) / haste() * float(G.settings.swing); atk[2] = float(atk[2]) / haste() * float(G.settings.swing)
	if combo == 0 and not dash_attack and G.has_perk("momentum"): atk[0] = float(atk[0]) * 1.5
	var finisher := combo == 0 and not dash_attack; var wname: String = G.state.player.weapon
	atk_wind = (0.085 if (finisher or dash_attack) else 0.05) * {"greatsword": 1.5, "dagger": 0.84}.get(wname, 1.0) / haste() * float(G.settings.swing)
	arms.fought = 0.0; atk_coef = float(atk[0]); atk_t = -atk_wind; atk_dir = aim; atk_hit = []; atk_props_done = false; atk_full = false; state = ATTACK; combo_reset = 0.55 + atk_wind + float(atk[1]) + float(atk[2])
	var half := deg_to_rad(float(atk[5])) * 0.5; var flip := 1.0 if combo % 2 == 1 else -1.0
	if wname == "dagger": half = maxf(half, 0.95)                    # 1.13.0: a knife cuts right across you, however narrow what it can reach
	if finisher and _row_of(aim) == 0 and wname != "dagger": flip = 1.0      # 1.5.0: side on, the last blow of a combo is a heavy cut from over the head down (it rose, and ended with the blade held up across the face)
	if _row_of(aim) == 0 and atk_dir.x < 0.0: flip = -flip      # 1.5.1: facing left, a cut that comes down facing right comes down too (it rose: the combo was not mirrored)
	if _row_of(aim) != 0 and wname != "dagger": flip = -flip         # 0.94.0: facing us or away, the first cut starts out wide on the sword arm's side and comes across (twin daggers already open with each hand's own side). 1.29.1: that is your right, whichever way you face
	swing_from = -half * flip; swing_to = half * flip
	if row_as in [1, 2]: thrust = true; swing_from = 0.0; swing_to = 0.0      # 1.13.0: a thrust in the middle of a combo, or a jab with both daggers
	arms.snip_pose = row_as == 2
	smear_reach = float(atk[3]); smear_heavy = finisher or dash_attack or wname == "greatsword"; smear_t = 9.0
	knock = -atk_dir * 26.0                                   # a half-step back as the blade is drawn

# ---- 1.13.0: one button for two attacks. A press draws the weapon back; let go within TAP and it is a plain swing, at once; keep it down and it is
# charged, with no swing before it (until now a hold always cut once first).
const TAP := 0.15
var glow: ChargeGlow = null
# ---- 1.13.1: the right button's move costs mana, and takes a while to be ready again (Arsenal.RIGHT). Each move keeps its own time, so that changing
# weapons and back is no way round it.
var sp_cds := {}
var sp_no := 0.0                   # it was pressed too soon, or without the mana: the slot on the bar shows it
func sp_left(kind: String) -> float: return float(sp_cds.get(kind, 0.0))
func sp_need() -> float: return float(wdef().get("sp_mana", 0.0))
func sp_ready(kind: String, say := true) -> bool:
	if sp_left(kind) <= 0.0 and mana >= sp_need(): return true
	if say and sp_no <= 0.0:
		sp_no = 0.35; Sfx.play("error", 0.2)
		if sp_left(kind) <= 0.0: world.number(position, "No mana", Color("8ab4ff"))
		else: G.tip("comeback", "Right-click moves take a few seconds to come back. The bar shows how long.")
	return false
func sp_used(kind: String) -> void: sp_cds[kind] = float(Arsenal.RIGHT[kind][3]); calm_t = 0.0
var ch_now := {}                   # the charged attack being made: this weapon's own, or its kind's plain one when there is no mana for it
func ch_need() -> float: return float((wdef().charge as Dictionary).get("mana", 0.0))
var row_as := 0                    # how this row of the combo is struck: 0 a cut, 1 a thrust, 2 a jab with both daggers, 3 a slash with both
var press_age := 9.0               # seconds since the button went down
var combo_was := 0                 # which blow of the combo the one being drawn is, to give it back if it turns into a charge
var told := false                  # the others here have been shown this swing
func can_charge() -> bool: return not tooled() and not dig_hold and reload <= 0.0 and arms.away() < 2 and arms.chain.is_empty() and _tool_wanted() == ""
func _next_attack() -> void:
	if tooled():                                                      # held down, it goes on for as long as there is something in reach, and starts again at the next thing you come to
		if buffered > 0.0 or (Input.is_action_pressed("attack") and _tool_wanted() != ""): _begin_attack()
		return
	if held_on and press_age >= TAP and Input.is_action_pressed("attack"):
		if can_charge(): _to_charge(); return
		if reload > 0.0 or arms.away() >= 2: buffered = 0.0; return      # (waiting for the weapon: the charge starts when it is back)
	if buffered > 0.0 or (dig_hold and _tool_wanted() != ""): _begin_attack()
func _to_charge() -> void:
	if tool != "": _put_tool_away()
	state = CHARGE; charge_by = "hold"; charge_t = minf(0.6, minf(press_age, TAP + 0.05) / float(wdef().charge.time)); buffered = 0.0; charged = false; arms.fought = 0.0
func _still_down() -> bool:
	## Drawn back, and the button not let go yet: the blow waits, and after TAP it becomes a charge.
	if not held_on or atk_full or charged or tool != "" or not Input.is_action_pressed("attack"): return false
	if press_age >= TAP and dig_ready(): combo = combo_was; dig_hold = true; state = MOVE; smear_t = 9.0; return true      # down in the dig, with nobody to fight: the button held down is for digging, from the first wall you come to
	if press_age >= TAP and can_charge(): combo = combo_was; _to_charge()
	return true

func _show_swing() -> void:
	told = true
	## 1.9.0: the others here see the blade's trail too, drawn in their own game from the same few numbers.
	Net.show("swing", position, [atk_dir.angle(), swing_from, swing_to, float(atk[1]), smear_reach, smear_heavy, atk_full, atk_wind, swing_ramp()])

static func _row_of(a: Vector2) -> int:
	## How the arms move for an aim: 0 side on, 1 toward us, 2 away. 1.29.0: the figure itself has two sides more (Looks.way): coming at a slant the arms move as they do from the
	## front, going at a slant as from behind; facing left there, everything is turned over (_over).
	return Looks.way(a) if Looks.way(a) < 3 else Looks.way(a) - 2
static func _over(a: Vector2) -> float: return -1.0 if a.x < 0.0 and Looks.way(a) > 2 else 1.0      # -1 where a swing worked out for the one side must go the other way about
var side_v := 0                    # which side is shown now (Looks.way)
var lefty := false                 # 1.29.1: the picture is turned over, to face left. The hero is not: the weapon is still in the right hand, which is then the far one (HoldPose.CARRY)
func p_up() -> bool: return state == CHARGE or state == CHANNEL or G.state.player.weapon in ["bow", "staff"]      # (a string is drawn to the cheek, a staff is held up)
func _turn_over() -> void:
	## Everything with a left and a right, turned over (and back again): at a slant and facing left, a pose is worked out as if you faced right.
	aim.x = -aim.x; atk_dir.x = -atk_dir.x; dash_dir.x = -dash_dir.x; cast_dir.x = -cast_dir.x; swing_from = -swing_from; swing_to = -swing_to; over = not over
var over := false

func _release_swing() -> void:
	## The wind-up is over: step in and cut.
	var finisher := smear_heavy
	if not told: var aw := atk_wind; atk_wind = 0.0; _show_swing(); atk_wind = aw
	knock = atk_dir * float(atk[4]) * 1.25
	if finisher and combo == 0 and not charged and tool == "": kn.finisher()
	if not charged: arms.more.swung(); _row_end(finisher and combo == 0)
	if thrust:
		for q in ([-3.5, 3.5] if row_as == 2 or arms.snip_pose else [0.0]): FxSheet.play(world.fx_root, "stab", position + atk_dir * (34.0 if row_as != 2 else 26.0) + atk_dir.orthogonal() * float(q) + Vector2(0, -11), swing_ramp(), {"dir": atk_dir, "world": world})
		world.shake = maxf(world.shake, 1.0)
	if tool == "": Sfx.play("swing_heavy" if G.state.player.weapon == "greatsword" else ("swing3" if finisher else ("swing1" if combo % 2 else "swing2")), 0.7)      # 1.29.1: (a pick, an axe or a sickle has "tool_swing"; the weapon's own swing was still heard on top of it, with every stroke)
	if finisher: world.fx("dust", 4, position, 0, Color.WHITE, 18.0); world.kick(atk_dir, 1.5)

func _row_end(last: bool) -> void:
	## 1.13.0: what a zone weapon's plain swings do besides: a hook that pulls them in, a maul that shakes the ground past itself.
	var w := wdef(); if tool != "": return
	if last and bool(w.get("hook", false)): for f in kn.foes(position, 74.0): var to: Vector2 = f.position - position; if absf(atk_dir.angle_to(to)) < 1.1 and to.length() > 28.0: var pt: Vector2 = position + to.normalized() * 24.0; f.afflict("pull", pt.x, pt.y)
	if float(w.get("tremor", 0.0)) > 0.0:
		var at := position + atk_dir * (float(atk[3]) + 12.0); FxSheet.wave(world.floor_fx, at, 24.0, FxDraw.ground_ramp(world, at)); FxSheet.play(world.floor_fx, "dust", at, FxDraw.ground_ramp(world, at)); Sfx.play("thud", 0.45); world.shake = maxf(world.shake, 2.0)
		for f2 in kn.foes(at, 24.0): if not atk_hit.has(f2): arms.more.graze(f2, float(w.tremor), atk_dir, 60.0)
var twin := false
func _begin_sweep(coef: float, reach: float) -> void:
	twin = false; charged = false; thrust = false; slam = false; atk_dash = false
	atk = [coef, 0.22, 0.30, reach, 0.0, 360.0]; atk_coef = coef; atk_t = 0.0; atk_wind = 0.0; smear_reach = reach; smear_heavy = true; smear_t = 9.0; atk_dir = aim; atk_hit = []; atk_props_done = false; atk_full = true; state = ATTACK
	combo = 0; swing_from = 0.0; swing_to = TAU * 1.5; _show_swing()
	Sfx.play("swing_heavy", 0.9); world.shake = 2.0
	world.fx("ring", 5, position + Vector2(0, -8), 0, Color("d8f4ff"), 22.0, reach / 15.0)

func laying() -> bool: return world.dig != null and is_instance_valid(world.dig.build) and world.dig.build.on      # the build menu under the shop is open (on the way to another layer there is none)
var hands_off := false                  # the pointer is on a panel that stays open while you play (Yard): a click there is not a swing
var arms := Arms.new(self)         # 1.12.0: bows, axes, cannons, staffs, wands, and every charged attack that is one weapon's own
var reload_all := 1.0              # how long the reload under way takes in all
var cast_far := 0.0                # how far a leap carries
var face := Vector2.ZERO           # where the figure is turned while a charged attack spins it round (zero: to your aim)
var pose_row := 0                  # which row of the weapon's strip is shown: a bow's draw, and for the rest how much of its length is seen (Looks.LEVELS)
var pose_row2 := 0; var long := 1.0      # 1.29.1: the second weapon's, and how much of the first one is seen, as a share of its length
var shield_fr := 0                 # which picture the shield's place shows (100 and up: a tome)
var late := {}                     # 1.10.2: what was pressed while a blow held the picture still
var atk_owed := 0.0                # how long a swing you broke off keeps the next one waiting
func _break_off(kind: String) -> void:
	## 1.10.2: a swing given up, at any point of it, for a block (or a parry, with the daggers): the shield is up at once. The next swing comes no
	## sooner than it would have, so breaking off is a way to defend and not a way to attack faster.
	atk_owed = maxf(0.0, float(atk[1]) + float(atk[2]) * 0.45 - atk_t); buffered = 0.0; smear_t = 9.0; atk_full = false
	if tool != "": _put_tool_away()
	if kind == "guard": state = GUARD; guard_t = 0.0
	else: _parry_up()
func _parry_up() -> void:
	## The daggers cross before you. 1.13.0: you can see and hear it, whether or not anything lands on it.
	state = STANCE; stance_t = 0.0; arms.fought = 0.0; sp_used("parry"); Sfx.play("glint", 0.55); var at := position + Vector2(0, -13) + aim * (12.0 if _row_of(aim) == 0 else 9.0)
	FxSheet.play(world.fx_root, "gleam", at, "foam", {"world": world, "fps": 30.0}); world.spray(at, aim, 4, FxDraw.c("foam", 4), 60.0, 2.0)

# ---- 1.23.0: what a blade hits is what it is seen to cross: the body as it is drawn (HurtShape), not a circle round its feet.
var touch_at := Vector2.INF        # where a shot of yours has just gone in (none: a blade's blow lands on the side toward you)
func passing(c, r: float) -> bool: return c.position.distance_to(position) < c.radius + r or HurtShape.gap(c, position + Vector2(0, -9)) < r * 0.6
func blade_meets(c, way: Vector2, reach: float, half: float) -> bool:
	## The great ones by all of their body; anybody else has to stand about as near as he always had to, but a tall one in front of you is reached by his back too.
	var arm := position + Vector2(0, -10); var off: Vector2 = c.position - position
	if not c.is_boss and c.radius < 13.0 and (absf(off.x) > reach + c.radius + 2.0 or off.y < -reach - c.radius or off.y > reach + c.radius + minf(16.0, c.drawn_h * 0.35)): return false
	var near: float = HurtShape.gap(c, arm) if absf(c.position.x - position.x) < 200.0 + reach and absf(c.position.y - position.y) < 200.0 + reach else 1e9
	if near > reach: return false
	if half >= PI or near < 1.0: return true
	var n := maxi(1, ceili(half / 0.35))
	for i in range(-n, n + 1): if HurtShape.meets(c, arm, arm + way.rotated(half * i / float(n)) * reach, 1.0) <= 1.0: return true
	return false
func where_struck(c) -> Vector2:
	## Where on its body a blow of yours shows: where the shot went in, or a little inside the side nearest to you.
	if touch_at != Vector2.INF: return touch_at
	var on: Vector2 = HurtShape.nearest(c, position + Vector2(0, -11)); return on.move_toward(c.mid(), 5.0)

func _attack_tick(dt: float) -> void:
	if atk_t < 0.0 and atk_t + dt >= 0.0 and _still_down(): atk_t = -0.0001; return
	var was := atk_t; atk_t += dt
	if was < 0.0 and atk_t >= 0.0 and not atk_full:
		if arms.shoots() and tool == "": arms.loose()      # 1.23.0: (chopping a tree with a bow in hand used to send an arrow off as well)
		else: _release_swing()
	if atk_t < 0.0: return
	var swing := float(atk[1]); var rec := float(atk[2])
	if was <= swing and atk_t > swing:
		smear_t = 0.0
		if slam: _slam_land()
	if atk_t <= swing and atk_t >= swing * (0.0 if atk_full else 0.3) and float(atk[3]) > 0.0:      # the blow lands as the blade comes across, not the instant it starts
		var half := PI if atk_full else deg_to_rad(float(atk[5])) * 0.5
		var origin := position + Vector2(0, -6)
		var most := (3 if G.state.player.weapon == "dagger" and not charged and not atk_full else 99) if tool == "" else 1; var all: Array = world.creatures if tool == "" else (world.creatures.filter(func(c): return is_instance_valid(c) and c.aggro) if tooled() else [])      # an axe or a pick is not swung at anything alive, but for whoever is after you down there
		if most < 99 and all.size() > 1: all = all.filter(func(c): return is_instance_valid(c)); all.sort_custom(func(a, b): return a.position.distance_squared_to(position) < b.position.distance_squared_to(position))      # 1.23.0: a knife cuts the three nearest to you, not a whole crowd
		for c in all:
			if atk_hit.size() >= most: break
			if not is_instance_valid(c) or c.state == Creature.S_DEAD or atk_hit.has(c): continue
			var to: Vector2 = c.position + Vector2(0, -c.radius * 0.6) - origin
			if (to.length() > float(atk[3]) + c.radius or (not atk_full and to.length() > 12.0 and abs(atk_dir.angle_to(to)) > half + 0.2)) and not (c.away_t <= 0.0 and blade_meets(c, atk_dir, float(atk[3]), half)): continue
			atk_hit.append(c); _strike(c, atk_coef, to.normalized() if to.length() > 1.0 else atk_dir, combo == 0 or atk_full or atk_dash or charged)      # (1.11.0: an attack out of a dash is a heavy one, as the game has always said)
			if twin and is_instance_valid(c) and c.state != Creature.S_DEAD: _strike(c, atk_coef * 0.8, to.normalized().rotated(0.5) if to.length() > 1.0 else atk_dir, false)      # Twin Fangs
		if not atk_props_done:
			atk_props_done = true
			if tool != "" and digging: world.dig.strike(self, atk_dir)
			else: world.hit_props(origin, atk_dir, float(atk[3]) * 0.8, half, tool != "")
	elif atk_t > swing + rec and not arms.chain.is_empty(): _chain()
	elif atk_t > swing + rec * 0.45 and (buffered > 0.0 or (held_on and press_age >= TAP)) and not arms.shoots() and arms.chain.is_empty() and tool == "":
		_next_attack()
	elif atk_t > swing + rec:
		state = MOVE; face = Vector2.ZERO; charged = false
		if buffered > 0.0: _next_attack()
func arms_move() -> float:
	## How fast you can walk while attacking: hardly at all with a blade in the air, a good deal better with something that shoots.
	if arms.stride_t > 0.0: return arms.stride
	if tool != "" and digging: return 0.62
	if not arms.shoots() or tool != "": return float(wdef().get("stride", 0.25)) if tool == "" else 0.25
	if wdef().has("stride"): return float(wdef().stride)
	return float({"crossbow": 0.45, "bow": 1.0 if G.has_perk("fleetfoot") else 0.6, "axes": 0.65, "cannon": 0.45, "staff": 0.55, "wand": 0.75}[String(G.state.player.weapon)])
func _chain() -> void:
	## 1.12.0: the next cut of a charged attack that is several, each its own way round: the figure turns with it.
	if arms.chain.is_empty(): return
	var c: Dictionary = arms.chain.pop_front(); state = ATTACK; charged = true; thrust = false; slam = false; twin = false; atk_full = false; atk_dash = false; atk_hit = []; atk_props_done = false; atk_dir = c.dir if c.dir != Vector2.ZERO else aim; face = atk_dir      # (no way given: wherever you point by then)
	atk = [float(c.coef), float(c.swing), float(c.rec), float(c.reach), float(c.push), float(c.arc)]; atk_coef = float(c.coef); atk_wind = float(c.get("wind", 0.02)); atk_t = -atk_wind
	var half := deg_to_rad(minf(150.0, float(c.arc))) * 0.5 * float(c.from); swing_from = half; swing_to = -half; combo = 1; combo_reset = 0.7
	smear_reach = float(c.reach); smear_heavy = true; smear_t = 9.0; chain_ramp = String(c.get("ramp", "")); chain_both = bool(c.get("both", false)); _show_swing()
var chain_ramp := ""; var chain_both := false

var atk_dash := false              # the swing under way came out of a dash

# ------------------------------------------------------------------ 1.11.0: charged attacks
var flit_again := []; var flit_t := 0.0
func _charge_tick(dt: float, hold: bool, special: bool, sp_kind: String) -> float:
	## The attack button is still down: the weapon is drawn back, and flashes once it is ready. Let go then for the heavy attack;
	## let go sooner and it is a plain swing. How far you are slowed is what this gives back.
	var ch: Dictionary = wdef().charge; var was := charge_t; charge_t = minf(1.0, charge_t + dt * haste() * (1.0 + G.wm("eager") / 100.0) / float(ch.time))
	if was < 1.0 and charge_t >= 1.0:
		Sfx.play("glint", 0.8); FxSheet.play(world.fx_root, "gleam", weapon_tip(), "magic_gold", {"world": world, "fps": 38.0})
	var press: bool = Input.is_action_just_pressed("special")
	if press and arms.on_tap(sp_kind) and sp_ready(sp_kind): state = MOVE; charge_by = ""; arms.special(sp_kind); return float(ch.slow)
	if press and sp_kind == "motes" and sp_ready("motes"): charge_by = ""; charge_t = 0.0; arms.mote_t = 0.0; return float(ch.slow)
	if press and sp_kind == "whirl" and sp_ready("whirl"): charge_by = ""; charge_t = 0.0; return float(ch.slow)      # the other button's move instead
	if not hold:
		state = MOVE; charge_by = ""
		if charge_t >= 1.0: _heavy()
		else: _begin_attack(); if state == ATTACK and atk_t < 0.0: atk_t = maxf(atk_t, -0.02)      # let go too soon for the heavy one: a plain blow, at once, the arm already back
	return float(ch.slow)
func weapon_tip() -> Vector2:
	if arms.shoots(): return arms.tip() if G.state.player.weapon in ["staff", "wand"] else arms.muzzle(16.0)
	return position + hand.position + Vector2.from_angle(aim.angle() if thrust_pose() else -PI / 2.0) * 16.0
func edge_over(ang: float, turning: float, row: int, side: float, out: float) -> bool:
	## 1.13.0: whether the weapon in hand must be turned over for its edge to be on the right side. turning: which way it is being swung (1 clockwise,
	## -1 the other way, 0 not at all): the edge leads. Held still, it faces down (edge_down).
	var e := Arsenal.edge(G.zw_hand(), G.state.player.weapon)
	if tool != "": e = -1
	if e == 0: return false
	if turning != 0.0: edge_was = signf(turning); edge_at = anim_t
	elif anim_t - edge_at < 0.22 and state == MOVE: turning = edge_was      # (between two blows it stays as it was: it does not turn over in the hand and back)
	return (signf(turning) if turning != 0.0 else edge_down(ang, out)) != float(e)
var edge_was := 1.0; var edge_at := -9.0
func edge_down(ang: float, out: float) -> float:
	## 2.0.0: which side of a thing held still at this angle its edge is on: 1 its clockwise side, -1 the other. The lower one, always, whichever way you face and however it is held ("this axe is facing the
	## wrong direction when held and looking forward", and "axe blade should be facing downwards here"). So a curved blade has its point up, and what lies back over a shoulder has its edge away from your
	## neck. A staff stands upright: its crook, or the lantern on it, is on the side you face; from the front and from behind it hangs clear of your head.
	if tool == "" and G.state.player.weapon == "staff" and absf(cos(ang)) < 0.5:
		if side_v in [1, 2]: return -1.0 if out * sin(ang) >= 0.0 else 1.0
		return (-1.0 if sin(ang) > 0.0 else 1.0) * (-1.0 if lefty else 1.0)
	return 1.0 if cos(ang) >= 0.0 else -1.0
func thrust_pose() -> bool: return G.state.player.weapon != "greatsword"
func darting() -> bool: return state == CAST and cast_kind in ArmsMore.DARTS
func _heavy() -> void:
	## The charged attack of the weapon in hand.
	var ch: Dictionary = wdef().charge; var wname: String = G.state.player.weapon
	if mana >= ch_need(): mana -= ch_need()
	else: ch = DB.WEAPONS[wname].charge; world.number(position, "Low mana", Color("8ab4ff"))      # 1.13.1: a zone weapon's own takes mana. Without it the blow is the one any weapon of its kind can make
	ch_now = ch; var k: float = float(G.settings.swing) / haste()
	if arms.lent(): return
	quake = false; buffered = 0.0; twin = false; atk_dash = false; atk_full = false; atk_hit = []; atk_dir = aim; combo = 1; held_on = false; row_as = 0
	face = Vector2.ZERO; arms.chain.clear(); arms.snip = false; arms.axe_chop = false; arms.fire_seeds = false; chain_ramp = ""; chain_both = false
	if arms.heavy(String(ch.id)): return                               # 1.12.0: this weapon's own
	match wname:
		"crossbow":
			charged = false; thrust = false; slam = false; _bolt(aim, float(ch.coef), false, true); arms.kick_t = 1.0; arms.kick_big = 1.3; ammo -= 1; knock = -aim * 130.0; world.kick(-aim, 3.0); world.shake = 2.5
			Sfx.play("shoot", 1.0); Sfx.play("swing_heavy", 0.5); FxSheet.play(world.fx_root, "burst", position + aim * 18.0 + Vector2(0, -10), "magic_gold", {"world": world})
			if ammo <= 0: reload = arms.reload_time(); reload_all = reload
			state = ATTACK; atk = [1.0, 0.06, 0.26 * k, 0, 0, 0]; atk_t = 0.0; atk_wind = 0.0; atk_props_done = true; swing_from = 0.0; swing_to = 0.0
		"dagger":
			charged = false; thrust = false; slam = false; state = CAST; cast_kind = "flit"; cast_len = 0.15; cast_t = cast_len; cast_dir = aim; cast_from = position; cast_dmg = float(ch.coef); cast_hit = []; iframes = maxf(iframes, 0.28); knock = Vector2.ZERO; ghost_t = 0.0
			SkillFx.cast(world, "rush", position, {"to": position, "owner_p": self}); Sfx.play("dash", 0.7); Sfx.play("swing3", 0.7)
		"greatsword":
			charged = true; thrust = false; slam = true; state = ATTACK; atk = [float(ch.coef), 0.17 * k, 0.40 * k, 0.0, 150.0, 0.0]; atk_coef = float(ch.coef); atk_wind = 0.12 * k; atk_t = -atk_wind; atk_props_done = true
			var s := 1.0 if aim.x >= 0.0 else -1.0; swing_from = -1.9 * s; swing_to = 0.45 * s; smear_reach = 50.0; smear_heavy = true; smear_t = 9.0
			if _row_of(aim) != 0: swing_from = 2.5 if aim.y > 0.0 else 1.7; swing_to = -0.35      # (facing us or away: out wide on its own hand's side and down onto the spot)
			combo_reset = 0.7; knock = -atk_dir * 26.0; _show_swing()
		_:
			charged = true; thrust = true; slam = false; state = ATTACK; atk = [float(ch.coef), 0.13 * k, 0.30 * k, 58.0, 330.0, 34.0]; atk_coef = float(ch.coef); atk_wind = 0.05 * k; atk_t = -atk_wind; atk_props_done = false
			swing_from = 0.0; swing_to = 0.0; smear_reach = 58.0; smear_heavy = true; smear_t = 9.0; combo_reset = 0.6; _show_swing()
func _slam_land() -> void:
	## The greatsword comes down: everything round the spot is struck and stunned, and the ground shows it.
	var at := position + atk_dir * 32.0; var r := 40.0; var gr := FxDraw.ground_ramp(world, at)
	if arms.slammed(at): return
	FxSheet.play(world.floor_fx, "wave_%d" % FxSheet.nearest(FxSheet.WAVES, r), at, gr, {"world": world}); FxSheet.play(world.floor_fx, "dust_big", at + Vector2(0, 3), gr); FxSheet.play(world.fx_root, "rubble", at, gr, {"world": world})
	Sfx.play("thud", 1.0); Sfx.play("boom", 0.45); world.shake = maxf(world.shake, 5.0); world.kick(Vector2.DOWN, 3.0)
	for c in world.creatures.duplicate():
		if not HurtShape.hittable(c) or not HurtShape.reached(c, at, r): continue
		var to: Vector2 = c.position - at; _strike(c, atk_coef, to.normalized() if to.length() > 4.0 else atk_dir, true)
		if is_instance_valid(c) and c.state != Creature.S_DEAD: c.stun(0.9)
	world.hit_props(at, atk_dir, r * 0.7, PI)
func _flit_back() -> void:
	flit_t = 0.0; charged = true
	for c in flit_again:
		if is_instance_valid(c) and c.state != Creature.S_DEAD and c.position.distance_to(position) < 150.0: _strike(c, float(DB.WEAPONS.dagger.charge.coef), (c.position - position).normalized().rotated(0.7), true)
	charged = false; flit_again = []

const HIT_COL := {"mend": "8fd06a", "poison": "7ac84a", "mark": "e0b04a", "chill": "8ad0f0", "blind": "f0e07a", "haste": "d8f4ff", "burn": "ff8a3a", "leech": "e05a6a", "root": "b8dcff"}
var last_foe = null; var last_foe_t := 9.0      # 1.13.0: whom you struck last, and how long ago: what a Spirit Wolf goes for first
func _strike(c, coef: float, dir: Vector2, heavy: bool) -> void:
	last_foe = c; last_foe_t = 0.0
	var dmg := G.weapon_damage() * coef * randf_range(0.92, 1.08)
	if G.has_perk("backstab") and (c.weak or c.state == Creature.S_STUN): dmg *= 1.4
	var crit: bool = randf() * 100.0 < crit_chance() or c.blind > 0.0 or kn.sure(c, dir) or arms.sure or (charged and arms.snip)
	var sty := wdef(); var part: float = arms.part if arms.in_hit or arms.part < 1.0 else float(sty.get("perhit", 1.0))      # 1.12.0: how much of a whole blow's extras this one carries
	var low_hp: bool = c.hp < c.max_hp / 3.0
	if low_hp: dmg *= (1.0 + G.wm("reaper") / 100.0) * (1.0 + float(sty.get("finish", 0.0)))      # Merciless, and the Woodcutter Greataxe
	elif c.hp >= c.max_hp - 0.5: dmg *= 1.0 + G.wm("opener") / 100.0
	if c.is_boss or int(c.sp.tier) >= 3: dmg *= 1.0 + G.wm("slaying") / 100.0
	if charged:
		dmg *= 1.0 + G.wm("brutal") / 100.0
		match String(ch_now.get("id", "")):
			"harvest": dmg *= 1.0 + 0.2 * mini(5, arms.harvest); arms.harvest += 1
			"leech", "venom", "sting": arms.more.struck(String(ch_now.id), c)
			"clover":
				if arms.healed < 4: arms.healed += 1; hp = minf(G.max_hp(), hp + G.max_hp() * 0.015)
	dmg *= kn.mult(c, heavy, dir); var round_: bool = kn.answer
	if empower > 0.0: dmg *= 1.5; crit = true; empower = 0.0
	if ambush_t > 0.0: dmg *= 1.0 + ambush_more; crit = true; ambush_t = 0.0
	if blade_t > 0.0 and G.skill_rank("spellblade") > 0: dmg *= 1.0 + G.skill_v("spellblade") / 100.0; blade_t = 0.0; world.fx("ring", 5, c.mid(), 0, Color("bfa8ff"), 22.0, 1.0)
	if G.skill_rank("ambush") > 0 and c.hp >= c.max_hp - 0.5: dmg *= 1.0 + G.skill_v("ambush") / 100.0
	if summons > 0: dmg *= 1.0 + G.skill_v("kin") / 100.0
	if fury > 0.0: dmg *= 1.3
	if rage_t > 0.0: dmg *= rage_mult
	if heavy: dmg *= 1.0 + G.skill_v("finish") / 100.0
	if hp < G.max_hp() * 0.5: dmg *= 1.0 + G.skill_v("frenzy") / 100.0      # 1.1.1: Frenzy
	if crit: dmg *= 1.6 * (1.0 + G.wm("cruel") / 100.0)
	var w: String = G.state.player.weapon
	var kb := float(sty.get("knock", 110.0)) * (1.0 + G.wm("shove") / 100.0)
	if arms.shove > 0.0: kb = maxf(kb, arms.shove)
	if heavy: kb = maxf(kb * (2.4 if charged and w == "crossbow" else 1.6), HEAVY_KNOCK)      # 1.11.0: any heavy attack is one, whatever the weapon: a dagger's used to be too light to break a shield
	var at: Vector2 = where_struck(c) if is_instance_valid(c) else position + dir * 20.0; var heart: Vector2 = c.mid() if is_instance_valid(c) else at
	Creature.blow_part = 1.0 if heavy else part; c.take_hit(dmg, dir * kn.knock(kb), crit); Creature.blow_part = 1.0
	if crit: arms.crit_landed()
	if float(sty.get("stun", 0.0)) > 0.0 and combo == 0 and not charged and not arms.shoots() and is_instance_valid(c): c.stun(float(sty.stun))      # the Pumpkin Maul's second blow
	if float(sty.get("splash", 0.0)) > 0.0 and not charged and arms.shoots():      # the Cider Crossbow's bolts
		var sp_at: Vector2 = c.position if is_instance_valid(c) else position + dir * 30.0; FxSheet.play(world.floor_fx, "splat", sp_at, "leaf_gold", {"flip": dir.x < 0.0}); world.spray(sp_at + Vector2(0, -6), Vector2.UP, 6, FxDraw.c("leaf_gold", 3), 80.0, 2.0)
		for o2 in kn.foes(sp_at, float(sty.splash)): if o2 != c: o2.take_hit(dmg * 0.4, Vector2.ZERO, false)
	if round_: kn.blast(position, 48.0, 1.0, 120.0, "", 0.0, c)
	if quake and is_instance_valid(c): c.stun(1.0)
	if G.skill_rank("venom") > 0 and is_instance_valid(c): c.afflict("poison", G.weapon_damage() * G.skill_v("venom") / 100.0)
	for mk in G.wmod:                                                  # 1.12.0: the weapon's own modifiers (1.1.0: its zone's trick)
		if not is_instance_valid(c) or c.state == Creature.S_DEAD or not HIT_COL.has(mk) or randf() * 100.0 >= float(G.wmod[mk]) * part: continue
		world.puff(at, 5, Color(String(HIT_COL[mk])), 12.0, 0.3)
		match String(mk):
			"mend": hp = min(G.max_hp(), hp + G.max_hp() * 0.02)
			"poison": c.afflict("poison", G.weapon_damage() * 0.22)
			"mark": c.afflict("mark", 4.0, 0.2)
			"chill": c.afflict("chill", 2.5)
			"blind": c.afflict("blind", 0.9)
			"haste": zw_haste = 3.0
			"burn": c.afflict("burn", G.weapon_damage() * 0.16)
			"leech": hp = min(G.max_hp(), hp + G.max_hp() * 0.015)
			"root": c.afflict("root", 1.4)
	var killed: bool = not is_instance_valid(c) or c.state == Creature.S_DEAD
	kn.hit(c, dir, heavy, crit, killed, c.position + Vector2(0, -c.radius) if is_instance_valid(c) else at)
	var weight := {"greatsword": 1.35, "dagger": 0.7, "bow": 0.75, "axes": 0.75, "cannon": 0.4, "staff": 0.7, "wand": 0.4}.get(w, 1.0) as float
	if charged: weight = maxf(weight, 1.0)
	var slight: float = arms.brisk * (float(ArmsMore.BRISK.get(String(ch_now.get("id", "")), 1.0)) if charged or atk_full else 1.0); weight *= slight; var few := slight < 0.4      # (one of many small hits: it must not hide the rest)
	var big: bool = (crit or heavy) and not few
	var telling: bool = is_instance_valid(c) and c.state == Creature.S_WINDUP      # 1.13.1: it is about to strike: what you do to it must not hide that
	var see := 0.5 if telling else 0.9; var on := at      # small, short, and where it was struck (1.23.0: on the body, not at its feet)
	if killed: at = heart; FxSheet.play(world.fx_root, "burst", at, "foam", {"world": world, "fps": 40.0}); world.slashmark(at, dir, 26.0 * weight, Color("fff6d0") if crit else Color.WHITE)
	elif not few or crit:
		FxSheet.play(world.fx_root, "hit_s" if big and not telling else "nick", on, "magic_gold" if crit else "foam", {"dir": dir if dir != Vector2.ZERO else Vector2.RIGHT, "world": world, "fps": 46.0, "thin": see})
		if crit: FxSheet.play(world.fx_root, "star_s", on, "magic_gold", {"world": world, "fps": 50.0, "thin": see})
	world.spray(at, dir, ((7 if big else 4) if not few else 2) + (6 if killed else 0), Creature.ELEM_COL[c.sp.element].lightened(0.4) if is_instance_valid(c) else Color.WHITE, (140.0 if big else 95.0) * maxf(0.6, weight))
	# the freeze that sells the blow: three frames for a light cut, six for a finisher, more for a kill
	world.hitstop(((0.09 if heavy else 0.05) + (0.02 if crit else 0.0) + (0.03 if killed else 0.0)) * weight, ((2.2 if big else 0.7) + (0.8 if killed else 0.0)) * minf(1.0, weight))
	world.kick(dir, (3.5 if big else 1.5) * weight)
	landed = 1.0; knock *= 0.35 if not thrust or not charged else 0.85      # (a lunge carries through)
	Sfx.play("crit" if crit else "hit", 0.8)
	if big: Sfx.play("thud", 0.7)
	if G.bonus.steal > 0.0: hp = min(G.max_hp(), hp + minf(dmg * minf(G.bonus.steal, DB.STEAL_CAP) / 100.0, G.max_hp() * DB.STEAL_HIT))      # 0.67.0: capped twice over
	mana = min(G.max_mana(), mana + G.MANA_HIT * part)

func _bolt(dir: Vector2, coef: float, pierce: bool, big := false) -> void:
	var p := Projectile.new(); p.world = world; p.friendly = true; p.vel = dir * (520.0 if big else 380.0); p.big = big; p.dmg = coef; p.pierce = pierce; p.position = position + Vector2(0, -9) + dir * 10.0; p.tex = "actors/w_bolt"; p.skips = 1 if kn.bolt_on() else 0; p.first = position + Vector2(0, -10)
	world.ents.add_child(p); Net.show("bolt", p.position, [p.vel, pierce, big])

func bolt_hit(c, coef: float, dir: Vector2, big := false) -> void: charged = big; _strike(c, coef * (1.25 if G.has_perk("barbed") else 1.0), dir, big); charged = false

func _try_dash(inp: Vector2) -> void:
	if dash_charges <= 0 or state == DASH or dead: return
	arms.stride_t = 0.0; arms.more.hops = 0; cast_kind = ""; cast_hop = 0.0
	if dash_charges == dash_max: dash_cd = 0.95
	dash_charges -= 1
	dash_dir = inp.normalized() if inp.length() > 0.2 else aim
	dash_from = position; state = DASH; dash_t = DASH_TIME; iframes = max(iframes, IFRAME); ghost_t = 0.0; knock = Vector2.ZERO; kn.dash()
	Sfx.play("dash", 0.6); arms.call_home(); face = Vector2.ZERO; arms.chain.clear()
	if kn.has("Kickback") > 0 and G.state.player.weapon == "cannon": reload = 0.0; ammo = arms.full_ammo()

func _ghost() -> void:
	Net.show("ghost", position, [])
	var g := Sprite2D.new(); g.set_meta("net_ghost", true); g.texture = body.texture; g.hframes = 17; g.vframes = Looks.ROWS; g.frame = body.frame; g.offset = body.offset; g.flip_h = body.flip_h; g.material = body.material; g.set_meta("net_mirror", true)
	for nm in worn_spr:                                                # 1.1.2: the afterimage wears what you wear: hair, beard, hat or helm, boots (it was the bare body)
		var src: Sprite2D = worn_spr[nm]
		if not src.visible or src.texture == null: continue
		var o := Sprite2D.new(); o.texture = src.texture; o.hframes = 17; o.vframes = Looks.ROWS; o.frame = body.frame; o.offset = src.offset; o.flip_h = body.flip_h; o.position = src.position; o.use_parent_material = src.use_parent_material; o.material = src.material; g.add_child(o)
	g.position = position; g.modulate = Color(0.5, 0.95, 1.0, 0.55); world.ents.add_child(g)
	var tw := g.create_tween(); tw.tween_property(g, "modulate:a", 0.0, 0.22); tw.tween_callback(g.queue_free)

# ------------------------------------------------------------------ defence
func afflict(status: Dictionary, from: Vector2) -> void:
	## 0.57.0: what an enemy's ability does to you beyond the wound: a net holds you, a harpoon drags you to it, a hex or frost slows you.
	if status.has("net"): snare_t = float(status.net)
	if status.has("slow"): chill_t = maxf(chill_t, float(status.slow))
	if status.has("pull"): knock = (from - position).normalized() * minf(700.0, 5.5 * from.distance_to(position)); world.fx("ring", 5, position + Vector2(0, -9), 0, Color("ffe08a"), 20.0, 1.1)

func take_hit(dmg: float, from: Vector2, source = null, status: Dictionary = {}) -> bool:
	var was_src := Sfx.src; Sfx.src = Vector2.INF; Net.air_on(Net.HERO); var out := _take_hit(dmg, from, source, status); Net.air_off(); Sfx.src = was_src; return out
func _take_hit(dmg: float, from: Vector2, source = null, status: Dictionary = {}) -> bool:
	## Returns true if the hit was avoided, blocked or parried.
	if dead or iframes > 0.0: return true
	run_k = 0.0; run_wait = 0.4                                        # a blow breaks your stride
	var to := from - position
	var facing_it: bool = to.length() < 1.0 or abs(aim.angle_to(to)) < 1.45
	if (state == GUARD and facing_it and guard_t <= float(G.settings.parry)) or (state == STANCE and stance_t <= float(G.settings.parry) + 0.14):
		parries += 1; _parry(source); return true
	if is_instance_valid(arms.more.cover) and not arms.more.cover.done: arms.more.cover.took_it(); arms.more.cover = null; iframes = 0.45; return true      # the bubble took it
	if state == GUARD and facing_it:
		var cost: float = max(3.0, dmg * 0.4) * (0.5 if G.has_perk("bulwark") else 1.0)
		if mana >= cost:
			kn.blocked(); blocks += 1; mana -= cost; knock = -to.normalized() * 70.0; Sfx.play("block", 0.8); world.shake = 1.5; empower = max(empower, 0.5)
			world.puff(position + to.normalized() * 8.0 + Vector2(0, -8), 4, Color("d8f4ff")); return true
		mana = 0.0; dmg *= 0.6; state = MOVE; world.fx("ring", 5, position + Vector2(0, -9), 0, Color("ff8a7a"), 18.0, 1.6); world.fx("sparkle", 8, position + Vector2(0, -9), 0, Color("ff8a7a"), 16.0)
	if G.bonus.luck > 0.0 and randf() * 100.0 < G.bonus.luck:             # 2.1.4: luck worn on you: now and then a blow does nothing
		iframes = 0.5; world.number(position, "Lucky!", Color("ffe08a")); Sfx.play("block", 0.5); world.fx("sparkle", 6, position + Vector2(0, -9), 0, Color("ffe08a"), 14.0); return true
	dmg *= (1.0 - G.bonus.def / 100.0) * (1.0 - G.skill_v("poise") / 100.0) * (1.0 - G.skill_v("laststand") / 100.0 if hp < G.max_hp() / 3.0 else 1.0) * (1.0 - hold_v / 100.0 if hold_t > 0.0 else 1.0)
	dmg = kn.guard(dmg, source)
	if dmg <= 0.0: iframes = 0.65; return true
	if thorn_t > 0.0 and source != null and is_instance_valid(source) and source is Creature and source.state != Creature.S_DEAD:      # Thorn Guard: what hits you is hit back
		source.take_hit(thorn_dmg, (source.position - position).normalized() * 170.0, false); thorn_flash = 0.2; Sfx.play("hit", 0.6, 0.3)
	if ward_hp > 0.0:                                                  # the Ward takes it first
		var soak: float = min(ward_hp, dmg); ward_hp -= soak; dmg -= soak; ward_flash = 0.25; Sfx.play("block", 0.6); world.shake = max(world.shake, 1.5)
		if ward_hp <= 0.0: ward_t = 0.0; SkillFx.cast(world, "wardbreak", position)
		if dmg <= 0.5: iframes = 0.25; return true
	if source != null and is_instance_valid(source) and source is Creature and not source.spar:
		match String(source.sp.element):
			"fire": burn_t = 3.0; burn_dmg = dmg * 0.10
			"nature": burn_t = 4.0; burn_dmg = dmg * 0.06
			"frost": chill_t = 2.0
			"storm": mana = max(0.0, mana - 8.0)
	hits_taken += 1; world.hurt_when[get_instance_id()] = World.clock_s(); hp -= dmg; iframes = 0.65; hurt_t = 0.25; unhurt = 0.0; knock = -to.normalized() * (0.0 if hold_t > 0.0 else 150.0)
	world.hitstop(0.07, 3.5); world.kick(-to, 4.0); world.spray(position + Vector2(0, -9), -to.normalized(), 8, Color("ff6a5a"), 90.0)
	if state in [STANCE, ATTACK] or (state == CHARGE and wdef().special != "whirl"): state = MOVE      # a tether already thrown still lands: being hit hurts, but it does not undo the catch
	Sfx.play("hurt", 0.8); world.hitstop(0.06, 4.0); world.number(position, str(int(round(dmg))), Color("ff6a5a"))
	if not status.is_empty(): afflict(status, from)
	kn.hurt(source, from)
	if hp <= 0.0: _die()
	return false

func _parry(source) -> void:
	kn.blocked(); Net.air_on(Net.HERO); arms.more.answer(source); Net.air_off(); Sfx.play("parry", 0.9); world.hitstop(0.11, 3.0); FxSheet.play(world.fx_root, "crit", position + Vector2(0, -12), "foam", {"world": world}); world.fx("ring", 5, position + Vector2(0, -9), 0, Color("fff6d0"), 20.0, 1.4)
	mana = min(G.max_mana(), mana + 12.0); empower = 1.2; iframes = 0.35; sp_cds["parry"] = 0.0      # a parry that lands is ready again at once
	if G.state.player.weapon == "dagger": fury = 8.0 if G.has_perk("frenzy") else 5.0; state = MOVE
	if G.has_perk("riposte") and source != null and is_instance_valid(source) and source.has_method("take_hit"): source.take_hit(G.weapon_damage() * 3.0, (source.position - position).normalized() * 120.0, true)
	if source != null and is_instance_valid(source) and source.has_method("stun"): source.stun(1.5)

func _die() -> void:
	dead = true; state = DEAD; hp = 0.0; respawn_t = 2.6
	var lost := Coin.down(G.purse() * DB.PURSE_LOSS); G.state.player["purse"] = G.purse() - lost      # 0.75.0: what you carry is at risk; what is in the shop is not
	G.toast.emit("Knocked out. You dropped %s gold." % Coin.s(lost) if lost > 0 else "Knocked out.", "heart")
	world.puff(position, 14, Color("ff6a5a"), 24.0, 0.6)

func _respawn() -> void:
	world.enter_shop(false, world.town.till() + world.town.till_dir() * 12.0)        # you come round on the shop floor, in front of your own counter
	hp = G.max_hp(); mana = G.max_mana(); dead = false; state = MOVE; iframes = 2.0; vel = Vector2.ZERO; knock = Vector2.ZERO
	for c in world.creatures:
		if is_instance_valid(c): c.calm()

func _potion() -> void:
	if potion_cd > 0.0 or hp >= G.max_hp() or G.carried("potion") <= 0: return
	G.bag_add("potion", -1); hp = min(G.max_hp(), hp + G.max_hp() * kn.potion() * (0.7 if G.has_relic("swamp") else 0.45) * (1.0 + G.skill_v("tonic") / 100.0)); potion_cd = 1.5
	Sfx.play("heal"); world.puff(position + Vector2(0, -10), 8, Color("8af0a0"), 16.0, 0.5)

func _swap() -> void:
	var was := G.zw_hand() + String(G.state.player.weapon) + str(G.wgrade())
	G.swap_weapon()
	if was != G.zw_hand() + String(G.state.player.weapon) + str(G.wgrade()): refresh_weapon(); Sfx.play("ui_open", 0.6)

# ------------------------------------------------------------------ looks
var trail: BladeTrail
func swing_ramp() -> String:
	## The color a swing leaves behind it: gold when the blow is empowered, else that of the zone the weapon comes from, else plain steel.
	if tool != "": return "silver"
	if chain_ramp != "" and charged: return chain_ramp
	if empower > 0.0: return "magic_gold"
	return FxDraw.near_ramp(DB.ZONE_COL[String(G.weapon_now().zone)]) if G.zw_hand() != "" else "silver"

func _draw() -> void:
	## The blade's trail: a crescent that grows with the cut and is torn away a few frames after it (BladeTrail).
	if trail == null: trail = BladeTrail.new(); add_child(trail); move_child(trail, 1)
	trail.visible = false
	if state != ATTACK and smear_t > 0.16: return
	if arms.shoots() or (state == ATTACK and atk_t < 0.0) or cast_kind != "": return
	var k := clampf(atk_t / max(0.01, float(atk[1])), 0.0, 1.0) if state == ATTACK else 1.0
	var age := 0.0 if (state == ATTACK and atk_t <= float(atk[1])) else clampf(smear_t / 0.15, 0.0, 1.0)
	if age >= 1.0: return
	var e := 1.0 - pow(1.0 - k, 3.0); var a1: float = atk_dir.angle() + lerpf(swing_from, swing_to, e); var a0: float = atk_dir.angle() + lerpf(swing_from, swing_to, maxf(0.0, e - (0.95 if smear_heavy else 0.8)))
	if atk_full: a0 = a1 - minf(TAU * 0.96, e * TAU * 1.5)
	if absf(a1 - a0) < 0.05: return
	trail.sweep(Vector2(0, -13), a0, a1, smear_reach * 0.98, smear_reach * (0.40 if smear_heavy else 0.34), age, swing_ramp())

func _wind_to(sgn: float) -> float:
	## Where the arm is drawn back to before a blow, from the aim. 1.5.1: side on, a downward cut is drawn back up over the shoulder,
	## hand up and behind the head (the arm cannot reach over a head this big, and raised straight up the fist sat on the face);
	## any other blow goes a little past where it starts.
	var side := 1.0 if aim.x >= 0.0 else -1.0
	if not atk_full and _row_of(aim) == 0 and sgn * side > 0.0 and G.state.player.weapon in ["sword", "greatsword"]: return -side * 2.3
	return swing_from - sgn * 0.6

func _stand(ps: Dictionary, row: int, side: float, base: Vector2, s_main: Vector2, s_off: Vector2, sheathed: bool) -> void:
	## Puts a pose on the hero (HoldPose.of): the hands, what is in them, and the arms to match.
	var hm: Vector2 = ps.main; var ho: Vector2 = ps.off; var wd := Vector2.from_angle(float(ps.w)); var fl: bool = ps.flip
	var at: Vector2 = ((ps.loose_at if ps.has("loose_at") else (hm if String(ps.by) == "main" else ho)) - wd * float(ps.slide) * float(ps.long)).round(); var at2: Vector2 = (ps.loose2_at if ps.has("loose2_at") else ho).round(); long = float(ps.long); pose_row = int(ps.row) if String(ps.by) == "off" else Looks.row_of(long, int(ps.how)); pose_row2 = Looks.row_of(float(ps.long2), int(ps.how2))
	hm = hm.round(); ho = ho.round()
	if fl:                                                             # turned over whole, to the pixel: a fist is three pixels round its middle, a weapon's picture is drawn from its grip's corner
		at.x = -at.x; at2.x = -at2.x; hm.x = -1.0 - hm.x; ho.x = -1.0 - ho.x; ps.w = PI - float(ps.w); ps.w2 = PI - float(ps.w2); ps.tome_at = Vector2(-1.0 - (ps.tome_at as Vector2).x, (ps.tome_at as Vector2).y)
	var om := signf(s_main.x - base.x) if row != 0 else side; var oo := signf(s_off.x - base.x) if row != 0 else side; var tf := -1.0 if fl else 1.0
	var f1 := (hm if String(ps.by) == "main" else ho) + Vector2(0.5, 0.5) - at; var f2 := ho + Vector2(0.5, 0.5) - at2      # the middle of the fist on each, from its grip
	hand.position = at; hand2.position = at2; Looks.aim_held(hand, weapon, float(ps.w), int(ps.how) != 2 and edge_over(float(ps.w), float(ps.get("turn", 0.0)) * tf, row, side, om), pose_row, Vector2.INF if ps.has("loose_at") else f1); Looks.aim_held(hand2, weapon2, float(ps.w2), int(ps.how2) != 2 and edge_over(float(ps.w2), float(ps.get("turn2", 0.0)) * tf, row, side, oo), pose_row2, Vector2.INF if ps.has("loose2_at") else f2)
	lz[0] = (2 if int(ps.how) == 2 and side_v == 1 else 1) if ps.front else -1; lz[1] = (2 if int(ps.how2) == 2 and side_v == 1 else 1) if ps.front2 else -1; hand.visible = bool(ps.shown) and not dead; hand2.visible = bool(ps.shown2) and String(ps.by2) != "" and not dead
	shield.visible = int(ps.tome) >= 0 and not dead
	if int(ps.tome) >= 0:
		var zn := String(G.weapon_now().get("zone", "")) if G.zw_hand() != "" else ""; shield_fr = 100 + int(HoldPose.TOME_ROW.get(zn, clampi(int(G.weapon_now().grade), 1, 6) - 1)) * 6 + int(ps.tome); shield.position = (ps.tome_at as Vector2).round(); lz[2] = 1 if ps.tome_front else -2; _shield_side(shield, false, shield_fr); shield.flip_h = fl
	elif int(ps.get("quiver", -1)) >= 0:
		shield_fr = 200 + (clampi(int(G.weapon_now().grade), 1, 6) - 1) * 3 + int(ps.quiver); shield.visible = not dead; var qa: Vector2 = ps.quiver_at; shield.position = (Vector2(-1.0 - qa.x, qa.y) if fl else qa).round(); lz[2] = 1 if row == 2 else -2; _shield_side(shield, false, shield_fr); shield.flip_h = fl
	elif shield.flip_h: shield.flip_h = false
	var hinge := -side if row == 0 else 0.0; var out_m := signf(s_main.x - base.x) if row != 0 else -side; var out_o := signf(s_off.x - base.x) if row != 0 else -side; var hang: bool = bool(ps.hung) and state == MOVE
	if side_v > 2: out_m *= 0.5; out_o *= 0.5
	var in_main: bool = bool(ps.shown) and String(ps.by) == "main" and not ps.has("loose_at"); var in_off: bool = (bool(ps.shown) and String(ps.by) == "off" and not ps.has("loose_at")) or (bool(ps.shown2) and String(ps.by2) == "off" and not ps.has("loose2_at"))
	arm_data = [[s_main, hm, bool(ps.arm), lefty and row == 0, out_m, hang, hinge, state == MOVE, _under(s_main, hm), held_line(hand, weapon) if in_main else INF], [s_off, ho, bool(ps.arm2), row == 0 and not lefty and not bool(ps.arm2), out_o, hang, hinge, state == MOVE, _under(s_off, ho), held_line(hand2 if hand2.visible else hand, weapon2 if hand2.visible else weapon) if in_off else INF]]
	if bool(ps.get("free", false)): at_rest[0 if String(ps.by) == "off" else 1] = true      # 1.29.1: the hand with nothing in it hangs and swings with the figure
	_finish_pose(row)
func _under(s: Vector2, h: Vector2) -> int:
	## 2.0.1: how much of an arm lies under the beard and the hair: at your sides, all of it, seen from the front or from behind; else the upper arm. One that is raised, or doing something, is over them.
	return 0 if state != MOVE or side_v == 0 or h.y < s.y + 2.0 else (1 if side_v < 3 else 2)      # (side on, the near arm is nearer to us than the beard)
static func held_line(at_: Node2D, spr: Sprite2D) -> float:
	## Which way the handle in the fist runs, as it is seen.
	return Looks.held_way(spr.frame, spr.flip_v, spr.vframes).angle() if spr.hframes > 1 and spr.vframes != 10 else INF
func _finish_pose(row: int) -> void:
	arms_m.position = -body.position; arms_m.visible = not dead; arms_m.queue_redraw()
	worn_spr.armm.visible = at_rest[1 if lefty else 0]; worn_spr.armo.visible = at_rest[0 if lefty else 1]; arm_data = range(arm_data.size()).filter(func(i): return not at_rest[i]).map(func(i): return arm_data[i])
	arms_f.visible = not dead; arms_b.visible = not dead; gloves_f.visible = not dead; arms_f.queue_redraw(); arms_b.queue_redraw(); gloves_f.queue_redraw()
	stack(rig, body, [hand, hand2, shield, arms_b, arms_f, gloves_f], lz)
	_run_draw(row)
	body_shadow.frame = body.frame; body_shadow.flip_h = body.flip_h
	body.visible = not dead
	lantern.texture_scale = (1.4 if not world.zone.is_empty() else 1.3) * (1.0 + 0.012 * sin(anim_t * 5.0))      # the lantern breathes, barely (0.92.0: reaches 170 px, not 290: the light map's pool is fuller)
	if state == CHARGE and charge_t >= 1.0 and sp_flash() and int(anim_t * 20.0) % 2 == 0: weapon.modulate = Color(3, 3, 2)
	else: weapon.modulate = Color(1.6, 1.4, 0.9) if empower > 0.0 else (Color.WHITE.lerp(Color(1.7, 1.6, 1.25), charge_t) if state == CHARGE and sp_flash() else Color.WHITE)
	weapon2.modulate = weapon.modulate
	if glow == null: glow = ChargeGlow.new(); add_child(glow); move_child(glow, 1)
	glow.show_charge(charge_shown(), blade_mid(), charge_ramp(), get_physics_process_delta_time())
func charge_shown() -> float: return charge_t if state == CHARGE and sp_flash() and not dead and (charge_by != "hold" or press_age > TAP) else 0.0
func blade_mid() -> Vector2: return hand.position + Vector2.from_angle(hand.rotation) * long * (24.0 if G.state.player.weapon == "greatsword" else (16.0 if G.state.player.weapon in ["sword", "staff"] else 9.0))
func charge_ramp() -> String:
	if mana < ch_need(): return "silver"                                # no mana for its own: only the plain one is coming
	var sh: Dictionary = wdef().get("shot", {}); return String(sh.ramp) if sh.has("ramp") else ("foam" if G.zw_hand() == "" else swing_ramp())
func moving_shot() -> bool: return vel.length() > 14.0
func sp_flash() -> bool: return charge_by == "hold" or String(wdef().special) != "motes"

## 1.17.0: the figure faces the way it walks. It turned to the pointer at all times, so that you ran east looking south, or backward. It still turns to
## the pointer for everything you point at: an attack, a block, a charge; as long as anything is after you, and a little after a fight; and when you
## stand still, as soon as the pointer moves.
var going := Vector2.ZERO; var going_mp := Vector2.ZERO; var wary := 0.0; var wary_t := 0.0
func _heading(dt: float, inp: Vector2) -> Vector2:
	wary = maxf(0.0, wary - dt); wary_t -= dt; var mp := get_viewport().get_mouse_position()
	if wary_t <= 0.0:
		wary_t = 0.25
		for c in world.creatures: if is_instance_valid(c) and c.aggro and c.state != Creature.S_DEAD and c.position.distance_squared_to(position) < 28900.0: wary = 1.2; break
	if state != MOVE or hurt_t > 0.0 or wary > 0.0 or arms.fought < 1.6 or last_foe_t < 2.5 or auto_aim != Vector2.ZERO or absf(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X)) + absf(Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)) > 0.4: going = Vector2.ZERO
	elif inp.length() > 0.1: going = inp.normalized(); going_mp = mp
	elif mp.distance_to(going_mp) > 6.0: going = Vector2.ZERO
	return going if going != Vector2.ZERO else aim

func _held_up(was_at: Vector2, inp: Vector2, dt: float) -> void:
	## 1.29.0: a wall in the way: you have no speed that way, whatever key is down.
	var went := position - was_at
	for ax in 2: if absf(went[ax]) < absf((vel[ax] + knock[ax]) * dt) * 0.4: vel[ax] = 0.0
	stuck_t = stuck_t + dt if inp.length() > 0.1 and state == MOVE and went.length() < speed() * dt * 0.15 else 0.0
var gait := 0.0; var gait_at := Vector2.ZERO                       # 1.28.0: how many pairs of steps have been taken, and where the last was: the feet go as far as the hero does, so they stay where they are set down
func _stride(row: int) -> int:
	## The next picture of the legs: walking, jogging or running, by how fast you go; and backward, when you step back from what you face.
	var far := position.distance_to(gait_at); gait_at = position
	if far > 40.0: far = 0.0                                          # (a blimp, a bed)
	var v := vel.length(); var back: bool = v > 1.0 and ((vel.x * (1.0 if aim.x >= 0.0 else -1.0) < -0.45 * v) if row == 0 else ((vel.y if row == 1 else -vel.y) < -0.45 * v))
	var running_: bool = run_k > 0.4 and not back; var jogs: bool = v > 58.0 and not back; var was := int(floorf(gait * 2.0))
	gait += (-1.0 if back else 1.0) * far / (Looks.RUN_PX if running_ else (Looks.JOG_PX if v > 58.0 else Looks.WALK_PX))
	if int(floorf(gait * 2.0)) != was: Sfx.play(world.tread(position), 0.42 if run_k > 0.4 else 0.35, 0.2)      # a step is heard as the foot comes down (1.29.0: running too: it went by a clock, and ran on against a wall)
	return Looks.run(row, gait) if running_ else (Looks.jog(row, gait) if jogs else Looks.step(row, gait))

func _fallen() -> void:
	## 1.28.0: knocked out: down on your knees, then on your back, until you come round. (You used to vanish.)
	side_v = Looks.way(aim, side_v); body.visible = true; body.frame = Looks.last(side_v, Looks.KNEES if respawn_t > 2.3 else Looks.LYING); body.position = Vector2.ZERO; rig.position = Vector2.ZERO; rig.rotation = 0.0
	body.flip_h = aim.x < 0.0 and (respawn_t <= 2.3 or side_v in Looks.TURNS); worn_spr.armm.visible = true; worn_spr.armo.visible = true
	for nm in worn_spr: worn_spr[nm].frame = body.frame; worn_spr[nm].flip_h = body.flip_h
	body_shadow.frame = body.frame; body_shadow.flip_h = body.flip_h; body.modulate = Color.WHITE
	for n in [hand, hand2, shield, arms_f, arms_b, arms_m, gloves_f]: n.visible = false

func _animate(dt: float, inp: Vector2) -> void:
	var aim_kept := aim                                                # 1.12.0: a charged attack may turn the figure round on its own while you go on aiming where you like
	if state == ATTACK and atk_full: face = Vector2.from_angle(atk_dir.angle() + lerpf(swing_from, swing_to, 1.0 - pow(1.0 - clampf(atk_t / maxf(0.01, float(atk[1])), 0.0, 1.0), 3.0)) - 0.5 * signf(swing_to))
	elif state != ATTACK and face != Vector2.ZERO: face = Vector2.ZERO
	if face != Vector2.ZERO and state == ATTACK and atk_t <= float(atk[1]) + float(atk[2]) * 0.6: aim = face
	elif state == DASH: aim = dash_dir                                 # 1.17.0: a dash is drawn the way it goes, not the way you point; and one up or down from behind or in front, not side on
	else: aim = _heading(dt, inp)
	anim_t += dt
	side_v = Looks.way(aim, side_v); var row := side_v if side_v < 3 else side_v - 2; var fr := -1; var steps := inp.length() > 0.1 and stuck_t < 0.12; var pic := int(anim_t * 2.0) % 2      # pic: one of the first seventeen; fr: a picture of the legs, wherever it is
	if hurt_t > 0.0: pic = 9
	elif state == DASH: pic = 8
	elif state == CAST and cast_kind in ["hop", "pounce", "leap", "dive", "roll", "zip"]: pic = 8 if cast_kind in ["hop", "roll", "zip"] or cast_t > cast_len * 0.35 else 11
	elif state == ATTACK and arms.shoots() and tool == "" and steps and moving_shot(): fr = _stride(side_v)      # 1.12.0: you walk while you shoot; the arms do the rest
	elif state == ATTACK and atk_t < 0.0: pic = 12
	elif state == ATTACK and atk_t < float(atk[1]) + 0.08: pic = 10 + (combo % 2)
	elif darting(): pic = 8
	elif state == CHARGE and arms.shoots() and steps: fr = _stride(side_v)
	elif state in [GUARD, STANCE, CHARGE]: pic = 12
	elif state == CHANNEL: pic = 13 + int(anim_t * 6.0) % 2
	elif steps: fr = _stride(side_v)
	if fr < 0: gait_at = position; gait = floorf(gait * 2.0) / 2.0 + 0.02      # (the next step begins as a foot comes down)
	body.frame = fr if fr >= 0 else Looks.at(side_v, pic)
	body.flip_h = Looks.left(aim, side_v)                              # (facing us or away the figure is not the same on both sides: scarf, deck box)
	var lk := kn.look(); wind_.tick(dt, position, vel, bool(lk[7]), bool(lk[4]), world, state == DASH, dash_dir)
	kn_b.queue_redraw(); kn_f.queue_redraw(); rig.modulate.a = 1.0 - 0.6 * kn.fade
	body.modulate = Color(1, 1, 1, 0.55 + 0.45 * abs(sin(anim_t * 30.0))) if (iframes > 0.0 and state != DASH) else (Color(1.0, 0.8, 0.6) if fury > 0.0 else (Color(1.0, 0.7, 0.55) if burn_t > 0.0 else (Color(0.7, 0.85, 1.0) if chill_t > 0.0 else Color.WHITE)))
	lefty = body.flip_h; if lefty: _turn_over()                        # 1.29.0: from here to the end as if you faced right. 1.29.1: side on too, and the weapon in the far hand then
	var ang := aim.angle(); landed = max(0.0, landed - dt * 7.0); smear_t += dt
	var lean := Vector2.ZERO; var sq := Vector2.ONE
	if state == ATTACK:
		var sgn := signf(swing_to - swing_from) if not atk_full else 1.0
		if atk_t < 0.0:                                      # drawing back: the blade goes past where the cut will start, the body coils
			var k0 = 1.0 + atk_t / max(0.01, atk_wind); var e0 := 1.0 - pow(1.0 - k0, 2.0)
			ang = atk_dir.angle() + lerpf(swing_from, _wind_to(sgn), e0); lean = -atk_dir * 2.0 * e0; sq = Vector2(1.0 - 0.08 * e0, 1.0 + 0.08 * e0)
		else:
			var k := clampf(atk_t / max(0.01, float(atk[1])), 0.0, 1.0); var e := 1.0 - pow(1.0 - k, 3.0)
			var over := sgn * (0.0 if atk_full else (0.12 if G.state.player.weapon == "dagger" else 0.32))      # 1.5.0: a dagger's cut is short and stops where it is aimed
			ang = atk_dir.angle() + lerp(_wind_to(sgn), swing_to + over, e)
			if atk_t > float(atk[1]):                         # follow-through settles back from the overshoot
				var r := clampf((atk_t - float(atk[1])) / max(0.01, float(atk[2])), 0.0, 1.0); ang = atk_dir.angle() + lerp(swing_to + over, swing_to * 0.7, r * r)
			var sdA := 1.0 if aim.x >= 0.0 else -1.0
			if not atk_full and row == 0 and sgn * sdA < 0.0:          # 1.5.1: side on, a rising cut drives the arm up only to the shoulder's height (the wrist takes the blade on up); raised higher, the fist ended on the face
				ang = atk_dir.angle() + sdA * maxf(sdA * wrapf(ang - atk_dir.angle(), -PI, PI), -0.6)
			var st := 1.0 - k
			lean = atk_dir * (3.0 * st - 1.5 * landed); sq = Vector2(1.0 + 0.14 * st, 1.0 - 0.1 * st)
			if absf(atk_dir.x) < 0.5: sq = Vector2(1.0 - 0.06 * st, 1.0 + 0.1 * st)
		if side_v == 3 and not lefty and not atk_full and not slam and tool == "": ang = maxf(wrapf(ang, -PI, PI), -0.25)      # 1.29.0: coming at a slant, a blow from the far side is drawn back across the chest: any higher and the fist was on the face
		queue_redraw()
	elif trail != null and trail.visible: queue_redraw()                # 1.13.1: until it is gone: a swing broken off (a dash, a block, a blow taken) used to leave its slash hanging in the air
	body.position = Vector2(lean.x, lean.y * 0.5 - cast_hop).round(); body.scale = Vector2.ONE      # 0.92.0: the lunge moves the figure by whole pixels; pixel art is never squashed or stretched
	if false: pass
	elif state == CHARGE: ang += sin(anim_t * 40.0) * 0.06 * charge_t - 1.2 * charge_t * (1.0 if wdef().special == "whirl" else 0.0)
	elif state == GUARD or state == STANCE: ang -= 0.9 * (1.0 if aim.x >= 0.0 else -1.0)
	elif state == MOVE: ang += (0.35 if G.state.player.weapon == "dagger" else -0.5) * (1.0 if aim.x >= 0.0 else -1.0)      # 1.5.0: daggers are held low and forward at the ready, not up by the face
	# ---- hands. Everything below works out where each hand is; the weapons and the arms follow the hands.
	var side := -1.0 if side_v == 1 else 1.0; var wtex: String = wdef().tex if tool == "" else "w_pick"; var grip: Array = GRIP.get(wtex, [0.0, 0.0]); var wname: String = G.state.player.weapon if tool == "" else "tool"      # (1.29.0: a tool is held as a tool, whatever hangs on your belt)
	var base: Vector2 = body.position; var sh: Array = Looks.shoulders(body.frame, look)      # the shoulders are where the figure's own shoulders are in this frame
	var s_main := base + Vector2(float(sh[0]), float(sh[1])); var s_off := base + Vector2(float(sh[2]), float(sh[3]))      # side on, the near shoulder and the far one just behind it; facing us the sword arm is on our left; facing away, on our right
	if lefty: var s0 := s_main; s_main = s_off; s_off = s0
	var own := signf(s_main.x - base.x + 0.01)                         # which side of you the sword arm is on
	_wear()
	for nm in worn_spr: worn_spr[nm].frame = body.frame; worn_spr[nm].flip_h = body.flip_h
	var moving := steps and state == MOVE; var stride := cos(TAU * gait) * (-1.0 if lefty else 1.0) if moving else 0.0      # the arms swing against the legs: as the right foot comes down ahead, the right hand is behind (in a picture turned over it is the left foot)
	calm_t = calm_t + dt if (state == MOVE and buffered <= 0.0) else 0.0
	var sheathed: bool = at_ease()                                     # 1.27.0: always, indoors (it was drawn again by a click)
	at_rest = [sheathed, sheathed]
	if HoldPose.takes(self):                                           # 1.12.0: everything that is not swung stands as HoldPose says
		var ps := HoldPose.of(self, row, side, base, s_main, s_off, stride, sheathed, moving)
		if side_v == 3:                                                 # coming at a slant: the near hand never before the face, and the far one, raised, goes up behind the head
			var nr: Vector2 = ps.off if lefty else ps.main; var fr_: Vector2 = ps.main if lefty else ps.off
			if nr.x > base.x - 3.0 and nr.y < base.y - 18.0 and not p_up(): ps["off" if lefty else "main"] = Vector2(nr.x, base.y - 18.0)
			if fr_.y < (s_main if lefty else s_off).y - 1.5:
				ps["arm" if lefty else "arm2"] = false
				if not lefty: ps.front2 = false
				elif String(ps.by) == "main": ps.front = false
		if over: _turn_over(); ps.flip = true; side = -1.0; base.x = -base.x; body.position = base; s_main.x = -s_main.x - 2.0; s_off.x = -s_off.x - 2.0
		_stand(ps, row, side, base, s_main, s_off, sheathed); aim = aim_kept; return
	pose_row = 0; pose_row2 = 0; long = 1.0; var how := 0; shield.flip_h = false; if G.state.player.weapon == "sword": shield_fr = clampi(int(G.weapon_now().grade), 1, 6) - 1
	var in_front := sin(ang) > -0.2
	if row == 0: in_front = cos(ang) * side > -0.3                     # 1.5.0: side on, the weapon arm is the near arm: raised for a cut it stays in front of you; only a blade drawn back over the shoulder goes behind
	if row == 2: in_front = sin(ang) > 0.6                             # 0.55.0: with your back to us the sword arm stays behind the body through a swing; it used to be drawn across your back
	if lefty and side_v != 4: in_front = side_v == 3 and sin(ang) > 0.35      # 1.29.1: the far arm: in front of you only as it comes across
	var heaved: bool = state == CAST and cast_kind == "leap"            # 1.13.0: in the air, the big one up over the head for the slam
	var reach := 5.0; var low := Vector2(0, 2.5 + absf(stride) * 0.8)                         # at the ready: held out toward the aim, a little below the shoulder
	if state == ATTACK:
		var k2 := clampf(atk_t / max(0.01, float(atk[1])), 0.0, 1.0)
		reach = 3.6 if atk_t < 0.0 else ((lerpf(6.2, 8.2, 1.0 - pow(1.0 - k2, 2.0)) if atk_t <= float(atk[1]) else lerpf(8.2, 6.8, clampf((atk_t - float(atk[1])) / maxf(0.01, float(atk[2])), 0.0, 1.0))) - 1.2 * landed);      # 1.5.1: the arm reaches its full length at the hit low = Vector2(0, 2.0) if wname == "dagger" else Vector2.ZERO      # (a dagger is thrust at the body, below the shoulder)                                   # drawn in to wind up, thrown out to full reach as the cut starts
	elif state in [GUARD, STANCE]: reach = 3.8; low = Vector2(0, 1)
	elif state == CHARGE and charge_by == "hold" and wname != "greatsword": reach = lerpf(5.0, 1.6, minf(1.0, charge_t * 2.0)) + (sin(anim_t * 40.0) * 0.3 if charge_t >= 1.0 else 0.0); low = Vector2(0, 1.5)      # 1.11.0: the hand drawn back, the point ahead
	elif state == CHARGE and charge_by == "hold" or (state == ATTACK and slam and atk_t < 0.0) or heaved:      # 1.11.0: the greatsword heaved up over the shoulder, higher as it charges
		var up := charge_t if state == CHARGE else (1.0 if not heaved else 0.8); reach = 5.0 + 2.6 * up + (sin(anim_t * 40.0) * 0.3 if up >= 1.0 else 0.0); low = Vector2(0, -1)
		ang = aim.angle() - side * lerpf(0.5, 1.75, up) if row == 0 else -PI / 2 + 0.3 * signf(s_main.x - base.x + 0.01); in_front = row == 1
		if row == 2: ang = -PI / 2 + own * (PI / 2 + lerpf(-0.1, -0.75, up)); reach = 6.0 + 1.6 * up + (sin(anim_t * 40.0) * 0.4 if up >= 1.0 else 0.0); in_front = true      # 1.13.0: with your back to us it is held up and out past your shoulder, in front of your back, where it can be seen filling with light
	elif state == CHARGE: reach = 4.2 + sin(anim_t * 40.0) * 0.3 * charge_t; low = Vector2(0, -1)
	elif darting(): ang = cast_dir.angle(); reach = 7.5; low = Vector2(0, 1); in_front = true
	elif state == CHANNEL: ang = -PI / 2 + 0.35 * side; reach = 6.5; low = Vector2.ZERO; in_front = true                     # held up
	elif state == DASH: ang = dash_dir.angle() + PI - 0.5 * side; reach = 4.5; low = Vector2(0, 2); in_front = row == 2         # trailing behind
	if state in [ATTACK, CHARGE] and wtex in ["w_sword", "w_greatsword", "w_pick"] and not atk_full:       # 1.5.0: a blade raised for a cut is raised over the head, arms long, not held up in front of the face
		var lift := 1.0 if (state != ATTACK or atk_t < 0.0) else 1.0 - clampf(atk_t / maxf(0.01, float(atk[1])), 0.0, 1.0)      # 1.5.1: only on the way up and into the blow: a rising cut ends with the hand at the shoulder, not on the face
		reach = minf((ARM * 2.0 - 0.4) / Looks.scale(), reach + 4.6 * lift * maxf(0.0, -sin(ang)))
	if wtex == "w_crossbow" and state in [ATTACK, CHARGE, CHANNEL]:                          # 1.5.0: a crossbow is shot with its stock against the shoulder and the bow held level at the eye, not at arm's length
		ang = (aim if state != ATTACK else atk_dir).angle(); reach = 5.2 if (state != ATTACK or atk_t > 0.05) else 4.6; low = Vector2(0, -0.5) if row == 0 else Vector2(0, -2.0); in_front = row != 2
	if hurt_t > 0.0: reach = 3.0; low = Vector2(-2.0 * side, -3)
	var KK := Looks.scale(); var gd := HoldPose.held(HoldPose.GUARD, side_v, lefty)
	if state == GUARD: ang = gd[0]
	var strike := s_main + Vector2.from_angle(ang) * reach + low                              # where the working hand is
	if state == GUARD: strike = s_main + (gd[1] as Vector2) / KK; in_front = gd[2]; long = gd[3]
	var rest_main := s_main + Vector2(0.4 if row == 0 else 0.0, HANG) + HoldPose.swing(side_v, -stride)      # an empty hand, or one at ease, swinging with the stride: ahead and back, whichever way that is
	var rest_off := s_off + Vector2(-0.4 if row == 0 else 0.0, HANG) + HoldPose.swing(side_v, stride)
	var h_main := strike; var h_off := rest_off; var off_front := row == 1; var w_ang := ang
	# 1.5.1: the blade's angle comes from the FOREARM, not from the line from shoulder to hand. A sword held in the fist runs across the
	# palm, so with the wrist straight the blade stands at about a right angle to the forearm, on the thumb's side (forearm level ahead:
	# blade up). The wrist moves it from there: cocked back on the wind-up (the blade trails the hand, pointing back past the head),
	# then snapped through so that at the moment of the hit the blade has come into line with the forearm, and the arm and blade make
	# one long reach. rot is the blade's turn from the forearm; fa_on says to use it. Thumb side is -side (screen angles grow clockwise).
	# Held still (at the ready, guarding, carried) the pose says where the blade should point (want), and the wrist turns it there as far
	# as a wrist turns: up to 110 degrees to the thumb's side of the forearm, 45 to the little finger's.
	var fa_on := false; var rot := 0.0; var rot2 := 0.0; var want_on := true; var want := aim.angle() - side * (0.1 if wname == "dagger" else 0.55); var want2 := aim.angle() - side * 0.1
	var T_ready := deg_to_rad(25.0 if wname == "dagger" else 60.0)
	if not sheathed and wtex != "w_crossbow":
		fa_on = true; rot = -side * T_ready; rot2 = -side * deg_to_rad(25.0)
		if state == ATTACK and atk_full: fa_on = false                                       # a whirl: the blade points straight out from you as you spin
		elif state == ATTACK:
			want_on = false
			var sgA := signf(swing_to - swing_from)
			if sgA == 0.0: sgA = side
			var kA := clampf(atk_t / maxf(0.01, float(atk[1])), 0.0, 1.0); var eA := 1.0 - pow(1.0 - kA, 2.0)
			var wA: float = 0.0 if atk_t < 0.0 else (eA if atk_t <= float(atk[1]) else 1.0)
			var rA := clampf((atk_t - float(atk[1])) / maxf(0.01, float(atk[2])), 0.0, 1.0) if atk_t > float(atk[1]) else 0.0
			var k0A := clampf(1.0 + atk_t / maxf(0.01, atk_wind), 0.0, 1.0) if atk_t < 0.0 else 1.0
			if slam: want_on = true; want = ang if atk_t >= 0.0 else (-PI / 2 - side * 0.95 if row == 0 else -PI / 2 + 0.45 * own)      # 1.11.0: the blade in one line with the arms as it comes down
			elif thrust: want_on = true; want = atk_dir.angle(); rot = 0.0                    # 1.11.0: a lunge: the point goes straight at it
			elif wname == "dagger":                                                          # a stab: the point drawn back a little, then driven in line with the forearm
				var Td := lerpf(25.0, 50.0, k0A) if atk_t < 0.0 else (lerpf(50.0, 5.0, wA) if rA <= 0.0 else lerpf(5.0, 25.0, rA))
				if combo % 2 == 1: rot2 = -side * deg_to_rad(Td); want_on = true      # (the other hand waits at the ready)
				else: rot = -side * deg_to_rad(Td)
			else:                                                                          # a cut: the wrist cocks back as the arm draws up, the blade trails the hand through the swing, and comes in line at the hit
				var cock: float = 105.0 if wtex == "w_greatsword" else (80.0 if tool != "" else 95.0)
				var L0: float = sgA * side * rad_to_deg(T_ready) if row == 0 else 30.0      # the ready pose, as a lag in the swing's own direction
				var L := lerpf(L0, cock, k0A) if atk_t < 0.0 else (lerpf(cock, 8.0, wA) if rA <= 0.0 else lerpf(8.0, L0, rA * rA))
				rot = -sgA * deg_to_rad(L)
		elif state == GUARD: fa_on = false                                                     # up and ahead, on its own side (HoldPose.GUARD)
		elif state == STANCE: want = aim.angle() - side * 0.5
		elif state == CHARGE and charge_by == "hold": want = (aim.angle() if row != 2 else -PI / 2 + 0.62 * own) if wname != "greatsword" else (-PI / 2 - side * 0.95 if row == 0 else (-PI / 2 + 0.45 * own if row == 1 else -PI / 2 + own * (PI / 2 + lerpf(-0.6, -1.25, charge_t)))); want2 = want
		elif heaved: want = -PI / 2 - side * 0.95 if row == 0 else (-PI / 2 + 0.45 * own if row == 1 else -PI / 2 + 0.47 * own)
		elif darting(): want = cast_dir.angle() - side * 0.2; want2 = cast_dir.angle() + side * 0.2
		elif state == CHARGE: want = aim.angle() - side * 2.3                                 # drawn back, the blade over the shoulder
		elif state == CHANNEL: want = -PI / 2 + 0.2 * side
		elif state == DASH: want = aim.angle() + PI - 0.3 * side                              # trailing behind as you run
		if hurt_t > 0.0: want = aim.angle() - side * 0.9
	if sheathed:                                                                              # in the shop the weapon is on your back and your hands are free
		var bq := HoldPose.slung(self, "greatsword" if wname == "greatsword" else "sword"); h_main = rest_main; w_ang = bq[0]; hand.position = base + (bq[1] as Vector2) + HoldPose.sway(self); long = bq[2]; in_front = bq[3]      # 2.1.4: over the right shoulder, whichever way you turn
	else:
		hand.position = h_main
		if state == MOVE and hurt_t <= 0.0 and buffered <= 0.0 and wname != "dagger":            # at ease a weapon is CARRIED, not pointed: nobody walks about with a sword held out at arm's length
			var gs := wtex == "w_greatsword"; var c := HoldPose.held(HoldPose.SHOULDERED if gs else (HoldPose.CARRY_LOW if tool != "" else HoldPose.CARRY), side_v, lefty)      # 1.29.1: from each of the eight sides as it is seen from there: a blade upright at your side; a tool level, its head ahead; a greatsword back over your shoulder, the other arm free
			h_main = s_main + ((c[1] as Vector2) + (Vector2(0, absf(stride) * 0.4) if gs else HoldPose.swing(side_v, -stride) * 0.8)) / KK; w_ang = c[0]; in_front = c[2]; long = c[3]; how = c[4]; fa_on = false; hand.position = h_main
			at_rest[1] = wname != "sword"
		if wname == "dagger":                                                                 # twin daggers: the hands take turns
			var a2 := aim.angle() + 0.45 * side; var ready := s_off + Vector2.from_angle(aim.angle()) * 3.5 + Vector2(0, 3)      # 1.5.0: the dagger not striking is held low and forward, point toward the foe (it stood up by the face)
			if state == ATTACK and combo % 2 == 1:
				h_off = s_off + Vector2.from_angle(ang) * reach + low; a2 = ang; h_main = s_main + Vector2.from_angle(aim.angle()) * 3.5 + Vector2(0, 3); hand.position = h_main; w_ang = aim.angle() + 0.45 * side
			else: h_off = ready
			hand2.position = h_off; hand2.rotation = a2; off_front = row != 2; lz[1] = 1 if off_front else -1
		elif float(grip[1]) > 0.0:                                                            # two hands on one weapon: the second closes further along it
			h_off = h_main + Vector2.from_angle(w_ang) * (float(grip[1]) - float(grip[0])); off_front = in_front
	var sh_turn := false; var sh_back := false                                                                      # 0.92.11: the shield seen from behind (its boards, strap and grip, the hand on it)
	if wname == "sword":                                                                      # the shield is on the other forearm: raised toward the blow when guarding
		if sheathed:                                                                          # slung on the back: side on, it is on the back's side of the figure and turns with you (0.92.11)
			shield.position = base + HoldPose.spot(self, -1.6, -3.4, 11.0) * Looks.scale() + HoldPose.sway(self); lz[2] = 2 if row == 2 else -2
		elif state == GUARD:
			h_off = base + Vector2(0, -11) + aim * 7.5 + Vector2(0, aim.y * -2.0); off_front = aim.y > -0.3; lz[2] = 1 if off_front else -2; sh_back = not off_front
			if not off_front: h_off.x += 4.0 * signf(s_off.x - base.x + 0.01)                   # 0.92.11: raised ahead of you with your back to us: out to the shield arm's side, where it shows past your head
			shield.position = h_off
		else:                                                                                 # 1.29.1: it hangs at your left side, and is seen from the eight sides as that is: whole, from the front of it; its back, and your hand on the grip, from behind you
			var q: Array = HoldPose.SHIELD_LOW[HoldPose.way(side_v, lefty)]; var fx := -1.0 if lefty else 1.0
			h_off = s_off + (Vector2(float(q[0]) * fx, float(q[1])) + HoldPose.swing(side_v, stride) * 0.6) / KK; shield.position = h_off + Vector2(float(q[2]) * fx, float(q[3])); off_front = int(q[4]) > 0; lz[2] = int(q[4]); sh_back = int(q[5]) == 1; sh_turn = int(q[5]) == 2
	_shield_side(shield, sh_back, shield_fr, sh_turn); shield.flip_h = sh_turn and lefty      # (turned, it is drawn leading to the right)
	var K := Looks.scale()                                                                    # the figure grew: its hands, and what they hold, stand that much further from its shoulders
	if K != 1.0:
		var hm0 := h_main; var ho0 := h_off
		h_main = s_main + (h_main - s_main) * K; h_off = s_off + (h_off - s_off) * K
		if not sheathed: hand.position += h_main - hm0; hand2.position += h_off - ho0
		if not sheathed and wname != "dagger" and float(grip[1]) > 0.0: h_off = h_main + Vector2.from_angle(w_ang) * (float(grip[1]) - float(grip[0]))      # two hands on one weapon: the second stays on it
		if wname == "sword":
			if state == GUARD: shield.position = base + (shield.position - base) * K
			elif not sheathed: shield.position += h_off - ho0
	var hinge := -side if row == 0 else 0.0
	var out_m := signf(s_main.x - base.x) if row != 0 else -side; var out_o := signf(s_off.x - base.x) if row != 0 else -side      # which way is "away from the body" for each shoulder
	var arm_front := in_front or row == 1
	if state == MOVE and side_v in [0, 3]: arm_front = not lefty      # 2.0.0: at a slant too: facing left the weapon is in the far hand, and that arm is behind you ("the arm is placed in front of the body")
	if side_v == 3 and (h_main if lefty else h_off).y < (s_main if lefty else s_off).y - 1.5:      # (the far arm, raised, goes up behind the head)
		if lefty: arm_front = false; in_front = false
		else: off_front = false
	if fa_on:
		var wrist := func(fa: float, r: float) -> float:                                     # the blade, from the forearm, the wrist kept inside what a wrist can do
			var th := clampf(-side * r, deg_to_rad(-45.0), deg_to_rad(110.0)); return fa - side * th
		var fa1 := (h_main - elbow_at(s_main, h_main, hinge, out_m)).angle()
		w_ang = wrist.call(fa1, wrapf(want - fa1, -PI, PI) if (want_on and not (state == ATTACK and wname == "dagger" and combo % 2 == 0)) else rot)
		if wname == "dagger":
			var fa2 := (h_off - elbow_at(s_off, h_off, hinge, out_o)).angle()
			hand2.rotation = wrist.call(fa2, rot2 if (state == ATTACK and combo % 2 == 1) else wrapf(want2 - fa2, -PI, PI))
		elif float(grip[1]) > 0.0: var ho1 := h_off; h_off = h_main + Vector2.from_angle(w_ang) * (float(grip[1]) - float(grip[0])); hand2.position += h_off - ho1      # two hands on the one handle: the second closes on it nearer the pommel
		if row == 0 and state != DASH:                                                        # side on, the sword arm is the near arm: in front of you; the blade goes behind only where it points back past you
			arm_front = not lefty; in_front = not lefty and cos(w_ang) * side > -0.3      # (1.29.1: facing left it is the far arm, and on the far side of you)
			if float(grip[1]) > 0.0 and wname != "dagger": off_front = in_front or lefty
	if side_v == 4 and not lefty and state == ATTACK and not atk_full: arm_front = true; in_front = cos(w_ang) > -0.25      # 1.29.1: going at a slant to the right, the sword arm is the near one
	if row == 2 and (state == CHARGE or heaved): off_front = false                                        # (the other arm reaches round ahead of you: from behind it is out of sight)
	hand.position = hand.position.round(); hand2.position = hand2.position.round(); shield.position = shield.position.round()      # 0.92.0: on whole pixels, as the figure is
	var going := 0.0                                                                          # 1.13.0: which way the edge must face (edge_over)
	if state == ATTACK and not thrust: going = signf(swing_to - swing_from)
	elif state == CHARGE and wname == "greatsword": going = side if row == 0 else -1.0
	if over:                                                                                  # 1.29.0: and turned over whole: a hand is a pixel to the side of its place, an arm's shoulder two (as in _stand)
		_turn_over(); side = -1.0; going = -going; out_m = -out_m; out_o = -out_o; body.position.x = -body.position.x; hand.position.x = -hand.position.x; hand2.position.x = -hand2.position.x; shield.position.x = -1.0 - shield.position.x
		s_main.x = -s_main.x - 2.0; s_off.x = -s_off.x - 2.0; h_main.x = -1.0 - h_main.x; h_off.x = -1.0 - h_off.x; w_ang = PI - w_ang; hand2.rotation = PI - hand2.rotation
	# 1.29.1: how much of the blade is seen. A cut across you, facing us or away, goes round level with the ground: end on as it passes the middle; side on it comes down past you, whole
	if not sheathed and row != 0:
		if state == ATTACK and slam: long = lerpf(1.0, Looks.seen(w_ang), clampf(atk_t / maxf(0.01, float(atk[1])), 0.0, 1.0))
		elif state == ATTACK and thrust or darting() or state == DASH or (state == CHARGE and charge_by == "hold" and wname != "greatsword"): long = Looks.seen(w_ang)
		elif state == ATTACK and not atk_full: long = Looks.seen(w_ang, (0.62 if tool == "" else 0.4) * clampf(Vector2.from_angle(w_ang).dot(aim.normalized()), 0.0, 1.0))      # (raised over your head it stands up, and is seen whole)
		pose_row = Looks.row_of(long, how)
	elif how != 0 or sheathed: pose_row = Looks.row_of(long, 1 if sheathed and row == 0 else how)      # (2.3.0: side on we look along your back, and see the edge of what lies flat on it)
	var f1 := h_main.round() + Vector2(0.5, 0.5) - hand.position; var f2 := h_off.round() + Vector2(0.5, 0.5) - hand2.position; var loose := sheathed or state == MOVE and (f1.length() > 3.0)
	Looks.aim_held(hand, weapon, w_ang, how != 2 and edge_over(w_ang, going, row, side, out_m), pose_row, Vector2.INF if loose else f1.limit_length(3.0)); Looks.aim_held(hand2, weapon2, hand2.rotation, edge_over(hand2.rotation, going, row, side, out_o), 0, Vector2.INF if sheathed else f2.limit_length(3.0))      # 0.92.0: the weapon is drawn at the angle nearest its aim, never turned
	# 0.92.11: the axe's edge is drawn on one side of its handle, which leads a chop that turns one way and trails one that turns the other;
	# a chop to your right turns the other way, so there the axe is turned over, and its edge meets the tree
	lz[0] = (2 if how == 2 and side_v == 1 else 1) if in_front else -1; hand.visible = not dead and not arms.lent(); hand2.visible = wname == "dagger" and not dead
	shield.visible = wname == "sword" and not dead
	if tool != "": shield.visible = false; hand2.visible = false      # both hands are on the tool
	var hang: bool = row != 0 and state == MOVE
	if side_v > 2: out_m *= 0.5; out_o *= 0.5
	arm_data = [[s_main, h_main, arm_front, lefty and row == 0, out_m, hang, hinge, state == MOVE, _under(s_main, h_main), INF if sheathed else held_line(hand, weapon)], [s_off, h_off, off_front, row == 0 and not lefty and not off_front, out_o, hang, hinge, state == MOVE, _under(s_off, h_off), held_line(hand, weapon) if not sheathed and float(grip[1]) > 0.0 else INF]]
	_finish_pose(row); aim = aim_kept
