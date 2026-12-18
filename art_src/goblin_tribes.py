# The tribes, one goblin at a time. Read by gen_goblins.py. C(skin, clothes, loincloth or trousers, ...).
# ---- meadow: leaf-green goblins in hedge hoods
G['foe_poacher'] = ('Hedge Goblin', 'Sets snares along the hedges and clubs what it catches.',
    C('#86b84e', '#c8a860', '#4a3a2e', hat='hood', hatcol='#3f6a3a', belt='#3a2a22', weapon='cudgel', scale=1.1))
G['foe_snarer'] = ('Goblin Archer', 'Shoots from the long grass.',
    C('#7aa846', '#6a7a4a', '#5a4630', hat='bandana', hatcol='#b8482a', hair='#3a2a22', hairdo='tuft', weapon='bow', scale=1.1))
G['foe_poacher_captain'] = ('Hobgoblin Captain', 'Leads the hedge goblins. Knows every burrow in the meadow.',
    C('#6a9a40', '#4a3a2a', '#3a3028', kind='hob', hair='#2a2028', hairdo='topknot', plate='#7a7f8a', strap='#3a2c26', bracer='#4a3628', cape='#7a2a26', trim='#d8b040', weapon='blade', scale=1.04))
# ---- forest: dark green, half naked, painted for war
G['foe_goblin'] = ('Thorn Goblin', 'Small, quick and always hungry.',
    C('#6fa040', '#6a4a30', '#5a3a26', wear='bare', hair='#2a3a1a', hairdo='tuft', weapon='dagger', scale=1.02))
G['foe_goblin_spear'] = ('Goblin Stalker', 'Hunts among the roots with a long spear.',
    C('#5a8a3a', '#3a3a2a', '#6a2a2a', wear='vest', vest=True, coat='#3a3028', feats=('paint',), paintcol='#e8e0c8', eyecol='#ff9a3a', hat='bandana', hatcol='#6a2a2a', weapon='spear', scale=1.1))
G['foe_goblin_shaman'] = ('Goblin Shaman', 'Leads the forest goblins and is always hungry.',
    C('#6a9a3a', '#4a2a4a', '#3a2a3a', wear='robe', trim='#c8a040', feats=('crest', 'paint', 'bone'), crestcol='#c0392b', paintcol='#e8e0c8', eyecol='#ff7aff', weapon='staff', scale=1.2))
# ---- desert: ochre goblins wrapped against the sand, and the horned hobgoblin who leads them
G['foe_raider'] = ('Dune Goblin', 'Hunts desert creatures for hides and horn.',
    C('#c9a352', '#e0d0a8', '#8a3a2a', hat='bandana', hatcol='#e8dcc0', feats=('mask',), maskcol='#8a3a2a', weapon='blade', scale=1.1))
G['foe_hexer'] = ('Goblin Hexer', 'Uses magic to dry creatures to dust.',
    C('#b8904a', '#5a2a4a', '#3a2a3a', wear='robe', trim='#e8b230', hat='hood', hatcol='#3a2038', eyecol='#ff9a3a', weapon='staff', scale=1.12))
G['foe_warlord'] = ('Hobgoblin Warlord', 'Leads the dune goblins. Wears the horns of its kills.',
    C('#a8823e', '#3a2a2a', '#4a3a32', kind='hob', wear='bare', strap='#8a3a2a', pauldron='#8a3a2a', bracer='#5a3a26', cape='#8a2a22', feats=('horns', 'paint'), horncol='#e8e0c8', paintcol='#e8b230', weapon='axe', wide=1.1, scale=1.06))
# ---- tundra: the trolls' small blue neighbor, wrapped in fur
G['foe_rimestalker'] = ('Frost Goblin', 'Follows tracks in the snow for days.',
    C('#9ac4dc', '#5a6a8a', '#4a5a7a', wear='fur', furcol='#eef2f6', hat='hood', hatcol='#e8eef4', eyecol='#d8f4ff', weapon='spear', scale=1.1))
# ---- swamp: an olive hag among the lizards
G['foe_bogwitch'] = ('Goblin Bog Witch', 'Boils marsh creatures down to make dyes.',
    C('#8aa85a', '#3a4a3a', '#2a3a2a', wear='robe', trim='#8ac84a', hat='wizard', hatcol='#2a3a2a', hatband='#8ac84a', eyecol='#8aff5a', weapon='staff', scale=1.12))
# ---- volcanic: ash-grey goblins with ember eyes, and their cinder-skinned brute
G['foe_cultist'] = ('Ash Goblin', 'Throws creatures into the volcano.',
    C('#9a949c', '#3a2a2e', '#2a2028', wear='robe', trim='#c0392b', hat='hood', hatcol='#2a2028', eyecol='#ff6a2a', weapon='torch', scale=1.1))
G['foe_cinder'] = ('Cinder Hobgoblin', 'Its skin is as hard as cooled lava.',
    C('#8a4a40', '#3a3038', '#2a2028', kind='hob', wear='bare', strap='#2a2028', bracer='#2a2028', feats=('horns',), horncol='#2a2028', eyecol='#ffd040', weapon='axe', wide=1.12, scale=1.04))
