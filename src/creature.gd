class_name Creature
extends Node2D
## A wild creature: wanders, defends itself or hunts, warns before every attack,
## and can be fought for materials. Enemies are creatures too, as far as fighting goes: the bad folk of each island, who
## hunt its wildlife. What they have eaten stays in them as essence, and comes loose when they fall.

enum { S_IDLE, S_WANDER, S_CHASE, S_WINDUP, S_ATTACK, S_RECOVER, S_FLEE, S_STUN, S_TAMING, S_DEAD }
const ELEM_COL := {"nature": Color("8ae06a"), "earth": Color("d8b070"), "fire": Color("ff8a2a"), "frost": Color("a8e8ff"), "water": Color("5ab0f0"), "storm": Color("f8e860"), "crystal": Color("f08ad8"), "shadow": Color("a070e0")}

var world
var inst := {}
var sp := {}
var hp := 1.0
var max_hp := 1.0
var atk := 1.0
var spd := 40.0
var radius := 7.0
var size := 32
var drawn_h := 24.0
var fly := false
var armor := false
var temper := "neutral"
var state := S_IDLE
var t := 0.0
var cd := 1.0
var dir := Vector2.RIGHT
var goal := Vector2.ZERO
var home := Vector2.ZERO
var roam := 60.0              # 0.98.0: how far it wanders from home when left alone (a village's sentry: 0, it keeps its post)
var resident := false         # 0.98.0: it lives in an outpost's village: it keeps to its home there and does not go off hunting
var kv := Vector2.ZERO
var recoil := 0.0             # 1 when struck, falling to 0: the body is knocked a pixel or two away from the blow (0.92.0: no squash or tilt)
var recoil_dir := 1.0
var aggro := false
var weak := false             # kept for old code paths: nothing is dazed any more
var is_foe := false           # an enemy: hostile on sight, hunts the island's creatures, carries essence
var sated := 0.0              # after a kill it is full for a while, and leaves the creatures alone
var fed := 0                  # creatures it has caught and eaten while you watched: each is one more essence
var prey = null
var hunt_t := 0.0
var prey_cd := 0.0
var flee_from = null
var tele := {}
var wind := 0.0
var wind_total := 1.0
var locked := false
var charge_left := 0.0
var charge_hit := false
var sting_more := 0
var leap_from := Vector2.ZERO
var flash := 0.0
var anim := 0.0
var face := 1.0
var show_bar := 0.0
var atk_kind := "bite"
var is_boss := false
var boss_i := 0
var phase := 1                # a boss fights in three phases: roused at two thirds of its health, enraged at one third
var roar := 0.0               # the moment between phases: it cannot be hurt, and the ground round it is about to go
var winded := 0.0             # after a run of attacks it stands winded: the time to strike
var boss_n := 0               # attacks made, for the rhythm of each phase
var wind_next := false
var stun_at := 0                # unused since 0.55.1 (kept for old tests)
static var blow_part := 1.0      # 1.12.0: how much of a whole blow the one being struck counts as: a wand's spark is half, a pellet less, so that no weapon stuns a boss twice as fast as the rest
var hit_run := 0.0                # blows the players have landed on it one after another
var hit_gap := 0.0              # how long since the last of them: four seconds without one and the run is lost
func stun_need() -> int:
	## How many blows in a row stun a boss or an alpha: DB.BOSS_STUN_HITS for one player, and as many again for each other player it was built for.
	return int(DB.BOSS_STUN_HITS) * maxi(1, int(inst.get("crowd", 1)))
func stun_frac() -> float:
	## 0.90.0: how far the run of blows has got toward stunning it, from 0 to 1. Shown as a gold ring filling on the ground round it, not as a count in words.
	if not is_boss or winded > 0.0 or state == S_STUN or state == S_DEAD or hit_run <= 0: return 0.0
	return clampf(float(hit_run) / float(stun_need()), 0.0, 1.0)
var strike_t := 0.0
var burn := 0.0
var venom := 0.0; var venom_dmg := 0.0; var venom_tick := 0.0      # poisoned: the same as burning, a little slower and in green
var mark_t := 0.0; var mark_more := 0.0                           # marked for death: every blow counts for more
var root := 0.0                                                   # held fast: it cannot move, though it can still strike what is in reach
var blind := 0.0                                                  # blinded: every blow on it is a critical one
var pull_to := Vector2.ZERO; var pull_t := 0.0                    # being dragged
var burn_dmg := 0.0
var burn_tick := 0.0
var chill := 0.0
var spin_left := 0
var extra := []          # extra warnings a boss leaves on the ground: each one resolves on its own timer
var spar := false
var stagger_cd := 0.0
var view := 0                # which way it faces: 0 side on, 1 toward the camera, 2 away
var spark_t := 0.0
var base_scale := 1.0        # 0.92.0: 1 whenever its size has a sheet of its own (sheet_for); the old scale only for a sheet not yet drawn
var cell := 32               # 0.92.0: the frame size of the sheet it is drawn from (a giant's frames are bigger, drawn at that size)
var foot_y := 0.0            # 0.92.0: the sprite's offset that puts its feet on the ground (before the hover bob and the knock)
# 1.1.0: smarter groups. A patrol walks a route, its leader in front and the rest in file behind; an ambush lies hidden in tall grass until you
# are close; a lookout stands apart from its party and, when it sees you, blows a horn that brings every enemy in earshot unless you stop it first.
var route: Array = []          # a patrol leader's waypoints, walked round and round
var route_i := 0
var lead = null                # a patrol's follower: the one it walks behind
var form_off := Vector2.ZERO   # and where behind it
var lurk := false              # hidden in tall grass: not seen, not moving
var lurk_t := 0.0              # the grass is shaking: it is about to spring
var lurk_grass = null          # the patch it hides in (world.LurkPatch)
var lookout := false
var horn_t := 0.0              # blowing the horn: when this runs out the alarm is given
var horned := false
const HORN_TIME := 1.6
func can_horn() -> bool: return is_foe and String(sp.get("plan", "")) == "humanoid"      # 1.7.0: only something with hands can blow a horn: no beast, bug, spider or plant ever does
const LURK_NEAR := 62.0
var puppet := false           # playing together: another player's game runs this one, and this is only what it looks like here
var net_id := ""
var net_pos := Vector2.ZERO
var spr: Sprite2D
var shadow: Sprite2D
var glow: PointLight2D
var aura: Sprite2D = null

func _ready() -> void:
	sp = DB.species[inst.sp]; size = int(sp.size); fly = sp.flying; is_foe = sp.get("enemy", false)
	if is_foe: inst.v = 0; hunt_t = randf_range(0.5, 2.5)
	var sc := G.c_scale(inst)
	max_hp = G.c_hp(inst) * G.challenge_hp() * G.depth_hp(inst.sp) * (float(DB.PACE.delve_hp) if inst.has("room") and int(sp.tier) < 3 and not inst.get("boss", false) else 1.0); hp = max_hp; atk = G.c_atk(inst) * G.challenge_atk(); spd = G.c_spd(inst)      # a dungeon has many more enemies in it than open country, and each goes down a little faster
	var bx: Array = sp.get("box", [0, 0, size, size]); drawn_h = float(bx[3])
	radius = float(sp.body) * sc if sp.has("body") else (5.0 if size == 32 else (8.0 if size == 48 else (12.0 if size == 64 else (17.0 if size < 144 else 22.0)))) * sc      # reach and spacing stay as tuned; only the drawing changed size (1.7.0: an enemy's is set in its data, "body", whatever size its picture is; 1.0: a boss redrawn at 144 px is a little wider to walk round)
	armor = int(sp.tier) >= 4 or inst.mods.has("giant")
	temper = sp.temper; atk_kind = sp.attack; is_boss = inst.get("boss", false)
	if is_boss:
		max_hp *= 0.7 if sp.boss else 3.2; hp = max_hp; radius *= 1.0 if size >= 96 else 1.3; armor = true; temper = "hostile"; aggro = true
		var bk := BossBook.by_tag(String(inst.get("tag", "")))
		if bk != "":                                                    # 1.7.0: the thirty-six: their health and their blows go by their rank and their zone's level, not by the creature they are drawn from
			var zk := String(BossBook.page(bk).zone); var rk := int(BossBook.page(bk).rank) - 1; var zl2: int = G.level_of(zk)
			max_hp = float(DB.BOSS_HP) * float(BossBook.HEALTH[rk]) * (1.0 + 0.45 * (zl2 - 1)) * G.challenge_hp() * float(DB.DEPTH_HP.get(zk, 1.0)); hp = max_hp; radius = [11.0, 19.0, radius][rk]; atk = float(DB.BOSS_ATK) * float(BossBook.BLOWS[rk]) * (1.0 + 0.32 * (zl2 - 1)) * G.challenge_atk(); aggro = false
			max_hp *= float(BossBook.tuned(bk)[0]); hp = max_hp; atk *= float(BossBook.tuned(bk)[1])
		elif String(inst.get("tag", "")).begins_with("isle_"):          # an island's boss is ten enemies' worth of health and hits twice as hard as they do: the danger is in what it does, not in how long it takes
			var il: int = G.level_of(String(inst.tag).substr(5))
			max_hp = float(DB.BOSS_HP) * (1.0 + 0.45 * (il - 1)) * G.challenge_hp() * float(DB.DEPTH_HP.get(String(inst.tag).substr(5), 1.0)); hp = max_hp; atk = float(DB.BOSS_ATK) * (1.0 + 0.32 * (il - 1)) * G.challenge_atk()      # and it keeps pace with its zone's enemies
	var crowd := int(inst.get("crowd", 1))                            # built for the tamers who were in the place when it appeared (World.crowd): more health for each after the first
	if crowd > 1: max_hp *= 1.0 + float(DB.CROWD.boss if is_boss else DB.CROWD.hp) * (crowd - 1); hp = max_hp
	if inst.mods.has("feral"): temper = "hostile"
	if inst.mods.has("gentle"): temper = "passive"
	home = position; spar = inst.get("spar", false)
	if spar: max_hp = 240.0; hp = max_hp; atk = 1.0; temper = "hostile"; aggro = true; armor = true
	if is_foe and not puppet: habit = FoeHabit.make(self)               # 1.8.0
	shadow = foot_shadow(radius); shadow.z_index = -1; add_child(shadow)      # 0.92.0: an ellipse drawn at its size, not a blob scaled to it
	if is_boss and size < 96: sc *= 1.35
	drawn_as = sc; var sheet := sheet_for(String(inst.sp), sc, size)                 # 0.92.0: a giant, a runt or an alpha is drawn from a sheet of its own size: no scaling
	if inst.has("art") and ResourceLoader.exists("res://assets/creatures/%s.png" % String(inst.art)):      # 1.0: a village chief is drawn from a sheet of its own (one row, 15 frames)
		var own := DB.t("creatures/" + String(inst.art)); sheet = [own, DB.cell(own), 1.0]; inst.v = 0
	spr = Sprite2D.new(); spr.texture = sheet[0]; spr.region_enabled = true; cell = int(sheet[1]); base_scale = float(sheet[2]); smooth = spr.texture.get_width() >= cell * 21; blows = spr.texture.get_width() >= cell * 25
	if is_boss and is_equal_approx(base_scale, 1.0) and int(inst.get("look", inst.v)) == 0: acts = acts_of(String(inst.get("art", inst.sp)))      # 1.18.0: the lords, and the great beasts (drawn from sheets of their own)
	spr.scale = Vector2(base_scale, base_scale); drawn_h = roundf(float(bx[3]) * cell / size * base_scale)
	if acts.has("box"): drawn_h = float(acts.box[3])
	if not acts.is_empty(): var br := BossReach.new(); br.who = self; add_child(br)
	foot_y = roundf(-cell / 2.0 + 3.0 - (7.0 * cell / size if fly else 0.0)); spr.offset = Vector2(0, foot_y); add_child(spr)
	if GLOWS.has(String(inst.sp)):                                   # 0.92.0 (cr1): what is drawn burning or glowing also lights the ground round it
		var gw: Array = GLOWS[String(inst.sp)]
		Lighting.spot(self, String(gw[0]), Vector2(0, roundf(-drawn_h * float(gw[1]) - (7.0 * cell / size if fly else 0.0))), float(gw[2]), Color(String(gw[3])) if String(gw[3]) != "" else Color(0, 0, 0, 0))
	if int(inst.v) >= 1 and not is_foe and not spar:                 # 0.64.0: a rarer form stands in a soft pool of light in its rarity's color
		aura = DB.aura_sprite(DB.AURA_COL[inst.v], radius * 4.2 + 16.0, radius * 2.1 + 9.0); aura.position = Vector2(0, 1); add_child(aura)
		if int(inst.v) < 4 and not inst.mods.has("radiant"):          # and it is a small light of its own after dark (the Mythic's is brighter: below)
			var al: PointLight2D = world._light(Vector2.ZERO, 0.42 + radius / 30.0, DB.AURA_COL[inst.v]); al.get_parent().remove_child(al); add_child(al); al.position = Vector2(0, -2); al.energy *= 0.6
	if inst.mods.has("radiant") or inst.v == 4:
		glow = world._light(Vector2.ZERO, 0.8 + radius / 12.0, DB.RARITY_COL[inst.v].lightened(0.4)); glow.get_parent().remove_child(glow); add_child(glow); glow.position = Vector2(0, -radius); glow.z_index = 40
	face = 1.0 if randf() < 0.5 else -1.0; t = randf_range(0.5, 2.5); _frame(0)
	if not is_foe: G.mark_seen(inst.sp, inst.v)

# ---- 1.13.2: acting out a leap, a fall and a landing ----
## Creatures with a sheet of their own for it (assets/creatures/<id>_act.png, ACT_CELL a frame, a row a form: art232_king.py) are drawn from that while
## they act. Everyone else still goes up, comes down and sinks out of sight. Each game plays it on its own clock: only the name of it is sent.
const ACT_CELL := 208
const ACTS := {"crouch": [[0, 0.09], [1, 99.0]], "loom": [[10, 0.12], [8, 0.6], [2, 99.0]], "spring": [[2, 0.09], [3, 99.0]], "drop": [[5, 99.0]], "bound": [[6, 0.08], [7, 0.05], [9, 0.07], [1, 0.12]],
	"splat": [[6, 0.12], [7, 0.09], [8, 0.10], [9, 0.10], [10, 0.10]], "rise": [[6, 0.10], [7, 0.12], [1, 0.12], [9, 0.10], [8, 0.12], [10, 0.12]]}
const LIFTS := ["spring", "drop", "hop"]          # off the ground
const SEEN := ["spring", "drop", "under", "out"]  # out of reach, but still to be seen
var act := ""; var act_t := 0.0; var act_d := 0.0; var act_h := 0.0
var act_tex: Texture2D = null; var own_tex: Texture2D = null; var shade_k := 1.0
## 1.18.0: the lords' own acts (data/boss_acts.json, painted by art_src/art281_lords.py): each has its pictures from the side (s), coming (f) and going (b),
## and a time for each (t), a speed to go round them at (loop), or neither: then they are spread over as long as it lasts. A sheet of these is a grid.
var acts := {}
static var _all_acts := {}
static func acts_of(id: String) -> Dictionary:
	if _all_acts.is_empty(): var q = JSON.parse_string(FileAccess.get_file_as_string("res://data/boss_acts.json")); _all_acts = q if q is Dictionary else {"": {}}
	return _all_acts.get(id, {})
func own_act(nm: String) -> Dictionary: return (acts.acts as Dictionary).get(nm, {}) if not acts.is_empty() else {}
func act_for(move: String, part: String) -> String:
	## Which act goes with this part of a move: w drawing back, h striking, l while it goes on, r running, s a cry.
	if acts.is_empty(): return ""
	var M: Dictionary = acts.moves; var own: Dictionary = M.get(move, {}); return String(own.get(part, (M.get("*", {}) as Dictionary).get(part, "")))
func knows_act(nm: String) -> bool: return nm in ACTS or nm in ["", "hop", "aloft", "under", "out"] or not own_act(nm).is_empty()
func perform(nm: String, secs := 0.0, high := 0.0) -> void:
	if act in LIFTS and not (nm in LIFTS): spr.position.y = 0.0
	act = nm; act_t = 0.0; act_d = secs; act_h = high
	if nm != "" and own_tex == null:
		own_tex = spr.texture; var file := "res://assets/creatures/%s_act.png" % String(inst.get("art", inst.sp))
		if ResourceLoader.exists(file) and is_equal_approx(base_scale, 1.0): act_tex = load(file)
func act_lift() -> float:
	## How high it is off the ground just now, for what it is acting out: quick away, and faster and faster down.
	var k := clampf(act_t / maxf(0.01, act_d), 0.0, 1.0)
	if act_tex != null and act != "drop": var held := minf(0.09 / maxf(0.01, act_d), 0.4); k = maxf(0.0, (k - held) / (1.0 - held))      # it pulls itself up off the ground before it leaves it
	return -act_h * (sin(k * PI * 0.5) if act == "spring" else ((1.0 - pow(k, 1.8)) if act == "drop" else sin(k * PI)))
func seen() -> bool: return away_t <= 0.0 or act in SEEN
## 1.23.0: its body as it is drawn now (HurtShape), worked out once for each place and picture it is in.
var _hurt := []; var _hurt_b := Rect2(); var _hurt_k := []
func hurt() -> Array:
	var k := [position, spr.region_rect, spr.offset, spr.position, spr.flip_h, spr.texture] if spr != null else []
	if _hurt.is_empty() or k != _hurt_k:
		_hurt_k = k; _hurt = HurtShape.bars(self); _hurt_b = _hurt[0]
		for q in _hurt: _hurt_b = _hurt_b.merge(q)
	return _hurt
var heard := [0, 0, 0]          # 1.23.0: which blow of its own it has been heard making ready, and whether its cue and its stroke have sounded (FoeVoice)
func hurt_box() -> Rect2: hurt(); return _hurt_b
func mid() -> Vector2: return HurtShape.mid(self)
func _act_frame() -> int:
	if not acts.is_empty():
		var A := own_act(act)
		if A.is_empty(): return -1
		var L: Array = A.get("sfb"[clampi(view, 0, 2)], A.get("s", [])); var n := L.size(); var kk := 1.0 if act_d <= 0.0 else act_t / act_d
		if A.has("loop"): return int(L[int(act_t * float(A.loop)) % n]) if act_d <= 0.0 or act_t < act_d else -1
		if act == "hop":
			var cuts: Array = [0.16, 0.44, 0.66] if n == 4 else ([0.16, 0.58] if n == 3 else [0.5]); var i := 0
			while i < cuts.size() and i < n - 1 and kk >= float(cuts[i]): i += 1
			return int(L[i])
		if A.has("t"):
			var S: Array = A.get("s", L); var u := 0.0                  # its times are those of the pictures from the side: as many as there are of the others are spread over the same
			for i in S.size():
				u += float(A.t[mini(i, (A.t as Array).size() - 1)])
				if act_t < u: return int(L[mini(n - 1, int(i * n / float(S.size())))])
			return -1
		if kk >= 1.0: return int(L[n - 1]) if A.has("hold") else -1
		return int(L[mini(n - 1, int(kk * n))])
	if act == "hop": var k := act_t / maxf(0.01, act_d); return 2 if act_t < minf(0.09, act_d * 0.4) else (3 if k < 0.42 else (4 if k < 0.62 else 5))
	var at := 0.0
	for s in ACTS.get(act, []):
		at += float(s[1])
		if act_t < at: return int(s[0])
	return -1
func _act_look(dt: float) -> void:
	## After the frame it would be in otherwise: the one it is acting, how high it is, how much of it is above the ground, and how big its shadow is.
	if own_tex == null: return
	act_t += dt; var f := _act_frame()
	if act != "" and f < 0 and (not own_act(act).is_empty() if not acts.is_empty() else ACTS.has(act)): perform("")
	if f >= 0 and act_tex != null:
		var cols: int = int(acts.get("cols", 0)); var row := int(inst.get("look", inst.v))
		spr.texture = act_tex; spr.region_rect = Rect2(f * ACT_CELL, row * ACT_CELL, ACT_CELL, ACT_CELL) if cols == 0 else Rect2(f % cols * ACT_CELL, f / cols * ACT_CELL, ACT_CELL, ACT_CELL)
		spr.offset.y = -ACT_CELL / 2.0 + 3.0; spr.flip_h = face < 0.0 and (view == 0 or acts.is_empty() or not own_act(act).has("sfb"[clampi(view, 0, 2)]))
	if act in LIFTS: spr.position.y = roundf(act_lift())
	elif act in ["under", "out"]:                                        # into the ground, or up out of it: what is below the line of the ground is not drawn
		var k := clampf(act_t / maxf(0.01, act_d), 0.0, 1.0); var n := 2.0 * roundf(drawn_h * (k if act == "under" else 1.0 - k) * 0.5)
		spr.region_rect.size.y -= n; spr.offset.y += n * 0.5
		if act == "out" and k >= 1.0: perform("")
	var want := 0.7 if act == "aloft" else (clampf(1.0 + spr.position.y / 400.0, 0.7, 1.0) if act in LIFTS else (1.3 if acts.is_empty() and (f == 6 or f == 7) else 1.0))
	if absf(want - shade_k) > 0.06 or (want == 1.0 and shade_k != 1.0): shade_k = want; var q := foot_shadow(radius * want); shadow.texture = q.texture; shadow.offset = q.offset; q.free()
	shadow.visible = seen() and act != "under" or act == "aloft"           # gone up out of sight: only its shadow is left, hunting over the ground

