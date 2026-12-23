class_name WorkCrimpPocket
extends WorkGame
## The master's Pack Sealer, seen from above: a wrapping machine. A chain of pockets runs under the card chute, through the
## wrapper and between the sealing jaws. The machine folds the wrapper and seals both ends by itself. The one thing it asks
## is the drop: let the cards go as a pocket passes squarely under the chute, so they sit in the middle of the pack.

const BELT := Rect2(-40, 84, 440, 96)
const CX := 104.0               # the chute
const WRAP := 190.0             # where the wrapper goes on
const JX := 280.0               # the jaws
const PITCH := 150.0            # from one pocket to the next
const PL := 112.0               # a pocket's length
const SPEED := 80.0
var run := 0.0                  # how far the chain has gone
var dropped := -1.0             # the cards falling into a pocket
var full := {}                  # 1.7.1: pocket number -> how far from its middle the cards landed. The run before's are still on the chain
var in_pocket := -1             # which pocket the cards in the air are for
var want_n := 1                 # packs this run
var got := 0
var sum := 0.0
var misses := 0
var foil := Color("7a4eb0")
var jaw := 0.0
var out := 0                    # packs lying in the tray
var puffs := []
var tol := 7.0

func begin() -> void:
	view = "top"; runs_on = true; want_n = clampi(int(opts.get("packs", batch)), 1, 3); steps = []
	for k in want_n: steps.append("Drop the cards into a pocket" if k == 0 else "Now the next pocket")
	hint = "Click to drop the cards when a pocket is right under the chute."
	tool_note = "Wraps and seals by itself, %d packs per run." % want_n if want_n > 1 else "Wraps and seals the pack for you."
	foil = opts.get("foil", Color("7a4eb0")); tol = 7.0 * ease; run = float(last_piece.get("run", rng.randf_range(0.0, PITCH))); full = (last_piece.get("full", {}) as Dictionary).duplicate(); out = int(last_piece.get("out", 0))
func leave(c: Dictionary) -> void: c["run"] = run; c["full"] = full.duplicate(); c["out"] = out

func pocket_x(k: int) -> float: return -60.0 + run - k * PITCH              # the middle of pocket k
func nearest() -> int: return int(round((-60.0 + run - CX) / PITCH))
func miss() -> float: return pocket_x(nearest()) - CX

func press(_p: Vector2) -> void:
	if dropped >= 0.0 or ending >= 0.0 or got >= want_n: return
	if full.has(nearest()): return
	if absf(miss()) > PL / 2.0 - 16.0: misses += 1; pop("Wait for a pocket", Vector2(CX, BELT.position.y - 8.0), GOLD); Sfx.play("fumble", 0.4); return
	dropped = 0.0; in_pocket = nearest(); full[in_pocket] = -miss(); Sfx.play("card", 0.5)

func _process(dt: float) -> void:
	super(dt)
	if over: _chain(minf(dt, 0.05))                                         # the last pack still goes through the jaws after the work is done
func _chain(dt: float) -> void:
	var was := run; run += SPEED * dt; jaw = maxf(0.0, jaw - dt * 5.0)
	for pf in puffs.duplicate():
		pf.t += dt
		if pf.t > 0.6: puffs.erase(pf)
	for k in full.keys():
		var x := pocket_x(k); var x0 := x - (run - was)
		for e in [PL / 2.0 - 4.0, -PL / 2.0 + 4.0]:                         # the jaws come down on the leading end, then the trailing end
			if x + e >= JX and x0 + e < JX:
				jaw = 1.0; Sfx.play("clack", 0.4); thump(1.2)
				for j in 4: puffs.append({"p": Vector2(JX + rng.randf_range(-6.0, 6.0), BELT.position.y + 10.0 + j * 24.0), "t": 0.0})
		if x > 440.0: full.erase(k); out += 1; Sfx.play("card", 0.3)
func tick(dt: float) -> void:
	_chain(dt)
	if dropped < 0.0: return
	dropped += dt / 0.12
	if dropped < 1.0: return
	dropped = -1.0; var off := float(full[in_pocket]); in_pocket = -1
	var q := near(off, 0.0, tol, 24.0); sum += q; got += 1; Sfx.play("clack", 0.4)
	word(q, "Right in the middle", "A little off center", "Too far to one side", Vector2(CX, BELT.position.y - 8.0))
	if got < want_n: next_step("Now the next pocket, when it is under the chute.")
	else: mark("Drops", sum / float(want_n)); mark("No misses", 1.0 - 0.25 * misses); hint = "The machine wraps and seals the rest."; wrap_up(0.12)

