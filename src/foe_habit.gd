class_name FoeHabit
extends RefCounted
## 1.8.0: how an enemy fights besides its blows. The first region's have none: they teach you to read a wind-up. From the second region on each has a
## habit that asks something of you, and further on more of them do:
##   shell: carries a shield before it. Go round it, strike as it strikes, or break it with a heavy blow. (1.18.1: an animal blocks with itself: OWN.)
##   plates: its first few blows only crack its plates. Heavy blows crack two.          burst: swells and bursts where it falls. Step away.
##   pack: gets behind you while another holds you, and is quicker at your back.         burrow: goes under and comes up behind you.
##   link: keeps an ally from harm while its thread holds. Strike it first.              rise: falls to bones and gets up once. Break the bones.
##   dodge: springs aside from a swing and strikes back. Wait, or let it come to you.    counter: waits for your blow with its weapon up. Hold off.
##   blaze: catches fire at half its health, and leaves flames where it runs.
const OF := {"foe_gourd": "burst", "foe_snapper": "shell", "foe_brineeel": "burrow", "foe_deckhand": "pack", "foe_lizard": "pack", "foe_bogwitch": "link", "foe_gulper": "shell",
	"foe_rotter": "burst", "foe_moldcrawler": "burst", "foe_sporehulk": "plates", "foe_sporepriest": "link",
	"foe_marauder": "dodge", "foe_dusthyena": "pack", "foe_vulture": "dodge", "foe_howler": "link", "foe_raider": "shell", "foe_scarab": "burrow", "foe_dunestalker": "burrow", "foe_hexer": "link",
	"foe_bonepicker": "rise", "foe_bonehound": "rise", "foe_gravewarden": "shell", "foe_gravewisp": "dodge",
	"foe_cultist": "burst", "foe_cinder": "counter", "foe_magmahound": "blaze", "foe_slaggolem": "plates", "foe_ghoul": "dodge", "foe_cutter": "counter", "foe_shardstalker": "shell", "foe_prismeye": "link",
	"foe_rimestalker": "dodge", "foe_troll": "plates", "foe_yeti": "plates", "foe_chillwraith": "link"}
const TIP := {"shell": "Its shield blocks attacks from the front. Get behind it, or break it with a heavy attack.", "plates": "Its armor absorbs your first few hits. Heavy attacks break it twice as fast.",
	"burst": "It swells up when it dies. Step away before it explodes.", "pack": "They work together. One holds you while another gets behind you.", "burrow": "It dug underground. Watch the dirt and keep moving.",
	"link": "It is shielding an ally through that thread. Kill it first.", "rise": "Skeletons get back up. Break the bone pile before they do.", "dodge": "It jumps away when you swing. Let it come to you, or attack right after it lands.",
	"counter": "It is ready to counter your next attack. Wait until it lowers its weapon.", "blaze": "It catches fire when it is hurt. Stay out of the flames it leaves behind."}
const HINT := {"shell": "Attack it from behind.", "plates": "Heavy attacks break its armor.", "burst": "Explodes when it dies.", "pack": "Tries to get behind you.", "burrow": "Digs, and comes up behind you.", "link": "Shields an ally. Attack it first.",
	"rise": "Break its bones or it rises again.", "dodge": "Jumps away when you swing.", "counter": "Don't attack while it glows.", "blaze": "Catches fire at half health."}
## 1.18.1: what each of them blocks with when it is a part of its own body (it used to hold up a round shield, a thing no crab has): painted on it by
## art_src/art171_beasts.py, with a second sheet, <name>_open, for while it is broken. It turns the way it guards (Creature._look): what you see of it is
## where it is safe from you. [what the tip calls it, what flies off it when it is struck].
const OWN := {"foe_snapper": ["claw blocks", "cloth_red"], "foe_gulper": ["plates block", "bark_pale"], "foe_shardstalker": ["crystals block", "crystal_blue"]}
var c: Creature
var body := false             # whether it is one of those
var kind := ""
var cd := 2.0
var on := 0.0                 # a stance, a dive, a hop, a fall: how long it has left
var plates := 0
var broken := 0.0
var used := false
var guard := Vector2.RIGHT    # where the shield faces: it turns slower than you can run
var ally: Creature = null
var trail := 0.0
var said := false

