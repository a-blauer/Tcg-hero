class_name NetOver extends Node2D
## 0.57.0: the net over a hero who has been caught in one. `who` is the hero (this game's own, or another's as seen here).
var who = null

func _process(_dt: float) -> void:
	var on: bool = who != null and float(who.snare_t) > 0.0
	if on or visible: visible = on; queue_redraw()

func _draw() -> void:
	if who == null or float(who.snare_t) <= 0.0: return
	Thrown.net(self, Vector2(0, -10), 11.0, minf(1.0, float(who.snare_t) * 4.0))
