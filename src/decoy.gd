class_name Decoy
extends Node2D
## 1.9.0: the scarecrow a Scarecrow set leaves behind (Knacks, Straw Double). Enemies near it go for it and not for you. It has what an enemy looks for in whoever it is
## after (as Player and RemotePlayer have), and takes their blows without minding. Bosses are not fooled. When it goes it may go up in flame.
const ATTACK := Player.ATTACK
const DASH := Player.DASH
var world
var dead := false; var state := 0; var tool := ""; var aim := Vector2.RIGHT; var vel := Vector2.ZERO; var velocity := Vector2.ZERO; var knock := Vector2.ZERO; var iframes := 0.0; var hp := 1.0; var channel_t := 0.0; var snare_t := 0.0; var chill_t := 0.0
var t := 0.0; var life := 2.0; var flare := 0.0; var mine := true; var shudder := 0.0
var spr: Sprite2D

static func stand(w, at: Vector2, secs: float, burst: float, glass := false) -> void:
	Net.show("decoy", at, [secs, burst > 0.0, glass]); _put(w, at, secs, burst if not glass else G.weapon_damage() * burst, true, w.player if glass else null);
	if glass: return
	w.puff(at + Vector2(0, -8), 8, Color("e0c070"), 14.0, 0.4); Sfx.play("rustle", 0.6)
static func _put(w, at: Vector2, secs: float, burst: float, mine_: bool, of = null) -> void: var d := Decoy.new(); d.of = of; d.world = w; d.position = at; d.life = secs; d.flare = burst; d.mine = mine_; w.ents.add_child(d); w.decoys.append(d)
var of = null                       # 1.13.0: whose image it is, when it is one made of light and not a scarecrow
func _ready() -> void:
	if of != null and is_instance_valid(of) and of.get("body") is Sprite2D:
		var b: Sprite2D = of.body; spr = Sprite2D.new(); spr.texture = b.texture; spr.hframes = b.hframes; spr.vframes = b.vframes; spr.frame = b.frame; spr.offset = b.offset; spr.flip_h = b.flip_h; spr.material = b.material; add_child(spr); modulate = Color(1.1, 0.75, 1.35, 0.85)
		for ws in (of.worn_spr.values() if typeof(of.get("worn_spr")) == TYPE_DICTIONARY else []):
			if ws.visible and ws.texture != null: var o := Sprite2D.new(); o.texture = ws.texture; o.hframes = ws.hframes; o.vframes = ws.vframes; o.frame = ws.frame; o.offset = ws.offset; o.flip_h = ws.flip_h; o.position = ws.position; o.use_parent_material = true; spr.add_child(o)
		FxDraw.glow(self, Vector2(0, -12), FxDraw.c("crystal_pink", 3), 0.8, 0.8); return
	spr = Sprite2D.new(); spr.texture = DB.prop_tex("scarecrow_post"); spr.offset = Vector2(0, -spr.texture.get_height() / 2.0 + 3.0); add_child(spr)
func take_hit(_dmg: float, from: Vector2, _s = null, _st := {}) -> bool: shudder = 0.25; Sfx.src = position; Sfx.play("rustle", 0.5, 0.2); Sfx.src = Vector2.INF; var _f := from; return false
func afflict(_s: Dictionary, _f: Vector2) -> void: pass
func _process(dt: float) -> void:
	if world == null or world.freeze > 0.0 or (world.hud != null and world.hud.window_open() and not Net.on): return
	t += dt; shudder = maxf(0.0, shudder - dt); spr.position.x = (1.0 if int(t * 30.0) % 2 == 0 else -1.0) if shudder > 0.0 or t > life - 0.4 else 0.0
	if t < life: return
	dead = true; world.decoys.erase(self)
	if flare != 0.0:
		Net.hushed += 1; FxSheet.blast(world, position, 40.0, "fire" if of == null else "crystal"); Sfx.src = position; Sfx.play("boom", 0.6); Sfx.src = Vector2.INF; Net.hushed -= 1
		if mine: for c in world.creatures.duplicate(): if is_instance_valid(c) and c.state != Creature.S_DEAD and c.position.distance_to(position) < c.radius + 44.0: c.take_hit(flare, (c.position - position).normalized() * 120.0, false, "fire" if of == null else G.lead_element())
	else: Net.hushed += 1; world.puff(position + Vector2(0, -8), 8, Color("e0c070"), 14.0, 0.4); Net.hushed -= 1
	queue_free()
