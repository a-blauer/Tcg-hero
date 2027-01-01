class_name StationGuide
## 1.7.0: what every station is for, in plain words: the build list (StationShelf) reads it. Stations are grouped by the job they do, in the
## order a shop comes to need them. "says": what it does. "short": the same in a few words, for its row. "in" and "out": what goes in and
## what comes out (item ids, or words). "next": where that goes. "why": the reason to build it, when it is put forward as a good next step.

const GROUPS := [
	["Make cards", ["paper_mill", "ink_vat", "card_press", "card_cutter", "grading_desk", "type_desk"]],
	["Sell cards", ["market_stall", "bargain_bin", "singles_binder", "deck_table", "trade_counter", "preorder_desk", "mail_desk", "vending_machine", "auction_block"]],
	["Attract customers", ["window_display", "snack_bar", "tavern", "museum"]],
	["Packs and goods", ["goods_rack", "sleeve_cutter", "pack_sealer", "binder_bench", "mat_loom"]],
	["Repair and store cards", ["restoration_table", "appraisal_desk", "cellar_hatch"]],
	["Process materials", ["smelter", "tannery", "loom", "storehouse"]],
	["Staff", ["cottage", "townhouse", "kitchen"]],
	["Your hero", ["craft_table", "alchemist", "library", "training_yard"]]]

## The order things are put forward in, once their level is reached: the card line first, then what pays back soonest.
const NEXT := ["paper_mill", "ink_vat", "card_press", "card_cutter", "market_stall", "cottage", "bargain_bin", "smelter", "craft_table", "loom", "tannery", "kitchen", "goods_rack", "sleeve_cutter", "pack_sealer", "storehouse", "singles_binder", "snack_bar",
	"window_display", "deck_table", "library", "alchemist", "restoration_table", "tavern", "trade_counter", "townhouse", "binder_bench", "appraisal_desk", "preorder_desk", "vending_machine", "cellar_hatch", "grading_desk", "mail_desk", "mat_loom", "museum", "type_desk", "auction_block"]

