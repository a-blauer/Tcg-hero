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

static func takes(p: Player) -> bool:
	if p.tool != "": return false
	var w := String(G.state.player.weapon)
	if w in Arsenal.SHOOTS: return true
	if w == "dagger": return (p.state == Player.CAST and p.cast_kind == "pounce") or (p.state == Player.ATTACK and (p.arms.snip or p.chain_both or (String(p.wdef().get("hold", "")) == "shears" and p.face == Vector2.ZERO)))
	return false

static func _ease(k: float) -> float: k = clampf(k, 0.0, 1.0); return 1.0 - pow(1.0 - k, 3.0)
static func _to(s: Vector2, h: Vector2) -> Vector2: return s + (h - s).limit_length(LONG)      # no arm is longer than an arm

static func of(p: Player, row: int, side_: float, base_: Vector2, sm_: Vector2, so_: Vector2, stride: float, sheathed: bool, moving: bool) -> Dictionary:
	## Facing left, the pose is worked out as if you faced right and then turned over whole ("flip"), so that both sides are the same to the pixel: Player._stand.
	var flip: bool = row == 0 and side_ < 0.0; var side := 1.0 if flip else side_; var base := Vector2(-base_.x, base_.y) if flip else base_
	var sm := base + Vector2(-(sm_.x - base_.x) - 2.0, sm_.y - base_.y) if flip else sm_; var so := base + Vector2(-(so_.x - base_.x) - 2.0, so_.y - base_.y) if flip else so_
	var w := String(G.state.player.weapon); var K := Looks.scale(); var hang := Player.HANG * K; var out_m := signf(sm.x - base.x + 0.01) if row != 0 else side; var out_o := signf(so.x - base.x + 0.01) if row != 0 else side
	var rest_m := sm + (Vector2(0.4 * side - stride * 2.0 * side, hang) if row == 0 else Vector2(0, hang - stride * 0.9)); var rest_o := so + (Vector2(-0.4 * side + stride * 2.0 * side, hang) if row == 0 else Vector2(0, hang + stride * 0.9))
	var r := {"main": rest_m, "off": rest_o, "w": PI / 2, "slide": 0.0, "by": "main", "w2": 0.0, "by2": "", "shown": true, "shown2": false, "front": row != 2, "front2": row != 2, "arm": row != 2, "arm2": row == 1, "row": 0, "tome": -1, "tome_at": Vector2.ZERO, "tome_front": row != 2, "hung": row != 0, "flip": flip}
	if w in ["bow", "crossbow"]: r["quiver"] = [0, 1, 2][row]; r["quiver_at"] = base + [Vector2(-5.0, -14.0), Vector2(-7.0 * signf(so.x - base.x + 0.01) * -1.0, -17.0), Vector2(1.0, -12.0)][row]
	if sheathed:                                                      # in the shop: on your back, your hands free
		var bs := side if row == 0 else (1.0 if row == 1 else -1.0); r.main = rest_m; r.off = rest_o; r.arm = row == 1 or row == 0; r.arm2 = row == 1; r.front = row == 2; r["loose_at"] = base + Vector2(-2.0 * bs, -12.0) * K; r.w = -PI / 2 - 0.55 * bs
		if w in ["cannon", "crossbow"] and row == 0: r["loose_at"] = base + Vector2(-4.6 * bs, -10.0) * K
		if w == "bow": r["loose_at"] = base + Vector2(-5.6 * bs, -11.0) * K; r.w = 0.55 * bs if bs < 0.0 else PI - 0.55
		if w in ["axes", "dagger"]: r["loose2_at"] = base + Vector2(2.0 * bs, -12.0) * K; r.w2 = -PI / 2 + 0.55 * bs; r.shown2 = true; r.front2 = row == 2; r.by2 = "loose"
		if w == "axes": r["loose_at"] = base + Vector2(-4.4 * bs, -5.0) * K; r["loose2_at"] = base + Vector2((-1.4 if row == 0 else 4.0) * bs, -5.0) * K; r.w = -PI / 2 - 0.30 * bs; r.w2 = -PI / 2 + (-0.10 if row == 0 else 0.30) * bs; r["turned"] = true      # through the belt behind you
		if w == "staff": r.slide = 4.0
		if w == "wand": r["loose_at"] = base + Vector2(-3.0 * bs, -8.0) * K; r.tome = 0 if row == 0 else 3; r.tome_at = rest_o + Vector2(0.5 * out_o, -0.5) if row != 0 else base + Vector2(-3.4, -8.0) * K; r.tome_front = row != 2; r.arm2 = row != 2
		return r
	var a: Vector2 = p.atk_dir if p.state == Player.ATTACK and p.atk_t >= 0.0 else p.aim; if flip: a.x = -a.x
	var ang := a.angle(); var hurt := p.hurt_t > 0.0
	var chg := p.charge_t if p.state == Player.CHARGE and p.charge_by == "hold" else 0.0; var charging: bool = p.state == Player.CHARGE and p.charge_by == "hold"
	var atk: bool = p.state == Player.ATTACK; var wind := clampf(1.0 + p.atk_t / maxf(0.01, p.atk_wind), 0.0, 1.0) if atk and p.atk_t < 0.0 else 1.0; var drawn: bool = atk and p.atk_t < 0.0
	var rec := clampf(p.atk_t / maxf(0.01, float(p.atk[1]) + float(p.atk[2])), 0.0, 1.0) if atk and p.atk_t >= 0.0 else (1.0 if not atk else 0.0)
	var shake := sin(p.anim_t * 44.0) * 0.35 if chg >= 1.0 else 0.0; var chest := base + Vector2(0, (sm.y + so.y) * 0.5 - base.y)
	match w:
		"bow": _bow(p, r, row, side, base, sm, so, a, ang, atk, drawn, wind, rec, charging, chg, shake, chest, out_o, hang, stride)
		"axes": _axes(p, r, row, side, base, sm, so, a, ang, atk, drawn, wind, rec, charging, chg, shake, out_m, out_o, hang, stride)
		"cannon", "crossbow": _gun(p, r, row, side, sm, so, a, ang, atk, rec, charging, chg, shake, w, hang, stride)
		"staff": _staff(p, r, row, side, base, sm, so, a, ang, atk, drawn, wind, rec, charging, chg, shake, out_m, moving, stride)
		"wand": _wand(p, r, row, side, base, sm, so, a, ang, atk, drawn, wind, rec, charging, chg, shake, out_m, out_o, hang, stride, rest_o)
		"dagger": _fangs(p, r, row, side, sm, so, a, ang, drawn, wind, rec)
	if hurt: r.main = _to(sm, (r.main as Vector2) + Vector2(-2.0 * side, -1.0)); r.off = _to(so, (r.off as Vector2) + Vector2(-2.0 * side, -1.0))
	return r

