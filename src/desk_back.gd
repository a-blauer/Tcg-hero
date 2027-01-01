class_name DeskBack
## 1.18.0: the stations of the back room. Each page is the station's own worktop (the ones the hand work is done on, from bench3.png): the plate with the
## machine along the top, who works it and what it is fitted with at the left, and the work itself laid out on the rest.
const TOPS := {"paper_mill": "top_stone", "ink_vat": "top_slate", "card_cutter": "top_maple", "card_press": "top_walnut", "smelter": "top_scorched", "tannery": "top_walnut", "loom": "top_maple", "kitchen": "top_tile", "alchemist": "top_slate",
	"sleeve_cutter": "top_maple", "binder_bench": "top_walnut", "mat_loom": "top_maple", "pack_sealer": "top_zinc", "restoration_table": "top_felt", "mail_desk": "top_walnut"}
const RX := 208.0               # where the work is laid: right of the two cards, under the plate
const RY := 102.0
const RW := 393.0
const RH := 170.0

static func worktop(st: Control, top: String, y0 := 0.0) -> void:
	## A worktop from edge to edge, darker toward its corners.
	var a: AtlasTexture = UIKit.sprite("bench3", top); var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.size = Vector2(Desk.W, Desk.H); st.add_child(c)
	c.draw.connect(func():
		var r := a.region; var y := y0
		while y < Desk.H:
			var x := 0.0
			while x < Desk.W: c.draw_texture_rect_region(a.atlas, Rect2(Vector2(x, y), r.size), r); x += r.size.x
			y += r.size.y
		for k in 6: c.draw_rect(Rect2(0, y0 + k * 3, Desk.W, 3), Color(0.06, 0.03, 0.08, 0.30 - k * 0.05)); c.draw_rect(Rect2(k * 3, y0, 3, Desk.H), Color(0.06, 0.03, 0.08, 0.18 - k * 0.03)); c.draw_rect(Rect2(Desk.W - 3 - k * 3, y0, 3, Desk.H), Color(0.06, 0.03, 0.08, 0.18 - k * 0.03)))
static func thing(st: Control, name: String, at: Vector2) -> void: Desk.pic(st, UIKit.sprite("bench3", name), at)

static func station(win) -> void:
	var st := Desk.bare(win); var b: Dictionary = win.b; worktop(st, String(TOPS.get(b.type, "top_walnut"))); var top := UIKit.vbox(0); Desk.put(st, top, Vector2(8, 6), Vector2(593, 90)); win._hero(top)
	_loose(st, String(b.type)); var left := UIKit.vbox(4); left.name = "LeftCards"; Desk.put(st, left, Vector2(8, RY), Vector2(190, RH)); win._crew(left); win._equipment(left); left.ready.connect(func(): clear_edge.call_deferred(win)); var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(st, c, Vector2(RX, RY), Vector2(RW, RH))
	match String(win.d.kind):
		"paper": _paper(win, c)
		"ink": _ink(win, c)
		"cut": _cut(win, c)
		"seal": _seal(win, c)
		"restore": _restore(win, c)
		"mail": _mail(win, c)
		_: _recipe(win, c)

const LOOSE := {"paper_mill": ["rag", "note"], "ink_vat": ["brush", "mug"], "card_cutter": ["ruler", "scraps"], "card_press": ["rag", "mug"], "smelter": ["tongs", "coal"], "tannery": ["brush", "salt_bowl"], "loom": ["spool_red", "spool_blue", "spool_white"], "kitchen": ["mug", "rag"],
	"alchemist": ["weights", "candle"], "sleeve_cutter": ["ruler", "pencil"], "binder_bench": ["swatches", "bolts"], "mat_loom": ["spool_blue", "swatches"], "pack_sealer": ["pencil", "candle", "scraps"], "restoration_table": ["brush", "candle"], "mail_desk": ["pencil", "candle", "note"]}
static func _loose(st: Control, type: String) -> void:
	## What lies about at the near edge of the bench, where the two cards at the left leave room for it.
	var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(st, c, Vector2(14, 230), Vector2(180, 42)); var x := 0.0; var all: Array = LOOSE.get(type, []); var sum := 0.0
	for n in all: sum += UIKit.sprite("bench3", n).get_size().x
	for n in all: var t := UIKit.sprite("bench3", n); Desk.pic(c, t, Vector2(roundf(x), 40 - t.get_size().y)); x += t.get_size().x + minf(34.0, (176.0 - sum) / maxf(1.0, all.size() - 1.0))
	c.name = "Loose"
static func clear_edge(win) -> void:
	## Puts the loose things away when the cards at the left reach down to them.
	var c: Node = win.find_child("Loose", true, false); var left: Node = win.find_child("LeftCards", true, false)
	if c == null or left == null: return
	var h := -4.0
	for k in left.get_children(): h += (k as Control).get_combined_minimum_size().y + 4.0
	(c as Control).visible = h < 130.0