G['foe_pyre_priest'] = ('Pyre Shaman', 'Leads the goblin cult of the volcano.',
    C('#8a848c', '#7a1e1e', '#2a2028', wear='robe', trim='#ffb040', cape='#2a2028', feats=('horns', 'bone'), horncol='#ffb040', eyecol='#ffe040', hat='hood', hatcol='#7a1e1e', weapon='torch', scale=1.22))
# ---- crystal: violet goblins who mine living crystal, and the hobgoblin who buys it
G['foe_cutter'] = ('Shard Goblin', 'Cuts crystal off living creatures and sells it.',
    C('#a890d8', '#6a5a8a', '#3a3048', vest=True, coat='#3a2a5a', hat='cap', hatcol='#3a2a5a', eyecol='#8af0ff', weapon='pick', scale=1.1))
G['foe_baron'] = ('Hobgoblin Baron', 'Buys stolen crystal by the cartload.',
    C('#9078c8', '#3a2a5a', '#2a2038', kind='hob', vest=True, coat='#8a6ac8', cape='#5a3a8a', trim='#8af0ff', feats=('crown',), crowncol='#8af0ff', eyecol='#8af0ff', bracer='#3a2a5a', weapon='blade', scale=1.06))
# ---- coast: teal goblins in sailors' rags
G['foe_deckhand'] = ('Goblin Pirate', 'Nets everything in the shallows and moves on.',
    C('#4aa890', '#e8e0d0', '#2f5a8a', hat='bandana', hatcol='#c0392b', belt='#2a2a32', weapon='blade', scale=1.1))
G['foe_harpooner'] = ('Goblin Harpooner', 'Can hit a gull with a harpoon at eighty paces.',
    C('#3a9080', '#3a5a6a', '#2a3a4a', wear='bare', hat='straw', hatcol='#d8c890', hatband='#2f5a8a', neck='#c0392b', weapon='harpoon', scale=1.12))
G['foe_reef_captain'] = ('Hobgoblin Reef Captain', 'Commands three pirate ships.',
    C('#3a8a78', '#e8e0d0', '#2a2a3a', kind='hob', vest=True, coat='#8a2a2a', cape='#1e3a5a', trim='#e8b230', hat='straw', hatcol='#2a2a32', hatband='#e8b230', bracer='#2a2a32', weapon='blade', scale=1.06))
# ---- autumn: a russet goblin among the scarecrows
G['foe_crowcaller'] = ('Goblin Crow Caller', 'Whistles to call down a flock of crows.',
    C('#b8743a', '#2a2028', '#2a2028', cape='#3a2a3a', hat='hood', hatcol='#2a2028', eyecol='#ff5a2a', weapon='staff', scale=1.12))
# ---- fungal: pale goblins the mushrooms have taken
G['foe_rotter'] = ('Spore Goblin', 'More mushroom than goblin now.',
    C('#b8b89a', '#6a5a7a', '#4a3a4a', feats=('cap',), capcol='#b8482a', eyecol='#8af0d0', weapon='club', scale=1.08))
G['foe_sporepriest'] = ('Spore Shaman', 'Raises its dead with spores.',
    C('#a8a0c0', '#4a3a5a', '#3a2a4a', wear='robe', trim='#8af0d0', feats=('cap',), capcol='#7a5ac8', eyecol='#ffe040', weapon='staff', scale=1.12))
G['foe_mold_mother'] = ('Mold Mother', 'The oldest of the spore goblins. The others bring her food.',
    C('#b8b0c8', '#3a2a4a', '#2a2038', wear='robe', trim='#c8a030', cape='#7a2a4a', feats=('cap', 'paint'), capcol='#c8a030', paintcol='#8af0d0', eyecol='#8af0d0', weapon='staff', scale=1.24))
# ---- steppe: a tribe of tan hobgoblins who run their prey down
G['foe_marauder'] = ('Steppe Hobgoblin', 'Chases herds down on foot.',
    C('#b88a52', '#8a6a44', '#5a4a3a', kind='hob', wear='bare', strap='#5a3a26', hair='#2a2028', hairdo='topknot', feats=('paint',), paintcol='#c0392b', bracer='#5a3a26', weapon='axe', scale=.98))
G['foe_howler'] = ('Hobgoblin Archer', 'Fires three arrows before the first one lands.',
    C('#a87a48', '#5a6a7a', '#4a4a52', kind='hob', hat='bandana', hatcol='#8a8a92', feats=('paint',), paintcol='#e8e0c8', bracer='#3a3a42', weapon='bow', scale=.98))
G['foe_khan'] = ('Hobgoblin Khan', 'Has never lost a chase.',
    C('#b8825a', '#5a4a3a', '#4a3a32', kind='hob', plate='#6a5a4a', cape='#e8e0d0', feats=('horns', 'crest', 'paint'), horncol='#2a2028', crestcol='#c0392b', paintcol='#c0392b', bracer='#3a2a22', weapon='spear', wide=1.1, scale=1.1))