static func _bow(p: Player, r: Dictionary, row: int, side: float, base: Vector2, sm: Vector2, so: Vector2, a: Vector2, ang: float, atk: bool, drawn: bool, wind: float, rec: float, charging: bool, chg: float, shake: float, chest: Vector2, out_o: float, hang: float, stride: float) -> void:
	## The bow is in the far hand, held out at the end of a straight arm; the near hand has the string, and brings it back to the cheek.
	r.by = "off"; r.arm2 = row != 2; r.arm = row != 2
	var held: Vector2 = (so if row == 0 else chest) + a * (11.4 if row == 0 else 9.4) + Vector2(0, 0.6 if row == 0 else (1.4 if row == 1 else -1.0)); held = so + (held - so).limit_length(11.6)
	if drawn or charging or (p.state == Player.CAST and p.cast_kind == "hop"):
		var q := wind if drawn else (0.35 + 0.65 * chg if charging else 1.0); if drawn: q = q * q * (3.0 - 2.0 * q)
		r.row = clampi(1 + int(q * 3.99), 1, 4); r.off = held + a.orthogonal() * shake; r.w = ang; r.main = _to(sm, (r.off as Vector2) - a * float(BOW_PULL[r.row])); r.front = row == 1; r.arm2 = row == 1; return      # (side on, the bow and the arm that holds it are on the far side of you: your face is never behind the stave)
	if atk:                                                             # loosed: the string hand flies open past the ear, then goes back over the shoulder for the next arrow
		r.off = held - a * (1.6 * (1.0 - _ease(rec * 4.0))); r.w = ang; r.row = 0
		var ear := sm - a * 3.6 + Vector2(0, 0.6); var quiver := sm + (Vector2(-5.0 * side, -3.2) if row == 0 else Vector2(1.0 * signf(sm.x - base.x), -4.4))
		r.main = _to(sm, ear.lerp(quiver, _ease((rec - 0.25) * 1.6))); r.front = row == 1; r.arm2 = row == 1; return
	# at ease: carried low at the end of the far arm, upright, the string toward you
	if row == 0: r.off = so + Vector2(4.6 * side + stride * 0.8 * side, hang - 0.6); r.w = 0.95 if side > 0.0 else PI - 0.95; r.front = true; r.arm2 = true
	else: r.off = so + Vector2(1.6 * out_o, hang - 0.2 + stride * 0.6); r.w = 0.80 if out_o > 0.0 else PI - 0.80; r.front = row == 1; r.arm2 = row == 1
	if p.state == Player.DASH: r.off = so + Vector2(-3.0 * side, 3.0); r.front = false

