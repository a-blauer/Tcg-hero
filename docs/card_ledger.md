# The card ledger

Written by `tests/balance.gd` (run it with `--balance`); do not edit by hand. What sets each thing apart comes from `data/card_roles.json`; the rules every card must keep are in CLAUDE.md under "Card design rules". "Win %" is, over %d simulated matches of random decks between careful players, how often a deck with the card in it won, then how often the player who played it won (the first is the fair measure: a dear card is played late, in games often already won). A card whose decks win more than %d points away from the average of cards of its cost is flagged (dear cards as a whole win a little less: they are a burden early in a match).

## Moves

| Move | What it does | What sets it apart | Points | Creatures |
|---|---|---|---|---|
| Bite | A plain strike. | The plain strike: no effect of its own, so the creature's stats carry it. | 0.00 | 28 |
| Charge | +2 attack the round it is played. | Hits hardest the round it lands: rewards playing it late to finish a lane. | 0.50 | 27 |
| Sting | Poisons what it hits: 1 a round. | Poison that keeps working after the blow: wins slow trades. | 0.60 | 11 |
| Slam | Stuns what it hits. | Stuns what it hits: the only move that takes the next blow away. | 0.80 | 22 |
| Spit | Ranged. Strikes first. | Ranged: hits fliers fully and strikes ahead of plain creatures (after Swift). | 0.60 | 13 |
| Volley | Hits every rival creature for 1 less. | Hits every rival creature at once, weaker: the move against wide boards. | 0.80 | 12 |
| Burst | Also deals 1 to each lane beside. | Splashes 1 into the lanes beside: punishes creatures packed together. | 0.60 | 12 |

## Keywords

| Keyword | What it does | What sets it apart | Points | Creatures |
|---|---|---|---|---|
| Guard | Rival creatures that would hit you hit it instead, for 1 less. | Takes the player's blows for them, a little softened: a wall for the face. | 0.50 | 14 |
| Swift | Strikes before creatures without Swift. | Strikes before everything but a Quickened creature. | 0.50 | 8 |
| Flying | Creatures that cannot fly and are not ranged deal it only 1 damage. | Shrugs off ground blows (1 damage) unless they are ranged or pierce. | 0.75 | 10 |
| Trample | Damage beyond what fells the creature facing it hits the rival player. | The only way extra damage on a creature reaches the player. | 0.75 | 16 |
| Stealth | Rival cards cannot pick it in the round it is played. | Cannot be picked by rival cards the round it lands: safe from removal once. | 0.25 | 11 |
| Lifelink | You heal as much as the damage it deals. | Turns its damage into the player's health. | 0.75 | 6 |
| Thorns | A creature that strikes it takes 1 damage. | Hurts whatever strikes it, so attacking it costs something. | 0.50 | 8 |
| Sturdy | Takes 1 less from creatures' attacks. | Takes 1 less from every creature's blow: strong against many small hits. | 0.75 | 15 |
| Chill | What it strikes has 2 less attack next round. | Weakens what it hits for next round, not just now. | 0.50 | 4 |
| Pierce | Its attacks go through wards, Sturdy and Flying. | Ignores wards, Sturdy and Flying: the answer to defensive keywords. | 0.50 | 5 |
| Enrage | +2 attack while it is hurt. | Grows stronger once hurt: dangerous to leave half dead. | 0.50 | 5 |
| Regenerate | The first time it would fall, it stays at 1 health. | Survives its first fall at 1 health. | 0.75 | 7 |

## Abilities

