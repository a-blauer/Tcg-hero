class_name TipText
extends Control
## 1.18.1: a longer note laid out to be read at a glance: what each line is about stands first, in gold ("Charged attack", "Purse"), and a small mouse
## marks what each of its buttons does. A note of a line or two stays as it was. (TipButton and MoneyView show theirs this way.)

const W := 216.0
const FS := 13
const STEP := 11.0
var rows := []               # [what it is about, its lines (the first runs on after that), which mouse button it is of, how far in the first starts]
var ind := 0.0

static func wants(t: String) -> bool: return t.split("\n", false).size() >= 3 or t.length() > 130
static func of(t: String) -> TipText:
	var out := TipText.new(); out.mouse_filter = Control.MOUSE_FILTER_IGNORE; out._build(t); return out

static func parts(line: String) -> Array:
	## [what a line is about, the rest of it, "left" or "right" if it is about the mouse].
	var s := line.strip_edges(); var head := ""; var i := s.find(": ")
	if s.begins_with("Hold right mouse to "): head = "Hold right mouse"; s = s.substr(20)
	elif i >= 3 and i <= 24 and not s.substr(0, i).contains(".") and s[0] == s[0].to_upper(): head = s.substr(0, i); s = s.substr(i + 2)
	if head != "" and s != "": s = s[0].to_upper() + s.substr(1)
	return [head, s, "right" if head.to_lower().contains("right mouse") else ("left" if head == "Charged attack" else "")]

func _build(t: String) -> void:
	var f := Desk.font_of(""); var all := []
	for ln in t.split("\n", false): all.append(parts(String(ln)))
	ind = 11.0 if all.any(func(q): return String(q[2]) != "") else 0.0
	var h := 0.0; var wide := 0.0
	for q in all:
		var hw := (Desk.wide(String(q[0]), "Strong", FS) + 6.0) if String(q[0]) != "" else 0.0; var lines := []; var cur := ""
		for w in String(q[1]).split(" "):
			var trial := (cur + " " + String(w)).strip_edges()
			if cur != "" and f.get_string_size(trial, HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x > W - ind - (hw if lines.is_empty() else 0.0): lines.append(cur); cur = String(w)
			else: cur = trial
		lines.append(cur); rows.append([q[0], lines, q[2], hw]); h += STEP * lines.size() + 4.0
		for i in lines.size(): wide = maxf(wide, ind + (hw if i == 0 else 0.0) + f.get_string_size(String(lines[i]), HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x)
	custom_minimum_size = Vector2(ceilf(wide) + 1.0, ceilf(h))

static func mouse(ci: CanvasItem, at: Vector2, which := "left") -> void:
	## A mouse seven pixels wide with one of its buttons lit.
	ci.draw_rect(Rect2(at + Vector2(0, 1), Vector2(7, 8)), UIKit.DIM); ci.draw_rect(Rect2(at + Vector2(1, 0), Vector2(5, 10)), UIKit.DIM); ci.draw_rect(Rect2(at + Vector2(1 if which == "left" else 4, 1), Vector2(2, 3)), Color("e2762a"))
	ci.draw_rect(Rect2(at + Vector2(3, 1), Vector2(1, 4)), Color("2b1d14")); ci.draw_rect(Rect2(at + Vector2(1, 4), Vector2(5, 1)), Color("2b1d14"))

func _draw() -> void:
	var f := Desk.font_of(""); var y := 0.0
	for r in rows:
		if String(r[2]) != "": TipText.mouse(self, Vector2(0, y + 2), String(r[2]))
		if String(r[0]) != "": draw_string(Desk.font_of("Strong"), Vector2(ind, y + 10.0), String(r[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, FS, UIKit.BRASS_HI)
		for i in (r[1] as Array).size(): draw_string(f, Vector2(ind + (float(r[3]) if i == 0 else 0.0), y + 10.0 + i * STEP), String(r[1][i]), HORIZONTAL_ALIGNMENT_LEFT, -1, FS, UIKit.CREAM)
		y += STEP * (r[1] as Array).size() + 4.0