const INFO := {
	"paper_mill": {"short": "Makes paper", "says": "Presses fiber into sheets of paper. Every card starts here.", "in": ["fiber"], "out": ["paper"], "next": "Paper goes to the Card Press.", "why": "Every card is made of paper."},
	"ink_vat": {"short": "Makes ink", "says": "Grinds plants and minerals into the four inks a card is printed with.", "in": ["woad", "madder", "marigold", "soot"], "out": ["ink_c", "ink_m", "ink_y", "ink_k"], "next": "Ink goes to the Card Press.", "why": "The Card Press needs ink to print."},
	"card_press": {"short": "Prints cards", "says": "Prints the cards you know, as many as you like.", "in": ["paper", "ink"], "out": ["Printed sheets"], "next": "Printed sheets go to the Card Cutter.", "why": "This is where your cards get printed."},
	"card_cutter": {"short": "Cuts printed sheets", "says": "Cuts printed sheets into finished cards.", "in": ["Printed sheets"], "out": ["Finished cards"], "next": "Cards wait in the Finished Cards bin, ready to sell.", "why": "Uncut sheets can't be sold."},
	"grading_desk": {"short": "Grades a card 6 to 10", "says": "Seals a card in a case with a grade. A 10 sells for 2.5 times as much. A 6 sells for less.", "in": ["A card"], "out": ["A graded card"], "next": "Sell it from a Display Case.", "why": "Your best cards sell for more."},
	"type_desk": {"short": "Prints your own set", "says": "Design your own set of six cards and print it. Launch day brings in a crowd.", "in": ["paper", "ink"], "out": ["Your own card set"], "next": "", "why": "Launch day brings in a crowd."},
	"market_stall": {"short": "Sells 8 cards", "says": "The main way to sell cards. Put cards in it and customers buy them at full price.", "in": ["Finished cards"], "out": ["gold"], "next": "Upgrades hold 12 cards, then 16.", "why": "More on display, more sales."},
	"bargain_bin": {"short": "Sells at half price", "says": "Customers who find nothing they want look here. Good for getting rid of spare Commons.", "in": ["Finished cards"], "out": ["gold"], "next": "", "why": "Turns spare Commons into gold."},
	"singles_binder": {"short": "Sells 16 cheap cards", "says": "Holds a lot of Common and Uncommon cards in a small space.", "in": ["Finished cards"], "out": ["gold"], "next": "Upgrades hold 24 cards, then 32.", "why": "Frees up your Display Cases."},
	"deck_table": {"short": "Raises card prices", "says": "Pick an element. Its cards sell for 15% more anywhere in the shop.", "in": [], "out": ["+15% price"], "next": "Upgrades raise this to 20%, then 25%.", "why": "Makes your cards sell for more."},
	"trade_counter": {"short": "Buys customers' cards", "says": "Customers sell you their spare cards. Some come from layers you haven't reached.", "in": ["gold"], "out": ["Customers' cards"], "next": "", "why": "Some are from deeper layers."},
	"preorder_desk": {"short": "More special orders", "says": "Collectors leave more special orders. Each one pays 20% more and gives you two extra days.", "in": ["Finished cards"], "out": ["gold"], "next": "Upgrades add more orders.", "why": "Special orders pay better."},
	"mail_desk": {"short": "Sells spares by mail", "says": "Sends your duplicate cards to faraway buyers for good money.", "in": ["Duplicate cards"], "out": ["gold"], "next": "", "why": "Sells the duplicates you don't need."},
	"vending_machine": {"short": "Sells packs at night", "says": "Sells up to 3 booster packs a night while the shop is closed, without any staff.", "in": ["booster"], "out": ["gold"], "next": "Upgrades sell 6 packs, then 9.", "why": "Earns gold while you sleep."},
	"auction_block": {"short": "Auctions one card", "says": "Put a card up for auction overnight. It can sell for far more than it's worth.", "in": ["A card"], "out": ["gold"], "next": "", "why": "The best way to sell a rare card."},
	"window_display": {"short": "Shows off 3 cards", "says": "Shows three of your best cards to people outside. Better cards attract more customers.", "in": ["Your best cards"], "out": ["More customers"], "next": "", "why": "Attracts people from the street."},
	"snack_bar": {"short": "Feeds customers", "says": "Customers who eat buy 20% more often and wait longer in line.", "in": ["food"], "out": ["Happier customers"], "next": "Meals come from the Staff Kitchen.", "why": "Customers who have eaten buy more."},
	"tavern": {"short": "Seats four players", "says": "Customers sit and play the Ring here. You also need these tables to hold a tournament.", "in": [], "out": ["Tournaments"], "next": "One set seats four players.", "why": "You need these to hold tournaments."},
	"museum": {"short": "Visitors pay to look", "says": "Visitors pay every day to see your best cards. You keep the cards.", "in": ["Your best cards"], "out": ["gold"], "next": "", "why": "Earns gold from cards you never sell."},
	"goods_rack": {"short": "Sells packs, goods", "says": "Sells booster packs, sleeves, binders and playmats next to your cards.", "in": ["booster", "sleeves", "binder", "playmat"], "out": ["gold"], "next": "", "why": "Customers buy these too."},
	"sleeve_cutter": {"short": "Makes card sleeves", "says": "Makes card sleeves from resin and fiber.", "in": ["resin", "fiber"], "out": ["sleeves"], "next": "Sell them from a Goods Rack.", "why": "Stock for the Goods Rack."},
	"pack_sealer": {"short": "Makes booster packs", "says": "Makes a pack of 5 different Commons and a Rare. It sells for more as you learn more Rares.", "in": ["5 Commons", "1 Rare"], "out": ["booster"], "next": "Sell them from a Goods Rack.", "why": "Worth more than the cards alone."},
	"binder_bench": {"short": "Makes binders", "says": "Makes card binders from hide and paper.", "in": ["hide", "paper"], "out": ["binder"], "next": "Sell them from a Goods Rack.", "why": "Collectors pay well for binders."},
	"mat_loom": {"short": "Makes playmats", "says": "Weaves playmats, the most valuable item a Goods Rack sells.", "in": ["fiber", "ink"], "out": ["playmat"], "next": "Sell them from a Goods Rack.", "why": "The most valuable goods you can sell."},
	"restoration_table": {"short": "Repairs worn cards", "says": "Customers leave worn cards with you. Repair them for a fee.", "in": ["A worn card", "gel", "paper"], "out": ["gold"], "next": "", "why": "Customers pay for repairs."},
	"appraisal_desk": {"short": "Brings in more repairs", "says": "More customers leave worn cards for you to repair, and more can wait at once.", "in": [], "out": ["More repair jobs"], "next": "Repairs are done at the Restoration Table.", "why": "Keeps your Restoration Table busy."},
	"cellar_hatch": {"short": "Cards gain value", "says": "Cards you store here gain 2% in value every night, up to 50%.", "in": ["A card"], "out": ["A more valuable card"], "next": "", "why": "Stored cards gain value."},
	"smelter": {"short": "Makes metal bars", "says": "Melts ore into iron, steel, mithril and adamant bars.", "in": ["ore", "wood"], "out": ["ingot", "steel"], "next": "Bars go into station upgrades, weapons and armor.", "why": "Most upgrades need metal bars."},
	"tannery": {"short": "Makes leather", "says": "Turns hides into leather.", "in": ["hide"], "out": ["leather"], "next": "Leather goes into upgrades and armor.", "why": "Armor and upgrades need leather."},
	"loom": {"short": "Makes cloth", "says": "Weaves fiber into linen, and special threads into better cloth.", "in": ["fiber"], "out": ["cloth"], "next": "Cloth goes into upgrades and armor.", "why": "Armor and upgrades need cloth."},
	"storehouse": {"short": "Holds more materials", "says": "Your stock can hold 150 more of every material.", "in": [], "out": ["+150 of each material"], "next": "", "why": "Keeps your stock from filling up."},
	"cottage": {"short": "Faster staff", "says": "Your staff work 10% faster.", "in": [], "out": ["Faster staff"], "next": "Works as long as it stands in your shop.", "why": "Everyone gets more done in a day."},
	"townhouse": {"short": "Staff learn faster", "says": "Your staff work 10% faster and learn 50% faster.", "in": [], "out": ["Better staff"], "next": "Works as long as it stands in your shop.", "why": "They earn promotions sooner."},
	"kitchen": {"short": "Cooks meals", "says": "Cooks meat and crops into meals for you, your staff and the Snack Bar.", "in": ["meat", "berries"], "out": ["food", "dish1"], "next": "", "why": "A meal a day makes you stronger."},
	"craft_table": {"short": "Weapons and armor", "says": "Make your own weapons, armor and tools.", "in": ["ingot", "leather", "cloth"], "out": ["Weapons", "Armor"], "next": "", "why": "Better gear for the deep layers."},
	"alchemist": {"short": "Brews potions", "says": "Brews healing potions from berries and gel.", "in": ["berries", "gel"], "out": ["potion"], "next": "", "why": "Potions keep you alive underground."},
	"library": {"short": "Permanent upgrades", "says": "Pay for studies that permanently improve your hero and your shop.", "in": ["gold"], "out": ["Permanent bonuses"], "next": "", "why": "These bonuses are permanent."},
	"training_yard": {"short": "Practice fighting", "says": "A dummy that hits back lightly. Practice your dashes and parries on it.", "in": [], "out": ["Practice"], "next": "", "why": "A safe place to learn to parry."}}

