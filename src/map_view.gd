class_name MapView
extends Control
## A chart of the island the tamer is standing on.
var world
var isle := ""
var box := Vector2(350, 258)       # the room the map has: it is drawn as large as fits, keeping its shape
const S := 236.0                   # (the size it once was: kept for what still asks)

func _init() -> void:
	custom_minimum_size = box

var region := -1                    # 0.71.0: 0 to 3 shows a whole region instead of one place
var boss_sel := ""                  # the zone whose boss mark is picked
signal boss_picked(zone: String)
func key() -> String: return isle if region < 0 else "region%d" % region
func zones() -> Array:
	## The zones this map shows.
	if region >= 0: return [String(world.order[region * 3]), String(world.order[region * 3 + 1]), String(world.order[region * 3 + 2])]
	return [isle] if DB.BIOMES.has(isle) else []
func _boss_at(b: String) -> Vector2:
	var t: Vector2i = world.boss_spot(b if "_" in b else b + "_3"); return Vector2(-999, -999) if t.x < 0 else _pt(Vector2(t)).round()
var hover_place := ""
var hover_at := Vector2.ZERO
func _notification(what: int) -> void:
	if what == NOTIFICATION_MOUSE_EXIT and hover_place != "": hover_place = ""; queue_redraw()
func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouseMotion and region < 0:                     # 0.78.0: the place under the pointer says its name
		var hb := ""; var hd := 9.0; var ha := Vector2.ZERO
		for q in world.pois:
			if String(q.get("name", "")) == "" or not zones().has(String(q.get("biome", ""))) or not (q.kind == "cave" or (q.kind == "sight" and G.state.poi.has("f%d" % int(q.id)))): continue
			var lq := _pt(Vector2(q.tx, q.ty)); var dd2: float = lq.distance_to(ev.position)
			if dd2 < hd: hd = dd2; hb = ("Cave: " if q.kind == "cave" else "") + String(q.name); ha = lq
		if hb != hover_place: hover_place = hb; hover_at = ha; queue_redraw()
	if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		var best := ""; var bd := 11.0
		for zb in zones():
			for b in BossBook.of_zone(String(zb)):
				var dd: float = _boss_at(String(b)).distance_to(ev.position)
				if dd < bd: bd = dd; best = String(b)
		boss_sel = best; boss_picked.emit(best); queue_redraw(); accept_event()
func _rect() -> Rect2i: return world.chart_rect(key())
func _fit() -> Rect2:
	## Where the chart is drawn inside its room: as large as fits, keeping its shape, on whole pixels.
	var r := _rect(); var k := minf(box.x / float(r.size.x), box.y / float(r.size.y)); var sz := (Vector2(r.size) * k).floor(); return Rect2(((box - sz) / 2.0).floor(), sz)
func _pt(tile: Vector2) -> Vector2:
	var r := _rect(); var f := _fit(); return f.position + (tile - Vector2(r.position)) * (f.size.x / float(r.size.x))

func _clip(a: Vector2, b: Vector2, r: Rect2) -> Array:
	## The part of a line that lies inside a rectangle: [from, to], or [] if none of it does.
	var t0 := 0.0; var t1 := 1.0; var d := b - a
	for e in [[-d.x, a.x - r.position.x], [d.x, r.end.x - a.x], [-d.y, a.y - r.position.y], [d.y, r.end.y - a.y]]:
		if absf(e[0]) < 0.00001:
			if e[1] < 0.0: return []
		else:
			var t: float = e[1] / e[0]
			if e[0] < 0.0: t0 = maxf(t0, t)
			else: t1 = minf(t1, t)
	return [] if t0 > t1 else [a + d * t0, a + d * t1]

## 0.88.0: drawn as a map. MapPaint paints the land on parchment; on it go the roads (the main road inked bold, roads in a firm line, footpaths
## dotted), a small set of marks drawn in one hand (a castle for the city gate, a blimp, a boss's skull, a pillar for a landmark, a ring for a place),
## names set in ink with a halo of paper so they read over anything and never sit on one another, an arrow for you that points the way you face,
## and a compass rose. A region's map leaves the zones you have not been to blank.
const INK := Color("4b2a1b")         # 0.92.0: palette steps (wood_dark 1, fur_cream 2, cloth_red 2, brass 4)
const PAPER := Color("ecdcc0")
const RED := Color("b8443c")
const GILT := Color("dfad65")