static func make(who: Creature) -> FoeHabit:
	if not OF.has(String(who.inst.sp)) or who.is_boss or who.inst.has("ward") or who.inst.has("risen") or who.inst.has("cub"): return null      # (a boss's helpers keep to their blows: the boss is enough to watch)
	if String(OF[String(who.inst.sp)]) == "rise" and who.world != null and String(who.world.zone.get("locks", "")) == "gravelight": return null      # in the Ossuary it is the grave lights that raise them
	var h := FoeHabit.new(); h.c = who; h.kind = String(OF[String(who.inst.sp)]); h.cd = randf_range(1.5, 3.5); h.body = OWN.has(String(who.inst.sp)); h.guard = Vector2(who.face, 0.0)
	if h.kind == "plates": h.plates = 4 if int(who.sp.tier) >= 3 else 3
	return h

# 1.9.0: playing together, the other games are shown the same habit: where the shield faces, how many plates are left, whose thread it holds.
static func shown_for(who: Creature) -> FoeHabit:
	var h := FoeHabit.new(); h.c = who; h.kind = String(OF.get(String(who.inst.sp), "")); h.used = true; h.body = OWN.has(String(who.inst.sp)); return h
func net_pack() -> Array:
	return [snappedf(guard.angle(), 0.02), plates, broken > 0.0, snappedf(on, 0.02), ally.net_id if ally != null and is_instance_valid(ally) else "", used]
func net_take(e: Array) -> void:
	guard_to = float(e[0]); plates = int(e[1]); broken = 1.0 if e[2] else 0.0; on = float(e[3]); used = bool(e[5]); ally = Net.cre.get(String(e[4])) if String(e[4]) != "" else null
	if c.world.player != null and c.aggro and c.position.distance_to(c.world.player.position) < 70.0 and (kind in ["shell", "plates"] or on > 0.0 or ally != null): _tell()
var guard_to := 0.0
func shown(dt: float) -> void:
	guard = guard.rotated(clampf(wrapf(guard_to - guard.angle(), -PI, PI), -6.0 * dt, 6.0 * dt)); on = maxf(0.0, on - dt)

func _tell() -> void:
	if said: return
	said = true
	if body: G.tip("habit_" + String(c.inst.sp), "Its %s attacks from the front. Get behind it, or use a heavy attack." % String(OWN[String(c.inst.sp)][0]))
	else: G.tip("habit_" + kind, String(TIP[kind]))
func holds() -> bool:
	## Whether its shield is up, and would take a blow from the front.
	return kind == "shell" and broken <= 0.0 and c.state in [Creature.S_CHASE, Creature.S_IDLE, Creature.S_WANDER]