static func _axes(p: Player, r: Dictionary, row: int, side: float, base: Vector2, sm: Vector2, so: Vector2, a: Vector2, ang: float, atk: bool, drawn: bool, wind: float, rec: float, charging: bool, chg: float, shake: float, out_m: float, out_o: float, hang: float, stride: float) -> void:
	## One in each hand. The arm that throws goes up behind the head and whips over; the other waits low.
	r.by2 = "off"; r.shown = not p.arms.thrown(0); r.shown2 = not p.arms.thrown(1); r.arm2 = row != 2
	var hands := [sm, so]; var got := [Vector2.ZERO, Vector2.ZERO]; var pt := [0.0, 0.0]; var both: bool = atk and not drawn and p.arms.away() >= 2 and p.arms.fought < 0.35 and p.atk_wind == 0.0
	for i in 2:
		var s: Vector2 = hands[i]; var o := side if row == 0 else (out_m if i == 0 else out_o); var sw := stride * (1.0 if i == 0 else -1.0)
		var h := s + (Vector2((1.0 if i == 0 else 2.6) * side - sw * 1.4 * side, hang - 0.4) if row == 0 else Vector2(0.6 * o, hang - 0.4 - sw * 0.7)); var g := (PI / 2 - 0.95 * side) if row == 0 else PI / 2 - 0.35 * o      # carried: heads low and ahead
		var mine: bool = i == p.arms.hand_i or both; var ready := charging or atk or p.arms.fought < 1.2
		if ready: h = s + Vector2.from_angle(ang) * 4.2 + Vector2(0, 3.8); g = ang - side * 0.30 if row == 0 else (ang - 0.5 * o if row == 1 else ang + 0.5 * o)
		if (charging or drawn) and mine:                                    # back and up, the head hanging behind
			var q := chg if charging else wind; q = _ease(q); var lift := side if row == 0 else (-o if row == 1 else o)
			var up := ang - lift * lerpf(0.7, 2.25, q); if row != 0: up = -PI / 2 + 0.5 * o * (1.0 if row == 1 else -1.0) * (1.0 if row == 1 else -1.0)
			h = s + Vector2.from_angle(up) * lerpf(5.0, 8.4, q) + Vector2(shake, 0); g = up - lift * lerpf(0.2, 1.1 if row == 0 else 0.45, q)
		elif atk and not drawn and mine:                                     # over and through; the hand is empty and stays out a moment
			var e := _ease(rec * 3.2); var lift2 := side if row == 0 else (-o if row == 1 else o); var way := ang + lift2 * lerpf(-1.3, 0.55, e); h = s + Vector2.from_angle(way) * lerpf(8.8, 6.4, clampf(rec * 1.4 - 0.4, 0.0, 1.0)); g = ang
		for f in p.arms.flying:                                               # one coming home: the hand goes out to meet it
			if int(f[1]) == i and is_instance_valid(f[0]) and f[0].phase == 2 and f[0].position.distance_to(p.position) < 58.0 and not (mine and (drawn or charging)):
				var to: Vector2 = f[0].position - (p.position + s)
				if row == 0 and p.aim.x < 0.0: to.x = -to.x
				h = s + to.normalized() * 8.0; g = to.angle()
		got[i] = _to(s, h); pt[i] = g
	if p.state == Player.DASH: for i in 2: got[i] = (hands[i] as Vector2) + Vector2(-4.5 * side, 3.0); pt[i] = PI if side > 0.0 else 0.0
	r.main = got[0]; r.off = got[1]; r.w = pt[0]; r.w2 = pt[1]; r["turned"] = bool(r.flip)
	if row == 0: r.front = cos(float(r.w)) * side > -0.45; r.front2 = false if not (atk or charging) else cos(float(r.w2)) * side > -0.45; r.arm = true; r.arm2 = r.front2