## 1.17.0: the walk, by what it shows: a sheet of 21 columns has a picture between each two steps (15 to 18 from the side, 19 coming, 20 going), so
## it walks on eight pictures from the side and four from the front, in the same time as before. A boss's sheet has the fifteen.
var smooth := false
var blows := false               # and 25 columns: a blow drawn back and landed as it looks from the front (21, 22) and from behind (23, 24)
const STEPS := [[2, 15, 3, 16, 4, 17, 5, 18], [11, 19, 12, 19], [13, 20, 14, 20]]
func step_of(way: int, k: float) -> int:
	if smooth: return STEPS[way][posmod(int(floorf(k * 2.0)), STEPS[way].size())]      # (k may run backward: a step back)
	return 2 + posmod(int(floorf(k)), 4) if way == 0 else 9 + way * 2 + posmod(int(floorf(k)), 2)

func way_to(d: Vector2) -> int:
	## Which side of it shows when it strikes that way: 0 its side, 1 its front, 2 its back. One with no picture of that keeps to its side.
	return 0 if not blows or absf(d.y) <= absf(d.x) * 1.35 else (1 if d.y > 0.0 else 2)
## 1.22.0: an enemy turns only for what lasts. It used to be turned round by every little step, and coming round you, or keeping its distance, it could face
## left and right by turns many times a second. Close to you it keeps its eyes on you, whichever way it steps; the ones that prowl look where they go.
const PROWLS := ["quad", "serpent", "bird"]
var turn_t := 0.0              # it has wanted to face another way for this long
var gait := Vector2.ZERO       # how it is really moving: it takes a moment to get going, to stop and to turn
var backs := false             # stepping back: its legs go the other way round
func _turn(d: Vector2, dt: float, at_once := false) -> void:
	if d.length() < 0.5: return
	var n := d.normalized(); var v := 0; var f := face
	if absf(n.y) > absf(n.x) * (1.1 if view != 0 else 1.6): v = 1 if n.y > 0.0 else 2      # (it takes more to turn it than to keep it as it is)
	if v != 0 and state == S_WINDUP and not blows: v = 0
	if absf(n.x) > 0.16: f = signf(n.x)
	if v == view and f == face: turn_t = 0.0; return
	turn_t += dt
	if at_once or turn_t >= 0.1: face = f; view = v; turn_t = 0.0
func _stand() -> int: return 9 + view * 2 if not smooth or String(sp.plan) == "serpent" else 18 + view      # seen from the front or from behind

func _frame(f: int) -> void:
	if own_tex != null and spr.texture != own_tex: spr.texture = own_tex
	spr.region_rect = Rect2(f * cell, int(inst.get("look", inst.v)) * cell, cell, cell)      # an island's boss is always drawn in its own colours, whatever its strength

const SIZED := {"giant": 1.3, "runt": 0.78, "alpha": 1.755}
## 0.92.0 (cr1): creatures whose drawing burns or glows: [Lighting kind, how far up its drawn height the light sits, reach, colour ("" = the kind's)].
## Any species can be added here (other regions too): the Grave Wisp is a pale ghost light; tune its colour to its sheet.
const GLOWS := {"boss_hollow_stag": ["magic", 0.5, 1.1, "8ae6a0"], "boss_autumn": ["torch", 0.78, 1.1, ""], "foe_gourd": ["candle", 0.5, 0.9, ""], "foe_stump": ["magic", 0.55, 0.5, "a0f0a0"],
	"foe_gravewisp": ["magic", 0.5, 0.8, "7beed9"], "lantern_jelly": ["candle", 0.4, 1.0, "ffd870"], "glow_capling": ["glowshroom", 0.65, 0.8, ""], "elder_morel": ["glowshroom", 0.85, 0.8, ""], "boss_fungal": ["glowshroom", 0.85, 1.2, ""], "rot_toad": ["glowshroom", 0.4, 0.5, ""], "foe_moldcrawler": ["glowshroom", 0.8, 0.4, ""], "foe_sporehulk": ["glowshroom", 0.7, 0.6, ""], "foe_bogwitch": ["magic", 0.85, 0.5, "a0f0a0"], "foe_mire_seer": ["magic", 0.85, 0.5, "7ae8d8"], "foe_sporepriest": ["magic", 0.8, 0.5, "8ae6d0"], "foe_mold_mother": ["magic", 0.8, 0.5, "8ae6d0"], "boss_coast": ["magic", 0.3, 0.9, "f0e8ff"], "magma_slime": ["lava", 0.45, 0.6, ""], "lava_golem": ["lava", 0.55, 0.9, ""], "ember_drake": ["lava", 0.4, 0.7, ""], "furnace_beetle": ["lava", 0.35, 0.6, ""], "foe_magmahound": ["lava", 0.5, 0.8, ""], "foe_slaggolem": ["lava", 0.5, 0.8, ""], "cinder_imp": ["candle", 0.4, 0.8, ""], "foe_cultist": ["torch", 0.6, 0.6, ""], "foe_pyre_priest": ["torch", 0.8, 0.7, ""], "boss_volcanic": ["lava", 0.35, 1.2, ""], "crystal_golem": ["crystal", 0.75, 0.8, ""], "glimmer_wisp": ["magic", 0.5, 0.7, "f0b8ff"], "foe_prismeye": ["crystal", 0.5, 0.7, "8af0e8"], "foe_cutter": ["candle", 0.9, 0.6, "8af0e8"], "boss_crystal": ["crystal", 0.85, 1.1, ""], "rime_wisp": ["crystal", 0.5, 0.6, "d8f4ff"], "foe_chillwraith": ["magic", 0.6, 0.6, "a8e8f0"], "boss_tundra": ["magic", 0.45, 1.0, "ff6a5a"], "gloom_slime": ["crystal", 0.45, 0.6, ""], "candle_wisp": ["candle", 0.8, 0.9, ""], "boss_iron_warden": ["magic", 0.55, 0.9, "8ab8ff"], "boss_wyrm": ["lava", 0.3, 1.2, ""], "boss_lich_owl": ["magic", 0.75, 0.9, "c8e8ff"], "boss_final": ["magic", 0.55, 1.0, "ffd75e"]}
static var _shadows := {}
static func sheet_for(id: String, sc: float, size: int) -> Array:
	## 0.92.0: [texture, frame size, scale] to draw creature id at size factor sc. A giant (1.3), a runt (0.78) and an alpha (a giant made a
	## boss, 1.3 x 1.35) have sheets of their own, assets/creatures/sized/<id>_<giant|runt|alpha>.png, drawn at that size (15 frames a row,
	## each about S x k px, feet on the third row from the bottom), and are shown at 1:1. A factor within a tenth of one of those uses it.
	## A species whose sized sheet is not drawn yet is still scaled the old way (scale != 1): that is the only scaling left.
	var plain := DB.t("creatures/" + id)
	if is_equal_approx(sc, 1.0): return [plain, size, 1.0]
	for n in SIZED:
		if absf(log(sc / float(SIZED[n]))) < 0.1 and ResourceLoader.exists("res://assets/creatures/sized/%s_%s.png" % [id, n]):
			var tex := DB.t("creatures/sized/%s_%s" % [id, n]); return [tex, DB.cell(tex), 1.0]
	return [plain, size, sc]
static func foot_shadow(r: float) -> Sprite2D:
	## 0.92.0: the contact shadow under a creature (ART_GUIDE 5): an ellipse about as wide as the old one, a third as tall, shadow #1a1424 at
	## 0.36 with a rim at half that, at the guide's sizes (16 x 5 under a 32 px creature, 64 x 16 under a big boss), made once per size.
	var sizes := [[8, 3], [12, 4], [16, 5], [20, 6], [24, 7], [32, 9], [40, 11], [48, 13], [64, 16]]; var best: Array = sizes[0]
	for z in sizes:
		if absf(z[0] - r * 3.33) < absf(best[0] - r * 3.33): best = z
	var w: int = best[0]; var h: int = best[1]
	if not _shadows.has(w):
		var img := Image.create(w, h, false, Image.FORMAT_RGBA8); var ins := func(x: int, y: int) -> bool: return x >= 0 and y >= 0 and x < w and y < h and pow((x + 0.5 - w / 2.0) / (w / 2.0), 2) + pow((y + 0.5 - h / 2.0) / (h / 2.0), 2) <= 1.0
		for y in h:
			for x in w:
				if ins.call(x, y): img.set_pixel(x, y, Color(Color("1a1424"), 0.18 if not (ins.call(x - 1, y) and ins.call(x + 1, y) and ins.call(x, y - 1) and ins.call(x, y + 1)) else 0.36))
		_shadows[w] = ImageTexture.create_from_image(img)
	var s := Sprite2D.new(); s.texture = _shadows[w]; s.centered = false; s.offset = Vector2(-w / 2, -h / 2); return s

var guard_tex: Array = []        # 1.18.1: [its sheet, the one with its guard broken]
var drawn_as := 1.0              # how much larger or smaller than its kind it is drawn
func _show_guard() -> void:
	if guard_tex.is_empty(): guard_tex = [spr.texture, sheet_for(String(inst.sp) + "_open", drawn_as, int(sp.size))[0]]
	var tx: Texture2D = guard_tex[1 if habit.broken > 0.0 else 0]
	if spr.texture != tx: spr.texture = tx

func hostile() -> bool: return temper == "hostile" or aggro

func _physics_process(dt: float) -> void:
	var was_src := Sfx.src; Sfx.src = global_position      # what it sounds like depends on how far off it is (Sfx.src)
	if puppet or not Net.on: _live(dt)
	else: var from := position; Net.air_on(Net.WORLD); _live(dt); Net.air_off(); went = (position - from) / maxf(dt, 0.001)      # 1.9.0: whatever it does is seen and heard in every game here
	Sfx.src = was_src
const STAYS := ["pool", "surge", "beam", "drag", "gale", "post", "ringline"]
var fight: BossFight = null      # 1.7.0: a boss whose fight is written by hand (BossFight): it decides everything it does
var on_break := Callable()       # for a thing of a boss's: what happens when it is broken
func _status(e: Dictionary) -> Dictionary:
	var out := {}
	for k in ["slow", "net", "pull"]:
		if e.has(k): out[k] = float(e[k])
	return out
func _goes_off(e: Dictionary) -> void:
	## 1.7.0: a lane, a wedge or the whole ground but for a few places goes off, all along itself.
	var hit_all := func(test: Callable) -> void:
		for pv in world.players_here():
			if pv.dead or not test.call(pv.position): continue
			if fight != null and e.get("block", false) and fight.covered(e.pos, pv.position): continue
			Net.shape = e; var dodged: bool = pv.take_hit(atk * float(e.get("mult", 1.1)), e.pos, self, _status(e)); Net.shape = {}
			if e.has("push") and not dodged and "knock" in pv: pv.knock = (e.dir if e.has("dir") else (pv.position - e.pos).normalized()) * float(e.push)
	var el := String(e.get("el", sp.element)); Sfx.play(FoeVoice.blast(el), 0.5); world.shake = maxf(world.shake, 2.0)
	match String(e.kind):
		"line":
			var n := maxi(1, int(float(e.len) / 30.0))
			if not e.get("dry", false):
				for i in n: FxSheet.blast(world, e.pos + e.dir * (i + 0.5) * float(e.len) / n, clampf(float(e.w) + 2.0, 9.0, 23.0), el)
			hit_all.call(func(q: Vector2) -> bool: var r: Vector2 = q - e.pos; var a := r.dot(e.dir); return a > -4.0 and a < float(e.len) + 4.0 and absf(r.dot((e.dir as Vector2).orthogonal())) < float(e.w) + 4.0)
		"cone":
			if e.get("blade", false): FxSheet.blow(world, "slash", e.pos + Vector2(0, -radius * 0.5) + e.dir * minf(24.0, float(e.r) * 0.4), e.dir, el, true)
			else:
				for ring in 3:
					for i in ring + 1:
						var a := (float(i) - ring * 0.5) * float(e.half) * 0.8; FxSheet.blast(world, e.pos + (e.dir as Vector2).rotated(a) * float(e.r) * (0.3 + 0.28 * ring), 18.0, el)
			hit_all.call(func(q: Vector2) -> bool: var r: Vector2 = q - e.pos; return r.length() < float(e.r) + 4.0 and (r.length() < 9.0 or absf((e.dir as Vector2).angle_to(r)) < float(e.half) + 0.06))
		"safe":
			var c0: Vector2 = e.pos; world.shake = maxf(world.shake, 6.0)
			for i in 22:
				var q := c0 + Vector2.RIGHT.rotated(i * 2.4) * Vector2(float(e.rx), float(e.ry)) * sqrt((i + 0.5) / 22.0) * 0.95
				if (e.spots as Array).all(func(s): return q.distance_to(s) > float(e.r) + 12.0): FxSheet.blast(world, q, 23.0, el)
			hit_all.call(func(q: Vector2) -> bool: return (e.spots as Array).all(func(s): return q.distance_to(s) > float(e.r) + 2.0))

func _ground_goes(e: Dictionary) -> void:
	## 1.7.0: the ground going off, as its element does it: fire erupts, ice drives up crystals, brambles whip out, lightning comes down (FxSheet.blast).
	## A band (r0 to r) goes off along its middle, so what is safe looks safe.
	var r := float(e.r); var r0 := float(e.get("r0", 0.0)); var small := not is_boss      # 1.22.0: an ordinary enemy's throws up less: what comes next has to be seen through it
	var el: String = fight.strikes_as if fight != null and fight.strikes_as != "" else String(sp.element)
	var was_src := Sfx.src; Sfx.src = e.pos; Sfx.play(FoeVoice.blast(el), 0.42 if small else 0.32, 0.09); Sfx.src = was_src      # 1.23.0: heard as well as seen (it went off in silence)
	if r0 <= 0.0: FxSheet.blast(world, e.pos, r if not small or r < 32.0 else r * 0.72, el); return
	var mid := (r + r0) * 0.5; var n := clampi(int(TAU * mid / (40.0 if not small else 62.0)), 6, 16); var here: Vector2 = world.player.position if world.player != null else e.pos
	for i in n:
		var at: Vector2 = e.pos + Vector2.RIGHT.rotated(i * TAU / n) * mid
		if at.distance_to(here) < 360.0: FxSheet.blast(world, at, minf(24.0 if not small else 13.0, (r - r0) * 0.5), el)

func blow_kind() -> String:
	## How this one strikes with its body: jaws, claws, a sting, a blade, a fist.
	if atk_kind == "sting" or String(inst.sp) in THRUSTS: return "stab"
	match String(sp.plan):
		"quad", "frog", "seal", "serpent": return "bite" if atk_kind != "sweep" else "claw"
		"bird", "biped", "crab": return "claw"
		"bug": return "stab"
		"golem": return "fist"
		"blob": return "splat"
		"shroom", "floater": return "fist"
	return "slash"

func _tick_extra(dt: float) -> void:
	## The warnings laid on the ground count down and go off, each in its turn.
	for e in extra.duplicate():
		if String(e.kind) in STAYS: continue                             # 1.7.0: what lies there and stays is run by the fight (BossFight._ground)
		if float(e.get("wait", 0.0)) > 0.0: e["wait"] = float(e.wait) - dt; continue      # not yet: this one shows once the one before it has gone off
		e.t += dt / float(e.dur)
		if e.t >= 1.0:
			extra.erase(e)
			if e.has("cb"): (e.cb as Callable).call(e)
			if e.kind == "cone" or e.kind == "safe" or e.get("hit", false): _goes_off(e)
			elif e.kind == "circle":
				_ground_goes(e)
				for pv in world.players_here():                             # everyone standing in it
					if pv.position.distance_to(e.pos) < float(e.r) + 3.0 and pv.position.distance_to(e.pos) > float(e.get("r0", 0.0)) - 2.0:
						if fight != null and e.get("block", false) and fight.covered(e.pos, pv.position): continue
						Net.shape = e; var dodged: bool = pv.take_hit(atk * float(e.get("mult", 1.1)), e.pos, self, _status(e)); Net.shape = {}
						if e.has("push") and not dodged and "knock" in pv: pv.knock = (pv.position - e.pos).normalized() * float(e.push)
				if int(e.get("linger", 0)) > 0: extra.append({"kind": "circle", "pos": e.pos, "r": e.r, "t": 0.0, "dur": 0.9, "mult": float(e.get("mult", 1.0)) * 0.8, "linger": int(e.linger) - 1})      # a cloud that hangs: it goes off again
			else:
				for i in 5: _shoot(e.dir, 190.0 + i * 26.0, 0.7, String(e.get("by", "lines")))      # 0.88.0: drawn as the move that laid the line fires ("by": the Tide Mother's waves are water)
# ---- 0.70.0: a boss's kit (DB.BOSS_KIT) ----
var habit: FoeHabit = null     # 1.8.0: how it fights besides its blows (FoeHabit)
var linked: Creature = null    # and who is keeping it from harm
var away_t := 0.0              # off the field: it cannot be seen or hurt, and the ground attacks for it
var away_cd := 12.0            # until it next leaves
var away_n := 0.0              # until the next thing happens while it is away
var kids: Array = []           # what it split into
var wards: Array = []          # what stands round its ground for it
var wards_at := -1             # the phase its wards were last raised for
var raise_t := 6.0
var trail_at := Vector2.ZERO    # where it last set the ground alight
var air_t := 0.0
var boss_pool: Sprite2D = null
var kit_owner = null           # for a ward or a piece: the boss it belongs to
func _show_self(on: bool) -> void:
	## Off the field nothing of it is drawn: not its body, its shadow, the light under it or the light it gives. (The warnings on the ground are not its children: they stay.)
	if spr.visible == on: return
	for ch in get_children():
		if ch is Sprite2D or ch is PointLight2D: ch.visible = on
func warded() -> bool:
	for wd in wards:
		if is_instance_valid(wd) and wd.state != S_DEAD and String(wd.inst.get("ward", "")) == "shield": return true
	return false
func _leave(secs: float) -> void:
	away_t = secs; away_n = 0.9; tele = {}; state = S_CHASE; cd = 9.0; charge_left = 0.0; rush_left = 0; spin_left = 0
	world.puff(position + Vector2(0, -radius), 16, ELEM_COL[sp.element], 30.0, 0.6); world.fx("ring", 5, position, 0, ELEM_COL[sp.element], 18.0, 2.2); Sfx.play("dash", 0.6)
func _return_at(spot: Vector2) -> void:
	away_t = 0.0; position = spot if world.free_at(spot, radius) else position; state = S_RECOVER; t = 1.0; cd = 0.6; heavy = true
	_show_self(true)                                                   # seen the moment it surfaces, not a frame later
	extra.append({"kind": "circle", "pos": position, "r": 44.0 + radius, "t": 0.0, "dur": 0.85, "mult": 1.3}); world.shake = max(world.shake, 3.0); Sfx.play("boom", 0.6)
