class_name RigWindow
extends GameWindow
## 2.2.0: the digging machine up close ("lets have the machine have its own upgrades"). On the left it stands in its tunnel with what it has been given on it, and under that is what it holds, its coal
## and how fast it digs. On the right are the four things it can be given: each says what it does now and what the next one would do, in figures, and what that costs. E on this page does what you came
## for: takes everything out, fills it with coal and sends it on.
var mach: DigMachines; var m: Dictionary

func cover() -> String: return "red"
func _init(h, machines: DigMachines, which: Dictionary) -> void:
	hud = h; mach = machines; m = which; frame("Digging Machine", 604, 340); rebuild()
func _gone() -> bool: return mach == null or not is_instance_valid(mach) or not mach.list.has(m)
func cycle(dir: int) -> bool:
	if dir > 0: _serve()
	return false
func _process(dt: float) -> void:
	if _gone(): hud.close_window(); return                             # (a friend has picked it up)
	super._process(dt)

func refresh() -> void:
	if _gone(): return
	var st := Desk.page(self, "rig"); _look(st); _figures(st); var y := 7.0
	for part in DB.RIG_UPS: _part(st, String(part), y); y += 74.0

# ------------------------------------------------------------------ the machine
func _look(st: Control) -> void:
	var dir := int(m.dir); var pic := Desk.paint(st, Vector2(22, 12), Vector2(200, 142), func(ci):
		if _gone(): return
		var on: bool = String(m.stop) == ""; var lk := DigMachines.looks(int(m.dir), int(Time.get_ticks_msec() / 90) % DigThings.RIG_TURNS if on else 0); var c := DigThings.RIG_CELL * 2.0
		if lk[1]: ci.draw_set_transform(Vector2(200, 0), 0.0, Vector2(-1, 1))
		ci.draw_texture_rect(DigThings.rig_tex(m.get("up", {}), int(lk[0])), Rect2(100 - c / 2.0, 117 - DigThings.RIG_FOOT * 2.0 + (1 if int(lk[0]) % 2 == 1 else 0), c, c), false); ci.draw_set_transform(Vector2.ZERO))
	pic.name = "Machine"; pic.clip_contents = true; live.append(func(): if is_instance_valid(pic): pic.queue_redraw())
	var turn := Desk.key(st, "Turn", func(): if not _gone(): mach.turn(m); rebuild(), Vector2(163, 23), Vector2(50, 18), "Small", "", "It faces %s. It digs straight on, the way it faces." % ["right", "down", "left", "up"][posmod(dir, 4)]); turn.name = "Turn"