static func _gun(p: Player, r: Dictionary, row: int, side: float, sm: Vector2, so: Vector2, a: Vector2, ang: float, atk: bool, rec: float, charging: bool, chg: float, shake: float, w: String, hang: float, stride: float) -> void:
	## Stock to the shoulder, the other hand under the barrel. A shot kicks it up and back; then it is tipped up and loaded again.
	var grab := 6.0 if w == "crossbow" else 6.6; var up: bool = atk or charging or (p.state == Player.CHARGE) or p.arms.kick_t > 0.0 or p.reload > 0.0 or p.arms.fought < 1.1 or p.state == Player.CHANNEL
	r.arm2 = row != 2
	if p.state == Player.DASH: r.main = sm + Vector2(-2.0 * side, 2.0); r.w = ang + 0.3 * side; r.off = _to(so, (r.main as Vector2) + Vector2.from_angle(float(r.w)) * grab); return
	if not up:                                                        # slung low across the body, muzzle to the ground ahead
		r.main = sm + (Vector2(2.5 * side, hang - 0.8 + absf(stride) * 0.4) if row == 0 else Vector2(1.6 * -signf(sm.x), hang - 1.2 + absf(stride) * 0.3)); r.w = (0.5 if side > 0.0 else PI - 0.5) if row == 0 else (PI / 2 - 0.75 * signf(-sm.x + 0.01) * -1.0)
		r.off = _to(so, (r.main as Vector2) + Vector2.from_angle(float(r.w)) * grab); r.front = row != 2; return
	var kick := _ease(p.arms.kick_t) * p.arms.kick_big; var lean := -side * 0.42 * kick if row == 0 else 0.0
	var from := sm if row == 0 else Vector2(sm.x * 0.45, sm.y)            # (facing us or away, held in to the middle of you)
	var h := from + a * (5.0 - 0.8 * chg - 3.2 * kick) + Vector2(0, [0.4, 0.8, -1.6][row]) + Vector2(0, -1.2 * kick) + a.orthogonal() * shake; var g := ang + lean
	if p.reload > 0.0 and not charging:                                 # loading: the muzzle comes up, the off hand goes from the belt to the mouth of it, and down again
		var q := clampf(1.0 - p.reload / maxf(0.05, p.reload_all), 0.0, 1.0); var tip := _ease((q - 0.10) * 4.5) * (1.0 - _ease((q - 0.78) * 4.6)); var rest_g := (-PI / 2 + 0.98 * side) if row == 0 else (-PI / 2 - 0.42 * signf(-sm.x + 0.01))
		if w == "crossbow": rest_g = (0.62 * side if side > 0.0 else PI + 0.62 * side) if row == 0 else (PI / 2 if row == 1 else -PI / 2)      # a crossbow is spanned: nose down, the string hauled back
		g = lerp_angle(g, rest_g, tip); h = h.lerp(sm + Vector2(3.4 * side if row == 0 else 1.2 * signf(sm.x), 4.6), tip)
		var work := clampf((q - 0.16) / 0.58, 0.0, 1.0); var u := 0.0
		if w == "crossbow": u = lerpf(10.0, 2.0, _ease(fposmod(work * 1.0, 1.0)))
		else: u = 13.5 - 5.0 * absf(sin(work * PI * 2.0)) if work > 0.0 else 6.6
		var at := h + Vector2.from_angle(g) * u; if q < 0.16: at = so + Vector2(-0.5 * side, hang * 0.7)      # to the belt first
		r.main = _to(sm, h); r.w = g; r.off = _to(so, at); r.front = row != 2; return
	r.main = _to(sm, h); r.w = g; r.off = _to(so, (r.main as Vector2) + Vector2.from_angle(g) * grab); r.front = row != 2

