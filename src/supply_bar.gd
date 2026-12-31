class_name SupplyBar
extends Control
## 1.23.0: what is left to work with, along the foot of the bench while you work a station (WorkWindow): fiber in the vat, ore and coal in the furnace,
## cards still to print, cut or restore. A bar for each, as long as the most there has been at this sitting: the bright part is what is there, its end, which
## blinks, what the piece in hand will use. It goes from green to gold to red as it runs down. A machine that has run dry goes on from the shop's stock,
## and its bar says so and turns blue.
##   a row   id (its icon), word, left, per (what one piece takes), stock (more of it in the shop, or -1 if this is the stock), of (what a tooltip calls it)
const R := Rect2(36, 332, 400, 23)      # as wide as the title and the line that says what to do
var win: WorkWindow
var rows := []
var top := {}                        # id -> the longest its bar has had to be
var was := {}                        # id -> what the bar still shows, on its way down to what is left
var t := 0.0; var look := 0.0

func _init(w: WorkWindow) -> void:
	win = w; position = R.position; size = R.size; mouse_filter = Control.MOUSE_FILTER_STOP; z_index = 1; sync()

func gather() -> Array:
	var out := []; var j: Dictionary = win.job; var b: Dictionary = win.b; var g := String(j.get("game", ""))
	if j.get("own", false) or int(b.get("uid", -1)) < 0 or not DB.BUILDINGS.has(String(b.get("type", ""))): return []      # (one thing made from what you hold, or a bench that is not in a shop: there is nothing to run down)
	if j.has("can"):
		match g:
			"press": out.append({"id": "blank_card", "word": "Cards left to print", "left": G.proofs().size(), "per": (j.get("opts", {}).get("cards", []) as Array).size(), "stock": -1, "of": "card"})
			"cut": if j.get("opts", {}).has("cards"): out.append({"id": "blank_card", "word": "Cards left to cut", "left": G.line_at(1).size(), "per": (j.opts.cards as Array).size(), "stock": -1, "of": "card"})
			"crimp": out.append({"id": "booster", "word": "Packs left to seal", "left": Packs.possible(), "per": int(j.get("opts", {}).get("packs", 1)), "stock": -1, "of": "pack"})
			"restore": out.append({"id": "blank_card", "word": "Cards to restore", "left": G.to_restore().size() + G.count("old_card"), "per": 1, "stock": -1, "of": "card"})
	var holds: bool = Loads.loads(b)
	for id in j.get("uses", {}):
		var inside := Loads.n(b, String(id)) if holds else 0; var stock := G.count(String(id)); var per := int(j.uses[id]); if per <= 0: continue
		var nm := String(DB.ITEMS[id][0]) if DB.ITEMS.has(id) else String(id)
		if holds and inside > 0: out.append({"id": String(id), "word": nm + " loaded", "left": inside, "per": per, "stock": stock, "of": nm.to_lower()})
		else: out.append({"id": String(id), "word": nm + " in stock", "left": stock, "per": per, "stock": -1, "dry": holds, "of": nm.to_lower()})
	return out.slice(0, 6)

func sync() -> void:
	rows = gather(); visible = not rows.is_empty()
	for r in rows:
		var k := key(r); top[k] = maxi(int(top.get(k, 0)), int(r.left))
		if not was.has(k): was[k] = float(r.left)
	tooltip_text = "\n".join(rows.map(func(r): return says(r))); queue_redraw()
static func key(r: Dictionary) -> String: return String(r.id) + ("*" if r.get("dry", false) else "")
static func says(r: Dictionary) -> String:
	var n := int(r.left); var more := n / maxi(1, int(r.per)); var each := " You do %d at a time." % int(r.per) if int(r.per) > 1 else ""
	if r.of in ["card", "pack"]: return "%s: %d.%s" % [r.word, n, each]
	var last := " Enough for %d more batch%s." % [more, "" if more == 1 else "es"] if more > 0 else ""
	return "%s: %d.%s%s" % [r.word, n, last, " %d more in stock." % int(r.stock) if int(r.stock) > 0 else ""] if not r.get("dry", false) else "No %s loaded. Using what is in stock: %d.%s" % [r.of, n, last]

func _process(dt: float) -> void:
	t += dt; look -= dt
	if look <= 0.0: look = 0.25; sync()
	for r in rows:
		var k := key(r); var to := float(r.left); var now := float(was.get(k, to))
		was[k] = move_toward(now, to, maxf(absf(now - to) * 5.0, float(top[k]) * 0.25) * dt)
	queue_redraw()

func tone(r: Dictionary) -> String:
	if r.get("dry", false): return "water"
	var n := int(r.left); return "cloth_red" if n < int(r.per) * 2 or n * 6 < int(top[key(r)]) else ("brass" if n * 5 < int(top[key(r)]) * 2 else "leaf")