static func outcomes(into: Control, at: Vector2, w: float, id: String, staff: int, job: Dictionary) -> void:
	## What a batch gives, side by side: made by staff, and by hand for rough, good and great work.
	var ts := Jobs.tiers(job); var cw := floorf((w - 9.0) / 4.0)
	for k in 4:
		var n := staff if k == 0 else (int((ts[k - 1].get("items", {}) as Dictionary).get(id, 0)) if ts.size() > 2 else 0); var c := Desk.box(into, UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0), at + Vector2(k * (cw + 3.0), 0), Vector2(cw, 40)); c.tooltip_text = "What staff make in one batch." if k == 0 else "What one piece by hand makes, if the work is %s." % ["rough", "good", "great"][k - 1]; c.mouse_filter = Control.MOUSE_FILTER_STOP
		Desk.words(c, ["Staff", "Rough work", "Good work", "Great work"][k], Vector2(2, 3), cw - 4, "Soft", 12, HORIZONTAL_ALIGNMENT_CENTER); Desk.icon(c, id, Vector2(cw / 2.0 - 17, 18)); Desk.words(c, str(n), Vector2(cw / 2.0 + 2, 17), 30, "Strong", 16)
static func gauge(into: Control, id: String, at: Vector2, w: float, tip := "") -> void:
	## One material as a bar: how much of it there is, against the most the stock can hold.
	var n := G.count(id); var cap := G.item_cap(); Desk.icon(into, id, at, tip if tip != "" else "%s: %d of %d" % [String(DB.ITEMS[id][0]), n, cap]); Desk.bar(into, float(n) / cap, at + Vector2(20, 5), w - 56, 7, "bar_xp" if n >= cap else ""); Desk.words(into, "Full" if n >= cap else str(n), at + Vector2(w - 34, 1), 34, "Warn" if n >= cap else ("Strong" if n > 0 else "Red"), 14, HORIZONTAL_ALIGNMENT_RIGHT)

static func _paper(win, c: Control) -> void:
	## A pile of sheets as tall as there is paper, what it is enough for, and how much each kind of work makes.
	var b: Dictionary = win.b; var n := G.count("paper"); var cap := G.item_cap(); var tall := clampi(int(ceilf(sqrt(float(n) / cap) * 34.0)), 1 if n > 0 else 0, 34); var use: int = int(G.paper_use(b).fiber); var fib := G.count("fiber") + Loads.n(b, "fiber")
	Desk.paint(c, Vector2(4, 4), Vector2(104, 112), func(ci):
		ci.draw_rect(Rect2(6, 104, 96, 6), Color(0.06, 0.03, 0.08, 0.35))
		ci.draw_rect(Rect2(0, 12, 6, 97), UIKit.NIGHT); ci.draw_rect(Rect2(1, 13, 4, 95), Color("a8743d")); ci.draw_rect(Rect2(1, 13, 1, 95), Color("d9a765"))      # a stick to measure the pile by
		for q in [0.25, 0.5, 1.0]:
			var my := 94.0 - roundf(sqrt(q) * 34.0) * 2.0; ci.draw_rect(Rect2(1, my, 4, 1), UIKit.NIGHT)
			if my + 6.0 < 92.0 - tall * 2: Desk.draw_words(ci, str(int(cap * q)), Vector2(9, my - 8), 40.0, 13, UIKit.CREAM)
		if tall == 0: return
		for k in tall: var dx := float([0, 1, 2, 1, 0, 2, 1][k % 7]); var y := 103.0 - k * 2; ci.draw_rect(Rect2(6 + dx, y, 88, 3), UIKit.NIGHT); ci.draw_rect(Rect2(7 + dx, y, 86, 2), Color("d1c5ad") if k % 2 else Color("f3e8cc"))
		var ty := 103.0 - tall * 2; ci.draw_colored_polygon(PackedVector2Array([Vector2(7, ty + 2), Vector2(21, ty - 11), Vector2(100, ty - 11), Vector2(94, ty + 2)]), Color("fbf1df")); ci.draw_polyline(PackedVector2Array([Vector2(7, ty + 2), Vector2(21, ty - 11), Vector2(100, ty - 11), Vector2(94, ty + 2), Vector2(7, ty + 2)]), UIKit.NIGHT, 1.0), "%s of paper in stock. It holds up to %d." % [DB.n(n, "sheet"), cap])
	var s := Desk.sheet(c, "note", Vector2(116, 2), Vector2(272, 112)); Desk.words(s, "%d sheet%s of paper" % [n, "" if n == 1 else "s"] if n > 0 else "No paper left", Vector2(14, 7), 180, "Title", 18); Desk.words(s, "of %d" % cap, Vector2(196, 11), 62, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); Desk.rule(s, Vector2(14, 30), 244)
	Desk.text(s, "Enough to print %d card%s. Each one takes a sheet." % [n, "" if n == 1 else "s"] if n > 0 else "Every card you print takes a sheet.", Vector2(14, 34), 244, "", 14, 2)
	Desk.icon(s, "fiber", Vector2(13, 67)); Desk.words(s, "%d fiber makes %d more. %d for each sheet." % [fib, fib / use, use] if fib >= use else "You have no fiber to spare. %d makes a sheet." % use, Vector2(33, 68), 226, "" if fib >= use else "Red", 14); Desk.words(s, "Tall grass and reeds give fiber." if fib < use else "Staff make about %s an hour." % _hourly(b, 1), Vector2(14, 88), 244, "Soft", 13)
	outcomes(c, Vector2(2, 124), 386, "paper", 1, Jobs.hand(b, win.makes()))
