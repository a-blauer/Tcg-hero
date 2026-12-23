class_name WorkCrimpBelt
extends WorkGame
## The Pack Sealer with better tools: a belt sealer, seen from above. The filler drops the cards into the wrapper and the belt
## carries the pack under a pair of hot jaws. Bring the jaws down as each end of the pack passes under them: once for the leading
## seam, once for the trailing one. A pack that gets by unsealed comes round again.

const BELT := Rect2(0, 76, 392, 108)
const JX := 250.0               # where the jaws come down
const PL := 124.0               # the pack, along the belt
const PWD := 92.0               # and across it
const SPEED := 78.0
const STRIDE := 146.0           # from one pack to the next behind it
const START := -26.0            # a pack just coming out of the filler
var packs := []                 # 1.7.1: the packs of this run, one behind the other: {x (its trailing edge), sealed, how, dents}
var px: float:                  # the pack in hand
	get: return float(packs[cur].x)
	set(v):
		var by := v - float(packs[cur].x)
		for p in packs: p.x += by
var sealed: Array:
	get: return packs[cur].sealed
var how: Array:
	get: return packs[cur].how
var dents: int:
	get: return int(packs[cur].dents)
var cur := 0
var gone := []                  # the packs of the run before, riding off into the bin: where each is
var clamp_t := 0.0
var foil := Color("7a4eb0")
var rounds := 0
var slide := 0.0                # how far the belt has run

func begin() -> void:
	view = "top"; steps = []; var n := clampi(int(opts.get("packs", batch)), 1, 3)
	for k in n: packs.append({"x": START - k * STRIDE, "sealed": [false, false], "how": [0.0, 0.0], "dents": 0}); steps.append("Seal both ends of the pack" if n == 1 else "Seal both ends of pack %d" % (k + 1))
	hint = "Click when the front edge of the pack is under the press."
	tool_note = "Fills the wrappers for you, %d packs in a row." % n if n > 1 else "Fills the wrapper for you."
	foil = opts.get("foil", Color("7a4eb0")); gone = (last_piece.get("gone", []) as Array).duplicate(); slide = float(last_piece.get("slide", 0.0))
func leave(c: Dictionary) -> void: c["gone"] = packs.map(func(p): return float(p.x)); c["slide"] = slide

func seam_x(i: int) -> float: return px + PL - 5.0 if i == 0 else px + 5.0
func pedal() -> Rect2: return Rect2(JX - 38, 204, 76, 28)
func done_all() -> bool: return packs.all(func(p): return p.sealed[0] and p.sealed[1])

func press(_p: Vector2) -> void:
	if ending < 0.0 and clamp_t <= 0.0: stamp()

func stamp() -> void:
	clamp_t = 0.16; Sfx.play("telegraph", 0.4); thump(1.5); var best := -1; var bd := 1e9
	for i in 2:
		var d := absf(seam_x(i) - JX)
		if not sealed[i] and d < bd: bd = d; best = i
	if best >= 0 and bd <= 20.0:
		var sc := near(bd, 0.0, 8.0 * ease, 18.0); sealed[best] = true; how[best] = sc; mark(("Front seam" if best == 0 else "Back seam") + ("" if packs.size() == 1 else " %d" % (cur + 1)), sc)
		word(sc, "A good seal", "An okay seal", "A weak seal", Vector2(JX, BELT.position.y - 12.0))
		if done_all():
			step = steps.size() - 1; hint = "Sealed."; wrap_up(0.5); var bad := 0
			for p in packs: bad += int(p.dents)
			result_q = maxf(0.0, result_q - 0.12 * bad)                   # each stamp on the cards themselves costs
		elif sealed[0] and sealed[1]: cur += 1; next_step("Here comes the next pack. Seal its front edge.")
		else: say("Now the %s seam, when it is under the press." % ("back" if sealed[0] else "front"))
	elif JX > px + 12.0 and JX < px + PL - 12.0: packs[cur].dents += 1; pop("You stamped the cards", Vector2(JX, BELT.position.y - 12.0), RED); Sfx.play("press", 0.5)
	else: pop("Nothing under the press", Vector2(JX, BELT.position.y - 12.0), GOLD)

func tick(dt: float) -> void:
	clamp_t = maxf(0.0, clamp_t - dt); slide += SPEED * dt
	for p in packs: p.x += SPEED * dt
	for i in gone.size(): gone[i] = float(gone[i]) + SPEED * dt
	if px > JX + 30.0 and ending < 0.0:                                   # it has gone by with a seam open: the belt takes it round again, and the ones behind it wait
		var back := px - START; rounds += 1; pop("Missed. It will come around again", Vector2(60, BELT.position.y - 12.0), GOLD)
		for k in range(cur, packs.size()): packs[k].x = float(packs[k].x) - back