func _bar(x: float, y: float, w: float, h: float, r: Dictionary) -> void:
	var k := key(r); var full := maxf(1.0, float(top[k])); var ramp := tone(r)
	draw_rect(Rect2(x, y, w, h), WorkGame.P("ink", 0)); draw_rect(Rect2(x + 1, y + 1, w - 2, h - 2), WorkGame.P("ui_slate", 1))
	var iw := w - 2.0; var fw := roundf(iw * clampf(float(r.left) / full, 0.0, 1.0)); var gw := roundf(iw * clampf(float(was[k]) / full, 0.0, 1.0)); if int(r.left) > 0: fw = maxf(fw, 1.0)
	if gw > fw: draw_rect(Rect2(x + 1 + fw, y + 1, gw - fw, h - 2), WorkGame.P("ui_paper", 4))      # what has just been used, going
	draw_rect(Rect2(x + 1, y + 1, fw, h - 2), WorkGame.P(ramp, 3)); draw_rect(Rect2(x + 1, y + 1, fw, 1), WorkGame.P(ramp, 5))
	if h > 5: draw_rect(Rect2(x + 1, y + h - 2, fw, 1), WorkGame.P(ramp, 2))
	var pw := roundf(iw * minf(float(r.per), float(r.left)) / full)
	if pw >= 1.0 and fmod(t, 1.1) < 0.6: draw_rect(Rect2(x + 1 + fw - pw, y + 1, pw, h - 2), WorkGame.P(ramp, 5 if ramp != "cloth_red" else 4))      # and what this piece will take
	if h > 5 and full <= 40.0 and iw / full >= 4.0:
		for i in range(1, int(full)): draw_rect(Rect2(x + 1 + roundf(iw * i / full), y + 1, 1, h - 2), Color(WorkGame.P("ink", 0), 0.35))

func _draw() -> void:
	if rows.is_empty(): return
	var f: Font = DB.fonts["Jersey10-Regular"]; var r := Rect2(Vector2.ZERO, size)
	draw_rect(r, WorkGame.P("ink", 0)); draw_rect(r.grow(-1), WorkGame.P("brass", 1)); draw_rect(Rect2(1, 1, r.size.x - 2, 1), WorkGame.P("brass", 3)); draw_rect(r.grow(-2), Color(WorkGame.P("ink", 1), 0.96)); draw_rect(Rect2(2, 2, r.size.x - 4, 1), Color(WorkGame.P("ink", 3), 0.9))
	var x := 6.0
	var main: Dictionary = rows[0]; var cards: bool = rows.size() > 1 and int(main.stock) < 0 and not main.get("dry", false) and main.word.contains("Cards") or main.word.contains("Packs"); var many := rows.size() > 1 and not cards
	if not many:                                                      # one thing that runs down: said in words, with a long bar; what else the work takes (ink) in small beside it
		var side := rows.slice(1); var sw := 0.0; for q in side: sw += 22.0 + _wide(str(int(q.left))) + 6.0
		var num := str(int(main.left)); var tail := "+%d in stock" % int(main.stock) if int(main.stock) > 0 else ""
		x = _icon(main, x); draw_string(f, Vector2(x, 16), main.word, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, WorkGame.P("ui_paper", 3)); x += _wide(main.word) + 7.0
		var end: float = size.x - 7.0 - sw - (_wide(tail) + 8.0 if tail != "" else 0.0); var bw: float = end - x - _wide(num) - 6.0
		_bar(x, 7, bw, 9, main); draw_string(f, Vector2(x + bw + 5.0, 16), num, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, _ink(main))
		if tail != "": draw_string(f, Vector2(size.x - 7.0 - sw - _wide(tail), 16), tail, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, WorkGame.P("ui_paper", 1))
		x = size.x - 5.0 - sw
		for q in side: x = _icon(q, x + 2.0) - 2.0; var s := str(int(q.left)); draw_string(f, Vector2(x, 14), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, _ink(q)); _bar(x - 1.0, 16, maxf(11.0, _wide(s) + 1.0), 4, q); x += _wide(s) + 6.0
		return
	var dry: bool = rows.all(func(q): return q.get("dry", false) or int(q.stock) < 0); var head := "In stock" if dry else "Loaded"      # several materials: a bar each
	draw_string(f, Vector2(x + 1.0, 16), head, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, WorkGame.P("ui_paper", 1)); x += _wide(head) + 8.0
	var each := (size.x - 6.0 - x) / rows.size()
	for q in rows:
		var x1 := _icon(q, x); var s2 := str(int(q.left)); var bw2: float = x + each - 7.0 - x1 - _wide(s2) - 4.0; _bar(x1, 7, bw2, 9, q); draw_string(f, Vector2(x1 + bw2 + 4.0, 16), s2, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, _ink(q)); x += each
static func _wide(s: String) -> float: return (DB.fonts["Jersey10-Regular"] as Font).get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
func _ink(r: Dictionary) -> Color: return Color("fc8a7c") if tone(r) == "cloth_red" else WorkGame.P("ui_paper", 4)
func _icon(r: Dictionary, x: float) -> float:
	var tex: Texture2D = DB.icon(String(r.id))
	if tex == null: return x
	draw_texture_rect(tex, Rect2(roundf(x), 3, 16, 16), false); return x + 19.0
