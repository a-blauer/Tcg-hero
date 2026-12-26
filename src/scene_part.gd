class_name ScenePart
## 1.18.0: what of a piece in one of the small places (Scenes) moves by itself: a flag, a tail, the sand in an hourglass, somebody on a swing.
## The pictures lie on assets/world/wilds.png. art_src/art280_wilds_b.py puts them there (@part) and says so in the piece's entry in data/props.json, "wild", "moves", a list of
##   [x, y of it in the piece's own picture, x, y of its first picture on the sheet, the width and height of one, how many, how many of them side by side, seconds each or [[which, seconds], ...]]
static func put(s: Sprite2D, parts: Array) -> void:
	for q in parts:
		var g := Sprite2D.new(); var n := int(q[6]); g.texture = DB.t("world/wilds"); g.hframes = int(q[7]); g.vframes = ceili(float(n) / g.hframes); g.centered = false
		g.region_enabled = true; g.region_rect = Rect2(float(q[2]), float(q[3]), float(q[4]) * g.hframes, float(q[5]) * g.vframes); g.position = s.offset + Vector2(float(q[0]), float(q[1])); s.add_child(g)
		var tm: Array = q[8] if q[8] is Array else range(n).map(func(k): return [k, q[8]]); var k0 := absi(int(s.position.x) * 7 + int(s.position.y) * 3) % tm.size()      # (each begins somewhere else, so no two go together)
		var tw := g.create_tween().set_loops()
		for k in tm.size(): var st: Array = tm[(k0 + k) % tm.size()]; tw.tween_callback(g.set_frame.bind(int(st[0]))); tw.tween_interval(float(st[1]))
