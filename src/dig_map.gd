class_name DigMap
extends RefCounted
## The map of the dig, a pixel to a tile. It shows what you have seen: every tile you have dug or found open, and the rock two tiles deep round it, with what
## lies in that rock. Nothing of it is saved: it is worked out from what has been dug and found.
var d: Dig; var img: Image; var tex: ImageTexture; var dirty := false; var disc: ImageTexture; var disc_ms := 0; static var hole: Image
const LIQUID := {9: "3a8fd0", 10: "ff8428", 11: "5e4a30", 12: "0a0810", 13: "b4e6ff", 14: "4aa0d8"}
const VEIN := {1: "14141a", 2: "e08a50", 3: "d9d6f2", 4: "5fe07e", 5: "62acff", 6: "52cfb0", 7: "ffd35a", 8: "f2c22a", 9: "ffb43c", 10: "8f8898", 11: "f4f0e6", 12: "ffffff", 13: "ff8ad0", 14: "8fe4f2", 15: "dfe4f6", 16: "4af08c", 17: "ffe27a", 18: "6cc4ff", 19: "f0d848", 20: "40304e", 21: "6a90ff", 22: "3a4a98", 23: "ffd23c", 24: "e07aff", 25: "b47aff", 26: "f2dfae"}
var floors: Array = []; var rocks: Array = []
func _colors() -> void:
	var lk := DigThemes.look(d.gen.z); rocks = (lk.rock as Array).map(func(c): return Color(String(c)).lightened(0.06)); rocks[5] = Color("1a1722"); floors = []
	for f in 32:
		if f < 6: floors.append(Color(String(lk.floors[f])).lightened(0.16))
		elif f <= DigGen.F_BED: floors.append(DigThemes.laid_col(f - 6).lightened(0.10))
		elif LIQUID.has(f): floors.append(Color(String(LIQUID[f])))
		elif f == DigGen.F_OWN: floors.append(Color(String(lk.floors[6])).lightened(0.12))
		else: floors.append(DigThemes.laid_col(f - 13).lightened(0.10))
func _init(dig: Dig) -> void:
	d = dig; _colors(); img = Image.create(Dig.W, Dig.H, false, Image.FORMAT_RGBA8)
	for y in range(1, Dig.H - 1):
		for x in range(1, Dig.W - 1): if int(d.gen.mat[y * Dig.W + x]) == DigGen.OPEN and not d.standing(x, y): touch(x, y)
	tex = ImageTexture.create_from_image(img); dirty = false
const RAIL := Color("d8c8a0")
func _railed(x: int, y: int) -> bool: return (Dig.st().get("rails", {}) as Dictionary).has(str(y * Dig.W + x))
func touch(x: int, y: int) -> void:
	## This tile can be seen now, and so can the rock round it.
	var edge := d.standing(x - 1, y) or d.standing(x + 1, y) or d.standing(x, y - 1) or d.standing(x, y + 1)
	if not edge: img.set_pixel(x, y, RAIL if _railed(x, y) else floors[int(d.gen.floor_[y * Dig.W + x])]); dirty = true; return
	for dy in range(-2, 3):
		for dx in range(-2, 3):
			if dx * dx + dy * dy > 5 or not DigGen.inside(x + dx, y + dy): continue
			var i := (y + dy) * Dig.W + x + dx; var c: Color
			if not d.standing(x + dx, y + dy): c = floors[int(d.gen.floor_[i])] if not _railed(x + dx, y + dy) else RAIL
			else:
				var m := int(d.gen.mat[i]); if m == DigGen.OPEN: continue      # 2.1.3: (a cavern nobody has found is not drawn as rock, only as nothing)
				c = Color(String(VEIN[int(d.gen.stuff[i])])) if int(d.gen.stuff[i]) > 0 and int(d.gen.mat[i]) != DigGen.OPEN else rocks[m]
			img.set_pixel(x + dx, y + dy, c)
	dirty = true
func fresh() -> ImageTexture:
	if dirty: dirty = false; tex.update(img)
	return tex