func _kit_tick(dt: float, pl) -> bool:
	## Runs a boss's kit. True while the boss is off the field (the rest of its thinking is skipped).
	var kit: Dictionary = DB.BOSS_KIT.get(inst.sp, {})
	if kit.is_empty() or state == S_DEAD or not is_boss: return false
	air_t -= dt
	if air_t <= 0.0 and away_t <= 0.0 and DB.BOSS_AIR.has(inst.sp):      # 0.72.0: what drifts off it as it stands, and the light it stands in, hotter as it is roused
		air_t = 0.22; world.fx("sparkle", 1, position + Vector2(randf_range(-radius, radius), randf_range(-radius * 1.6, 2.0)), 0, Color(String(DB.BOSS_AIR[inst.sp])), 10.0)
		if boss_pool != null: boss_pool.modulate = (Color(String(DB.BOSS_AIR[inst.sp])) if phase < 2 else (Color("ff9a4a") if phase == 2 else Color("ff5a4a"))); boss_pool.modulate.a = 0.55 + 0.15 * sin(anim * 3.0)
	if boss_pool == null and DB.BOSS_AIR.has(inst.sp):
		boss_pool = DB.aura_sprite(Color(String(DB.BOSS_AIR[inst.sp])), radius * 4.4 + 26.0, radius * 2.2 + 13.0); boss_pool.position = Vector2(0, 1); add_child(boss_pool)
		if DB.BOSS_SPEED.has(inst.sp): spd *= float(DB.BOSS_SPEED[inst.sp])
		if kit.get("rooted", false): spd = 0.0
		FxSheet.blast(world, position, 58.0, String(sp.element)); FxSheet.both(world, "wave_96", position, FxDraw.ground_ramp(world, position), {"wait": 0.12})      # and it arrives in rings of its own color
	_show_self(seen())
	match String(kit.mech):
		"away":
			if away_t > 0.0:
				away_t -= dt; away_n -= dt; _tick_extra(dt)
				if away_n <= 0.0 and away_t > 1.0:                        # the ground attacks for it: its own move, from a new place each time
					away_n = 1.5 - 0.15 * phase; position = pl.position + Vector2.RIGHT.rotated(randf() * TAU) * randf_range(70.0, 110.0)
					var sk := String(DB.BOSS_SIG[inst.sp][0]); _signature(sk if sk != "burrow" else "storm", pl, pl.position - position)
				if away_t <= 0.0: _return_at(pl.position + (pl.velocity * 0.4 if "velocity" in pl else Vector2.ZERO))
				return away_t > 0.0
			if aggro and state == S_CHASE and roar <= 0.0:
				away_cd -= dt
				if away_cd <= 0.0: away_cd = 22.0 - 3.0 * phase; _leave(4.0 + 0.8 * phase)
		"split":
			if away_t > 0.0:
				away_t -= dt; kids = kids.filter(func(k): return is_instance_valid(k) and k.state != S_DEAD)
				if kids.is_empty() or away_t <= 0.0:
					var mid := position
					if not kids.is_empty():                               # the ones left pull back into it, and each mends it
						hp = minf(max_hp, hp + max_hp * 0.05 * kids.size()); mid = Vector2.ZERO
						for k in kids: mid += k.position / kids.size(); world.puff(k.position, 8, ELEM_COL[sp.element], 14.0, 0.4); k.queue_free()
						kids.clear()
					_return_at(mid)
				return away_t > 0.0
		"blink":                                                       # the Harvest Warden: gone in leaves, and behind you with the scythe
			if aggro and state == S_CHASE and roar <= 0.0:
				away_cd -= dt
				if away_cd <= 0.0:
					away_cd = 7.5 - 1.2 * phase; var face_v: Vector2 = (pl.position - position).normalized()
					var spot = pl.position + face_v * (radius + 16.0)
					if world.free_at(spot, radius):
						world.puff(position + Vector2(0, -radius), 16, Color("ff9a3a"), 26.0, 0.6); position = spot; world.puff(position + Vector2(0, -radius), 16, Color("ffcf4a"), 26.0, 0.6); Sfx.play("dash", 0.5)
						force_kind = "sweep"; cd = 0.0; abil_cd = maxf(abil_cd, 1.2); _windup(pl.position - position)
		"storm":                                                       # the Storm Sentinel: the sky strikes at you on its own count
			if aggro and roar <= 0.0:
				away_cd -= dt
				if away_cd <= 0.0:
					away_cd = 5.5 - 0.9 * phase; var pv0: Vector2 = pl.velocity if "velocity" in pl else Vector2.ZERO
					for i in 2 + phase: extra.append({"kind": "circle", "pos": pl.position + pv0 * (0.35 * i) + Vector2(randf_range(-10, 10), randf_range(-10, 10)), "r": 19.0, "t": 0.0, "dur": 0.6, "wait": i * 0.3, "mult": 0.8})
		"trail":                                                       # the Cinder Tyrant: where it charges, the ground burns behind it
			if state == S_ATTACK and charge_left > 0.0 and position.distance_to(trail_at) > 15.0:
				trail_at = position; extra.append({"kind": "circle", "pos": position, "r": 15.0, "t": 0.0, "dur": 0.45, "mult": 0.6, "linger": 2})
		"wards":
			wards = wards.filter(func(k): return is_instance_valid(k) and k.state != S_DEAD)
			if aggro and wards_at < phase and roar <= 0.0:              # raised when the fight begins, and again each time it is roused
				wards_at = phase; var n := 2 + mini(phase, 2) - wards.size()
				for i in maxi(0, n):
					var wp := position + Vector2.RIGHT.rotated(i * TAU / maxf(1.0, n) + phase * 0.9) * 72.0
					if not world.free_at(wp, 7.0): wp = position + Vector2.RIGHT.rotated(i * TAU / maxf(1.0, n) + phase * 0.9 + 0.5) * 50.0
					var wd = world.spawn_creature({"sp": String(DB.BOSS_ADDS.get(inst.sp, inst.sp)), "v": 0, "mods": [], "lvl": int(inst.lvl), "ward": String(kit.ward), "prop": String(kit.prop)}, wp)
					wd.kit_owner = self; wd.max_hp = max_hp * 0.045; wd.hp = wd.max_hp; wards.append(wd); world.fx("ring", 5, wp, 0, ELEM_COL[sp.element], 16.0, 1.4)
			if String(kit.ward) == "mend" and not wards.is_empty(): hp = minf(max_hp, hp + max_hp * 0.008 * wards.size() * dt)
			if String(kit.ward) == "raise" and not wards.is_empty() and aggro:
				raise_t -= dt
				if raise_t <= 0.0 and world.creatures.size() < 10:
					raise_t = 7.0; var from = wards[randi() % wards.size()]
					var c3 = world.spawn_creature(G.make_inst(String(DB.BOSS_ADDS.get(inst.sp, inst.sp)), maxi(1, int(inst.lvl) - 2), 1.0), from.position + Vector2(0, 14)); c3.aggro = true; world.puff(from.position, 8, ELEM_COL[sp.element], 14.0, 0.4)
	return false
func _split(ph: int) -> void:
	## Roused: it breaks into smaller ones (three, then four) and is gone until they are dead or twenty seconds have passed.
	var add := String(DB.BOSS_ADDS.get(inst.sp, inst.sp)); kids.clear(); extra.clear()
	for i in ph + 1:
		var kp := position + Vector2.RIGHT.rotated(i * TAU / float(ph + 1)) * (radius + 30.0)
		var k = world.spawn_creature({"sp": add, "v": 1, "mods": ["giant"], "lvl": int(inst.lvl)}, kp if world.free_at(kp, 8.0) else position)
		k.aggro = true; k.kit_owner = self; k.max_hp = max_hp * 0.05; k.hp = k.max_hp; kids.append(k)
	_leave(20.0)
func _ward_look() -> void:
	if not has_meta("ward_look"):                                 # it looks like what it is: a stone, a totem, a crystal, with its kind's light under it
		set_meta("ward_look", true); spr.visible = false; spd = 0.0; temper = "passive"; aggro = false
		var wt: Texture2D = DB.prop_tex(String(inst.get("prop", "standing_stone"))); var ws := Sprite2D.new(); ws.texture = wt; ws.offset = Vector2(0, -wt.get_height() * 0.5 + 3.0); add_child(ws); radius = 8.0
		var wc: Color = {"shield": Color("7ac8ff"), "mend": Color("8af0a0"), "raise": Color("d8b0ff")}.get(String(inst.ward), Color.WHITE)
		var wa := DB.aura_sprite(wc, 40.0, 20.0); wa.position = Vector2(0, 1); add_child(wa); set_meta("ward_spr", ws)
	if has_meta("ward_spr"): (get_meta("ward_spr") as Sprite2D).modulate = Color(3, 3, 3) if flash > 0.0 else Color.WHITE
func _watch(f: BossFight, dt: float) -> void:
	## 1.7.0: a boss's fight is between it and you. Everyone else who lives there gets out of the ring and stands round it, watching.
	aggro = false; tele = {}; extra.clear(); flash = maxf(0.0, flash - dt); show_bar = 0.0; anim += dt; horn_t = 0.0; kv = Vector2.ZERO; var moving := false; var o := position - f.home
	if not f.inside(position, 1.16):
		state = S_IDLE; face = -1.0 if o.x > 0.0 else 1.0; view = (2 if o.y > 0.0 else 1) if absf(o.y) > absf(o.x) else 0
	else:
		var before := position; state = S_WANDER; position = world.slide(position, (o.normalized() if o.length() > 1.0 else Vector2.DOWN) * 130.0 * dt, 4.0, fly); moving = true
		if position.distance_to(before) < 20.0 * dt: position += (o.normalized() if o.length() > 1.0 else Vector2.DOWN) * 130.0 * dt      # over whatever is in the way
	_look(dt, moving); queue_redraw()
func _live(dt: float) -> void:
	if world.freeze > 0.0 or (world.hud.window_open() and not Net.on): return
	if inst.has("ward"): _ward_look()
	if puppet: _puppet(dt); return
	if inst.has("ward"):                                             # a ward does nothing but stand, and be broken
		flash = max(0.0, flash - dt); show_bar = 3.0; anim += dt; queue_redraw()
		if kit_owner == null or not is_instance_valid(kit_owner) or kit_owner.state == S_DEAD: _die_now(); queue_free()
		return
	if fight == null and world.boss != null and is_instance_valid(world.boss) and world.boss.fight != null and world.boss.fight.on and kit_owner != world.boss and state != S_DEAD and position.distance_to(world.boss.fight.home) < 460.0:
		_watch(world.boss.fight, dt); return
	if is_boss and fight == null and _kit_tick(dt, whom()): return
	var pl = _after(dt); var to: Vector2 = pl.position - position; var d := to.length()
	flash = max(0.0, flash - dt); show_bar = max(0.0, show_bar - dt); stagger_cd = max(0.0, stagger_cd - dt); cd = max(0.0, cd - dt); t -= dt; anim += dt
	if aggro: abil_cd = max(0.0, abil_cd - dt)
	open_t = max(0.0, open_t - dt)
	hasten_t = max(0.0, hasten_t - dt)
	if hit_run > 0:
		hit_gap += dt
		if hit_gap > 4.0: hit_run = 0
	roar = max(0.0, roar - dt)
	if winded > 0.0: winded = max(0.0, winded - dt); queue_redraw()
	var move := Vector2.ZERO; var sp_mult := (0.55 if weak else 1.0) * (0.55 if chill > 0.0 else 1.0)
	chill = max(0.0, chill - dt); mark_t = max(0.0, mark_t - dt); blind = max(0.0, blind - dt)
	if hasten_t > 0.0: sp_mult *= 1.2                                 # 1.22.0: rallied, it is quicker on its feet and waits less between blows. It warns you as long as ever
	if root > 0.0: root = max(0.0, root - dt); sp_mult = 0.0
	if away_t > 50.0 and not is_boss and state != S_WINDUP: away_t = 0.0; perform(""); _show_self(true)      # (broken off in the middle of an ambush: it is here again)
	if pull_t > 0.0 and state != S_DEAD:
		pull_t -= dt; position = world.slide(position, (pull_to - position) * minf(1.0, dt * 16.0), radius * 0.6); kv = Vector2.ZERO
	if venom > 0.0 and state != S_DEAD:
		venom -= dt; venom_tick -= dt
		if venom_tick <= 0.0:
			venom_tick = 1.0; hp -= venom_dmg; world.number(position + Vector2(0, -radius), str(int(max(1.0, venom_dmg))), Color("9ae06a")); show_bar = 3.0; world.puff(position + Vector2(0, -radius), 3, Color("7ac84a"), 8.0, 0.4)
			if fight != null and fight.phase - 1 < fight.cuts.size(): hp = maxf(hp, max_hp * float(fight.cuts[fight.phase - 1]))
			if hp <= 0.0 and not spar: _die(); return
	if burn > 0.0 and state != S_DEAD:
		burn -= dt; burn_tick -= dt
		if burn_tick <= 0.0:
			burn_tick = 0.5; hp -= burn_dmg; world.number(position + Vector2(0, -radius), str(int(max(1.0, burn_dmg))), Color("ff8a2a")); show_bar = 3.0
			if fight != null and fight.phase - 1 < fight.cuts.size(): hp = maxf(hp, max_hp * float(fight.cuts[fight.phase - 1]))
			if hp <= 0.0 and not spar: _die(); return
	_tick_extra(dt)
	if fight != null:                                                 # 1.7.0: written by hand: the fight does the rest
		fight.tick(dt); return
	if lurk and state != S_DEAD:                                     # 1.1.0: lying in the grass
		if aggro: _spring(pl)                                         # struck, or its party was roused: up it comes
		elif lurk_t > 0.0:
			lurk_t -= dt
			if lurk_t <= 0.0: _spring(pl)
		elif not pl.dead and d < LURK_NEAR:
			lurk_t = 0.6 if d > 26.0 else 0.25; Sfx.play("rustle", 0.8)
			if lurk_grass != null and is_instance_valid(lurk_grass): lurk_grass.shake(0.7)
		if lurk: return
	if horn_t > 0.0 and state != S_DEAD:                              # 1.1.0: the lookout is blowing its horn: it stands and does nothing else
		horn_t -= dt; face = 1.0 if to.x > 0.0 else -1.0; queue_redraw(); _look(dt, false)
		if horn_t <= 0.0: horned = true; world.alarm(self); state = S_CHASE; cd = 0.6
		return
	if habit != null and state != S_DEAD and habit.tick(dt, pl, to, d): return
	var hunting := false
	if sated > 0.0: sated -= dt
	if is_foe and not aggro and not resident and sated <= 0.0 and state in [S_IDLE, S_WANDER]:        # left alone, an enemy does what it came for: it hunts
		hunt_t -= dt; prey_cd = max(0.0, prey_cd - dt)
		if hunt_t <= 0.0: hunt_t = 1.4; prey = _find_prey()
		if prey != null and is_instance_valid(prey) and prey.state != S_DEAD:
			var tp: Vector2 = prey.position - position; hunting = true
			if tp.length() > radius + prey.radius + 7.0: goal = prey.position; state = S_WANDER; t = 1.0
			elif prey_cd <= 0.0: prey_cd = 1.1; strike_t = 0.3; face = signf(tp.x) if absf(tp.x) > 1.0 else face; FxSheet.blow(world, blow_kind(), position + Vector2(0, -radius * 0.6) + tp.normalized() * 10.0, tp.normalized(), ""); prey.mauled(atk * 1.6, self)
		else: prey = null
	var hurry := false
	if not aggro and not hunting and state in [S_IDLE, S_WANDER]:      # 1.1.0: on patrol
		if not route.is_empty():
			if position.distance_to(route[route_i]) < 12.0: route_i = (route_i + 1) % route.size()
			goal = route[route_i]; state = S_WANDER; t = 2.0
		elif lead != null and is_instance_valid(lead) and lead.state != S_DEAD and not lead.aggro:
			var spot: Vector2 = lead.position + Vector2(form_off.x * -lead.face, form_off.y)
			if position.distance_to(spot) > 9.0: goal = spot; state = S_WANDER; t = 1.0; hurry = position.distance_to(spot) > 22.0
			elif state == S_WANDER: state = S_IDLE; t = 0.4
	match state:
		S_IDLE:
			if t <= 0.0:
				if roam < 4.0: t = randf_range(2.0, 4.0); face = -face if randf() < 0.4 else face      # a sentry keeps its post, looking one way and the other
				elif resident and position.distance_to(home) > roam + 24.0: state = S_WANDER; goal = home; t = 4.0      # back home after a chase
				else: state = S_WANDER; goal = home + Vector2(randf_range(-roam, roam), randf_range(-roam, roam) * 0.7); t = randf_range(1.5, 3.5)
			_notice(d, pl)
		S_WANDER:
			var g := goal - position
			if g.length() < 6.0 or t <= 0.0: state = S_IDLE; t = randf_range(1.0, 3.0)
			else: move = g.normalized() * spd * (0.85 if hunting else (0.8 if hurry else 0.45))
			_notice(d, pl)
		S_CHASE:
			if pl.dead or d > 300.0: calm()
			elif not is_boss and show_bar <= 0.0 and world.safe_ground(position) and world.safe_ground(pl.position): turn_back()
			else:
				var want := _range(); var need := _room()                  # need: the room its next move wants (a thrown net, a charge)
				_take_place(dt, d)
				orbit_t -= dt
				if orbit_t <= 0.0: orbit_t = randf_range(1.6, 3.6); orbit = -orbit if randf() < 0.5 else orbit
				var backing: bool = need > 0.0 and d < need and back_t > 0.0 and cd <= 0.3
				if backing:                                                  # 0.66.0: too close for what it means to do: it backs off to make room, and that is your warning
					back_t -= dt; move = (-to.normalized() + to.orthogonal().normalized() * orbit * 0.35) * spd * 0.9
				elif _ranged() and d < want * 0.5: move = -to.normalized() * spd * 0.7
				elif cd > 0.0 and d < want + 26.0 and d > 1.0:               # 0.66.0: waiting for its next blow, or its turn, it does not stand and stare: it circles you
					var hold := want * (0.8 if _ranged() else 1.0) + (4.0 if _ranged() else 9.0)
					move = (to.orthogonal().normalized() * orbit * (0.3 if is_boss else 0.5) + to.normalized() * clampf((d - hold) / 14.0, -1.0, 1.0) * 0.5) * spd
				elif d > want: move = to.normalized() * spd
				var astray := 0.0                                          # how far round the hero it still has to go to its place
				if place and not is_boss and not _ranged() and d < 118.0:
					stand_t -= dt
					if stand_t <= 0.0: _pick_side(pl, minf(want, 60.0))
					elif cd > 0.25:                                            # waiting, it steps slowly round you, but not down to where it would hide you
						stand_a = wrapf(stand_a + orbit * 0.45 * dt, -PI, PI); var dn := angle_difference(PI * 0.5, stand_a); if absf(dn) < 0.7: orbit = 1.0 if dn > 0.0 else -1.0
					astray = angle_difference((-to).angle(), stand_a); var near := minf(want, 60.0) + (9.0 if cd > 0.0 else 0.0)
					if not backing and (absf(astray) > 0.12 or cd > 0.0): move = (Vector2(to.y, -to.x).normalized() * clampf(astray * 2.4, -0.9, 0.9) + to.normalized() * clampf((d - near) / 12.0, -0.8, 1.0)) * spd
				else: stand_t = 0.0
				if not place:                                              # 1.22.0: others have the floor: it keeps out, and goes round you
					var out := RING + float(get_instance_id() % 3) * 11.0; move = (to.orthogonal().normalized() * orbit * 0.42 + to.normalized() * clampf((d - out) / 16.0, -1.0, 0.95)) * spd
				elif habit != null and not backing: move = habit.steer(dt, move, pl, to, d, want)
				if not is_boss and d < 130.0 and (not place or _ranged()): move = (move + _spread(to) * spd * 0.8).limit_length(maxf(spd, move.length()))
				var hides: bool = absf(astray) > 0.5 and want < 60.0 and side_t < 1.1      # 1.22.0: it comes round to its place first: straight below you, or behind another, nobody would see it strike
				if not hides and place and not is_boss and not _ranged() and cd <= 0.0 and d <= want + 6.0 and side_t < 1.1 and _lapped(): hides = true; stand_t = minf(stand_t, 0.3)
				side_t = side_t + dt if hides and d < want + 16.0 else 0.0
				if d <= want + 6.0 and cd <= 0.0 and not backing and not hides and (place or want > 60.0) and (is_boss or world.in_sight(self)):
					if is_boss or world.attack_slot(self): _windup(to)
					else: cd = randf_range(0.15, 0.3)                     # others are already at you: it waits its turn
		S_WINDUP:
			if tele.is_empty(): state = S_CHASE; cd = 0.3
			else: _gather(dt, pl, to, d)
		S_ATTACK:
			if land_t > 0.0:                                          # 1.22.0: the swing you see is the swing that hits
				land_t -= dt
				if land_t <= 0.0: _land()
			match atk_kind:
				"charge":
					var st = dir * max(250.0, spd * 4.5) * dt
					var before := position; position = world.slide(position, st, radius * 0.6, fly); charge_left -= st.length()
					if int(charge_left) % 24 < 5: charge_trail()
					if not charge_hit and d < radius + 9.0: charge_hit = true; pl.take_hit(atk * 1.2, position, self)
					if charge_left <= 0.0 or position.distance_to(before) < st.length() * 0.3: missed = not charge_hit; _recover(0.9)
				"leap":
					var k := 1.0 - t / LEAP
					position = leap_from.lerp(goal, clampf(k, 0.0, 1.0)); spr.position.y = -sin(clampf(k, 0.0, 1.0) * PI) * 26.0
					if not tele.is_empty(): tele.t = clampf(1.0 - t / float(tele.w), 0.0, 1.0)      # 1.22.0: its shadow waits for it where it comes down
					if k >= 1.0:
						tele = {}; missed = true; spr.position.y = 0.0; FxSheet.both(world, "wave_%d" % FxSheet.nearest(FxSheet.WAVES, 24.0 + radius * 0.5), position, FxDraw.ground_ramp(world, position)); FxSheet.play(world.fx_root, "dust_big", position + Vector2(0, 3), FxDraw.ground_ramp(world, position)); world.shake = max(world.shake, 2.0)
						for pv in world.players_here() + ([pl] if pl in world.decoys else []):
							if pv.dead or pv.position.distance_to(position) >= 24.0 + radius * 0.5: continue
							var gone: bool = pv == world.player and pv.iframes > 0.0
							Net.shape = {"kind": "circle", "pos": position, "r": 22.0 + radius * 0.5}; pv.take_hit(atk * 1.3, position, self); Net.shape = {}
							if not gone: missed = false
						_recover(0.8)
				_:
					if t <= 0.0:
						if spin_left > 0:
							spin_left -= 1; t = 0.28
							for i in 10: _shoot(Vector2.RIGHT.rotated(i * TAU / 10.0 + spin_left * 0.31), 96.0, 0.7)
						elif sting_more > 0: sting_more -= 1; t = 0.2; strike_t = 0.3; _swing("sting", "stab", 110.0)
						else: _recover(0.7)
		S_RECOVER:
			if t <= 0.0:
				if is_boss and wind_next:                                  # it has attacked without rest for a long while: it is stunned, and this is the opening
					wind_next = false; winded = 2.6; state = S_STUN; t = winded; tele = {}; world.fx("ring", 5, position + Vector2(0, -radius), 0, Color("ffe08a"), 20.0, 1.3); Sfx.play("thud", 0.4)
				else: state = S_CHASE if (aggro or temper == "hostile") and not pl.dead else S_IDLE
		S_FLEE:
			var away: Vector2 = -to.normalized()
			if flee_from != null and is_instance_valid(flee_from): away = (position - flee_from.position).normalized()
			move = away * spd * 1.2
			if t <= 0.0 or d > 220.0:
				state = S_IDLE; t = 1.5
				if not resident: home = position
		S_STUN:
			if t <= 0.0: state = S_CHASE if aggro else S_IDLE
		S_TAMING: pass
		S_DEAD: return
	if state == S_CHASE: gait = gait.lerp(move, minf(1.0, dt * 9.0)); move = gait if gait.length() > 9.0 else Vector2.ZERO      # 1.22.0: this way and that way by turns comes to standing still
	else: gait = move
	if aggro or move.length() > 0.1:                                  # 1.8.0: they give each other room, standing or walking, so a band is a crowd you can count and not a pile
		var push := Vector2.ZERO
		for c in world.creatures:
			if c == self or not is_instance_valid(c) or c.state == S_DEAD or absf(c.position.x - position.x) > 60.0: continue
			var off := Vector2(position.x - c.position.x, (position.y - c.position.y) * 1.15); var room: float = (radius + c.radius) * 1.3 + 12.0; var od := off.length()
			if od < room: push += (off / od if od > 0.01 else Vector2.RIGHT.rotated(float(get_instance_id() % 7))) * (1.0 - od / room) * 150.0
		var dn := Vector2(to.x, to.y * (0.76 if to.y < 0.0 else 1.0)).length()      # (from below it takes more room to be clear of you: they are taller than they are wide)
		if aggro and dn < radius + 15.0: push -= to.normalized() * (radius + 15.0 - dn) * 7.0      # 1.22.0: and they do not stand on top of you
		if push.length() > 2.0 and not is_boss and state != S_ATTACK: position = world.slide(position, push.limit_length(80.0) * dt * (0.4 if state == S_WINDUP else 1.0), radius * 0.6, fly)
	if state == S_CHASE and aggro and (move.length() < 0.1 or (d < 135.0 and not (String(sp.plan) in PROWLS))): _turn(to, dt)
	elif move.length() > 0.1: _turn(move, dt)
	backs = state == S_CHASE and move.length() > 0.1 and move.dot(Vector2(face, 0.0) if view == 0 else Vector2(0.0, 1.0 if view == 1 else -1.0)) < -3.0
	kv = kv.lerp(Vector2.ZERO, min(1.0, 13.0 * dt))
	if state != S_ATTACK or not (atk_kind in ["charge", "leap"]):
		position = world.slide(position, (move * sp_mult + kv) * dt, radius * 0.6, fly)
	_look(dt, move.length() > 0.1)