func tick(dt: float, pl, to: Vector2, d: float) -> bool:
	## Once a tick, before it decides anything. True if the habit has it for now.
	cd -= dt; broken = maxf(0.0, broken - dt)
	match kind:
		"shell":
			var want := to.normalized() if d > 1.0 else guard; guard = guard.rotated(clampf(guard.angle_to(want), -2.3 * dt, 2.3 * dt))
			if d < 60.0 and c.aggro: _tell()
		"plates":
			if d < 60.0 and c.aggro: _tell()
		"dodge":
			on = maxf(0.0, on - dt)
			if cd <= 0.0 and c.aggro and c.state in [Creature.S_CHASE, Creature.S_WANDER] and pl.state == pl.ATTACK and d < 58.0 + c.radius and pl.tool == "" and absf(pl.aim.angle_to(-to)) < 1.1:
				cd = randf_range(2.4, 3.4)
				if randf() < 0.75:
					var side: Vector2 = to.orthogonal().normalized() * (1.0 if randf() < 0.5 else -1.0)
					if not c.world.free_at(c.position + side * 34.0, c.radius * 0.6, c.fly): side = -side
					on = 0.24; c.kv = (side - to.normalized() * 0.45).normalized() * 540.0; c.cd = 0.18; c.world.fx("dust", 4, c.position, 0, Color.WHITE, 16.0, 1.0); Sfx.play("dash", 0.45, 0.2); _tell()
		"counter":
			if on > 0.0:
				on -= dt; c.face = 1.0 if to.x > 0.0 else -1.0; c._look(dt, false); c.queue_redraw()
				if on <= 0.0: cd = randf_range(4.0, 6.0); c.cd = 0.2
				return on > 0.0
			if cd <= 0.0 and c.aggro and c.state == Creature.S_CHASE and d < 84.0: on = 1.5; _tell(); Sfx.play("glint", 0.6)
		"burrow":
			if on > 0.0:
				on -= dt; var spot: Vector2 = pl.position - (pl.aim as Vector2) * 26.0
				if on > 0.35: c.position = c.world.slide(c.position, (spot - c.position).limit_length(175.0 * dt), c.radius * 0.5, false)
				trail -= dt
				if trail <= 0.0: trail = 0.09; c.world.fx("dust", 4, c.position, 0, Color.WHITE, 16.0, 0.9)
				if on <= 0.0:                                          # up it comes, with a mark on the ground
					c.away_t = 0.0; c._show_self(true); cd = randf_range(5.0, 7.5); c.world.fx("dust", 4, c.position, 0, Color.WHITE, 16.0, 1.6); c.force_kind = "slam"; c._windup(pl.position - c.position)
				else: c.away_t = 1.0
				return true
			if cd <= 0.0 and c.aggro and c.state == Creature.S_CHASE and d > 26.0 and d < 170.0 and not c.world.on_boards(c.position):
				on = 1.35; c.away_t = 1.0; c._show_self(false); c.world.fx("dust", 4, c.position, 0, Color.WHITE, 16.0, 1.6); Sfx.play("rustle", 0.7); _tell(); return true
		"link":
			if broken > 0.0: _untie(); return false
			if ally != null and (not is_instance_valid(ally) or ally.state == Creature.S_DEAD or ally.position.distance_to(c.position) > 190.0): _untie()
			if ally == null and cd <= 0.0 and c.aggro:
				cd = 0.6; var bd := 150.0
				for o in c.world.creatures:
					if not is_instance_valid(o) or o.is_queued_for_deletion() or o == c or not o.is_foe or o.is_boss or o.state == Creature.S_DEAD or o.linked != null or (o.habit != null and o.habit.kind == "link"): continue
					var od: float = o.position.distance_to(c.position)
					if od < bd: bd = od; ally = o
				if ally != null: ally.linked = c; _tell(); Sfx.play("ward", 0.4)
			c.queue_redraw()
		"rise":
			if on > 0.0:
				on -= dt; c.queue_redraw()
				if on <= 0.0:
					c.hp = c.max_hp * 0.5; c.state = Creature.S_CHASE; c.cd = 0.5; c._show_self(true); c.show_bar = 3.0; FxSheet.play(c.world.floor_fx, "pillar", c.position, "magic_green"); Sfx.play(DB.CRY[c.sp.plan], 0.5, 0.2)
				return true
		"blaze":
			if not used and c.hp < c.max_hp * 0.5 and c.aggro: used = true; c.spd *= 1.25; _tell(); FxSheet.play(c.world.fx_root, "pillar", c.position, "fire"); Sfx.play("boom", 0.4)
			if used:
				trail += c.position.distance_to(guard); guard = c.position      # guard here: where it was
				if trail > 26.0 and trail < 400.0:
					trail = 0.0; UnderThing.drop(c.world, "flame", c.position, c.atk * 0.35)
				elif trail >= 400.0: trail = 0.0
	return false