func seen(t: Vector2i) -> bool: return DigGen.inside(t.x, t.y) and img.get_pixel(t.x, t.y).a > 0.0

func marks() -> Array:
	## What stands out on it: [tile, its mark on the map page, its mark on the small map, what it is, whether it needs you].
	var out := [[Vector2(DigGen.MID) + Vector2(0.5, -4.0), "house_home", "m_exit", "The stairs up to your shop, and the lift" if Dig.lv == 0 else "The lift"]]; var bk := BossBook.ALL
	for c in d.gen.caves:
		if not c.known: continue
		match String(c.kind):
			"camp": var won: bool = G.state.poi.has(Dig.pid("camp", str(int(c.id)))); out.append([c.at, "camp", "", ("Enemy camp" if not c.has("site") else String(d.sites[int(c.site)].name)) + (" (cleared)" if won else "")])
			"king", "chief", "lair":
				var id := d.life.boss_of(c); if bk.has(id): out.append([c.at, "boss_done" if Plans.beaten(id) else "boss", "m_goal" if not Plans.beaten(id) else "", String(bk[id].name)])
			"hall": if not G.state.poi.has(Dig.gate_key()): out.append([Vector2(d.gen.caves[1].gate), "mouth", "m_goal", "A locked gate"])
			"garden", "pond", "spring": out.append([c.at, "ink0", "", {"garden": "Garden", "pond": "Pond", "spring": "Healing spring"}[c.kind]])
			"spores": out.append([c.at, "ink0", "", "Spore garden"])
			"shrine": out.append([c.at, "pillar", "", "Old statue"])
			"mine", "wagon", "cavern", "vault", "cursed", "drill", "trader", "hermit", "miner": out.append([c.at, "cave", "", {"mine": "Old mine", "wagon": "A card seller's wagon", "cavern": "Great cavern", "vault": "Strongroom", "cursed": "An old grave", "drill": "Deep lode", "trader": "Trader", "hermit": "Card player", "miner": "Somebody who needs help" if not DigRescue.over(DigRescue.name_of(c)) else "Somebody's diggings"}[c.kind]])
			"scene": if c.has("scene"): out.append([c.at, "cave", "", d.life.own.scene_name(String(c.scene))])
	for s in d.sites:                                                # 2.4.0: the places where people live who attack you: found, or only heard
		if int(s.camp) > 0: continue
		if DigSites.known(d, s): out.append([DigSites.mark_at(s), {"town": "town", "hold": "fort", "works": "works"}.get(String(s.kind), "camp"), "m_town" if not DigSites.won(int(s.k)) else "", String(s.name) + (" (cleared)" if DigSites.won(int(s.k)) else "")])
		elif (Dig.st().get("heard", []) as Array).any(func(q): return int(q) == int(s.k)): out.append([DigSites.mark_at(s), "ring_on", "m_town", "Somebody lives here"])
	for q in d.life.own.list: if String(q.kind) == "lostpack" and not Dig.st().took.has("h2:" + String(q.of)): out.append([Vector2(q.tile) + Vector2(0.5, 0.5), "ring_on", "m_goal", "%s's pack" % DigRescue.short(String(q.of))])
	for id in Dig.st().get("hints", []):
		if int(id) <= d.gen.caves.size() and not d.gen.caves[int(id) - 1].known and String(d.gen.caves[int(id) - 1].kind) != "gone": out.append([d.gen.caves[int(id) - 1].at, "ring_on", "m_chest", "The miner saw a chest here"])
	for p in d.zone.pois:
		if String(p.kind) == "chest" and not G.state.poi.has("c%s" % str(p.id)): out.append([Vector2(int(p.tx) - Dig.X0, int(p.ty) - Dig.Y0) + Vector2(0.5, 0.5), "ring_on", "m_chest", "Chest" + (" (locked)" if p.has("lock") and not G.state.poi.has(String(p.lock)) else "")])
	for m in Dig.st().get("mach", []):                               # 2.1.3: your machines, and which of them have stopped ("if it stopped there should be a symbol next to it like it needs attention")
		var k := String(m.k); if not DigMachines.WAITS.has(k): continue
		var no := String(DigMachines.WAITS[k].get(String(m.get("stop", "")), "")) if k != "helper" else ""; out.append([Vector2(float(m.x) + 0.5, float(m.y) + 0.5), k, "m_" + k if k != "helper" else "", String(DigBuild.kind_of(k).name) + (": " + no if no != "" else ""), no != ""])
	for q in Dig.st().get("found", []): out.append([Vector2(float(q[0]) + 0.5, float(q[1]) + 0.5), "hole" if String(q[2]) == "cave" else "hard", "", "A cavern your digging machine found" if String(q[2]) == "cave" else "Rock your digging machine can't cut"])      # 2.3.0
	if Dig.st().has("flag"): var fl: Array = Dig.st().flag; out.append([Vector2(float(fl[0]), float(fl[1])), "flag", "m_goal", "Your flag"])
	return out