func _figures(st: Control) -> void:
	var held := mach._held(m); var full := DigMachines.room(m); var b := Desk.put(st, Control.new(), Vector2(10, 164), Vector2(224, 136)); b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var say := Desk.words(b, "", Vector2(10, 4), 204, "LightStrong", 14); var hl := Desk.words(b, "", Vector2(110, 22), 104, "Light", 13, HORIZONTAL_ALIGNMENT_RIGHT); var cl := Desk.words(b, "", Vector2(70, 72), 144, "Light", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	Desk.words(b, "Hopper", Vector2(10, 22), 60, "Dim", 13); Desk.words(b, "Coal", Vector2(10, 72), 60, "Dim", 13); var hb := Desk.bar(b, 0.0, Vector2(10, 38), 204, 6, "bar_xp"); var cb := Desk.bar(b, 0.0, Vector2(10, 88), 204, 6, "bar_hp")
	live.append(func():
		if _gone() or not is_instance_valid(say): return
		var n := mach._held(m); var c := int(m.coal); var words := mach.state_of(m); say.text = words.left(1).to_upper() + words.substr(1); say.theme_type_variation = "LightStrong" if String(m.stop) == "" else "WarnLight" if DB.theme.has_color("font_color", "WarnLight") else "LightStrong"
		hl.text = "%d of %d" % [n, full]; hb.value = clampf(float(n) / full, 0.0, 1.0); cl.text = "%d of %d, for %d tiles" % [c, DigMachines.COAL, c * int(DigMachines.has(m, "boiler"))]; cb.value = float(c) / DigMachines.COAL
		if n != held: dirty = true)
	# what is in it: the same pictures as everywhere, with how many
	var kinds: Array = (m.hold as Dictionary).keys(); kinds.sort_custom(func(p, q): return int(m.hold[p]) > int(m.hold[q])); var x := 10.0
	for k in kinds.slice(0, 6):
		var id := String(k).get_slice(":", 0); Desk.icon(b, id, Vector2(x, 49), "%s: %d" % [String(DB.ITEMS[id][0]) if DB.ITEMS.has(id) else id.capitalize(), int(m.hold[k])]); Desk.words(b, str(int(m.hold[k])), Vector2(x + 16, 51), 20, "Light", 12); x += 34.0
	if kinds.is_empty(): Desk.words(b, "Nothing in it yet", Vector2(10, 51), 200, "Dim", 13)
	var can: bool = held > 0 or (int(m.coal) < DigMachines.COAL and G.have("coal") > 0) or String(m.stop) == "cave"
	var go := Desk.key(b, "Empty and refuel" if held > 0 else ("Send it on" if String(m.stop) == "cave" and int(m.coal) > 0 else "Fill with coal"), _serve, Vector2(10, 104), Vector2(128, 22), "GoldButton", "" if can else ("You have no coal." if int(m.coal) < DigMachines.COAL else "It needs nothing."), "Takes everything out, fills it with coal and sends it on  (%s)" % G.key_name("interact")); go.name = "Serve"
	var up := Desk.key(b, "Pick up", func(): if not _gone(): var mm := m; var mc := mach; hud.close_window(); mc.pick_up(mm), Vector2(146, 104), Vector2(68, 22), "", "", "Into your bag, with its upgrades  (%s)" % G.key_name("work")); up.name = "PickUp"
func _serve() -> void:
	if _gone(): return
	var more: bool = mach.serve(m)
	if more: hud.close_window()

# ------------------------------------------------------------------ what it can be given
func _part(st: Control, part: String, y: float) -> void:
	var rd: Dictionary = DB.RIG[part]; var n := DigMachines.step(m, part); var all: Array = rd.cost; var best: bool = n >= all.size(); var why := mach.part_why(m, part); var s := Desk.sheet(st, "note", Vector2(254, y), Vector2(347, 70)); s.name = "Part_" + part
	Desk.box(s, UIKit.key_box(Color("3a2a22"), UIKit.NIGHT, "normal", 2, 0, 0), Vector2(8, 9), Vector2(50, 50)); var at: int = {"saw": clampi(n, 0, 2), "hopper": 3 + clampi(n, 0, 1), "boiler": 5, "wide": 6}[part]      # (the next one; or the best, once it has it)
	var ic := Desk.pic(s, DB.atlas("dig/rig_parts", Rect2(at * 40, 0, 40, 40)), Vector2(13, 14), Color.WHITE if not (part == "wide" and why.begins_with("Needs")) else Color(1, 1, 1, 0.45)); ic.name = "Pic"
	var nm := Desk.words(s, String(rd.name), Vector2(68, 6), 120, "Strong", 16); var x := 68.0 + Desk.wide(nm.text, "Strong", 16) + 8.0
	if all.size() > 1: Desk.paint(s, Vector2(x, 12), Vector2(all.size() * 10, 8), func(ci): for k in all.size(): ci.draw_rect(Rect2(k * 10, 0, 8, 8), UIKit.NIGHT); ci.draw_rect(Rect2(k * 10 + 1, 1, 6, 6), UIKit.GOLD if k < n else Color("d1c5ad")))
	Desk.words(s, _now(part, n), Vector2(68, 24), 270, "", 14)
	if part == "saw" and G.tool_grade() < DB.TOOLS.size() - 1: Desk.words(s, "A better pickaxe speeds it up, too.", Vector2(128, 7), 210, "Soft", 13, HORIZONTAL_ALIGNMENT_RIGHT)
	if best: Desk.icon(s, "check", Vector2(68, 44)); Desk.words(s, "It has the best one.", Vector2(86, 45), 200, "Green", 13); return
	if part == "wide" and why.begins_with("Needs"): Desk.words(s, why, Vector2(68, 45), 200, "Soft", 13); return
	var cr := UIKit.cost_row(all[n], true); Desk.put(s, cr, Vector2(66, 43)); var b := Desk.key(s, "Upgrade" if part != "wide" else "Fit it", func():
		if mach.give(m, part): Sfx.play("anvil", 0.9); G.toast.emit("Your digging machine has a better %s." % String(rd.name).to_lower() if part != "wide" else "Your digging machine digs three tiles wide now.", "dig_digger")
		else: Sfx.play("error", 0.5)
		rebuild(), Vector2(-9, 42), Vector2(70, 21), "GoldButton", why); b.name = "Buy_" + part
func _now(part: String, n: int) -> String:
	## What it does now, and what the next one would do.
	var v: Array = DB.RIG[part].v; var more: bool = n + 1 < v.size(); var bite := mach.bite(m) * float(DigMachines.has(m, "saw"))
	match part:
		"saw": return "Digs a tile in %s seconds." % _s(bite / float(v[n])) + (" Next: %s." % _s(bite / float(v[n + 1])) if more else "")
		"hopper": return "Holds %d pieces." % int(v[n]) + (" Next: %d." % int(v[n + 1]) if more else "")
		"boiler": return "One coal lasts %d tiles." % int(v[n]) + (" Next: %d." % int(v[n + 1]) if more else "")
	return "Digs a tunnel three tiles wide." if n == 0 else "It digs three tiles wide, and widens narrow tunnels."
static func _s(x: float) -> String: return str(snappedf(x, 0.1)) if x >= 1.0 else str(snappedf(x, 0.01))