func steer(dt: float, move: Vector2, pl, to: Vector2, d: float, want: float) -> Vector2:
	## While it closes on you: where a pack hunter or a thread holder would rather be.
	match kind:
		"pack":
			var other: Creature = null; var bd := 210.0
			for o in c.world.creatures:
				if not is_instance_valid(o) or o == c or not o.is_foe or not o.aggro or o.state == Creature.S_DEAD: continue
				var od: float = o.position.distance_to(pl.position)
				if od < bd and (od < d or o.get_instance_id() < c.get_instance_id()): bd = od; other = o
			if absf((pl.aim as Vector2).angle_to(-to)) > 1.9: c.cd -= dt * 0.8      # your back is turned
			if other == null: return move
			_tell(); var spot: Vector2 = pl.position + (pl.position - other.position).normalized() * (want + 8.0); var go := spot - c.position
			if go.length() < 10.0: return move
			var arc: Vector2 = go.normalized()
			if d < want + 34.0 and arc.dot(to.normalized()) > 0.5: arc = (to.orthogonal().normalized() * signf(to.cross(go) if absf(to.cross(go)) > 0.01 else 1.0) + to.normalized() * clampf((d - want - 16.0) / 20.0, -1.0, 0.6)).normalized()      # round you, not through you
			return arc * c.spd * 1.08
		"link":
			if d < 92.0 and ally != null: return (-to.normalized() + to.orthogonal().normalized() * c.orbit * 0.5).normalized() * c.spd * 0.9
	return move

func struck(knock: Vector2, crit: bool) -> float:
	## What a blow is worth against it: 1 the whole of it, less if the habit takes some, -1 if it never lands.
	var hard := knock.length() >= 140.0
	match kind:
		"dodge": return -1.0 if on > 0.0 else 1.0
		"burrow": return -1.0 if on > 0.0 else 1.0
		"counter":
			if on <= 0.0: return 1.0
			on = 0.0; cd = randf_range(4.5, 6.5); var pl = c.whom(); var to: Vector2 = pl.position - c.position
			c.world.fx("ring", 5, c.position + Vector2(0, -c.radius), 0, Color("ffe08a"), 20.0, 1.4); Sfx.play("block", 0.9); FxSheet.blow(c.world, c.blow_kind(), c.position + Vector2(0, -c.radius * 0.6) + to.normalized() * 12.0, to.normalized(), ""); c.strike_t = 0.3
			if to.length() < 74.0: pl.take_hit(c.atk * 1.15, c.position, c)
			return -1.0
		"shell":
			if not holds() or knock.length() < 1.0 or absf(guard.angle_to(-knock)) > 1.2: return 1.0
			if body:                                                    # chips of what it is made of, more of them when it breaks
				var cp := String(OWN[String(c.inst.sp)][1]); c.world.spray(c.position + guard * 10.0 + Vector2(0, -c.radius), guard, 16 if hard else 6, FxDraw.c(cp, 4 if hard else 3), 120.0 if hard else 90.0); Sfx.play("mine" if hard else "clack", 0.6, 0.15)
			if hard:
				broken = 3.2; c.world.fx("ring", 5, c.position + guard * 9.0 + Vector2(0, -c.radius), 0, Color("ffe08a"), 18.0, 1.3); Sfx.play("thud", 0.7); c.stun(0.9); return 0.6
			if not body: c.world.spray(c.position + guard * 10.0 + Vector2(0, -c.radius), guard, 6, Color("d8e4f0"), 90.0); Sfx.play("block", 0.55, 0.15)
			return 0.12
		"plates":
			if plates <= 0: return 1.0
			plates = maxi(0, plates - (2 if hard or crit else 1)); c.world.spray(c.position + Vector2(0, -c.radius), -knock.normalized(), 8, col(3), 110.0)
			if plates == 0: c.world.fx("ring", 5, c.position + Vector2(0, -c.radius), 0, col(4), 22.0, 1.4); c.world.puff(c.position + Vector2(0, -c.radius), 12, col(3), 22.0, 0.5); Sfx.play("mine", 0.7); c.stun(0.7)
			else: Sfx.play("clack", 0.6, 0.2)
			return 0.3
		"link":
			if hard: broken = 3.0
	return 1.0