static func _hourly(b: Dictionary, n: int) -> String:
	## How much staff make in an hour of the game's clock: one batch of n at the pace they work.
	var h := float(n) * DB.DAY_LEN / 24.0 / G.batch_secs(b); return "%.1f" % h if h < 10.0 else str(int(round(h)))

static func _ink(win, c: Control) -> void:
	## Four glass jars, each as full as there is ink; the pigments that make it under each, and a button to grind some.
	var b: Dictionary = win.b; var i := 0; var cap := G.item_cap()
	for k in DB.INKS:
		var id := String(k); var n := G.count(id); var x := float(i) * 98.0 + 1.0; i += 1; var s := Desk.sheet(c, "note_photo", Vector2(x, 0), Vector2(94, 166)); var col: Color = DB.INK_COL[id]; var full := minf(1.0, sqrt(float(n) / cap)); var ps := G.pigments_for(id); var by_h: String = Loads.pig(b, id)
		if by_h == "" and not ps.is_empty(): by_h = String(ps[0])
		var all := []
		for p in DB.PIGMENT: if String(DB.PIGMENT[p][0]) == id: all.append(String(p))
		Desk.paint(s, Vector2(8, 6), Vector2(40, 56), func(ci): var h := roundf(36.0 * full); ci.draw_rect(Rect2(4, 14, 32, 38), Color("e4ecf4")); ci.draw_rect(Rect2(4, 51 - h, 32, h), col); ci.draw_rect(Rect2(4, 51 - h, 32, minf(2.0, h)), col.lightened(0.28)); ci.draw_texture(Desk.tex("jar"), Vector2.ZERO), "%s: %d of %d" % [String(DB.ITEMS[id][0]), n, cap])
		Desk.words(s, str(n), Vector2(50, 14), 38, "Title" if n > 0 else "BigWarn", 19, HORIZONTAL_ALIGNMENT_CENTER); Desk.words(s, String(DB.INK_WORD[id]).capitalize(), Vector2(50, 36), 38, "Soft", 13, HORIZONTAL_ALIGNMENT_CENTER); Desk.rule(s, Vector2(8, 67), 78); var y := 72.0
		for p in all.slice(0, 4): var have := G.count(p) + Loads.n(b, p); Desk.icon(s, String(p), Vector2(8, y), "%s. Each makes %d %s ink at this mill." % [String(DB.ITEMS[p][0]), G.ink_yield(String(p), b), String(DB.INK_WORD[id])] + ("" if have > 0 else "\nYou have none."), Color.WHITE if have > 0 else Color(0.6, 0.55, 0.55, 0.7)); Desk.words(s, str(have) if have > 0 else "none", Vector2(27, y + 1), 28, "Strong" if have > 0 else "Caption", 13); Desk.words(s, "x%d" % G.ink_yield(String(p), b), Vector2(52, y + 1), 20, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); Desk.icon(s, id, Vector2(72, y), "", Color.WHITE if have > 0 else Color(0.6, 0.55, 0.55, 0.7)); y += 21.0
		Desk.key(s, "Grind", func(): win._open_job(win.ink_job(by_h)), Vector2(8, 142), Vector2(78, 19), "Small", "Nothing to grind. There is no %s in stock." % " or ".join(all.map(func(p): return String(DB.ITEMS[p][0]).to_lower())) if by_h == "" else "", "Grind by hand to get more ink from the same pigment.")