static func built(id: String) -> int:
	var n := 0
	for b in G.state.buildings: if String(b.type) == id: n += 1
	return n

static func good_next(most := 3) -> Array:
	## The few stations worth building next: open to you, and not in the shop yet.
	var out := []; var ask := String({"restore": "restoration_table", "press": "paper_mill", "blank": "ink_vat", "tools": "smelter"}.get(String(DB.JOURNAL[int(G.state.journal)][0]) if int(G.state.journal) < DB.JOURNAL.size() else "", ""))
	if ask != "" and built(ask) == 0 and G.build_lock(ask) == "": out.append(ask)      # what the goal in hand asks for comes first
	var order: Array = NEXT.slice(0, 4) + wanted().keys() + NEXT.slice(4)      # 2.1.3: then the line that makes the cards, then what makes the things you are waiting for
	for id in order:
		if out.has(id) or (id in ["cottage", "townhouse"] and (G.state.get("crew", []) as Array).is_empty()): continue      # (lockers for a staff of nobody)
		if out.size() >= most: break
		if built(id) == 0 and G.build_lock(id) == "": out.append(id)
	return out

static func maker(item: String) -> String:
	## The station that makes this, or "".
	if _makers.is_empty(): for g in GROUPS: for id in g[1]: for r in DB.BUILDINGS[id].get("recipes", []): for k in r.out: if not _makers.has(k): _makers[k] = String(id)
	return String(_makers.get(item, ""))
static var _makers := {}
static func reason(item: String, what: String) -> String:
	## "Leather for a better Card Press.", or only what it is for when that is too long for its line in the list.
	var s := "%s for %s." % [Jobs.plural(item_name(item), 2), what]; return s if (DB.fonts["Jersey10-Regular"] as Font).get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x <= 149.0 else "For %s." % what
static func wanted() -> Dictionary:
	## 2.1.3: the stations you don't have yet that make what a better machine or a bigger shop is waiting for, and why, in a few words: {"tannery": "Leather for a better Card Press."}
	var out := {}; var see := func(cost: Dictionary, what: String) -> void:
		for k in cost:
			var id := maker(String(k)) if k != "gold" else ""
			if id != "" and not out.has(id) and G.have(String(k)) < int(cost[k]) and built(id) == 0 and G.build_lock(id) == "": out[id] = reason(String(k), what)
	for u in Plans.upgrades(): if int(Plans.kits().get(Plans.kit_key(u[0], u[1]), 0)) == 0: see.call(Plans.cost(u[0], u[1]), "a better %s" % String(DB.BUILDINGS[u[0]].name))
	if int(G.state.hall_level) + 1 < DB.HALL_UPGRADES.size(): see.call(DB.HALL_UPGRADES[int(G.state.hall_level) + 1].cost, "a bigger shop")
	return out
static func short_of(id: String) -> Array:
	## What you still lack for it: [[item, how many more], ...].
	var out := []
	for k in DB.BUILDINGS[id].cost:
		var have: int = G.funds() if k == "gold" else G.count(k)
		if have < int(DB.BUILDINGS[id].cost[k]): out.append([k, int(DB.BUILDINGS[id].cost[k]) - have])
	return out
const NAMES := {"gold": "Gold", "ink": "Ink", "booster": "Booster packs", "sleeves": "Sleeves", "binder": "Binders", "playmat": "Playmats"}
static func item_name(k: String) -> String: return String(NAMES[k]) if NAMES.has(k) else (String(DB.ITEMS[k][0]) if DB.ITEMS.has(k) else k)
