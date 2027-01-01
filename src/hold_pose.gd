class_name HoldPose
extends RefCounted
## 1.12.0: where the hands are, and which way the weapon points, for everything that is not swung: bows, throwing axes, hand cannons, crossbows, staffs and a
## wand with its tome; and for the charged attacks that need a pose of their own (shears snapped shut, a leap). Player._animate works out the figure and its
## shoulders, asks here, and draws what it is told; the swords' and daggers' swings stay with it.
## Everything is in pixels from the hero's feet. A pose is {
##   main, off     where the two hands are,
##   w             which way the weapon points; slide: how far along it the hand has it, from the grip it was drawn with,
##   by            whose hand holds it: "main" or "off",
##   w2, by2       the second weapon (axes, daggers), in the other hand, or "" for none; shown, shown2: whether each is in the hand at all,
##   front, front2, arm, arm2      in front of the body, or behind: the weapon, the second one, the main arm, the other,
##   row           which row of the strip (a bow's draw), tome: which picture of the open book, or -1; tome_at }
const BOW_PULL := [0.0, 3.0, 5.5, 8.0, 10.0]                         # as art_src/art220_arms.py draws them
const TOME_ROW := {"meadow": 6, "coast": 7, "fungal": 8, "desert": 9, "volcanic": 10, "tundra": 11}
const LONG := 9.6                     # as far as a hand reaches from its shoulder

# ------------------------------------------------------------------ 1.29.1: turning round with what you hold
## The player found that "the weapons dont rotate with your character as you turn". Two things were wrong. From a slant a weapon was held as it is from the front or from
## behind; and all that faces left was the right-hand side turned over, so that a sword went from one hand to the other as you turned past south or north. Now a weapon is
## in the right hand and the shield, the bow or the book in the left, whichever way you face (Player.lefty: facing left the picture is turned over, and then the hand with the
## weapon is the far one); and what is only carried has a place and an angle of its own from each of the eight sides. They were worked out with the hero as a solid figure
## (a blade held ahead and down, or back over the shoulder, as it is seen from there), then moved clear of the face by hand.
## A table has a row for each way you can face, going round: E, SE, S, SW, W, NW, N, NE. In a row: the angle it points (0 is right, 90 down), how far the hand is from its
## shoulder (right, down), whether it is nearer to us than you are (1) or beyond you (0), and how much of its length is seen (less, the more it points at us or away).
## 2.0.0: and the last number is how it is seen (Looks.row_of): 0 its flat, 1 edge on, 2 carried by a level handle; then the angle is the way the handle points across the ground.
## The player drew it: a sword stands upright beside you, "aligned with the screen", a thin line from the front; an axe comes at you head on, its blade below. ("They would be held vertically instead of
## shown on the flat side from the front view.")
const CARRY := [[-38, 4.6, 5.0, 1, 1.0, 0], [-34, 2.4, 6.6, 1, 1.0, 0], [-101, -2.0, 6.8, 1, 0.8, 1], [-135, -3.4, 5.8, 0, 1.0, 0], [-142, -4.6, 5.0, 0, 1.0, 0], [-79, 2.0, 6.2, 0, 0.8, 1], [-79, 2.0, 6.4, 1, 0.8, 1], [-58, 3.0, 4.8, 1, 1.0, 0]]      # a sword, a wand; and in either hand a dagger: the blade up, its edge ahead
const CARRY_LOW := [[0, 3.6, 5.2, 1, 1.0, 2], [34, 2.4, 6.2, 1, 1.0, 2], [113, -2.0, 6.6, 1, 1.0, 2], [137, -3.4, 5.8, 0, 1.0, 2], [180, -3.6, 5.2, 0, 1.0, 2], [281, 2.0, 5.8, 0, 1.0, 2], [292, 1.8, 6.2, 1, 1.0, 2], [315, 2.8, 5.2, 1, 1.0, 2]]      # a tool; and in either hand a hatchet: the handle level, its head ahead of you, the edge down
const SHOULDERED := [[-126, 2.8, -0.4, 0, 1.0, 0], [-122, 0.6, 4.2, 0, 1.0, 0], [-101, -1.6, 4.6, 0, 1.0, 1], [-105, -1.8, 4.0, 0, 1.0, 0], [-53, -3.4, 0.6, 0, 1.0, 0], [-48, 0.0, 4.2, 0, 1.0, 0], [-78, 1.6, 4.6, 0, 1.0, 1], [-68, 2.0, 4.4, 1, 0.8, 0]]      # a greatsword, back over the right shoulder
const ACROSS := [[26, 2.6, 5.9, 1, 1.0], [34, 1.8, 6.2, 1, 1.0], [48, 1.0, 6.4, 1, 0.8], [122, 1.6, 6.4, 1, 0.8], [148, -1.6, 6.0, 1, 1.0], [156, -1.6, 5.4, 0, 1.0], [160, -0.6, 5.2, 0, 0.8], [12, 1.6, 5.6, 0, 0.8]]      # a crossbow or a cannon, slung low across the body
const BOW_LOW := [[54, 4.6, 6.2, 1, 0], [45, 6.2, 7.4, 1, 5], [90, 3.6, 7.4, 1, 5], [135, 1.8, 7.8, 1, 5], [126, -3.6, 6.6, 1, 0], [-135, -2.6, 7.2, 1, 5], [-90, -3.0, 7.0, 0, 5], [-45, -3.2, 6.8, 0, 5]]      # in the left hand, at arm's length: aslant as you see it from the side, upright and end on from the front (the last number is the row of its strip)
const BOW_OUT := [[0, 0.6], [0, 0], [1.4, 0.8], [-2.6, 2.4], [0, 0.6], [0, 0], [-5.0, 3.0], [4.5, 4.0]]      # aimed: how far the bow hand is moved from the end of a straight arm, so that the stave stands beside your face and never before it (and is not lost behind your head)
const UPRIGHT := [[-74, 8.6, 4.4, 1, 1.0], [-94, -3.2, 7.0, 1, 1.0], [-93, -3.4, 7.0, 1, 1.0], [-99, -5.6, 5.4, 0, 1.0], [-106, -8.6, 4.4, 0, 1.0], [-92, 1.0, 3.0, 0, 1.0], [-87, 4.2, 4.0, 0, 1.0], [-82, 5.6, 4.4, 1, 1.0]]      # a staff, its foot on the ground, held ahead of you ("in reality it would be more forward"); side on its top leans on ahead, clear of the face
const FOOT := [0.0, 1.8, 1.8, 0.4, 0.0, -1.8, -1.2, -0.2]             # and where its foot stands: ahead of yours, so nearer to us or farther off
const GUARD := [[-58, 3.4, 1.0, 1, 1.0], [-122, -1.2, 1.4, 1, 0.9], [-132, -1.8, 1.4, 1, 0.8], [-130, -3.0, 1.4, 0, 0.9], [-122, -4.2, 0.6, 0, 1.0], [-62, 2.4, 1.0, 0, 1.0], [-56, 1.8, 1.2, 0, 1.0], [-46, 3.0, 1.2, 1, 0.9]]      # a blade held up on its own side, ready
const SHIELD_LOW := [[1.8, 5.8, 2.0, 0.4, -1, 1], [3.2, 5.8, 1.4, 0.6, -1, 2], [1.4, 6.6, 1.2, 1.0, 1, 0], [-2.2, 6.4, 0.4, 1.0, 1, 0], [-0.6, 6.6, 0.8, 0.6, 1, 0], [-3.0, 5.0, -0.4, 0.8, 1, 2], [-1.4, 6.4, -1.2, 1.0, -2, 1], [-1.4, 6.2, -1.2, 0.6, -2, 1]]      # the left hand from its shoulder, the middle of the shield from that hand, its place in the drawing order (Player.lz), and what we see of it: its face (0), its back (1), or its face turned three quarters away (2)
const FACES := [0.0, PI / 2, -PI / 2, PI / 4, -PI / 4]                # which way each side of a sheet looks, facing right