func turn_back() -> void:
	## 1.27.0: it has followed a hero onto the ground outside the city (World.safe_ground) and nothing has struck it there: it gives up and goes back out.
	calm(); var g: Vector2 = Vector2(world.gate_tile()) * 16.0; var off := (position - g).normalized() if position.distance_to(g) > 1.0 else Vector2.UP
	home = g + off * (World.SAFE_R * 16.0 + 180.0); goal = home; state = S_WANDER; t = 6.0

func _notice(d: float, pl) -> void:
	if pl.dead or (not aggro and not is_boss and world.safe_ground(pl.position)): return      # 1.27.0: a hero just outside the city is let be
	var r := 96.0 + (30.0 if G.is_night() else 0.0) + (70.0 if lookout else 0.0)
	if lookout and can_horn() and not horned and not aggro and horn_t <= 0.0 and temper == "hostile" and d < r:      # 1.1.0: a lookout does not run at you: it raises the horn
		horn_t = HORN_TIME; Sfx.play("horn", 0.9, 0.03); show_bar = 3.0
		G.tip("lookout", "A lookout is about to blow its horn. Kill it first!")
		return
	if (temper == "hostile" and d < r) or (aggro and d < 200.0):
		if state != S_CHASE and randf() < 0.6: FoeVoice.cry(self, 0.5, 0.12)
		if state != S_CHASE: cd = min(cd, 0.4)
		if state != S_CHASE and not puppet: world.band_alert(self)
		state = S_CHASE; aggro = true
		if not spar: G.tip("telegraph", "Enemies flash red right before they hit. Dash or block when you see it.")
		if is_foe: G.tip("foe", "Enemies drop essence. Their camps also keep it in jars, so break them.")

func _find_prey():
	var best = null; var bd := 150.0
	for o in world.creatures:
		if is_instance_valid(o) and o != self and not o.is_foe and not o.is_boss and not o.spar and not o.fly and o.state != S_DEAD:
			var dd: float = o.position.distance_to(position)
			if dd < bd: bd = dd; best = o
	return best

func mauled(dmg: float, by) -> void:
	## Caught by an enemy. Nothing here is the tamer's doing: no drops, no experience. The enemy eats, and carries one more essence.
	if state == S_DEAD: return
	hp -= dmg; flash = 0.08; show_bar = 3.0; recoil = 1.0; kv = (position - by.position).normalized() * 160.0; flee_from = by
	if hp > 0.0:
		if state != S_FLEE: state = S_FLEE; t = 2.6; tele = {}
		return
	state = S_DEAD; tele = {}; FoeVoice.cry(self, 0.4, 0.2); world.puff(position + Vector2(0, -radius), 8, ELEM_COL[sp.element], 14.0, 0.4)
	by.fed = min(2, int(by.fed) + 1); by.sated = 45.0; by.prey = null; pass      # 0.55.0: what it eats no longer adds to what it drops
	var tw := create_tween().set_parallel(true)
	_frame(8); tw.tween_property(spr, "modulate:a", 0.0, 0.3)            # 0.92.0: it falls in its hurt frame and fades (no squash)
	tw.chain().tween_callback(queue_free)

func _ranged() -> bool: return String(sp["attack"]) in ["spit", "volley"] if not is_boss else (atk_kind in ["spit", "volley", "spin", "rain", "lines", "summon", "nova", "cross", "pools", "cage"] or atk_kind in DB.SIG_KINDS)
var move_i := 0               # how many blows it has struck: every fourth, a seasoned one does something else
var rush_left := 0            # charges still to come in a rush

# ---- 1.22.0: every blow goes the same way: it draws back, holds, flashes, strikes, and stands a moment after ----
## The flash is the one thing to learn. It comes CUE seconds before the blow lands, for every enemy in every zone, and nothing shortens it: a person needs about a
## quarter of a second to see it and do something, and has the rest to do it in. At the flash its aim is set: it no longer turns with whoever it is after. The
## enemies of the harder zones hold their pose for longer or shorter first, and wait less between blows; they do not warn you any less.
## (It was a gold edge 0.2 s before the blow, wind-ups shrank to 0.36 s, and it turned with you until they were two thirds over: whoever stepped aside the
## moment it drew back was still hit eight times in ten.)
const CUE := 0.42
const HIT_AT := 0.07           # the blow lands this long into the swing: with the swing you see, not before it
const DRAW := 0.24             # and it is seen drawing back for at least this long before the flash
const LEAP := 0.36             # how long a leap is in the air
## How long each blow takes to gather, from the first of it to the strike.
const WIND := {"bite": 0.74, "sting": 0.66, "slam": 0.9, "charge": 0.8, "leap": 0.78, "burst": 0.85, "spit": 0.66, "volley": 0.8, "summon": 0.95, "spin": 0.9, "rain": 0.7, "lines": 0.7, "quake": 0.95, "cross": 0.8, "nova": 0.95, "pools": 0.7,
	"cage": 0.8, "rush": 0.7, "net": 0.85, "harpoon": 0.85, "rally": 0.8, "heal": 0.9, "hex": 0.7, "ambush": 0.95, "breath": 0.85, "drain": 0.7, "cloud": 0.8, "sweep": 0.88}
## What is not a blow of its body but called down, up or out: the ground (or the one it helps) shows where, and it does not flash for it.
const CASTS := ["rain", "lines", "cross", "pools", "cage", "hex", "cloud", "summon", "rally", "heal", "quake"]
const THRUSTS := ["foe_goblin_spear", "foe_lizard", "foe_rimestalker"]      # what they carry is driven forward: farther than a swing, and no wider than the point of it
func _gathers(k: String) -> float:
	## Seconds from the first of its wind-up to the strike. Never so short that there is not something to see before the flash.
	var s: float = float(WIND.get(k, 1.0)) * G.mod_mult(inst, "haste") * (1.25 if weak else 1.0)      # a boss's own move takes a full second to gather
	if is_boss: s *= float([1.0, 1.0, 0.92, 0.86][phase])              # roused, it draws back quicker
	elif int(inst.lvl) >= 4 and not (k in CASTS): s += randf() * 0.3      # you cannot count along with it: watch for the flash
	return maxf(s, DRAW + CUE - HIT_AT)
func cue_at() -> float: return wind_total + (HIT_AT if fight == null else 0.0) - CUE      # how far into its wind-up the flash comes
func tells() -> bool: return state == S_WINDUP and wind_total > 0.0 and not (atk_kind in CASTS) and String(tele.get("col", "")) == ""      # it is about to strike, and a flash comes first
func _its_turn(to: Vector2) -> float:
	## How much longer it has to hold its blow so that it lands apart from everyone else's on the same hero (World.beat_for). -1: too long: it waits.
	var after := HIT_AT; var d := to.length()
	match atk_kind:
		"rally", "heal", "summon": return 0.0
		"spit", "volley", "burst", "nova", "spin": after = d / 140.0
		"net", "harpoon": after = d / Thrown.PACE
		"charge", "rush": after = d / 250.0
		"leap": after = LEAP
		"rain", "hex", "cloud", "pools", "cage", "lines", "cross": after = 0.8
		"quake": after = 0.6
	return world.beat_for(self, wind_total + after)
func _worst_hurt():
	## Whom a healer mends: the most hurt of its fellows near it, or itself; nobody if nobody is.
	var tg = null; var worst := 0.97
	for o in world.creatures:
		if is_instance_valid(o) and o != self and o.state != S_DEAD and (o.is_foe or o.is_boss) and o.position.distance_to(position) < 150.0 and o.hp / o.max_hp < worst: worst = o.hp / o.max_hp; tg = o
	return self if tg == null and hp < max_hp * 0.97 else tg

# ---- 1.22.0: a few at a time ----
## Two of a crowd close with a hero, three in the harder zones (World.front_room). The rest keep out at RING and circle, and when one has had its go it steps
## back and lets another in. (They used to stand on top of the hero and of each other, and nobody could see what any of them was about to do.)
const RING := 80.0
var place := false             # it is one of the few
var place_n := 0               # blows it has struck since it came in
var out_t := 0.0               # it has had its go: it keeps out for this long
var side_t := 0.0              # it has been coming round from below for this long
func _take_place(dt: float, d: float) -> void:
	out_t = maxf(0.0, out_t - dt)
	if is_boss or spar or _ranged(): place = true; return
	if place:
		if d > 190.0: place = false
	elif (out_t <= 0.0 and d < 46.0) or ((out_t <= 0.0 or not world.others_wait(self)) and world.front_room(self)): place = true; place_n = 0      # (whoever is gone after stands and fights)
func _let_in() -> void:
	## It has had its go. If somebody else is waiting, it steps back.
	if is_boss or spar or _ranged(): return
	place_n += 1
	if world.others_wait(self): place = false; out_t = randf_range(1.1, 1.8)
func _spread(to: Vector2) -> Vector2:
	## Where round the hero it stands: beside him or above, where both of them can be seen, and not where another already is. A push along the ring.
	var from := -to; var a := from.angle(); var push := 0.0; var down := angle_difference(PI * 0.5, a)
	if absf(down) < 0.8: push += (1.0 if down > 0.0 or (down == 0.0 and orbit > 0.0) else -1.0) * (0.8 - absf(down)) * 1.2      # straight below, its whole body would be drawn over him
	for o in world.creatures:
		if not is_instance_valid(o) or o == self or not o.aggro or o.state == S_DEAD or o.position.distance_to(position) > 74.0: continue
		var q := angle_difference((o.position - position + from).angle(), a)
		if absf(q) < 1.2: push += (signf(q) if absf(q) > 0.02 else (1.0 if get_instance_id() > o.get_instance_id() else -1.0)) * (1.2 - absf(q)) * 0.9
	return Vector2(-from.y, from.x).normalized() * clampf(push, -1.0, 1.0)
## Where round the hero it means to stand and strike from. It picks the best of twelve places: near where it is, clear of where the others stand or are going, not
## straight below (its body would be drawn over him) and not on a tree. It thinks again now and then, so nobody stands like a post.
var stand_a := 0.0; var stand_t := 0.0
func _pick_side(pl, want: float) -> void:
	var now: float = (position - pl.position).angle(); var top := -1e9; var best := now
	for i in 12:
		var a := now + i * TAU / 12.0; var s := -absf(wrapf(a - now, -PI, PI)) * 0.55 + randf() * 0.3; var down := absf(angle_difference(PI * 0.5, a))
		if down < 0.95: s -= (0.95 - down) * 2.6
		var go := wrapf(a - now, -PI, PI); var low := angle_difference(now, PI * 0.5); if signf(go) == signf(low) and absf(go) > absf(low): s -= 0.5      # (nor does it care to cross in front of him)
		for o in world.creatures:
			if not is_instance_valid(o) or o == self or not o.aggro or o.state == S_DEAD or o.position.distance_to(pl.position) > 74.0: continue
			var q := absf(angle_difference(o.stand_a if o.place and not o._ranged() and o.stand_t > 0.0 else (o.position - pl.position).angle(), a))
			if q < 1.25: s -= (1.25 - q) * 3.0
		if not world.free_at(pl.position + Vector2.from_angle(a) * (want + 4.0), radius * 0.6, fly): s -= 3.0
		if s > top: top = s; best = a
	stand_a = best; stand_t = randf_range(1.2, 2.2)
func _lapped() -> bool:
	## Whether another of them stands before it or behind it, so that you could not tell their pictures apart.
	var me := Rect2(position.x - drawn_h * 0.35, position.y - drawn_h, drawn_h * 0.7, drawn_h)
	for o in world.creatures:
		if not is_instance_valid(o) or o == self or not o.aggro or o.state == S_DEAD or o.position.distance_to(position) > 44.0: continue
		var it := Rect2(o.position.x - o.drawn_h * 0.35, o.position.y - o.drawn_h, o.drawn_h * 0.7, o.drawn_h)
		if me.intersection(it).get_area() > minf(me.get_area(), it.get_area()) * 0.35: return true
	return false
func _range() -> float:
	if is_boss:
		if abil_cd > 0.0 and rush_left <= 0: return _range_of(plain())
		var mv: Array = DB.BOSS_MOVES.get(inst.sp, [String(sp["attack"]), "slam", "rain", String(sp["attack"]), "summon"]); return _range_of(String(mv[(boss_i + 1) % mv.size()]))
	return _range_of(String(ability()[0]) if abil_cd <= 0.0 else plain())      # it closes to the distance of what it means to do next
func _range_of(k: String) -> float:
	if is_boss and DB.BOSS_KIT.get(inst.sp, {}).get("rooted", false): return 420.0      # rooted: everything it does is done from where it stands
	match k:
		"bite", "sting": return 20.0 + radius
		"slam": return 24.0 + radius
		"charge", "rush": return 84.0
		"net", "harpoon": return 104.0
		"ambush": return 96.0
		"breath": return 52.0
		"sweep": return 26.0 + radius
		"drain": return 20.0 + radius
		"rally", "heal", "hex", "cloud", "rain", "pools", "cage", "summon", "spin", "nova", "cross", "lines": return 104.0
		"quake": return 60.0
		"leap": return 78.0
		"burst": return 56.0
		_: return 118.0

var abil_cd := randf_range(2.5, 6.0)      # until it may use its ability again (counted while it is fighting)
var abil_n := 0
var hasten_t := 0.0             # rallied: it winds up faster and waits less between blows
var force_kind := ""
var heal_tg = null              # who a healer is mending
func plain() -> String:
	## Its everyday blow: a shot for those that fight from a distance, a jab for the stingers, a bite for the rest.
	if is_boss and DB.BOSS_PLAIN.has(inst.sp): return String(DB.BOSS_PLAIN[inst.sp])      # 0.72.0: a boss's everyday blow is its own creature's
	var a := String(sp["attack"]); return "spit" if a in ["spit", "volley"] else ("sting" if a == "sting" else "bite")
func ability() -> Array:
	## What it does now and then, with a warning on the ground. Seasoned ones (tier 3 and up) have a second, used every third time.
	if DB.FOE_ABILITY.has(String(inst.sp)): return DB.FOE_ABILITY[String(inst.sp)]      # 0.57.0: an enemy's own, by its family
	var ab: Array = DB.ABILITY.get(String(sp["attack"]), ["slam"]); return ab if int(sp.tier) >= 3 else [ab[0]]
func loud() -> bool: return state == S_WINDUP and not tele.is_empty() and String(tele.get("kind", "")) != "quiet"      # it is on a move, not a plain blow
func _windup(to: Vector2) -> void:
	var asked := force_kind != ""; var was := [abil_cd, abil_n, boss_i, move_i]
	if force_kind != "": atk_kind = force_kind; force_kind = ""      # a test asks for one move in particular
	elif is_boss and rush_left > 0: atk_kind = "rush"                 # in the middle of a rush: the next charge, aimed afresh
	elif is_boss:
		# 0.59.1: a boss or an alpha fights with plain blows too. Its moves (the ones with a warning on the ground) come one at a time, with a few
		# plain bites, jabs or shots between them; before this every single thing it did was a move from its list.
		var mv: Array = DB.BOSS_MOVES.get(inst.sp, [String(sp["attack"]), "slam", "rain", String(sp["attack"]), "summon"])
		if abil_cd <= 0.0:
			boss_i += 1; atk_kind = mv[boss_i % mv.size()]
			for skip in mv.size():                                         # the plain blows in an old list are not moves any more
				if atk_kind in ["bite", "sting", "spit"]: boss_i += 1; atk_kind = mv[boss_i % mv.size()]
			abil_cd = (randf_range(3.6, 5.0) if bool(sp.get("boss", false)) else randf_range(5.0, 7.0)) - 0.5 * float(phase)      # a zone's boss more often than an alpha; oftener as it is worn down
		else:
			atk_kind = plain()
			if to.length() > _range_of(atk_kind) + 8.0: cd = 0.25; return   # it had come to the distance of a move: it closes in first
	else:
		# 0.55.0: most blows are plain ones (a bite, a jab, a shot) with no mark on the ground: the body winds up and that is the warning.
		# Its ability (see DB.ABILITY) is for now and then: it has its own wait, and only so many enemies may be marking the ground at once.
		var ab := ability(); move_i += 1
		if abil_cd <= 0.0 and _fits(String(ab[0]), to.length()) and world.ability_slot(self):      # 0.66.0: and only when the move suits where you are standing
			atk_kind = ab[1] if ab.size() > 1 and abil_n % 3 == 2 and _fits(String(ab[1]), to.length()) else ab[0]; abil_n += 1
			abil_cd = randf_range(7.0, 10.0) - minf(2.5, 0.8 * (int(sp.tier) - 1)) - (1.5 if inst.get("elite", false) else 0.0)
		else:
			atk_kind = plain()
			if abil_cd <= 0.0: abil_cd = 1.2                           # someone else has the floor: it asks again shortly
			if to.length() > _range_of(atk_kind) + 8.0: cd = 0.25; return      # it had come to ability distance: it closes in first
	if atk_kind == "heal":
		heal_tg = _worst_hurt()
		if heal_tg == null:                                             # nobody is hurt: an ordinary blow instead
			atk_kind = plain(); abil_cd = 3.0
			if to.length() > _range_of(atk_kind) + 8.0: cd = 0.25; state = S_CHASE; return      # 1.22.0: (it stood winding up for nothing for ever after, if that blow would not have reached)
	wind_total = _gathers(atk_kind); var hold := _its_turn(to)
	if hold < -0.5 and not asked:                                       # 1.22.0: others' blows are on their way to the same hero: it waits
		abil_cd = maxf(was[0], 0.3); abil_n = was[1]; boss_i = was[2]; move_i = was[3]; cd = randf_range(0.15, 0.3); return
	wind_total += maxf(0.0, hold)
	state = S_WINDUP; wind = 0.0; locked = false; missed = false; dir = to.normalized() if to.length() > 1.0 else Vector2.RIGHT; world.last_wind = Engine.get_physics_frames(); _turn(dir, 0.0, true)
	# 1.22.0: "show" says what of it is marked on the ground: 0 nothing (its body says it), 1 a thin edge from the flash on, for what reaches wider than you
	# would think or lands away from it, 2 from the start.
	match atk_kind:
		"bite", "sting": tele = swing_of(atk_kind); tele["shape"] = tele.kind; tele.kind = "quiet"
		"slam": tele = swing_of("slam"); tele["show"] = 1
		"sweep", "breath": tele = swing_of(atk_kind); tele["show"] = 1
		"drain": tele = swing_of("drain"); tele["show"] = 0
		"burst", "summon", "spin", "rain", "lines", "cross", "nova", "pools", "cage": tele = {"kind": "circle", "pos": position, "r": 14.0 + radius, "show": 0}
		"quake": tele = {"kind": "circle", "pos": position, "r": 40.0 + radius, "show": 0}
		"net", "harpoon": tele = {"kind": "line", "pos": position, "dir": dir, "len": 120.0, "w": 6.0, "show": 0}
		"ambush": tele = {"kind": "circle", "pos": position, "r": 20.0, "show": 2, "look": "shade"}
		"rally": tele = {"kind": "circle", "pos": position, "r": 70.0, "col": "buff", "show": 0}
		"hex", "cloud": tele = {"kind": "circle", "pos": position, "r": 12.0 + radius, "show": 0}
		"heal": tele = {"kind": "circle", "pos": heal_tg.position, "r": 16.0, "col": "heal", "show": 0}
		"rush", "charge": tele = {"kind": "line", "pos": position, "dir": dir, "len": 120.0, "w": radius + 3.0, "show": 1, "look": "run"}
		"leap": tele = {"kind": "circle", "pos": position + dir * min(to.length(), 96.0), "r": 24.0 + radius * 0.5, "show": 1, "look": "land", "from": CUE - HIT_AT + LEAP}
		"spit": tele = {"kind": "quiet", "shape": "line", "pos": position, "dir": dir, "len": 150.0, "w": 2.0}
		"bounce", "stampede", "leafstorm", "tide", "gulp", "bloom", "storm", "burrow", "bonecage", "eruption", "prism", "blizzard":      # 0.68.0: a boss's own move: it gathers itself, and the ground round it shows it
			tele = {"kind": "circle", "pos": position, "r": 18.0 + radius, "show": 0}; FoeVoice.cry(self, 0.7)
		_: tele = {"kind": "line", "pos": position, "dir": dir, "len": 110.0 if not is_boss else 150.0, "w": 2.0, "show": 0}
	if tele.has("w"): tele["wide"] = tele.w                           # (a line's width; "w" is the time it takes. The one used to be written over the other)
	tele["t"] = 0.0; tele["w"] = wind_total + (LEAP if atk_kind == "leap" else HIT_AT); tele["id"] = randi()                   # 0.94.0: how long until it lands, so the ground can show the last moment; and which blow it is
	heavy = not (atk_kind in ["bite", "sting", "spit"]) and not (is_boss and atk_kind == plain()); back_t = 1.1      # a boss's everyday blow, however it looks, leaves no opening

