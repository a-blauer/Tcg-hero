class_name HallCards
extends Node2D
## 1.14.0: inside the Grand Card Hall: the shop's ten best cards in the gilt frames along the back wall, the dearest nearest the middle.
const FRAMES := [10, 60, 110, 160, 210, 302, 352, 402, 452, 502]      # the left edge of each card, from the wall's left edge (art240_hallroom.py)
const ORDER := [4, 5, 3, 6, 2, 7, 1, 8, 0, 9]
var cards: Array = []
static func best() -> Array:
	var l: Array = G.state.cards.duplicate(); var worth := {}
	for c in l: worth[c] = G.card_value(c)
	l.sort_custom(func(a, b): return int(worth[a]) > int(worth[b])); return l.slice(0, 10)
func hang(w, r: Rect2i) -> Array:
	## Hangs them, and returns a prompt for each: what it is and what it would sell for.
	position = Vector2(r.position.x * 16 - 4, r.position.y * 16 - 72); z_index = -1; cards = best(); var out := []
	for i in cards.size():
		var x: int = FRAMES[ORDER[i]]; var c: Dictionary = cards[i]; var pic := Node2D.new(); pic.position = Vector2(x, 9); add_child(pic); pic.draw.connect(func(): CardThumb.face(pic, c))
		if String(c.get("finish", "")) == "holo": var ho := Control.new(); ho.mouse_filter = Control.MOUSE_FILTER_IGNORE; pic.add_child(ho); HoloFx.over(ho, Vector2(40, 52), Rect2(4, 4, 32, 34), 2.0, 0.9, float(i * 7))
		out.append({"pos": position + Vector2(x + 20, 84), "r": 20.0, "text": "%s  (%s gold)" % [G.inst_name(c), Coin.s(G.card_value(c))], "cb": func(): w.hud.open(CardLook.new(w.hud, c)), "poi": "house"})
	return out