static func way(v: int, lefty: bool) -> int: return ([4, 2, 6, 3, 5] if lefty else [0, 2, 6, 1, 7])[v]      # the row of a table
static func held(t: Array, v: int, lefty: bool, other := false) -> Array:
	## A row of a table as the pose is worked out, which is always facing right: [angle, the hand from its shoulder, in front?]. other: for the other hand, which does the
	## same: what the right hand does facing east, seen in a mirror, is what the left does facing west.
	var i := way(v, lefty); if other: i = (12 - i) % 8
	var q: Array = t[i]; var a := deg_to_rad(float(q[0])); var o := Vector2(float(q[1]), float(q[2]))
	if lefty != other: a = PI - a; o.x = -o.x
	return [a, o, int(q[3]) == 1, float(q[4]), int(q[5]) if q.size() > 5 else 0]
static func at_far(a: Vector2, far: float) -> Vector2: return Vector2(a.x, a.y * 0.5) * far      # so far out that way, held level: toward us or away it is seen half as long
static func tipped(a: Vector2, by: float) -> Array:
	## Something that stands upright, tipped over by so much (radians) toward where a points on the ground: the angle it is seen at, and how much of its length.
	var q := Vector2(a.x * sin(by), -cos(by) + 0.5 * a.y * sin(by)); return [q.angle(), clampf(q.length(), 0.46, 1.0)]
static func swing(v: int, k: float) -> Vector2: return Vector2(cos(FACES[v]) * 1.8, sin(FACES[v]) * 0.9) * k      # an arm at your side, swinging with the stride: ahead and back, whichever way that is

# ------------------------------------------------------------------ 2.1.4: on your back
## "when you rotate and turn your character with the weapon on your back, the weapon on your back doesnt change direction with your character": it had one place for the three ways you can be seen
## (from the side, the front, behind), and stayed there while your shoulders went up and down with every step. Now it lies flat on your back, as a thing in the round: from the right shoulder down
## to the left hip, and is drawn as that is seen from each of the eight sides. SLUNG: how far it leans over (degrees), how high its middle lies, how far behind the middle of you, how far along it
## (from its middle toward the top) the grip is, and whether its point is down. What hangs at the belt has TUCKED: the angle, and where the grip is, on your right and on your left.
## And how far its top stands off from you, clear of your head (degrees), and how far to your right its middle is.
const SLUNG := {"sword": [50.0, 13.5, 4.0, 10.5, true, 20.0, 0.6], "greatsword": [46.0, 12.5, 4.0, 8.0, true, 24.0, 0.0], "staff": [34.0, 13.0, 4.4, -5.0, false, 12.0, 0.0], "crossbow": [40.0, 13.0, 4.6, -3.5, false, 14.0, 0.0], "cannon": [38.0, 12.5, 4.6, -4.5, false, 12.0, 0.0], "wand": [24.0, 11.5, 2.0, -3.5, false, 8.0, 5.4],
	"axes": [46.0, 12.5, 4.2, -4.0, false, 10.0, 0.0], "dagger": [42.0, 11.0, 4.0, 5.0, true, 10.0, 0.0], "shoes": [10.0, 11.0, 4.2, 4.6, true, 8.0, 2.2]}      # 2.3.0: a pair lies crossed on your back, close to it ("these are placed too far apart. they should be closer and on his back, maybe even crossed on his back"): hatchets with their heads up at your shoulders, knives with their hilts there
const DEEP := 0.34                    # how much of a step toward us or away is seen as a step down or up
static func ground(p: Player) -> Array:
	## Which way is ahead of you and which is your right, on the ground as we look at it (y toward us), from the side you show.
	var t := way(p.side_v, p.lefty) * PI / 4.0; return [Vector2(cos(t), sin(t)), Vector2(-sin(t), cos(t))]
static func spot(p: Player, right: float, ahead: float, up: float, deep := DEEP) -> Vector2:
	## A place on you, so far to your right, ahead of the middle of you and up, as it is seen: in the picture as it is worked out, facing right.
	var g := ground(p); var v: Vector2 = (g[1] as Vector2) * right + (g[0] as Vector2) * ahead; return Vector2(v.x * (-1.0 if p.lefty else 1.0), v.y * deep - up)
static func slung(p: Player, kind: String, s := 1.0) -> Array:
	## [the angle it points, where its grip is from your feet, how much of its length is seen, whether it is on our side of you]. s: -1 for the other of a pair, which leans the other way.
	var q: Array = SLUNG[kind]; var lean := deg_to_rad(float(q[0])); var K := Looks.scale(); var far := maxf(0.0, -(ground(p)[1] as Vector2).y)      # (far: your right side is the one away from us)
	var mid := spot(p, float(q[6]) * s, -float(q[2]), float(q[1]) + (3.0 * pow(far, 4.0) if kind == "staff" else 0.0)); var top := spot(p, sin(lean) * s, -sin(deg_to_rad(float(q[5]))), cos(lean), 0.2); var n := top.length(); var t := top / maxf(0.01, n)
	return [(-t if q[4] else t).angle(), (mid + t * float(q[3]) * clampf(n, 0.62, 1.0)) * K, clampf(n, 0.62, 1.0), (ground(p)[0] as Vector2).y < -0.1]
static func sway(p: Player) -> Vector2:
	## How far your shoulders are from where they are when you stand still: whatever hangs on you goes with them, half of it a moment late, as a thing with some weight does.
	var a: Array = Looks.shoulders(p.body.frame, p.look); var z: Array = Looks.shoulders(Looks.at(p.side_v, 0), p.look); var now := Vector2(float(a[0]) + float(a[2]) - float(z[0]) - float(z[2]), float(a[1]) + float(a[3]) - float(z[1]) - float(z[3])) * 0.5
	if p.sway_f != p.body.frame: p.sway_was = p.sway_now; p.sway_now = now; p.sway_f = p.body.frame
	return now if p.vel.length() < 4.0 else (now + p.sway_was) * 0.5