static func _staff(p: Player, r: Dictionary, row: int, side: float, base: Vector2, sm: Vector2, so: Vector2, a: Vector2, ang: float, atk: bool, drawn: bool, wind: float, rec: float, charging: bool, chg: float, shake: float, out_m: float, moving: bool, stride: float) -> void:
	## Walking, it is a walking staff: upright beside you, planted with the stride. Casting takes both hands: drawn back and swung through, first from above and
	## then from below, and the third time lifted overhead and brought down.
	var ready: bool = p.arms.fought < 1.0 or p.state == Player.CHARGE; r.arm2 = row != 2
	if atk or charging:
		var way := side if row == 0 else (out_m if row == 1 else -out_m); var third := p.arms.step == 2 and not charging; var alt := 1.0 if p.arms.hand_i == 0 else -1.0
		var from := ang - way * (1.85 if alt > 0.0 else -1.35); var h0 := sm + Vector2.from_angle(ang - way * (1.0 if alt > 0.0 else -0.9)) * 4.6 + Vector2(0, 0.5)
		if third or charging: from = -PI / 2 - way * 0.25 if row == 0 else -PI / 2 + 0.2 * way; h0 = (sm if row == 0 else sm.lerp(base + Vector2(0, sm.y - base.y), 0.4)) + Vector2(5.8 * side if row == 0 else 0.0, -6.0)
		var h1 := sm + a * 8.6 + Vector2(0, 0.4); if row != 0: h1 = sm.lerp(Vector2(base.x, sm.y), 0.55) + a * 8.0
		if charging:                                                       # lifted higher as it gathers, the head over you
			var q := _ease(chg * 1.2); r.main = _to(sm, (sm + Vector2(3.0 * side if row == 0 else -1.0 * out_m, 1.5)).lerp(h0, q) + Vector2(shake, 0)); r.w = -PI / 2 + (0.10 * side if row == 0 else 0.0); r.slide = 1.0
		elif drawn: var q2 := _ease(wind); r.main = _to(sm, (sm + a * 5.0).lerp(h0, q2)); r.w = lerp_angle(ang, from, q2)
		else:
			var e := _ease(rec * 3.0); var over := way * 0.24 * alt * sin(minf(1.0, rec * 2.2) * PI); if third: over = way * 0.20 * sin(minf(1.0, rec * 2.2) * PI)
			r.main = _to(sm, h0.lerp(h1, e) - a * (2.0 * clampf(rec * 1.6 - 0.6, 0.0, 1.0))); r.w = lerp_angle(from, ang, e) + over
		r.off = _to(so, (r.main as Vector2) - Vector2.from_angle(float(r.w)) * 6.6); r.front = row != 2 if row != 0 else cos(float(r.w)) * side > -0.55; r.arm = row != 2; r.arm2 = r.front if row == 0 else row == 1
		r.hung = false; return
	var plant := absf(stride) * 1.2 if moving else 0.0
	if row == 0: r.main = sm + Vector2((7.4 + 1.2 * stride) * side, 2.6 - plant); r.w = -PI / 2 + (0.12 if moving else 0.06) * side * (1.0 + stride); r.front = true
	else: r.main = sm + Vector2(2.6 * out_m, 1.6 - plant); r.w = -PI / 2 + 0.05 * out_m; r.front = row == 1
	r.slide = -5.6                                                    # the hand is below the middle of it: its foot is on the ground and its head over yours
	if ready and row == 0: r.main = sm + Vector2(7.6 * side, 0.4 - plant); r.w = -PI / 2 + 0.42 * side; r.slide = -2.0; r.off = _to(so, (r.main as Vector2) - Vector2.from_angle(float(r.w)) * 5.4); r.arm2 = true
	if p.state == Player.DASH: r.main = sm + Vector2(-3.0 * side, 2.5); r.w = (PI + 0.25) if side > 0.0 else -0.25; r.slide = 0.0; r.front = false; r.arm = false
	if p.state == Player.CHANNEL: r.main = sm + Vector2(3.0 * side, -5.0); r.w = -PI / 2; r.slide = 2.0
	r.hung = false

