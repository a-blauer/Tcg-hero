class_name BlimpWindow
extends GameWindow
## Where the airship goes. 1.10.0: a chart of picture cards, one to a zone, laid out as the land lies: the Greenlands at the foot, the High Reaches at the
## top, Inkhaven beside the first. Pick one and its ticket is made out on the right: the view, how dangerous it is, a map of the zone with its landings to
## choose from, and the fare. The airship flies only to a station you have found on foot.

var sel := ""
var sel_si := -1                  # 1.5.0: which of the picked zone's stations to land at
var here := ""
const CELL := Vector2(84, 56)
const STEP := Vector2(88, 70)

func cover() -> String: return "teal"
func _init(h) -> void:
	hud = h; here = hud.world.isle_at(hud.world.player.position) if hud.world.zone.is_empty() else ""
	if here == "city": here = "home"
	sel = here
	if DB.BIOMES.has(sel) and G.isle_gate(sel) != "": sel = "home"
	if sel == "" or sel == "home":                                   # open on where the road leads next: the first zone you can fly to that is not yet cleared
		for nm in G.isle_order():
			if G.isle_gate(nm) == "" and G.route_done(nm) < G.route_steps(nm).size(): sel = nm; break
	frame("Blimp dock", 600, 330); rebuild()

func stops() -> Array:
	var out := ["home"]
	out.append_array(G.isle_order()); out.append("vault"); return out      # 1.5.0: every zone has stations, the first too

func title_of(nm: String) -> String: return DB.CITY if nm == "home" else (DB.BIOME[nm].name if DB.BIOMES.has(nm) else hud.world.isle_title(nm))
func fare(nm: String) -> int:
	if nm == "home" or nm == G.state.start_biome or G.project("berth"): return 0          # the home run is on your grandmother's standing ticket; with a berth of your own, so is every other
	return 30 if not DB.BIOMES.has(nm) else 15 + 15 * int(G.biome_level.get(nm, 1))
func night() -> bool: return not G.shop_hours()                                          # the dock is shut from 10 pm to 6 am: the only flight is the one home
func night_fare(nm: String) -> int: return fare(nm) + (G.late_fare() if nm == "home" else 0)      # and after midnight the night crew charge for it
func shut(nm: String) -> bool: return DB.BIOMES.has(nm) and G.isle_gate(nm) != ""
func _danger_kind(nm: String) -> String:
	var need := G.rec_level(G.level_of(nm)); var mine: int = G.state.player.level
	return "Green" if mine >= need else ("Gold" if mine >= need - 3 else "Red")

static func view(nm: String, card := true) -> Texture2D: return DB.t("ui/vista/%s%s" % [nm, "_card" if card else ""])

func cell_of(nm: String) -> Vector2:
	## Where a place's picture lies on the chart.
	if nm == "home": return Vector2(0, 3)
	if nm == "vault": return Vector2(0, 0)
	var i := G.isle_order().find(nm); return Vector2(1 + i % 3, 3 - i / 3)