static func hurt_(p: Player) -> bool: return p.hurt_t > 0.0
static func takes(p: Player) -> bool:
	if p.tool != "": return false
	var w := String(G.state.player.weapon)
	if w in Arsenal.SHOOTS: return true
	return w == "dagger"                                              # 1.13.0: all that daggers do: two hands, two blades, each with its own cuts

static func _ease(k: float) -> float: k = clampf(k, 0.0, 1.0); return 1.0 - pow(1.0 - k, 3.0)
static func _to(s: Vector2, h: Vector2) -> Vector2: return s + (h - s).limit_length(LONG)      # no arm is longer than an arm

static func of(p: Player, row: int, side_: float, base_: Vector2, sm_: Vector2, so_: Vector2, stride: float, sheathed: bool, moving: bool) -> Dictionary:
	## Facing left, the pose is worked out as if you faced right and then turned over whole ("flip"), so that both sides are the same to the pixel: Player._stand.
	var flip: bool = row == 0 and side_ < 0.0; var side := 1.0 if flip else side_; var base := Vector2(-base_.x, base_.y) if flip else base_
	var sm := base + Vector2(-(sm_.x - base_.x) - 2.0, sm_.y - base_.y) if flip else sm_; var so := base + Vector2(-(so_.x - base_.x) - 2.0, so_.y - base_.y) if flip else so_
	var w := String(G.state.player.weapon); var K := Looks.scale(); var hang := Player.HANG * K; var out_m := signf(sm.x - base.x + 0.01) if row != 0 else side; var out_o := signf(so.x - base.x + 0.01) if row != 0 else side
	var v := p.side_v; var lefty := p.lefty; var rest_m := sm + Vector2(0.4 * side if row == 0 else 0.0, hang) + swing(v, -stride); var rest_o := so + Vector2(-0.4 * side if row == 0 else 0.0, hang) + swing(v, stride)
	var r := {"main": rest_m, "off": rest_o, "w": PI / 2, "slide": 0.0, "by": "main", "w2": 0.0, "by2": "", "shown": true, "shown2": false, "front": row != 2, "front2": row != 2, "arm": row != 2, "arm2": row == 1, "row": 0, "long": 1.0, "long2": 1.0, "how": 0, "how2": 0, "tome": -1, "tome_at": Vector2.ZERO, "tome_front": row != 2, "hung": row != 0, "flip": flip}
	if w in ["bow", "crossbow"]: r["quiver"] = [0, 1, 2, 0, 2][v]; r["quiver_at"] = base + [Vector2(-5.0, -14.0), Vector2(7.0, -17.0), Vector2(1.0, -12.0), Vector2(-6.0, -15.0), Vector2(-1.0, -12.0)][v]
	if r.has("quiver"): r.quiver_at += sway(p)
	if sheathed:                                                      # in the shop: on your back, your hands free
		r.main = rest_m; r.off = rest_o; r.arm = row == 1 or row == 0; r.arm2 = row == 1; var sw := sway(p); var g := ground(p); var near: bool = (g[0] as Vector2).y < -0.1
		if w in ["axes", "dagger"]:
			for k in 2: var q := slung(p, "shoes" if G.zw_hand() == "meadow:5" else w, 1.0 if k == 0 else -1.0); r["w" if k == 0 else "w2"] = q[0]; r["loose_at" if k == 0 else "loose2_at"] = base + (q[1] as Vector2) + sw; r["long" if k == 0 else "long2"] = q[2]; r["front" if k == 0 else "front2"] = q[3]
			r.shown2 = true; r.by2 = "loose"
		elif w in SLUNG: var q := slung(p, w); r.w = q[0]; r["loose_at"] = base + (q[1] as Vector2) + sw; r.long = q[2]; r.front = q[3]
		elif w == "bow":                                                # across your back the other way from the quiver: its top at your left shoulder, its foot at your right hip, its belly out to your left
			var t := spot(p, -0.70, -0.24, 0.71).normalized(); var b := spot(p, -0.71, 0.0, -0.70); var n := Vector2(-t.y, t.x); n = n if n.dot(b) > 0.0 else -n
			r.w = n.angle(); r["loose_at"] = base + (spot(p, -1.0, -4.4, 13.0) + n * 1.0) * K + sw; r.by = "off"; r.front = near
			if row == 0: r.row = 5; r.w = PI / 2; r.loose_at = base + spot(p, 0.0, -5.0, 11.5) * K + sw      # side on we look along it, and it is a line down your back
		if row == 0 and w in SLUNG: r.how = 1; r.how2 = 1                      # side on we look along your back, and what lies flat on it is seen edge on
		if w == "wand": r.tome = 0 if row == 0 else 3; r.tome_at = rest_o + Vector2(0.5 * out_o, -0.5) if row != 0 else base + Vector2(-3.4, -8.0) * K + sw; r.tome_front = row != 2; r.arm2 = row != 2
		return r
	var a: Vector2 = p.atk_dir if p.state == Player.ATTACK and p.atk_t >= 0.0 else p.aim; if flip: a.x = -a.x
	var ang := a.angle(); var hurt := p.hurt_t > 0.0
	var chg := p.charge_t if p.state == Player.CHARGE and p.charge_by == "hold" else 0.0; var charging: bool = p.state == Player.CHARGE and p.charge_by == "hold"
	var atk: bool = p.state == Player.ATTACK; var wind := clampf(1.0 + p.atk_t / maxf(0.01, p.atk_wind), 0.0, 1.0) if atk and p.atk_t < 0.0 else 1.0; var drawn: bool = atk and p.atk_t < 0.0
	var rec := clampf(p.atk_t / maxf(0.01, float(p.atk[1]) + float(p.atk[2])), 0.0, 1.0) if atk and p.atk_t >= 0.0 else (1.0 if not atk else 0.0)
	var shake := sin(p.anim_t * 44.0) * 0.35 if chg >= 1.0 else 0.0; var chest := base + Vector2(0, (sm.y + so.y) * 0.5 - base.y)
	match w:
		"bow": _bow(p, r, row, side, base, sm, so, a, ang, atk, drawn, wind, rec, charging, chg, shake, chest, stride)
		"axes": _axes(p, r, row, side, base, sm, so, a, ang, atk, drawn, wind, rec, charging, chg, shake, out_m, out_o, stride)
		"cannon", "crossbow": _gun(p, r, row, side, sm, so, a, ang, atk, rec, charging, chg, shake, w, hang, stride)
		"staff": _staff(p, r, row, side, base, sm, so, a, ang, atk, drawn, wind, rec, charging, chg, shake, out_m, moving, stride)
		"wand": _wand(p, r, row, side, base, sm, so, a, ang, atk, drawn, wind, rec, charging, chg, shake, out_m, out_o, stride, rest_o)
		"dagger":
			var pair: bool = (p.state == Player.CAST and p.cast_kind in ["pounce", "dive"]) or (atk and not p.atk_full and (p.arms.snip_pose or p.row_as == 2))      # a leap, or a jab with both
			if pair: _fangs(p, r, row, side, sm, so, a, ang, drawn, wind, rec)
			else: _knives(p, r, row, side, base, sm, so, a, ang, atk, drawn, wind, charging, chg, shake, chest, out_m, out_o, stride)
	if v == 4 and not lefty and (atk or charging) and String(r.by) == "main" and cos(float(r.w)) > -0.25: r.front = true; r.arm = true      # going at a slant to the right, the hand with the weapon is the near one
	if lefty and row == 0:                                              # side on and facing left, the hand with the weapon is the far one: what is said below of the near arm goes for the other
		var was: bool = r.arm; r.arm = r.arm2; r.arm2 = was
		if String(r.by2) != "": was = r.front; r.front = r.front2; r.front2 = was
	if hurt: r.main = _to(sm, (r.main as Vector2) + Vector2(-2.0 * side, -1.0)); r.off = _to(so, (r.off as Vector2) + Vector2(-2.0 * side, -1.0))
	return r