func swing_of(k: String) -> Dictionary:
	## 1.22.0: the ground a blow of its body covers, from where it stands as it lands. The mark, the stroke that is drawn and what it hits are all this one
	## shape (NetShow.inside allows four pixels more, the drawn stroke five).
	match k:
		"bite" when String(inst.sp) in THRUSTS: return {"kind": "line", "pos": position, "dir": dir, "len": 22.0 + radius, "w": 5.0}
		"bite": return {"kind": "cone", "pos": position, "dir": dir, "half": 0.85, "r": 17.0 + radius}
		"sting": return {"kind": "line", "pos": position, "dir": dir, "len": 18.0 + radius, "w": 5.0}
		"sweep": return {"kind": "cone", "pos": position, "dir": dir, "half": 1.35, "r": 28.0 + radius}
		"drain": return {"kind": "cone", "pos": position, "dir": dir, "half": 0.8, "r": 19.0 + radius}
		"breath": return {"kind": "cone", "pos": position, "dir": dir, "half": 0.5, "r": 58.0}
		"slam": return {"kind": "circle", "pos": position, "r": 31.0 + radius}
		"ambush": return {"kind": "circle", "pos": tele.pos if tele.has("pos") else position, "r": 20.0}
	return {"kind": "circle", "pos": position, "r": 20.0}

var land_t := 0.0               # 1.22.0: until the swing under way lands
var land_k := ""                # which blow of its body it is
var land_at := Vector2.ZERO     # (an ambush: the spot it was shown to come for)
var missed := false             # it hit nobody: it is thrown off balance
const CARRY := 6.9              # how far the strike has thrown it forward by the time it lands
func _hand() -> Vector2: return Vector2(0, -roundf(clampf(drawn_h * 0.35, 7.0, 13.0)))      # how high its strokes are drawn: where they meet a hero's body, not his feet
func _swing(k: String, how: String, push := 150.0) -> void:
	## The swing begins. The body is thrown forward, and the stroke is drawn where it will be when it lands, its outer edge where its reach ends. What it
	## hits is settled as it lands (_land).
	land_k = k; land_t = HIT_AT; missed = false; kv = dir * push; var S := swing_of(k); var far := float(S.get("len", S.get("r", 20.0))) + 5.0 + CARRY * push / 150.0
	FxSheet.swing(world, how, position + _hand(), dir, far, String(sp.element), is_boss or radius >= 11.0 or k == "sweep")
const BLOWS := {"bite": 1.0, "sting": 0.7, "slam": 1.4, "sweep": 1.2, "breath": 0.9, "drain": 0.9, "ambush": 1.3}      # what each does, in its attack
func _land() -> void:
	## It lands, on everyone who stands in the stroke as it was drawn, and on nobody else.
	var S := swing_of(land_k); var met := false; var heroes: Array = world.players_here(); var after = whom()
	if land_k == "ambush": S["pos"] = land_at
	if not heroes.has(after): heroes = heroes + [after]              # (a scarecrow left for it)
	for pv in heroes:
		if pv == null or not is_instance_valid(pv) or pv.dead or not NetShow.inside(S, pv.position): continue
		var gone: bool = pv == world.player and pv.iframes > 0.0      # dashed through it: it met nobody
		Net.shape = S; var past: bool = pv.take_hit(atk * float(BLOWS.get(land_k, 1.0)), position, self, {"slow": 3.0} if land_k == "breath" and String(sp.element) != "fire" else {}); Net.shape = {}
		if not gone: met = true
		if land_k == "drain" and not past: var got := minf(max_hp - hp, atk * 2.5); hp += got; world.number(position + Vector2(0, -radius - 6), "+%d" % int(got), Color("8af0a0"))
	missed = not met

func _gather(dt: float, pl, to: Vector2, d: float) -> void:
	## Winding up: it follows whoever it is after until the flash, and not a moment longer.
	wind += dt
	if not locked:
		_turn(to if atk_kind != "heal" or heal_tg == null or not is_instance_valid(heal_tg) or heal_tg == self else heal_tg.position - position, dt)      # it faces the way it will strike
		if atk_kind == "ambush":                                      # it sinks into its shadow, and the shadow comes for you
			tele.pos = (tele.pos as Vector2).move_toward(pl.position, 210.0 * dt)
			if away_t <= 0.0 and act == "" and wind > 0.1: perform("under", 0.22)
			if wind > 0.34 and away_t <= 0.0: perform(""); away_t = 99.0; _show_self(false)
		elif atk_kind == "heal":
			if heal_tg != null and is_instance_valid(heal_tg): tele.pos = heal_tg.position
		elif String(tele.kind) == "circle" and atk_kind != "leap": tele.pos = position
		else:
			dir = to.normalized() if d > 1.0 else dir
			if atk_kind == "leap": tele.pos = position + dir * minf(d, 96.0)
			else: tele.dir = dir
		if wind >= cue_at() - (0.2 if atk_kind == "ambush" else 0.0): locked = true; dir = to.normalized() if d > 1.0 else dir
	if tele.has("dir"): tele.pos = position                          # (it may be pushed about: the stroke goes with it)
	tele.t = clampf(wind / float(tele.w), 0.0, 1.0)
	if wind >= wind_total: _attack()

func _attack() -> void:
	var pl = whom(); var to: Vector2 = pl.position - position
	var prev: Dictionary = tele; tele = prev if atk_kind == "leap" else {}; state = S_ATTACK; strike_t = 0.3; land_t = 0.0; missed = false; cd = randf_range(0.9, 1.6) * (1.0 if not weak else 1.3) * (0.6 if hasten_t > 0.0 else 1.0) * (1.0 if is_boss else maxf(0.7, 1.0 - 0.035 * (inst.lvl - 1)))      # 1.22.0: the harder zones' enemies wait less between blows (they used to warn less)
	if is_boss and rush_left <= 0:                                    # the rhythm of the fight: one blow at a time at first; roused, two together; enraged, three. Then it is winded
		# 0.55.0: one status only. It attacks on and on, a little faster as its health goes; after a long unbroken run (nine to twelve attacks) it is stunned once, and the count starts again
		boss_n += 1; cd = randf_range(0.75, 1.1) * float([1.0, 1.0, 0.85, 0.7][phase])
		# 0.55.1: its own attacks never tire it. It is stunned by the players: see stun_need() and _take_hit
		if phase >= 2 and pl != null:                       # roused, the ground follows you: where you are, and where you are running to. Turn, do not just run
			var pv2: Vector2 = pl.velocity if "velocity" in pl else Vector2.ZERO
			for i in (phase - 1): extra.append({"kind": "circle", "pos": pl.position + pv2 * (0.35 + 0.3 * i), "r": 24.0, "t": 0.0, "dur": 0.75, "wait": 0.55 + 0.4 * i, "mult": 0.75})
	match atk_kind:
		"bite": t = 0.16; _swing("bite", blow_kind())
		"sting": t = 0.18; sting_more = 1; _swing("sting", "stab", 130.0)
		"slam": t = 0.24; land_k = "slam"; land_t = HIT_AT; FxSheet.blast(world, position, 34.0 + radius, String(sp.element)); world.shake = max(world.shake, 2.5); Sfx.play(FoeVoice.blast(String(sp.element)), 0.55)
		"charge": charge_left = 130.0; charge_hit = false
		"rush":                                                       # a boss's: three charges, one after another, each aimed afresh; an ordinary enemy's is one
			charge_left = 130.0; charge_hit = false; atk_kind = "charge"
			if is_boss:
				if rush_left <= 0: rush_left = 2
				else: rush_left -= 1
				if rush_left > 0: cd = 0.12
		"quake":                                                      # the ground goes in three rings, each wider than the last: get clear, do not stand and wait
			t = 0.25; world.shake = max(world.shake, 3.0); Sfx.play("blast_earth", 0.7)
			var q0 := 40.0 + radius                                    # first the ground at its feet, then a band beyond it, then a band beyond that: step in behind each wave
			for i in (3 if is_boss else 2): extra.append({"kind": "circle", "pos": position, "r": q0 + i * 34.0, "r0": 0.0 if i == 0 else q0 + (i - 1) * 34.0, "t": 0.0, "dur": 0.6, "wait": i * 0.5, "mult": 0.9})      # an ordinary enemy's quake has two rings, a boss's three
		"cross":                                                      # lines out along a plus, then along a cross: stand in the gaps, then move
			t = 0.3
			for i in 4: extra.append({"kind": "line", "pos": position, "dir": Vector2.RIGHT.rotated(i * PI / 2.0), "len": 230.0, "w": 6.0, "t": 0.0, "dur": 0.7})
			for i in (4 if is_boss else 0): extra.append({"kind": "line", "pos": position, "dir": Vector2.RIGHT.rotated(PI / 4.0 + i * PI / 2.0), "len": 230.0, "w": 6.0, "t": 0.0, "dur": 0.6, "wait": 0.7})      # the second cut is a boss's alone
		"nova":                                                       # a full ring of shots with one gap in it, and a second ring with the gap elsewhere
			t = 0.25; var gap := randi() % 20
			for ring in (2 if is_boss else 1):
				for i in 20:
					if absi(posmod(i - gap - ring * 9, 20)) < 3: continue
					_shoot(Vector2.RIGHT.rotated(i * TAU / 20.0), 92.0 + ring * 34.0, 0.8)
		"pools":                                                      # the ground where you stand, and where you are going
			t = 0.3; var pv: Vector2 = pl.velocity if "velocity" in pl else Vector2.ZERO
			for i in ((5 if hp < max_hp * 0.5 else 4) if is_boss else 2): extra.append({"kind": "circle", "pos": pl.position + pv * (0.25 * i), "r": 26.0, "t": 0.0, "dur": 0.7, "wait": i * 0.3})
		"cage":                                                       # a ring of blasts round you, then one in the middle: wait, then get out
			t = 0.3
			for i in (8 if is_boss else 6): extra.append({"kind": "circle", "pos": pl.position + Vector2.RIGHT.rotated(i * TAU / (8.0 if is_boss else 6.0)) * 52.0, "r": 20.0, "t": 0.0, "dur": 0.85})
			extra.append({"kind": "circle", "pos": pl.position, "r": 34.0, "t": 0.0, "dur": 0.75, "wait": 0.85})
		"leap": leap_from = position; goal = prev.pos; t = LEAP
		# ---- 0.57.0: the families' own abilities
		"net", "harpoon":                                             # thrown along the line: a net holds you where you stand, a harpoon drags you in
			t = 0.25; Sfx.play("throw", 0.7, 0.1, 0.9); Thrown.throw(self, atk_kind, position, position + dir * 124.0, atk * 0.7)      # 1.22.0: it hits what it meets, as it gets there (it used to have hit you before it left the hand)
		"sweep": t = 0.24; _swing("sweep", "slash", 60.0)              # a wide swing; a cone of frost that slows; a bite that feeds it
		"drain": t = 0.18; _swing("drain", "bite", 130.0)
		"breath": t = 0.24; land_k = "breath"; land_t = HIT_AT; _breathe(float(prev.r) + 4.0, float(prev.half))
		"ambush":                                                     # gone, and then behind you
			away_t = 0.0; perform(""); _show_self(true); var spot: Vector2 = prev.pos + dir * (radius + 10.0); dir = -dir; face = -1.0 if dir.x < 0.0 else 1.0
			position = spot if world.free_at(spot, radius) else (prev.pos if world.free_at(prev.pos, radius) else position); world.puff(position + Vector2(0, -radius), 8, Color("3a3048"), 12.0, 0.4)
			t = 0.18; land_k = "ambush"; land_t = HIT_AT; land_at = prev.pos; kv = dir * 60.0; FxSheet.swing(world, blow_kind(), position + _hand(), dir, 34.0, "shadow", false)
		"rally":                                                      # a shout: its fellows near it strike faster for a while
			t = 0.3; FoeVoice.cry(self, 1.0, 0.05)
			for o in world.creatures:
				if is_instance_valid(o) and o != self and o.state != S_DEAD and (o.is_foe or o.is_boss) and o.position.distance_to(position) < 74.0: o.hasten_t = 6.0; world.fx("ring", 5, o.position + Vector2(0, -o.radius), 0, Color("ff9a4a"), 20.0, 1.2)
		"heal":
			t = 0.3
			if heal_tg != null and is_instance_valid(heal_tg) and heal_tg.state != S_DEAD:
				var mend: float = minf(heal_tg.max_hp - heal_tg.hp, heal_tg.max_hp * 0.25); heal_tg.hp += mend; heal_tg.show_bar = 3.0
				world.number(heal_tg.position + Vector2(0, -heal_tg.radius - 8), "+%d" % int(mend), Color("8af0a0")); FxSheet.play(world.fx_root, "heal", heal_tg.position, "magic_green", {"loop_a": 7, "loop_b": 22, "hold": 1.2, "follow": heal_tg}); Sfx.play("pickup", 0.5, 0.3)
		"hex":                                                        # the ground where you stand: it hurts a little and slows you a lot
			t = 0.3; extra.append({"kind": "circle", "pos": pl.position, "r": 30.0, "t": 0.0, "dur": 0.8, "mult": 0.6, "slow": 3.5})
		"cloud":                                                      # spores: a patch that goes off, and goes off again, three times
			t = 0.3; extra.append({"kind": "circle", "pos": pl.position, "r": 28.0, "t": 0.0, "dur": 0.8, "mult": 0.6, "linger": 2})
		"spit": t = 0.15; _shoot(dir, 150.0, 1.0)
		_ when atk_kind in DB.SIG_KINDS: t = 0.35; _signature(atk_kind, pl, to)
		"volley":
			t = 0.2; var n := 7 if is_boss else (5 if int(sp.tier) >= 4 else 3)
			for i in n: _shoot(dir.rotated((i - (n - 1) / 2.0) * 0.26), 140.0, 0.8)
		"summon":
			t = 0.3; var add: String = DB.BOSS_ADDS.get(inst.sp, DB.FOE_ADDS.get(inst.sp, inst.sp))
			if world.creatures.size() < 9:
				for i in ((3 if hp < max_hp * 0.5 else 2) if is_boss else 1):
					var ap := position + Vector2.RIGHT.rotated(randf() * TAU) * (radius + 26.0)
					if world.free_at(ap, 7.0):
						var c2 = world.spawn_creature(G.make_inst(add, max(1, int(inst.lvl) - 2), 1.0), ap); c2.aggro = true; world.puff(ap, 8, ELEM_COL[sp.element], 14.0, 0.4)
			FoeVoice.cry(self, 0.8)
		"spin": t = 0.1; spin_left = (4 if hp < max_hp * 0.5 else 3) if is_boss else 2
		"rain":
			t = 0.3
			for i in ((8 if hp < max_hp * 0.5 else 5) if is_boss else 3): extra.append({"kind": "circle", "pos": pl.position + Vector2(randf_range(-70, 70), randf_range(-50, 50)) * (0.0 if i == 0 else 1.0), "r": 22.0, "t": 0.0, "dur": 0.75 + i * 0.12})
		"lines":
			t = 0.3
			for a in [-0.5, 0.0, 0.5]: extra.append({"kind": "line", "pos": position, "dir": dir.rotated(a), "len": 220.0, "w": 5.0, "t": 0.0, "dur": 0.7})
		"burst":
			t = 0.2
			for i in (14 if is_boss else 8): _shoot(Vector2.RIGHT.rotated(i * TAU / (14.0 if is_boss else 8.0) + anim), 110.0, 0.8)

func _breathe(r: float, half: float) -> void:
	## A breath fills the cone it was warned in, near to far: gouts of fire, or cold with crystals left standing in it.
	var hot := String(sp.element) == "fire"
	for i in (9 if hot or is_boss else 6):                            # (cold stands about: fewer, or it hides who is in it)
		var n := 3 if hot or is_boss else 2; var k := (i / n + 1) / 3.0; var d := dir.rotated((float(i % n) - (n - 1) * 0.5) * half * (0.62 if n == 3 else 1.0)); var at := position + d * r * k * 0.88
		if hot: FxSheet.play(world.fx_root, "boom_s", at + Vector2(0, -5), "fire", {"wait": k * 0.16, "world": world})
		else: FxSheet.stand(world, "spike_%d" % (randi() % 4), at, "ice", {"wait": k * 0.16, "flip": randf() < 0.5, "fps": 22.0}); FxSheet.play(world.fx_root, "dust", at, "ice", {"wait": k * 0.16})

