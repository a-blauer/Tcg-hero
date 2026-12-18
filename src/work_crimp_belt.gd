class_name WorkCrimpBelt
extends WorkGame
## The Pack Sealer with better tools: a belt sealer, seen from above. The filler drops the cards into the wrapper and the belt
## carries the pack under a pair of hot jaws. Bring the jaws down as each end of the pack passes under them: once for the leading
## seam, once for the trailing one. A pack that gets by unsealed comes round again.

const BELT := Rect2(0, 76, 392, 108)
const JX := 250.0               # where the jaws come down
const PL := 124.0               # the pack, along the belt
const PWD := 92.0               # and across it
const SPEED := 58.0
var px := -150.0                # the pack's trailing edge
var sealed := [false, false]    # the leading seam, the trailing seam
var how := [0.0, 0.0]
var clamp_t := 0.0
var dents := 0
var foil := Color("7a4eb0")
var rounds := 0

func begin() -> void:
	view = "top"; steps = ["Stamp the front seam as it passes under the jaws", "Stamp the back seam"]; hint = "Click as the front edge of the pack passes under the jaws."
	tool_note = "Fills the wrapper for you."
	foil = opts.get("foil", Color("7a4eb0"))

func seam_x(i: int) -> float: return px + PL - 5.0 if i == 0 else px + 5.0
func pedal() -> Rect2: return Rect2(JX - 38, 204, 76, 28)

func press(_p: Vector2) -> void:
	if ending < 0.0 and clamp_t <= 0.0: stamp()

func stamp() -> void:
	clamp_t = 0.2; Sfx.play("telegraph", 0.4); var best := -1; var bd := 1e9
	for i in 2:
		var d := absf(seam_x(i) - JX)
		if not sealed[i] and d < bd: bd = d; best = i
	if best >= 0 and bd <= 20.0:
		var sc := near(bd, 0.0, 7.0 * ease, 18.0); sealed[best] = true; how[best] = sc; mark("Front seam" if best == 0 else "Back seam", sc)
		word(sc, "A good seal", "An okay seal", "A weak seal", Vector2(JX, BELT.position.y - 12.0))
		if sealed[0] and sealed[1]: step = steps.size() - 1; hint = "Sealed."; wrap_up(1.2); result_q = maxf(0.0, result_q - 0.12 * dents)      # each stamp on the cards themselves costs
		else: next_step("Now the %s seam, as it passes under the jaws." % ("trailing" if sealed[0] else "leading"))
	elif JX > px + 12.0 and JX < px + PL - 12.0: dents += 1; pop("Stamped the cards", Vector2(JX, BELT.position.y - 12.0), RED); Sfx.play("press", 0.5)
	else: pop("Nothing under the jaws", Vector2(JX, BELT.position.y - 12.0), GOLD)

func tick(dt: float) -> void:
	clamp_t = maxf(0.0, clamp_t - dt); px += SPEED * dt
	if px > 400.0 and ending < 0.0: px = -150.0; rounds += 1; pop("Missed. It will come around again", Vector2(60, BELT.position.y - 12.0), GOLD)

