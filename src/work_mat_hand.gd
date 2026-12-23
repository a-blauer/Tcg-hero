class_name WorkMatHand
extends WorkMat
## The first Mat Loom. The pattern strip shows the next row. Lift the threads it shows in the bright color (the loom lifts the matching ones
## on the far side), then throw the shuttle. The threads stay as you left them, so a row like the last needs only what has changed.

const PATTERNS := [["000001", "000111", "011111", "000111", "000001"], ["100001", "010010", "001100", "010010", "100001"], ["111000", "011100", "001110", "000111", "000011"], ["010010", "001111", "111111", "001111", "010010"], ["110011", "100001", "001100", "100001", "110011"]]
var want := []
var lift := "000000"
var paint_to := -1              # what the button being held is setting threads to
var last_c := -1
var sum := 0.0
const TABS_Y := 44.0

func begin() -> void:
	view = "top"; row_h = 24.0; want = PATTERNS[rng.randi() % PATTERNS.size()]; dye = DYES[rng.randi() % DYES.size()]; steps = ["Lift the threads the pattern shows", "Throw the shuttle", "Weave all five rows"]
	hint = "Click the threads to match the pattern, then the shuttle."
func col_at(p: Vector2) -> int: return int(floorf((p.x - MAT.position.x) / CW)) if p.x >= MAT.position.x and p.x < MAT.end.x and p.y > TABS_Y - 22.0 and p.y < fell() else -1
func press(p: Vector2) -> void:
	if fly >= 0.0 or rows.size() >= want.size(): return
	if p.distance_to(home(from_left)) < 24.0:
		var row: String = want[rows.size()]; var ok := 0
		for i in 6: ok += 1 if row[i] == lift[i] else 0
		var q: float = [0.0, 0.0, 0.0, 0.0, 0.2, 0.55, 1.0][ok]; sum += q; word(q, "Matches the pattern", "One thread off", "Doesn't match the pattern", Vector2(MAT.get_center().x, fell() - 16.0)); throw()
		if step == 0: next_step("There it goes.")
		return
	var c := col_at(p)
	if c < 0: return
	var i := c if c < 6 else 11 - c; paint_to = 0 if lift[i] == "1" else 1; _lift(i)
func _lift(i: int) -> void: lift[i] = "1" if paint_to == 1 else "0"; last_c = i; Sfx.play("ui_click", 0.35)
func release(_p: Vector2) -> void: paint_to = -1; last_c = -1
func moved(p: Vector2, _rel: Vector2) -> void:
	if not held or paint_to < 0: return
	var c := col_at(p)
	if c < 0: return
	var i := c if c < 6 else 11 - c
	if i != last_c and int(lift[i]) != paint_to: _lift(i)

func tick(dt: float) -> void:
	beat = move_toward(beat, 0.0, dt * 5.0)
	if fly >= 0.0:
		fly += dt / 0.24
		if fly >= 1.0:
			fly = -1.0; weave(lift)
			if rows.size() >= want.size(): mark("Pattern", sum / want.size()); step = steps.size(); hint = "The mat is woven."; wrap_up(0.6)
			else:
				if step == 1: step = 2
				hint = "Now the next row of the pattern."; stepped.emit()
func paint() -> void:
	loom_back(lift); boxes(); weft(); loom_front()
	var r := mini(rows.size(), want.size() - 1); var done := rows.size() >= want.size()
	blk(MAT.position.x - 4, TABS_Y - 26, MAT.size.x + 8, 17, "brass", 3)                                        # the pattern strip: the row to weave next
	if not done: cells(want[r], MAT.position.x, TABS_Y - 22, CW, 9)
	for c in N:                                                                                           # a toggle over every group of threads: up is lifted
		var on := bit(lift, c); var x := MAT.position.x + c * CW; var good: bool = done or bit(want[r], c) == on
		blk(x + 3, TABS_Y - (4 if on else 0), CW - 6, 12, dye[1] if on else "wood", 3); R(x + 6, TABS_Y + 3 - (4 if on else 0), CW - 12, 1, P(dye[1] if on else "wood", 1))
		if not good and fly < 0.0: R(x + CW / 2.0 - 1, TABS_Y - 8, 3, 2, P("gold", 4))
	var h := shuttle_at(); shuttle(h.x, h.y)
	if fly < 0.0 and not done and lift == want[r]: cue_ring(h, 20.0)
	blk(337, 176, 58, 58, "brass", 3); R(340, 179, 52, 52, P("ui_paper", 3))                                  # the whole pattern on its card, with the row in hand marked
	for i in want.size(): cells(want[i], 342, 223 - i * 10.0 - 4, 4, 8, 1.0 if i <= rows.size() else 0.45)
	if not done: R(338, 218 - r * 10.0, 2, 10, P("cloth_red", 3)); R(392, 218 - r * 10.0, 2, 10, P("cloth_red", 3))