func _signature(k: String, pl, to: Vector2) -> void:
	## 0.68.0: the twelve moves that belong to one boss each. All of them are laid on the ground as warnings that go off in turn, so each is a pattern
	## to read and walk, not a blow to trade.
	var pp: Vector2 = pl.position; var pv: Vector2 = pl.velocity if "velocity" in pl else Vector2.ZERO; var d := to.normalized() if to.length() > 1.0 else Vector2.RIGHT; var side := d.orthogonal()
	var hard := 1 if phase >= 2 else 0
	match k:
		"bounce":                                                     # the Slime King: three landings on the way to you, and it ends up on the last
			for i in 3: extra.append({"kind": "circle", "pos": position.lerp(pp + pv * 0.4, (i + 1) / 3.0), "r": 30.0 + 4.0 * i, "t": 0.0, "dur": 0.55, "wait": i * 0.5, "mult": 1.1})
			leap_from = position; goal = position.lerp(pp + pv * 0.4, 1.0); atk_kind = "leap"; t = 0.34
		"stampede":                                                   # the Hollow Stag: lanes across the ground, one after another, one left empty
			var skip := randi() % 5
			for i in 5:
				if i == skip: continue
				extra.append({"kind": "line", "pos": pp + side * ((i - 2) * 34.0) - d * 170.0, "dir": d, "len": 340.0, "w": 12.0, "t": 0.0, "dur": 0.75, "wait": 0.18 * absi(i - skip)})
		"leafstorm":                                                  # the autumn boss: a spiral of shots, slow at the heart and fast at the rim
			for i in (30 if hard == 1 else 22): _shoot(Vector2.RIGHT.rotated(i * 0.62 + anim), 58.0 + i * 4.2, 0.7)
		"tide":                                                       # the coast boss: three walls of water, each with a gap somewhere along it
			for wv in 3:
				var gap := randf_range(-70.0, 70.0); var at := position + d * (46.0 + wv * 44.0)
				for sgn in [-1.0, 1.0]: extra.append({"kind": "line", "pos": at + side * (gap + sgn * 26.0), "dir": side * sgn, "len": 190.0, "w": 11.0, "t": 0.0, "dur": 0.7, "wait": wv * 0.55, "by": "tide"})
		"gulp":                                                       # Old Snapjaw: everyone is dragged in, and then the jaws shut where it stands
			for q in world.players_here():
				if q.position.distance_to(position) < 170.0: q.take_hit(atk * 0.2, position, self, {"pull": 1.0})
			extra.append({"kind": "circle", "pos": position, "r": 46.0 + radius, "t": 0.0, "dur": 0.9, "wait": 0.25, "mult": 1.5})
		"bloom":                                                      # the fungal boss: a ring of spores that closes in three steps and lingers
			for step in 3:
				var rr = [74.0, 44.0, 0.0][step]; var n = [10, 6, 1][step]
				for i in n: extra.append({"kind": "circle", "pos": pp + Vector2.RIGHT.rotated(i * TAU / n + step * 0.3) * rr, "r": 20.0 if step < 2 else 30.0, "t": 0.0, "dur": 0.75, "wait": step * 0.6, "mult": 0.7, "linger": 1})
		"storm":                                                      # the steppe boss: lightning that follows where you are running
			for i in (8 if hard == 1 else 6): extra.append({"kind": "circle", "pos": pp + pv * (0.3 * i) + Vector2(randf_range(-14, 14), randf_range(-14, 14)), "r": 20.0, "t": 0.0, "dur": 0.5, "wait": i * 0.28, "mult": 0.9})
		"burrow":                                                     # the Buried Colossus: gone under the sand, and up beneath you
			world.puff(position, 14, ELEM_COL[sp.element], 30.0, 0.6); var up := pp + pv * 0.5
			if world.free_at(up, radius): position = up
			extra.append({"kind": "circle", "pos": position, "r": 44.0 + radius, "t": 0.0, "dur": 0.8, "mult": 1.4})
			for i in 6: extra.append({"kind": "line", "pos": position, "dir": Vector2.RIGHT.rotated(i * TAU / 6.0), "len": 150.0, "w": 6.0, "t": 0.0, "dur": 0.6, "wait": 0.8})
		"bonecage":                                                   # the barrens boss: three rings of bone round you, closing, each with one way out
			for step in 3:
				var rr2 = [86.0, 58.0, 30.0][step]; var n2 = [14, 10, 6][step]; var open_i = randi() % n2
				for i in n2:
					if i == open_i or i == (open_i + 1) % n2: continue
					extra.append({"kind": "circle", "pos": pp + Vector2.RIGHT.rotated(i * TAU / n2) * rr2, "r": 17.0, "t": 0.0, "dur": 0.7, "wait": step * 0.6})
		"eruption":                                                   # the Cinder Tyrant: bands of fire, the odd ones and then the even
			var q0 := 30.0 + radius
			for i in 5: extra.append({"kind": "circle", "pos": position, "r": q0 + (i + 1) * 30.0, "r0": q0 + i * 30.0, "t": 0.0, "dur": 0.75, "wait": 0.0 if i % 2 == 0 else 0.85, "mult": 1.0, "linger": hard})
		"prism":                                                      # the crystal boss: three beams that turn, a step at a time
			var a0 := randf() * TAU; var turn := 0.35 if randf() < 0.5 else -0.35
			for step in (5 if hard == 1 else 4):
				for i in 3: extra.append({"kind": "line", "pos": position, "dir": Vector2.RIGHT.rotated(a0 + i * TAU / 3.0 + step * turn), "len": 240.0, "w": 7.0, "t": 0.0, "dur": 0.55, "wait": step * 0.5, "by": "prism"})
		"blizzard":                                                   # the Glacier Heart: the cold takes everything far from it; then it slams what came close
			extra.append({"kind": "circle", "pos": position, "r": 300.0, "r0": 74.0 + radius, "t": 0.0, "dur": 1.2, "mult": 0.9, "slow": 3.0})
			extra.append({"kind": "circle", "pos": position, "r": 56.0 + radius, "t": 0.0, "dur": 0.7, "wait": 1.35, "mult": 1.3})
	world.shake = max(world.shake, 2.0)

func _shoot(d: Vector2, speed: float, mult: float, by := "") -> void:
	var p := Projectile.new(); p.world = world; p.vel = d * speed; p.dmg = atk * mult; p.col = ELEM_COL[sp.element]; p.source = self; p.position = position + d * (radius + 2.0)
	p.look = ShotLook.of(String(inst.sp), by if by != "" else atk_kind)      # 0.88.0: what it fires is drawn as what it is: an arrow, a glob of venom, a rock
	world.ents.add_child(p); Sfx.play(FoeVoice.shot(p.look), 0.55, 0.1); Net.tell("shot", [p.position, p.vel, p.col, p.look, p.dmg, net_id, p.life])

const OPEN_MORE := 1.3          # what it takes while it is open
var heavy := false              # the blow it is on was a move with a warning on the ground
var open_t := 0.0               # 0.66.0: left open after such a move: for this long it takes more, and a gold mark shows it
var orbit := 1.0 if randf() < 0.5 else -1.0      # which way round it circles while it waits
var orbit_t := randf_range(1.6, 3.6)
var back_t := 1.1               # how long it will still back off to make room for its move
func _room() -> float:
	## The room an enemy's next move wants: a net or a harpoon is thrown from a distance, a charge needs a run-up. 0 if it needs none, or the move is not due.
	if is_boss or abil_cd > 0.0 or spar: return 0.0
	var k := String(ability()[0])
	return 46.0 if k in ["net", "harpoon", "ambush"] else (36.0 if k in ["charge", "leap"] else 0.0)
func _fits(k: String, d: float) -> bool:
	## Whether a move makes sense as things stand: nothing is thrown at arm's length, nobody charges from a standstill beside you, and a captain
	## shouts only when there is somebody to hear it.
	match k:
		"net", "harpoon", "ambush": return d >= 40.0
		"charge", "leap": return d >= 30.0
		"rally":
			for o in world.creatures:
				if is_instance_valid(o) and o != self and o.is_foe and o.aggro and o.state != S_DEAD and o.hasten_t <= 0.0 and o.position.distance_to(position) < 110.0: return true
			return false
	return true
var spent_t := 0.0              # 1.22.0: it hangs in the end of its stroke this long: over it, or off its balance
func _recover(time: float) -> void:
	var off := missed and not is_boss; missed = false; _let_in()
	state = S_RECOVER; t = time * (1.3 if weak else 1.0) + (0.45 if off else 0.0); spent_t = 0.6 if off else 0.12      # 1.22.0: whoever strikes at nothing stumbles after it: that is your moment
	if off and atk_kind in BLOWS: world.fx("dust", 3, position + dir * 6.0, 0, Color.WHITE, 12.0, 0.9)
	if heavy and not spar and rush_left <= 0 and not (atk_kind in ["rally", "heal", "summon"]):                         # 0.66.0: a move with a warning leaves it open when it is done (or when it is broken off): step in
		heavy = false; open_t = maxf(t, float([1.3, 1.3, 1.15, 1.0][clampi(phase, 0, 3)]) if is_boss else 1.15); t = open_t
	elif atk_kind == "sting" and not is_boss and not heavy: kv = -dir * 150.0      # a stinger jabs and darts back out of reach
	heavy = false

func stun(time: float, own := false) -> void:
	if state == S_DEAD or state == S_TAMING: return
	if puppet and not is_boss: Net.afflict(self, "stun", time, 0.0); return      # 1.9.0: a joiner's parry or bash stuns it too
	if is_boss and not own: return                                   # 0.55.0: a boss or an alpha is stunned only by its own exhaustion (see _attack), never by a shout, a parry or a hook
	tele = {}; state = S_STUN; t = time * (0.6 if armor else 1.0); spr.position.y = 0.0; kv = -dir * 80.0

func hide_in(grass) -> void:
	## 1.1.0: lie down in a patch of tall grass. Nothing of it shows until it springs.
	lurk = true; lurk_grass = grass; visible = false; roam = 0.0
func _spring(pl) -> void:
	## 1.1.0: out of the grass at whoever came close: a short leap, and its whole party with it.
	lurk = false; lurk_t = 0.0; visible = true; aggro = true; state = S_CHASE; cd = 0.55
	var to: Vector2 = pl.position - position
	if to.length() > 34.0: position = world.slide(position, to.normalized() * minf(26.0, to.length() - 30.0), radius * 0.6, fly)
	world.fx("dust", 4, position, 0, Color.WHITE, 16.0, 1.4); world.puff(position + Vector2(0, -6), 8, Color("8fd06a"), 22.0, 0.5); FoeVoice.cry(self, 0.7, 0.12)
	show_bar = 3.0; world.band_alert(self)
	if lurk_grass != null and is_instance_valid(lurk_grass): lurk_grass.shake(0.5)
	G.tip("ambush", "If tall grass is shaking, an enemy is hiding in it. Go around, or be ready.")

func calm() -> void:
	aggro = false; tele = {}
	if state != S_DEAD and state != S_TAMING:
		state = S_IDLE; t = 1.0
		if not resident: home = position

func ignite(d: float) -> void:
	if puppet: Net.afflict(self, "burn", d, 0.0); return
	burn = 2.6; burn_dmg = max(burn_dmg, d)

func afflict(what: String, a := 0.0, b := 0.0) -> void:
	var was_src := Sfx.src; Sfx.src = global_position; Net.air_on(Net.WORLD); _afflict(what, a, b); Net.air_off(); Sfx.src = was_src      # what it sounds like depends on how far off it is (Sfx.src)
func _afflict(what: String, a := 0.0, b := 0.0) -> void:
	## Something done to this creature besides a blow. Playing together, whoever runs the creature is told, so an ability does the same whoever uses it.
	if puppet:
		match what:                                                    # shown here at once; the game that runs it decides the rest
			"mark": mark_t = a; mark_more = b
			"blind": blind = a
		Net.afflict(self, what, a, b); return
	if state == S_DEAD or state == S_TAMING: return
	match what:
		"stun": stun(a)
		"chill": chill = max(chill, a)
		"burn": ignite(a)
		"poison": venom = 3.0; venom_dmg = max(venom_dmg, a); aggro = true
		"mark": mark_t = a; mark_more = b
		"root": root = max(root, a * (0.5 if armor else 1.0)); aggro = true
		"blind": blind = a * (0.6 if armor else 1.0); stun(a)
		"pull":
			if not armor and not is_boss: pull_to = Vector2(a, b); pull_t = 0.22

func _next_phase(ph: int) -> void:
	## Two thirds down, and again at one third: it throws you off, calls its own to it, and comes on faster.
	phase = ph; roar = 1.3; tele = {}; winded = 0.0; wind_next = false; rush_left = 0; spin_left = 0; charge_left = 0.0; state = S_RECOVER; t = 1.3
	world.shake = max(world.shake, 4.0); FoeVoice.cry(self, 1.0); Sfx.play("boom", 0.7)
	if String(DB.BOSS_KIT.get(inst.sp, {}).get("mech", "")) == "split": _split(ph)
	if DB.BOSS_SIG.has(inst.sp): force_kind = String(DB.BOSS_SIG[inst.sp][0]); abil_cd = 0.0      # 0.68.0: roused or enraged, the first thing it does is its own move
	for rk in (2 if ph == 2 else 3): world.fx("ring", 5, position + Vector2(0, -radius), 0, Color("ff9a4a") if ph == 2 else Color("ff5a4a"), 16.0 - rk * 3.0, 1.8 + rk * 0.9)      # 0.66.2: no word: rings of its new temper breaking out from it
	extra.append({"kind": "circle", "pos": position, "r": 62.0 + radius, "t": 0.0, "dur": 1.1})      # the ground round it goes: get clear
	var add: String = DB.BOSS_ADDS.get(inst.sp, ""); var isle := String(inst.get("tag", "")).substr(5)
	if add == "" and DB.foes_by_biome.has(isle): add = String(DB.foes_by_biome[isle][0])
	if add != "" and world.creatures.size() < 10:
		for i in ph:                                                  # two, then three
			var ap := position + Vector2.RIGHT.rotated(i * TAU / float(ph) + 0.6) * (radius + 46.0)
			if world.free_at(ap, 7.0):
				var c2 = world.spawn_creature(G.make_inst(add, max(1, int(inst.lvl) - 2), 1.0), ap); c2.aggro = true; world.puff(ap, 8, ELEM_COL[sp.element], 14.0, 0.4)
	if spr != null: spr.modulate = Color(1.0, 0.86, 0.8) if ph == 2 else Color(1.0, 0.7, 0.66)

func take_hit(dmg: float, knock: Vector2, crit: bool, el := "") -> void:
	var was_src := Sfx.src; Sfx.src = global_position; Net.air_on(Net.WORLD); _take_hit(dmg, knock, crit, el); Net.air_off(); Sfx.src = was_src      # what it sounds like depends on how far off it is (Sfx.src)
func _take_hit(dmg: float, knock: Vector2, crit: bool, el := "") -> void:
	if state == S_DEAD or state == S_TAMING: return
	if puppet: Net.hit(self, dmg, knock, crit, el, blow_part); struck_at = Time.get_ticks_msec(); flash = 0.07; show_bar = 4.0; return      # another game runs this one: it is told of the blow, and says what came of it
	var em := G.elem_mult(el, sp.element)
	dmg *= G.mod_mult(inst, "def") * em
	var guarded := false
	if fight != null: var thru := fight.gets_through(knock); dmg *= thru; guarded = thru < 0.7; if (not fight.on or fight.intro > 0.0) and dmg < max_hp * 6.0: aggro = true; return
	if away_t > 0.0: return                                          # off the field: nothing reaches it
	if linked != null:                                                # 1.8.0: an ally's thread takes most of it
		if not is_instance_valid(linked) or linked.state == S_DEAD: linked = null
		else: dmg *= 0.25; guarded = true; world.fx("ring", 5, position + Vector2(0, -radius), 0, Color("c9a8ff"), 14.0, 1.0)
	if habit != null:
		if habit.pile():
			if habit.on < 2.6: habit.on = 0.0; hp = 0.0; _die()        # its bones are broken: it stays down
			return
		var worth := habit.struck(knock, crit)
		if worth < 0.0: aggro = true; return
		if worth < 1.0: dmg *= worth; guarded = true
	if is_boss and warded(): dmg *= DB.WARD_SHIELD; world.fx("ring", 5, position + Vector2(0, -radius), 0, Color("9ad8ff"), 14.0, 1.0)      # shielded: the blow slides off, and you can see it
	if is_boss and winded > 0.0: dmg *= 1.4; crit = true              # winded: every blow tells
	elif open_t > 0.0: dmg *= OPEN_MORE; crit = true                  # 0.66.0: caught open after its move
	if spar:
		dmg = min(dmg, 90.0)
		if hp - dmg < 40.0: hp = max_hp
	if not aggro: world.band_alert(self)                               # hit one of a band and the rest come too
	if horn_t > 0.0: horn_t = 0.0; horned = true; aggro = true; G.toast.emit("You knocked the horn out of its hands.", "paw")      # 1.7.0: one blow is enough to stop it (it only used to slow it)
	if mark_t > 0.0: dmg *= 1.0 + mark_more
	if blind > 0.0: crit = true
	hp -= dmg; flash = 0.07 if not crit else 0.11; show_bar = 4.0; recoil = 1.0 if not armor else 0.5; recoil_dir = signf(knock.x) if absf(knock.x) > 1.0 else recoil_dir
	Net.show("struck", position, [net_id, flash, recoil, recoil_dir])
	world.number(position + Vector2(0, 12.0 - drawn_h), str(int(round(dmg))), Color("ffe08a") if crit else (Color("8a8a96") if guarded else (Color("ff9a4a") if em > 1.0 else (Color("a8a8b0") if em < 1.0 else Color.WHITE))), crit)
	Sfx.play("c_hurt", 0.5, 0.25)
	var braced: bool = state == S_WINDUP and not spar                # 0.88.0: set for its own blow, it gives only a little ground. Pushed back out of reach every time it wound up, it hardly ever landed one
	kv = knock * (0.25 if armor or braced else 1.0) * 2.4      # thrown hard, then friction takes it: most of the distance in the first tenth of a second
	if fight != null and fight.phase - 1 < fight.cuts.size() and dmg < max_hp * 6.0: hp = maxf(hp, max_hp * float(fight.cuts[fight.phase - 1]))      # (no hero strikes for six times its health: only the tests do)
	if hp <= 0.0: _die(); return
	if fight != null:                                                 # 1.7.0: it cannot be struck past the point where it is roused, and it is stunned by what you make of the fight, not by a count of blows
		aggro = true; return
	if is_boss and winded <= 0.0 and state != S_STUN:                 # 0.55.1: the one status. Enough blows landed one after another and it is stunned; a pause of four seconds and the count is lost
		hit_run += blow_part; hit_gap = 0.0
		if hit_run >= stun_need():
			hit_run = 0; winded = 2.6; state = S_STUN; t = winded; tele = {}; extra.clear(); rush_left = 0; spin_left = 0; charge_left = 0.0; spr.position.y = 0.0
			world.fx("ring", 5, position + Vector2(0, -radius), 0, Color("ffe08a"), 20.0, 1.3); Sfx.play("thud", 0.5); return
	if is_boss and String(inst.get("tag", "")) != "":
		var ph := 1 if hp > max_hp * 0.66 else (2 if hp > max_hp * 0.33 else 3)
		phase = maxi(phase, ph)                                        # it only quickens: no roar, no pause, no name for it
	if temper == "passive" and not weak:
		if state != S_FLEE: state = S_FLEE; t = 3.0; tele = {}
	else:
		aggro = true
		# only a heavy blow (a combo finisher, a greatsword, a dash attack) breaks an attack, and not twice in a row. 0.88.0: a critical hit no longer
		# does: with a hero's chance at 30 to 50% by the middle regions, nearly every wind-up was broken off by whoever was swinging at it
		if state == S_WINDUP and not armor and stagger_cd <= 0.0 and knock.length() >= 140.0: tele = {}; _recover(0.3); stagger_cd = 2.5; kv = knock * 2.4      # broken off, it is thrown back after all
		elif state in [S_IDLE, S_WANDER, S_FLEE]: state = S_CHASE

func _die() -> void:
	var was_src := Sfx.src; Sfx.src = global_position; Net.air_on(Net.WORLD); _die_now(); Net.air_off(); Sfx.src = was_src      # what it sounds like depends on how far off it is (Sfx.src)