func col(step: int) -> Color: return FxDraw.c({"foe_slaggolem": "fire", "foe_sporehulk": "wood"}.get(String(c.inst.sp), "ice"), step)

func dying() -> bool:
	## Whether it is not over yet: a thing of bones falls to a pile the first time.
	if kind != "rise" or used: return false
	used = true; on = 3.0; c.hp = 1.0; c.state = Creature.S_STUN; c.t = 9.0; c.tele = {}; c._show_self(false); c.show_bar = 0.0; Sfx.play("clack", 0.8); c.world.puff(c.position + Vector2(0, -6), 10, Color("e8e0cc"), 16.0, 0.5); _tell(); return true
func pile() -> bool: return kind == "rise" and on > 0.0

func died() -> void:
	_untie()
	if kind == "burst":
		UnderThing.drop(c.world, "blast", c.position, c.atk * 1.1, {"col": {"foe_cultist": "fire", "foe_gourd": "leaf_autumn"}.get(String(c.inst.sp), "magic_green")}); _tell()
func _untie() -> void:
	if ally != null and is_instance_valid(ally): ally.linked = null; ally.queue_redraw()
	ally = null

var held: Held = null
class Held extends Node2D:
	## 1.17.0: the shield it holds between itself and you: a real one, round, turned the way it guards, in front of it or behind it. (It was a bare
	## arc of steel, which read as a scythe lying on the ground.) For whoever has hands to hold one; the animals block with themselves (OWN).
	const LOOK := {"foe_raider": ["wood", "steel", 2], "foe_gravewarden": ["iron", "stone", 1]}
	var h: FoeHabit; var was := Vector2.ZERO; var front := true
	func turn() -> void:
		var c: Creature = h.c; visible = h.holds()
		if not visible: return
		var over := h.guard.y > -0.30
		if over != front or was == Vector2.ZERO: front = over; c.move_child(self, -1 if over else 0)
		if was.distance_to(h.guard) > 0.04: was = h.guard; queue_redraw()
	func _draw() -> void:
		var c: Creature = h.c; var g := h.guard; var ci := get_canvas_item(); var look: Array = LOOK.get(String(c.inst.sp), ["wood", "steel", 2]); var face := String(look[0]); var rim := String(look[1]); var tone := int(look[2])
		var H := clampf(roundf(c.drawn_h * 0.27), 7.0, 13.0); var W := roundf(H * clampf(0.30 + absf(g.y) * 0.75, 0.38, 1.0))      # seen edge on when it guards to the side
		var at := (Vector2(0, -c.drawn_h * 0.36) + Vector2(g.x * (c.radius + 5.0), g.y * (c.radius * 0.5 + 4.0))).round(); var away := g.y < -0.30
		for y in range(-int(H) - 1, int(H) + 2):
			var w0 := roundf((W + 1.0) * sqrt(maxf(0.0, 1.0 - pow(float(y) / (H + 1.2), 2.0)))); if w0 < 1.0: continue
			draw_rect(Rect2(at.x - w0, at.y + y, w0 * 2.0, 1), Color("1a1220"))
			if absi(y) > int(H): continue
			var w1 := maxf(0.0, w0 - 1.0); draw_rect(Rect2(at.x - w1, at.y + y, w1 * 2.0, 1), FxDraw.c(rim, 3 if y < 0 else 2))
			var w2 := roundf((W - 2.0) * sqrt(maxf(0.0, 1.0 - pow(float(y) / (H - 1.0), 2.0)))) if absi(y) < int(H) - 1 else 0.0
			if w2 >= 1.0:
				draw_rect(Rect2(at.x - w2, at.y + y, w2 * 2.0, 1), FxDraw.c(face, maxi(0, tone - 1) if away else tone))
				if not away: draw_rect(Rect2(at.x - w2, at.y + y, maxf(1.0, roundf(w2 * 0.5)), 1), FxDraw.c(face, tone + 1))      # lit from the upper left
		if W >= 6.0: for x in [-roundf(W * 0.42), roundf(W * 0.38)]: draw_rect(Rect2(at.x + x, at.y - H * 0.55, 1, H * 1.1), FxDraw.c(face, maxi(0, tone - 2)))      # its boards, or the ribs of a shell
		if not away:
			var b := at + Vector2(g.x * 2.0, 0).round(); draw_rect(Rect2(b.x - 3, b.y - 2, 6, 5), Color("1a1220")); draw_rect(Rect2(b.x - 2, b.y - 3, 4, 7), Color("1a1220")); draw_rect(Rect2(b.x - 2, b.y - 2, 4, 5), FxDraw.c(rim, 3)); draw_rect(Rect2(b.x - 2, b.y - 2, 2, 2), FxDraw.c(rim, 5))
			draw_rect(Rect2(at.x - W * 0.55, at.y - H * 0.72, maxf(2.0, W * 0.4), 1), FxDraw.c(rim, 5))
		else: draw_rect(Rect2(at.x - W * 0.5, at.y - 1, W, 2), FxDraw.c("leather", 1))      # the strap, from behind