static func quality(into: Control, at: Vector2, w: float, t: int, staff := "Staff cut") -> void:
	## The five grades of work, and what each does to a card's price. The machine's own is marked, and what great work by hand can reach.
	var cw := floorf((w - 12.0) / 5.0)
	for q in range(1, 6):
		var on := q == t; var up := q == mini(5, t + 1) and t < 5; var c := Desk.box(into, UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0, UIKit.BRASS if on else Color(0, 0, 0, 0)), at + Vector2((q - 1) * (cw + 3.0), 0), Vector2(cw, 52)); var pc := int(round(float(DB.QUALITY_VALUE[q]) * 100.0)); var mark: bool = on or up; Desk.words(c, String(DB.QUALITY[q]), Vector2(3, 2 if mark else 9), cw - 6, "Strong" if on else "", 14, HORIZONTAL_ALIGNMENT_CENTER)
		Desk.words(c, "%d%%" % pc, Vector2(3, 16 if mark else 24), cw - 6, "Green" if pc > 100 else ("Red" if pc < 100 else ""), 16, HORIZONTAL_ALIGNMENT_CENTER)
		if mark: Desk.words(c, staff if on else "Best by hand", Vector2(2, 35), cw - 4, "Warn" if on else "Green", 12, HORIZONTAL_ALIGNMENT_CENTER)
		c.tooltip_text = "%s cards sell for %d%% of the usual price.%s" % [String(DB.QUALITY[q]), pc, " This is what staff make here." if on else (" Great work by hand can reach this." if up else "")]; c.mouse_filter = Control.MOUSE_FILTER_STOP
static func _cut(win, c: Control) -> void:
	## The green cutting mat with the printed sheets on it, in the order they are cut; under it, what each grade of work is worth.
	var es: Array = G.line_at(1); Desk.pic(c, Desk.tex("cutmat"), Vector2(0, 0)); Desk.words(c, "Printed sheets waiting to be cut" if not es.is_empty() else "Printed sheets come here from the Card Press", Vector2(12, 4), 300, "LightStrong", 14); Desk.words(c, str(es.size()), Vector2(320, 4), 58, "LightStrong", 14, HORIZONTAL_ALIGNMENT_RIGHT)
	var row := UIKit.hbox(6)
	for e in es: Desk.thumb(row, e.c, "", Callable())
	for k in range(es.size(), 8): Desk.hole(row, "Printed sheets from the Card Press wait here.")
	var sc := ScrollContainer.new(); sc.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sc.add_child(row); Desk.put(c, sc, Vector2(14, 25), Vector2(364, 60))
	Desk.box(c, UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0, Color(0, 0, 0, 0)), Vector2(2, 97), Vector2(387, 17)); Desk.words(c, "Printing and cutting count for half of a card's quality each", Vector2(8, 97), 375, "Strong", 13, HORIZONTAL_ALIGNMENT_CENTER); quality(c, Vector2(2, 116), 388, G.tier(win.b))

static func _recipe(win, c: Control) -> void:
	## A card for each thing it can make: what goes in, what comes out, how many you could make now, and how much of it is in stock.
	var b: Dictionary = win.b; var d: Dictionary = win.d; var kitchen: bool = String(b.type) == "kitchen"; var n: int = d.recipes.size(); var h := clampf(floorf((RH - (24.0 if kitchen else 4.0) - 4.0 * (n - 1)) / n), 38.0, 52.0); var y0 := 0.0
	if kitchen:                                                        # 0.76.0: you eat here too
		var why := G.eat_why(); Desk.key(c, "Eat the best meal", func(): Sfx.play("pickup" if G.eat() else "error", 0.7), Vector2(-2, 0), Vector2(112, 19), "Small", why, "Eats your best meal. Your food bar is %d%% full. Better meals give a small bonus." % int(G.full()))
		Desk.words(c, "%s in stock, %d of %d staff fed today" % [DB.n(G.meals_in_stock(), "meal"), G.staff_fed(), G.eaters().size()], Vector2(4, 2), 264, "Light", 14); y0 = 22.0
	var list := Control.new(); list.custom_minimum_size = Vector2(RW - 12, n * (h + 4.0)); list.mouse_filter = Control.MOUSE_FILTER_PASS; var full: bool = n * (h + 4.0) - 4.0 > RH - y0; var w := RW - (12.0 if full else 2.0); var col := 118.0
	for rc in d.recipes: col = maxf(col, _wide(rc["in"], true) + 12.0)
	col = minf(col, 188.0)                                              # the products stand under one another
	var order: Array = range(n); var key := "order_%s" % String(b.type)      # 2.1.3: a list that has to be scrolled begins with what you can make right now, and stays as it is while the page is open
	if full:
		if not win.has_meta(key): order.sort_custom(func(p, q): return int(_enough(b, p) == 0) * 100 + p < int(_enough(b, q) == 0) * 100 + q); win.set_meta(key, order)
		order = win.get_meta(key)
	for i in n:
		var rc: Dictionary = d.recipes[i]; var on: bool = int(b.get("recipe", 0)) == i; var y := order.find(i) * (h + 4.0); var card := Desk.box(list, UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0, UIKit.BRASS if on else Color(0, 0, 0, 0)), Vector2(0, y), Vector2(w, h)); var x := 9.0; var my := roundf(h / 2.0) - 8.0; var most := _enough(b, i); var named: bool = _wide(rc["in"], true) + 9.0 <= col
		for k in rc["in"]: x = _part(card, String(k), int(rc["in"][k]), x, my, true, named)
		arrow(card, Vector2(col + 1, my - 6)); x = col + 23.0; var out := String(rc.out.keys()[0]); var pw := w - 80.0 - x
		for k in rc.out: x = _part(card, String(k), int(rc.out[k]), x, my, false, true, pw if rc.out.size() == 1 else 0.0)
		Desk.words(card, "Enough for %d" % most if most > 0 else "Not enough for one yet", Vector2(10, my + 8), col - 12, "Green" if most > 0 else "Red", 13); Desk.words(card, "%d in stock" % G.count(out), Vector2(col + 41, my + 8), pw - 18, "Soft", 13)
		Desk.key(card, "Making this" if on else "Make this", func(): Loads.choose(b, i), Vector2(w - 76, roundf(h / 2.0) - 10), Vector2(70, 19), "Small", "Staff make this now." if on else "")
	if full: var sc := Desk.scroll(c, list, Vector2(0, y0), Vector2(RW, RH - y0)); win.keep_scroll(sc, float(order.find(int(b.get("recipe", 0)))) * (h + 4.0) - 30.0)
	else: Desk.put(c, list, Vector2(0, y0), Vector2(RW, RH - y0))
	var end := y0 + n * (h + 4.0); var good := String(d.recipes[0].out.keys()[0])
	if RH - end >= 50.0 and DB.GOODS.has(good):                          # room to spare: what it all is for
		var s := Desk.sheet(c, "note_kraft", Vector2(0, end + 2), Vector2(w, 52)); Desk.pic(s, UIKit.smooth(DB.icon(good), 2), Vector2(12, 10)); var rack := G.rack_level() > 0
		Desk.words(s, "A %s sells for %s gold" % [name_for(good, 1), Coin.s(G.good_price(good))], Vector2(54, 8), w - 70, "Title", 16); Desk.words(s, "They sell from your Goods Rack, along with the cards." if rack else "They sell from a Goods Rack. You have not built one yet.", Vector2(54, 27), w - 70, "Soft" if rack else "Warn", 13)
