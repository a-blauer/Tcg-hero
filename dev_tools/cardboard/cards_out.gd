extends RefCounted
## every card as a picture (twice its size) and as numbers, for the balance page
func run(pk) -> void:
	var out := []; var vp := SubViewport.new(); vp.size = Vector2i(272, 452); vp.transparent_bg = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST; pk.add_child(vp)
	var keys := []
	for sp in Ring.rows(): if DB.species.has(sp): keys.append("%s:0" % sp)
	for id in Ring.SPELLS: keys.append("s:" + String(id))
	print("HARV cards ", keys.size()); var n := 0; var beat := {}
	for q in RingBudget.beaten(): beat.get_or_add(q[0], []).append(String(Ring.SPELLS[q[1]].name))      # which cards do all it does, and more, for no more spirit
	for k in keys:
		var c: Dictionary = G.key_card(String(k)); var cv := CardView.new(); cv.hints = false; cv.scale = Vector2(2, 2); vp.add_child(cv); cv.show_card(c); cv.set_process(false); cv.shine = 1.2
		await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw
		var id: String = ("s_" + String(c.spell)) if c.has("spell") else String(c.sp)
		vp.get_texture().get_image().save_png("/tmp/cards/png/%s.png" % id); cv.queue_free()
		var d := {"id": id, "name": Ring.name_of(c)}
		if c.has("spell"):
			var s: Dictionary = Ring.SPELLS[c.spell]; d.merge({"kind": String(s.kind), "cost": int(s.cost), "text": String(s.text), "rarity": G.spell_rarity(String(c.spell)), "all": s, "beat": beat.get(c.spell, [])})
		else:
			var r: Dictionary = Ring.rows()[c.sp]; var sp2: Dictionary = DB.species[c.sp]; d.merge({"kind": "creature", "cost": r.cost, "atk": r.atk, "hp": r.hp, "spd": r.spd, "kw": r.kw, "text": String(r.text), "tip": String(r.tip), "deck": String(r.get("deck", "")), "zone": String(sp2.biome), "zone_name": String(sp2.biome), "boss": bool(sp2.get("boss", false)), "tier": int(sp2.tier), "fx": String(r.fx), "n": int(r.n)})
		out.append(d); n += 1
		if n % 50 == 0: print("HARV ", n)
	var kw := {}; for k in Ring.KW: kw[k] = Ring.KW[k]
	var f := FileAccess.open("/tmp/cards/cards.json", FileAccess.WRITE); f.store_string(JSON.stringify({"cards": out, "kw": kw, "order": Ring.KW_ORDER, "zones": DB.ZONE_ORDER})); f.close()
	print("HARV done"); pk.get_tree().quit()
