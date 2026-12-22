class_name BlimpWindow
extends GameWindow
## Where the blimp goes. Every zone with a station is one line of a list, nearest first: how dangerous it is, how far along its road you are, what the ride costs.
## The blimp flies only to a station you have found on foot. Pick one and its road is laid out beside the list.

var sel := ""
var sel_si := -1                  # 1.5.0: which of the picked zone's stations to land at
var here := ""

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

func _thumb(nm: String, px: int) -> TextureRect:
	## The island as the chart draws it.
	var ir: Rect2i = hud.world.isle_rect("city" if nm == "home" else nm); var side := mini(ir.size.x, ir.size.y) / 8.0; var mid := Vector2(ir.position + ir.size / 2) / 8.0
	var at := AtlasTexture.new(); at.atlas = hud.world.map_tex; at.region = Rect2(mid.x - side / 2.0, mid.y - side / 2.0, side, side)
	var t := TextureRect.new(); t.texture = at; t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_SCALE; t.custom_minimum_size = Vector2(px, px); t.mouse_filter = Control.MOUSE_FILTER_IGNORE; t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return t

func _danger_kind(nm: String) -> String:
	var need := G.rec_level(G.level_of(nm)); var mine: int = G.state.player.level
	return "Green" if mine >= need else ("Gold" if mine >= need - 3 else "Red")

