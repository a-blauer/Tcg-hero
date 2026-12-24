class_name Aims
extends Control
## 1.14.0: the two things a shop saves up for, on the note at the left under the task: the next travel tool, and the Grand Card Hall. A picture, a name and a
## bar each. They come onto the note one at a time (the tool after the first sale, the Hall once its first stage is the goal) and are left off underground.
const ROW := 21
var rows := []; var t := 0.0; var was := ""; var glow := {}
func _init() -> void: mouse_filter = Control.MOUSE_FILTER_PASS; custom_minimum_size = Vector2(124, 0)
static func now(underground := false) -> Array:
	## [[key, picture, name, words, share, what the tooltip says], ...]
	var out := []
	if G.state.is_empty() or underground or G.has_meta("yard"): return out
	var wait := Travel.waiting(); var z := Travel.next()
	if not wait.is_empty(): out.append(["tool", Travel.icon(String(wait[0]), 16), Travel.name_of(String(wait[0])), "Ready", 1.0, "Pick it up at %s." % Travel.shop()])
	elif z != "" and (int(G.state.journal) >= 3 or not Travel.bought().is_empty()):
		var p := Travel.price(z); var have := mini(G.funds(), p); out.append(["tool", Travel.icon(z, 16), Travel.name_of(z), "%s / %s" % [Coin.s(have), Coin.s(p)], float(have) / maxf(1.0, float(p)), "Gets you into %s. %s sells it for %s gold." % [String(DB.BIOME[z].name), Travel.shop(), Coin.s(p)]])
	if not GrandHall.finished() and (GrandHall.stage() > 0 or not GrandHall.fund().is_empty() or int(G.state.journal) >= 11):
		out.append(["hall", UIKit.sprite("travel16", "hall"), String(GrandHall.next().name).trim_prefix("The "), "%d%%" % int(floorf(GrandHall.share() * 100.0)), GrandHall.share(), "Stage %d of %d of the Grand Card Hall. %s" % [GrandHall.stage() + 1, GrandHall.STAGES.size(), String(GrandHall.next().gives)]])
	return out
func tick(dt: float, underground: bool) -> bool:
	## Looked over twice a second. Returns true when the note has to be laid out again.
	t -= dt
	for k in glow.keys(): glow[k] = float(glow[k]) - dt; queue_redraw(); if float(glow[k]) <= 0.0: glow.erase(k)
	if t > 0.0: return false
	t = 0.5; var had := rows.size(); var full := {}
	for r in rows: full[r[0]] = float(r[4])
	rows = now(underground); var key := str(rows.map(func(r): return [r[2], r[3], snappedf(float(r[4]), 0.01)]))
	if key == was: return false
	for r in rows: if full.has(r[0]) and float(full[r[0]]) < 1.0 and float(r[4]) >= 1.0: glow[r[0]] = 3.0      # there is enough at last
	was = key; tooltip_text = "\n".join(rows.map(func(r): return "%s: %s" % [r[2], r[5]])); custom_minimum_size.y = rows.size() * ROW + (3 if not rows.is_empty() else 0); visible = not rows.is_empty(); queue_redraw(); return had != rows.size()
func _draw() -> void:
	var f: Font = DB.fonts["Jersey10-Regular"]; var ci := get_canvas_item(); var y := 3.0
	if not rows.is_empty(): for x in range(0, int(size.x), 4): FxDraw.px(ci, Vector2(x, 0), Color(UIKit.INK, 0.35))
	for r in rows:
		var lit: bool = glow.has(r[0]) and fmod(float(glow[r[0]]), 0.6) > 0.3; var full: bool = float(r[4]) >= 1.0
		if r[1] != null: draw_texture(r[1], Vector2(-2, y))
		draw_string(f, Vector2(17, y + 8), String(r[2]), HORIZONTAL_ALIGNMENT_LEFT, size.x - 50, 11, UIKit.INK); draw_string(f, Vector2(size.x - 44, y + 8), String(r[3]), HORIZONTAL_ALIGNMENT_RIGHT, 44, 11, Color("2f6b2c") if full else Color(UIKit.INK, 0.8))
		var w := size.x - 18.0; draw_rect(Rect2(17, y + 11, w, 5), UIKit.INK); draw_rect(Rect2(18, y + 12, w - 2, 3), Color("b9a37c")); var n := roundf((w - 2.0) * float(r[4]))
		if n >= 1.0:
			var c := Color("f6d24a") if lit else (Color("4f9a3e") if full else (Color("d98a2b") if r[0] == "tool" else Color("4a78c0"))); draw_rect(Rect2(18, y + 12, n, 3), c); draw_rect(Rect2(18, y + 12, n, 1), c.lightened(0.35))
		y += ROW