func refresh() -> void:
	var cols := columns([354, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]; left.add_theme_constant_override("separation", 2)
	var ch := Control.new(); ch.custom_minimum_size = Vector2(350, 280); ch.draw.connect(_paint_chart.bind(ch)); left.add_child(ch)
	for nm in stops(): ch.add_child(_cell(nm))
	if night():                                                       # in the open sea between home and the Sealed Isle, where the chart has nothing
		var nl := UIKit.label("The dock is shut for the night. %s" % ("Flights leave again at %s." % G.clock_text(DB.DAY_START) if here == "home" else "You can still fly home." + (" After midnight it costs %s gold." % Coin.s(int(DB.LATE_FARE)))), "Warn", true); nl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; nl.vertical_alignment = VERTICAL_ALIGNMENT_TOP; nl.custom_minimum_size.x = 80; ch.add_child(nl); nl.set_anchors_preset(Control.PRESET_TOP_LEFT); nl.position = Vector2(1, STEP.y + 14.0); nl.size = Vector2(80, 130)
	_ticket(right)

func _paint_chart(ch: Control) -> void:
	## Under the pictures: the regions' names, and the way from one zone to the next as a dotted line.
	var f: Font = DB.fonts["Jersey10-Regular"]
	for r in 4: ch.draw_string(f, Vector2(STEP.x + 1, r * STEP.y + 9.0), String(DB.REGION[3 - r]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color("825106"))
	ch.draw_string(f, Vector2(1, 3 * STEP.y + 9.0), "Home", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color("825106")); ch.draw_string(f, Vector2(1, 9), "Far out to sea", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color("825106"))
	var pts: Array = ["home"]; pts.append_array(G.isle_order())
	for i in pts.size() - 1:
		var a: Vector2 = cell_of(pts[i]) * STEP + Vector2(0, 11) + CELL / 2.0; var b: Vector2 = cell_of(pts[i + 1]) * STEP + Vector2(0, 11) + CELL / 2.0; var n := int(a.distance_to(b) / 5.0); var ok := not shut(String(pts[i + 1]))
		for k in n: ch.draw_rect(Rect2((a.lerp(b, k / float(n))).round(), Vector2(2, 2)), Color("a4632a") if ok else Color("c9b48c"))

func _cell(nm: String) -> Button:
	var b := Button.new(); b.flat = true; b.focus_mode = Control.FOCUS_NONE; b.position = cell_of(nm) * STEP + Vector2(0, 11); b.size = CELL; b.custom_minimum_size = CELL; b.name = "Stop_" + nm
	for st in ["normal", "hover", "pressed", "focus", "hover_pressed", "disabled"]: b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	b.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; b.pressed.connect(func(): sel = nm; sel_si = -1; Sfx.play("ui_click", 0.6); rebuild()); UIKit.juice(b)
	var lock := shut(nm); b.tooltip_text = ("Walk to %s and find one of its three stations first." % title_of(nm)) if lock else ("%s: for level %d and up. Goals: %d of %d done." % [title_of(nm), G.rec_level(G.level_of(nm)), G.route_done(nm), G.route_steps(nm).size()] if DB.BIOMES.has(nm) else title_of(nm))
	b.draw.connect(func():
		var on := nm == sel; var r := Rect2(Vector2.ZERO, CELL); var hot := b.is_hovered()
		b.draw_rect(r.grow(2) if on else r.grow(1), Color("ffd04a") if on else UIKit.NIGHT); b.draw_rect(r, UIKit.NIGHT)
		b.draw_texture_rect_region(view(nm), Rect2(1, 1, CELL.x - 2, CELL.y - 2), Rect2(0, 0, 168, 108), Color(0.42, 0.42, 0.52) if lock else (Color.WHITE if hot or on else Color(0.92, 0.92, 0.92)))
		b.draw_rect(Rect2(1, CELL.y - 15, CELL.x - 2, 14), Color(UIKit.NIGHT, 0.80))
		var f: Font = DB.fonts["Jersey10-Regular"]; var t := title_of(nm); var fs := 13
		while fs > 10 and f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > CELL.x - 6: fs -= 1
		b.draw_string(f, Vector2(2, CELL.y - 4), t, HORIZONTAL_ALIGNMENT_CENTER, CELL.x - 4, fs, Color("a9a2b5") if lock else UIKit.CREAM)
		if lock: b.draw_texture(DB.icon("lock"), Vector2(CELL.x / 2.0 - 8, 13))
		elif DB.BIOMES.has(nm):
			var s := "Lv %d" % G.rec_level(G.level_of(nm)); var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x + 5; b.draw_rect(Rect2(CELL.x - w - 1, 1, w, 12), Color(UIKit.NIGHT, 0.80))
			b.draw_string(f, Vector2(CELL.x - w + 1, 11), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, {"Green": Color("8fe07a"), "Gold": Color("ffd04a"), "Red": Color("ff8a7a")}[_danger_kind(nm)])
			if G.route_done(nm) >= G.route_steps(nm).size(): b.draw_texture(DB.icon("check"), Vector2(1, 1))
		if nm == here: b.draw_texture_rect(DB.t("ui/blimp"), Rect2(4, 14 if DB.BIOMES.has(nm) else 4, 36, 22), false))
	return b

func _ticket(right: VBoxContainer) -> void:
	right.add_theme_constant_override("separation", 3)
	if sel == "": sel = "home"
	# the view, with the place's name across its foot
	var pic := Control.new(); pic.custom_minimum_size = Vector2(216, 78); pic.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; right.add_child(pic); var lock := shut(sel); var nm := sel
	pic.draw.connect(func():
		var w := pic.size.x; var tx := DB.t("ui/vista/" + nm); var src := Vector2(600 - w / 2.0, 176)
		pic.draw_rect(Rect2(0, 0, w, 78), UIKit.NIGHT)
		for k in 4: pic.draw_texture_rect_region(tx, Rect2(1, 1, w - 2, 76), Rect2(src.x, src.y + k * 360 - (8 if nm in ["home", "volcanic"] else 0) + 8, w - 2, 76), Color(0.5, 0.5, 0.6) if lock else Color.WHITE)
		pic.draw_rect(Rect2(1, 52, w - 2, 25), Color(UIKit.NIGHT, 0.74)))
	var tl := UIKit.label(title_of(sel), "LightTitle"); tl.position = Vector2(7, 52); tl.size = Vector2(214, 24); pic.add_child(tl)
	if DB.BIOMES.has(sel):
		var lv := UIKit.label("Level %d" % G.rec_level(G.level_of(sel)), {"Green": "LightGood", "Gold": "LightWarn", "Red": "LightBad"}[_danger_kind(sel)]); lv.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; lv.anchor_right = 1.0; lv.offset_left = 100; lv.offset_right = -7; lv.offset_top = 56; lv.offset_bottom = 74; pic.add_child(lv)
	var why := ""
	if sel == "home": why = "Your home town. %s is on the square." % G.state.town_name
	elif sel == "vault": why = "A sealed door with four slots, one for each region relic. You have %d of 4." % G.gate_relics()
	else: why = String(DB.BIOME[sel].blurb) + (" The enemies there are much too strong for you right now." if int(G.state.player.level) < G.rec_level(G.level_of(sel)) - 3 else "")
	var wl := UIKit.label(why, "Soft", true); wl.custom_minimum_size.x = 214; right.add_child(wl)
	if DB.BIOMES.has(sel): right.add_child(_zone_map())
	elif sel == "home": _waiting_home(right)                          # 1.18.0: what you would come home to
	else: _relics(right)
	var gap := Control.new(); gap.size_flags_vertical = Control.SIZE_EXPAND_FILL; gap.mouse_filter = Control.MOUSE_FILTER_IGNORE; right.add_child(gap)
	# the foot of the ticket: the fare, and the key that flies you there, or why not
	if sel == here and (not DB.BIOMES.has(sel) or G.stations_found(sel).size() < 2): right.add_child(UIKit.label("You are here", "Green")); return
	if lock:
		right.add_child(UIKit.label("Station not found", "Warn")); right.add_child(UIKit.label("Walk to %s and find one of its three stations first." % title_of(sel), "Soft", true)); return
	if night() and sel != "home":                                     # nothing flies out at night
		right.add_child(UIKit.label("No flights at night", "Warn")); right.add_child(UIKit.label("The blimp flies from %s to %s." % [G.clock_text(DB.DAY_START), G.clock_text(DB.SHOP_CLOSE)], "Soft", true)); return
	var f := night_fare(sel); var row := UIKit.hbox(8); right.add_child(row); var fv := UIKit.vbox(-2); fv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(fv)
	fv.add_child(UIKit.label("Fare", "Caption")); fv.add_child(UIKit.label(("%s gold" % Coin.s(f)) if f > 0 else "Free", "Red" if G.funds() < Coin.q(f) else "Strong"))
	var b := UIKit.button("Fly home" if (night() and sel == "home") else "Fly there", func():
		var pay: int = mini(f, int(G.funds())) if sel == "home" else f      # the blimp always takes you home: short of the night fare, it takes what you have
		if G.funds() < Coin.q(pay): Sfx.play("error"); return
		G.spend(pay); var dest := sel; var ds := sel_si; var hh = hud; hh.close_window(false); hh.fly_to(dest, ds), "Primary")
	b.disabled = G.funds() < Coin.q(f) and sel != "home"; b.custom_minimum_size.x = 104; row.add_child(b)
	if sel == "home" and G.late_fare() > 0: right.add_child(UIKit.label("After midnight, flights cost %s gold." % Coin.s(int(DB.LATE_FARE)), "Warn", true))

func _waiting_home(right: VBoxContainer) -> void:
	var todo: Array = G.attention(); right.add_child(UIKit.section("Waiting at home", UIKit.label("%d thing%s" % [todo.size(), "" if todo.size() == 1 else "s"] if not todo.is_empty() else "all good", "Soft"))); var t := G.today()
	for it in todo.slice(0, 5):
		var row := UIKit.hbox(4); right.add_child(row); var ic := UIKit.icon_rect(String(it.icon)); ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; row.add_child(ic); var l := UIKit.label(String(it.text), "", true); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; l.custom_minimum_size.x = 180; row.add_child(l)
	if todo.is_empty(): right.add_child(UIKit.note("Nothing needs your attention."))
	if todo.size() < 5:
		for q in [["Cards sold today", str(int(t.sold))], ["Gold earned today", Coin.s(int(t.gold))], ["Cards on show", str(G.state.cards.filter(func(c): return c.get("stall", false)).size())]]: right.add_child(UIKit.kv(String(q[0]), String(q[1])))
func _relics(right: VBoxContainer) -> void:
	## The four relics the sealed door asks for, and whose they are.
	right.add_child(UIKit.section("The four slots"))
	for z in G.gate_zones():
		var has: bool = G.state.relics.has(z); var row := UIKit.hbox(4); right.add_child(row); row.add_child(UIKit.icon_rect("check" if has else "lock")); var v := UIKit.vbox(-3); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(v)
		v.add_child(UIKit.label(String(DB.RELICS[z][0]) if DB.RELICS.has(z) else title_of(z), "Strong" if has else "")); v.add_child(UIKit.label("You have it" if has else "Guarded by the boss of %s" % title_of(z), "Green" if has else "Caption"))

func _zone_map() -> Control:
	## The zone from above, and its three landings: click one you have found to come down there.
	var found := G.stations_found(sel); var i: int = hud.world.order.find(sel); var zr: Rect2i = hud.world.zone_rect(i); zr.size.y = World.ZH; var x0 := 9999.0; var x1 := 0.0
	for y in range(zr.position.y, zr.end.y, 16): x0 = minf(x0, hud.world._west(y)); x1 = maxf(x1, hud.world._east(y))      # the land alone, without the open sea on either side
	var src := Rect2((x0 - 14.0) / 8.0, zr.position.y / 8.0, (x1 - x0 + 28.0) / 8.0, zr.size.y / 8.0); var k := minf(106.0 / src.size.y, 136.0 / src.size.x); var W := roundf(src.size.x * k); var Hm := roundf(src.size.y * k)
	if sel_si < 0 or not found.has(sel_si): sel_si = int(found[0]) if not found.is_empty() else 0
	var row := UIKit.hbox(6); var m := Control.new(); m.custom_minimum_size = Vector2(W + 2, Hm + 2); m.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; row.add_child(m); var nm := sel; var lock := shut(sel)
	m.draw.connect(func():
		m.draw_rect(Rect2(0, 0, W + 2, Hm + 2), UIKit.NIGHT); m.draw_texture_rect_region(hud.world.map_tex, Rect2(1, 1, W, Hm), src, Color(0.45, 0.45, 0.5) if lock else Color.WHITE))
	var names := UIKit.vbox(3); names.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(names); names.add_child(UIKit.label("Land at", "Soft"))
	for si in hud.world.zone_stations(sel):
		var ok := G.station_found(sel, si); var at: Vector2 = (Vector2(hud.world.dock_tile(sel, si)) / 8.0 - src.position) * k + Vector2(1, 1)
		if ok or lock == false:
			var pin := Button.new(); pin.flat = true; pin.focus_mode = Control.FOCUS_NONE; pin.size = Vector2(18, 18); pin.position = at - Vector2(9, 9); pin.disabled = not ok; pin.tooltip_text = World.station_name(sel, si) if ok else "Not found yet. Walk up to it once to unlock flights there."
			for st in ["normal", "hover", "pressed", "focus", "disabled"]: pin.add_theme_stylebox_override(st, StyleBoxEmpty.new())
			pin.pressed.connect(func(): sel_si = si; Sfx.play("ui_click", 0.6); rebuild()); m.add_child(pin)
			pin.draw.connect(func():
				var on: bool = ok and si == sel_si; var c := Color("ffd04a") if on else (Color("fbf1df") if ok else Color("8c8798")); var q := 5.0 if on else 4.0
				pin.draw_circle(Vector2(9, 9), q + 1.5, UIKit.NIGHT); pin.draw_circle(Vector2(9, 9), q, c); pin.draw_string(DB.fonts["Jersey10-Regular"], Vector2(0, 13), str(si + 1) if ok else "?", HORIZONTAL_ALIGNMENT_CENTER, 18, 11, UIKit.NIGHT))
		var sb := UIKit.button(("%d  %s" % [si + 1, String(World.STATION_WORDS[si])]) if ok else "?", func(): sel_si = si; rebuild(), "Pill"); sb.toggle_mode = true; sb.set_pressed_no_signal(ok and si == sel_si); sb.disabled = not ok; sb.alignment = HORIZONTAL_ALIGNMENT_LEFT
		sb.tooltip_text = World.station_name(nm, si) if ok else "Not found yet. Walk up to it once to unlock flights there."; names.add_child(sb)
	names.add_child(UIKit.label("Goals %d of %d" % [G.route_done(sel), G.route_steps(sel).size()], "Caption")); var pr := G.set_progress(sel); names.add_child(UIKit.label("Cards %d of %d" % [int(pr[0]), int(pr[1])], "Caption"))
	return row