var taken: Array = []                 # where names have been set this time, so no two sit on one another
var road_cache := {}                  # key -> [[a, b, tier], ...] on the map, and footpaths as polylines

func unfound_stations() -> int:
	## 0.91.0: how many stations this map shows that have not been found yet (drawn faint), for the legend.
	var n := 0
	for zb in zones():
		for si in world.zone_stations(zb):
			if not G.station_found(zb, si): n += 1
	return n

func hidden() -> Array:
	## The zones of a region nobody has walked into yet: blank on its map.
	var out := []
	if region < 0: return out
	for zb in zones():
		if not G.town(zb).get("found", false): out.append(zb)
	return out

func _roads(f0: Rect2) -> Dictionary:
	var hk := key() + ":" + str(f0) + ":" + ",".join(hidden())
	if road_cache.has(hk): return road_cache[hk]
	var hid := hidden(); var lines := []; var dots := []
	for rd in world.chart_roads(key()):
		var tier := int(rd[4]) if (rd as Array).size() > 4 else (0 if float(rd[2]) >= 1.4 else 2)
		if region >= 0 and tier >= 2: continue
		if tier == 2: continue                                          # footpaths are drawn from their whole lines, so they can be dotted evenly
		if not hid.is_empty() and hid.has(world.isle_at((rd[0] + rd[1]) * 8.0)): continue
		var cl := _clip(_pt(rd[0]), _pt(rd[1]), f0)
		if not cl.is_empty(): lines.append([(cl[0] as Vector2).floor() + Vector2(0.5, 0.5), (cl[1] as Vector2).floor() + Vector2(0.5, 0.5), tier])      # 0.92.0: on whole pixels
	if region < 0:
		for ln in RoadNet.lines:
			if int(ln.tier) != 2 or not zones().has(String(ln.zone)): continue
			var pl := PackedVector2Array()
			for v in ln.pts: pl.append(_pt(v))
			dots.append(pl)
	road_cache[hk] = {"lines": lines, "dots": dots}; return road_cache[hk]