func draw(ci: RID, top: float) -> void:
	match kind:
		"shell":
			if body: return
			if held == null and c.is_inside_tree(): held = Held.new(); held.h = self; c.add_child(held)
			if held != null: held.turn()
		"plates":
			for i in plates: var x := roundf(-plates * 3.0 + i * 6.0); c.draw_rect(Rect2(x, top + 4, 5, 5), Color("1a1220")); c.draw_rect(Rect2(x + 1, top + 5, 3, 3), col(3)); c.draw_rect(Rect2(x + 1, top + 5, 2, 1), col(4))
		"counter":
			if on > 0.0:
				var k := 0.6 + 0.4 * sin(c.anim * 16.0); var rr := roundf(c.radius + 8.0)
				for q in [[3, "shadow", 0, 0.6], [2, "ice", 4, k]]: FxDraw.ring(ci, Vector2(0, -c.drawn_h * 0.45).round(), rr, rr * 1.1, int(q[0]), FxDraw.c(String(q[1]), int(q[2]), float(q[3])))
				c.draw_rect(Rect2(-2, top - 32, 4, 9), Color("1a1220")); c.draw_rect(Rect2(-2, top - 23, 4, 4), Color("1a1220")); c.draw_rect(Rect2(-1, top - 31, 2, 7), Color("bfe8ff")); c.draw_rect(Rect2(-1, top - 22, 2, 2), Color("bfe8ff"))      # a mark over its head (1.22.0: cold blue: gold is for "hit it now")
		"link":
			if ally != null and is_instance_valid(ally) and c.state != Creature.S_DEAD:
				var a := Vector2(0, -c.drawn_h * 0.5).round(); var b := (ally.position - c.position + Vector2(0, -ally.drawn_h * 0.5)).round()
				FxDraw.line(ci, a, b, FxDraw.c("shadow", 0, 0.5), 3); FxDraw.line(ci, a, b, FxDraw.c("magic_violet", 3, 0.7 + 0.3 * sin(c.anim * 9.0)), 1)
				var m := a.lerp(b, fmod(c.anim * 0.9, 1.0)).round(); FxDraw.px(ci, m, FxDraw.c("magic_violet", 4), 2)
				var rr := roundf(ally.radius + 8.0); FxDraw.ring(ci, b, rr, rr, 1, FxDraw.c("magic_violet", 3, 0.75))
		"rise":
			if on > 0.0:
				var m: Dictionary = DB.props.bone_pile; var shake := (1.0 if int(c.anim * 20.0) % 2 == 0 else -1.0) if on < 0.8 else 0.0
				c.draw_texture(DB.prop_tex("bone_pile"), Vector2(-int(m.w) / 2 + shake, -int(m.h) + 3)); c.draw_rect(Rect2(-10, 6, 20, 3), Color("1a1220")); c.draw_rect(Rect2(-9, 7, roundf(18.0 * (1.0 - on / 3.0)), 1), Color("8ae06a"))