static func _bow(p: Player, r: Dictionary, row: int, side: float, base: Vector2, sm: Vector2, so: Vector2, a: Vector2, ang: float, atk: bool, drawn: bool, wind: float, rec: float, charging: bool, chg: float, shake: float, chest: Vector2, stride: float) -> void:
	## The bow is in the left hand, held out at the end of a straight arm; the right hand has the string, and brings it back to the cheek.
	r.by = "off"; r.arm2 = row != 2; r.arm = row != 2; r.row = 5; var sees := Looks.seen(ang); var bo: Array = BOW_OUT[way(p.side_v, p.lefty)]
	var held := so + at_far(a, 11.2) + Vector2(float(bo[0]) * (-1.0 if p.lefty else 1.0), float(bo[1])); held = so + (held - so).limit_length(11.6)
	if drawn or charging or (p.state == Player.CAST and p.cast_kind == "hop"):
		var q := wind if drawn else (0.35 + 0.65 * chg if charging else 1.0); if drawn: q = q * q * (3.0 - 2.0 * q)
		var st := clampi(1 + int(q * 3.99), 1, 4); r.row = 5 + st; r.off = held + a.orthogonal() * shake; r.w = ang; r.main = _to(sm, (r.off as Vector2) - a * float(BOW_PULL[st]) * sees); r.front = row == 1; r.arm2 = row == 1; return      # (side on, the bow and the arm that holds it are on the far side of you: your face is never behind the stave)
	if atk:                                                             # loosed: the string hand flies open past the ear, then goes back over the shoulder for the next arrow
		r.off = held - a * (1.6 * (1.0 - _ease(rec * 4.0))); r.w = ang
		var ear := sm - a * 3.6 + Vector2(0, 0.6); var quiver := sm + (Vector2(-5.0 * side, -3.2) if row == 0 else Vector2(1.0 * signf(sm.x - base.x), -4.4))
		r.main = _to(sm, ear.lerp(quiver, _ease((rec - 0.25) * 1.6))); r.front = row == 1; r.arm2 = row == 1; return
	# at ease: carried low at the end of that arm, the string toward you
	var c := held(BOW_LOW, p.side_v, p.lefty); r.w = c[0]; r.row = int(c[3]); r.off = so + (c[1] as Vector2) + swing(p.side_v, stride) * 0.5; r.front = c[2]; r.arm2 = c[2]; r["free"] = p.state == Player.MOVE and not hurt_(p)
	if p.state == Player.DASH: r.off = so - at_far(a, 3.0) + Vector2(0, 4.0); r.front = false

static func _axes(p: Player, r: Dictionary, row: int, side: float, base: Vector2, sm: Vector2, so: Vector2, a: Vector2, ang: float, atk: bool, drawn: bool, wind: float, rec: float, charging: bool, chg: float, shake: float, out_m: float, out_o: float, stride: float) -> void:
	## One in each hand. The arm that throws goes up behind the head and whips over; the other waits low.
	r.by2 = "off"; r.shown = not p.arms.thrown(0); r.shown2 = not p.arms.thrown(1); r.arm2 = row != 2
	var hands := [sm, so]; var got := [Vector2.ZERO, Vector2.ZERO]; var pt := [0.0, 0.0]; var tn := [0.0, 0.0]; var both: bool = atk and not drawn and p.arms.away() >= 2 and p.arms.fought < 0.35 and p.atk_wind == 0.0
	for i in 2:
		var s: Vector2 = hands[i]; var o := side if row == 0 else (out_m if i == 0 else out_o); var sw := stride * (1.0 if i == 0 else -1.0)
		var c := held(CARRY_LOW, p.side_v, p.lefty, i == 1); var h: Vector2 = s + (c[1] as Vector2) + swing(p.side_v, -sw) * 0.8; var g: float = c[0]; var how: int = c[4]; if i == 0: r.front = c[2]; r.arm = c[2]      # carried: heads low and ahead
		else: r.front2 = c[2]; r.arm2 = c[2]
		var mine: bool = i == p.arms.hand_i or both; var ready := charging or atk or p.arms.fought < 1.2
		if ready: how = 0; h = s + Vector2.from_angle(ang) * 4.2 + Vector2(0, 3.8); g = ang - side * 0.30 if row == 0 else (ang - 0.5 * o if row == 1 else ang + 0.5 * o)
		if (charging or drawn) and mine:                                    # back and up, the head hanging behind
			var q := chg if charging else wind; q = _ease(q); var lift := side if row == 0 else (-o if row == 1 else o)
			var up := ang - lift * lerpf(0.7, 2.25, q); if row != 0: up = -PI / 2 + 0.5 * o * (1.0 if row == 1 else -1.0) * (1.0 if row == 1 else -1.0)
			h = s + Vector2.from_angle(up) * lerpf(5.0, 8.4, q) + Vector2(shake, 0); g = up - lift * lerpf(0.2, 1.1 if row == 0 else 0.45, q); tn[i] = lift if row == 0 else 0.0
		elif atk and not drawn and mine:                                     # over and through; the hand is empty and stays out a moment
			var e := _ease(rec * 3.2); var lift2 := side if row == 0 else (-o if row == 1 else o); var way := ang + lift2 * lerpf(-1.3, 0.55, e); h = s + Vector2.from_angle(way) * lerpf(8.8, 6.4, clampf(rec * 1.4 - 0.4, 0.0, 1.0)); g = ang; tn[i] = lift2
		for f in p.arms.flying:                                               # one coming home: the hand goes out to meet it
			if int(f[1]) == i and is_instance_valid(f[0]) and f[0].phase == 2 and f[0].position.distance_to(p.position) < 58.0 and not (mine and (drawn or charging)):
				var to: Vector2 = f[0].position - (p.position + s)
				if (row == 0 and p.aim.x < 0.0) or p.over: to.x = -to.x
				h = s + to.normalized() * 8.0; g = to.angle(); how = 0
		got[i] = _to(s, h); pt[i] = g; r["how" if i == 0 else "how2"] = how if p.state != Player.DASH else 0; r["long" if i == 0 else "long2"] = float(c[3]) if not ready else (1.0 if (charging or drawn) and mine else Looks.seen(g, 0.0 if row == 0 else 1.0))
	if p.state == Player.DASH: for i in 2: got[i] = (hands[i] as Vector2) - a * 4.5 + Vector2(0, 3.0); pt[i] = ang + PI
	r.main = got[0]; r.off = got[1]; r.w = pt[0]; r.w2 = pt[1]; r["turn"] = tn[0]; r["turn2"] = tn[1]
	if (charging or atk or p.arms.fought < 1.2) and row != 0: r.front = row == 1; r.front2 = row == 1; r.arm = row == 1; r.arm2 = row == 1
	if row == 0: r.front = cos(float(r.w)) * side > -0.45; r.front2 = false if not (atk or charging) else cos(float(r.w2)) * side > -0.45; r.arm = true; r.arm2 = r.front2

