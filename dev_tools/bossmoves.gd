extends RefCounted
## 1.22.0: every move of a boss on one sheet: a row a move, a column every BM_EVERY seconds of the fight's own clock.
##   python3 dev_tools/boss_moves.py                       (works out from the fights which moves each boss chooses between: /tmp/bmoves.json)
##   BM=meadow_1,forest_2 PEEK_DIR=/tmp/bm xvfb-run -a -s "-screen 0 1280x720x24" godot --path . -- --peek --only=ext --file=$PWD/dev_tools/bossmoves.gd
## env: BM (the bosses)   BM_FROM=0.15   BM_EVERY=0.26   BM_COLS=7
func run(pk):
	var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("/tmp/bmoves.json")); var w = pk.main.world; var p = w.player; var hud = pk.main.hud; var D := OS.get_environment("PEEK_DIR")
	var every := float(OS.get_environment("BM_EVERY")) if OS.get_environment("BM_EVERY") != "" else 0.26; var from := float(OS.get_environment("BM_FROM")) if OS.get_environment("BM_FROM") != "" else 0.15; var cols := int(OS.get_environment("BM_COLS")) if OS.get_environment("BM_COLS") != "" else 7
	w.spawn_t = 99999.0; w.cam.position_smoothing_enabled = false; hud.visible = false
	for id in OS.get_environment("BM").split(","):
		var pg := BossBook.page(id); var z := String(pg.zone); G.state.poi.clear(); w.leave(); w.arrive(z); w.spawn_t = 99999.0; w.weather = "clear"; w.weather_t = 99999.0; G.state.time = DB.DAY_LEN * 0.45
		var spot: Vector2 = (Vector2(w.centers[z]) + Vector2(0.5, 6.0)) * 16.0
		for q in w.pois: if String(q.get("biome", "")) == z and ((int(pg.rank) == 3 and String(q.kind) == "arena") or (int(pg.rank) == 2 and String(q.kind) == "rare" and String(q.get("lair", "")) == String(pg.at))): spot = Vector2(int(q.tx) * 16 + 8, int(q.ty) * 16 + 8)
		G.recalc(); p.hp = G.max_hp(); var stand: Vector2 = w._free_near(spot + Vector2(74, 26)); p.position = stand; w._limits(); w._update_chunks(true); w.cam.reset_smoothing(); await pk.wait(0.5)
		for cc in w.creatures: if is_instance_valid(cc): cc.queue_free()
		w.creatures.clear(); w.boss = null
		var bo = w.spawn_boss(String(DB.ISLE_BOSS[z]) if int(pg.rank) == 3 else String(pg.get("sp", G.zone_foe(z, "f2"))), G.level_of(z) + 1, spot, BossBook.tag_of(id)); p.iframes = 99999.0; bo.aggro = true
		var g0 := 0
		while not (bo.fight != null and bo.fight.on and bo.fight.intro <= 0.0) and g0 < 1500: await pk.get_tree().physics_frame; g0 += 1; p.iframes = 99999.0; bo.aggro = true
		var fi = bo.fight; if fi == null: print("HARV no fight for ", id); continue
		var moves: Array = book[id]
		var cw := 330; var ch := 216; var sheet := Image.create(cols * (cw + 2), moves.size() * (ch + 2), false, Image.FORMAT_RGB8); var row := 0; var names := []
		for mv in moves:
			fi.drop_move(); fi.phase = 2; bo.phase = 2; fi.tempo = 1.12; fi.cuts = fi.cuts.slice(0, 0); bo.position = spot; bo.state = bo.S_CHASE; bo.away_t = 0.0; bo._show_self(true); fi.rest_t = 99.0; p.position = stand; w.look_at_boss(bo, 0.0); await pk.wait(0.35)
			var c0: float = fi.clock; if String(mv[1]) == "": fi.call(mv[0])
			else: fi.call(mv[0], int(mv[1]))
			names.append(mv[0]); var k := 0; var next := from; var top := 0.0
			while k < cols and top < 20.0:
				await pk.get_tree().physics_frame; p.iframes = 99999.0; p.dead = false; p.hp = G.max_hp(); top += pk.get_physics_process_delta_time(); if fi.busy == false: fi.rest_t = 99.0
				if fi.clock - c0 < next: continue
				next += every; await RenderingServer.frame_post_draw; var im: Image = pk.get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8); im.resize(640, 360, Image.INTERPOLATE_NEAREST)
				var mid: Vector2 = pk.get_viewport().get_canvas_transform() * ((spot + stand) * 0.5); var x := clampi(int(mid.x) - cw / 2, 0, 640 - cw); var y := clampi(int(mid.y) - ch / 2 - 14, 0, 360 - ch)
				sheet.blit_rect(im, Rect2i(x, y, cw, ch), Vector2i(k * (cw + 2), row * (ch + 2))); k += 1
			row += 1
		sheet.save_png(D + "/bm_%s.png" % id); print("HARV ", id, " rows: ", " ".join(names))
	pk.get_tree().quit()
