class_name WorkStirMuller
extends WorkGame
## The Muller and Slab, seen from above. The pigment is mulled into the oil under a heavy glass muller, round and round,
## until no grit is left in it. Hold the mouse down on the slab and rub where the grit is. Rub too fast and the paste flies
## off the stone; go on rubbing paste that is already smooth and it is overworked, and goes thin. Then take the knife,
## scrape it all up, and carry it to the jar.

const SLAB := Rect2(28, 48, 234, 168)
const C := 4                    # the size of one patch of the slab
const GW := 59
const GH := 42
const MR := 16.0                # the muller's foot
const MID := Vector2(145, 132)
const JAR := Vector2(322, 172)
const KNIFE0 := Vector2(322, 228)           # where the knife lies
const ALLOW := 900.0                       # how much rubbing of smooth paste it will stand, and how much more ruins it
const RUIN := 1100.0
var film := PackedFloat32Array()   # how much paste lies on each patch of the slab
var grit := []                  # the specks still to be ground
var total := 0.0
var mull := MID + Vector2(52, 34)  # where the muller stands
var on := false
var went := 0.0                 # how far the muller has gone since the last look
var fast := 0.0
var spill := 0.0
var said := 0.0
var drops := []
var worn := 0.0                 # how far the muller has gone over paste with no grit left under it
var told := false
var knife := KNIFE0
var scraping := false           # the knife is out: the mulling is done
var on_knife := false
var load := 0.0                 # paste on the blade
var total0 := 1.0
var in_jar := 0.0
var dark := Color("3a2a6e")
var bit_col := Color("b8324a")
var art: FieldArt                # 0.92.9: the paste drawn as pixel art in whole pixels, not as a grid of blocks (src/field_art.gd)
var art_p0 := Color(0, 0, 0, 0)

func begin() -> void:
	view = "top"; steps = ["Grind the paste until the grit is gone", "Scrape it up and carry it to the jar"]; hint = "Hold the mouse down on the slab and rub where the grit is."
	tool_note = "Can't spill. Stop when it is smooth, or the ink gets thin."
	if opts.has("dark"): dark = opts.dark
	if opts.has("bit"): bit_col = opts.bit
	film.resize(GW * GH)
	for i in GW * GH:
		var c := SLAB.position + Vector2((i % GW) * C + 2, (i / GW) * C + 2)
		if c.distance_to(MID) < 27.0 + 4.0 * sin(c.angle_to_point(MID) * 3.0): film[i] = 1.0
	for i in 46:
		var a := rng.randf() * TAU; grit.append({"p": MID + Vector2.RIGHT.rotated(a) * sqrt(rng.randf()) * 24.0, "hp": 1.0})
	total = float(grit.size())
	art = FieldArt.new(GW * C, GH * C, C, PackedFloat32Array([0.1, 0.38, 0.7]), 0.12, 9.0, 7)

func ground() -> float:
	var left := 0.0
	for g in grit: left += float(g.hp)
	return 1.0 - left / total
func body() -> float: return 1.0 - clampf((worn - ALLOW) / RUIN, 0.0, 1.0)
func ready() -> bool: return ground() >= 0.6 and not scraping
func left_on_slab() -> float:
	var n := 0.0
	for f in film: n += f
	return n

func press(p: Vector2) -> void:
	if ending >= 0.0: return
	if p.distance_to(knife) < 22.0 or (not scraping and Rect2(KNIFE0.x - 40, KNIFE0.y - 14, 80, 28).has_point(p)):
		if not scraping:
			if not ready(): pop("Still gritty", KNIFE0 + Vector2(0, -20), GOLD); return
			_take_knife()
		on_knife = true; Sfx.play("grab", 0.4)
	elif not scraping and SLAB.grow(8).has_point(p): on = true; Sfx.play("grab", 0.3); _rub(p)
func release(_p: Vector2) -> void: on = false; on_knife = false
func moved(p: Vector2, _rel: Vector2) -> void:
	if on and held and not scraping: _rub(p)
	elif on_knife and held: _scrape(p)

func _rub(p: Vector2) -> void:
	var to := Vector2(clampf(p.x, SLAB.position.x + 8.0, SLAB.end.x - 8.0), clampf(p.y, SLAB.position.y + 8.0, SLAB.end.y - 8.0)); var d := to - mull; var n := d.length(); mull = to; went += n
	if n <= 0.0: return
	var any := false
	for g in grit.duplicate():                                            # what is under the muller is ground, and dragged a little way with it
		if (g.p as Vector2).distance_to(mull) > MR: continue
		any = true
		g.hp = float(g.hp) - n / 70.0; g.p = Vector2(clampf(g.p.x + d.x * 0.3, SLAB.position.x + 4.0, SLAB.end.x - 4.0), clampf(g.p.y + d.y * 0.3, SLAB.position.y + 4.0, SLAB.end.y - 4.0))
		if float(g.hp) <= 0.0: grit.erase(g)
	var cx := int((mull.x - SLAB.position.x) / C); var cy := int((mull.y - SLAB.position.y) / C)
	for yy in range(maxi(0, cy - 5), mini(GH, cy + 6)):                   # and the paste is spread thin wherever it goes
		for xx in range(maxi(0, cx - 5), mini(GW, cx + 6)):
			if Vector2(xx - cx, yy - cy).length() <= 4.2 and film[yy * GW + xx] < 0.55: film[yy * GW + xx] = 0.55
	if not any:                                                           # nothing but smooth paste under it: every stroke now works the oil out of it
		worn += n
		if worn > ALLOW and not told: told = true; pop("You ground it too much. The ink is getting thin.", mull + Vector2(0, -24), RED); Sfx.play("fumble", 0.4)
	if step == 0 and grit.is_empty(): Sfx.play("beat_perfect", 0.5); next_step("Smooth. Stop now and scrape it up with the knife.")

