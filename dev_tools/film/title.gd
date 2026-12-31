func run(k) -> void:
	setup(k); main.cursor.visible = false; main.cursor.self_modulate.a = 0.0; Input.mouse_mode = Input.MOUSE_MODE_HIDDEN; main.show_title(); await wait(0.6); var T = main.title; T.menu_plate.visible = false; T.board.visible = false; T.fan.visible = false
	for c in T.get_children():
		if c is Label: c.visible = false
		if c is TextureRect and c.texture == DB.t("ui/logo"): c.visible = false
	print("HARV view ", T.view.get_property_list().filter(func(q): return q.usage & PROPERTY_USAGE_SCRIPT_VARIABLE).map(func(q): return "%s=%s" % [q.name, str(T.view.get(q.name)).left(24)])); await wait(0.4); mark("title", true); await wait(1.0); T.view.wait = 0.0; T.view.pace = 16.0; await wait(8.0); mark("title", false)
	print("HARV done"); pk.get_tree().quit()
