class_name StaffWindow
extends GameWindow
## Who works where. On the left, everyone on the payroll; on the right, every post in the shop. Pick a person, then pick their post.
## Whoever was already on that post swaps with them, so nobody is ever dropped by accident.

var pick: Dictionary = {}        # the hand whose post is being chosen

func _init(h) -> void:
	hud = h
	if not G.state.crew.is_empty(): pick = G.state.crew[0]
	frame("Shop", 604, 332); refresh()
func _header(head: HBoxContainer) -> void: ShopNav.add(head, hud, "Staff")      # 0.77.0: the same tabs as the rest of the shop

static func face(h: Dictionary, px := 2) -> TextureRect:
	## A worker's portrait: 64 px where there is room (px 3 and up), 32 px in a list row (px 2), and their sprite's own head as a small mark (px 1).
	var actor = "actors/villager_" + DB.VILLAGERS[int(h.look) % DB.VILLAGERS.size()]; var t := TextureRect.new(); t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if px >= 2: t.texture = DB.portrait(actor, px == 2); t.custom_minimum_size = Vector2(64, 64) if px >= 3 else Vector2(32, 32); t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	else:
		var at := AtlasTexture.new(); at.atlas = DB.t(actor); at.region = Rect2(6, 45, 20, 17); t.texture = at; t.custom_minimum_size = Vector2(20, 17); t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	Looks.vary(t, actor, float(h.hue)); t.mouse_filter = Control.MOUSE_FILTER_IGNORE; return t      # 0.92.0: the same clothes as their sprite wears

func refresh() -> void:
	ShopNav.sync(title_label.get_parent(), "Staff")
	if not pick.is_empty() and not G.state.crew.has(pick): pick = {}
	if pick.is_empty() and not G.state.crew.is_empty(): pick = G.state.crew[0]
	DeskOps.staff(self)

func _does(b: Dictionary) -> String:
	match String(DB.BUILDINGS[b.type].kind):
		"prod": return "Makes supplies while someone works it."
		"press": return "Prints cards while someone works it."
		"recipe": return "Makes what you load in it while someone works it."
		"trap": return "Brings in finds while someone works it."
	return ""