func _take_knife() -> void:
	## The mulling is over: it is judged as it lies, and the rest is carrying it to the jar.
	var gq := near(ground(), 1.0, 0.02, 0.4); mark("Grinding", gq); mark("Body", body()); mark("Saved", 1.0 - spill); scraping = true; on = false; total0 = maxf(1.0, left_on_slab())
	word(minf(gq, body()), "Smooth and rich", "Slightly rough" if gq < body() else "Slightly thin", "Gritty" if gq < body() else "Too thin", MID + Vector2(0, -40))
	if step == 0: step = 1; stepped.emit()
	hint = "Drag the knife through the paste, then carry it to the jar."; stepped.emit()

func _scrape(p: Vector2) -> void:
	knife = Vector2(clampf(p.x, 10.0, 380.0), clampf(p.y, 30.0, 250.0)); var cx := int((knife.x - SLAB.position.x) / C); var cy := int((knife.y - SLAB.position.y) / C); var took := 0.0
	for yy in range(maxi(0, cy - 4), mini(GH, cy + 5)):                   # the blade lifts whatever it passes over
		for xx in range(maxi(0, cx - 4), mini(GW, cx + 5)):
			if film[yy * GW + xx] > 0.0: took += film[yy * GW + xx]; film[yy * GW + xx] = 0.0
	if took > 0.0:
		load += took
		if fmod(load, 12.0) < took: Sfx.play("grind", 0.25)
		if left_on_slab() < total0 * 0.1:                                 # the last smears come up with it
			for i in film.size(): load += film[i]; film[i] = 0.0
	if load > 0.0 and knife.distance_to(JAR) < 24.0:
		in_jar += load; load = 0.0; Sfx.play("pour", 0.4); pop("In the jar", JAR + Vector2(0, 40), GREEN)
		if left_on_slab() <= 0.0:
			hint = "It's in the jar."; on_knife = false; wrap_up(0.7); var worst := 1.0
			for sc in scores: worst = minf(worst, float(sc[1]))
			result_q = 0.5 * worst + 0.5 * result_q                           # gritty, thin or half of it lost: an ink is judged as much by its worst fault as by the rest
		else: say("There is more on the slab.")
	elif load > 0.0 and left_on_slab() <= 0.0: say("That is all of it. Carry it to the jar.")

func tick(dt: float) -> void:
	for d in drops.duplicate():
		d.p += d.v * dt; d.t += dt
		if d.t > 0.5: drops.erase(d)
	if scraping:
		return
	var v := went / maxf(dt, 0.001); went = 0.0; said -= dt
	if v > 150.0 and fmod(age, 0.22) < dt: Sfx.play("grind", 0.2)
	fast = fast + dt if v > 640.0 else maxf(0.0, fast - dt * 2.0)
	if fast > 0.12:                                                       # too fast: it flies off the stone
		spill = minf(1.0, spill + dt * 0.35)
		for j in 2: drops.append({"p": mull, "v": Vector2.RIGHT.rotated(rng.randf() * TAU) * rng.randf_range(120.0, 220.0), "t": 0.0})
		if said <= 0.0: said = 0.8; pop("Too fast. Paste is flying off.", mull + Vector2(0, -24), RED); Sfx.play("fumble", 0.4)