| Ability | What it does | What sets it apart | Points (flat + per step) | Creatures |
|---|---|---|---|---|
| rally | Rally: allies beside it have +N attack. | Lifts only the lanes beside it: rewards where you place it. | 0.00 + 0.60 | 2 |
| rally_all | Allies have +N attack. | Lifts every ally: a boss-sized Rally. | 0.00 + 0.90 | 1 |
| pack | Pack: +N attack for each ally. | Grows with how many allies you have in play. | 0.00 + 0.60 | 4 |
| center_atk | In the center lane: +N attack. | Wants the middle lane. | 0.00 + 0.40 | 2 |
| spell_grow | +N attack this round for each spell you cast. | Grows with the spells you cast this round. | 0.00 + 0.50 | 1 |
| feast | When it fells a creature: +N attack and +N health. | Grows each time it fells a creature. | 0.00 + 0.60 | 6 |
| hit_steal | Sap: steals N attack from what it strikes. | Takes attack away from what it hits for good. | 0.00 + 0.60 | 2 |
| surge | Deals N more to the rival player. | Extra damage only when it hits the player. | 0.00 + 0.60 | 4 |
| scavenge | When an ally falls: +N attack. | Grows when your own creatures fall. | 0.00 + 0.50 | 5 |
| prism | Your first spell each round costs N less. | Makes your first spell each round cheaper. | 0.00 + 0.60 | 2 |
| play_draw | When played: draw a card. | Replaces itself with a card. | 1.00 + 0.00 | 4 |
| play_heal | When played: you heal N. | Heals you as it lands. | 0.00 + 0.35 | 2 |
| play_ping | When played: deal N to the creature facing it. | Shoots the creature facing it as it lands. | 0.00 + 0.50 | 2 |
| play_zap | When played: deal N to every rival creature. | Hits every rival creature as it lands. | 0.00 + 1.00 | 2 |
| play_stun | When played: stun the creature facing it. | Stuns the creature facing it as it lands. | 0.75 + 0.00 | 2 |
| play_bounce | When played: return the creature facing it to hand if it costs N or less. | Sends a cheap facing creature back to hand. | 0.00 + 0.30 | 3 |
| play_ward | When played: the allies beside it gain a ward. | Wards the allies beside it. | 0.75 + 0.00 | 1 |
| play_spirit | When played: gain N spirit. | Refunds spirit as it lands. | 0.00 + 0.90 | 1 |
| play_grow_allies | When played: your other creatures gain +N health. | Toughens every other ally as it lands. | 0.00 + 0.50 | 2 |
| play_weaken | When played: the creature facing it has N less attack. | Weakens the creature facing it as it lands. | 0.00 + 0.40 | 1 |
| play_kill | When played: destroy the creature facing it if it costs N or less. | Destroys a cheap facing creature as it lands. | 0.00 + 0.50 | 1 |
| breath_dmg | Last breath: deal N to the creature facing it. | Hits back when it falls. | 0.00 + 0.40 | 4 |
| breath_heal | Last breath: you heal N. | Heals you when it falls. | 0.00 + 0.25 | 2 |
| breath_draw | Last breath: draw a card. | Leaves a card behind when it falls. | 0.80 + 0.00 | 2 |
| breath_spirit | Last breath: gain N spirit. | Leaves spirit behind when it falls. | 0.00 + 0.50 | 2 |
| breath_allies | Last breath: your other creatures gain +N attack. | Its fall makes the others stronger. | 0.00 + 0.60 | 2 |
| breath_return | Last breath: it goes back to your hand, once. | Comes back to your hand once when it falls. | 1.00 + 0.00 | 2 |
| play_poison | When played: poison the creature facing it. | Poisons the creature facing it as it lands. | 0.60 + 0.00 | 1 |
| end_heal | End of round: it heals N. | Heals itself every round: wins long fights. | 0.00 + 0.50 | 5 |
| end_grow | End of round: it gains +N health. | Grows its health every round. | 0.00 + 0.60 | 1 |
| end_atk | End of round: it gains +N attack. | Grows its attack every round: must be answered early. | 0.00 + 0.80 | 1 |
| end_zap | End of round: deal N to the creature facing it. | Shoots the creature facing it every round. | 0.00 + 0.80 | 3 |
| end_ward | End of round: it gains a ward. | Gets a new ward every round. | 1.00 + 0.00 | 1 |
| end_heal_me | End of round: you heal N. | Heals you every round. | 0.00 + 0.50 | 2 |

## Spell, utility, trap, gear and field cards

