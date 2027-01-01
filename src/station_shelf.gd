class_name StationShelf
extends ShopList
## 1.7.0: the Stations page of the build menu: what every station does and how it stands with you. 2.1.3: one kind of work at a time, better machines first, so a page fits the screen
## ("it's kind of annoying to keep scrolling down to see all the options, and theres a lot in the list that are locked").
static var group := 0                    # which of StationGuide.GROUPS
const WORDS := ["Cards", "Selling", "Visitors", "Goods", "Repairs", "Materials", "Staff", "Hero"]

func page() -> String: return "stations:%d" % group
func heads() -> void:
	for i in WORDS.size(): pill(WORDS[i], group == i, func(): open_group(i), String(StationGuide.GROUPS[i][0]))
func open_group(i: int) -> void: group = clampi(i, 0, WORDS.size() - 1); screen.refresh_tray()
func fill() -> void:
	var g: Array = StationGuide.GROUPS[group]; var ups := Plans.upgrades().filter(func(u): return (g[1] as Array).has(String(u[0])))
	if not ups.is_empty(): head("Better machines"); for u in ups: row("up:%s:%d" % [String(u[0]), int(u[1])])
	head(String(g[0])); for id in g[1]: if G.build_lock(String(id)) == "": row(String(id))
	var shut: Array = (g[1] as Array).filter(func(id): return G.build_lock(String(id)) != "")
	if shut.size() == (g[1] as Array).size(): say("Nothing here is open yet.")
	later(shut)
static func group_of(type: String) -> int:
	for i in StationGuide.GROUPS.size(): if (StationGuide.GROUPS[i][1] as Array).has(type): return i
	return 0
