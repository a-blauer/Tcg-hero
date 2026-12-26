class_name StaffWindow
extends GameWindow
## Who works where, what they cost and what they become. On the left, everyone on the staff and whoever is on leave; on the right, whoever you pick, with every
## job in the shop or the upgrades of a promotion (desk_staff.gd). Whoever was already on a job swaps with them, so nobody is ever dropped by accident.

var pick: Dictionary = {}        # the one being looked at
var row := 0                     # 1.19.0: the rank whose three upgrades are laid out, or 0 for the jobs

func _init(h, who := {}) -> void:
	## who: somebody to open it at, with their promotion if one is waiting.
	hud = h
	if not who.is_empty(): pick = who; row = Crew.rank(who) + 1 if Crew.ready(who) else 0
	elif not G.state.crew.is_empty(): pick = G.state.crew[0]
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
	var all := Crew.everyone()
	if not pick.is_empty() and not all.any(func(h): return is_same(h, pick)):      # playing together the list may have come over the line afresh: the same one by name
		var nm := String(pick.name); pick = {}
		for h in all: if String(h.name) == nm: pick = h
	if pick.is_empty() and not all.is_empty(): pick = all[0]
	if pick.is_empty(): row = 0
	DeskStaff.page(self)

func pick_one(h: Dictionary) -> void:
	## Somebody else on the list. While promotions are being given, straight to theirs if one is waiting.
	pick = h; row = Crew.rank(h) + 1 if row > 0 and Crew.ready(h) and G.state.crew.any(func(x): return is_same(x, h)) else 0; rebuild()
func promote(h: Dictionary, id: String) -> void:
	if not Crew.promote(h, id): Sfx.play("error"); return
	Sfx.play("reward", 0.8); G.toast.emit("%s is now %s, with %s." % [String(h.name), Crew.title(h), String(Crew.up(id).name)], "star")
	row = Crew.rank(h) + 1 if Crew.ready(h) else 0; rebuild()

func _does(b: Dictionary) -> String:
	match String(DB.BUILDINGS[b.type].kind):
		"prod": return "Makes supplies while someone works it."
		"press": return "Prints cards while someone works it."
		"recipe": return "Makes what you load in it while someone works it."
		"trap": return "Brings in finds while someone works it."
	return ""
