class_name SettingsPanel
extends VBoxContainer
## Sound, screen, combat feel and key bindings. Used from the title screen and the pause menu.

const ACTIONS := [["move_up", "Move up"], ["move_down", "Move down"], ["move_left", "Move left"], ["move_right", "Move right"], ["dash", "Dash (hold to run)"], ["interact", "Interact"], ["work", "Work a station"], ["potion", "Use potion"],
	["tools", "Tools or weapon"], ["swap", "Swap weapon"], ["build", "Build"], ["bag", "Bag"], ["cards", "Cards and deck"], ["map", "Map"], ["journal", "Journal"], ["shop", "Shop menu"], ["profs", "Professions"]]
var tab := "Display"
var waiting := ""
var page: VBoxContainer

func _init() -> void:
	add_theme_constant_override("separation", 5); process_mode = Node.PROCESS_MODE_ALWAYS
	var tb := UIKit.hbox(2); add_child(tb)
	for n in ["Display", "Sound & effects", "Combat", "Controls"]:
		var bt := UIKit.button(n, func(): tab = n; waiting = ""; _fill(), "Pill"); bt.toggle_mode = true; bt.set_meta("tab", n); tb.add_child(bt)
	page = UIKit.vbox(4); page.custom_minimum_size = Vector2(336, 176); add_child(page); _fill()

func _group(title: String) -> VBoxContainer:
	## A pale card with a heading: one group of settings that belong together.
	var cd := UIKit.card(3); page.add_child(cd[0]); (cd[1] as VBoxContainer).add_child(UIKit.label(title, "Section")); return cd[1]

func _slider(into: VBoxContainer, label: String, key: String, lo: float, hi: float, step: float, note := "") -> void:
	## One setting on one line: its name, the slider, and the figure it stands at. What it does goes on a small line under the name.
	var h := UIKit.hbox(8); var names := UIKit.vbox(-3); names.custom_minimum_size.x = 140; names.alignment = BoxContainer.ALIGNMENT_CENTER; names.add_child(UIKit.label(label))
	if note != "": var nl := UIKit.label(note, "Caption"); names.add_child(nl)
	h.add_child(names)
	var s := HSlider.new(); s.min_value = lo; s.max_value = hi; s.step = step; s.value = float(G.settings[key]); s.custom_minimum_size = Vector2(120, 12); s.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.size_flags_vertical = Control.SIZE_SHRINK_CENTER; s.focus_mode = Control.FOCUS_NONE
	var val := UIKit.label("", "Strong"); val.custom_minimum_size.x = 40; val.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	var show := func(v): val.text = ("%d ms" % int(round(v * 1000.0))) if key == "parry" else ("%d%%" % int(round(v * 100.0)))
	show.call(s.value)
	s.value_changed.connect(func(v): G.settings[key] = v; G.save_settings(); Sfx.refresh_volume(); show.call(v); if key == "sfx": Sfx.play("ui_click", 0.7))
	h.add_child(s); h.add_child(val); into.add_child(h)

func _names(label: String, note: String) -> VBoxContainer:
	var names := UIKit.vbox(-3); names.custom_minimum_size.x = 158; names.alignment = BoxContainer.ALIGNMENT_CENTER; names.add_child(UIKit.label(label))
	if note != "": names.add_child(UIKit.label(note, "Caption"))
	return names

func _stepper(into: VBoxContainer, label: String, value: String, back: bool, on: bool, step: Callable, note := "") -> void:
	## One choice from a short list: its name, and the value between two arrows.
	var h := UIKit.hbox(4); h.add_child(_names(label, note))
	var prev := UIKit.button("<", func(): step.call(-1); _fill(), "Small"); prev.disabled = not back; prev.custom_minimum_size.x = 16; prev.size_flags_vertical = Control.SIZE_SHRINK_CENTER; prev.tooltip_text = "Previous"
	var val := UIKit.label(value, "Strong"); val.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; val.size_flags_horizontal = Control.SIZE_EXPAND_FILL; val.custom_minimum_size.x = 104; val.set_meta("value", label)
	var next := UIKit.button(">", func(): step.call(1); _fill(), "Small"); next.disabled = not on; next.custom_minimum_size.x = 16; next.size_flags_vertical = Control.SIZE_SHRINK_CENTER; next.tooltip_text = "Next"
	h.add_child(prev); h.add_child(val); h.add_child(next); into.add_child(h)