static func _enough(b: Dictionary, i: int) -> int:
	## How many batches of a station's recipe there are materials for, with what is loaded for the one it is making.
	var need: Dictionary = DB.BUILDINGS[b.type].recipes[i]["in"]; var most := 1 << 30; var on: bool = int(b.get("recipe", 0)) == i
	for k in need: most = mini(most, (G.count(k) + (Loads.n(b, k) if on else 0)) / maxi(1, int(need[k])))
	return most
static func arrow(into: Control, at: Vector2) -> void:
	Desk.paint(into, at, Vector2(18, 12), func(ci): ci.draw_rect(Rect2(1, 5, 10, 2), UIKit.BRASS); ci.draw_colored_polygon(PackedVector2Array([Vector2(10, 1), Vector2(17, 6), Vector2(10, 11)]), UIKit.BRASS))
static func name_for(id: String, n: int) -> String:
	var s := Jobs.plural(String(DB.ITEMS[id][0]).to_lower(), n); return s.trim_suffix("s") if n == 1 and s.ends_with("sleeves") else s
static func _wide(parts: Dictionary, named: bool) -> float:
	## How wide a list of ingredients is, with their names or with only their counts.
	var x := 0.0
	for k in parts: x += 18.0 + Desk.wide("%d %s" % [int(parts[k]), name_for(String(k), int(parts[k]))] if named else str(int(parts[k])), "", 14) + 8.0
	return x
static func _part(card: Control, id: String, n: int, x: float, my: float, need: bool, named := true, most := 0.0) -> float:
	## One thing of a recipe: its picture and how many, red when you are short. Returns where the next goes.
	var short: bool = need and G.count(id) < n; var look := "Red" if short else ("" if need else "Strong"); Desk.icon(card, id, Vector2(x, my - 8), "%s: %d in stock" % [String(DB.ITEMS[id][0]), G.count(id)]); var s := "%d %s" % [n, name_for(id, n)] if named else str(n); var w := Desk.wide(s, look, 14)
	Desk.words(card, s, Vector2(x + 18, my - 8), most - 18.0 if most > 0.0 else w + 2, look, 14); return x + 18.0 + w + 8.0