func paint() -> void:
	## 0.92.0: the wrapping machine from above, in polished steel and brass: a chain of pockets running along its bed, the oak chute of
	## cards over it, the roll of foil that wraps each pack, the hot jaws that seal both ends, and the tray the sealed packs come out on.
	var fc := snap(foil); var fr := String(step_of(fc)[0])
	blk(BELT.position.x, BELT.position.y - 8, BELT.size.x, BELT.size.y + 16, "steel", 2); R(BELT.position.x, BELT.position.y, BELT.size.x, BELT.size.y, P("steel", 0))
	for k in 60: var lx := fposmod(k * 8.0 + run, 480.0) - 44.0; if lx < 396.0: R(lx, BELT.position.y + 2, 3, 3, P("steel", 3)); R(lx, BELT.end.y - 5, 3, 3, P("steel", 3))
	var k0 := nearest() - 3
	for k in range(k0 - 1, k0 + 7):
		var x := pocket_x(k); var r := Rect2(x - PL / 2.0, BELT.position.y + 10, PL, BELT.size.y - 20)
		if r.end.x < -44.0 or r.position.x > 400.0: continue
		blk(r.position.x - 3, r.position.y - 3, r.size.x + 6, r.size.y + 6, "steel", 3); R(r.position.x, r.position.y, r.size.x, r.size.y, P("steel", 1)); R(r.position.x, r.position.y, r.size.x, 1, P("steel", 0))
		if full.has(k) and k != in_pocket:
			var c := Vector2(x + float(full[k]), r.get_center().y)
			if x < WRAP: _cards(c, 1.0)
			else:
				var seal0 := x + PL / 2.0 - 4.0 >= JX; var seal1 := x - PL / 2.0 + 4.0 >= JX                 # wrapped: the foil over the cards, a crimped seam at each end once the jaws have been
				R(r.position.x + 2, r.position.y + 4, r.size.x - 4, r.size.y - 8, P(fr, 0)); R(r.position.x + 3, r.position.y + 5, r.size.x - 6, r.size.y - 10, fc); R(r.position.x + 3, r.position.y + 5, r.size.x - 6, 2, tone(fc, 2)); R(r.position.x + 3, r.end.y - 8, r.size.x - 6, 3, tone(fc, -1))
				shop_mark(c, 13.0)
				for e in 2:
					if not [seal1, seal0][e]: continue
					var ex := r.position.x + 3.0 if e == 0 else r.end.x - 11.0
					R(ex, r.position.y + 5, 8, r.size.y - 10, tone(fc, -2)); for j in 11: R(ex + (j % 2) * 4, r.position.y + 7 + j * 6, 4, 3, P("gold", 4))
	blk(WRAP - 12, BELT.position.y - 22, 24, BELT.size.y + 44, "steel", 3); cylv(WRAP - 8, BELT.position.y - 18, 16, BELT.size.y + 36, fr, 3)      # the roll of foil over the bed
	for by in [BELT.position.y - 22.0, BELT.end.y + 10.0]: ballm(WRAP, by + 6.0, 4, "brass", 3)
	var hot := P("fire", 3) if jaw > 0.4 else P("copper", 3)
	blk(JX - 7, BELT.position.y - 16, 14, BELT.size.y + 32, "steel", 3); R(JX - 5, BELT.position.y - 14, 10, BELT.size.y + 28, hot); R(JX - 1, BELT.position.y - 14, 2, BELT.size.y + 28, tone(hot, 1))
	glow(Vector2(JX, BELT.get_center().y), 40.0, P("fire", 3), 0.12 + 0.3 * jaw)
	for by in [BELT.position.y - 22.0, BELT.end.y + 8.0]: blk(JX - 12, by, 24, 14, "steel", 2); ballm(JX, by + 7.0, 3, "brass", 3)
	for pf in puffs: disc(float(pf.p.x), float(pf.p.y) - float(pf.t) * 14.0, 3.0 + float(pf.t) * 6.0, Color(P("foam", 1), 0.5 * (1.0 - float(pf.t) / 0.6)))
	blk(CX - 36, BELT.position.y - 46, 72, 40, "wood", 3); R(CX - 32, BELT.position.y - 42, 64, 32, P("wood", 0))      # the chute, and the cards waiting in it
	for sx in [CX - 34.0, CX + 30.0]: R(sx, BELT.position.y - 6, 4, BELT.size.y + 12, Color(P("brass", 3), 0.6))           # two rails mark where the chute drops
	var ready: bool = dropped < 0.0 and got < want_n
	if ready: _cards(Vector2(CX, BELT.position.y - 26.0), 0.42)
	elif dropped >= 0.0: _cards(Vector2(CX, lerpf(BELT.position.y - 26.0, BELT.get_center().y, dropped)), lerpf(0.42, 1.0, dropped))
	if ready and absf(miss()) <= tol and not full.has(nearest()): R(CX - 34, BELT.position.y - 6, 68, 2, P("gold", 4)); R(CX - 34, BELT.end.y + 4, 68, 2, P("gold", 4)); cue_ring(Vector2(CX, BELT.position.y - 26.0), 30.0)
	blk(384, BELT.position.y - 14, 60, BELT.size.y + 28, "steel", 2); R(388, BELT.position.y + 4, 14, BELT.size.y - 8, P("ink", 0)); rivet(396, BELT.position.y - 9, "brass"); rivet(396, BELT.end.y + 7, "brass")      # 1.7.1: the hood the packs go off into
	blk(330, BELT.end.y + 18, 62, 40, "wood", 2); R(333, BELT.end.y + 21, 56, 34, P("wood", 1))           # the tray the sealed packs come out on
	for k in mini(out, 4): var ty := BELT.end.y + 30 - k * 3; R(338, ty, 46, 20, P(fr, 0)); R(339, ty + 1, 44, 18, fc); R(339, ty + 1, 44, 1, tone(fc, 2))
	if want_n > 1:
		for k in want_n: ballm(CX - (want_n - 1) * 6.0 + k * 12.0, BELT.end.y + 24.0, 3, "leaf" if k < got else ("gold" if k == got else "stone"), 4 if k <= got else 1)      # a pip for every pack of the run

func _cards(c: Vector2, sq: float) -> void:
	## The stack of cards, from above: in the chute it is seen end on, in the pocket it lies flat, the top one back up.
	var h := roundf(60.0 * sq); shadow_r(c.x - 20, c.y - h / 2.0 + 2.0, 44, h, 0.3)
	for j in 3: R(c.x - 22 + j, c.y - h / 2.0 - j, 44, h, P("ink", 0)); R(c.x - 21 + j, c.y - h / 2.0 - j + 1.0, 42, h - 2.0, P("ui_paper", 2 + (j % 2)))
	if sq > 0.8: card_back(Rect2(c.x - 18, c.y - h / 2.0 + 1.0, 40, h - 4.0))
