class_name DigTrade
extends GameWindow
## Somebody who trades far down in the ground (DigThings): six things a day that are hard to come by upstairs, for gold. The page is painted (art_src/art542_wagon.py).
var who := ""; var nm := ""; var key := ""
const SAYS := ["Hello! I don't see many people down here. Take a look.", "I carried all of this down here myself. Take your time.", "Good to see somebody. Do you need anything?"]
func cover() -> String: return "green"
func _init(h, sheet := "trader", name_ := "", id := "") -> void: hud = h; who = sheet; nm = name_; key = id; frame(nm, 609, 330); rebuild()
static func layer_stuff() -> Array:
	## What the rock of this layer has in it that is worth buying, by its name.
	return (DigThemes.STUFF.get(DigThemes.zone(Dig.lv), [[1], [2]]) as Array).map(func(q): return String(DigGen.ITEM_OF.get(int(q[0]), ""))).filter(func(q): return q != "" and DB.ITEMS.has(q))
static func stock(id: String) -> Array:
	## [what, price in tenths, how many a day]. The same all day for the same trader, and better things farther down.
	var l := Dig.lv; var r := RandomNumberGenerator.new(); r.seed = hash([int(G.state.seed), id, int(G.state.day), l]); var out := [["dig_keg", 60 + 20 * l, 4], ["potion", 60 + 14 * l, 3], ["old_card", 90 + 45 * l, 3]]
	var seeds := ["seed_wood", "seed_madder", "seed_pumpkin", "seed_silkweed", "seed_glowcap", "seed_barley", "seed_saffron", "seed_pear", "seed_chili", "seed_yam", "seed_starfruit", "seed_frostberry"].slice(0, 2 + mini(10, l)); var sd := String(seeds[r.randi() % seeds.size()]); out.append([sd, int(DeskSeeds.PRICE[sd]), 2])
	var mats := layer_stuff()
	if not mats.is_empty(): out.append([String(mats[r.randi() % mats.size()]), 30 + 12 * l, 8])
	var q := clampi(1 + l / 4, 1, 3); out.append(["pack_%d" % q, int(Foil.price(q) * 0.9), 1]); return out
static func sold(id: String, what: String) -> int: var q: Dictionary = G.state.get("dig_trade", {}); return int((q.get("n", {}) as Dictionary).get(id + what, 0)) if int(q.get("day", -1)) == int(G.state.day) else 0
static func why(id: String, q: Array) -> String:
	if sold(id, String(q[0])) >= int(q[2]): return "Sold out until tomorrow."
	if G.funds() < Coin.q(int(q[1])): return "You need %s gold." % Coin.s(int(q[1]))
	return "Your bag is full." if not String(q[0]).begins_with("pack_") and G.bag_room(String(q[0])) < 1 else ""
func _buy(q: Array) -> void:
	if why(key, q) != "": Sfx.play("error"); return
	G.spend(int(q[1]))
	if String(q[0]).begins_with("pack_"): Foil.add(int(String(q[0]).get_slice("_", 1)))
	else: G.bag_add(String(q[0]), 1)
	if int((G.state.get("dig_trade", {}) as Dictionary).get("day", -1)) != int(G.state.day): G.state["dig_trade"] = {"day": int(G.state.day), "n": {}}
	G.state.dig_trade.n[key + String(q[0])] = sold(key, q[0]) + 1; Sfx.play("coin", 0.8); G.changed.emit(); rebuild()
func refresh() -> void:
	var st := Desk.page(self, "shop_wagon"); DeskTown._keeper(st, {"actor": who, "hue": -1.0, "keeper": nm, "hello": SAYS[absi(hash(key)) % SAYS.size()]})
	var s := Desk.sheet(st, "note", Vector2(8, 212), Vector2(178, 82)); Desk.words(s, "You have %s gold" % Coin.s(int(G.funds())), Vector2(12, 7), 154, "Strong", 15); Desk.text(s, "The wagon has other things every morning.", Vector2(12, 26), 154, "Soft", 13, 2)
	Desk.words(st, "For sale today", Vector2(212, 11), 200, "LightStrong", 15); Desk.words(st, "What you buy goes in your bag", Vector2(400, 12), 188, "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT); var all := stock(key)
	for k in all.size():
		var q: Array = all[k]; var id := String(q[0]); var x := 205.0 + (k % 2) * 197.0; var y := 33.0 + (k / 2) * 88.0; var left := int(q[2]) - sold(key, id); var no := why(key, q); var big: Texture2D = DB.icon24(id) if DB.icon24(id) != null else DB.icon(id)
		var pic := UIKit.smooth(big, 2); Desk.pic(st, pic, Vector2(x + 35 - pic.get_width() / 2.0, y + 41 - pic.get_height() / 2.0).round(), Color.WHITE if left > 0 else Color(0.45, 0.4, 0.45, 0.7))
		var hot := Desk.hot(st, Vector2(x + 7, y + 8), Vector2(56, 68), func(_b): pass, func(): pass, "%s\n%s" % [String(DB.ITEMS[id][0]), String(DB.ITEMS[id][1])]); hot.name = "ware_%d" % k
		Desk.words(st, String(DB.ITEMS[id][0]), Vector2(x + 76, y + 11), 106, "Strong", 15); Desk.words(st, "%d left" % left if left > 0 else "Sold out", Vector2(x + 76, y + 27), 106, "Soft" if left > 0 else "Warn", 13)
		var b := Desk.key(st, "%s gold" % Coin.s(int(q[1])), _buy.bind(q), Vector2(x + 75, y + 48), Vector2(107, 22), "GoldButton", no, "Opens at any table or from your bag." if id.begins_with("pack_") else ""); b.name = "buy_%d" % k