static func _seal(win, c: Control) -> void:
	## Six places for the cards of the next pack, the pack they make, and what it is worth against the cards one by one; or how far you are from a set to draw from.
	var b: Dictionary = win.b; var ready := Packs.ready(); var pick: Array = Packs.next(); var n: int = Packs.possible(); var commons: Array = []; var seen := {}; var rares: Array = Packs.pool(true)
	for q in Packs.pool(false): if commons.size() < Packs.COMMONS and not seen.has(G.mkey(q)): seen[G.mkey(q)] = true; commons.append(q)
	Desk.box(c, UIKit.leather_box(UIKit.HEAD, 0, 0), Vector2(0, 0), Vector2(RW - 2, 82)); Desk.words(c, "The next pack: %d different Commons and a Rare" % Packs.COMMONS, Vector2(12, 5), 260, "LightStrong", 14); Desk.words(c, "%d waiting to sell" % G.boosters().size(), Vector2(276, 6), 104, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	for k in Packs.COMMONS + Packs.RARES:
		var rare: bool = k >= Packs.COMMONS; var box := Control.new(); Desk.put(c, box, Vector2(12 + k * 45 + (8 if rare else 0), 25), Vector2(40, 52)); var from: Array = rares if rare else commons; var q := k - (Packs.COMMONS if rare else 0)
		if q < from.size(): Desk.thumb(box, from[q], "", Callable())
		else: Desk.hole(box, "Needs a spare Rare or better." if rare else "Needs another kind of spare Common.")
	var made := Packs.of_cards(pick) if n > 0 else 0; arrow(c, Vector2(293, 44)); Desk.pic(c, Desk.tex(DeskFront.pack_art(made)), Vector2(326, 23), Color.WHITE if n > 0 else Color(0.32, 0.28, 0.36))
	var s := Desk.sheet(c, "note", Vector2(0, 90), Vector2(RW - 4, 76))
	if not ready:
		var kn := Packs.known(); Desk.words(s, "You need a set to draw from first", Vector2(14, 6), 360, "Title", 17); var x := 14.0
		for r in [["Commons you know", int(kn[0]), Packs.KNOW_C, 0], ["Rares or better", int(kn[1]), Packs.KNOW_R, 2]]:
			Desk.words(s, String(r[0]), Vector2(x, 27), 120, "", 13); Desk.words(s, "%d of %d" % [mini(int(r[1]), int(r[2])), int(r[2])], Vector2(x + 110, 27), 58, "Green" if int(r[1]) >= int(r[2]) else "Red", 13, HORIZONTAL_ALIGNMENT_RIGHT); Desk.bar(s, float(r[1]) / float(r[2]), Vector2(x, 43), 168, 6); x += 192.0
		Desk.words(s, "Learn more cards at the Essence Altar. A pack only sells if its cards are a surprise.", Vector2(14, 55), 364, "Soft", 13); return
	if n < 1: Desk.words(s, "Not enough cards for a pack yet", Vector2(14, 7), 360, "Title", 17); Desk.words(s, Packs.why(), Vector2(14, 28), 364, "Red", 14); Desk.words(s, "Print more cards, or take some out of your cases.", Vector2(14, 46), 364, "Soft", 13); return
	Desk.words(s, "%s gold as a pack" % Coin.s(made), Vector2(14, 6), 170, "Title", 18); Desk.words(s, "%s gold if you sold them one by one" % Coin.s(Packs.apart({"c": pick.map(func(q): return [G.mkey(q), G.card_value(q)])})), Vector2(184, 10), 192, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT); Desk.rule(s, Vector2(14, 29), 362)
	Desk.key(s, "Seal it by hand", func(): win._seal_by_hand(), Vector2(14, 34), Vector2(104, 20), "GoldButton", "", "Seal the pack yourself. A good seal adds up to 20% to its price." if G.batch(b) == 1 else "Seal up to %d packs in a row yourself. A good seal adds up to 20%% to the price." % G.batch(b)); Desk.key(s, "Seal this pack", func(): if not Packs.seal().is_empty(): Sfx.play("seal", 1.0), Vector2(126, 35), Vector2(90, 19), "Small")
	if n > 1: Desk.key(s, "Seal all %d packs" % n, func(): _seal_all(), Vector2(224, 35), Vector2(104, 19), "Small")
	Desk.words(s, "Packs sell from a Goods Rack. Build one." if G.rack_level() < 1 else Packs.extra_words(), Vector2(14, 56), 364, "Red" if G.rack_level() < 1 else "Soft", 13)
static func _seal_all() -> void:
	while not Packs.seal().is_empty(): pass
	Sfx.play("seal", 1.0)

const OLD := -77                    # the tray's mark for the damaged cards
static func _old_thumb(g: Container, n: int, on: bool, cb: Callable) -> void:
	## A card caked in dirt, with how many there are.
	var b := Button.new(); b.custom_minimum_size = Vector2(40, 52); b.flat = true; b.tooltip_text = "Damaged cards from under the shop. Nobody can tell what they are until the dirt is off."; b.pressed.connect(cb); g.add_child(b)
	for st in ["normal", "hover", "pressed", "focus", "disabled"]: b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	b.draw.connect(func():
		b.draw_texture_rect(Crust.small(40, 52, 5), Rect2(0, 0, 40, 52), false); b.draw_rect(Rect2(0, 0, 40, 52), Color("ffd76a") if on else UIKit.NIGHT, false, 1.0)
		if on: b.draw_rect(Rect2(1, 1, 38, 50), Color("b07a1e"), false, 1.0)
		var f: Font = DB.fonts["Jersey10-Regular"]; b.draw_string_outline(f, Vector2(0, 32), "x%d" % n, HORIZONTAL_ALIGNMENT_CENTER, 40, 16, 5, UIKit.NIGHT); b.draw_string(f, Vector2(0, 32), "x%d" % n, HORIZONTAL_ALIGNMENT_CENTER, 40, 16, Color("fff4da")))

static func _restore(win, c: Control) -> void:
	## The three trays of the Appraisal Desk, smaller, and a slip about the card picked with the one thing to do for it. Worn cards of your own wait in the first tray.
	var os: Array = G.repairs().duplicate(); os.sort_custom(func(x, y): return int(x.due) < int(y.due)); var mine: Array = G.worn_cards(); var sel: Dictionary = {}; var own: Dictionary = {}
	for o in os: if int(o.uid) == int(win.tray_sel): sel = o
	for w in mine: if int(w.uid) == int(win.tray_sel): own = w
	var n_old: int = G.count("old_card"); var pick_old: bool = n_old > 0 and int(win.tray_sel) == OLD      # the damaged cards you have dug up: one place for all of them, for nobody can tell one from another
	if sel.is_empty() and own.is_empty() and not pick_old:
		for s in ["in", "done", "sent"]: for o in os: if sel.is_empty() and String(o.stage) == s: sel = o
		if sel.is_empty() and not mine.is_empty(): own = mine[0]
		if own.is_empty() and n_old > 0 and (sel.is_empty() or String(sel.stage) == "sent"): pick_old = true; sel = {}
	for k in 3:
		var stage: String = ["in", "done", "sent"][k]; var x := k * 131.0; Desk.pic(c, Desk.tex("tray_%s" % ["wine", "navy", "green"][k]), Vector2(x, 0)); var here: Array = os.filter(func(o): return String(o.stage) == stage); Desk.words(c, ["To restore", "Ready to mail", "In the mail"][k], Vector2(x + 14, -1), 101, "", 13, HORIZONTAL_ALIGNMENT_CENTER); var g := Desk.thumbs(2, 8)
		for o in here: Desk.thumb(g, o.card, "", func(): win.tray_sel = int(o.uid); Sfx.play("ui_click", 0.5); win.rebuild(), "For %s." % String(o.name), is_same(o, sel))
		if k == 0: for w in mine: Desk.thumb(g, w, "W", func(): win.tray_sel = int(w.uid); Sfx.play("ui_click", 0.5); win.rebuild(), "Your own worn card.", is_same(w, own))
		if k == 0 and n_old > 0: _old_thumb(g, n_old, pick_old, func(): win.tray_sel = OLD; Sfx.play("ui_click", 0.5); win.rebuild())
		for q in range(g.get_child_count(), 2): Desk.hole(g)
		Desk.scroll(c, g, Vector2(x + 14, 21), Vector2(101, 58))
	var s := Desk.sheet(c, "note", Vector2(0, 94), Vector2(RW - 4, 72)); var why := DeskFront.fix_why(win)
	if pick_old:
		var far := HalfDone.damaged_best()                               # 2.0.1: one that was left half done, by you or by a worker
		Desk.words(s, "%d damaged card%s" % [n_old, "" if n_old == 1 else "s"], Vector2(14, 7), 260, "Title", 17); Desk.words(s, "Too dirty and torn to tell what they are. Restore one to find out." if far < 0.01 else "One of them is %d%% done. You go on from there." % maxi(1, int(far * 100.0)), Vector2(14, 29), 364, "", 14)
		Desk.key(s, "Restore one" if far < 0.01 else "Carry on", func(): Jobs.open(win.hud, win.b, Jobs.restore_old(win.b)), Vector2(-12, 44), Vector2(92, 21), "GoldButton", why, "Restore it at the bench. Uses 1 gel and 1 paper."); return
	if sel.is_empty() and own.is_empty(): Desk.words(s, "Nothing to restore", Vector2(14, 7), 360, "Title", 17); Desk.words(s, "Dig up damaged cards in the basement, or wait for customers to bring theirs.", Vector2(14, 28), 364, "", 14); Desk.words(s, "Room for %d. The fee is %d%% of what the card is worth restored." % [G.repair_cap(), int(G.REPAIR_SHARE * 100.0)], Vector2(14, 46), 364, "Soft", 13); return
	if not own.is_empty(): Desk.words(s, String(DB.species[own.sp].name), Vector2(14, 7), 230, "Title", 17); Desk.words(s, "One of your own. Worth %s gold now, %s restored.%s" % [Coin.s(G.card_value(own)), Coin.s(G.full_value(own)), "" if HalfDone.words(own) == "" else " It is %s." % HalfDone.words(own)], Vector2(14, 29), 364, "", 14); Desk.key(s, "Restore" if HalfDone.words(own) == "" else "Carry on", func(): Jobs.open(win.hud, win.b, Jobs.restore(win.b, own)), Vector2(-12, 44), Vector2(92, 21), "GoldButton", why); return
	var st := String(sel.stage); var late: bool = st != "sent" and int(sel.due) < int(G.state.day); Desk.person(s, int(sel.look), float(sel.hue), Vector2(12, 8), false, String(sel.get("kind", ""))); Desk.words(s, "%s for %s" % [String(DB.species[sel.card.sp].name), String(sel.name)], Vector2(52, 6), 210, "Title", 17); Desk.words(s, DeskFront.due_words(sel) if st != "sent" else "Mailed", Vector2(264, 9), 112, "Red" if late else "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	var q := []
	for g2 in 3: var t := sel.duplicate(); t["grade"] = g2; q.append(Coin.s(G.repair_fee(t)))
	Desk.words(s, ("Pays %s gold." % q[1] if q[0] == q[2] else "Pays %s gold for good work, %s for mint, %s for rough." % [q[1], q[2], q[0]]) if st == "in" else "They pay %s gold%s." % [Coin.s(G.repair_fee(sel)), " when they come in" if st == "sent" else ""], Vector2(52, 27), 324, "", 14)
	if st == "in" and HalfDone.words(sel.card) != "": Desk.words(s, HalfDone.words(sel.card), Vector2(176, 49), 100, "Green", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	if st == "in": Desk.key(s, "Restore" if HalfDone.words(sel.card) == "" else "Carry on", func(): Jobs.open(win.hud, win.b, Jobs.restore(win.b, sel.card)), Vector2(-12, 45), Vector2(92, 21), "GoldButton", why, "Restore it at the bench. Uses 1 gel and 1 paper.")
	elif st == "done": Desk.key(s, "Mail back", func(): G.mail_repair(sel); Sfx.play("paper", 0.6), Vector2(-12, 45), Vector2(92, 21), "GoldButton", "", "They come in to pay the day after.")

static func _mail(win, c: Control) -> void:
	## The orders that came by blimp, each a parcel: who wants it, the cards that would go in it, and what it pays.
	var os: Array = G.mail_orders(); var list := Control.new(); list.custom_minimum_size = Vector2(RW - 12, os.size() * 58.0 - 4.0); list.mouse_filter = Control.MOUSE_FILTER_PASS; var y := 0.0; var w := RW - 12.0
	for o in os:
		var m := G.mail_match(o); var need := int(o.n); var can: bool = m.size() >= need; var left := int(o.due) - int(G.state.day); var s := Desk.box(list, UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0, UIKit.BRASS if can else Color(0, 0, 0, 0)), Vector2(0, y), Vector2(w, 54)); s.mouse_filter = Control.MOUSE_FILTER_PASS; y += 58.0; var p: Array = DeskFront.WRITERS.get(String(o.who), ["villager_e", 0.0]); Desk.face(s, "actors/" + String(p[0]), float(p[1]), Vector2(9, 11))
		Desk.words(s, String(o.who), Vector2(48, 4), 118, "Strong", 14); Desk.words(s, G.mail_words(o), Vector2(48, 19), 118, "", 13); var ms := G.mail_split(o, m)
		Desk.words(s, "%s gold + %s tip" % [Coin.s(int(ms[0])), Coin.s(int(ms[1]))] if can else "You can spare %d" % mini(m.size(), need), Vector2(48, 34), 118, "Green" if can else "Red", 13); Desk.words(s, "Last day" if left <= 0 else "%d day%s left" % [left, "" if left == 1 else "s"], Vector2(w - 78, 5), 70, "Red" if left <= 0 else "Soft", 13, HORIZONTAL_ALIGNMENT_CENTER)
		for k in need: var x := 172.0 + k * minf(23.0, 98.0 / maxf(1.0, need - 1.0)); Desk.paint(s, Vector2(x, 11), Vector2(24, 32), func(ci):
			if k < m.size(): Desk.crop(ci, m[k], Rect2(0, 0, 24, 32))
			else: ci.draw_rect(Rect2(0, 0, 24, 32), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 22, 30), UIKit.PAPER_LO); ci.draw_rect(Rect2(3, 3, 18, 26), Color("bda375"), false, 1.0))
		Desk.key(s, "Send", func(): Sfx.play("coin") if G.send_mail(o) > 0 else Sfx.play("error"), Vector2(w - 78, 24), Vector2(70, 22), "GoldButton", "" if can else "It wants %d cards, and you can spare %d." % [need, m.size()], "Sends your cheapest spare cards of this kind.")
	Desk.scroll(c, list, Vector2(0, 0), Vector2(RW, RH))
