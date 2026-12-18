extends Node
## Pictures of the station workshop: its menu, and a piece of work opened from it and played through by the bot.
func shot(name: String) -> void:
	DirAccess.make_dir_recursive_absolute("/tmp/peek"); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/peek/%s.png" % name)
func _ready() -> void:
	var a: Arcade = get_parent().get_node("Arcade"); await get_tree().create_timer(0.6).timeout; await shot("arcade_menu")
	a.pick = ["card_cutter", 5]; a._menu(); await get_tree().create_timer(0.3).timeout; await shot("arcade_menu2")
	var wide := []
	for bt in a.menu.find_children("*", "Button", true, false):
		var f: Font = bt.get_theme_font("font"); var w: float = f.get_string_size(bt.text, HORIZONTAL_ALIGNMENT_LEFT, -1, bt.get_theme_font_size("font_size")).x
		if w > bt.size.x - 8.0: wide.append("%s (%d in %d)" % [bt.text, int(w), int(bt.size.x)])
	print("ARCADE buttons too narrow for their words: ", wide, " menu bottom ", a.menu.get_child(1).get_global_rect().end.y, " grid right ", a.menu.get_child(0).get_global_rect().end.x)
	var n := 0
	for row in a.ROWS:
		for lv in range(1, a.models(row[0]) + 1):
			a.open_work(row[0], lv); await get_tree().create_timer(0.15).timeout; var g: WorkGame = a.window.game; n += 1
			if row[0] == "card_press" and lv == 5: await shot("arcade_work")
			if g.get_script().get_global_name() in ["WorkSheetStamper", "WorkCutDie", "WorkPressRotary"]:
				g.set_process(false); var q: float = await BenchBot.run(g, true); await get_tree().create_timer(0.4).timeout; print("ARCADE played ", g.get_script().get_global_name(), " q ", q, " grade ", a.window.grade, " made '", a.window.made, "'")
				if row[0] == "card_cutter": await shot("arcade_result")
			a.close_window(false); await get_tree().create_timer(0.05).timeout
	print("ARCADE opened ", n, " machines, best ", a.best); get_tree().quit()
