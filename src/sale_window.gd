class_name SaleWindow
extends GameWindow
## At the counter. A customer has brought a card up from the cases and you ring it through. This is where Charisma is used: you chat with them, show them one more card if there is
## something else they would like (Wish), and haggle. Haggling is a back and forth: they offer less than it is worth, you name a price, and they take it, come a little way up or stay
## where they are; when their patience is gone their last offer stands (G.haggle_ask). People you treat well grow loyal: they buy more often and haggle less.

var town
var c: Dictionary
var showing := false            # picking a card to show them (DeskTill._tray)
var seen := ""                  # playing together: the last state of the counter this window drew

func cover() -> String: return "red"
func _init(h, t, cust: Dictionary) -> void:
	hud = h; town = t; c = cust
	frame("At the counter", 604, 332); refresh()
	if not cust.get("remote", false): G.tip("counter", "Most customers offer a little less than a card is worth. You can ask for more.")

var hold_t := 0.0
func _process(dt: float) -> void:
	if not town.selling(c):
		if hud.window == self: hud.close_window(false)                   # (and not whatever has been opened since)
		return
	if c.get("remote", false):                                         # tell the host's game they are being served, so their patience does not run out meanwhile
		hold_t -= dt
		if hold_t <= 0.0: hold_t = 0.4; Net.sale_.rpc_id(1, "hold", int(c.cid), 0, "")
		if int(Net.till.get("cid", 0)) == int(c.cid):                  # and take in whatever has changed there: what they said, the price, their patience, their name
			var now := var_to_str(Net.till)
			if now != seen: seen = now; c.merge(Net.till.duplicate(true), true); c["remote"] = true; dirty = true
	if dirty: dirty = false; rebuild()

func _do(what: String, n := 0, text := "") -> void:
	## Say or ask one thing. Alone, it happens here. Playing together as a joiner, it is sent to the host's game, where the customer is, and the answer comes back with the next look at the counter.
	Sfx.play("ui_click")
	if c.get("remote", false): Net.sale_.rpc_id(1, what, int(c.cid), n, text)
	else: town.counter_do(c, what, n, text); rebuild()

func refresh() -> void:
	## 1.18.0: the page is the counter itself (DeskTill): the customer across it, the card or the goods on the mat, and the slip the deal is done on.
	if not town.selling(c): return
	var pd: Dictionary = DB.PATRONS[String(c.get("kind", "browser"))]
	if c.has("drop") or c.has("pickup"): sub_label.text = "repair drop-off" if c.has("drop") else "repair pickup"; DeskTill.repair(self); return      # 0.90.0
	if not c.get("remote", false): town.counter_ready(c)              # a joiner is sent all this by the host's game
	if showing and not Wish.open(c): showing = false
	if c.has("card"): sub_label.text = People.came_for(c, String(pd.wants)); DeskTill.sale(self)
	else: sub_label.text = "%s wants something from the rack" % G.who_name(c.get("who", {}), String(c.get("kind", "browser"))); DeskTill.goods(self)      # sleeves, binders, mats and packs have a ticket price, and nobody haggles over them

static func _wear(ci: CanvasItem, card: Dictionary) -> void: CardMake.wear(ci, card, float(CardView.W), float(CardView.H))      # 0.92.0: drawn with the other marks of a card's making
