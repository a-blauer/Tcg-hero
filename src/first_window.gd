class_name FirstWindow
extends GameWindow
## 2.2.0: a new hero's first weapon, in place of a class ("Remove choosing a class"). Asked once, when a new hero first stands in the shop. All nine kinds lie on the left; on the right is the one
## picked: how it fights, the piece of leather that comes with it and its ability, and which stat makes it stronger. Nothing here is for good: any weapon can be used, if you have the stat for it.
const ORDER := ["sword", "greatsword", "axes", "cannon", "dagger", "bow", "crossbow", "staff", "wand"]      # those of one stat together
var pick := "sword"

func cover() -> String: return "red"
func _init(h) -> void:
	hud = h; frame("Choose your first weapon", 604, 340); sub_label.text = "you can use any other later on"; fixed = true
	var xb = find_child("Close*", true, false)
	if xb != null: xb.visible = false
	_fill()

func _fill() -> void:
	for c in body.get_children(): c.queue_free()
	var st := Control.new(); st.custom_minimum_size = Vector2(598, 288); body.add_child(st)
	for i in ORDER.size():
		var w := String(ORDER[i]); var on: bool = w == pick; var at := Vector2(2 + (i % 3) * 94, 4 + (i / 3) * 95)
		var b := Desk.hot(st, at, Vector2(90, 91), func(ci):
			var lit: bool = on or ci.is_hovered(); ci.draw_style_box(UIKit.paper_box(Color("fddcb0") if on else (UIKit.PAPER_HI if lit else Color("e9dcc0")), UIKit.LINE, 1, 1, UIKit.BRASS if on else Color(0, 0, 0, 0)), Rect2(0, 0, 90, 90))
			ci.draw_texture_rect(GearUI.icon_tex("%s_1" % w), Rect2(21, 7, 48, 48), false); Desk.draw_words(ci, String(DeskCraft.SHORT.get(String(DB.WEAPONS[w].name), String(DB.WEAPONS[w].name))), Vector2(2, 58), 86, 15, UIKit.INK, HORIZONTAL_ALIGNMENT_CENTER, on)
			Desk.draw_words(ci, String(DB.STAT_NAME[DB.WEAPON_STAT[w]]), Vector2(2, 73), 86, 12, UIKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER), func(): pick = w; Sfx.play("ui_click", 0.7); _fill(), "")
		b.name = "First_" + w
	var s := Desk.sheet(st, "note", Vector2(290, 2), Vector2(306, 284)); var wd: Dictionary = DB.WEAPONS[pick]; var sty := Arsenal.style("", pick); var stat := String(DB.STAT_NAME[DB.WEAPON_STAT[pick]])
	Desk.words(s, String(wd.name), Vector2(14, 8), 278, "Title", 20); var y := 33.0
	for l in [String(wd.desc), String(sty.right), String(sty.heavy)]: Desk.text(s, l, Vector2(14, y), 278, "", 14); y += Desk.tall(l, 278, "", 14) + 3.0
	Desk.rule(s, Vector2(14, y + 3), 278); y += 9.0
	var a := String(DB.FIRST_WITH[pick]); var id := Abil.put("%s_1" % Abil.place_of(a), a); Desk.words(s, "Comes with %s" % String(DB.gear(id).name), Vector2(14, y), 278, "Strong", 15); y += 20.0
	var ic := SkillIcon.new().setup(a, 28); ic.key = str(Abil.key_of(a)); Desk.put(s, ic, Vector2(14, y + 2), Vector2(28, 28)); Desk.words(s, String(DB.SKILLS[a].name), Vector2(50, y), 246, "Strong", 15)
	Desk.text(s, Abil.words(a, 1), Vector2(50, y + 16), 246, "", 14); y += maxf(36.0, 18.0 + Desk.tall(Abil.words(a, 1), 246, "", 14)) + 2.0
	var tell := "Abilities come from armor. Press %d to use this one." % Abil.key_of(a); Desk.text(s, tell, Vector2(14, y), 278, "Soft", 13); y += Desk.tall(tell, 278, "Soft", 13) + 2.0
	tell = "Better weapons like it need %s. You get %d points to spend each level." % [stat, int(DB.STAT_POINTS)]; Desk.text(s, tell, Vector2(14, y), 278, "Soft", 13)
	var go := Desk.key(s, "Start with this", choose, Vector2(-14, 254), Vector2(120, 22), "GoldButton"); go.name = "Choose"

func choose() -> void:
	G.first_weapon(pick)
	if hud != null and hud.world != null and hud.world.player != null: hud.world.player.refresh_weapon()
	Sfx.play("level_up", 0.7); hud.close_window()