func _die_now() -> void:
	if habit != null:
		if habit.dying(): return                                      # 1.8.0: a thing of bones: not yet
		habit.died()
	state = S_DEAD; tele = {}; extra.clear()
	if on_break.is_valid() and is_instance_valid(kit_owner) and on_break.get_object() != null: on_break.call()      # 1.9.0: nothing answers for a boss that is gone (1.25.1: one that is gone counts as null, so that must not be let through)
	if fight != null: fight.finish()
	if inst.has("ward") or (kit_owner != null and not is_boss):      # a ward or a piece of a boss: it breaks, and leaves nothing
		world.puff(position + Vector2(0, -8), 12, Color.WHITE, 16.0, 0.5); world.fx("ring", 5, position, 0, Color.WHITE, 16.0, 1.2); Sfx.play("thud", 0.6)
		if not inst.has("ward"): queue_free()
		else: visible = false; set_physics_process(false); world.creatures.erase(self); queue_free()
		return
	if inst.has("risen"):                                            # 1.8.0: up again by a grave light: it has nothing left on it, and will be up once more while the light burns
		Sfx.play("c_die", 0.5); _death_fx(); world.fell(self); return
	if inst.has("delve"): world.fell(self)
	if is_foe and not is_boss and not spar and world.zone.is_empty(): world.hushed_by(position)      # 1.21.0: no new party comes in round here for a while
	for wd in wards:
		if is_instance_valid(wd): wd.queue_free()
	for kd in kids:
		if is_instance_valid(kd): kd.queue_free()
	Sfx.play("c_die", 0.6); FoeVoice.cry(self, 0.5, 0.18); _death_fx()
	for id in sp.drops:
		if randf() < float(DB.PACE.loot_foe if is_foe else DB.PACE.loot_creature): world.drop_item(id, position)
	if is_foe and sp.plan == "humanoid":                               # folk keep tallies of what they take: there is paper and ink on most of them
		var got := false
		for id in ["paper", "ink_k"]:
			if randf() < float(DB.PACE.paper_ink): world.drop_item(id, position + Vector2(randf_range(-6, 6), 0)); got = true
		if int(sp.tier) >= 3:
			for i in 2: world.drop_item("paper", position + Vector2(randf_range(-10, 10), 0))
		if got: G.tip("supplies", "Enemies also drop paper and ink.")
	var xp := maxi(1, int((6.5 if is_foe else 6.0) * int(sp.tier) * (1.0 + 0.5 * (inst.lvl - 1)) * (1.0 + 0.6 * inst.v) * float(DB.PACE.xp) * (float(DB.PACE.delve_loot) if inst.has("room") else 1.0)))
	if G.has_study("hand"): xp = int(ceil(float(xp) * 1.2))            # 0.63.0: Clean Kill is experience now (it was more essence)
	G.add_xp(xp); Net.tell("die", [net_id, xp]); world.player.on_kill()
	G.state.stats.kills += 1; G.note_kill(inst.sp)
	if int(G.state.stats.kills) >= 4: G.tip("heavy", "Hold attack to charge a heavy hit. Let go when your weapon flashes.")
	# Essence. An enemy carries the essence of what it has eaten: one for every creature you watched it catch. One that has not fed only now and
	# then has any, a leader more often, a creature hardly ever. The very first enemy you beat always has one, so the first trip is never empty.
	var where: String = sp.biome if DB.BIOMES.has(sp.biome) else world.biome_at(position)
	if not world.zone.is_empty() and world.zone.get("biome", "") != "": where = world.zone.biome
	var band_take := 0                                                 # the last of a dungeon band to fall has the band's essence on it: one, or two for a champion's band
	if inst.has("room") and not puppet: band_take = world.room_kill(int(inst.room))
	if is_foe and int(sp.tier) >= 3 and String(sp.plan) == "humanoid" and String(world.zone.get("kind", "")) == "delve" and DB.BIOMES.has(where) and not G.state.poi.has("lead_" + where):      # the leader of the zone's folk is down, in his own hall: the gate to the boss opens (World._poi_tick, for everyone there)
		G.state.poi["lead_" + where] = int(G.state.day)
	var strength := G.essence_strength(int(inst.lvl), int(sp.tier))
	var n := 0
	var first: bool = int(G.state.stats.get("essence_got", 0)) == 0 and G.state.packs.is_empty() and int(G.state.stats.get("opened", 0)) == 0
	var odds: float = (1.0 if (inst.get("delve", false) and int(sp.tier) >= 3) else float(DB.PACE.essence_leader if int(sp.tier) >= 3 else (DB.PACE.essence_delve if inst.get("delve", false) else DB.PACE.essence_foe))) + float(G.bonus.get("essence", 0.0)) / 100.0 + (float(DB.PACE.essence_relic) if G.has_relic("meadow") else 0.0)
	var more := 1.25 if GrandHall.has("stars") else 1.0; odds *= more      # 1.26.0: the Observatory
	if is_foe:
		var ate := 0
		for i in fed:
			if randf() < float(DB.PACE.essence_fed): ate += 1               # what it ate does not always come loose
		n = (1 if first or randf() < odds else 0) + ate
		if not world.zone.is_empty(): n = 1 if (first or randf() < float(DB.PACE.essence_delve) * more) else 0      # 0.55.0: below ground every enemy has the same one chance in five, leader or not; bands pay nothing extra
		G.state["dry"] = 0 if n > 0 else int(G.state.get("dry", 0)) + 1
	if is_foe and first: G.state.stats["essence_got"] = 1
	elif is_boss: n = 1; strength = G.boss_essence(where, world.zone)
	elif not spar and randf() < float(DB.PACE.essence_creature): n = 1
	if not is_foe and not is_boss and not spar: strength = G.form_essence(strength, int(inst.v))
	for i in n: world.drop_item("essence", position + Vector2(randf_range(-8, 8), randf_range(-4, 4)), {"b": where, "g": strength})
	if world.zone.is_empty() and DB.BIOMES.has(where) and is_foe and not is_boss and not spar:      # 0.97.0: only a foe's; a wild creature's soul is not taken      # 0.61.0: out in a harder zone, a kill may also give essence of the gentler zones behind you
		for e in G.extra_essence(where, 0.0, int(sp.tier)): world.drop_item("essence", position + Vector2(randf_range(-10, 10), randf_range(-5, 5)), e)
	if (is_foe or is_boss) and not spar and DB.ZONE_SETS.has(where):      # 1.1.0: the zone's own armor and weapons, now and then: more often from an elder or a leader, most often from a boss
		for q in world.crowd():                                       # 1.21.0: a chance for each hero here (four of you shared the one chance)
			var gid := G.roll_gear(where, "boss" if is_boss else ("lead" if int(sp.tier) >= 3 or inst.mods.has("elder") or inst.mods.has("giant") else "foe"))
			if gid != "": world.drop_item("gear", position + Vector2(randf_range(-8, 8) + (q - (world.crowd() - 1) / 2.0) * 12.0, 2), {"id": gid})
	if is_boss:
		for i in randi_range(2, 4): world.drop_item("paper", position + Vector2(randf_range(-12, 12), 0))
		world.boss_fell(self)
	if fall(): return
	var tw := create_tween().set_parallel(true)
	_frame(8); tw.tween_property(spr, "modulate:a", 0.0, 0.3)            # 0.92.0: it falls in its hurt frame and fades (no squash)
	tw.chain().tween_callback(queue_free)
func fall() -> bool:
	## 1.18.0: a lord goes down slowly, lies there, and is gone. In every game: this one runs it, the others hear that it is dead ("die").
	if own_act("fall").is_empty(): return false
	state = S_DEAD; view = 0; tele = {}; extra.clear(); spr.position.y = 0.0; spr.modulate = Color.WHITE; perform("fall"); _act_look(0.0); _rim_tick(0.0); queue_redraw()
	var tw := create_tween(); tw.tween_method(func(s: float): act_t = s; _act_look(0.0), 0.0, 1.5, 1.5); tw.tween_property(spr, "modulate:a", 0.0, 0.5); tw.parallel().tween_property(shadow, "modulate:a", 0.0, 0.5); tw.tween_callback(queue_free); return true

# ---- 1.21.0: whom it goes for ----
var quarry = null                # whom it is after
var nearer_t := 0.0              # how long someone else has been nearer to it
func whom():
	## Whoever it is after now.
	if quarry != null and is_instance_valid(quarry) and not quarry.dead and not quarry.is_queued_for_deletion(): return quarry
	quarry = world.prey_of(position, is_boss); return quarry
func _after(dt: float):
	## It keeps to one hero, and turns to another only when they have been nearer for a while, or are a good deal nearer, and never in the middle of a blow.
	## (It used to go for whoever was nearest at every step: with a hero on either side of it, it turned from one to the other many times a second and shook.)
	var near = world.prey_of(position, is_boss)
	if not Net.on or near in world.decoys: quarry = near; nearer_t = 0.0; return near
	var now = whom()
	if now == near: nearer_t = 0.0; return now
	if now in world.decoys: quarry = near; nearer_t = 0.0; return near
	var a: float = now.position.distance_to(position); var b: float = near.position.distance_to(position)
	nearer_t += dt
	if state in [S_WINDUP, S_ATTACK]: return now
	if nearer_t > 1.4 or a - b > 56.0: quarry = near; nearer_t = 0.0
	return quarry

# ------------------------------------------------------------------ playing together
var went := Vector2.ZERO         # 1.21.0: how fast it is really moving, whatever moves it
func _going() -> Array:
	## 1.21.0: how it moves at this moment, so the other games can carry it on until the next word of it: [as it walks, as it was thrown (which wears off),
	## how much farther this move goes (-1: it does not say)]. Nothing at all while it stands, or if it was put somewhere else.
	var v := went.length()
	if v < 4.0 or v > 1200.0: return []
	var to := went / v; var thrown := clampf(kv.dot(to), 0.0, v); var far := -1.0
	if state == S_ATTACK and fight == null:
		if atk_kind == "charge": far = maxf(0.0, charge_left)
		elif atk_kind == "leap": far = position.distance_to(goal)
	return [(to * (v - thrown)).round(), (to * thrown).round(), roundf(far)]
func net_pack() -> Array:
	## Everything another game needs to show this creature as it is now.
	return [net_id, inst, position, hp, max_hp, state, dir, face, view, tele, extra.map(NetShow.warn), wind, wind_total, winded, roar, phase, show_bar, aggro, atk_kind, open_t, away_t, hit_run, hit_gap, fight.rollers.map(func(o): return [o.pos, String(o.get("prop", "crate")), o.dir.x < 0.0]) if fight != null else [],      # 0.90.0: the run of blows too, so a joiner sees the stun ring fill
		_more(), habit.net_pack() if habit != null else [], _going()]
func _more() -> Array:
	## 1.9.0: what is seldom so: [lookout, horned, hidden, its horn, hastened, striking, how high it is off the ground, who shields it, blinded, marked, how much more, frozen].
	var out := [lookout, horned, lurk, snappedf(horn_t, 0.01), snappedf(hasten_t, 0.1), snappedf(strike_t, 0.01), roundf(spr.position.y) if state == S_ATTACK else 0.0, linked.net_id if linked != null and is_instance_valid(linked) else "", snappedf(blind, 0.1), snappedf(mark_t, 0.1), mark_more, snappedf(chill, 0.1), act, act_d, act_h, snappedf(act_t, 0.01)]
	return [] if act == "" and out.slice(0, 12) == [false, false, false, 0.0, 0.0, 0.0, 0.0, "", 0.0, 0.0, 0.0, 0.0] else out

func net_take(e: Array) -> void:
	## 1.21.0: how fast it moves is said by the game that runs it. It used to be worked out here, from where this game had guessed it would be by now: one push and
	## it swung from side to side for as long as anything was said of it.
	var g: Array = e[26] if e.size() > 26 and e[26] is Array and (e[26] as Array).size() > 2 and e[26][0] is Vector2 and e[26][1] is Vector2 else []
	net_at = Time.get_ticks_msec() / 1000.0; net_vel = (g[0] as Vector2).limit_length(1200.0) if g.size() > 2 else Vector2.ZERO; net_kv = (g[1] as Vector2).limit_length(1200.0) if g.size() > 2 else Vector2.ZERO; net_far = float(g[2]) if g.size() > 2 else 0.0
	net_pos = e[2]; hp = e[3]; max_hp = e[4]; dir = e[6]; face = e[7]; view = e[8]; tele = e[9]; extra = e[10]; wind = e[11]; wind_total = e[12]; winded = e[13]; roar = e[14]; phase = e[15]; show_bar = maxf(show_bar, float(e[16])); aggro = e[17]; atk_kind = e[18]
	if e.size() > 19: open_t = float(e[19])
	if e.size() > 20: away_t = float(e[20])
	if e.size() > 22: hit_run = float(e[21]); hit_gap = float(e[22])
	if e.size() > 23: net_rolls = e[23]
	var m: Array = e[24] if e.size() > 24 else []
	if m.is_empty(): m = [false, false, false, 0.0, 0.0, 0.0, 0.0, "", 0.0, 0.0, 0.0, 0.0]
	var doing := String(m[12]) if m.size() > 14 else ""                 # 1.13.2: what it is acting out
	var into := clampf(float(m[15]), 0.0, 9.0) if m.size() > 15 else 0.0      # 1.18.0: and how far into it, so one blow after another shows as that
	if doing != act and knows_act(doing): perform(doing, clampf(float(m[13]) if doing != "" else 0.0, 0.0, 9.0), clampf(float(m[14]) if doing != "" else 0.0, 0.0, 400.0)); act_t = into if doing != "" else 0.0
	elif doing != "" and doing == act: act_d = clampf(float(m[13]), 0.0, 9.0); act_t = into if absf(act_t - into) > 0.2 else act_t
	lookout = m[0]; horned = m[1]; horn_t = float(m[3]); hasten_t = float(m[4]); strike_t = maxf(strike_t - 0.1, float(m[5])); net_lift = float(m[6]); linked = Net.cre.get(String(m[7])) if String(m[7]) != "" else null; blind = float(m[8]); mark_t = float(m[9]); mark_more = float(m[10]); chill = float(m[11])
	if lurk != bool(m[2]): lurk = bool(m[2]); visible = not lurk
	if e.size() > 25 and not (e[25] as Array).is_empty():
		if habit == null: habit = FoeHabit.shown_for(self)
		habit.net_take(e[25])
	_show_self(seen() and not (habit != null and habit.pile()))
	if state != S_DEAD: state = e[5]

func _puppet(dt: float) -> void:
	## Shown, not run: it goes where its own game says it is, and looks as that game says it looks.
	flash = max(0.0, flash - dt); show_bar = max(0.0, show_bar - dt); anim += dt
	var before := position
	if Time.get_ticks_msec() / 1000.0 - net_at < 0.18:               # 1.9.0: it goes on as it was going until the next word of it comes, so it moves as smoothly here as there
		var st := (net_vel + net_kv) * dt; net_kv = net_kv.lerp(Vector2.ZERO, minf(1.0, 13.0 * dt))      # 1.21.0: and what threw it wears off here as it does there (_live)
		if net_far >= 0.0: st = st.limit_length(net_far); net_far = maxf(0.0, net_far - st.length())
		net_pos += st
	position = net_pos if position.distance_to(net_pos) > 90.0 else position.lerp(net_pos, 1.0 - exp(-dt * 16.0))
	for e in extra:                                                   # and what lies on the ground fills, spreads and turns between one word and the next
		if float(e.get("wait", 0.0)) > 0.0: e["wait"] = float(e.wait) - dt; continue
		match String(e.kind):
			"surge": e.r = float(e.r) + float(e.v) * dt
			"beam": if float(e.warm) > 0.0: e.warm = float(e.warm) - dt
			"ringline", "post": pass
			_: e.t = minf(1.0, float(e.t) + dt / maxf(0.05, float(e.dur)))
		if String(e.kind) == "beam" and float(e.warm) <= 0.0: e.dir = (e.dir as Vector2).rotated(float(e.spin) * dt)
	if state == S_WINDUP: wind = minf(wind_total + 0.3, wind + dt)
	if tele.has("t") and state in [S_WINDUP, S_ATTACK]: tele.t = clampf(wind / maxf(0.05, float(tele.get("w", wind_total))) if state == S_WINDUP else float(tele.t) + dt / maxf(0.05, float(tele.get("w", 1.0))), 0.0, 1.0)
	hasten_t = maxf(0.0, hasten_t - dt); horn_t = maxf(0.0, horn_t - dt)
	if habit != null: habit.shown(dt)
	var went := position - before; backs = state == S_CHASE and aggro and went.dot(Vector2(face, 0.0) if view == 0 else Vector2(0.0, 1.0 if view == 1 else -1.0)) < -4.0 * dt      # 1.22.0: stepping back, here as there
	_look(dt, went.length() > 8.0 * dt); if not (act in LIFTS): spr.position.y = net_lift if net_lift != 0.0 else (0.0 if lift_was != 0.0 else spr.position.y)
	lift_was = net_lift; queue_redraw()
	if is_boss: _arena()
var struck_at := -99999           # when this game's hero last struck it
var net_at := 0.0; var net_vel := Vector2.ZERO; var net_kv := Vector2.ZERO; var net_far := -1.0; var net_lift := 0.0; var lift_was := 0.0
var net_rolls: Array = []
var ghost: BossFight               # 1.7.0: the arena of a fight another game runs, as it is shown here
func _arena() -> void:
	var line := {}
	for e in extra: if String(e.kind) == "ringline": line = e
	if ghost == null and not line.is_empty(): ghost = BossFight.shown_for(self, line)
	if ghost != null and line.is_empty(): no_ghost()
	if ghost != null: ghost.show_props(net_rolls); ghost.feel(get_physics_process_delta_time())
func no_ghost() -> void:
	if ghost != null: var g := ghost; ghost = null; g.unshow()
func _exit_tree() -> void: no_ghost()

func net_die() -> void:
	var was_src := Sfx.src; Sfx.src = global_position; _net_die_now(); Sfx.src = was_src      # what it sounds like depends on how far off it is (Sfx.src)
func _net_die_now() -> void:
	if state == S_DEAD: return
	no_ghost(); state = S_DEAD; tele = {}; extra.clear()             # 1.9.0: how it goes (the burst, the cry) comes with the rest of what is seen there (NetShow)
	if fall(): return
	var tw := create_tween().set_parallel(true)
	_frame(8); tw.tween_property(spr, "modulate:a", 0.0, 0.3); tw.chain().tween_callback(queue_free)      # 0.92.0: hurt frame and fade, no squash

func _death_fx() -> void:
	## 1.7.0: it goes in a burst and a puff of the ground it stood on, and what was in it rises and comes apart. A boss goes in a pillar of light.
	var ramp: String = FxSheet.RAMPS.get(String(sp.element), "sand"); var mid := position + Vector2(0, -radius)
	FxSheet.play(world.fx_root, "burst_big" if radius > 13.0 or is_boss else "burst", mid, ramp, {"world": world}); FxSheet.play(world.floor_fx, "dust_big" if radius > 13.0 or is_boss else "dust", position + Vector2(0, 3), FxDraw.ground_ramp(world, position))
	if String(sp.plan) == "blob": FxSheet.play(world.floor_fx, "splat", position, ramp)
	FxSheet.play(world.fx_root, "soul", position, "magic_teal" if String(sp.element) == "earth" else ramp, {"wait": 0.12, "flip": randf() < 0.5})
	if is_boss: FxSheet.play(world.fx_root, "pillar", position, ramp, {"wait": 0.25}); FxSheet.both(world, "wave_96", position, ramp, {"wait": 0.2})

func charge_trail() -> void:
	world.fx("dust", 4, position, 0, Color.WHITE, 18.0)

# ------------------------------------------------------------------ looks
func _look(dt: float, moving: bool) -> void:
	if state == S_DEAD: return                                       # 0.92.0: fallen (a puppet too): it keeps its hurt frame while it fades (a lord goes down on its own clock: fall)
	var guards: bool = habit != null and habit.body; var braced := false      # 1.18.1: one that blocks with its own body turns with its guard, slower than you can run
	if guards and state in [S_CHASE, S_IDLE, S_WANDER]:
		view = way_to(habit.guard); braced = habit.holds()
		if absf(habit.guard.x) > 0.15: face = signf(habit.guard.x)
	spr.flip_h = face < 0.0
	strike_t = max(0.0, strike_t - dt)
	var jolt := 0.0                                                  # 0.92.0: whole pixels only, never a squash, stretch or tilt of the drawing
	var facing: bool = blows and view != 0; if facing: spr.flip_h = false      # 1.17.0: it used to turn side-on to strike at someone below or above it
	spent_t = maxf(0.0, spent_t - dt)
	if state == S_WINDUP:                                             # 1.22.0: it draws back, and then it holds still: whoever holds still is about to strike
		var k := clampf(wind / maxf(0.05, cue_at()), 0.0, 1.0); _frame((_stand() if k < 0.2 else 19 + view * 2) if facing else (6 if k < 0.55 else 9))
	else:
		recoil = max(0.0, recoil - dt * 5.5)
		jolt = recoil_dir * (2.0 if recoil > 0.55 else (1.0 if recoil > 0.2 else 0.0))      # struck: knocked two pixels from the blow, then one, then back
		if flash > 0.0 or state == S_STUN or recoil > 0.35: _frame(_stand() if facing else (0 if braced else 8))
		elif strike_t > (0.06 if facing else 0.14) or state == S_ATTACK: _frame(20 + view * 2 if facing else 7)
		elif state == S_RECOVER and (spent_t > 0.0 or open_t > 0.35) and not is_boss: _frame(20 + view * 2 if facing else 10); jolt = 1.0 if int(anim * 5.0) % 3 == 0 else 0.0      # 1.22.0: bent over the end of its stroke, getting its breath: your moment
		elif strike_t > 0.0: _frame(_stand() if facing else 10)
		elif view != 0: _frame(_stand() if not moving else step_of(view, anim * (7.0 if state != S_WANDER else 4.5) * (-1.0 if backs else 1.0))); spr.flip_h = false
		elif moving: _frame(step_of(0, anim * (8.0 if state != S_WANDER else 5.0) * (-1.0 if backs else 1.0)))
		else: _frame(int(anim * 1.6) % 2)
	if guards: _show_guard()
	spr.scale = Vector2(base_scale, base_scale); spr.rotation = 0.0
	spr.offset = Vector2(jolt, foot_y + (roundf(sin(anim * 3.0) * 2.0) if fly else 0.0))      # a flyer bobs a whole pixel at a time
	_act_look(dt)
	# 0.55.0: a plain blow is acted out by the body: it draws back as it winds up, throws itself forward as it strikes (or kicks back as it shoots)
	if not is_boss and not (atk_kind in ["leap", "ambush"]) and not (atk_kind in CASTS) and state != S_STUN:
		var lean := Vector2.ZERO
		if state == S_WINDUP: var k := clampf(wind / maxf(0.05, cue_at()), 0.0, 1.0); lean = -dir * 6.0 * (1.0 - (1.0 - k) * (1.0 - k))      # back, and there it stays until it strikes
		elif strike_t > 0.0: lean = dir * (-3.0 if atk_kind in ["spit", "burst", "volley", "nova", "spin", "net", "harpoon"] else 5.0) * (strike_t / 0.3)
		spr.position = spr.position.lerp(lean.round(), minf(1.0, dt * 30.0))
	elif not is_boss and atk_kind != "leap": spr.position = spr.position.lerp(Vector2.ZERO, minf(1.0, dt * 30.0))
	var col := Color.WHITE
	if flash > 0.0: col = Color(8, 8, 8) if not is_boss else Color(1.7, 1.6, 1.5)      # 1.7.0: a boss is too big to blink out white at every blow: it brightens
	elif state == S_STUN: col = Color(0.75, 0.8, 1.0)
	if hasten_t > 0.0 and int(anim * 6.0) % 3 == 0 and flash <= 0.0: col = Color(col.r * 1.25, col.g * 1.15, col.b * 0.8, col.a)      # rallied: a warm flicker
	_rim_tick(col.a)
	spr.modulate = col; FxDraw.flash_on(spr, flash > 0.0)      # 0.92.0: a blow turns it one clean white for its frames (Color(8, 8, 8) alone left coloured fringes)
	if aura != null: aura.modulate.a = (0.62 + 0.14 * sin(anim * 2.2)) * (0.0 if state == S_DEAD else 1.0)
	if inst.v >= 2:
		spark_t -= dt
		if spark_t <= 0.0:
			spark_t = [0, 0, 0.9, 0.5, 0.25][inst.v]; Net.hushed += 1        # (each game gives it its own glitter)
			world.fx("sparkle", 3, position + Vector2(randf_range(-radius, radius), -randf_range(0, radius * 2.0)), 0, DB.RARITY_COL[inst.v].lightened(0.5), 9.0); Net.hushed -= 1
	queue_redraw()