static func _gun(p: Player, r: Dictionary, row: int, side: float, sm: Vector2, so: Vector2, a: Vector2, ang: float, atk: bool, rec: float, charging: bool, chg: float, shake: float, w: String, hang: float, stride: float) -> void:
	## Stock to the shoulder, the other hand under the barrel. A shot kicks it up and back; then it is tipped up and loaded again.
	var grab := 6.0 if w == "crossbow" else 6.6; var up: bool = atk or charging or (p.state == Player.CHARGE) or p.arms.kick_t > 0.0 or p.reload > 0.0 or p.arms.fought < 1.1 or p.state == Player.CHANNEL
	r.arm2 = row != 2
	if p.state == Player.DASH: r.main = sm - a * 2.0 + Vector2(0, 2.0); r.w = ang + 0.3 * side; r.off = _to(so, (r.main as Vector2) + Vector2.from_angle(float(r.w)) * grab); return
	if not up:                                                        # slung low across the body, muzzle to the ground ahead
		var c := held(ACROSS, p.side_v, p.lefty); r.main = sm + (c[1] as Vector2) + Vector2(0, absf(stride) * 0.4); r.w = c[0]
		r.long = c[3]; r.off = _to(so, (r.main as Vector2) + Vector2.from_angle(float(r.w)) * grab * float(r.long)); r.front = c[2]; r.arm = c[2]; r.arm2 = c[2] and row != 0; return
	var kick := _ease(p.arms.kick_t) * _ease((1.0 - p.arms.kick_t) * 4.0) * p.arms.kick_big; var lean := -side * 0.42 * kick if row == 0 else 0.0
	var from := sm if row == 0 else (Vector2(sm.x * 0.45, sm.y) if p.side_v != 2 else sm + Vector2(2.6, 2.0))            # (facing us, held in to the middle of you; facing away, out past your shoulder, or your head would hide it)
	var h := from + at_far(a, 5.0 - 0.8 * chg - 3.2 * kick) + Vector2(0, [0.4, 2.4, -1.6][row]) + Vector2(0, -1.2 * kick) + a.orthogonal() * shake; var g := ang + lean; r.long = Looks.seen(ang)
	if p.reload > 0.0 and not charging:                                 # loading: the muzzle comes up, the off hand goes from the belt to the mouth of it, and down again
		var q := clampf(1.0 - p.reload / maxf(0.05, p.reload_all), 0.0, 1.0); var tip := _ease((q - 0.10) * 4.5) * (1.0 - _ease((q - 0.78) * 4.6)); var rest_g := (-PI / 2 + 0.98 * side) if row == 0 else (-PI / 2 - 0.42 * signf(-sm.x + 0.01))
		if w == "crossbow": rest_g = (0.62 * side if side > 0.0 else PI + 0.62 * side) if row == 0 else (PI / 2 if row == 1 else -PI / 2)      # a crossbow is spanned: nose down, the string hauled back
		g = lerp_angle(g, rest_g, tip); h = h.lerp(sm + Vector2(3.4 * side if row == 0 else 1.2 * signf(sm.x), 4.6), tip)
		var work := clampf((q - 0.16) / 0.58, 0.0, 1.0); var u := 0.0
		if w == "crossbow": u = lerpf(10.0, 2.0, _ease(fposmod(work * 1.0, 1.0)))
		else: u = 13.5 - 5.0 * absf(sin(work * PI * 2.0)) if work > 0.0 else 6.6
		r.long = lerpf(float(r.long), 1.0, tip); var at := h + Vector2.from_angle(g) * u * float(r.long); if q < 0.16: at = so + Vector2(-0.5 * side, hang * 0.7)      # to the belt first
		r.main = _to(sm, h); r.w = g; r.off = _to(so, at); r.front = row != 2; return
	r.main = _to(sm, h); r.w = g; r.off = _to(so, (r.main as Vector2) + Vector2.from_angle(g) * grab * float(r.long)); r.front = row != 2

