class_name WorkCutShear
extends WorkGame
## Cutting with better tools: a board shear with a back gauge. Left, the bed from above: push the sheet to the right until it
## stops against the gauge, and the cut line lies exactly under the blade. Right, the shear from the side: pull the arm down
## in one firm stroke. No line to follow by eye.

const BX := 184.0               # the blade, across the bed
var sy := 66.0                  # the sheet: its top edge, and how tall it is
var sh_ := 146.0
const PIV := Vector2(280, 198)  # the arm's pivot, in the side view
const LEN := 90.0
const UP := -0.96               # the arm at rest, in radians
var stuff := "film"
var pw := 54.0                  # how wide each piece is: the gauge is set to it
var pieces := 3
var done := 0
var left := 12.0                # the sheet's left edge
var dragging := false
var grab := 0.0
var flush := false
var arm := 0.0                  # 0 up, 1 right down
var on_arm := false
var cut_this := false
var stroke_t := 0.0
var off := []                   # pieces cut off, sliding into the tray: {"k": which, "x": where from, "w": width, "t": seconds}

func begin() -> void:
	view = "top"; stuff = String(opts.get("stuff", "film"))
	if stuff == "cards": pieces = 3; pw = 44.0; sy = 112.0; sh_ = 56.0; steps = ["Cut off the first card", "Cut off the second card"]
	else: pieces = 4; pw = 40.0; steps = ["Make the first cut", "Make the second cut", "Make the third cut"]
	left = BX - 10.0 - remaining(); hint = "Push the sheet to the right until it stops at the guide."
	tool_note = "The guide lines up every cut."

func remaining() -> float: return float(pieces - done) * pw
func stop_left() -> float: return BX + pw - remaining()
func sheet_rect() -> Rect2: return Rect2(left, sy, remaining(), sh_)
func handle() -> Vector2: return PIV + Vector2.RIGHT.rotated(lerpf(UP, 0.0, arm)) * LEN

func press(p: Vector2) -> void:
	if ending >= 0.0: return
	if p.distance_to(handle()) < 18.0: on_arm = true; Sfx.play("grab", 0.4)
	elif sheet_rect().grow(4).has_point(p) and arm < 0.2: dragging = true; grab = p.x - left
func release(_p: Vector2) -> void: dragging = false; on_arm = false
func moved(p: Vector2, _rel: Vector2) -> void:
	if not dragging: return
	left = clampf(p.x - grab, 4.0, stop_left())
	var now := left >= stop_left() - 0.5
	if now and not flush: Sfx.play("clack", 0.4); pop("At the guide", Vector2(BX + pw - 30.0, sy - 8.0), GREEN); say("Lined up. Now pull the blade all the way down.")
	flush = now

func tick(dt: float) -> void:
	for o in off.duplicate():
		o.t = float(o.t) + dt
		if float(o.t) > 0.95: off.erase(o)
	if on_arm and held and ending < 0.0:
		var a := clampf((mouse - PIV).angle(), UP, 0.0) if mouse.x > PIV.x - 4.0 else UP
		arm = move_toward(arm, (a - UP) / (0.0 - UP), 7.0 * dt)
	else: arm = maxf(0.0, arm - 3.2 * dt)
	if arm > 0.12 and not cut_this: stroke_t += dt
	if arm <= 0.12: stroke_t = 0.0; cut_this = false
	if arm >= 0.97 and not cut_this: cut_this = true; _chop()

func _chop() -> void:
	if done >= pieces - 1: return
	var under := left + remaining() - BX                                  # how much of the sheet lies past the blade
	if under <= 1.0: pop("There is nothing under the blade", Vector2(BX, sy - 8.0), GOLD); Sfx.play("fumble", 0.3); return
	var align := near(stop_left() - left, 0.0, 1.0, 12.0); var firm := near(stroke_t, 0.0, 0.55, 1.2); var sc := align * (0.5 + 0.5 * firm)
	mark(["First cut", "Second cut", "Third cut"][done], sc); word(sc, "A clean cut", "An okay cut" if align >= 0.9 else "Not lined up", "A rough cut", Vector2(BX, sy - 8.0)); Sfx.play("snip", 0.7); thump(3.0); offcuts(Vector2(BX, sy + sh_ * 0.5), 6)
	off.append({"k": pieces - 1 - done, "x": BX + 1.0, "w": under, "t": 0.0}); done += 1; left = BX - remaining(); flush = false
	if done >= pieces - 1:                                               # 2.1.4: that was the last cut: the piece left on the bed is finished too, and goes after the others (it stayed there, with an arrow on it)
		off.append({"k": 0, "x": left, "w": pw, "t": 0.0}); done = pieces; step = steps.size() - 1; hint = "Cut and stacked."; wrap_up(0.9)
	else: next_step("Lift the arm, push the sheet up to the guide again, and cut.")

