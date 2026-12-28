extends RefCounted
## 1.25.1: opens saves that older versions made and looks at the picture: every fixture is taken out of the room and put back, and its place must look different. A save
## from before 0.42.0 opened with all its stations out of sight for two weeks, while every count said they were there.
##   PEEK_DIR=/tmp/old xvfb-run ... godot --path . -- --peek --only=ext --file=$PWD/dev_tools/old_saves.gd [--from=/folder/with/saves] [--saves=v0.41.0,v0.92.10] [--shoot]
## Without --from it opens those in tests/old_saves. It prints a line for each (HARV): what it had, what it has, and what is out of place, on something else or cannot
## be seen. --shoot keeps a picture of every room. dev_tools/old_save.sh makes a save with any version.
static func frame(pk) -> Image:
	await pk.get_tree().process_frame; await pk.get_tree().process_frame; await RenderingServer.frame_post_draw
	return pk.get_viewport().get_texture().get_image()
static func unseen(pk, shoot := "") -> Array:
	## What stands in the shop and cannot be seen there.
	var w = pk.main.world; var t = w.town; var left := {}; for b in G.state.buildings: left[int(b.uid)] = b
	for q in [["front", w.shop_rect()], ["back", w.back_rect()], ["up", w.up_rect()]] + ([["loft", w.loft_rect()]] if w.has_loft() else []):
		var r: Rect2i = q[1]
		for fx in ([0.5] if r.size.x <= 34 else [0.25, 0.75]):
			w.player.position = Vector2((r.position.x + r.size.x * fx) * 16.0, (r.position.y + r.size.y / 2.0 + 1.0) * 16.0); w.player.vel = Vector2.ZERO; w._limits(); w.cam.reset_smoothing(); await pk.wait(0.7)
			w.hud.visible = false; pk.get_tree().paused = true; var a: Image = await frame(pk); if shoot != "": a.save_png(pk.PEEK + "/%s_%s_%d.png" % [shoot, q[0], int(fx * 100)])
			var shown := {}
			for uid in t.nodes: if is_instance_valid(t.nodes[uid]) and t.nodes[uid].visible: shown[uid] = t.nodes[uid]; t.nodes[uid].visible = false
			var bare: Image = await frame(pk); for uid in shown: shown[uid].visible = true
			var xf: Transform2D = w.get_viewport().get_canvas_transform(); var k: float = float(a.get_width()) / w.get_viewport().get_visible_rect().size.x
			for uid in shown:
				if not left.has(uid): continue
				var nr: Rect2 = shown[uid].get_global_transform() * shown[uid].get_rect(); var s := Rect2i(Rect2(xf * nr.position * k, nr.size * xf.get_scale() * k)).intersection(Rect2i(Vector2i.ZERO, a.get_size())); var diff := 0; var tot := 0
				for y in range(s.position.y, s.end.y, 2):
					for x in range(s.position.x, s.end.x, 2):
						var c1 := a.get_pixel(x, y); var c2 := bare.get_pixel(x, y); tot += 1
						if absf(c1.r - c2.r) + absf(c1.g - c2.g) + absf(c1.b - c2.b) > 0.06: diff += 1
				if tot > 8 and diff > tot * 0.08: left.erase(uid)
			pk.get_tree().paused = false; w.hud.visible = true
	return left.values().map(func(b): return "%s at %d,%d" % [b.type, int(b.tx), int(b.ty)])
func run(pk):
	var dir := ProjectSettings.globalize_path("res://tests/old_saves"); var only := ""; var shoot := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--from="): dir = a.substr(7)
		if a.begins_with("--saves="): only = a.substr(8)
		if a == "--shoot": shoot = true
	for f in DirAccess.get_files_at(dir):
		var tag: String = f.get_basename()
		if not f.ends_with(".json") or (only != "" and not tag in only.split(",")): continue
		pk.main.show_title(); await pk.wait(0.4); DirAccess.copy_absolute(dir.path_join(f), ProjectSettings.globalize_path(G.save_path(5))); var raw = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(f)))
		if not G.load_game(5): print("HARV ", tag, " did not open"); continue
		pk.main.start_game(false); await pk.wait(1.5); var w = pk.main.world; var at: String = "the shop" if w.in_shop() else String(w.isle_at(w.player.position))
		if not w.in_shop(): w.enter_shop(); await pk.wait(0.5)
		var out: Array = G.state.buildings.filter(func(b): return not BringIn.stands(w, b)).map(func(b): return b.type); var piled := []; var fl: Array = G.state.buildings.filter(func(b): return Decor.blocks(String(b.type)))
		for i in fl.size(): for j in i: if w.town.rect_of(fl[i]).intersects(w.town.rect_of(fl[j])): piled.append("%s on %s" % [fl[i].type, fl[j].type])
		print("HARV %-9s save %d: had %d, has %d, starts in %s.  Out of place %s  On something %s  Not seen %s" % [tag, int(raw.version), raw.buildings.size(), G.state.buildings.size(), at, out, piled, await unseen(pk, tag if shoot else "")])
	G.delete_save(5); pk.get_tree().quit()