static func _staff(p: Player, r: Dictionary, row: int, side: float, base: Vector2, sm: Vector2, so: Vector2, a: Vector2, ang: float, atk: bool, drawn: bool, wind: float, rec: float, charging: bool, chg: float, shake: float, out_m: float, moving: bool, stride: float) -> void:
	## Walking, it is a walking staff: upright beside you, planted with the stride. 1.13.0: it is cast with the way one is: gripped in one fist below its head, foot
	## to the ground, head up. A cast tips the head over toward the enemy, out of an arm that goes forward with it; the second comes back the other way with the
	## staff pushed out upright; the third, and the charged one, take both hands: lifted, and its foot struck on the ground. (It used to be driven through
	## like a spear, across your own neck.)
	var ready: bool = p.arms.fought < 1.0 or p.state == Player.CHARGE; r.arm2 = row != 2; r.hung = false; var up := -PI / 2; var way := side if row == 0 else (-out_m if row == 1 else out_m)
	var c := held(UPRIGHT, p.side_v, p.lefty); var stand: Vector2 = sm + (c[1] as Vector2); var tilt := 0.06 * way; r.slide = -5.6
	if atk or charging:
		var third: bool = p.arms.step == 2 or charging or p.charged; var alt: bool = p.arms.hand_i == 1; var e := _ease(rec * 3.4); var back := clampf(rec * 1.7 - 0.7, 0.0, 1.0)
		if third:
			var q := _ease(chg * 1.25) if charging else (_ease(wind) if drawn else 1.0 - _ease(rec * 5.0)); var hit := 0.0 if (charging or drawn) else _ease(rec * 5.0) * (1.0 - back)
			var mid := (sm + Vector2(6.4 * side, 0.0)) if row == 0 else sm + Vector2(2.6 * out_m, 1.0 if row == 1 else 0.0)      # (facing us or away it stays on its own side: across the middle it stood before your face)
			r.main = mid + Vector2(shake, 2.2 - 8.0 * q + 1.6 * hit); r.w = up + tilt - 0.10 * way * q + 0.16 * way * hit; r.slide = -3.0
			r.off = (r.main as Vector2) - Vector2.from_angle(float(r.w)) * 4.6 if row == 0 else so + Vector2(-2.6 * out_m, 3.6 - 6.5 * q); r.arm2 = row != 2 if row != 0 else true      # (side on, both hands; else the other goes up with it, open)
		else:
			# 1.29.1: tipped toward the enemy, whichever way that is: across the screen it leans over; toward us or away it is seen end on. (From the front it leaned across your face.)
			var more := 0.40 * maxf(0.0, absf(a.y) - 0.3); var f0 := -0.62 if not alt else 0.22; var f1 := (0.98 if not alt else 0.50) + more * (1.0 if not alt else 1.6)
			var h0 := sm + (Vector2((3.2 if not alt else 2.0) * side, -0.6 if not alt else 2.6) if row == 0 else Vector2(3.4 * out_m, 0.0 if row == 1 else 1.4)); var h1 := sm + (Vector2((9.2 if not alt else 9.8) * side, 1.0 + 2.0 * a.y) if row == 0 else Vector2(1.8 * out_m, 1.4) + at_far(a, 6.4))
			var by := lerpf(0.0, f0, _ease(wind)) if drawn else lerpf(lerpf(f0, f1, e), 0.0, back); var ti := tipped(a, by)
			r.main = stand.lerp(h0, _ease(wind)) if drawn else h0.lerp(h1, e).lerp(stand, back); r.w = ti[0]; r.long = ti[1]
			r.slide = -2.6; r.off = so + (Vector2((-3.6 + 1.4 * e) * side, 4.4) if row == 0 else Vector2(3.2 * -out_m, 3.8)); r.arm2 = row == 1
		r.main = _to(sm, r.main); r.off = _to(so, r.off); r.front = row != 2; r.arm = row != 2
		if row == 1 and float(r.long) > 0.70 and not third: r.front = c[2] and p.side_v == 1      # (on its way over it passes behind your head, not across your face)
		return
	var plant := absf(stride) * 1.2 if moving else 0.0
	r.main = stand + swing(p.side_v, stride) * 0.6 + Vector2(0, -plant); r.w = c[0]; r.front = c[2]; r.arm = c[2]; r.slide = -3.4 - float((c[1] as Vector2).y) + float(FOOT[way(p.side_v, p.lefty)]); r.hung = row != 0      # (its foot is on the ground, however high the hand has it)
	if row == 0: r.arm = true; r.arm2 = false; r.w = float(c[0]) + 0.05 * side * stride      # (the near arm and the far one: `of` turns that round for facing left)
	if ready and row == 0: r.main = stand + Vector2(0.4 * side, -0.6 - plant); r.w = up + 0.20 * side; r.slide = -4.0
	r["free"] = p.state == Player.MOVE and not hurt_(p)
	if p.state == Player.DASH: r.main = sm - a * 3.0 + Vector2(0, 2.5); r.w = ang + PI + 0.25 * side; r.slide = 0.0; r.front = false; r.arm = false
	if p.state == Player.CHANNEL: r.main = sm + Vector2(3.0 * side, -5.0); r.w = up; r.slide = 2.0

static func _wand(p: Player, r: Dictionary, row: int, side: float, base: Vector2, sm: Vector2, so: Vector2, a: Vector2, ang: float, atk: bool, drawn: bool, wind: float, rec: float, charging: bool, chg: float, shake: float, out_m: float, out_o: float, stride: float, rest_o: Vector2) -> void:
	## The wand is flicked, a little up and then a little down; the tome lies open on the other hand while there is anything to fight, and shut at your side when not.
	var gather: bool = p.state == Player.CHARGE and not charging; var open: bool = atk or charging or gather or p.arms.fought < 2.6; var way := side if row == 0 else out_m
	var c := held(CARRY, p.side_v, p.lefty); r.main = sm + (c[1] as Vector2) + swing(p.side_v, -stride) * 0.7; r.w = c[0]
	r.long = c[3]; r.how = c[4] if not open and p.state != Player.DASH else 0; var side_way := Vector2(6.0 * out_m, 3.0) if p.side_v == 2 else (Vector2(-1.6, 1.2) if p.side_v == 3 and not p.lefty else Vector2.ZERO)      # (facing away: out past your head)
	if open and not atk: r.main = sm + at_far(a, 4.6) + Vector2(0, 2.2) + side_way; r.w = ang - way * 0.35
	if atk:
		var alt := 1.0 if p.arms.hand_i == 0 else -1.0; var back := ang - way * 1.15 * alt
		if drawn: var q := _ease(wind); r.main = sm + at_far(Vector2.from_angle(lerp_angle(ang, back, q * 0.7)), lerpf(5.0, 5.6, q)) + side_way; r.w = lerp_angle(ang, back, q)
		else: var e := _ease(rec * 3.4); r.main = sm + at_far(Vector2.from_angle(lerp_angle(back, ang, e)), lerpf(9.2, 6.6, clampf(rec * 1.5 - 0.5, 0.0, 1.0))) + side_way; r.w = lerp_angle(back, ang + way * 0.22 * alt * (1.0 - rec), e)
	elif charging: r.main = sm + at_far(a, lerpf(5.0, 2.8, _ease(chg))) + Vector2(0, -1.0) + side_way + a.orthogonal() * shake; r.w = ang
	elif gather: var tu := p.anim_t * 7.0; r.main = sm + Vector2((3.4 if row == 0 else 0.0) * side + cos(tu) * 2.0, -5.6 + sin(tu) * 1.6); r.w = -PI / 2 + cos(tu) * 0.5
	if open and not gather: r.long = Looks.seen(float(r.w), 0.0 if row == 0 else 1.0)
	if p.state == Player.DASH: r.main = sm - at_far(a, 4.5) + Vector2(0, 2.0); r.w = ang + PI; r.long = Looks.seen(ang)
	r.main = _to(sm, r.main); r.front = row != 2 if row != 0 else cos(float(r.w)) * side > -0.5 or gather
	if not open: r.front = c[2]; r.arm = c[2] if row != 0 else true
	elif row == 2 and (p.side_v == 2 or not p.lefty): r.front = true; r.arm = true      # (held out past your shoulder, or in the near hand)
	elif p.lefty and row == 0: r.front = false                         # (the far hand)
	if p.state == Player.DASH: r.front = false
	if open and p.state != Player.DASH:
		var turn: bool = gather or atk or chg > 0.0; var beat := int(p.anim_t * (9.0 if turn else 1.3)) % 3 == 0
		if row == 0: r.off = so + Vector2(6.6 * side, 4.6 + 0.4 * sin(p.anim_t * 3.0)); r.tome = 2 if beat else 1; r.tome_at = (r.off as Vector2) + Vector2(1.6 * side, -2.4); r.arm2 = true; r.tome_front = true
		elif row == 1: r.off = so + Vector2(-0.4 * out_o if p.side_v == 1 or p.lefty else 4.6, 5.0); r.tome = 4; r.tome_at = (r.off as Vector2) + Vector2(0, -1.6); r.arm2 = true; r.tome_front = true
		else: r.off = so + Vector2(1.8 * out_o, 3.6); r.tome = 5; r.tome_at = (r.off as Vector2) + Vector2(0.6 * out_o, -2.0); r.arm2 = false; r.tome_front = false
	else:                                                             # shut, under the arm
		r.off = rest_o + (Vector2(1.4 * side, -1.2) if row == 0 else Vector2(0.4 * out_o, -0.6)); r.tome = 0 if row == 0 else 3; r.tome_at = (r.off as Vector2) + (Vector2(0.6 * side, -1.6) if row == 0 else Vector2((2.6 if p.side_v == 3 and not p.lefty else 0.6) * out_o, 0.6)); r.tome_front = (row == 1 and p.side_v != 3) or p.lefty; r.arm2 = r.tome_front if row != 0 else false