func _scale(into: VBoxContainer, label: String, key: String, span: Array, note: String) -> void:
	## A size slider. It stops only at sizes the screen can show cleanly, and says so when there is just one.
	var steps := G.scale_steps(span[0], span[1]); var now := G.snap_scale(float(G.settings.get(key, 1.0)), span[0], span[1])
	var h := UIKit.hbox(8); h.add_child(_names(label, note if steps.size() > 1 else "A larger window gives you more sizes"))
	var s := HSlider.new(); s.min_value = steps[0]; s.max_value = steps[-1]; s.step = (steps[1] - steps[0]) if steps.size() > 1 else 1.0; s.value = now; s.editable = steps.size() > 1
	s.custom_minimum_size = Vector2(100, 12); s.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.size_flags_vertical = Control.SIZE_SHRINK_CENTER; s.focus_mode = Control.FOCUS_NONE; s.set_meta("scale", key)
	var val := UIKit.label("%d%%" % int(round(now * 100.0)), "Strong"); val.custom_minimum_size.x = 40; val.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	var held := [false]
	var put := func(v: float): G.settings[key] = v; G.save_settings()
	s.drag_started.connect(func(): held[0] = true)
	s.drag_ended.connect(func(_c): held[0] = false; put.call(s.value))
	# the UI size moves this very panel, so it is applied when the handle is let go, not while it is dragged
	s.value_changed.connect(func(v): val.text = "%d%%" % int(round(v * 100.0)); if key != "ui" or not held[0]: put.call(v))
	h.add_child(s); h.add_child(val); into.add_child(h)

