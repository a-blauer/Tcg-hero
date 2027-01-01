class_name DeskPeople
## 2.1.0: the Customers page of the shop: everybody you know by name. On the board at the left their faces, whoever likes the shop best first; on the note at the right the one
## you picked: what they are like, what they are fond of, what they last went home with, and what they have told you about themselves so far (src/people.gd).
const COLS := 4
const CELL := Vector2(55, 60)
static var pick := 0             # whose page is open: their id

static func known() -> Array:
	var out: Array = G.regulars().filter(func(r): return r.get("known", false))
	out.sort_custom(func(a, b): return int(a.loyal) > int(b.loyal) if int(a.loyal) != int(b.loyal) else (int(a.visits) > int(b.visits) if int(a.visits) != int(b.visits) else int(a.id) < int(b.id)))
	return out
static func page(win) -> void:
	var st := Desk.page(win, "staff"); var all := known(); var who: Dictionary = {}
	for r in all: if int(r.id) == pick: who = r
	if who.is_empty() and not all.is_empty(): who = all[0]
	Desk.words(st, "People you know", Vector2(14, 7), 130, "LightStrong", 16); Desk.words(st, str(all.size()), Vector2(150, 9), 96, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.paint(st, Vector2(9, 243), Vector2(241, 5), func(ci): ci.draw_rect(Rect2(0, 0, 241, 5), Color8(45, 27, 18)))      # (the board of the Staff page, without the line across it)
	if all.is_empty(): _nobody(st); return
	var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_PASS; var at := 0.0
	for i in all.size():
		var on: bool = is_same(all[i], who); var y := float(i / COLS) * (CELL.y + 3.0)
		if on: at = y
		_one(win, c, all[i], Vector2(float(i % COLS) * (CELL.x + 3.0), y), on)
	c.custom_minimum_size = Vector2(230, ceilf(all.size() / float(COLS)) * (CELL.y + 3.0)); win.keep_scroll(Desk.scroll(st, c, Vector2(12, 28), Vector2(238, 268)), maxf(0.0, at - 90.0))
	_sheet(st, who)
static func _nobody(st: Control) -> void:
	var s := Desk.sheet(st, "note", Vector2(262, 8), Vector2(338, 118)); Desk.words(s, "You don't know anyone by name yet", Vector2(14, 10), 310, "Title", 18)
	Desk.text(s, "Customers tell you their name the second time you serve them.", Vector2(14, 36), 310, "", 15, 2); Desk.text(s, "Chat with them. The more they like your shop, the more they'll tell you about themselves.", Vector2(14, 72), 310, "Soft", 15, 2)
	for i in 12: Desk.paint(st, Vector2(12 + (i % COLS) * (CELL.x + 3.0), 28 + (i / COLS) * (CELL.y + 3.0)), CELL, func(ci): ci.draw_rect(Rect2(Vector2.ZERO, CELL), Color(0, 0, 0, 0.24)); ci.draw_rect(Rect2(Vector2.ZERO, CELL), Color(1, 0.9, 0.7, 0.08), false, 1.0))

const HEART := [".#.#.", "#####", "#####", ".###.", "..#.."]
static func small_hearts(ci: CanvasItem, n: int, at: Vector2) -> void:
	## Five hearts, five pixels wide each, n of them full.
	for i in 5:
		for y in 5:
			for x in 5: if String(HEART[y])[x] == "#": ci.draw_rect(Rect2(at + Vector2(i * 7 + x, y), Vector2.ONE), (Color("d8433f") if y > 0 or x != 1 else Color("f58a7c")) if i < n else Color(0.35, 0.24, 0.18, 0.28))
static func _one(win, into: Control, r: Dictionary, at: Vector2, on: bool) -> void:
	## One of them on the board: their face, their name and how much they like the shop.
	var here: bool = int(r.get("in", 0)) != 0; var n := G.hearts(r)
	var b := Desk.hot(into, at, CELL, func(ci):
		ci.draw_style_box(UIKit.paper_box(Color("fddcb0") if on else (UIKit.PAPER_HI if ci.is_hovered() else Color("f3e8cc")), UIKit.LINE, 0, 0, UIKit.BRASS if on else Color(0, 0, 0, 0)), Rect2(Vector2.ZERO, CELL)); small_hearts(ci, n, Vector2(10, 51))
		if here: ci.draw_circle(Vector2(CELL.x - 8, 8), 3.5, UIKit.LINE); ci.draw_circle(Vector2(CELL.x - 8, 8), 2.5, Color("5fae55")), func(): pick = int(r.id); Sfx.play("ui_click"); win.rebuild(), String(r.name) + ("\nIn the shop right now." if here else ""))
	Desk.person(b, int(r.get("look", 0)), float(r.get("hue", 0.0)), Vector2(11, 4), false, String(r.kind)); Desk.words(b, String(r.name), Vector2(1, 35), CELL.x - 2.0, "Strong", 13, HORIZONTAL_ALIGNMENT_CENTER)
static func seen(r: Dictionary) -> String:
	## When they were last in: "today", "yesterday", "4 days ago".
	if int(r.get("in", 0)) != 0: return "here now"
	var n := int(G.state.day) - int(r.get("day", 0)); return "today" if n <= 0 else ("yesterday" if n == 1 else "%d days ago" % n)
static func _cap(s: String) -> String: return s.left(1).to_upper() + s.substr(1)
static func next_words(r: Dictionary) -> String:
	## What it takes for them to tell you more.
	var says: Array = People.life(r).get("says", []); var beat := int(r.get("beat", 0))
	if beat >= says.size(): return ""
	var need := int(People.HEARTS[mini(beat, People.HEARTS.size() - 1)]); return "Chat with them when they come in, and they'll tell you more." if G.hearts(r) >= need else "They'll tell you more when they like your shop better (%d heart%s)." % [need, "" if need == 1 else "s"]
static func _sheet(st: Control, r: Dictionary) -> void:
	People.settle(r); var l := People.life(r); var told := People.told(r); var s := Desk.sheet(st, "note", Vector2(262, 8), Vector2(338, 289)); var kind := String(r.kind)
	Desk.box(s, UIKit.sunk_box(Color("d9cbb0"), UIKit.LINE, 0, 0), Vector2(12, 12), Vector2(68, 68)); Desk.person(s, int(r.get("look", 0)), float(r.get("hue", 0.0)), Vector2(14, 14), true, kind)
	Desk.words(s, String(r.name), Vector2(90, 9), 150, "Title", 20); Desk.words(s, String(DB.PATRONS[kind].name) if kind != "browser" else "", Vector2(236, 13), 88, "Caption", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.words(s, String(l.get("is", "")) if not told.is_empty() else String(People.voice(r).get("word", "")), Vector2(90, 31), 234, "Strong", 14)
	Desk.words(s, String(People.voice(r).get("word", "")) if not told.is_empty() else "", Vector2(90, 46), 234, "Soft", 14)
	var hb := Control.new(); hb.mouse_filter = Control.MOUSE_FILTER_STOP; hb.tooltip_text = "Loyalty: %d of 5 hearts.\nA loyal customer comes more often and haggles less." % G.hearts(r); Desk.put(s, hb, Vector2(89, 63), Vector2(70, 16)); Desk.hearts(hb, G.hearts(r), Vector2.ZERO)
	Desk.rule(s, Vector2(12, 87), 314); var y := 92.0; var got := String(r.get("got", "")); var v := int(r.get("visits", 1))
	for q in [["Likes", _cap(People.taste_words(String(r.taste))) if int(r.get("talked", 0)) > 0 else "Chat with them to find out"], ["Visits", "%d, last seen %s" % [v, seen(r)] if int(r.get("in", 0)) == 0 else "%d, here now" % v], ["Last bought", got if got != "" else "Nothing yet"]]:
		Desk.words(s, String(q[0]), Vector2(12, y), 74, "Soft", 14); Desk.words(s, String(q[1]), Vector2(90, y), 234, "Strong", 14); y += 16.0
	Desk.rule(s, Vector2(12, y + 4), 314); y += 9.0; Desk.words(s, "What they've told you", Vector2(12, y), 200, "Title", 16); var says: Array = l.get("says", [])
	if not says.is_empty(): Desk.words(s, "%d of %d" % [told.size(), says.size()], Vector2(236, y + 2), 88, "Caption", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	y += 20.0; var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_PASS; var h := 0.0
	for t in told: var line := People.fill(String(t), r); var th := Desk.tall(line, 290, "", 14); Desk.paint(c, Vector2(0, h + 5), Vector2(4, 4), func(ci): ci.draw_rect(Rect2(0, 0, 4, 4), UIKit.BRASS)); Desk.text(c, line, Vector2(10, h), 290, "", 14); h += th + 4.0
	var more := next_words(r)
	if l.is_empty(): more = "Chat with them when they come in, and they'll tell you about themselves."
	if more != "": Desk.text(c, more, Vector2(0, h), 300, "Soft", 14); h += Desk.tall(more, 300, "Soft", 14)
	c.custom_minimum_size = Vector2(302, h); Desk.scroll(s, c, Vector2(12, y), Vector2(314, 284.0 - y))