func paint() -> void:
	## 0.92.0: the belt sealer from above, in iron: slats running left to right between two rails, the pack carried along, the hot jaws on
	## their bridge, the filler the packs come out of, the bin they drop into, and the stamping treadle.
	var b := BELT; var cy := b.get_center().y; var fc := snap(foil); var fr := String(step_of(fc)[0])
	R(b.position.x, b.position.y, b.size.x, b.size.y, P("iron", 1)); var run := fmod(slide, 18.0)
	for k in 24: R(-18.0 + k * 18.0 + run, b.position.y + 2, 2, b.size.y - 4, P("iron", 2)); R(-16.0 + k * 18.0 + run, b.position.y + 2, 1, b.size.y - 4, P("iron", 0))
	for k in 5:                                                                                       # which way it runs
		var ax := fmod(40.0 + k * 90.0 + slide, 450.0) - 30.0
		poly(PackedVector2Array([Vector2(ax, cy - 5.0), Vector2(ax + 7.0, cy), Vector2(ax, cy + 5.0)]), Color(P("iron", 3), 0.6))
	blk(b.position.x, b.position.y - 8, b.size.x, 8, "iron", 3); blk(b.position.x, b.end.y, b.size.x, 8, "iron", 3)
	for k in 10: rivet(17 + k * 40, b.position.y - 5, "iron"); rivet(17 + k * 40, b.end.y + 3, "iron")
	R(JX, b.position.y, 1, b.size.y, Color(P("gold", 4), 0.4))                                         # the line the jaws close on
	for gx in gone:
		if float(gx) < 340.0: _pack(float(gx), cy, [true, true], [1.0, 1.0], 0, fc, fr)
	for pk in packs:
		if float(pk.x) > -170.0 and float(pk.x) < 340.0: _pack(float(pk.x), cy, pk.sealed, pk.how, int(pk.dents), fc, fr)
	blk(-44, b.position.y - 16, 72, b.size.y + 32, "iron", 2); R(4, cy - 30, 18, 60, P("ink", 0)); R(5, cy - 29, 16, 58, P("ink", 1))      # the filler the packs come out of
	for k in 3: R(-36, cy - 34 + k * 30, 32, 1, P("iron", 1)); R(-36, cy - 33 + k * 30, 32, 1, P("iron", 4))
	for q in [Vector2(-40, b.position.y - 11), Vector2(-40, b.end.y + 9)]: rivet(q.x, q.y, "brass")
	blk(366, b.position.y - 12, 100, b.size.y + 24, "wood", 2); R(369, b.position.y - 9, 94, b.size.y + 18, P("wood", 1))                 # and the bin they drop into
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
	if packs.size() > 1:                                                                               # a pip for every pack of the run
		for k in packs.size(): var dn: bool = packs[k].sealed[0] and packs[k].sealed[1]; ballm(pr.get_center().x - (packs.size() - 1) * 6.0 + k * 12.0, pr.end.y + 9.0, 3, "leaf" if dn else ("gold" if k == cur else "stone"), 4 if dn or k == cur else 1)

func _pack(x0: float, cy: float, seals: Array, how2: Array, dents2: int, fc: Color, fr: String) -> void:
	## One pack on the belt, from above: its foil, the shop's mark, and the seam at each end, open or crimped.
	var p := Rect2(roundf(x0), cy - PWD / 2.0, PL, PWD)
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
			if not seals[i]:
				if j % 4 < 2: R(x + 2, p.position.y + 4 + j, 2, 1, Color(P("ui_paper", 3), 0.35))
			else:
				var c: Color = P("gold", 4) if how2[i] >= 0.85 else (P("gold", 2) if how2[i] >= 0.5 else P(fr, 1))
				R(x + (0 if j % 4 < 2 else 3), p.position.y + 4 + j, 3, 1, c); R(x + (3 if j % 4 < 2 else 0), p.position.y + 4 + j, 3, 1, tone(c, -1))
	for d in dents2: R(p.position.x + 30 + d * 22, p.position.y + 6, 5, p.size.y - 12, Color(P("shadow", 0), 0.36))

func prize(c: Vector2) -> Vector2: return show_pack(c, foil, packs.size())