static func _wand(p: Player, r: Dictionary, row: int, side: float, base: Vector2, sm: Vector2, so: Vector2, a: Vector2, ang: float, atk: bool, drawn: bool, wind: float, rec: float, charging: bool, chg: float, shake: float, out_m: float, out_o: float, hang: float, stride: float, rest_o: Vector2) -> void:
	## The wand is flicked, a little up and then a little down; the tome lies open on the other hand while there is anything to fight, and shut at your side when not.
	var gather: bool = p.state == Player.CHARGE and not charging; var open: bool = atk or charging or gather or p.arms.fought < 2.6; var way := side if row == 0 else out_m
	r.main = sm + (Vector2((1.6 - stride * 1.2) * side, hang - 0.8) if row == 0 else Vector2(0.5 * out_m, hang - 0.5 - stride * 0.6)); r.w = (0.55 if side > 0.0 else PI - 0.55) if row == 0 else PI / 2 - 0.3 * out_m
	if open and not atk: r.main = sm + Vector2.from_angle(ang) * 4.6 + Vector2(0, 2.2); r.w = ang - way * 0.35
	if atk:
		var alt := 1.0 if p.arms.hand_i == 0 else -1.0; var back := ang - way * 1.15 * alt
		if drawn: var q := _ease(wind); r.main = sm + Vector2.from_angle(lerp_angle(ang, back, q * 0.7)) * lerpf(5.0, 5.6, q); r.w = lerp_angle(ang, back, q)
		else: var e := _ease(rec * 3.4); r.main = sm + Vector2.from_angle(lerp_angle(back, ang, e)) * lerpf(9.2, 6.6, clampf(rec * 1.5 - 0.5, 0.0, 1.0)); r.w = lerp_angle(back, ang + way * 0.22 * alt * (1.0 - rec), e)
	elif charging: r.main = sm + Vector2.from_angle(ang) * lerpf(5.0, 2.8, _ease(chg)) + Vector2(0, -1.0) + a.orthogonal() * shake; r.w = ang
	elif gather: var c := p.anim_t * 7.0; r.main = sm + Vector2((3.4 if row == 0 else 0.0) * side + cos(c) * 2.0, -5.6 + sin(c) * 1.6); r.w = -PI / 2 + cos(c) * 0.5
	if p.state == Player.DASH: r.main = sm + Vector2(-4.5 * side, 2.0); r.w = PI if side > 0.0 else 0.0; r.front = false
	r.main = _to(sm, r.main); r.front = row != 2 if row != 0 else cos(float(r.w)) * side > -0.5 or gather
	if open and p.state != Player.DASH:
		var turn: bool = gather or atk or chg > 0.0; var beat := int(p.anim_t * (9.0 if turn else 1.3)) % 3 == 0
		if row == 0: r.off = so + Vector2(6.6 * side, 4.6 + 0.4 * sin(p.anim_t * 3.0)); r.tome = 2 if beat else 1; r.tome_at = (r.off as Vector2) + Vector2(1.6 * side, -2.4); r.arm2 = true; r.tome_front = true
		elif row == 1: r.off = so + Vector2(-0.4 * out_o, 5.0); r.tome = 4; r.tome_at = (r.off as Vector2) + Vector2(0, -1.6); r.arm2 = true; r.tome_front = true
		else: r.off = so + Vector2(1.8 * out_o, 3.6); r.tome = 5; r.tome_at = (r.off as Vector2) + Vector2(0.6 * out_o, -2.0); r.arm2 = false; r.tome_front = false
	else:                                                             # shut, under the arm
		r.off = rest_o + (Vector2(1.4 * side, -1.2) if row == 0 else Vector2(0.4 * out_o, -0.6)); r.tome = 0 if row == 0 else 3; r.tome_at = (r.off as Vector2) + (Vector2(0.6 * side, -1.6) if row == 0 else Vector2(0.6 * out_o, 0.6)); r.tome_front = row == 1; r.arm2 = row != 2 if row != 0 else false

