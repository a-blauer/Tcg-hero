class_name ProofView
## 1.0.2: every card that has been imbued and is waiting to be printed, in the order the press will print them. Shown on the Card Press's
## Proofs page and on the Cards page. Click one to look at it whole, and to have it printed first.

static func build(win, body: VBoxContainer, press = null) -> void:
	var es: Array = G.proofs(); var cols: Array = win.columns([0, 144]); var left: VBoxContainer = cols[0]; var right: VBoxContainer = cols[1]
	var worth := 0
	for e in es: worth += G.card_value(e.c)
	left.add_child(UIKit.section("Imbued, waiting to print: %d" % es.size(), UIKit.label("worth about %s gold" % Coin.s(worth) if not es.is_empty() else "", "Soft")))
	if es.is_empty():
		left.add_child(UIKit.note("None. Imbue paper with essence at the Card Press: each sheet becomes a proof, which waits here to be printed, then cut.", "Soft"))
		right.add_child(UIKit.note("A proof is a card that has taken shape but is not printed yet.", "Soft")); return
	var g := GridContainer.new(); g.columns = 10; g.add_theme_constant_override("h_separation", 3); g.add_theme_constant_override("v_separation", 3)
	var sel = null
	for e in es:
		if int(e.c.uid) == int(win.proof_sel): sel = e
	if sel == null: sel = es[0]; win.proof_sel = int(es[0].c.uid)
	for i in es.size():
		var e: Dictionary = es[i]; var th := CardThumb.new().setup(e.c, "card", "1" if e.get("first", false) else ""); th.selected = is_same(e, sel)
		if press != null and not G.can_pay(G.ink_cost(e.c, press)): th.modulate = Color(1, 1, 1, 0.55)
		th.tooltip_text = "%d. %s" % [i + 1, th.tooltip_text]
		th.pressed.connect(func(): win.proof_sel = int(e.c.uid); Sfx.play("ui_click", 0.5); win.rebuild()); g.add_child(th)
	left.add_child(UIKit.fill(g, 120))
	var at := es.find(sel) + 1
	var lr := UIKit.hbox(4); left.add_child(lr)
	var cap := UIKit.label("No. %d in line, %s gold.  1: moved up.%s" % [at, Coin.s(G.card_value(sel.c)), "  Faded: needs ink." if press != null else ""], "Caption"); cap.size_flags_horizontal = Control.SIZE_EXPAND_FILL; cap.clip_text = true; cap.size_flags_vertical = Control.SIZE_SHRINK_CENTER; lr.add_child(cap)
	var first: bool = sel.get("first", false)
	var fb := UIKit.button("Put back in line" if first else "Print it first", func(): G.proof_first(sel); win.rebuild(), "Small" if first else "GoldButton")
	fb.tooltip_text = ("Number %d of %d. " % [at, es.size()]) + ("Let it wait its turn again." if first else "Put it on the next sheet the press prints."); lr.add_child(fb)
	var cv := CardView.new(); cv.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; right.add_child(cv); cv.show_card(sel.c)