| Card | Kind | Cost | What it does | What sets it apart | Family | Win % |
|---|---|---|---|---|---|---|
| Spark | spell | 1 | Deal 2 damage to a creature. | Cheapest real damage to a creature. | dmg (3) | 50% / 47% |
| Venom | spell | 1 | Deal 1 damage to a creature and poison it: 1 more every round. | Small damage that keeps going. |  | 52% / 49% |
| Mend | spell | 1 | Heal one of your creatures by 3. | Heals one of your creatures. |  | 51% / 51% |
| Whetstone | spell | 1 | One of your creatures has +2 attack for the match. | Cheap lasting attack for one creature. | atk (2) | 52% / 52% |
| Quicken | spell | 0 | One of your creatures attacks first this round. | Free: lets one creature strike first. |  | 53% / 54% |
| Recall | spell | 0 | Return one of your creatures to your hand, fully healed. | Free: saves a creature by bringing it home healed. |  | 51% / 52% |
| Kindle | utility | 1 | Next round you gain 1 more spirit. Draw a card. | A card now and a spirit next round. |  | 51% / 52% |
| Firebolt | spell | 2 | Deal 3 damage to a creature. | Mid-sized damage to one creature. | dmg (3) | 51% / 47% |
| Dart | spell | 2 | Deal 3 damage to the rival player. | Cheap damage to the player, skipping the board. | face (2) | 47% / 43% |
| Snare | spell | 1 | Stun a creature. It misses its next attack. | Takes one creature's next blow away. |  | 53% / 49% |
| Barkskin | spell | 1 | One of your creatures gains 3 health. | Cheap lasting health for one creature. | hp (2) | 49% / 48% |
| Ward | spell | 1 | The next damage one of your creatures would take is stopped. | Blocks one hit on one creature. |  | 51% / 50% |
| Tonic | spell | 1 | You heal 3. | Cheap healing for you. | heal_me (2) | 49% / 47% |
| Insight | utility | 2 | Draw 2 cards. | Plain card draw. | draw (2) | 47% / 48% |
| Spike Pit | utility | 1 | Stays in play. Rival creatures take 1 damage when played. | Lasting damage to each creature the rival plays. |  | 50% / 49% |
| Focus Stone | utility | 0 | Stays in play. Your damage spells deal 1 more. | Free: lasting boost to your damage spells. |  | 47% / 46% |
| Cull | spell | 2 | Destroy a creature with 3 health or less. | Cheap kill, but only for small creatures. | kill (3) | 52% / 47% |
| Wither | spell | 2 | A creature has 2 less attack for the match. | Lasting attack loss on a rival creature. |  | 51% / 47% |
| Gust | spell | 2 | Return a rival creature to its owner's hand. Draw a card. | Tempo: sends a rival creature home and draws. |  | 55% / 54% |
| Fury | spell | 2 | One of your creatures has +3 attack for the match. | Big lasting attack for one creature. | atk (2) | 50% / 50% |
| Wellspring | utility | 3 | Stays in play. You gain 1 more spirit every round. Draw a card. | Lasting extra spirit every round. |  | 50% / 55% |
| Healing Spring | utility | 2 | Stays in play. Your creatures heal 1 every round. | Lasting healing for all your creatures. |  | 48% / 47% |
| Scholar's Lantern | utility | 3 | Stays in play. Draw 1 more card every round. | Lasting extra card every round. |  | 49% / 48% |
| Bulwark | utility | 2 | Stays in play. You take 1 less from every attack. | Lasting less damage to you. |  | 47% / 43% |
| Fireball | spell | 3 | Deal 5 to a creature and 1 to those beside it. | Big damage with splash into the lanes beside. |  | 52% / 51% |
| Hailstorm | spell | 3 | Deal 2 damage to every rival creature. | Board-wide damage to rival creatures. | dmg_all (2) | 51% / 51% |
| Frenzy | spell | 2 | One of your creatures attacks twice this round. | One creature strikes twice this round. |  | 47% / 47% |
| Banquet | spell | 3 | You heal 6. Draw a card. | Big healing for you, and a card. | heal_me (2) | 47% / 43% |
| Deep Study | utility | 3 | Draw 3 cards. | More card draw, a better rate. | draw (2) | 49% / 51% |
| War Drum | utility | 3 | Stays in play. Your creatures have +1 attack. | Lasting +1 attack for all your creatures. |  | 50% / 57% |
| Banish | spell | 5 | Destroy a creature. | Destroys anything: the dearest answer. | kill (3) | 50% / 46% |
| Meteor | spell | 5 | Deal 6 damage to the rival player. | Big damage to the player: a finisher. | face (2) | 50% / 57% |
| Zap | spell | 1 | Deal 1 damage to a creature. Draw a card. | Tiny damage that replaces itself. |  | 51% / 50% |
| Cleanse | spell | 0 | Cure a creature of yours of poison, stun, chill and lost attack. Heal it 1. | Free: undoes poison, stun, chill and weakening. |  | 51% / 53% |
| Bargain | utility | 0 | Draw 1 card. You lose 1 health. | Free card for 1 health. | pact (2) | 50% / 49% |
| Spirit Tap | utility | 0 | Your creature has 1 less attack for the match. Gain 2 spirit. | Trades a creature's attack for spirit. |  | 53% / 54% |
| Siphon | spell | 2 | Deal 3 damage to a creature. You heal 2. | Damage to a creature that also heals you. |  | 53% / 51% |
| Rally Cry | spell | 2 | Your creatures have +2 attack this round. | Everyone hits harder this round. |  | 48% / 49% |
| Stoneskin | spell | 2 | One of your creatures gains 6 health. | Big lasting health for one creature. | hp (2) | 51% / 52% |
| Mass Mend | spell | 2 | Heal each of your creatures by 2. | Heals all your creatures a little. |  | 51% / 55% |
| Offering | utility | 1 | Give up one of your creatures. Draw 2 cards and gain 1 spirit. | Trades a creature for cards and spirit. |  | 53% / 55% |
| Dispel | spell | 1 | Destroy the rival's traps and newest utility card. Clear the field. | Clears the rival's traps, newest utility and the field. |  | 49% / 46% |
| Snap Trap | trap | 1 | The next creature the rival plays takes 3 damage. | Hidden damage to the next creature played. |  | 51% / 49% |
| Vengeance | trap | 1 | The next time one of your creatures falls, the rival player takes 3. | Hidden damage to the rival when yours falls. |  | 48% / 44% |
| Thorn Mail | gear | 1 | It gains 2 health and has Thorns. | Gear: health and Thorns. |  | 53% / 52% |
| Banner | gear | 1 | It and the creatures beside it have +1 attack. | Gear: attack for it and its neighbors. |  | 50% / 50% |
| Full Moon | field | 1 | Every creature has +1 attack. Draw a card. | Field: everyone hits harder, and a card. |  | 50% / 59% |
| Smite | spell | 4 | Deal 7 damage to a creature. | The biggest single-target damage. | dmg (3) | 49% / 51% |
| Chain Lightning | spell | 4 | Deal 3 to a creature, 2 to another and 1 to a third. | Damage spread over three creatures. |  | 49% / 49% |
| Crescendo | spell | 2 | Deal 2 to a creature. +2 for each spell you cast earlier this round. | Damage that grows with spells cast before it. |  | 51% / 47% |
| Execute | spell | 3 | Destroy a creature with 6 health or less. | Kills mid-sized creatures. | kill (3) | 53% / 50% |
| Plague | spell | 3 | Deal 1 damage to every rival creature and poison them all. | Poisons the whole rival board. |  | 51% / 45% |
| Soul Pact | utility | 1 | Draw 3 cards. You lose 3 health. | Three cards for 3 health. | pact (2) | 51% / 50% |
| Overcharge | utility | 0 | Gain 2 spirit and draw a card. Next round you gain 2 less. | Spirit now, less next round. |  | 55% / 53% |
| Bone Altar | utility | 2 | Stays in play. When a creature of yours falls, the rival player takes 1. | Each of your falls hurts the rival. |  | 50% / 48% |
| Toll Gate | utility | 1 | Stays in play. The rival's spell, trap, gear and field cards cost 1 more. | Makes the rival's non-creature cards dearer. |  | 49% / 46% |
| Pitfall | trap | 1 | The next creature to strike you directly takes 2 and is stunned. | Hidden punishment for hitting you directly. |  | 54% / 52% |
| Twin Fang | gear | 1 | Each time it attacks, the rival player also takes 1. | Gear: chip damage to the player on every attack. |  | 48% / 46% |
| Drought | field | 1 | Nothing heals: no creature and no player. | Field: nobody heals. |  | 48% / 34% |
| Frost Nova | spell | 4 | Stun every rival creature. | Stuns the whole rival board for a round. |  | 50% / 38% |
| Armory | utility | 2 | Stays in play. Creatures you play arrive with a ward. | Lasting ward on every creature you play. |  | 50% / 52% |
| Hush | trap | 1 | The next spell the rival casts does nothing. | Hidden counter to the next spell. |  | 50% / 49% |
| Lifeline | gear | 1 | It has Regenerate: the first time it would fall, it stays at 1 health. | Gear: Regenerate. |  | 50% / 49% |
| Fog | field | 2 | Spell cards cannot pick a creature. | Field: no spell can pick a creature. |  | 48% / 39% |
| Inferno | spell | 6 | Deal 4 damage to every rival creature. | The biggest board-wide damage. | dmg_all (2) | 52% / 59% |
| Second Wind | spell | 1 | Return the last of your creatures to fall to your hand. | Brings your last fallen creature back to hand. |  | 48% / 49% |
| Adrenaline | spell | 1 | One of your creatures has +3 attack this round. | Big attack for one creature, this round only. |  | 48% / 48% |
| Wild Growth | spell | 1 | One of your creatures gains +1 attack and +1 health. | Cheap lasting attack and health together. | grow (2) | 51% / 51% |
| Overgrowth | spell | 4 | One of your creatures gains +3 attack and +3 health. | Big lasting attack and health together. | grow (2) | 51% / 64% |
| Verdant Surge | spell | 2 | Each of your creatures gains +1 attack and +1 health. | Lasting +1/+1 for your whole board. |  | 51% / 54% |
| Hallowed Lane | utility | 2 | Hallow its lane: +1 attack and 1 less damage for your creature there. | Makes one of your lanes stronger for good. |  | 51% / 53% |
| Summoning Circle | utility | 2 | The next creature you play has +2 attack and +2 health. | Boosts the next creature you play. |  | 53% / 54% |
| Totem of Vigor | utility | 2 | Stays in play. Creatures you play arrive with +2 health. | Lasting extra health on every creature you play. |  | 49% / 48% |
| Kindred Fury | spell | 1 | Your creature gains +1 attack, and 1 more per ally of its element. | Attack that grows with allies of the same element. |  | 51% / 51% |
| Pack Unity | spell | 1 | This round, your creatures that share an element have +2 attack. | This-round attack for creatures sharing an element. |  | 50% / 61% |
| Blood Price | spell | 1 | Your creature loses 2 health. Deal 3 to the creature facing it. | Your creature pays health to hit the one facing it. |  | 50% / 47% |
| Last Charge | spell | 1 | Your creature falls and deals its health to the creature facing it. | Your creature falls to hit the one facing it with its health. |  | 50% / 47% |
| Meditate | utility | 1 | Your creature loses all its attack. Draw a card per point lost, up to 3. | Trades a creature's attack for cards. |  | 50% / 45% |
| Shield Wall | spell | 1 | Your creature skips its next attack. Your others gain a ward. | One creature rests so the others get wards. |  | 50% / 55% |
| Devour | spell | 2 | Your creature falls. Your strongest gains its attack and health. | Merges a creature into your strongest. |  | 50% / 59% |
| Bone Armor | spell | 1 | Your creature loses 2 health. It and allies beside it gain a ward. | Your creature pays health for wards on it and beside it. |  | 52% / 56% |
| Life for Life | spell | 0 | Your creature falls. You heal as much as the health it had. Draw a card. | Free: turns a creature into healing and a card. |  | 50% / 50% |
| Blood Rite | spell | 0 | You lose 2 health. One of your creatures gains +2 attack. | Free: you pay health for attack. |  | 53% / 56% |
| Overexert | spell | 1 | Your creature strikes twice this round, then skips its next attack. | Cheap double strike that tires the creature after. |  | 50% / 47% |
| Bog Trap | trap | 1 | The next creature the rival plays is stunned. | Hidden stun for the next creature played. |  | 49% / 47% |
| Counter Charm | trap | 1 | The next utility card the rival plays does nothing. | Hidden counter to the next utility card. |  | 47% / 43% |
| Sidestep | spell | 0 | Move your creature one lane over, swapping places if needed. | Free: moves your creature to another lane. |  | 51% / 50% |
| Shove | spell | 1 | Move a rival creature one lane over, swapping places if needed. | Moves a rival creature to another lane. |  | 49% / 45% |
| Tidal Wave | spell | 3 | Return every rival creature with 3 health or less to its owner's hand. | Sends every small rival creature home. |  | 44% / 37% |
| Mirror Image | spell | 2 | Copy your creature into an empty lane. The copy has 1 health. | Copies your creature as a fragile double. |  | 49% / 43% |
| Doppelganger | spell | 4 | Copy a rival creature into an empty lane of yours, half healed. | Steals a copy of a rival creature. |  | 50% / 35% |
| Steal Strength | spell | 2 | A rival creature has 2 less attack this round. Your creature facing it has 2 more. | Moves attack from their creature to yours for the round. |  | 48% / 44% |
| Silence | spell | 1 | A creature loses its keywords and ability for the match. | Strips keywords and ability for good. |  | 49% / 42% |
| Weary | spell | 2 | A rival creature misses its next two attacks. | Takes two blows away from one creature. |  | 48% / 43% |
| Disarm | spell | 0 | A rival creature has 2 less attack this round. | Free: a rival creature hits for 2 less this round. |  | 52% / 51% |
| Provoke | spell | 1 | One of your creatures has Guard this round and gains 2 health. | Guard this round, and lasting health. |  | 50% / 48% |
| Take Wing | spell | 0 | One of your creatures has Flying this round. | Free: Flying this round. |  | 52% / 54% |
| Vampiric Kiss | spell | 0 | One of your creatures has Lifelink this round. | Free: Lifelink this round. |  | 51% / 52% |
| Stampede | spell | 2 | Your creatures gain Trample and +2 attack this round. | Your whole board tramples this round. |  | 50% / 49% |
| Hex | spell | 3 | A rival creature loses its keywords and ability and has 1 attack. | Strips a creature and drops its attack to 1. |  | 49% / 43% |
| Shatter | spell | 1 | Break a creature's ward and gear, then deal 2 damage to it. | Breaks wards and gear, then hits. |  | 53% / 50% |
| Earthquake | spell | 3 | Deal 3 damage to every creature without Flying, yours too. | Big damage to every ground creature, both sides. |  | 49% / 39% |
| Rummage | utility | 0 | Discard the first card in your hand. Draw 2 cards. | Free: swaps your first card for two. |  | 52% / 53% |
| Kindred Call | utility | 1 | Draw a creature of its element from your deck, or any card if none. | Searches for a creature of the same element. |  | 47% / 47% |
| Arcane Search | utility | 1 | Draw the first spell or utility card in your deck, or any card if none. | Searches for a spell or utility card. |  | 48% / 47% |
| Exhume | spell | 4 | Your best fallen creature comes back to an empty lane, half healed. | Brings your best fallen creature back into play. |  | 46% / 42% |
| Return to Earth | utility | 1 | Shuffle your fallen creatures back into your deck. Draw a card. | Shuffles your fallen creatures back into the deck. |  | 51% / 55% |
| Gather the Fallen | utility | 2 | Draw a card for each of your creatures that has fallen, up to 3. | Draws for each creature of yours that has fallen. |  | 51% / 51% |
| Arcane Echo | utility | 1 | Draw a card, and 1 more for each spell you cast earlier this round. | Draws more the more spells you cast before it. |  | 50% / 50% |
| Momentum | utility | 1 | Gain 1 spirit, and 1 more for each spell you cast earlier this round. | Spirit that grows with spells cast before it. |  | 50% / 49% |
| Royal Decree | spell | 3 | Your creature gains 1 attack and 1 health for each rarity step. | A buff that only rare creatures get anything from. |  | 50% / 58% |
| Heirloom | utility | 1 | Draw a card, or 2 if you have an Epic or Mythic creature in play. | Draws more if you have an Epic or Mythic in play. |  | 48% / 47% |
| Prism Burst | spell | 2 | Deal 1 damage to a creature, +1 per element among your creatures. | Damage that grows with your elements in play. |  | 50% / 48% |
| Ossuary Bell | utility | 2 | Stays in play. When one of your creatures falls, gain 1 spirit. | Each of your falls gives you spirit. |  | 50% / 49% |
| Feather Cloak | gear | 1 | It has Flying. | Gear: Flying for the match. |  | 50% / 49% |
| War Harness | gear | 2 | It has Trample and +1 attack. | Gear: Trample and +1 attack for the match. |  | 49% / 47% |
| Blood Charm | gear | 1 | It has Lifelink. | Gear: Lifelink for the match. |  | 49% / 49% |
| Tower Shield | gear | 2 | It has Guard and +2 health. | Gear: Guard and health for the match. |  | 48% / 45% |
| Thunderstorm | field | 2 | At the end of each round, every creature takes 1 damage. | Field: every creature takes 1 each round. |  | 47% / 28% |
| Blood Moon | field | 2 | Every creature has Lifelink. | Field: every creature has Lifelink. |  | 47% / 52% |

