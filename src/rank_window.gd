class_name RankWindow
extends GameWindow
## 1.16.0: the twelve ranks of the shop: what each is called, how much reputation it takes, what it brings, and the stations and machines it opens.
var back := ""               # the page of the shop menu to go back to
func cover() -> String: return "green"
func _init(h, from := "") -> void: hud = h; back = from; frame("Shop ranks", 632, 352); rebuild()

func refresh() -> void:
	var rk := G.rep_rank(); var top := Ranks.top(); sub_label.text = "%d reputation" % G.rep(); body.add_child(plate())
	var list := UIKit.vbox(4); var here: Control = null
	for r in range(1, DB.REP_RANKS.size() + 1): var c := _rank(r, rk, top); list.add_child(c); if r == mini(rk + 1, DB.REP_RANKS.size()): here = c
	var sc := UIKit.fill(list, 80); body.add_child(sc)
	if here != null: _show(sc, here)
	if back != "": var f := footer(); f.add_child(UIKit.button("Back", func(): var hh = hud; var b := back; hh.close_window(false); hh.open_shop_menu(); ShopNav.go(hh, b), ""))

func _show(sc: ScrollContainer, c: Control) -> void:
	## The rank you are working toward is in sight, once the list has its size.
	if not is_inside_tree(): await ready
	for i in 3: await get_tree().process_frame
	if is_instance_valid(sc) and is_instance_valid(c): sc.scroll_vertical = int(maxf(0.0, c.position.y - 4.0))
static func plate(with_button = null) -> Control:
	## Where the shop stands: its rank, and how far the next one is.
	var rk := G.rep_rank(); var span := G.rep_span(); var last: bool = rk >= DB.REP_RANKS.size(); var hp := UIKit.hero(8); hp[0].theme_type_variation = "HeroSlim"; var row: HBoxContainer = hp[1]
	var st := UIKit.big_icon("star", 24); st.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(st)
	var v := UIKit.vbox(0); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_child(v); var t := UIKit.hbox(6); v.add_child(t)
	t.add_child(UIKit.label("Rank %d: %s" % [rk, Ranks.title(rk)], "LightStrong")); t.add_child(UIKit.spacer()); t.add_child(UIKit.label("The top rank" if last else "%d more reputation to rank %d" % [int(span[1]) - int(span[0]), rk + 1], "CaptionLight"))
	var m := UIKit.meter(120, 8); m.size_flags_horizontal = Control.SIZE_EXPAND_FILL; m.value = 1.0 if last else clampf(float(span[0]) / maxf(1.0, float(span[1])), 0.0, 1.0); v.add_child(m)
	hp[0].tooltip_text = "Earned from sales, orders, daily goals, repairs, tournaments and the Grand Card Hall."
	if with_button != null: with_button.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(with_button)
	return hp[0]
static func opened(r: int, per := 0) -> Control:
	## The things a rank opens, each with its picture and its name.
	var fl := HFlowContainer.new(); fl.add_theme_constant_override("h_separation", 4); fl.add_theme_constant_override("v_separation", 3); fl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for p in Ranks.OPENS.get(r, []):
		var c := PanelContainer.new(); c.theme_type_variation = "Inset"; c.mouse_filter = Control.MOUSE_FILTER_STOP; c.tooltip_text = Plans.says(String(p)); c.name = "Open_" + String(p).replace(":", "_")
		if per > 0: c.custom_minimum_size.x = per
		var h := UIKit.hbox(4); c.add_child(h); var ic := TextureRect.new(); ic.texture = Plans.icon_of(String(p)); ic.custom_minimum_size = Vector2(26, 22); ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; h.add_child(ic)
		var v := UIKit.vbox(-4); v.alignment = BoxContainer.ALIGNMENT_CENTER; h.add_child(v); v.add_child(UIKit.label(Plans.name_of(String(p)))); v.add_child(UIKit.label(kind_of(String(p)), "Caption")); fl.add_child(c)
	return fl
static func kind_of(p: String) -> String:
	## What it is, under its name: a new station, or the better version of one you have.
	var q := p.split(":")
	match q[0]:
		"model": return "%s, model %d" % [String(DB.BUILDINGS[q[1]].name), G.model_no({"type": q[1], "lvl": int(q[2])})]
		"kit": return "Level %d of all others" % int(q[1])
	return "Decoration" if Decor.is_decor(p) else "New station"
func _rank(r: int, rk: int, top: int) -> Control:
	var cd := UIKit.card(3); cd[0].name = "Rank_%d" % r; cd[0].size_flags_horizontal = Control.SIZE_EXPAND_FILL; var head := UIKit.hbox(6); cd[1].add_child(head)
	if r == rk: cd[0].theme_type_variation = "CardOn"
	head.add_child(UIKit.label("%d" % r, "Title")); head.add_child(UIKit.label(String(DB.REP_RANKS[r - 1][1]), "Strong" if r <= top else "")); head.add_child(UIKit.spacer())
	if r <= top: head.add_child(UIKit.chip("Your rank" if r == rk else "Reached", "Good"))
	else: head.add_child(UIKit.label("%d reputation" % int(DB.REP_RANKS[r - 1][0]), "Soft"))
	cd[1].add_child(UIKit.label(String(DB.REP_RANKS[r - 1][2]), "Soft", true))
	if Ranks.OPENS.has(r): cd[1].add_child(opened(r))
	return cd[0]
