class_name WorkCutBed
extends WorkGame
## What the three big cutters share: a ruled steel bed seen from above on the left, the machine from the side in a frame of
## its own on the right, and the pieces themselves: cards with their creatures on them, or lengths of whatever is being cut.

const PW := 44.0                # a piece's width and height
const PH := 56.0
const BRASS := Color("c9973a")
var stuff := "cards"

func base() -> Color: return {"film": Color("c4dce8"), "leather": Color("a0683c"), "cloth": Color("b0504e"), "board": Color("cfa870"), "cards": PAPER}.get(stuff, Color("c4dce8"))
func sheets_for(cap: int) -> int:
	## How many sheets are in the stack: three cards to a sheet, or two lengths of anything else.
	return clampi(int(ceil(float((opts.get("cards", []) as Array).size()) / 3.0)), 1, cap) if stuff == "cards" else mini(2, cap)
func frame_ramp() -> String: return ["leaf_dark", "leaf_dark", "leaf_dark", "leaf_dark", "cloth_navy", "steel"][clampi(tier, 0, 5)]      # 0.92.0: what the machine is enamelled in, by model
func bed() -> void:
	## 0.92.0: the cutting bed from above: a steel plate ruled in squares, its rim enamelled as the machine is, a brass scale along its top.
	shadow_r(7, 48, 250, 196, 0.3)
	blk(4, 44, 250, 196, frame_ramp(), 2); R(8, 48, 242, 188, P("steel", 2)); R(8, 48, 242, 1, P("steel", 1))
	for k in 13: R(8 + k * 19, 49, 1, 187, P("steel", 1))
	for k2 in 10: R(8, 57 + k2 * 19, 242, 1, P("steel", 1))
	for k3 in 25: R(10 + k3 * 10, 45, 1, 4 if k3 % 5 == 0 else 2, P("brass", 4))
func inset() -> float:
	## The frame the machine is seen from the side in. Gives back the height of its bench.
	return inset_room()
func piece(x: float, y: float, k: int, a := 1.0, round := false, w := PW) -> void:
	## One piece: a card with its creature on it, or a length of the stuff. Die-cut cards have their corners rounded.
	## (0.92.0: each stuff in its own material: clear film, leather, woven cloth, board)
	var r := Rect2(roundf(x), roundf(y), roundf(w), PH)
	if stuff == "cards":
		paperm(r.position.x, r.position.y, r.size.x, r.size.y, 3)
		if a < 1.0: R(r.position.x, r.position.y, r.size.x, r.size.y, Color(P("ui_paper", 3), 1.0 - a))
		if a >= 0.3: round_bg = P("steel", 2); card(r.position.x + 2.0, r.position.y + 2.0, card_at(opts.get("cards", []), k), 1.0, 1.0 - a if a < 1.0 else 0.0, round)
		return
	stuff_patch(r, a)
func stuff_patch(r: Rect2, a := 1.0) -> void:
	## 0.92.0: a length of what is being cut, in its own material.
	var ramp: String = {"film": "ice", "leather": "leather", "cloth": "cloth_red", "board": "wood_light"}.get(stuff, "ice")
	R(r.position.x, r.position.y, r.size.x, r.size.y, Color(P(ramp, 0), a)); R(r.position.x + 1, r.position.y + 1, r.size.x - 2, r.size.y - 2, Color(P(ramp, 3 if stuff != "film" else 4), a))
	R(r.position.x + 1, r.position.y + 1, r.size.x - 2, 1, Color(P(ramp, -1), a))
	match stuff:
		"film": R(r.position.x + 4, r.position.y + 4, 1, r.size.y - 10, Color(P("foam", 2), a)); R(r.position.x + 6, r.position.y + 4, 1, 8, Color(P("foam", 2), a))
		"leather":
			for j in 3: R(r.position.x + 3 + (j * 13) % int(maxf(1.0, r.size.x - 8.0)), r.position.y + 9 + j * 17, 4, 1, Color(P(ramp, 2), a))
		"cloth":
			for j in range(int(r.position.y) + 4, int(r.end.y) - 2, 4): R(r.position.x + 1, j, r.size.x - 2, 1, Color(P(ramp, 2), a))
		_:
			for j in 3: R(r.position.x + 2, r.position.y + 10 + j * 16, r.size.x - 4, 1, Color(P(ramp, 2), a))
func tray(n: int, x := 152.0) -> void:
	## 0.92.0: the tray the cut pieces go into, the pieces stacked in it (no count in words).
	blk(x, 242, 250.0 - x, 18, "wood", 2); R(x + 3, 245, 250.0 - x - 6, 12, P("wood", 1))
	for i in mini(n, 14): R(x + 6 + i * 6, 247, 4, 8, P("ui_paper", 3) if stuff == "cards" else P({"film": "ice", "leather": "leather", "cloth": "cloth_red", "board": "wood_light"}.get(stuff, "ice"), 3)); R(x + 6 + i * 6, 247, 4, 1, P("ui_paper", 4))