func refresh() -> void:
	var cols := columns([262, 0]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	var cleared: int = (G.state.get("routes", []) as Array).size()
	var prog_l := UIKit.label("bosses %d/%d" % [cleared, DB.ISLE_BOSS.size()], "Soft"); prog_l.tooltip_text = "Region bosses beaten: %d of 4" % G.gates_down(); prog_l.mouse_filter = Control.MOUSE_FILTER_STOP
	left.add_child(UIKit.section("Where to?", prog_l))
	if night(): left.add_child(UIKit.note("The dock is shut for the night. %s" % ("Flights leave again at %s." % G.clock_text(DB.DAY_START) if here == "home" else "The only flight is the one home." + " After midnight it costs %s gold." % Coin.s(int(DB.LATE_FARE))), "Red"))
	var list := UIKit.vbox(2)
	for nm in stops():
		var bt := Button.new(); bt.theme_type_variation = "Slot"; bt.focus_mode = Control.FOCUS_NONE; bt.toggle_mode = true; bt.set_pressed_no_signal(nm == sel); bt.custom_minimum_size = Vector2(244, 28)
		bt.pressed.connect(func(): sel = nm; sel_si = -1; Sfx.play("ui_click", 0.6); rebuild()); UIKit.juice(bt)
		var hb := UIKit.hbox(5); hb.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.position = Vector2(4, 2); hb.size = Vector2(236, 24); bt.add_child(hb)
		hb.add_child(_thumb(nm, 22))
		var known: bool = not DB.BIOMES.has(nm) or G.town(nm).found
		var nl := UIKit.label(title_of(nm) if known or DB.BIOMES.has(nm) else "?"); nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nl.clip_text = true; nl.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.add_child(nl)
		if nm == here: var yl := UIKit.label("here", "Green"); yl.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.add_child(yl)
		if DB.BIOMES.has(nm) and G.isle_gate(nm) != "":                # no flights until you have found its station
			nl.theme_type_variation = "Soft"; var lk := UIKit.icon_rect("lock"); lk.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.add_child(lk)
			bt.tooltip_text = "Walk to %s and find one of its three stations first." % title_of(nm)
		elif DB.BIOMES.has(nm):
			var done := G.route_done(nm); var steps := G.route_steps(nm).size()
			var rl := UIKit.label("%d/%d" % [done, steps], "Gold" if done == steps else "Soft"); rl.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.add_child(rl)
			var dl := UIKit.label("Lv %d" % G.rec_level(G.level_of(nm)), _danger_kind(nm)); dl.custom_minimum_size.x = 34; dl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; dl.mouse_filter = Control.MOUSE_FILTER_IGNORE; hb.add_child(dl)
			bt.tooltip_text = "%s: for level %d and up. Goals: %d of %d done." % [title_of(nm), G.rec_level(G.level_of(nm)), done, steps]
		list.add_child(bt)
	left.add_child(UIKit.fill(list, 120))      # 0.90.0: the list takes the whole column
	# ---------------------------------------------------------------- the one you picked
	if sel == "": sel = "home"      # 0.90.0: never an empty page: home is shown until you pick
	var hp := UIKit.hero(8); right.add_child(hp[0]); var hv := UIKit.vbox(3); hv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; hp[1].add_child(hv); var top := UIKit.hbox(8); hv.add_child(top)
	var tw := PanelContainer.new(); tw.theme_type_variation = "Well"; tw.size_flags_vertical = Control.SIZE_SHRINK_CENTER; tw.add_child(_thumb(sel, 34)); top.add_child(tw)
	var tv := UIKit.vbox(0); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tv.alignment = BoxContainer.ALIGNMENT_CENTER; top.add_child(tv); tv.add_child(UIKit.label(title_of(sel), "LightTitle"))
	if sel == "home":
		var bl1 := UIKit.label("Home. %s is on the square." % G.state.town_name, "Dim", true); bl1.custom_minimum_size.x = 290; hv.add_child(bl1)
	elif sel == "arena":
		var bl2 := UIKit.label("The tournament ground.", "Dim", true); bl2.custom_minimum_size.x = 290; hv.add_child(bl2)
		right.add_child(UIKit.label("You need a full deck of %d cards to enter." % Ring.DECK, "Gold" if G.ring_deck().size() >= Ring.DECK else "Red", true))
	elif sel == "vault":
		var bl3 := UIKit.label("A door with four slots, one per region relic.", "Dim", true); bl3.custom_minimum_size.x = 290; hv.add_child(bl3)
		right.add_child(UIKit.label("You have %d of 4 region relics." % G.gate_relics(), "Gold" if G.gate_relics() >= 4 else "Soft"))
	else:
		var lv := G.level_of(sel); var need := G.rec_level(lv); var mine: int = G.state.player.level
		var bl4 := UIKit.label(String(DB.BIOME[sel].blurb), "Dim", true); bl4.custom_minimum_size.x = 290; hv.add_child(bl4)
		right.add_child(UIKit.label("For level %d and up. You are level %d." % [need, mine], {"Gold": "Warn"}.get(_danger_kind(sel), _danger_kind(sel)), true))
		if mine < need - 3: right.add_child(UIKit.label("Much too strong for you yet.", "Red", true))
		right.add_child(UIKit.section("Goals here", UIKit.label("%d of %d" % [G.route_done(sel), G.route_steps(sel).size()], "Soft")))
		var open_next := true
		for st in G.route_steps(sel):
			var row := UIKit.hbox(5); row.add_child(UIKit.icon_rect("check" if st[1] else ("star" if open_next else "lock")))
			var sl := UIKit.label(String(st[0]), "" if (st[1] or open_next) else "Soft", true); sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(sl); right.add_child(row)
			if not st[1]: open_next = false
		var pr := G.set_progress(sel)
		if G.isle_gate(sel) == "": right.add_child(UIKit.kv("Creatures printed", "%d of %d" % [int(pr[0]), int(pr[1])])); right.add_child(UIKit.kv("Relic", "Yours" if G.state.relics.has(sel) else "Not found"))
	right.add_child(UIKit.spacer(0, 2))
	if sel == here:
		tv.add_child(UIKit.status("You are here", "good"))
		if not DB.BIOMES.has(sel) or G.stations_found(sel).size() < 2: return      # 1.5.0: in a zone, you may still fly on to another of its stations
	if DB.BIOMES.has(sel) and G.isle_gate(sel) != "":
		tv.add_child(UIKit.status("Station not found", "warn")); var lrow := UIKit.hbox(5); lrow.add_child(UIKit.icon_rect("lock"))
		var ll := UIKit.label("Walk to %s and find one of its three stations first." % title_of(sel), "Warn", true); ll.size_flags_horizontal = Control.SIZE_EXPAND_FILL; lrow.add_child(ll); right.add_child(lrow); return
	if night() and sel != "home":                                     # nothing flies out at night
		tv.add_child(UIKit.status("No flights at night", "warn")); right.add_child(UIKit.label("The blimp flies from %s to %s. %s" % [G.clock_text(DB.DAY_START), G.clock_text(DB.SHOP_CLOSE), "Go to bed and fly in the morning." if here == "home" else "Tonight it will only take you home."], "Warn", true)); return
	if DB.BIOMES.has(sel):                                             # 1.5.0: three stations to a zone: land at any you have found
		var found := G.stations_found(sel)
		if sel_si < 0 or not found.has(sel_si): sel_si = int(found[0]) if not found.is_empty() else 0
		var srow := UIKit.hbox(3); srow.add_child(UIKit.label("Land at", "Soft"))
		for si in hud.world.zone_stations(sel):
			var ok := G.station_found(sel, si); var nm2 := String(World.STATION_WORDS[si])
			var sb := UIKit.button(nm2 if ok else "?", func(): sel_si = si; Sfx.play("ui_click", 0.6); rebuild(), "Pill"); sb.toggle_mode = true; sb.set_pressed_no_signal(ok and si == sel_si); sb.disabled = not ok
			sb.tooltip_text = World.station_name(sel, si) if ok else "Not found yet. Walk up to it once and the blimp flies there."; srow.add_child(sb)
		right.add_child(srow)
	var f := night_fare(sel); var fv := UIKit.vbox(1); fv.alignment = BoxContainer.ALIGNMENT_CENTER; top.add_child(fv)
	var b := UIKit.button("Fly home" if (night() and sel == "home") else "Fly there", func():
		var pay: int = mini(f, int(G.funds())) if sel == "home" else f      # the blimp always takes you home: short of the night fare, it takes what you have
		if G.funds() < Coin.q(pay): Sfx.play("error"); return
		G.spend(pay); var dest := sel; var ds := sel_si; var hh = hud; hh.close_window(false); hh.fly_to(dest, ds), "Primary")
	b.disabled = G.funds() < Coin.q(f) and sel != "home"; fv.add_child(b)
	var fl := UIKit.label(("%s gold fare" % Coin.s(f)) if f > 0 else "no fare", "LightBad" if G.funds() < Coin.q(f) else "CaptionLight"); fl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; fv.add_child(fl)
	if sel == "home" and G.late_fare() > 0: right.add_child(UIKit.label("After midnight: %s gold night fare." % Coin.s(int(DB.LATE_FARE)), "Warn", true))
	elif G.funds() < Coin.q(f): right.add_child(UIKit.label("You are %s gold short for the fare." % Coin.s((f - G.funds())), "Red"))