func _fill() -> void:
	UIKit.clear(page)
	for c in get_child(0).get_children(): c.set_pressed_no_signal(c.get_meta("tab") == tab)
	match tab:
		"Display":
			var scr := _group("Screen"); var mode := G.screen_mode()
			_stepper(scr, "Mode", G.SCREEN_MODES[mode], mode > 0, mode < 2, func(d): G.set_screen_mode(mode + d), "F11 switches full screen on and off")
			if mode == 0:
				var sizes := G.window_sizes(); var at := sizes.find(G.window_size())
				_stepper(scr, "Window size", "%d x %d" % [G.window_size().x, G.window_size().y], at > 0, at < sizes.size() - 1, func(d): var nx: Vector2i = sizes[clampi(at + d, 0, sizes.size() - 1)]; G.settings.res = [nx.x, nx.y]; G.save_settings(), "Or drag the edge of the window")
			else:
				_stepper(scr, "Resolution", "%d x %d" % [G.monitor_size().x, G.monitor_size().y], false, false, func(_d): pass, "Full screen uses your monitor's resolution")
			var sharp := bool(G.settings.get("sharp", true))
			_stepper(scr, "Scaling", "Sharp pixels" if sharp else "Fill the screen", not sharp, sharp, func(_d): G.settings.sharp = not sharp; G.save_settings(), "Even pixels, may leave a border" if sharp else "No border, but uneven pixels")
			var fi := clampi(int(G.settings.get("fps", 0)), 0, G.FRAME_RATES.size() - 1)
			_stepper(scr, "Frame rate", G.frame_rate_name(fi), fi > 0, fi < G.FRAME_RATES.size() - 1, func(d): G.settings.fps = fi + d; G.save_settings())
			var lo_l := String(G.settings.get("lighting", "high")) == "low"      # 0.92.0 round 3: Lighting's Low, for a weak graphics card (this machine's own)
			_stepper(scr, "Lighting", "Low" if lo_l else "High", not lo_l, lo_l, func(d): G.settings.lighting = "low" if d < 0 else "high"; G.save_settings(), "Faster on older graphics cards" if lo_l else "All lights, glows and shadows")
			var szc := _group("Size")
			_scale(szc, "Game zoom", "zoom", G.ZOOM_RANGE, "How close the camera is")
			_scale(szc, "UI size", "ui", G.UI_RANGE, "Bars, menus and windows")
			if G.ui_scale() > 1.0:                                       # 1.9.0: what becomes of a window that would not fit at that size
				var fit := bool(G.settings.get("ui_fit", false))
				_stepper(szc, "Big windows", "Fit to screen" if fit else "Scroll with the mouse", not fit, fit, func(_d): G.settings.ui_fit = not fit; G.save_settings(), "As large as will fit" if fit else "Move the mouse to an edge to see the rest")
		"Sound & effects":
			var snd := _group("Sound")
			_slider(snd, "Master volume", "master", 0.0, 1.0, 0.05); _slider(snd, "Music", "music", 0.0, 1.0, 0.05); _slider(snd, "Sound effects", "sfx", 0.0, 1.0, 0.05); _slider(snd, "Background sounds", "amb", 0.0, 1.0, 0.05)      # (wind, birds, rain, drips)
			var dsp := _group("Effects"); var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 18); dsp.add_child(g)
			_slider(dsp, "Screen shake", "shake_k", 0.0, 1.5, 0.1)
			for row in [["Damage numbers", "numbers"], ["Color grading and glow", "grade"]]:
				var c := CheckBox.new(); c.text = row[0]; c.button_pressed = bool(G.settings[row[1]]); c.focus_mode = Control.FOCUS_NONE
				c.toggled.connect(func(on): G.settings[row[1]] = on; G.save_settings(); Sfx.play("ui_click", 0.6)); g.add_child(c)
			var li := Ambient.MODES.find(Ambient.life_mode())      # 0.92.0 (ambient): Scene life: critters, drifting leaves and smoke (Full, Low, Off; this machine's own). Here, not on Display: that page is full
			_stepper(dsp, "Ambient effects", String(Ambient.MODE_NAME[Ambient.MODES[li]]), li < 2, li > 0, func(d): G.settings.life = Ambient.MODES[clampi(li - d, 0, 2)]; G.save_settings(), String(Ambient.MODE_NOTE[Ambient.MODES[li]]))
		"Combat":
			var feel := _group("Movement and timing")
			_slider(feel, "Dash distance", "dash", 0.7, 1.4, 0.05, "How far you move in one dash")
			_slider(feel, "Attack time", "swing", 0.7, 1.3, 0.05, "Lower is faster")
			_slider(feel, "Parry window", "parry", 0.10, 0.35, 0.01, "How late you can block and still parry")
			var dif := _group("Difficulty"); var ch := UIKit.hbox(2); dif.add_child(ch)
			for i in 3:
				var cb := UIKit.button(["Relaxed", "Standard", "Hard"][i], func(): G.settings.challenge = i; G.save_settings(); _fill(), "Pill"); cb.toggle_mode = true; cb.set_pressed_no_signal(int(G.settings.get("challenge", 1)) == i); ch.add_child(cb)
			ch.add_child(UIKit.spacer()); ch.add_child(UIKit.button("Reset to defaults", func(): G.settings.dash = 1.0; G.settings.swing = 1.0; G.settings.parry = 0.20; G.settings.challenge = 1; G.save_settings(); _fill(), "Small"))
			dif.add_child(UIKit.label("Changes enemy health and damage from now on.", "Caption"))
			var au: bool = G.settings.get("auto_tools", false)      # 1.29.3
			_stepper(feel, "Tools", "By themselves" if au else "Press %s" % G.key_name("tools"), au, not au, func(_d): G.settings.auto_tools = not au; G.save_settings(); _fill(), "How your axe and pick come out")
			var rp := _group("Card game"); var ri := clampi(int(G.settings.get("ring_pace", 1)), 0, 2)      # 1.7.0
			_stepper(rp, "Match speed", String(RingWindow.PACES[ri][0]), ri > 0, ri < 2, func(d): G.settings.ring_pace = clampi(ri + d, 0, 2); G.save_settings(), "How long each play is shown")
		"Controls":
			page.add_child(UIKit.label("Click an action, then press the key you want.", "Soft"))
			var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 8); g.add_theme_constant_override("v_separation", 2)
			for a in ACTIONS:
				var al := UIKit.label(a[1]); al.custom_minimum_size.x = 96; al.clip_text = true; al.tooltip_text = String(a[1]); al.mouse_filter = Control.MOUSE_FILTER_STOP; g.add_child(al)
				var b := UIKit.button("Press a key..." if waiting == a[0] else G.key_name(a[0]), func(): waiting = a[0]; _fill(), "Small"); b.custom_minimum_size.x = 58; b.clip_text = true; g.add_child(b)
			var cd := UIKit.card(2); (cd[1] as VBoxContainer).add_child(UIKit.scroll(g, Vector2(322, 104))); page.add_child(cd[0])
			var ml := UIKit.label("Mouse: left attack, right block. Pad: X attack, B block, A dash, Y use.", "Caption", true); page.add_child(ml)

func _input(e: InputEvent) -> void:
	if waiting == "" or not is_visible_in_tree() or not (e is InputEventKey) or not e.pressed: return
	get_viewport().set_input_as_handled()
	if e.physical_keycode != KEY_ESCAPE:
		for a in ACTIONS:
			if a[0] != waiting and G.key_name(a[0]) == OS.get_keycode_string(e.physical_keycode): G.rebind(a[0], KEY_NONE)
		G.rebind(waiting, e.physical_keycode); Sfx.play("ui_click")
	waiting = ""; _fill()
