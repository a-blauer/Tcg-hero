class_name WorkMatCards
extends WorkMat
## The third Mat Loom: a chain of punched cards lifts the threads and the shuttle flies by itself, back and forth, without stopping. All it
## wants is the beat: swing the beater each time the shuttle lands in its box. Keep time and the cloth is tight.

const SETS := [["000001", "000011", "000111", "001111", "011111", "001111", "000111", "000011"], ["100001", "110011", "011110", "001100", "011110", "110011"], ["111000", "011100", "001110", "000111", "001110", "011100"], ["000011", "011011", "011000", "000000", "110000", "110110", "000110", "000000"]]
const ROWS := 8
const T := 0.42                 # seconds from box to box
var set8 := []
var at0 := 0
var ph := 0.0                   # how far the shuttle is across
var hit := false                # this landing has been beaten
var n := 0
var sum := 0.0
var streak := 0
var loose := []

func begin() -> void:
	view = "top"; runs_on = true; row_h = 13.0; steps = ["Beat each time the shuttle lands"]; hint = "Click as the shuttle lands in its box, side to side."
	tool_note = "The cards set the pattern. %d batches a run." % batch if batch > 1 else "The cards set the pattern."
	var k: int = int(last_piece.get("set", rng.randi() % SETS.size())); set8 = SETS[k]; set_meta("k", k); dye = last_piece.get("dye", DYES[rng.randi() % DYES.size()]); at0 = int(last_piece.get("at0", 0)); ph = float(last_piece.get("ph", -0.4)); from_left = bool(last_piece.get("from_left", true)); streak = int(last_piece.get("streak", 0))
	for i in mini(3, (last_piece.get("rows", []) as Array).size()): rows.append(last_piece.rows[(last_piece.rows as Array).size() - 3 + i])
func leave(c: Dictionary) -> void: c["set"] = get_meta("k"); c["dye"] = dye; c["at0"] = at0 + n; c["ph"] = ph; c["from_left"] = from_left; c["rows"] = rows.duplicate(); c["streak"] = streak
func half(i: int) -> String: return set8[(at0 + i) % set8.size()]
func press(_p: Vector2) -> void:
	if hit: return
	var err := (ph - 1.0) * T; if err < -0.2: pop("Wait for it to land", home(not from_left) + Vector2(0, -16), GOLD); return
	var q := near(err, 0.0, 0.065 * ease, 0.11); hit = true; sum += q; streak = streak + 1 if q > 0.8 else 0; beat = 1.0; word(q, "Right on the beat", "Near the beat", "Early" if err < 0.0 else "Late", home(not from_left) + Vector2(0, -18)); Sfx.play("thud", 0.45)
func tick(dt: float) -> void:
	beat = move_toward(beat, 0.0, dt * 5.0); var was := ph; ph += dt / T
	if was < 1.0 and ph >= 1.0: Sfx.play("clack", 0.35)
	if was < 0.0 and ph >= 0.0: Sfx.play("dash", 0.12)
	if ph >= 1.34:                                                         # the threads change and it flies back: a row the beater missed stays loose
		if not hit: streak = 0; pop("Missed the beat", Vector2(MAT.get_center().x, fell() - 10.0), RED)
		rows.append(half(n)); n += 1; from_left = not from_left; ph = -0.02 - 0.0; hit = false
		if n >= ROWS: mark("Timing", sum / ROWS); wrap_up(0.05)
func fell() -> float: return MAT.end.y - minf(rows.size(), 6.0) * row_h
func loom_front() -> void:
	var keep := rows; rows = keep.slice(-6); super(); rows = keep              # the cloth winds on to the front beam as it grows
func paint() -> void:
	fly = clampf(ph, 0.0, 1.0); loom_back(half(n)); boxes(); weft(); loom_front(); var l := home(not from_left); var h := shuttle_at(); shuttle(h.x, h.y - (2.0 if ph >= 1.0 and ph < 1.1 else 0.0))
	if ph > 0.2 and not hit: var k := clampf((1.0 - ph) / 0.8, 0.0, 1.0); ring(l.x, l.y, 16.0 + 26.0 * k, 2, Color(P("gold", 4), 0.4 + 0.6 * (1.0 - k)))      # a ring that closes as it comes in: beat as it shuts
	for i in 7:                                                                # the chain of cards climbing over the top of the loom, the one in use in the middle
		var x := MAT.position.x + 8 + i * 35 - (clampf(ph - 1.0, 0.0, 0.34) / 0.34) * 35.0
		if x < MAT.position.x - 20 or x > MAT.end.x - 24: continue
		var on := i == 3; blk(x, 14, 32, 26, "ui_paper", 3 if on else 2)
		for c in 6: R(x + 4 + c * 4, 19, 3, 3, P("ink", 0) if half(n + i - 3 + set8.size())[c] == "1" else P("ui_paper", 1)); R(x + 4 + c * 4, 31, 3, 3, P("ink", 0) if half(n + i - 3 + set8.size())[5 - c] == "1" else P("ui_paper", 1))
		if i < 6: line(Vector2(x + 32, 20), Vector2(x + 35, 20), 1, P("cloth_red", 3)); line(Vector2(x + 32, 34), Vector2(x + 35, 34), 1, P("cloth_red", 3))
	cylh(MAT.position.x - 20, 40, MAT.size.x + 40, 7, "brass", 3)
	for i in ROWS: ballm(MAT.get_center().x - (ROWS - 1) * 5.0 + i * 10.0, MAT.end.y + 34.0, 3, "leaf" if i < n else "stone", 4 if i < n else 1)