func paint() -> void:
	## 0.92.0: the belt sealer from above, in iron: slats running left to right between two rails, the pack carried along, the hot jaws on
	## their bridge, the filler the packs come out of, the bin they drop into, and the stamping treadle.
	var b := BELT; var cy := b.get_center().y; var fc := snap(foil); var fr := String(step_of(fc)[0])
	R(b.position.x, b.position.y, b.size.x, b.size.y, P("iron", 1)); var run := fmod(age * SPEED, 18.0)
	for k in 24: R(-18.0 + k * 18.0 + run, b.position.y + 2, 2, b.size.y - 4, P("iron", 2)); R(-16.0 + k * 18.0 + run, b.position.y + 2, 1, b.size.y - 4, P("iron", 0))
	for k in 5:                                                                                       # which way it runs
		var ax := fmod(40.0 + k * 90.0 + age * SPEED, 450.0) - 30.0
		poly(PackedVector2Array([Vector2(ax, cy - 5.0), Vector2(ax + 7.0, cy), Vector2(ax, cy + 5.0)]), Color(P("iron", 3), 0.6))
	blk(b.position.x, b.position.y - 8, b.size.x, 8, "iron", 3); blk(b.position.x, b.end.y, b.size.x, 8, "iron", 3)
	for k in 10: rivet(17 + k * 40, b.position.y - 5, "iron"); rivet(17 + k * 40, b.end.y + 3, "iron")
	R(JX, b.position.y, 1, b.size.y, Color(P("gold", 4), 0.4))                                         # the line the jaws close on
	var p := Rect2(roundf(px), cy - PWD / 2.0, PL, PWD)
	shadow_r(p.position.x + 4, p.position.y + 6, p.size.x, p.size.y, 0.36)
	R(p.position.x, p.position.y, p.size.x, p.size.y, P(fr, 0)); R(p.position.x + 1, p.position.y + 1, p.size.x - 2, p.size.y - 2, tone(fc, 1)); R(p.position.x + 1, p.position.y + 1, p.size.x - 2, 2, tone(fc, 2))
	var sweep := fmod(age * 60.0, 300.0) - 80.0
	for yy in range(int(p.position.y) + 3, int(p.end.y) - 3, 2):
		var sx := p.position.x + sweep - (yy - p.position.y) * 0.42
		if sx > p.position.x + 10.0 and sx < p.end.x - 16.0: R(sx, yy, 6, 2, Color(P("foam", 2), 0.14))
	shop_mark(Vector2(p.get_center().x, cy - 6.0), 14.0)
	for k in 5: ballm(p.get_center().x - 14 + k * 7, p.end.y - 12.0, 2, "gold", 3)
	for i in 2:                                                                                       # the two seams: open, or crimped
		var x := p.end.x - 8.0 if i == 0 else p.position.x + 2.0
		R(x, p.position.y + 3, 6, p.size.y - 6, tone(fc, -1))
		for j in range(0, int(p.size.y) - 8):
			if not sealed[i]:
				if j % 4 < 2: R(x + 2, p.position.y + 4 + j, 2, 1, Color(P("ui_paper", 3), 0.35))
			else:
				var c: Color = P("gold", 4) if how[i] >= 0.85 else (P("gold", 2) if how[i] >= 0.5 else P(fr, 1))
				R(x + (0 if j % 4 < 2 else 3), p.position.y + 4 + j, 3, 1, c); R(x + (3 if j % 4 < 2 else 0), p.position.y + 4 + j, 3, 1, tone(c, -1))
	for d in dents: R(p.position.x + 30 + d * 22, p.position.y + 6, 5, p.size.y - 12, Color(P("shadow", 0), 0.36))
	blk(-2, b.position.y - 16, 30, b.size.y + 32, "iron", 2); R(4, cy - 30, 18, 60, P("ink", 0)); R(5, cy - 29, 16, 58, P("ink", 1))      # the filler the packs come out of
	blk(366, b.position.y - 12, 28, b.size.y + 24, "wood", 2); R(369, b.position.y - 9, 22, b.size.y + 18, P("wood", 1))                 # and the bin they drop into
	var down := clamp_t > 0.0
	for gy in [b.position.y - 22.0, b.end.y + 4.0]: blk(JX - 12, gy, 24, 18, "iron", 2); ballm(JX, gy + 9, 3, "brass", 3)
	if not down: R(JX - 1, b.position.y - 3, 10, b.size.y + 6, Color(P("shadow", 0), 0.36))          # lifted: its shadow falls a little to one side
	var jx := JX - 5.0 - (0.0 if down else 3.0); var jy := b.position.y - 4.0 - (0.0 if down else 3.0)
	R(jx, jy, 10, b.size.y + 8, P("ember", 0)); R(jx + 1, jy + 1, 8, b.size.y + 6, P("fire", 3) if down else P("ember", 2)); R(jx + 2, jy + 1, 2, b.size.y + 6, P("fire", 4) if down else P("ember", 3))
	for k in 7: R(jx + 1, jy + 8 + k * 16, 8, 1, P("ember", 1))
	glow(Vector2(JX, cy), 46 if down else 30, P("fire", 3), 0.32 if down else 0.18)
	if down:
		for k in 4: R(JX - 8 + rng.randf_range(0.0, 16.0), b.position.y + rng.randf_range(0.0, b.size.y), 2, 2, Color(P("foam", 1), 0.4))     # a wisp off the foil
	var pr := pedal(); blk(pr.position.x, pr.position.y + (2 if down else 0), pr.size.x, pr.size.y - (2 if down else 0), "brass" if ending < 0.0 else "iron", 3)
	for k in 5: R(pr.position.x + 6 + k * 14, pr.position.y + 5 + (2 if down else 0), 8, pr.size.y - 10.0 - (2 if down else 0), P("brass", 2) if ending < 0.0 else P("iron", 2))
	var lead := seam_x(0) - JX if not sealed[0] else seam_x(1) - JX                                    # how far off the next seam is
	if ending < 0.0 and absf(lead) < 60.0: R(JX - 30, 62, 60, 3, P("ink", 0)); R(JX - 29 + clampf(30.0 + lead / 2.0, 0.0, 57.0), 61, 2, 5, P("leaf", 5) if absf(lead) <= 5.0 else P("gold", 4))
	if ending < 0.0 and absf(lead) <= 5.0: cue_ring(pr.get_center(), 30.0)
	for k in rounds: ballm(304 + k * 10, 220, 3, "gold", 3)                                            # one dot for every time it has gone round again