func paint() -> void:
	## 0.92.0: a marble slab from above, the paste on it in three tones (thick, spread, thin), the glass muller, the jar and the palette knife.
	var g := ground(); var thin := 1.0 - body(); var paste := bit_col.darkened(0.15).lerp(dark, 0.25 + 0.75 * g).lerp(Color("b9b0a8"), thin * 0.45)
	shadow_r(SLAB.position.x - 1, SLAB.position.y + 4, SLAB.size.x + 8, SLAB.size.y + 6, 0.3)
	blk(SLAB.position.x - 4, SLAB.position.y - 4, SLAB.size.x + 8, SLAB.size.y + 8, "marble", 2, true); R(SLAB.position.x, SLAB.position.y, SLAB.size.x, SLAB.size.y, P("marble", 3))
	for vein in [[Vector2(30, 0), Vector2(14, 70), Vector2(40, 168)], [Vector2(150, 0), Vector2(176, 90), Vector2(160, 168)]]:      # two veins through the stone
		line(SLAB.position + vein[0], SLAB.position + vein[1], 1, P("marble", 2)); line(SLAB.position + vein[1], SLAB.position + vein[2], 1, P("marble", 2))
	var pr := step_of(paste); var p0 := P(String(pr[0]), int(pr[1])); var p1 := tone(p0, 1); var p2 := tone(p0, 2)
	if art_p0 != p0:                                                      # 0.92.9: the paste in three tones (thin, spread, thick), its edges lit and shaded
		art_p0 = p0; art.fills = [p2, p1, p0]; art.lit = [tone(p2, 1), tone(p2, 1), tone(p1, 2)]
		art.dark = [tone(p2, -2), tone(p0, -1), tone(p0, -1)]; art.step_dark = [null, tone(p1, -1), tone(p0, -1)]; art.redraw_all()
	for i in film.size(): art.set_cell(i, film[i])
	art.update(); draw_texture(art.tex, SLAB.position)
	if g > 0.75 and thin < 0.3 and not scraping:                              # mulled smooth, it takes a shine
		for k in 6: R(MID.x - 30 + k * 11, MID.y - 14 + (k * 7) % 22, 7, 1, Color(P("foam", 1), (g - 0.75) * 1.6))
	if not scraping:
		for sp in grit:                                                                                       # each speck of grit, a little round grain lit on its top left
			var gx := roundf(sp.p.x); var gy := roundf(sp.p.y)
			if float(sp.hp) > 0.6: R(gx - 1, gy, 3, 1, edge_of(bit_col)); R(gx, gy - 1, 1, 3, edge_of(bit_col)); R(gx, gy + 1, 2, 1, edge_of(bit_col)); R(gx, gy, 1, 1, bit_col); R(gx - 1, gy, 1, 1, tone(bit_col, 1)); R(gx, gy - 1, 1, 1, tone(bit_col, 2))
			else: R(gx, gy, 2, 2, edge_of(bit_col)); R(gx, gy, 1, 1, tone(bit_col, 1))
	for d in drops: R(float(d.p.x), float(d.p.y), 2, 2, paste)
	# the muller: a heavy glass cone, seen from above, the paste showing through its foot. Set aside once the knife is out
	var mp := mull if not scraping else Vector2(SLAB.end.x - 22.0, SLAB.position.y + 22.0); var lift := 0.0 if on and held else 2.0
	shadow_e(mp.x + 2, mp.y + 4, MR, MR * 0.8)
	spr_c("muller_top", Vector2(mp.x, mp.y - lift))                                                     # 0.92.9: drawn glass, lit from the top left
	if not (on and held) and not scraping and step == 0: cue_ring(Vector2(mp.x, mp.y - lift), MR + 4.0)
	# beside the slab: how much more working the paste will take before it goes thin
	meter_h(270, 76, 104, clampf(worn / (ALLOW + RUIN), 0.0, 1.0), 0.0, ALLOW / (ALLOW + RUIN), "Ground too much")
	# the jar: glass, seen from above, filling
	shadow_e(JAR.x + 2, JAR.y + 4, 24, 20); ringm(JAR.x, JAR.y, 24, 4, "ice", 3); disc(JAR.x, JAR.y, 20, P("slate", 1))
	var jf := clampf(in_jar / total0, 0.0, 1.0)
	if jf > 0.0: disc(JAR.x, JAR.y, roundf(8.0 + 12.0 * jf), paste); disc(JAR.x - 4, JAR.y - 5, roundf(2.0 + 3.0 * jf), tone(paste, 1))
	R(JAR.x - 14, JAR.y - 17, 6, 2, P("foam", 1))
	if scraping and load > 0.0 and ending < 0.0: cue_ring(JAR, 28.0)
	# the palette knife: a broad springy blade in a walnut handle. It lies by the jar until the mulling is done
	var kp := knife; var can := ready() or scraping
	if not scraping: blk(KNIFE0.x - 42, KNIFE0.y - 14, 84, 28, "wood_dark", 2 if can else 1, true)
	shadow_r(kp.x - 17, kp.y - 1, 30, 8, 0.25)
	poly(PackedVector2Array([kp + Vector2(-20, -5), kp + Vector2(8, -5), kp + Vector2(8, 4), kp + Vector2(-16, 4)]), P("steel", 0)); poly(PackedVector2Array([kp + Vector2(-18, -4), kp + Vector2(7, -4), kp + Vector2(7, 3), kp + Vector2(-15, 3)]), P("steel", 4 if can else 2)); R(kp.x - 16, kp.y - 4, 22, 1, P("steel", 5))
	blk(kp.x + 8, kp.y - 4, 26, 7, "wood", 3 if can else 1); rivet(kp.x + 11, kp.y - 2, "brass")
	if load > 0.0: var lw := clampf(4.0 + 14.0 * load / total0, 4.0, 18.0); R(kp.x - 15, kp.y - 8, lw, 6, paste); R(kp.x - 15, kp.y - 8, lw, 1, tone(paste, 1))
	if can and not (on_knife and held) and ending < 0.0 and (scraping or grit.is_empty()): cue_ring(kp, 20.0)

func prize(c: Vector2) -> Vector2: return show_ink(c, dark, batch)