## 1.22.0: what says that a blow is coming is the enemy itself, in three steps, the same for all of them. Drawing back: a thin dim red edge. The flash (CUE before
## the blow lands): it goes white and then red all over, for a tenth of a second. Then it holds, with a bright double edge, until it strikes. A spell gathers in
## the color of its element and does not flash: where it comes down shows on the ground. All of it is drawn over whatever a fight throws up (1.13.1).
var edge: Sprite2D = null; var blaze: Sprite2D = null
static var _edge_mats := {}
static func edge_mat(inner: Color, outer: Color) -> ShaderMaterial:
	var key := inner.to_html() + outer.to_html()
	if not _edge_mats.has(key):
		var sh: Shader = _edge_mats.get("sh")
		if sh == null:
			sh = Shader.new(); sh.code = "shader_type canvas_item;\nrender_mode unshaded;\nuniform vec4 one; uniform vec4 two; varying float see;\nvoid vertex() { see = COLOR.a; }\nvoid fragment() {\n	vec2 p = TEXTURE_PIXEL_SIZE; vec2 x = vec2(p.x, 0.0); vec2 y = vec2(0.0, p.y);\n	float me = texture(TEXTURE, UV).a;\n	float a = max(max(texture(TEXTURE, UV + x).a, texture(TEXTURE, UV - x).a), max(texture(TEXTURE, UV + y).a, texture(TEXTURE, UV - y).a));\n	float b = max(max(max(texture(TEXTURE, UV + x + x).a, texture(TEXTURE, UV - x - x).a), max(texture(TEXTURE, UV + y + y).a, texture(TEXTURE, UV - y - y).a)), max(max(texture(TEXTURE, UV + x + y).a, texture(TEXTURE, UV - x - y).a), max(texture(TEXTURE, UV + x - y).a, texture(TEXTURE, UV - x + y).a)));\n	vec4 c = a > 0.5 ? one : (b > 0.5 ? two : vec4(0.0)); COLOR = vec4(c.rgb, me > 0.5 ? 0.0 : c.a * see);\n}"; _edge_mats["sh"] = sh
		var m := ShaderMaterial.new(); m.shader = sh; m.set_shader_parameter("one", inner); m.set_shader_parameter("two", outer); _edge_mats[key] = m
	return _edge_mats[key]
static func blaze_mat(c: Color) -> ShaderMaterial:
	var key := "f" + c.to_html()
	if not _edge_mats.has(key):
		var sh := Shader.new(); sh.code = "shader_type canvas_item;\nrender_mode unshaded;\nuniform vec4 one;\nvoid fragment() { COLOR = vec4(one.rgb, step(0.5, texture(TEXTURE, UV).a) * one.a); }"
		var m := ShaderMaterial.new(); m.shader = sh; m.set_shader_parameter("one", c); _edge_mats[key] = m
	return _edge_mats[key]
const RED := Color("ff4434")
func since_cue() -> float: return wind - cue_at() if tells() else -1.0      # how long ago it flashed (below nothing: not yet, or it does not)
func _rim_tick(see: float) -> void:
	var on: bool = state == S_WINDUP and see > 0.5 and wind_total > 0.0 and not is_deco() and seen() and wind < wind_total + 0.2      # (a boss may keep the pose for a string of throws: the light goes with the first)
	if not on:
		if edge != null: edge.visible = false; blaze.visible = false
		return
	if edge == null:
		blaze = Sprite2D.new(); edge = Sprite2D.new()
		for q in [blaze, edge]: q.centered = spr.centered; q.z_as_relative = false; q.z_index = 60; spr.add_child(q)
	var ago := since_cue(); var tone := String(tele.get("col", "")); var fades := 1.0
	if atk_kind in CASTS or tone != "":                               # a spell, a shout, a mending: its own color, breathing
		var c: Color = Color("8af07a") if tone == "heal" else (Color("ffd24a") if tone == "buff" else (ELEM_COL[sp.element] as Color)); edge.material = edge_mat(c, Color(c, 0.0)); fades = 0.55 + 0.35 * sin(anim * 14.0)
	elif ago < 0.0: edge.material = edge_mat(Color("d8402e"), Color("d8402e", 0.0)); fades = clampf(0.25 + 0.6 * wind / maxf(0.05, cue_at()), 0.0, 0.85)
	else: edge.material = edge_mat(Color("fff4d8"), RED)
	blaze.visible = ago >= 0.0 and ago < 0.12
	if blaze.visible: blaze.material = blaze_mat(Color(RED, 0.5) if is_boss else (Color.WHITE if ago < 0.045 else RED))      # (one of the big ones is not blotted out: it reddens)
	edge.visible = true; edge.modulate = Color(1, 1, 1, snappedf(fades, 0.05))
	for r in [edge, blaze]:
		r.offset = spr.offset; r.flip_h = spr.flip_h
		if r.texture != spr.texture: r.texture = spr.texture; r.hframes = spr.hframes; r.vframes = spr.vframes
		r.region_enabled = spr.region_enabled; r.region_rect = spr.region_rect; r.frame = spr.frame
func is_deco() -> bool: return spar

func _plate(top: float) -> void:
	## Very little is written over anything. An enemy: a red mark and its level, and a wisp for each creature it has eaten.
	## A creature: a gem if it is something better than common. Names show only under the pointer.
	if state == S_DEAD or is_boss or spar or inst.has("straw") or inst.has("prop") or world.player == null: return      # (1.22.0: a boss's jars, eggs and scarecrows have no level and no name)
	var f: Font = DB.fonts["Jersey10-Regular"]; var d: float = position.distance_to(world.player.position)
	var y := top - 4.0 - (5.0 if show_bar > 0.0 else 0.0); var mp := get_global_mouse_position(); var md: float = mp.distance_to(global_position + Vector2(0, top * 0.5)); var over: bool = md < max(16.0, radius + 8.0); var quiet := false
	if is_foe:
		if d > 150.0 or (aggro and int(sp.tier) < 3): return           # 1.22.0: in a fight only the one who gives the orders keeps its mark. What you need to see of the others is what they do
		if aggro: _crown(roundf(y)); return
		for o in world.creatures:                                     # 1.8.0: in a crowd of one level it is said once, over whoever leads it; and the pointer names one of them, not all
			if o == self or not is_instance_valid(o) or not o.is_foe or o.state == S_DEAD or o.position.distance_to(position) > 52.0: continue
			if over and mp.distance_to(o.global_position + Vector2(0, -o.drawn_h * 0.5)) < md: over = false
			if o.away_t <= 0.0 and not o.lurk and o.shown_level() == shown_level() and (int(o.sp.tier) > int(sp.tier) or (int(o.sp.tier) == int(sp.tier) and o.get_instance_id() < get_instance_id())): quiet = true
		var txt := str(shown_level()); var tw := f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x if not quiet or over else -3.0; var x0 := -(tw + 9.0 + fed * 6.0) / 2.0
		x0 = floorf(x0); y = roundf(y)                                 # 0.92.0: the marks sit on whole pixels, in palette colours (ink 1, magic_red, gold, magic_teal)
		var lead: bool = int(sp.tier) >= 3
		_diamond(Vector2(x0 + 3, y - 1), 3, Color("ff5a5a") if not lead else Color("fec665"), Color("feb0a0") if not lead else Color("fee0b8"))
		if lead:                                                      # gold, and crowned: this one gives the orders
			draw_rect(Rect2(x0, y - 9, 7, 3), PLATE_INK); draw_rect(Rect2(x0 - 1, y - 10, 3, 3), PLATE_INK); draw_rect(Rect2(x0 + 2, y - 11, 3, 4), PLATE_INK); draw_rect(Rect2(x0 + 5, y - 10, 3, 3), PLATE_INK)
			draw_rect(Rect2(x0 + 1, y - 8, 5, 1), Color("fec665")); draw_rect(Rect2(x0, y - 9, 1, 1), Color("fec665")); draw_rect(Rect2(x0 + 3, y - 10, 1, 2), Color("fec665")); draw_rect(Rect2(x0 + 6, y - 9, 1, 1), Color("fec665"))
		if not quiet or over: draw_string_outline(f, Vector2(x0 + 9, y + 3), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 3, PLATE_INK); draw_string(f, Vector2(x0 + 9, y + 3), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("feb0a0"))
		for k in fed:                                                 # a wisp for each creature it has eaten: a small round teal bead
			var wx := x0 + 12.0 + ceilf(tw) + k * 6.0
			draw_rect(Rect2(wx, y - 3, 3, 5), PLATE_INK); draw_rect(Rect2(wx - 1, y - 2, 5, 3), PLATE_INK); draw_rect(Rect2(wx, y - 2, 3, 3), Color("48dccc")); draw_rect(Rect2(wx, y - 2, 1, 1), Color("b3feeb"))
		if over: draw_string_outline(f, Vector2(-90, y - 9), sp.name, HORIZONTAL_ALIGNMENT_CENTER, 180, 16, 3, PLATE_INK); draw_string(f, Vector2(-90, y - 9), sp.name, HORIZONTAL_ALIGNMENT_CENTER, 180, 16, Color("feb0a0"))
		return
	var rc: Color = GEM_LIT[clampi(int(inst.v), 0, GEM_LIT.size() - 1)]
	if inst.v >= 1:
		var gy := roundf(top - 6.0 + roundf(sin(anim * 3.0) * 1.5))      # 0.92.0: bobs a whole pixel at a time
		_diamond(Vector2(0, gy), 3, DB.RARITY_COL[inst.v], rc)          # 0.92.0: a gem of whole pixels in its rarity's palette steps
	if over and d < 150.0 and not aggro:                              # (nor in a fight, where the pointer is always over something)
		var nm := "%s  Lv %d" % [G.inst_name(inst), shown_level()]
		draw_string_outline(f, Vector2(-90, roundf(y) - 12), nm, HORIZONTAL_ALIGNMENT_CENTER, 180, 16, 3, PLATE_INK); draw_string(f, Vector2(-90, roundf(y) - 12), nm, HORIZONTAL_ALIGNMENT_CENTER, 180, 16, rc)

func _crown(y: float) -> void:
	draw_rect(Rect2(-4, y - 3, 7, 3), PLATE_INK); draw_rect(Rect2(-5, y - 4, 3, 3), PLATE_INK); draw_rect(Rect2(-2, y - 5, 3, 4), PLATE_INK); draw_rect(Rect2(1, y - 4, 3, 3), PLATE_INK)
	draw_rect(Rect2(-3, y - 2, 5, 1), Color("fec665")); draw_rect(Rect2(-4, y - 3, 1, 1), Color("fec665")); draw_rect(Rect2(-1, y - 4, 1, 2), Color("fec665")); draw_rect(Rect2(2, y - 3, 1, 1), Color("fec665"))
const PLATE_INK := Color("1f1a28")      # 0.92.0: ink 1, the outline of the marks over a creature
const GEM_LIT := [Color("cac9cf"), Color("add69a"), Color("9ebeff"), Color("d299f1"), Color("feddae")]      # 0.92.0: each rarity's lightest step
func shown_level() -> int:
	## 1.7.0: its level as a hero counts levels (G.rec_level), and never less than its zone's: helpers a boss calls in are weaker, but a 3 in the desert read as a mistake.
	return G.rec_level(maxi(int(inst.lvl), world.level_at(position)))

func _diamond(c: Vector2, r: int, fill: Color, lit: Color) -> void:
	## 0.92.0: a small diamond of whole pixels: an ink edge, its body, and its upper left facet catching the light.
	for dy in range(-r - 1, r + 2):
		var hw: int = r + 1 - absi(dy); draw_rect(Rect2(c.x - hw, c.y + dy, hw * 2 + 1, 1), PLATE_INK)
	for dy in range(-r, r + 1):
		var hw: int = r - absi(dy); draw_rect(Rect2(c.x - hw, c.y + dy, hw * 2 + 1, 1), fill)
		if dy < 0: draw_rect(Rect2(c.x - hw, c.y + dy, hw + 1 if dy < -1 else hw, 1), lit)

func _draw() -> void:
	if habit != null and habit.pile(): habit.draw(get_canvas_item(), 0.0); return
	if away_t > 0.0: return                                          # off the field: nothing of it is drawn
	if is_boss and warded():                                         # shielded: a pale shell round it, and a thread to each thing that holds it up
		var wr := roundf(radius + 9.0 + sin(anim * 4.0)); var wc := Vector2(0, roundf(-radius * 0.7))      # 0.92.0: in whole pixels, in palette colours
		FxDraw.ring(get_canvas_item(), wc, wr, wr, 1, FxDraw.c("ice", 3, 0.8))
		for wd in wards:
			if is_instance_valid(wd) and wd.state != S_DEAD: FxDraw.line(get_canvas_item(), wc, (wd.position - position + Vector2(0, -10)).round(), FxDraw.c("ice", 3, 0.35))
	var top := -drawn_h - 7 - (7 if fly else 0)                      # 0.92.0: drawn_h is the height drawn (its sheet's own size)
	if show_bar > 0.0 and state != S_DEAD and not is_boss:
		var w := 2.0 * roundf((18.0 + radius) / 2.0); draw_rect(Rect2(-w / 2 - 1, top - 1, w + 2, 4), Color("1a1220"))      # 0.92.0: an even width, so the bar sits on whole pixels
		draw_rect(Rect2(-w / 2, top, ceilf(w * clampf(hp / max_hp, 0.0, 1.0)), 2), Color("6ae0d0") if weak else Color("e04848"))
	_plate(top)
	if habit != null: habit.draw(get_canvas_item(), top)
	if lookout and state != S_DEAD:                                  # 1.1.0: a lookout carries its party's pennant on its back, so you can pick it out
		var px := roundf(-face * (radius * 0.5 + 2.0)); var py := roundf(-drawn_h - 9.0)
		draw_rect(Rect2(px - 1, py - 1, 3, drawn_h * 0.6 + 10.0), Color("1a1220")); draw_rect(Rect2(px, py, 1, drawn_h * 0.6 + 8.0), Color("8a5a34"))
		var wv := 1.0 if int(anim * 5.0) % 2 == 0 else 0.0; var fd := -face
		draw_colored_polygon(PackedVector2Array([Vector2(px, py - 1), Vector2(px + fd * 10.0, py + 2 + wv), Vector2(px, py + 7)]), Color("1a1220"))
		draw_colored_polygon(PackedVector2Array([Vector2(px + fd, py), Vector2(px + fd * 8.0, py + 2 + wv), Vector2(px + fd, py + 5)]), Color("d8362f") if not horned else Color("7a6a6a"))
	if horn_t > 0.0 and state != S_DEAD:                              # raising the alarm: a gauge filling over it, and the sound going out from it
		var hk := 1.0 - horn_t / HORN_TIME; var hw := 22.0
		draw_rect(Rect2(-hw / 2 - 1, top - 8, hw + 2, 5), Color("1a1220")); draw_rect(Rect2(-hw / 2, top - 7, ceilf(hw * hk), 3), Color("ffd24a"))
		for i in 3:
			var hr := roundf(radius + 6.0 + fmod(anim * 26.0 + i * 9.0, 27.0))
			FxDraw.ring(get_canvas_item(), Vector2(face * 6.0, -drawn_h * 0.55), hr, hr, 1, FxDraw.c("magic_gold", 3, clampf(1.0 - (hr - radius - 6.0) / 27.0, 0.0, 1.0) * 0.8), -0.7 if face > 0.0 else PI - 0.7, 0.7 if face > 0.0 else PI + 0.7)
	var sf := stun_frac()
	if sf > 0.0:                                                     # 0.90.0: the run of blows toward a stun, as a gold ring on the ground that fills, and fades as the run goes cold (it was "12 / 30 hits" written on the boss bar)
		var fade := clampf((4.0 - hit_gap) / 1.5, 0.0, 1.0); var rr := radius + 16.0      # the front half of a ring on the ground, outside its glow, filling left to right like a gauge: the back half would be hidden behind it
		var gci := get_canvas_item(); var ga := PI - PI * sf; rr = roundf(rr)      # 0.92.0: in whole pixels (FxDraw): a dark groove, the gold filling it, a bright bead at its end
		FxDraw.ring(gci, Vector2(0, 2), rr + 1.0, rr * 0.5 + 1.0, 3, FxDraw.c("shadow", 0, 0.6 * fade), 0.0, PI)
		FxDraw.ring(gci, Vector2(0, 2), rr, rr * 0.5, 2, FxDraw.c("magic_gold", 2, fade), ga, PI)
		FxDraw.px(gci, Vector2(cos(ga) * rr, 2.0 + sin(ga) * rr * 0.5), FxDraw.c("magic_gold", 4, fade), 2)
	if (winded > 0.0 or state == S_STUN) and state != S_DEAD:         # stunned (0.66.2: any enemy, and no word): three motes turning over its head
		for i in 3:
			var a := anim * 5.0 + i * TAU / 3.0; draw_rect(Rect2(roundf(cos(a) * 9.0) - 1, roundf(top - 4 + sin(a) * 3.0) - 1, 3, 3), Color("1a1220")); draw_rect(Rect2(roundf(cos(a) * 9.0), roundf(top - 4 + sin(a) * 3.0), 1, 1), Color("ffe08a"))
	if hasten_t > 0.0 and state != S_DEAD:                            # rallied: an orange mark rising over it while it lasts
		var ry := roundf(top - 13.0 - fmod(anim * 10.0, 5.0))      # 0.92.0: on whole pixels
		draw_colored_polygon(PackedVector2Array([Vector2(-4, ry + 4), Vector2(4, ry + 4), Vector2(0, ry - 2)]), Color("1a1220")); draw_colored_polygon(PackedVector2Array([Vector2(-2, ry + 3), Vector2(2, ry + 3), Vector2(0, ry)]), Color("ff9a4a"))
	if open_t > 0.0 and winded <= 0.0 and state != S_DEAD:            # left open after a big move: a small gold mark dropping onto its head (1.22.0: and nothing on the ground; its body hangs in the end of the blow)
		var oy := roundf(top - (18.0 if is_foe and int(sp.tier) >= 3 else 9.0) + fmod(anim * 10.0, 4.0))      # 0.92.0: on whole pixels
		draw_colored_polygon(PackedVector2Array([Vector2(-4, oy - 4), Vector2(4, oy - 4), Vector2(0, oy + 2)]), Color("1a1220")); draw_colored_polygon(PackedVector2Array([Vector2(-2, oy - 3), Vector2(2, oy - 3), Vector2(0, oy)]), Color("ffd24a"))
	if weak and state != S_DEAD:
		for i in 3:
			var a := anim * 4.0 + i * TAU / 3.0
			draw_rect(Rect2(roundf(cos(a) * (radius + 3)) - 1, roundf(top + 7 + sin(a) * 2.5) - 1, 2, 2), Color("a8f0ff"))
	if state == S_STUN:
		for i in 3:
			var a := anim * 7.0 + i * TAU / 3.0
			draw_rect(Rect2(roundf(cos(a) * (radius + 2)) - 1, roundf(top + 7 + sin(a) * 2.0) - 1, 2, 2), Color("fff6a0"))
	if state == S_TAMING:
		var k: float = 1.0 - clampf(world.player.channel_t / 0.8, 0.0, 1.0)
		var tr := roundf(radius + 8.0); FxDraw.ring(get_canvas_item(), Vector2(0, roundf(-radius)), tr, tr, 2, FxDraw.c("leaf", 4), -PI / 2, -PI / 2 + TAU * k)      # 0.92.0: in whole pixels
