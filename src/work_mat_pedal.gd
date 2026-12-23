class_name WorkMatPedal
extends WorkMat
## The second Mat Loom: four pedals, each tied to a set of threads. Press the pedal whose pattern matches the next row, and the shuttle
## throws itself. The rows to come are on the strip, so a quick foot can be ready for the next.

const TIES := [["000001", "000111", "011111", "110001"], ["100001", "010010", "001100", "111111"], ["110000", "011000", "001100", "000011"], ["010101", "101010", "111000", "000111"]]
const ORDERS := [[0, 1, 2, 3, 3, 2, 1, 0], [3, 0, 1, 2, 2, 1, 0, 3], [0, 1, 0, 2, 2, 3, 2, 1], [2, 3, 1, 0, 0, 1, 3, 2], [1, 3, 0, 3, 2, 0, 2, 1]]
var set4 := []
var want := []
var lift := ""
var good := 0
var foot := -1
var foot_t := 0.0

func begin() -> void:
	view = "top"; row_h = 15.0; set4 = TIES[rng.randi() % TIES.size()]; want = ORDERS[rng.randi() % ORDERS.size()]; dye = DYES[rng.randi() % DYES.size()]
	steps = ["Press the pedal that matches the next row", "Weave all eight rows"]; hint = "Press the pedal that matches the marked row of the pattern."
	tool_note = "The pedals lift the threads. %d batches at a time." % batch if batch > 1 else "The pedals lift the threads for you."
func pedal(i: int) -> Rect2: return Rect2(62 + i * 64, 236, 56, 26)
func press(p: Vector2) -> void:
	if fly >= 0.0 or rows.size() >= want.size(): return
	for i in 4:
		if pedal(i).grow(4).has_point(p):
			var ok: bool = int(want[rows.size()]) == i; good += 1 if ok else 0; lift = set4[i]; foot = i; foot_t = 0.25; throw(); word(1.0 if ok else 0.0, "The right row", "", "Doesn't match the pattern", Vector2(MAT.get_center().x, fell() - 16.0))
			if step == 0: next_step("Now the next row.")
			return
func tick(dt: float) -> void:
	beat = move_toward(beat, 0.0, dt * 6.0); foot_t = maxf(0.0, foot_t - dt)
	if fly >= 0.0:
		fly += dt / 0.2
		if fly >= 1.0:
			fly = -1.0; weave(lift); lift = ""
			if rows.size() >= want.size(): mark("Pattern", float(good) / want.size()); hint = "The mat is woven."; wrap_up(0.45)
func paint() -> void:
	loom_back(lift); boxes(); weft(); loom_front(); var h := shuttle_at(); shuttle(h.x, h.y)
	blk(337, 118, 54, 134, "brass", 3); R(340, 121, 48, 128, P("ui_paper", 3))                              # the pattern card: every row, the one in hand framed
	for i in want.size():
		var y := 234.0 - i * 15.0; cells(set4[int(want[i])], 342, y, 3.67, 12, 0.35 if i < rows.size() else 1.0)
		if i == rows.size(): for q in [Rect2(340, y - 2, 48, 1), Rect2(340, y + 13, 48, 1), Rect2(340, y - 2, 1, 16), Rect2(387, y - 2, 1, 16)]: R(q.position.x, q.position.y, q.size.x, q.size.y, P("cloth_red", 3))
	blk(MAT.position.x - 4, MAT.position.y - 50, MAT.size.x + 8, 17, "brass", 3)
	if rows.size() < want.size(): cells(set4[int(want[rows.size()])], MAT.position.x, MAT.position.y - 46, CW, 9)      # and large, over the threads
	for i in 4:
		var r := pedal(i); var dn := 3.0 if i == foot and foot_t > 0.0 else 0.0; blk(r.position.x, r.position.y + dn, r.size.x, r.size.y - dn, "wood", 4 if dn > 0.0 else 3); R(r.position.x + 4, r.position.y + 5 + dn, 48, 14, P("ink", 0)); cells(set4[i], r.position.x + 5, r.position.y + 6 + dn, 3.84, 12)
