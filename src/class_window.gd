class_name ClassWindow
extends GameWindow
## 1.1.0: choosing a class. Asked once: when a new hero first stands in the shop, or the first time an older save is opened. Each class has a
## weapon it starts with, a stat that grows by itself each level, and a small gift of its own. It cannot be closed without choosing.
var pick := "knight"

func cover() -> String: return "red"
func _init(h) -> void:
	hud = h; frame("Choose your class", 604, 340); sub_label.text = "this choice is permanent"; fixed = true
	var xb = find_child("Close*", true, false)
	if xb != null: xb.visible = false
	_fill()

func _fill() -> void:
	for c in body.get_children(): c.queue_free()
	var fresh: bool = int(G.state.player.level) <= 1 and int(G.state.stats.get("kills", 0)) == 0
	var row := UIKit.hbox(6); row.alignment = BoxContainer.ALIGNMENT_CENTER; row.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.add_child(row)
	for id in DB.CLASS_ORDER:
		var c: Dictionary = DB.CLASSES[id]
		var b := Button.new(); b.theme_type_variation = "Slot"; b.toggle_mode = true; b.set_pressed_no_signal(id == pick); b.focus_mode = Control.FOCUS_NONE; b.custom_minimum_size = Vector2(112, 250); b.name = "Class_" + String(id)
		b.pressed.connect(func(): pick = String(id); Sfx.play("ui_click", 0.7); _fill()); UIKit.juice(b); row.add_child(b)
		var v := UIKit.vbox(2); v.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.position = Vector2(6, 6); v.size = Vector2(100, 238); b.add_child(v)
		var top := UIKit.hbox(4); top.alignment = BoxContainer.ALIGNMENT_CENTER; top.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_child(top)
		top.add_child(UIKit.big_icon("w_%s_1" % String(c.weapon), 24))
		var nm := UIKit.label(String(c.name), "Title"); nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; nm.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_child(nm)
		var ds := UIKit.label(String(c.desc), "Soft", true); ds.mouse_filter = Control.MOUSE_FILTER_IGNORE; ds.custom_minimum_size = Vector2(100, 44); v.add_child(ds)
		for s in DB.STATS:
			var n := int(c.base.get(s, 0)); var sr := UIKit.hbox(3); sr.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_child(sr)
			var sl := UIKit.label(String(DB.STAT_NAME[s]), "Brass" if String(c.grow) == s else "Soft"); sl.custom_minimum_size.x = 46; sl.mouse_filter = Control.MOUSE_FILTER_IGNORE; sr.add_child(sl)
			for k in 4:
				var pip := ColorRect.new(); pip.custom_minimum_size = Vector2(8, 6); pip.size_flags_vertical = Control.SIZE_SHRINK_CENTER; pip.color = Color("c08f1d") if k < n else Color(0.1, 0.07, 0.12, 0.25); pip.mouse_filter = Control.MOUSE_FILTER_IGNORE; sr.add_child(pip)
		var sc := UIKit.label("%s · %s armor" % [String(DB.SCHOOLS[c.school][0]), "heavy" if c.heavy else "light"], "Brass"); sc.mouse_filter = Control.MOUSE_FILTER_IGNORE; sc.custom_minimum_size.x = 100; v.add_child(sc)
		var wl: Array = (c.weapons as Array).map(func(wn): return String({"sword": "Sword", "greatsword": "Greatsword", "dagger": "Daggers", "crossbow": "Crossbow", "bow": "Bow", "axes": "Axes", "cannon": "Cannon", "staff": "Staff", "wand": "Wand"}[wn])); var ws := UIKit.label(", ".join(wl), "Soft", true); ws.custom_minimum_size.x = 100; ws.add_theme_constant_override("line_spacing", -3); ws.mouse_filter = Control.MOUSE_FILTER_IGNORE; ws.custom_minimum_size.x = 100; v.add_child(ws)
		var pk := UIKit.label(String(c.perk_text), "Green", true); pk.mouse_filter = Control.MOUSE_FILTER_IGNORE; pk.custom_minimum_size.x = 100; v.add_child(pk)
	var c2: Dictionary = DB.CLASSES[pick]; var f := UIKit.hbox(8); body.add_child(f)
	var say := UIKit.label(("Starts with the %s. " % String(DB.WEAPONS[c2.weapon].name).to_lower() if fresh else "You keep your weapons. ") + "The gold stat grows by one each level. You also get %d points to spend." % int(DB.STAT_POINTS), "Soft"); say.size_flags_horizontal = Control.SIZE_EXPAND_FILL; say.clip_text = true; f.add_child(say)
	var go := UIKit.button("Be a %s" % String(c2.name), choose, "GoldButton"); go.name = "Choose"; f.add_child(go)

func choose() -> void:
	G.pick_class(pick)
	if hud != null and hud.world != null and hud.world.player != null: hud.world.player.refresh_weapon()
	Sfx.play("level_up", 0.7); G.toast.emit("You are a %s." % String(DB.CLASSES[pick].name), "shield")
	if G.stat_points() > 0: G.toast.emit("%d stat points to spend, on the Hero page." % G.stat_points(), "star")
	hud.close_window()