## Creatures

Attack and health are each tier's, at Common (rarer cards are stronger). "Extras" are the points of the creature's keywords, ability and move; "Off" is how far that sits from the middle of its tier (flagged past 1.25).

| Creature | Tier | Atk/Hp | Move | Keywords | Ability | Extras | Off | Win % |
|---|---|---|---|---|---|---|---|---|
| Acorn Squirrel | 1 | 1/3 | Spit |  | Last breath: gain 2 spirit. | 1.60 | +0.60 | 51% / 46% |
| Bone Beetle | 1 | 1/3 | Sting |  | When an ally falls: +1 attack. | 1.10 | +0.10 | 49% / 43% |
| Bramble Hen | 1 | 2/3 | Bite | Guard |  | 0.50 | -0.50 | 49% / 45% |
| Burrow Fox | 1 | 2/3 | Bite |  | When played: draw a card. | 1.00 | +0.00 | 51% / 49% |
| Capling | 1 | 1/3 | Spit |  | Last breath: you heal 2. | 1.10 | +0.10 | 47% / 42% |
| Clay Basker | 1 | 2/3 | Bite | Enrage |  | 0.50 | -0.50 | 50% / 48% |
| Dew Slime | 1 | 2/3 | Bite |  | When played: you heal 2. | 0.70 | -0.30 | 46% / 43% |
| Gloom Bat | 1 | 1/3 | Charge | Lifelink |  | 1.25 | +0.25 | 48% / 45% |
| Lantern Capling | 1 | 1/3 | Spit |  | End of round: you heal 2. | 1.60 | +0.60 | 48% / 45% |
| Honey Beetle | 1 | 1/3 | Sting |  | When played: you heal 3. | 1.65 | +0.65 | 50% / 48% |
| Leaf Hare | 1 | 2/3 | Bite | Stealth |  | 0.25 | -0.75 | 48% / 44% |
| Meadow Hopper | 1 | 2/3 | Bite | Swift |  | 0.50 | -0.50 | 50% / 47% |
| Mire Slime | 1 | 2/3 | Bite | Regenerate |  | 0.75 | -0.25 | 49% / 45% |
| Mud Eel | 1 | 2/3 | Bite | Thorns |  | 0.50 | -0.50 | 49% / 45% |
| Burrow Pup | 1 | 2/3 | Bite | Guard |  | 0.50 | -0.50 | 47% / 43% |
| Prism Moth | 1 | 1/3 | Burst |  | When played: the allies beside it gain a ward. | 1.35 | +0.35 | 51% / 47% |
| Puff Moth | 1 | 1/3 | Burst | Flying |  | 1.35 | +0.35 | 51% / 47% |
| Reef Jelly | 1 | 1/3 | Sting | Thorns |  | 1.10 | +0.10 | 49% / 43% |
| Salt Gull | 1 | 2/3 | Bite | Flying |  | 0.75 | -0.25 | 53% / 53% |
| Sand Skink | 1 | 2/3 | Bite |  | Last breath: draw a card. | 0.80 | -0.20 | 50% / 49% |
| Shore Seal | 1 | 1/3 | Slam |  | Pack: +1 attack for each ally. | 1.40 | +0.40 | 48% / 43% |
| Snow Hare | 1 | 2/3 | Bite | Stealth |  | 0.25 | -0.75 | 47% / 42% |
| Snowcap Penguin | 1 | 2/3 | Bite | Swift |  | 0.50 | -0.50 | 49% / 45% |
| Spore Slime | 1 | 1/3 | Burst |  | When played: poison the creature facing it. | 1.20 | +0.20 | 47% / 40% |
| Steppe Runner | 1 | 1/3 | Charge | Swift |  | 1.00 | +0.00 | 49% / 46% |
| Tide Crab | 1 | 1/3 | Sting | Sturdy |  | 1.35 | +0.35 | 48% / 43% |
| Tidepool Snail | 1 | 2/3 | Bite | Sturdy | End of round: it heals 1. | 1.25 | +0.25 | 49% / 48% |
| Bark Stumpkin | 2 | 2/4 | Slam | Sturdy | End of round: it heals 1. | 2.05 | +0.70 | 52% / 54% |
| Pale Newt | 2 | 2/4 | Spit | Regenerate |  | 1.35 | +0.00 | 50% / 48% |
| Bog Toad | 2 | 2/4 | Spit |  | When played: return the creature facing it to hand if it costs 3 or less. | 1.50 | +0.15 | 51% / 53% |
| Candle Wisp | 2 | 2/4 | Spit |  | Last breath: it goes back to your hand, once. | 1.60 | +0.25 | 50% / 48% |
| Carrion Bird | 2 | 2/4 | Charge | Flying | Last breath: you heal 1. | 1.50 | +0.15 | 54% / 57% |
| Cave Bat | 2 | 2/4 | Charge | Lifelink |  | 1.25 | -0.10 | 50% / 49% |
| Cinder Imp | 2 | 2/4 | Spit |  | When played: deal 1 to the creature facing it. | 1.10 | -0.25 | 50% / 47% |
| Clover Stag | 2 | 2/4 | Charge |  | Rally: allies beside it have +2 attack. | 1.70 | +0.35 | 56% / 60% |
| Dune Scorpion | 2 | 2/4 | Sting | Stealth, Pierce |  | 1.35 | +0.00 | 47% / 42% |
| Dune Strider | 2 | 2/4 | Charge | Swift | Deals 1 more to the rival player. | 1.60 | +0.25 | 53% / 54% |
| Dust Devil | 2 | 2/4 | Burst | Enrage |  | 1.10 | -0.25 | 49% / 47% |
| Dust Jackal | 2 | 3/4 | Bite |  | Pack: +1 attack for each ally. | 0.60 | -0.75 | 52% / 54% |
| Russet Owl | 2 | 2/4 | Charge |  | Deals 1 more to the rival player. | 1.10 | -0.25 | 51% / 50% |
| Ember Salamander | 2 | 2/4 | Spit | Regenerate |  | 1.35 | +0.00 | 51% / 50% |
| Glimmer Wisp | 2 | 2/4 | Burst |  | Your first spell each round costs 1 less. | 1.20 | -0.15 | 48% / 44% |
| Deep Slime | 2 | 2/4 | Burst |  | Last breath: gain 2 spirit. | 1.60 | +0.25 | 51% / 48% |
| Grass Viper | 2 | 2/4 | Sting | Swift, Stealth |  | 1.35 | +0.00 | 50% / 49% |
| Harbor Pelican | 2 | 2/4 | Spit |  | When played: draw a card. | 1.60 | +0.25 | 48% / 47% |
| Harvest Boar | 2 | 2/4 | Charge |  | When played: gain 1 spirit. | 1.40 | +0.05 | 51% / 51% |
| Hollow Owl | 2 | 2/4 | Charge | Flying |  | 1.25 | -0.10 | 54% / 55% |
| Lantern Jelly | 2 | 2/4 | Burst |  | End of round: deal 1 to the creature facing it. | 1.40 | +0.05 | 47% / 43% |
| Cackle Hound | 2 | 3/4 | Bite |  | Pack: +1 attack for each ally. | 0.60 | -0.75 | 53% / 54% |
| Magma Slime | 2 | 2/4 | Burst |  | Last breath: deal 2 to the creature facing it. | 1.40 | +0.05 | 48% / 44% |
| Moss Wolf | 2 | 3/4 | Bite |  | When it fells a creature: +1 attack and +1 health. | 0.60 | -0.75 | 51% / 52% |
| Mycelid | 2 | 3/4 | Bite |  | When played: the creature facing it has 2 less attack. | 0.80 | -0.55 | 52% / 51% |
| Prickle Walker | 2 | 2/4 | Volley | Thorns |  | 1.30 | -0.05 | 48% / 42% |
| Reed Heron | 2 | 2/4 | Sting | Swift, Pierce |  | 1.60 | +0.25 | 52% / 51% |
| Rime Wisp | 2 | 2/4 | Burst | Chill |  | 1.10 | -0.25 | 51% / 50% |
| Veil Toad | 2 | 2/4 | Spit | Stealth |  | 0.85 | -0.50 | 48% / 42% |
| Shard Lizard | 2 | 3/4 | Bite |  | End of round: it gains +1 attack. | 0.80 | -0.55 | 52% / 53% |
| Soot Bat | 2 | 2/4 | Spit | Flying |  | 1.35 | +0.00 | 51% / 51% |
| Surf Otter | 2 | 3/4 | Bite |  | When it fells a creature: +1 attack and +1 health. | 0.60 | -0.75 | 52% / 54% |
| Tar Slime | 2 | 3/4 | Bite |  | Sap: steals 1 attack from what it strikes. | 0.60 | -0.75 | 49% / 48% |
| Thistle Boar | 2 | 2/4 | Charge | Trample |  | 1.25 | -0.10 | 50% / 48% |
| Bramble Fox | 2 | 3/4 | Bite | Thorns |  | 0.50 | -0.85 | 50% / 51% |
| Thorn Spider | 2 | 2/4 | Spit |  | When played: stun the creature facing it. | 1.35 | +0.00 | 50% / 48% |
| Vault Scarab | 2 | 2/4 | Sting |  | When an ally falls: +1 attack. | 1.10 | -0.25 | 49% / 48% |
| Tusk Seal | 2 | 2/4 | Slam | Guard, Thorns |  | 1.80 | +0.45 | 45% / 41% |
| Ash Hound | 3 | 2/6 | Charge | Swift |  | 1.00 | -0.55 | 52% / 53% |
| Bloom Shambler | 3 | 2/6 | Volley |  | When played: your other creatures gain +2 health. | 1.80 | +0.25 | 50% / 52% |
| Dome Tortoise | 3 | 2/6 | Slam | Sturdy |  | 1.55 | +0.00 | 52% / 55% |
| Fern Raptor | 3 | 2/6 | Charge | Trample, Stealth |  | 1.50 | -0.05 | 48% / 50% |
| Frost Lynx | 3 | 3/6 | Bite | Trample |  | 0.75 | -0.80 | 51% / 54% |
| Furnace Beetle | 3 | 2/6 | Charge | Thorns, Sturdy |  | 1.75 | +0.20 | 53% / 59% |
| Gem Serpent | 3 | 2/6 | Burst |  | Sap: steals 1 attack from what it strikes. | 1.20 | -0.35 | 50% / 52% |
| Geode Crab | 3 | 2/6 | Slam | Sturdy | Last breath: draw a card. | 2.35 | +0.80 | 50% / 53% |
| Gourd Golem | 3 | 2/6 | Slam | Guard | Last breath: your other creatures gain +2 attack. | 2.50 | +0.95 | 47% / 47% |
| Maple Stag | 3 | 2/6 | Charge | Trample | End of round: it heals 1. | 1.75 | +0.20 | 53% / 56% |
| Marsh Snapper | 3 | 3/6 | Bite | Sturdy |  | 0.75 | -0.80 | 53% / 55% |
| Mesa Ram | 3 | 2/6 | Charge | Trample | In the center lane: +1 attack. | 1.65 | +0.10 | 53% / 56% |
| Hoard Mimic | 3 | 3/6 | Bite | Stealth | When played: draw a card. | 1.25 | -0.30 | 50% / 51% |
| Ore Crawler | 3 | 2/6 | Sting | Pierce |  | 1.10 | -0.45 | 48% / 47% |
| Pasture Ram | 3 | 2/6 | Charge | Enrage |  | 1.00 | -0.55 | 53% / 56% |
| Quartz Ram | 3 | 2/6 | Charge | Trample |  | 1.25 | -0.30 | 50% / 51% |
| Rib Stalker | 3 | 3/6 | Bite | Lifelink | When it fells a creature: +1 attack and +1 health. | 1.35 | -0.20 | 55% / 60% |
| Hollow Armor | 3 | 2/6 | Slam | Guard, Regenerate |  | 2.05 | +0.50 | 47% / 45% |
| Shelf Tortoise | 3 | 2/6 | Slam | Guard | End of round: it heals 1. | 1.80 | +0.25 | 54% / 56% |
| Stalagmite Crab | 3 | 2/6 | Slam | Stealth, Sturdy |  | 1.80 | +0.25 | 50% / 52% |
| Gill Spider | 3 | 2/6 | Sting | Stealth | When it fells a creature: +1 attack and +1 health. | 1.45 | -0.10 | 49% / 50% |
| Storm Hawk | 3 | 2/6 | Charge | Flying |  | 1.25 | -0.30 | 55% / 59% |
| Sun Cobra | 3 | 2/6 | Spit |  | When played: deal 2 to the creature facing it. | 1.60 | +0.05 | 51% / 52% |
| Thunder Ram | 3 | 2/6 | Charge | Trample | Deals 1 more to the rival player. | 1.85 | +0.30 | 51% / 52% |
| Woolly Yak | 3 | 2/6 | Charge | Trample, Sturdy |  | 2.00 | +0.45 | 52% / 55% |
| Archive Serpent | 4 | 3/7 | Volley |  | +1 attack this round for each spell you cast. | 1.30 | -0.55 | 50% / 56% |
| Elder Bear | 4 | 3/7 | Slam | Guard, Enrage |  | 1.80 | -0.05 | 51% / 57% |
| Fen Croc | 4 | 3/7 | Charge | Trample | When it fells a creature: +1 attack and +1 health. | 1.85 | +0.00 | 52% / 63% |
| Ledge Gargoyle | 4 | 3/7 | Slam | Flying, Sturdy |  | 2.30 | +0.45 | 54% / 65% |
| Ice Golem | 4 | 3/7 | Volley | Chill | Last breath: deal 2 to the creature facing it. | 2.10 | +0.25 | 48% / 49% |
| Plains Bison | 4 | 3/7 | Charge | Trample | Pack: +1 attack for each ally. | 1.85 | +0.00 | 54% / 63% |
| Sandstone Golem | 4 | 3/7 | Slam | Guard, Sturdy |  | 2.05 | +0.20 | 49% / 51% |
| Field Warden | 4 | 3/7 | Volley | Guard | When an ally falls: +1 attack. | 1.80 | -0.05 | 51% / 53% |
| Star Stag | 4 | 3/7 | Charge | Stealth | Rally: allies beside it have +1 attack. | 1.35 | -0.50 | 53% / 63% |
| Tunnel Worm | 4 | 3/7 | Charge | Trample | When played: stun the creature facing it. | 2.00 | +0.15 | 51% / 57% |
| Winter Elk | 4 | 3/7 | Charge | Trample, Chill |  | 1.75 | -0.10 | 51% / 62% |
| Ossuary Walker | 5 | 4/9 | Slam | Guard | When an ally falls: +2 attack. | 2.30 | -0.25 | 48% / 54% |
| Crystal Golem | 5 | 4/9 | Volley | Sturdy | End of round: it gains a ward. | 2.55 | +0.00 | 52% / 73% |
| Elder Morel | 5 | 4/9 | Volley | Regenerate | When played: your other creatures gain +3 health. | 3.05 | +0.50 | 54% / 75% |
| Ember Drake | 5 | 4/9 | Volley | Flying | When played: deal 1 to every rival creature. | 2.55 | +0.00 | 54% / 73% |
| Lava Golem | 5 | 4/9 | Slam | Thorns | Last breath: deal 3 to the creature facing it. | 2.50 | -0.05 | 50% / 57% |
| Sea Serpent | 5 | 4/9 | Volley |  | When played: return the creature facing it to hand if it costs 4 or less. | 2.00 | -0.55 | 50% / 71% |
| Standing Sentinel | 5 | 4/9 | Slam | Guard, Sturdy | End of round: deal 2 to the creature facing it. | 3.65 | +1.10 | 47% / 62% |
| The Harvest Warden | 6 | 5/11 | Slam | Guard | Last breath: your other creatures gain +2 attack. | 2.50 | -0.05 | 51% / 65% |
| The Ossuary Walker | 6 | 5/11 | Slam | Lifelink | When an ally falls: +2 attack. | 2.55 | +0.00 | 47% / 76% |
| The Broodmother | 6 | 5/11 | Sting | Lifelink | End of round: deal 2 to the creature facing it. | 2.95 | +0.40 | 52% / 75% |
| The Tide Mother | 6 | 5/11 | Volley | Lifelink | When played: return the creature facing it to hand if it costs 4 or less. | 2.75 | +0.20 | 50% / 87% |
| The Prism Sovereign | 6 | 5/11 | Volley | Pierce | Your first spell each round costs 2 less. | 2.50 | -0.05 | 43% / 67% |
| The Buried Colossus | 6 | 5/11 | Slam | Guard, Sturdy | In the center lane: +2 attack. | 2.85 | +0.30 | 44% / 84% |
| The Hollow King | 6 | 5/11 | Slam | Pierce | When played: destroy the creature facing it if it costs 4 or less. | 3.30 | +0.75 | 50% / 70% |
| The Elder Morel | 6 | 5/11 | Burst | Regenerate | End of round: you heal 3. | 2.85 | +0.30 | 45% / 67% |
| The Hollow Stag | 6 | 5/11 | Charge | Trample | Allies have +1 attack. | 2.15 | -0.40 | 45% / 67% |
| The Iron Warden | 6 | 5/11 | Slam | Guard, Thorns | End of round: it heals 2. | 2.80 | +0.25 | 50% / 78% |
| The Slime King | 6 | 5/11 | Slam | Regenerate | Last breath: it goes back to your hand, once. | 2.55 | +0.00 | 52% / 64% |
| The Pale Scholar | 6 | 5/11 | Burst | Flying | When played: draw a card. | 2.35 | -0.20 | 49% / 75% |
| The Storm Sentinel | 6 | 5/11 | Charge | Swift, Trample | Deals 2 more to the rival player. | 2.95 | +0.40 | 48% / 82% |
| Old Snapjaw | 6 | 6/11 | Bite | Trample, Stealth | When it fells a creature: +2 attack and +2 health. | 2.20 | -0.35 | 47% / 76% |
| The Glacier Heart | 6 | 5/11 | Slam | Sturdy, Chill | End of round: it gains +1 health. | 2.65 | +0.10 | 49% / 77% |
| The Cinder Tyrant | 6 | 6/11 | Bite | Trample, Enrage | Last breath: deal 2 to the creature facing it. | 2.05 | -0.50 | 51% / 74% |
| The Deep Wyrm | 6 | 5/11 | Volley | Flying | When played: deal 1 to every rival creature. | 2.55 | +0.00 | 49% / 76% |

## Problems

None.
