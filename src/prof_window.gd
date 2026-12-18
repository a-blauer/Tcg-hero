class_name ProfWindow
extends MenuWindow
## Professions: what you get better at by doing it yourself. Four are the steps of making a card (paper, ink, printing, cutting) and are
## learned by working those benches by hand. The fifth, Charisma, is learned at the counter: names, talk and haggling.
## 0.90.0: no longer a window of its own: it is the Skills page of the hero's book, turned to Professions. P opens it there.

func _init(h, start := "") -> void:
	skills_view = "prof"
	if start != "" and DB.PROFS.has(start): prof_sel = start
	super(h, "Skills")