func mini(hud) -> void:
	## The round map in the corner, a pixel to the tile, with you in the middle.
	var pt := Dig.t_of(d.w.player.position); var c: Control = hud.mini
	if hole == null:
		hole = Image.create(60, 60, false, Image.FORMAT_RGBA8)
		for y in 60:
			for x in 60: if Vector2(x - 29.5, y - 29.5).length() <= 30.0: hole.set_pixel(x, y, Color.WHITE)
	if disc == null or Time.get_ticks_msec() - disc_ms > 120:
		disc_ms = Time.get_ticks_msec(); var all := Image.create(60, 60, false, Image.FORMAT_RGBA8); all.fill(Color("141019")); all.blend_rect(img, Rect2i(pt.x - 30, pt.y - 30, 60, 60), Vector2i.ZERO); var out := Image.create(60, 60, false, Image.FORMAT_RGBA8); out.blit_rect_mask(all, hole, Rect2i(0, 0, 60, 60), Vector2i.ZERO)
		if disc == null: disc = ImageTexture.create_from_image(out)
		else: disc.update(out)
	c.draw_texture(disc, Vector2(1, 1)); var pp: Vector2 = d.w.player.position / 16.0 - Vector2(Dig.X0, Dig.Y0)
	for q in d.w.creatures:
		if not is_instance_valid(q) or q.state == Creature.S_DEAD: continue
		var cq: Vector2 = Vector2(31, 31) + q.position / 16.0 - Vector2(Dig.X0, Dig.Y0) - pp; var ct := Dig.t_of(q.position)
		if cq.distance_to(Vector2(31, 31)) < 26.0 and not d.standing(ct.x, ct.y): hud._mspr("m_foe" if (q.is_foe or q.aggro) else "m_life", cq)
	for m in marks():
		if String(m[2]) == "": continue
		var o: Vector2 = (m[0] as Vector2) - pp; var far := o.length() >= 25.0
		var calls: bool = m.size() > 4 and m[4]
		if far and (String(m[2]) == "m_chest" or (String(m[2]) == "m_town" and o.length() > 48.0) or (m.size() > 4 and not calls)): continue
		var mp := Vector2(31, 31) + o.limit_length(23.0); hud._mspr(String(m[2]), mp)
		if calls and Time.get_ticks_msec() % 1100 < 800: hud._mspr("m_alert", mp + Vector2(6, -4))
	hud._mini_you()

