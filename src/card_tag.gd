class_name CardTag
extends Control
## 1.10.1: the small tags on a card: its attack, its keywords and its traits. The card draws them (CardView, SpellFace); one of these lies
## over each, unseen until the pointer is on it, and says what the word means. Clicks go through to whatever holds the card.

const H := 13.0
## Three families of keyword, each in its own colour: [fill, lit edge, shaded edge]. An attack is plain wood, a trait is teal.
const COL := {"hit": [Color("a03d2c"), Color("cf6c4c"), Color("6a1c1c")], "hold": [Color("3a5a96"), Color("6e92c8"), Color("22346a")], "move": [Color("4c7a3a"), Color("86ae56"), Color("2a4a28")],
	"attack": [Color("8a6440"), Color("b8915c"), Color("5a3c28")], "trait": [Color("146169"), Color("3a8a8c"), Color("043e47")]}
const KIND := {"trample": "hit", "pierce": "hit", "enrage": "hit", "chill": "hit", "guard": "hold", "sturdy": "hold", "thorns": "hold", "regenerate": "hold", "lifelink": "hold",
	"swift": "move", "flying": "move", "stealth": "move"}
const WORD := Color("fbf1df")
## The mark of each keyword, seven pixels square.
const MARK := {
	"guard": ["#######", "#######", "#######", "#######", ".#####.", "..###..", "...#..."],
	"swift": ["#..#...", ".#..#..", "..#..#.", "...#..#", "..#..#.", ".#..#..", "#..#..."],
	"flying": [".......", "##...##", "###.###", ".#####.", "..###..", "...#...", "......."],
	"trample": ["#..#..#", "#..#..#", ".#.#.#.", ".......", "..###..", ".#####.", ".##.##."],
	"stealth": [".......", "..###..", ".#...#.", "#..#..#", ".#...#.", "..###..", "......."],
	"lifelink": [".##.##.", "#######", "#######", "#######", ".#####.", "..###..", "...#..."],
	"thorns": ["...#...", ".#.#.#.", "..###..", "#######", "..###..", ".#.#.#.", "...#..."],
	"sturdy": ["#######", "#..#..#", "#######", "#.#..##", "#######", "#..#..#", "#######"],
	"chill": ["...#...", "#..#..#", ".#.#.#.", "..###..", ".#.#.#.", "#..#..#", "...#..."],
	"pierce": ["....###", ".....##", "....#.#", "...#...", "#.#....", ".#.....", "#.#...."],
	"enrage": ["...#...", "..##...", "..##.#.", ".#####.", ".##.##.", ".#...#.", "..###.."],
	"regenerate": ["...##..", "...#...", "..###..", ".##.##.", "##...##", "##.#.##", ".#####."],
}

var on := false
func _init(r: Rect2, title: String, says: String) -> void:
	position = r.position; size = r.size; mouse_filter = Control.MOUSE_FILTER_PASS; tooltip_text = title + "\n" + says; set_meta("tag", title)
	mouse_entered.connect(func(): on = true; queue_redraw()); mouse_exited.connect(func(): on = false; queue_redraw())
func _draw() -> void:
	if on: draw_rect(Rect2(-0.5, -0.5, size.x + 1.0, size.y + 1.0), Color("fff2c0"), false, 1.0)

static func width(f: Font, word: String, mark: bool, sz: int) -> float: return ceilf(f.get_string_size(word, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x) + 8.0 + (9.0 if mark else 0.0)

static func paint(ci: CanvasItem, r: Rect2, word: String, family: String, mark: String, sz := 16) -> void:
	## One tag: a small plate with its corners taken off, a lit top edge and a shaded foot, its mark, its word.
	var c: Array = COL[family]; var f: Font = DB.fonts["Jersey10-Regular"]
	ci.draw_rect(Rect2(r.position.x + 1, r.position.y, r.size.x - 2, r.size.y), c[0]); ci.draw_rect(Rect2(r.position.x, r.position.y + 1, r.size.x, r.size.y - 2), c[0])
	ci.draw_rect(Rect2(r.position.x + 1, r.position.y, r.size.x - 2, 1), c[1]); ci.draw_rect(Rect2(r.position.x + 1, r.end.y - 1, r.size.x - 2, 1), c[2])
	var x := r.position.x + 4.0
	if mark != "":
		for y in 7:
			var row: String = MARK[mark][y]
			for k in 7:
				if row[k] == "#": ci.draw_rect(Rect2(x + k, r.position.y + 3 + y, 1, 1), WORD)
		x += 9.0
	ci.draw_string(f, Vector2(x, r.position.y + (11.0 if sz >= 16 else 10.0)), word, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, WORD)

static func lay(host: Control, tags: Array) -> void:
	## Puts the hover areas over a card's tags: [{r, title, says}]. Any there before are taken away.
	for k in host.get_children():
		if k is CardTag: host.remove_child(k); k.queue_free()
	for t in tags: host.add_child(CardTag.new(t.r, t.title, t.says))

static func in_text(f: Font, line: String, at: Vector2, sz: int) -> Array:
	## The keywords named in a line of a card's own words ("It has Thorns"), and where each stands: [{kw, r, x, word}].
	var out := []; var gone := ""
	for w in line.split(" "):
		var bare := String(w).rstrip(".,;:!?")
		for k in Ring.KW:
			if bare == String(Ring.KW[k][0]):
				var x := at.x + f.get_string_size(gone, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x; var ww := f.get_string_size(bare, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x
				out.append({"kw": k, "word": bare, "x": x, "r": Rect2(x - 1.0, at.y - 10.0, ww + 2.0, 12.0)})
		gone += String(w) + " "
	return out
static func light_words(ci: CanvasItem, f: Font, line: String, at: Vector2, sz: int) -> void:
	## Those words again, in their family's colour with a line under each, so they read as something to point at.
	for q in in_text(f, line, at, sz):
		var col: Color = COL[KIND[q.kw]][0]; ci.draw_string(f, Vector2(q.x, at.y), q.word, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, col); ci.draw_rect(Rect2(roundf(q.x), at.y + 1.0, roundf(q.r.size.x) - 2.0, 1.0), COL[KIND[q.kw]][1])