static func _knives(p: Player, r: Dictionary, row: int, side: float, base: Vector2, sm: Vector2, so: Vector2, a: Vector2, ang: float, atk: bool, drawn: bool, wind: float, charging: bool, chg: float, shake: float, chest: Vector2, out_m: float, out_o: float, stride: float) -> void:
	## 1.13.0: a knife in each hand, and both at work. One hand cuts right across, from wide on its own side to past the other shoulder, while the other is
	## drawn back to its hip ready for the next; the last blow of the combo is a slash with both, one just behind the other. Between fights they hang low at your sides.
	## (Until now a "cut" was a short poke of one hand, and the other never moved.)
	r.by2 = "off"; r.shown2 = true; r.arm = row != 2; r.arm2 = row != 2; r.hung = false; var S := [sm, so]; var O := [out_m, out_o]; var H := [Vector2.ZERO, Vector2.ZERO]; var G2 := [0.0, 0.0]; var T := [0.0, 0.0]
	var ready: bool = p.arms.fought < 1.6 or charging; var low := [false, false]
	for i in 2:
		var s: Vector2 = S[i]; var o: float = side if row == 0 else float(O[i]); var sw := stride * (1.0 if i == 0 else -1.0)
		if ready:                                                         # on guard: low, one ahead of the other, both points up at the foe
			if row == 0: H[i] = s + Vector2((6.4 if i == 1 else 3.6) * side, 3.6 + (0.0 if i == 1 else 0.8)); G2[i] = ang - side * (0.55 if i == 1 else 0.30)
			else: H[i] = s + at_far(a, 4.4) + Vector2(1.6 * o, 3.4 if row == 1 else 2.4); G2[i] = ang - (0.55 if row == 1 else -0.55) * o * 1.0
		else:
			var c := held(CARRY, p.side_v, p.lefty, i == 1); H[i] = s + (c[1] as Vector2) + swing(p.side_v, -sw) * 0.9; G2[i] = float(c[0]) + ((0.2 if c[2] else -0.2) if p.side_v == 3 else 0.0); low[i] = c[2]      # (coming at a slant, the two spread a little, or they lie in one line like one long blade)
	if charging:                                                         # coiled to spring: both drawn back and low, the points trailing
		var q := _ease(chg * 1.3)
		for i in 2:
			var s: Vector2 = S[i]; var o: float = side if row == 0 else float(O[i]); var back := s + (Vector2(-5.6 * side, 4.6 - 1.6 * i) if row == 0 else -a * 1.5 + Vector2(5.6 * o, 3.2)); H[i] = (H[i] as Vector2).lerp(back, q) + Vector2(shake, 0)
			G2[i] = lerp_angle(float(G2[i]), (PI - 0.55 * side - (0.35 * i) if side > 0.0 else 0.55 + 0.35 * i) if row == 0 else (PI / 2 - 1.05 * o if row == 1 else -PI / 2 + 1.05 * o), q)
	elif p.state == Player.STANCE:                                       # the parry: snapped up into a cross before you, for as long as it can turn a blow; then lowered
		var up := _ease(p.stance_t * 14.0); var down := clampf((p.stance_t - 0.34) / 0.16, 0.0, 1.0); var mid := (chest + a * 9.4 + Vector2(0, 1.4)) if row == 0 else chest + a * 5.6 + Vector2(0, -0.6)
		for i in 2:
			var s: Vector2 = S[i]; var sd := 1.0 if i == 0 else -1.0; var os := signf((s.x - base.x) + 0.01); var h := mid + Vector2(-2.6 * sd * side, 0.8 * sd) if row == 0 else (mid + Vector2(os * 3.2, 2.0) if row == 1 else s + Vector2(os * 4.4, -3.6)); var g := (-PI / 2 + (0.60 if i == 0 else -0.42) * side) if row == 0 else -PI / 2 - (0.80 if row == 1 else -0.35) * os      # (from behind, one up at each side of your head: crossed they would be hidden)
			H[i] = (H[i] as Vector2).lerp(h, up * (1.0 - down)); G2[i] = lerp_angle(float(G2[i]), g, up * (1.0 - down))
	elif p.darting():               # through them: one blade out ahead, one trailing
		var d := (Vector2(absf(p.cast_dir.x), p.cast_dir.y) if row == 0 else p.cast_dir).angle()
		H[0] = sm + Vector2.from_angle(d - 0.35 * side) * 9.0; G2[0] = d + 0.5 * side; H[1] = so + Vector2.from_angle(d + PI - 0.5 * side) * 8.0; G2[1] = d + PI - 0.9 * side; T = [side, side]
	elif p.state == Player.DASH: for i in 2: H[i] = (S[i] as Vector2) - a * 5.0 + Vector2(0, 2.6 + i); G2[i] = ang + PI + 0.25
	elif atk:
		var sgn := signf(p.swing_to - p.swing_from) * (-1.0 if r.flip else 1.0); var half := maxf(absf(p.swing_to), 0.95); var both: bool = not p.atk_full and (p.arms.snip or p.chain_both or p.row_as == 3 or (p.combo == 0 and not p.atk_dash and not p.charged))      # 1.13.1: both together go the same way, one just behind the other: a double slash, never a pair of scissors
		var sw_t := maxf(0.01, float(p.atk[1])); var k := clampf(p.atk_t / sw_t, 0.0, 1.0) if not drawn else 0.0; var e := 1.0 - pow(1.0 - k, 2.6); var rk := clampf((p.atk_t - sw_t) / maxf(0.01, float(p.atk[2])), 0.0, 1.0) if not drawn else 0.0
		for i in 2:
			var s: Vector2 = S[i]; var mine: bool = both or i == (0 if p.combo % 2 == 1 else 1); var dir := sgn
			if p.atk_full: H[i] = s + Vector2.from_angle(ang + (0.0 if i == 0 else PI)) * 9.0; G2[i] = ang + (0.0 if i == 0 else PI); T[i] = dir; continue
			if mine:
				var from := -dir * (half + 0.75); var to := dir * (half + 0.30); var off := lerpf(-dir * half * 0.4, from, _ease(wind)) if drawn else lerpf(from, to, e)
				var lag := -dir * 0.95 * _ease(wind) if drawn else lerpf(-dir * 0.95, dir * 0.55, e); if rk > 0.0: off = lerpf(to, dir * 0.45, rk * rk); lag = lerpf(dir * 0.55, 0.0, rk)
				var far := lerpf(5.0, 7.4, _ease(wind)) if drawn else (lerpf(7.4, 10.6, sin(minf(1.0, k * 1.25) * PI * 0.5)) if rk <= 0.0 else lerpf(10.6, 6.2, rk))
				var late := -dir * 0.34 * (1.0 if both and i == 1 else 0.0)
				H[i] = s.lerp(chest, 0.25 if not both else 0.55) + Vector2.from_angle(ang + off + late) * (far - (1.6 if both and i == 1 else 0.0)) + Vector2(0, 0.6 + (2.2 if both and i == 1 else 0.0)); G2[i] = ang + off + late + lag; T[i] = dir
			else:                                                          # the other hand swings back as this one goes, and is ready
				var pull := _ease(wind) * 0.4 if drawn else lerpf(0.4, 1.0, e) * (1.0 - rk)
				H[i] = (H[i] as Vector2).lerp(s + (Vector2(-4.4 * side, 3.8) if row == 0 else Vector2(4.4 * float(O[i]), 3.6) - a * 1.5), pull); G2[i] = lerp_angle(float(G2[i]), ang - sgn * 0.5 if row == 0 else ang + float(O[i]) * (-0.9 if row == 1 else 0.9), pull)
	r.main = _to(sm, H[0]); r.off = _to(so, H[1]); r.w = G2[0]; r.w2 = G2[1]; r["turn"] = T[0]; r["turn2"] = T[1]
	var lie := 0.0 if p.state == Player.STANCE or row == 0 else (1.0 if not atk else 0.8)      # (facing us or away, level: the points are toward us)
	for i in 2: var idle: bool = not ready and p.state == Player.MOVE; var c := held(CARRY, p.side_v, p.lefty, i == 1); r["long" if i == 0 else "long2"] = float(c[3]) if idle else Looks.seen(float(G2[i]), lie); r["how" if i == 0 else "how2"] = int(c[4]) if idle else 0
	if row == 0: r.front = true; r.arm = true; r.front2 = atk and not drawn and (p.combo % 2 == 0) or p.state == Player.STANCE; r.arm2 = r.front2
	elif row == 1: r.front = true; r.front2 = true
	else: var show: bool = atk or p.state == Player.STANCE; r.front = false; r.front2 = false; r.arm = false; r.arm2 = false; if show and sin(ang) > -0.3: r.front = true; r.front2 = true
	if row != 0 and not ready and p.state == Player.MOVE: r.front = low[0]; r.arm = low[0]; r.front2 = low[1]; r.arm2 = low[1]; r.hung = true