func _label(q: Vector2, text: String, size := 14, bold := false, force := false, wide := false, only := false) -> bool:
	## A name in ink with a halo of paper. Set where asked, or beside it, or not at all if every place near it is taken (unless forced: then
	## where asked, if nowhere near it is free). wide: look further afield for room (a zone's name on a region's map).
	var f: Font = DB.fonts["Jersey15-Regular" if bold else "Jersey10-Regular"]; var tw := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var f0 := _fit(); var offs := [Vector2.ZERO, Vector2(0, 16), Vector2(tw * 0.5 + 8, 6), Vector2(-tw * 0.5 - 8, 6)]
	if wide: offs = [Vector2.ZERO, Vector2(0, -16), Vector2(0, 16), Vector2(0, -30), Vector2(0, 30), Vector2(0, -44), Vector2(0, 44)]
	if only: offs = [Vector2.ZERO]
	if force: offs.append(Vector2.ZERO)
	for oi in offs.size():
		var off: Vector2 = offs[oi]; var last := force and oi == offs.size() - 1
		var p: Vector2 = q + off; p.x = clampf(p.x, f0.position.x + tw * 0.5 + 3, f0.end.x - tw * 0.5 - 3); p.y = clampf(p.y, f0.position.y + size * 0.6 + 2, f0.end.y - 3)
		var box := Rect2(p.x - tw * 0.5 - 2, p.y - size * 0.62, tw + 4, size * 0.72)
		var free := true
		for tb in taken:
			if (tb as Rect2).intersects(box): free = false; break
		if not free and not last: continue
		taken.append(box)
		draw_string_outline(f, Vector2(p.x - tw * 0.5, p.y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 4, Color(PAPER, 0.92)); draw_string(f, Vector2(p.x - tw * 0.5, p.y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, INK)
		return true
	return false

func _banner(q: Vector2, text: String) -> void:
	## The name of the map, on a ribbon across its head. 0.92.0: on whole pixels, in palette colours; the tails have a swallowtail notch.
	var f: Font = DB.fonts["Jersey15-Regular"]; var tw := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x; var hw := roundf(tw * 0.5 + 10.0)
	q = q.round(); var y0 := q.y - 9.0; var y1 := q.y + 7.0; var th := int(y1 - y0)
	for side in [-1, 1]:                                                # the tails, folded behind
		var inner: float = q.x + side * (hw - 4.0)
		for r in th:
			var notch: int = maxi(0, 4 - absi(r - th / 2)); var x_far: float = inner + side * (13 - notch); var lo := minf(inner, x_far); var y := y0 + 4 + r
			draw_rect(Rect2(lo, y, absf(x_far - inner), 1), INK)
			if r > 0 and r < th - 1: draw_rect(Rect2(lo + (1 if side < 0 else 0), y, absf(x_far - inner) - 1, 1), Color("a57018"))
	draw_rect(Rect2(q.x - hw - 1, y0 - 1, hw * 2 + 2, y1 - y0 + 2), INK); draw_rect(Rect2(q.x - hw, y0, hw * 2, y1 - y0), Color("fbf1df")); draw_rect(Rect2(q.x - hw + 2, y0 + 2, hw * 2 - 4, 1), GILT)
	draw_rect(Rect2(q.x - hw, y1 - 1, hw * 2, 1), Color("ecdcc0"))
	taken.append(Rect2(q.x - hw - 9, y0 - 1, hw * 2 + 18, y1 - y0 + 6))
	draw_string(f, Vector2(roundf(q.x - tw * 0.5), y1 - 2), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, INK)

const SITE_PIX := {"seam": [".ooo..", "osllo.", "oslgoo", "ogllso", "oooooo"], "stone": ["..oo...", ".osso..", "ossloo.", "osllsso", "ooooooo"], "timber": [".oooo.", "olwwlo", "owoowo", "owoowo", "olwwlo", ".oooo."], "crop": ["..yo.", ".yyyo", "oyyyo", ".oyo.", "..bo.", "..bo."]}
func _site(q: Vector2, st: Dictionary, gone: bool) -> void:
	var k := String(st.kind)
	if k == "garden":
		if gone: draw_rect(Rect2(q - Vector2(3, 3), Vector2(6, 6)), Color(INK, 0.35), false, 1.0)
		else: _spr("ink%d" % int(st.ink), q)
		return
	var tint: Color = {"ore_iron": Color("d08a5a"), "ore_coal": Color("3a3a44"), "ore_mithril": Color("8ccde0"), "ore_adamant": Color("7ac07a"), "ore_salt": Color("f6f4ee")}.get(String(st.id), Color("d08a5a"))
	var C := {"o": INK, "s": Color("c8c4bc"), "l": Color("9a948c") if k == "seam" else Color("c08a50"), "g": tint, "w": Color("f0cf98"), "y": Color("f0c040"), "b": Color("a8782c")}; var P: Array = SITE_PIX[k]
	for y in P.size():
		for x in String(P[y]).length():
			var ch: String = P[y][x]
			if ch != "." and (not gone or ch == "o"): draw_rect(Rect2(q + Vector2(x - 3, y - 3), Vector2(1, 1)), Color(C[ch], 0.45 if gone else 1.0))

func _spr(name: String, q: Vector2) -> void:
	## 0.92.0: one of the map's marks (pixel art: art92_uiart_hud.py), centred on a point and set on whole pixels.
	var t: AtlasTexture = UIKit.sprite("map_marks", name)
	if t != null: draw_texture(t, (q - t.get_size() / 2.0).round())

func _castle(q: Vector2) -> void:
	## The city, or its gate: a small castle.
	_spr("castle", q)
func _pillar(q: Vector2) -> void:
	## A landmark: a standing stone.
	_spr("pillar", q)
func _camp(q: Vector2) -> void:
	## 0.97.0: an outpost of the zone's folk: the map's camp mark, so it reads apart from a landmark's pillar.
	_spr("camp", q)
func _ring(q: Vector2, filled: bool) -> void:
	## A place you have found: a small ring.
	_spr("ring_on" if filled else "ring", q)
func _boss_mark(q: Vector2, beaten: bool, picked: bool, big: bool) -> void:
	## A boss: a horned skull in a dark diamond. Red until it is beaten, then pale. Gold corners round it when it is the one picked.
	_spr(("boss_done" if beaten else "boss") + ("_big" if big else ""), q)
	if picked:
		var r := 11.0 if big else 10.0; var c := q.round()
		for sx in [-1.0, 1.0]:
			for sy in [-1.0, 1.0]:
				var cx: float = c.x + sx * r; var cy: float = c.y + sy * r
				draw_rect(Rect2(minf(cx, cx - sx * 3.0), cy, 4, 1), Color("fec665")); draw_rect(Rect2(cx, minf(cy, cy - sy * 3.0), 1, 4), Color("fec665"))
func _mark(p: Vector2, col: Color, label := "") -> void:
	p = p.round(); draw_rect(Rect2(p - Vector2(4, 4), Vector2(8, 8)), INK); draw_rect(Rect2(p - Vector2(3, 3), Vector2(6, 6)), col); draw_rect(Rect2(p - Vector2(3, 3), Vector2(6, 2)), col.lightened(0.3))
	if label != "": _label(p + Vector2(0, -8), label, 14, true)
func _house(p: Vector2, col: Color) -> void:
	## A shop, a property or your own shop, on the city's plan: a little house with its roof in its color.
	_spr({"6a8ad0": "house_shop", "e8b840": "house_lot"}.get(col.to_html(false), "house_home"), p)

var drawn := []                    # 0.91.0: the marks drawn last time, [kind, where], for who asks what is on the map
var show_inks := false              # ink plants are off the map until asked for: one switch on the Map page
func _blimp(q: Vector2, found := true) -> void:
	## A blimp station: a small orange airship. One not yet found (you cannot fly there yet) is the same ship drawn faint.
	_spr("blimp" if found else "blimp_far", q)
func _flag(q: Vector2) -> void:
	## Your task: a gold pennant on a pole, planted where the task is.
	var t: AtlasTexture = UIKit.sprite("map_marks", "flag")
	if t != null: draw_texture(t, (q - Vector2(1, 13)).round())
func _you(q: Vector2) -> void:
	## You: an arrow pointing the way you face, on a pale disc.
	var dir: Vector2 = world.player.aim if world.player != null and (world.player.aim as Vector2).length() > 0.1 else Vector2.UP
	_spr("you_%d" % UIKit.dir8(dir), q)
func _compass(cq: Vector2) -> void:
	## A compass rose: north is up.
	_spr("rose", cq)
	var f: Font = DB.fonts["Jersey15-Regular"]; var at := cq.round() + Vector2(-3, -13); draw_string_outline(f, at, "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, 3, Color(PAPER, 0.9)); draw_string(f, at, "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, INK)

func _draw() -> void:
	if isle == "": isle = world.isle_at(world.player.position if world.zone.is_empty() else world.return_pos)
	var f0 := _fit(); taken.clear()
	draw_rect(Rect2(f0.position - Vector2(5, 5), f0.size + Vector2(10, 10)), Color(UIKit.NIGHT, 0.18))      # the sheet, in a frame: a shadow, an ink rule, a gilt rule, an ink rule
	draw_rect(Rect2(f0.position - Vector2(4, 4), f0.size + Vector2(8, 8)), INK); draw_rect(Rect2(f0.position - Vector2(3, 3), f0.size + Vector2(6, 6)), GILT); draw_rect(Rect2(f0.position - Vector2(3, 3), f0.size + Vector2(6, 1)), Color("f1c992")); draw_rect(Rect2(f0.position - Vector2(1, 1), f0.size + Vector2(2, 2)), INK)
	for cn in [f0.position, Vector2(f0.end.x, f0.position.y), Vector2(f0.position.x, f0.end.y), f0.end]:      # 0.92.0: the corner studs as stepped diamonds on whole pixels
		for k in 5: draw_rect(Rect2(cn.x - 4 + k, cn.y - k, 9 - k * 2, 1 + k * 2), INK)
		for k in 3: draw_rect(Rect2(cn.x - 2 + k, cn.y - k, 5 - k * 2, 1 + k * 2), GILT)
	var hid := hidden()
	draw_texture_rect(MapPaint.paper(world, key(), int(f0.size.x), hid), f0, false)
	var rr := _roads(f0)
	for pl in rr.dots:                                                  # footpaths: a dotted line, evenly spaced however the path is cut into pieces
		var acc := 0.0
		for k in range(1, (pl as PackedVector2Array).size()):
			var a: Vector2 = pl[k - 1]; var z: Vector2 = pl[k]; var d := a.distance_to(z)
			while acc <= d:
				var p := a.lerp(z, acc / maxf(d, 0.001))
				if f0.has_point(p): draw_rect(Rect2(p.floor(), Vector2(1, 1)), Color(INK, 0.75))      # 0.92.0: one whole pixel
				acc += 2.8
			acc -= d
	for ln in rr.lines:
		if int(ln[2]) == 3: draw_line(ln[0], ln[1], Color("875933"), 1.0)             # boards and jetties (0.92.0: whole pixels: 1, 3 and 1 wide)
		elif int(ln[2]) == 1: draw_line(ln[0], ln[1], Color(INK, 0.85), 1.0)
	for ln in rr.lines:
		if int(ln[2]) == 0: draw_line(ln[0], ln[1], INK, 3.0)
	for ln in rr.lines:
		if int(ln[2]) == 0: draw_line(ln[0], ln[1], Color("fbf1df"), 1.0)
	if show_inks and region < 0:
		for st in world.sites:                                          # 1.7.0: every place to gather: ink gardens, ore seams, timber, crops. One you have cleared today is a faint outline until it grows back
			if not zones().has(String(st.biome)) or hid.has(String(st.biome)): continue
			var spent: bool = world.site_done(st) > 0.7
			if not (spent and st.get("once", false)): _site(_pt(Vector2(st.tx, st.ty)).round(), st, spent)      # 1.10.1: what never grows back comes off the map
	if region < 0: _banner(Vector2(f0.get_center().x, f0.position.y + 13), String(DB.BIOME[isle].name) if DB.BIOMES.has(isle) else String(world.isle_title(isle)))
	elif region >= 0: _banner(Vector2(f0.get_center().x, f0.position.y + 13), String(DB.REGION[region]).trim_prefix("The "))
	var pp := _pt((world.player.position if world.zone.is_empty() else world.return_pos) / DB.TILE)
	if f0.has_point(pp): taken.append(Rect2(pp - Vector2(8, 8), Vector2(16, 16)))
	var marks := []                                                     # [where, what, name] for every mark, drawn after the names have been placed round them
	if zones().has(String(world.order[0])) or isle == "city": marks.append([_pt(Vector2(world.gate_tile())), "gate", "North Gate"])
	for zb in zones():
		for si in world.zone_stations(zb): marks.append([_pt(Vector2(world.dock_tile(zb, si)) + Vector2(2, 1)).round(), "blimp" if G.station_found(zb, si) else "blimp_far", ""])      # 0.91.0: every station is on the map, even in a zone not yet walked; one not yet found is drawn faint
		if hid.has(zb): continue
		for bid in BossBook.of_zone(String(zb)):                      # 1.7.0: all three of its bosses
			var bq := _boss_at(String(bid))
			if bq.x > -900.0 and f0.grow(4).has_point(bq): marks.append([bq, "boss", String(bid)])
	if region < 0 and not DB.BIOMES.has(isle):
		if isle != "city" and isle != "arena": marks.append([_pt(Vector2(world.centers[isle])), "isle", "The Vault"])      # 1.2.0: the tournaments are in town now
		marks.append([_pt(Vector2(world.dock_tile(isle)) + Vector2(2, 1)).round(), "blimp", ""])
	for q in world.pois:                                                # landmarks and places you have come across (a region's map shows only the landmarks)
		if q.kind != "sight" or not zones().has(String(q.get("biome", ""))) or hid.has(String(q.biome)) or not G.state.poi.has("f%d" % int(q.id)): continue
		var lm := String(world.placed.get((int(q.ty) - 2) * World.N + int(q.tx), "")).begins_with("lm_")
		if lm or region < 0: marks.append([_pt(Vector2(q.tx, q.ty)).round(), "landmark" if lm else "place", String(q.get("name", ""))])
	for q in world.pois:                                                # 1.10.2: the caves, found or not: a mound of rock with a way in. Point at one for its name
		if q.kind == "cave" and zones().has(String(q.get("biome", ""))) and not hid.has(String(q.biome)): marks.append([_pt(Vector2(q.tx, q.ty)).round(), "cave", String(q.get("name", ""))])
	var posts := []                                                     # 0.97.0: the hostiles' outposts you have been inside: their walls drawn to size, a camp mark and the name
	for q in world.pois:
		if q.kind != "outpost" or not zones().has(String(q.get("biome", ""))) or hid.has(String(q.biome)) or not G.state.poi.has("f%d" % int(q.id)): continue
		var a0 := _pt(Vector2(int(q.tx) - int(q.hw), int(q.ty) - int(q.hh))).round(); var a1 := _pt(Vector2(int(q.tx) + int(q.hw), int(q.ty) + int(q.hh))).round()
		posts.append(Rect2(a0, (a1 - a0).max(Vector2(4, 4))))
		marks.append([_pt(Vector2(q.tx, q.ty)).round(), "outpost", String(q.get("name", ""))])
	for pr in posts:
		draw_rect(pr, Color("7a2e22", 0.22)); draw_rect(pr, Color("5a2018", 0.9), false, 1.0)
		for cn in [pr.position, Vector2(pr.end.x - 2, pr.position.y), Vector2(pr.position.x, pr.end.y - 2), pr.end - Vector2(2, 2)]: draw_rect(Rect2(cn, Vector2(2, 2)), Color("5a2018"))
	for m in marks: taken.append(Rect2((m[0] as Vector2) - Vector2(5, 6), Vector2(10, 12)))
	if region >= 0:                                                     # a region's map names its zones, in the middle of each, clear of every mark
		for zb in zones():
			var zr: Rect2i = world.chart_rect(zb); var lp := _pt(Vector2(zr.position.x + zr.size.x * 0.5, zr.position.y + zr.size.y * 0.5))
			_label(lp, "Unexplored" if hid.has(zb) else String(DB.BIOME[zb].name), 16, true, true, true)
	for m in marks:                                                     # the names of landmarks, where there is room for them
		if String(m[1]) in ["landmark", "isle", "outpost"] and region < 0: _label((m[0] as Vector2) + Vector2(0, -9), String(m[2]), 13)
		elif String(m[1]) == "gate" and isle == "city": _label((m[0] as Vector2) + Vector2(0, -10), "North Gate", 13)
	drawn = []
	for m in marks:
		var q: Vector2 = m[0]; drawn.append([String(m[1]), q])
		match String(m[1]):
			"gate", "isle": _castle(q)
			"blimp": _blimp(q)
			"blimp_far": _blimp(q, false)
			"boss": _boss_mark(q, Plans.beaten(String(m[2])), boss_sel == String(m[2]), String(m[2]).ends_with("_3"))
			"landmark": _pillar(q)
			"outpost": _camp(q)
			"place": _ring(q, false)
			"cave": _spr("cave", q)
	if isle == "city" and region < 0:
		var spots := [[_pt(world.shop_door() / DB.TILE), Color("40b0a0"), String(G.state.town_name)]]
		for th in world.town.things:
			if th.has("town_shop"): spots.append([_pt(th.pos / DB.TILE), Color("6a8ad0"), String(DB.SHOPS[String(th.town_shop)].name)])
			if th.has("lot") and G.lot_owned(String(th.lot)): spots.append([_pt(th.pos / DB.TILE), Color("e8b840"), String(G.lot_def(String(th.lot)).name)])
		if world.town.grand != null: spots.append([_pt(world.town.grand.position / DB.TILE - Vector2(0, 3)), Color("e8c860"), "Grand Card Hall"])      # 1.14.0
		var on_map := {}
		for sp in spots: on_map[Vector2i(sp[0])] = sp                  # (a stall and its door can be the same spot)
		for k in on_map: taken.append(Rect2((on_map[k][0] as Vector2) - Vector2(6, 7), Vector2(12, 12)))
		var rows := on_map.values(); rows.sort_custom(func(a, b): return a[0].x < b[0].x)
		for sp in rows:                                                # 1.9.0: every shop has its name beside it
			var done := false
			for sz in [13, 12, 11]:
				for off in [Vector2(0, 14), Vector2(0, -9), Vector2(18, 14), Vector2(-18, 14), Vector2(18, -9), Vector2(-18, -9), Vector2(0, 23), Vector2(0, -19)]: if _label((sp[0] as Vector2) + off, String(sp[2]), sz, false, false, false, true): done = true; break
				if done: break
			if not done: _label((sp[0] as Vector2) + Vector2(0, 14), String(sp[2]), 11, false, true)
		for k in on_map: _house(on_map[k][0], on_map[k][1])
	var rg: Dictionary = world.route_goal(isle) if region < 0 else {}
	if not rg.is_empty(): _flag(_pt(Vector2(rg.t)).round())
	if hover_place != "" and region < 0: _label(hover_at + Vector2(0, -9), hover_place, 14, true, true)
	if f0.has_point(pp): _you(pp)
	_compass(f0.end - Vector2(17, 19))