class View extends Control:
	## The map page: drag it to move about, turn the wheel to come closer.
	## A click sets a flag, which the small map points to; a click on it takes it down. A click on a boss's mark says who it is.
	signal picked(boss: String)
	var m: DigMap; var zoom := 2.0; var mid := Vector2.ZERO; var drag := false; var over := ""; var over_at := Vector2.ZERO; var t := 0.0; var moved := 0.0; var over_boss := ""
	func setup(map: DigMap, sz: Vector2) -> View:
		m = map; size = sz; custom_minimum_size = sz; clip_contents = true; mouse_filter = Control.MOUSE_FILTER_STOP; mid = here(); return self
	func here() -> Vector2: return m.d.w.player.position / 16.0 - Vector2(Dig.X0, Dig.Y0) if m.d.on() else Vector2(DigGen.MID)
	func at(p: Vector2) -> Vector2: return ((p - mid) * zoom + size / 2.0).round()
	func _process(dt: float) -> void: t += dt; queue_redraw()
	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			drag = e.pressed; accept_event()
			if e.pressed: moved = 0.0
			elif moved < 4.0: _click(e.position)
		elif e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var was: Vector2 = (e.position - size / 2.0) / zoom + mid; zoom = clampf(zoom + (1.0 if e.button_index == MOUSE_BUTTON_WHEEL_UP else -1.0), 1.0, 4.0); mid = was - (e.position - size / 2.0) / zoom; Sfx.play("ui_click", 0.3); accept_event()
		elif e is InputEventMouseMotion:
			if drag: mid -= e.relative / zoom; moved += e.relative.length()
			over = ""; over_boss = ""
			for q in m.marks():
				if at(q[0]).distance_to(e.position) >= 8.0: continue
				over = String(q[3]); over_at = at(q[0]); over_boss = _boss_at(q)
		mid = mid.clamp(Vector2(40, 40), Vector2(Dig.W - 40, Dig.H - 40))
	func _boss_at(q: Array) -> String:
		if not String(q[1]).begins_with("boss"): return ""
		for id in BossBook.of_zone(m.d.gen.z): if String(BossBook.ALL[id].name) == String(q[3]): return String(id)
		return ""
	func _click(p: Vector2) -> void:
		for q in m.marks():
			if at(q[0]).distance_to(p) >= 8.0: continue
			var id := _boss_at(q)
			if id != "": Sfx.play("ui_click", 0.6); picked.emit(id); return
			if String(q[1]) == "flag": Dig.st().erase("flag"); Sfx.play("ui_close", 0.6); return
		var to := (p - size / 2.0) / zoom + mid; Dig.st()["flag"] = [snappedf(to.x, 0.1), snappedf(to.y, 0.1)]; Sfx.play("place", 0.6)
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("141019")); var o := at(Vector2.ZERO); draw_texture_rect(m.fresh(), Rect2(o, Vector2(Dig.W, Dig.H) * zoom), false)
		for q in m.marks():
			var s := UIKit.sprite("map_marks", String(q[1])); if s != null: draw_texture(s, (at(q[0]) - (s.get_size() / 2.0 if String(q[1]) != "flag" else Vector2(2, s.get_height() - 1))).round())
			if q.size() > 4 and q[4]: var al := UIKit.sprite("map_marks", "alert"); if al != null and s != null: draw_texture(al, (at(q[0]) + Vector2(s.get_width() / 2.0 - 1.0, -s.get_height() / 2.0 - 4.0 - absf(sin(t * 3.0)) * 2.0)).round())
		if m.d.on():
			var y := UIKit.sprite("map_marks", "you_%d" % UIKit.dir8(m.d.w.player.aim if m.d.w.player.aim.length() > 0.1 else Vector2.UP)); if y != null: draw_texture(y, (at(here()) - y.get_size() / 2.0).round())
		draw_rect(Rect2(Vector2.ZERO, size), UIKit.NIGHT, false, 1.0); draw_rect(Rect2(Vector2.ONE, size - Vector2(2, 2)), UIKit.BRASS_LO, false, 1.0)
		var tip := "Drag to move, wheel to zoom, click to set a flag"; var f0: Font = DB.fonts["Jersey10-Regular"]; draw_string_outline(f0, Vector2(8, size.y - 8), tip, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, 4, Color("141019")); draw_string(f0, Vector2(8, size.y - 8), tip, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("cbb98e"))
		if over != "":
			var f: Font = DB.fonts["Jersey10-Regular"]; var w := f.get_string_size(over, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 10.0; var r := Rect2(Vector2(clampf(over_at.x - w / 2.0, 3.0, size.x - w - 3.0), clampf(over_at.y - 26.0, 3.0, size.y - 20.0)).round(), Vector2(roundf(w), 17)); draw_rect(r, UIKit.NIGHT); draw_rect(r.grow(-1), Color("3a2a22")); draw_string(f, r.position + Vector2(5, 13), over, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("fff0d0"))