static func _fangs(p: Player, r: Dictionary, row: int, side: float, sm: Vector2, so: Vector2, a: Vector2, ang: float, drawn: bool, wind: float, rec: float) -> void:
	## Both daggers at once: driven straight out side by side; or, in a leap, both raised and driven down.
	r.by2 = "off"; r.shown2 = true; r.arm2 = row != 2; var mid := (sm + so) * 0.5
	if p.state == Player.CAST:
		var k := clampf(1.0 - p.cast_t / maxf(0.01, p.cast_len), 0.0, 1.0); var e := _ease((k - 0.55) * 2.4); var d := (Vector2(absf(p.cast_dir.x), p.cast_dir.y) if row == 0 else p.cast_dir).angle(); var lift := side if row == 0 else 1.0
		for i in 2:
			var s: Vector2 = [sm, so][i]; var o := 1.0 if i == 0 else -1.0; var up := -PI / 2 + (0.35 * side if row == 0 else 0.45 * signf(s.x - mid.x + 0.01)); var h := s + Vector2.from_angle(lerp_angle(up, d + 0.35 * o, e)) * 8.8; var g := lerp_angle(up - 0.8 * lift, d + 0.12 * o, e)
			if i == 0: r.main = _to(s, h); r.w = g
			else: r.off = _to(s, h); r.w2 = g
	else:
		# 1.13.1: a jab: both points drawn back to the ribs and driven straight out, side by side. (They used to swing apart and snap shut.)
		var out := lerpf(5.4, 1.2, _ease(wind)) if drawn else lerpf(1.2, 10.4, _ease(rec * 5.0)) if rec < 0.45 else lerpf(10.4, 5.4, clampf((rec - 0.45) * 2.2, 0.0, 1.0))
		for i in 2:
			var s: Vector2 = [sm, so][i]; var o := signf((s - mid).dot(Vector2.from_angle(ang).orthogonal()) + 0.001 * (1.0 if i == 1 else -1.0))      # (each on its own shoulder's side)
			var gap := Vector2.from_angle(ang).orthogonal() * o * (2.4 if row == 0 else 3.4); var h := s.lerp(mid, 0.7) + Vector2.from_angle(ang) * (out - (1.4 if i == 1 else 0.0)) + gap + Vector2(0, 1.4); var g := ang + 0.10 * o * (1.0 - clampf(out / 10.0, 0.0, 1.0))
			if i == 0: r.main = _to(s, h); r.w = g
			else: r.off = _to(s, h); r.w2 = g
	r.front = row != 2 if row != 0 else cos(float(r.w)) * side > -0.4; r.front2 = row != 2 if row != 0 else cos(float(r.w2)) * side > -0.4
	if row != 0 and p.state != Player.CAST: r.long = Looks.seen(float(r.w)); r.long2 = Looks.seen(float(r.w2))