func paint() -> void:
	## 0.92.0: left, the bed from above: a ruled iron plate, the clamp and the blade across it, the brass back gauge on its rods, and the
	## tray the pieces drop into. Right, the board shear from the side, in iron: its cast bed, the block the arm hinges on, the arm.
	shadow_r(7, 48, 250, 196, 0.3)
	blk(4, 44, 250, 196, "iron", 2); R(8, 48, 242, 188, P("iron", 3)); R(8, 48, 242, 1, P("iron", 2))
	for k in 13: R(8 + k * 19, 49, 1, 187, P("iron", 2))
	for k3 in 25: R(10 + k3 * 10, 45, 1, 4 if k3 % 5 == 0 else 2, P("brass", 4))
	blk(BX + pw, 52, 7, 182, "brass", 3)
	for gy in [60.0, 222.0]: cylh(BX + pw + 7, gy - 3, 250.0 - (BX + pw + 7), 6, "steel", 3); ballm(BX + pw + 3, gy, 2, "brass", 4)      # the rods it slides on, and the screws that lock it
	if done < pieces: shadow_r(left + 3, sy + 4, remaining(), sh_, 0.3)
	for k in pieces - done: _piece(left + k * pw, k, pw)
	for o in off:
		var far := clampf((BX + 1.0 - float(o.x)) / pw, 0.0, 1.0) * 0.22; var t := float(o.t) - far      # (one from this side of the blade slides under it first)
		_piece(lerpf(float(o.x), BX + 1.0, clampf(float(o.t) / maxf(0.01, far), 0.0, 1.0)), int(o.k), float(o.w), clampf(t * 260.0, 0.0, maxf(0.0, 257.0 - sh_ - sy)), clampf(1.0 - (t - 0.3) / 0.3, 0.0, 1.0))
	blk(BX - 13, 46, 10, 192, "iron", 3); for k in 4: rivet(BX - 9, 61 + k * 52, "iron")      # the clamp that holds the sheet down
	R(BX - 1, 44, 3, 196, P("iron", 0)); R(BX, 44, 1, 196, P("steel", 5) if arm < 0.9 else P("gold", 4))           # the edge it cuts along
	blk(BX + 2, 242, 250.0 - BX - 2.0, 18, "wood", 2); R(BX + 5, 245, 250.0 - BX - 8.0, 12, P("wood", 1))      # the tray the pieces drop into
	for i in mini(done, 12): R(BX + 8 + i * 6, 247, 4, 8, P("ui_paper", 3)); R(BX + 8 + i * 6, 247, 4, 1, P("ui_paper", 4))
	if done < pieces and not dragging and not flush and arm < 0.2:
		var sc := Vector2(left + remaining() / 2.0, sy + sh_ / 2.0); arrow(sc + Vector2(-10, 0), sc + Vector2(16, 0))
	# ---- the shear, from the side, in a frame of its own
	var bench := inset_room()
	shadow_e(328, bench - 1.0, 60, 3)
	spr("shear_body", 0, 0)                                                                                      # 0.92.9: drawn: its cast table on two legs, the brass rule, the hinge bracket
	if done < pieces and left + remaining() > BX - 60.0: R(300, 198, 78, 3, P("ui_paper", 3)); R(300, 198, 78, 1, P("ui_paper", 4))         # the sheet, edge on, under the blade
	for k in 9:                                                                                                 # the sweep of the arm
		var d := Vector2.RIGHT.rotated(lerpf(UP, 0.0, float(k) / 8.0)) * (LEN + 12.0); R(PIV.x + d.x, PIV.y + d.y, 2, 2, Color(P("ui_paper", 3), 0.25))
	var h := handle(); var dir := (h - PIV).normalized(); var nrm := Vector2(-dir.y, dir.x); var bh := h - dir * 20.0
	# 0.92.9: the arm is a blade: a steel back, its face, a bright bevel ground along the cutting edge underneath, and a turned wooden handle
	poly(PackedVector2Array([PIV - nrm * 6.0, bh - nrm * 4.0, bh + nrm * 4.0, PIV + nrm * 8.0]), P("steel", 0))
	poly(PackedVector2Array([PIV - nrm * 5.0, bh - nrm * 3.0, bh + nrm * 3.0, PIV + nrm * 7.0]), P("steel", 3))
	poly(PackedVector2Array([PIV + nrm * 3.0, bh + nrm * 1.0, bh + nrm * 3.0, PIV + nrm * 7.0]), P("steel", 4))
	line(PIV - nrm * 4.0, bh - nrm * 2.0, 1, P("steel", 5)); line(PIV + nrm * 7.0, bh + nrm * 3.0, 1, P("silver", 4))
	barm(bh - dir * 2.0, h, 6, "wood", 3); ballm(bh.x, bh.y, 4, "brass", 3)
	ballm(PIV.x, PIV.y, 7, "iron", 3); ballm(PIV.x, PIV.y, 2, "brass", 4)
	spr("knob_%d" % (1 if on_arm and held else 0), h.x - 10, h.y - 10)
	if done < pieces and flush and not (on_arm and held): cue_ring(h, 12.0); arrow(h + Vector2(16, 0), h + Vector2(20, 22))
	if not flush and done < pieces: R(263, 0, 130, H, Color(P("shadow", 0), 0.4))

func _piece(x: float, k: int, w: float, drop := 0.0, a := 1.0) -> void:
	## One piece of the sheet: a card with its creature on it, or a length of whatever is being cut. (0.92.0: in its own material)
	var r := Rect2(roundf(x), sy + drop, roundf(w), sh_)
	if stuff != "cards":
		var ramp: String = {"film": "ice", "leather": "leather", "cloth": "cloth_red", "board": "wood_light"}.get(stuff, "ice")
		R(r.position.x, r.position.y, r.size.x, r.size.y, Color(P(ramp, 0), a)); R(r.position.x + 1, r.position.y + 1, r.size.x - 2, r.size.y - 2, Color(P(ramp, 3 if stuff != "film" else 4), a)); R(r.position.x + 1, r.position.y + 1, r.size.x - 2, 1, Color(P(ramp, -1), a))
		for j in 8: R(r.position.x + 1, r.position.y + 10 + j * 18, r.size.x - 2, 1, Color(P(ramp, 2), a))
		return
	if a < 1.0: _falling(r, card_at(opts.get("cards", []), k), a); return
	paperm(r.position.x, r.position.y, r.size.x, r.size.y, 3); card(r.position.x + 2.0, r.position.y + 2.0, card_at(opts.get("cards", []), k))

func prize(c: Vector2) -> Vector2: return show_cards(c, opts.get("cards", []))