static func _fangs(p: Player, r: Dictionary, row: int, side: float, sm: Vector2, so: Vector2, a: Vector2, ang: float, drawn: bool, wind: float, rec: float) -> void:
	## Both daggers at once: spread wide and snapped together like shears; or, in a leap, both raised and driven down.
	r.by2 = "off"; r.shown2 = true; r.arm2 = row != 2; var mid := (sm + so) * 0.5
	if p.state == Player.CAST:
		var k := clampf(1.0 - p.cast_t / maxf(0.01, p.cast_len), 0.0, 1.0); var e := _ease((k - 0.55) * 2.4); var d := (Vector2(absf(p.cast_dir.x), p.cast_dir.y) if row == 0 else p.cast_dir).angle(); var lift := side if row == 0 else 1.0
		for i in 2:
			var s: Vector2 = [sm, so][i]; var o := 1.0 if i == 0 else -1.0; var up := -PI / 2 + (0.35 * side if row == 0 else 0.45 * signf(s.x - mid.x + 0.01)); var h := s + Vector2.from_angle(lerp_angle(up, d + 0.35 * o, e)) * 8.8; var g := lerp_angle(up - 0.8 * lift, d + 0.12 * o, e)
			if i == 0: r.main = _to(s, h); r.w = g
			else: r.off = _to(s, h); r.w2 = g
	else:
		var open := (1.35 if p.arms.snip or p.chain_both else 1.05) * (_ease(wind) if drawn else 1.0 - _ease(rec * 3.4)); if not drawn: open = maxf(open, 0.10)
		var reach := lerpf(5.0, 6.6, _ease(wind)) if drawn else lerpf(9.4, 6.4, clampf(rec * 1.6 - 0.6, 0.0, 1.0))
		for i in 2:
			var s: Vector2 = [sm, so][i]; var o := (-1.0 if i == 0 else 1.0) * (side if row == 0 else -1.0); if row == 1: o = -o
			var h := (s.lerp(mid, 0.35)) + Vector2.from_angle(ang + open * o * 0.8) * reach + Vector2(0, 1.4); var g := ang + open * o
			if i == 0: r.main = _to(s, h); r.w = g
			else: r.off = _to(s, h); r.w2 = g
	r.front = row != 2 if row != 0 else cos(float(r.w)) * side > -0.4; r.front2 = row != 2 if row != 0 else cos(float(r.w2)) * side > -0.4
