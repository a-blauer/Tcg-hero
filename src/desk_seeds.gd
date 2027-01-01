class_name DeskSeeds
## Test 2: Hesper's stall on the square sells seeds ("Make one of the stalls outside sell seeds"): four packets on the shelf under the awning, each with what grows from it and what that
## is for, and on the counter below what else she has today. What you sell her is on the other page: two buttons on the slip at the left go from one to the other.
const ROWS := [["seed_woad", "woad", "ink_c", "cyan ink", "Woad"], ["seed_berries", "berries", "ink_m", "magenta ink", "Berries"], ["seed_marigold", "marigold", "ink_y", "yellow ink", "Marigold"], ["seed_fiber", "fiber", "paper", "paper", "Flax"],
	["seed_wood", "wood", "wood", "building", "Acorns"], ["seed_wheat", "wheat", "dish1", "cooking", "Wheat"], ["seed_madder", "madder", "ink_m", "magenta ink", "Madder"], ["seed_silkweed", "silkweed", "silk", "silk", "Silkweed"], ["seed_pumpkin", "pumpkin", "dish1", "cooking", "Pumpkin"],
	["seed_glowcap", "glowcap", "dish2", "cooking", "Glowcap"], ["seed_barley", "barley", "dish3", "cooking", "Barley"], ["seed_saffron", "saffron", "ink_y", "yellow ink", "Saffron"],
	["seed_coconut", "coconut", "dish2", "cooking", "Coconut"], ["seed_lotus", "lotus", "dish2", "cooking", "Lotus"], ["seed_pear", "pear", "dish3", "cooking", "Cactus"], ["seed_chili", "chili", "dish3", "cooking", "Chili"], ["seed_yam", "yam", "dish4", "cooking", "Ash Yam"], ["seed_starfruit", "starfruit", "dish4", "cooking", "Starfruit"], ["seed_frostberry", "frostberry", "dish4", "cooking", "Frostberry"]]
const PRICE := {"seed_woad": 30, "seed_berries": 30, "seed_marigold": 30, "seed_fiber": 20, "seed_wood": 40, "seed_wheat": 30, "seed_madder": 120, "seed_silkweed": 160, "seed_saffron": 320, "seed_pumpkin": 60, "seed_glowcap": 110, "seed_barley": 160, "seed_coconut": 140, "seed_lotus": 140, "seed_pear": 220, "seed_chili": 240, "seed_yam": 300, "seed_starfruit": 320, "seed_frostberry": 340}      # in tenths of a gold piece
const FROM := {"seed_madder": 2, "seed_silkweed": 3, "seed_saffron": 6, "seed_pumpkin": 2, "seed_glowcap": 5, "seed_barley": 6, "seed_coconut": 3, "seed_lotus": 4, "seed_pear": 7, "seed_chili": 8, "seed_yam": 9, "seed_starfruit": 10, "seed_frostberry": 11}      # the layer somebody has to have been to before she has any
const TALL := ["seed_wood", "seed_coconut", "seed_pear"]     # what grows higher than the packet's picture is shown whole, a little smaller
static var shelf := 0            # which four of them are on the shelf
static func late(id: String) -> bool: return FROM.has(id) and not DigLift.been(int(FROM[id]))
const EACH := 5                  # packets of each kind a day
static var tab := 0

static func left(id: String) -> int:
	if int((G.state.get("seed_shop", {}) as Dictionary).get("day", -1)) != int(G.state.day): G.state["seed_shop"] = {"day": int(G.state.day)}
	return EACH - int(G.state.seed_shop.get(id, 0))
static func why(id: String) -> String:
	if late(id): return "She'll have these once you've been to %s." % String(DigThemes.T[DigThemes.zone(int(FROM[id]))].name).replace("The ", "the ")
	if left(id) <= 0: return "Sold out until tomorrow."
	return "" if G.funds() >= PRICE[id] else "You need %s gold." % Coin.s(PRICE[id])
static func buy(id: String) -> bool:
	if why(id) != "" or not G.spend(PRICE[id]): return false
	G.state.seed_shop[id] = int(G.state.seed_shop.get(id, 0)) + 1; G.bag_add(id, 1); G.state.stats["seeds"] = int(G.state.stats.get("seeds", 0)) + 1; G.flag("seeds"); G.changed.emit(); return true
static func kinds() -> int:
	## For how many of the three colors you have a seed, or have one in the ground.
	var sown: Array = (G.state.get("dig", {}).get("beds", {}) as Dictionary).values().map(func(b): return String(b.k)); return ["woad", "berries", "marigold"].filter(func(k): return G.have("seed_" + k) > 0 or sown.has(k)).size()

