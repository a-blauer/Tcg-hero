class_name MoneyView
extends BoxContainer
## 0.92.11: the two kinds of gold, side by side and named, the same on the main screen and at the top of every window: the shop's gold (in its
## till: what sales bring in, what the shop pays its way with) and your purse (what you carry about: picked up, won, earned away from the
## shop). Anything you buy is paid from your purse first and from the shop's gold for the rest; when either changes, the change shows beside
## it for a moment ("-37"), so a purchase shows where its gold came from.

const SHOW_T := 1.8                      # how long a change stays beside its line

var shop_lbl: Label                      # the shop's gold
var purse_lbl: Label                     # your purse
var shop_d: Label                        # the last change to each, shown for a moment
var purse_d: Label
var last_shop := -1
var last_purse := -1
var t_shop := 0.0
var t_purse := 0.0

var rows := true                         # the main screen's corner: a line for each, with its icon and the change beside it

func _init(as_rows: bool) -> void:
	## as_rows: the main screen's corner (a line each, icons, the change shown beside it). Otherwise a window's top band: the same two lines
	## stacked small, no wider than the one figure the band used to show; a change there flashes the figure green or red.
	rows = as_rows; vertical = true; alignment = BoxContainer.ALIGNMENT_CENTER; add_theme_constant_override("separation", -3 if rows else -4)
	mouse_filter = Control.MOUSE_FILTER_PASS
	var a := _line("house", "Shop", true); shop_lbl = a[0]; shop_d = a[1]
	var b := _line("bag", "Purse", false); purse_lbl = b[0]; purse_d = b[1]
	tooltip_text = tip()
	set_process(true)

func _line(icon: String, name: String, big: bool) -> Array:
	var h := UIKit.hbox(3 if rows else 2); h.alignment = BoxContainer.ALIGNMENT_END; h.mouse_filter = Control.MOUSE_FILTER_PASS; add_child(h)
	var d := UIKit.label("", "CaptionLight"); d.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if rows: h.add_child(d); d.custom_minimum_size.x = 30; d.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT      # room kept for it, so a change shown does not widen the panel
	var cap := UIKit.label(name, "CaptionLight"); cap.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(cap)
	if not rows: cap.add_theme_font_size_override("font_size", 11)
	if rows: var ic := UIKit.icon_rect(icon); ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(ic)
	var l := UIKit.label("0", "BigLight" if rows else "Gold"); l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_theme_font_override("font", DB.fonts["Jersey15-Regular"])
	l.add_theme_font_size_override("font_size", (20 if big else 16) if rows else 12)
	if not rows: l.custom_minimum_size.x = 26; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	h.add_child(l)
	return [l, d]

static func tip() -> String:
	return "\n".join(["Shop: the gold in your shop's till. Money from sales goes here.", "Purse: the gold you are carrying. Gold you find and win goes here.", "Paying: your purse is used first, then the shop's gold."])
func _make_custom_tooltip(t: String) -> Object: return TipText.of(t) if TipText.wants(t) else null

func refresh() -> void:
	if G.state.is_empty(): return
	var s := int(G.state.gold); var p := G.purse()
	shop_lbl.text = Coin.s(s); purse_lbl.text = Coin.s(p)
	purse_lbl.modulate = Color(1, 1, 1, 0.55) if p <= 0 else Color.WHITE      # an empty purse is still shown, so it is plain there are two
	if last_shop >= 0 and Coin.s(s) != Coin.s(last_shop): _show(shop_d, s - last_shop); t_shop = SHOW_T
	if last_purse >= 0 and Coin.s(p) != Coin.s(last_purse): _show(purse_d, p - last_purse); t_purse = SHOW_T
	last_shop = s; last_purse = p

func _show(d: Label, delta: int) -> void:
	d.text = Coin.s(delta, true); d.modulate = Color.WHITE
	d.add_theme_color_override("font_color", Color("9be08a") if delta > 0 else Color("fc8a7c"))
	if not rows: (shop_lbl if d == shop_d else purse_lbl).self_modulate = Color("9be08a") if delta > 0 else Color("fc8a7c")      # in a band: the figure itself flashes

func _process(dt: float) -> void:
	refresh()
	for pair in [[shop_d, "t_shop"], [purse_d, "t_purse"]]:
		var tl: float = get(pair[1])
		if tl <= 0.0: continue
		tl -= dt; set(pair[1], tl)
		var d: Label = pair[0]; d.modulate = Color(1, 1, 1, clampf(tl / 0.5, 0.0, 1.0))
		if tl <= 0.0:
			d.text = ""
			if not rows: (shop_lbl if d == shop_d else purse_lbl).self_modulate = Color.WHITE
