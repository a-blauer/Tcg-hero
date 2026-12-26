class_name OpsWindow
extends GameWindow
## Operations: the buildings you own around the city and what each makes for the shop, the crates that arrive from them, and
## the standing orders of the distributors who buy in bulk.

static var tab := "Properties"
var lot_pick := ""

func _init(h) -> void:
	hud = h; frame("Shop", 604, 332); rebuild()
func _header(head: HBoxContainer) -> void: ShopNav.add(head, hud, "Operations")      # 0.77.0: the same tabs as the rest of the shop

func refresh() -> void:
	sub_label.text = ""; ShopNav.sync(title_label.get_parent(), "Operations")
	if lot_pick == "": lot_pick = String(DB.LOTS[0].id)
	match tab:
		"Deliveries": DeskOps.deliveries(self)
		"Contracts": DeskOps.contracts(self)
		_: DeskOps.properties(self)

static func _money(n: int) -> String:
	var t := str(Coin.q(n) / 10); var out := ""      # whole gold (Coin)
	while t.length() > 3: out = "," + t.substr(t.length() - 3) + out; t = t.substr(0, t.length() - 3)
	return t + out