static func page(win, t: Dictionary, sh: Dictionary) -> void:
	if tab == 1: DeskTown.market(win, t, sh); _slip(win, win.find_child("Desk", true, false), "Materials sell for little, cooked dishes for full price."); return
	var st := Desk.page(win, "shop_seeds"); DeskTown._keeper(st, sh, "Plant them in the light, on a proper floor. They grow back every day."); _slip(win, st, "One packet fills one garden bed. New stock every morning.")
	shelf = clampi(shelf, 0, (ROWS.size() - 1) / 4)
	for s in 2:                                                       # the arrows at the ends of the shelf: she has more kinds than fit on it
		var to := shelf + (-1 if s == 0 else 1); if to < 0 or to > (ROWS.size() - 1) / 4: continue
		var ar := Desk.key(st, "<" if s == 0 else ">", func(): shelf = to; Sfx.play("ui_click", 0.8); win.rebuild(), Vector2(193.0 if s == 0 else 588.0, 96), Vector2(17, 26), "Pill"); ar.name = "shelf_%d" % s; ar.tooltip_text = "More seeds"
	for k in mini(4, ROWS.size() - shelf * 4):
		var q: Array = ROWS[shelf * 4 + k]; var id := String(q[0]); var n := left(id) if not late(id) else 0; var x := 204.0 + k * 100.0; var no := why(id); var row: int = DigBuild.ROWS.find(String(q[1])); var have := G.have(id)
		Desk.paint(st, Vector2(x + 7, 47), Vector2(84, 124), func(ci):
			var m := Color.WHITE if n > 0 else Color(0.5, 0.46, 0.5); ci.draw_rect(Rect2(3, 122, 80, 3), Color(0, 0, 0, 0.45)); ci.draw_rect(Rect2(0, 0, 84, 122), UIKit.NIGHT); ci.draw_rect(Rect2(1, 1, 82, 120), UIKit.PAPER_HI * m); ci.draw_rect(Rect2(76, 1, 7, 120), Color(0.45, 0.3, 0.15, 0.18))
			ci.draw_rect(Rect2(1, 1, 82, 11), Color("c9b48e") * m); ci.draw_rect(Rect2(1, 12, 82, 2), Color("9a5a34") * m)      # the folded top, and its string
			ci.draw_rect(Rect2(5, 18, 74, 60), UIKit.NIGHT); ci.draw_rect(Rect2(6, 19, 72, 58), Color("5b4a37") * m); ci.draw_rect(Rect2(6, 65, 72, 12), Color("43301f") * m); ci.draw_texture_rect_region(DB.t("dig/beds"), Rect2(6, 19, 72, 58) if not TALL.has(id) else Rect2(13, 19, 58, 58), Rect2(122, row * 40 + 11, 36, 29) if not TALL.has(id) else Rect2(120, row * 40, 40, 40), m)
			Desk.draw_words(ci, String(q[4]), Vector2(4, 78), 76.0, 15, UIKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true); var w := Desk.wide("for " + String(q[3]), "", 13); var sx := roundf((84.0 - w - 17.0) / 2.0); ci.draw_texture(DB.icon(String(q[2])), Vector2(sx, 95), m); Desk.draw_words(ci, "for " + String(q[3]), Vector2(sx + 17, 96), 66.0, 13, UIKit.INK)
			Desk.draw_words(ci, ("%d a day" if not DigBuild.SLOW.has(String(q[1])) else "%d every 2 days") % int(DigBuild.CROPS[q[1]]), Vector2(4, 108), 76.0, 12, Color(UIKit.INK, 0.62), HORIZONTAL_ALIGNMENT_CENTER), "%s\n%s\nA bed gives %d %s.\nYou have %d. %d left today." % [String(DB.ITEMS[id][0]), String(DB.ITEMS[id][1]), int(DigBuild.CROPS[q[1]]), "every other day" if DigBuild.SLOW.has(String(q[1])) else "every day", have, n])
		var b := Desk.key(st, "%s gold" % Coin.s(PRICE[id]) if n > 0 else ("Not yet" if late(id) else "Sold out"), func(): Sfx.play("coin", 0.6) if buy(id) else Sfx.play("error"), Vector2(x + 7, 176), Vector2(84, 21), "GoldButton", no, "It goes in your bag. You have %d." % have); b.name = "buy_" + id
	var ids: Array = (t.goods.keys() as Array).slice(0, 4); var gw := floorf((380.0 - 6.0 * (ids.size() - 1)) / maxi(1, ids.size()))      # 2.1.3: and hides, for leather
	for i in ids.size():
		var id := String(ids[i]); var price := int(G.goods_price(id) * (1.0 + win.fee)); var n := int(t.goods[id]); var r := Desk.box(st, UIKit.paper_box(UIKit.PAPER_HI, UIKit.LINE, 0, 0), Vector2(210 + i * (gw + 6.0), 229), Vector2(gw, 56)); r.tooltip_text = "%s\nYou have %d." % [String(DB.ITEMS[id][1]), G.have(id)]
		Desk.icon(r, id, Vector2(6, 9)); Desk.words(r, String(DB.ITEMS[id][0]), Vector2(26, 3), gw - 30.0, "Strong", 14); Desk.words(r, "%d left" % n if n > 0 else "Sold out", Vector2(26, 17), gw - 30.0, "Soft" if n > 0 else "Warn", 13)
		var b := Desk.key(r, "%s gold" % Coin.s(price), func(): if G.funds() >= Coin.q(price) and int(t.goods[id]) > 0 and G.bag_room(id) > 0: G.spend(price); t.goods[id] = int(t.goods[id]) - 1; G.bag_add(id, 1); Sfx.play("coin", 0.6), Vector2(6, 33), Vector2(gw - 12.0, 19), "Small", "Your bag is full." if G.bag_room(id) <= 0 else ("Sold out until tomorrow." if n <= 0 else ("" if G.funds() >= Coin.q(price) else "You need %s gold." % Coin.s(price))), "It goes in your bag.")
		b.name = "good_" + id

static func _slip(win, st: Control, says: String) -> void:
	## The slip at the left: your gold, and the two things to do here.
	var i := Desk.sheet(st, "note", Vector2(8, 207), Vector2(178, 89)); Desk.words(i, "You have %s gold" % Coin.s(int(G.funds())), Vector2(12, 6), 154, "Strong", 15); Desk.text(i, says, Vector2(12, 24), 154, "Soft", 13, 2)
	for k in 2:
		var b := Desk.key(i, ["Buy", "Sell"][k], func(): tab = k; win.rebuild(), Vector2(12 + k * 78, 60), Vector2(76, 20), "Pill"); b.toggle_mode = true; b.set_pressed_no_signal(k == tab); b.name = "tab_%d" % k
