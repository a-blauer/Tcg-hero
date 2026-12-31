extends RefCounted
## Saves a plain picture of every creature of every layer into /tmp/cut, for art_src/art560_cut.py (the ground under the shop, cut open).
##   mkdir -p /tmp/cut; godot --headless --path . -- --peek --only=ext --file=<this file>
func save(im: Image, nm: String) -> void: if im != null: im.save_png("/tmp/cut/%s.png" % nm)
func run(pk):
	pk.main.hud.close_window(false); var n := 0
	for l in DigThemes.LAST + 1:
		var T: Dictionary = DigThemes.of(l); var z := DigThemes.zone(l); var ids := {}
		for k in ["foes", "shy", "crawl", "prowl"]: for s in T.get(k, []): ids[String(s)] = 1
		for k in [1, 2, 3]: if l < DigThemes.LAST: ids[String(BossBook.species("%s_%d" % [z, k]))] = 1
		if l == DigThemes.LAST: ids["boss_final"] = 1
		var got := []
		for s in ids:
			if not Clay.has(s): continue
			for v in [0, 3, 1]:
				for a in [["idle", 0], ["idle", 3], ["walk", 2], ["eat", 2]]:
					var t = Clay.pic(s, 0, String(a[0]), v, int(a[1])); if t != null: save(t.get_image(), "c_%s_%d_%s%d" % [s, v, a[0], a[1]]); n += 1
			got.append(s)
		print("HARV ", z, " ", got)
	print("HARV ", n, " pictures"); print("HARV done"); pk.get_tree().quit()
