# The card ledger

Written by `tests/balance.gd` (run it with `--balance`); do not edit by hand. What sets each thing apart comes from `data/card_roles.json`; the rules every card must keep are in CLAUDE.md under "Card design rules". "Win %" is, over 10000 simulated matches of random decks between careful players, how often a deck with the card in it won, then how often the player who played it won (the first is the fair measure: a dear card is played late, in games often already won). A card whose decks win more than 6 points away from the average of cards of its cost is flagged (dear cards as a whole win a little less: they are a burden early in a match).

## Moves

| Move | What it does | What sets it apart | Points | Creatures |
|---|---|---|---|---|
| Bite | A basic attack. | The plain strike: no effect of its own, so the creature's stats carry it. | 0.00 | 28 |
| Charge | +2 attack on the round it is played. | Hits hardest the round it lands: rewards playing it late to finish a lane. | 0.50 | 27 |
| Sting | Poisons what it hits for 1 damage per round. | Poison that keeps working after the blow: wins slow trades. | 0.60 | 11 |
| Slam | Stuns what it hits. | Stuns what it hits: the only move that takes the next blow away. | 0.80 | 22 |
| Spit | Ranged. Attacks first. | Ranged: hits fliers fully and strikes ahead of plain creatures (after Swift). | 0.60 | 13 |
| Volley | Hits every enemy creature for 1 less. | Hits every rival creature at once, weaker: the move against wide boards. | 0.80 | 12 |
| Burst | Also deals 1 damage to the lanes next to it. | Splashes 1 into the lanes beside: punishes creatures packed together. | 0.60 | 12 |

## Keywords

| Keyword | What it does | What sets it apart | Points | Creatures |
|---|---|---|---|---|
| Guard | Enemies that would hit you attack this creature instead, for 1 less damage. | Takes the player's blows for them, a little softened: a wall for the face. | 0.50 | 14 |
| Swift | Attacks before creatures without Swift. | Strikes before everything but a Quickened creature. | 0.50 | 8 |
| Flying | Creatures that cannot fly and are not ranged deal only 1 damage to it. | Shrugs off ground blows (1 damage) unless they are ranged or pierce. | 0.75 | 10 |
| Trample | Extra damage from a killing hit carries over to your opponent. | The only way extra damage on a creature reaches the player. | 0.75 | 16 |
| Stealth | Enemy cards cannot target it on the round it is played. | Cannot be picked by rival cards the round it lands: safe from removal once. | 0.25 | 11 |
| Lifelink | You heal for the damage it deals to your opponent. | Turns damage to the rival player into its player's health. | 0.75 | 6 |
| Thorns | Creatures that attack it take 1 damage. | Hurts whatever strikes it, so attacking it costs something. | 0.50 | 8 |
| Sturdy | Takes 1 less damage from creatures' attacks. | Takes 1 less from every creature's blow: strong against many small hits. | 0.75 | 15 |
| Chill | What it hits has 2 less attack next round. | Weakens what it hits for next round, not just now. | 0.50 | 4 |
| Pierce | Its attacks go through wards, Sturdy and Flying. | Ignores wards, Sturdy and Flying: the answer to defensive keywords. | 0.50 | 5 |
| Enrage | +2 attack while it is damaged. | Grows stronger once hurt: dangerous to leave half dead. | 0.50 | 5 |
| Regenerate | The first time it would die, it stays at 1 health. | Survives its first fall at 1 health. | 0.75 | 7 |

## Abilities

| Ability | What it does | What sets it apart | Points (flat + per step) | Creatures |
|---|---|---|---|---|
| rally | Rally: allies next to it have +N attack. | Lifts only the lanes beside it: rewards where you place it. | 0.00 + 0.60 | 2 |
| rally_all | Allies have +N attack. | Lifts every ally: a boss-sized Rally. | 0.00 + 0.90 | 1 |
| pack | Pack: +N attack for each ally. | Grows with how many allies you have in play. | 0.00 + 0.60 | 4 |
| center_atk | In the center lane: +N attack. | Wants the middle lane. | 0.00 + 0.40 | 2 |
| spell_grow | +N attack this round for each spell you cast. | Grows with the spells you cast this round. | 0.00 + 0.50 | 1 |
| feast | When it kills a creature: +N attack and +N health. | Grows each time it fells a creature. | 0.00 + 0.60 | 6 |
| hit_steal | Sap: steals N attack from what it hits. | Takes attack away from what it hits for good. | 0.00 + 0.60 | 2 |
| surge | Deals N more damage to your opponent. | Extra damage only when it hits the player. | 0.00 + 0.60 | 4 |
| scavenge | When an ally dies: +N attack. | Grows when your own creatures fall. | 0.00 + 0.50 | 5 |
| prism | Your first spell each round costs N less. | Makes your first spell each round cheaper. | 0.00 + 0.60 | 2 |
| play_draw | When played: draw a card. | Replaces itself with a card. | 1.00 + 0.00 | 4 |
| play_heal | When played: you heal N. | Heals you as it lands. | 0.00 + 0.35 | 2 |
| play_ping | When played: deal N to the creature facing it. | Shoots the creature facing it as it lands. | 0.00 + 0.50 | 2 |
| play_zap | When played: deal N to every enemy creature. | Hits every rival creature as it lands. | 0.00 + 1.00 | 2 |
| play_stun | When played: stun the creature facing it. | Stuns the creature facing it as it lands. | 0.75 + 0.00 | 2 |
| play_bounce | When played: return the creature facing it to hand if it costs N or less. | Sends a cheap facing creature back to hand. | 0.00 + 0.30 | 3 |
| play_ward | When played: the allies next to it gain a ward. | Wards the allies beside it. | 0.75 + 0.00 | 1 |
| play_spirit | When played: gain N spirit. | Refunds spirit as it lands. | 0.00 + 0.90 | 1 |
| play_grow_allies | When played: your other creatures gain +N health. | Toughens every other ally as it lands. | 0.00 + 0.50 | 2 |
| play_weaken | When played: the creature facing it has N less attack. | Weakens the creature facing it as it lands. | 0.00 + 0.40 | 1 |
| play_kill | When played: destroy the creature facing it if it costs N or less. | Destroys a cheap facing creature as it lands. | 0.00 + 0.50 | 1 |
| breath_dmg | When it dies: deal N to the creature facing it. | Hits back when it falls. | 0.00 + 0.40 | 4 |
| breath_heal | When it dies: you heal N. | Heals you when it falls. | 0.00 + 0.25 | 2 |
| breath_draw | When it dies: draw a card. | Leaves a card behind when it falls. | 0.80 + 0.00 | 2 |
| breath_spirit | When it dies: gain N spirit. | Leaves spirit behind when it falls. | 0.00 + 0.50 | 2 |
| breath_allies | When it dies: your other creatures gain +N attack. | Its fall makes the others stronger. | 0.00 + 0.60 | 2 |
| breath_return | When it dies: it goes back to your hand, once. | Comes back to your hand once when it falls. | 1.00 + 0.00 | 2 |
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
| Spark | spell | 1 | Deal 2 damage to a creature. | Cheapest real damage to a creature. | dmg (3) | 51% / 49% |
| Venom | spell | 1 | Deal 1 damage to a creature and poison it for 1 more each round. | Small damage that keeps going. |  | 52% / 49% |
| Mend | spell | 1 | Heal one of your creatures by 3. | Heals one of your creatures. |  | 52% / 54% |
| Whetstone | spell | 1 | Give one of your creatures +2 attack for the match. | Cheap lasting attack for one creature. | atk (2) | 51% / 52% |
| Quicken | spell | 0 | One of your creatures attacks first this round. | Free: lets one creature strike first. |  | 53% / 55% |
| Recall | spell | 0 | Return one of your creatures to your hand, fully healed. | Free: saves a creature by bringing it home healed. |  | 53% / 52% |
| Kindle | utility | 1 | Next round you gain 1 more spirit. Draw a card. | A card now and a spirit next round. |  | 53% / 55% |
| Firebolt | spell | 2 | Deal 3 damage to a creature. | Mid-sized damage to one creature. | dmg (3) | 51% / 47% |
| Dart | spell | 2 | Deal 3 damage to your opponent. | Cheap damage to the player, skipping the board. | face (2) | 47% / 42% |
| Snare | spell | 1 | Stun a creature. It misses its next attack. | Takes one creature's next blow away. |  | 51% / 45% |
| Barkskin | spell | 1 | One of your creatures gains 3 health. | Cheap lasting health for one creature. | hp (2) | 52% / 52% |
| Ward | spell | 1 | Block the next damage one of your creatures would take. | Blocks one hit on one creature. |  | 50% / 50% |
| Tonic | spell | 1 | You heal 3. | Cheap healing for you. | heal_me (2) | 46% / 45% |
| Insight | utility | 2 | Draw 2 cards. | Plain card draw. | draw (2) | 49% / 45% |
| Spike Pit | utility | 1 | Stays in play. Enemy creatures take 1 damage when played. | Lasting damage to each creature the rival plays. |  | 53% / 51% |
| Focus Stone | utility | 0 | Stays in play. Your damage spells deal 1 more damage. | Free: lasting boost to your damage spells. |  | 49% / 48% |
| Cull | spell | 2 | Destroy a creature with 3 health or less. | Cheap kill, but only for small creatures. | kill (3) | 52% / 46% |
| Wither | spell | 2 | Give a creature -2 attack for the match. | Lasting attack loss on a rival creature. |  | 50% / 45% |
| Gust | spell | 3 | Return an enemy creature to its owner's hand. Draw a card. | Tempo: sends a rival creature home and draws. |  | 49% / 46% |
| Fury | spell | 2 | Give one of your creatures +3 attack for the match. | Big lasting attack for one creature. | atk (2) | 53% / 53% |
| Wellspring | utility | 3 | Stays in play. You gain 1 more spirit every round. Draw a card. | Lasting extra spirit every round. |  | 50% / 53% |
| Healing Spring | utility | 2 | Stays in play. Your creatures heal 1 every round. | Lasting healing for all your creatures. |  | 49% / 45% |
| Scholar's Lantern | utility | 3 | Stays in play. Draw 1 more card every round. | Lasting extra card every round. |  | 49% / 52% |
| Bulwark | utility | 2 | Stays in play. You take 1 less damage from every attack. | Lasting less damage to you. |  | 47% / 44% |
| Fireball | spell | 3 | Deal 5 damage to a creature and 1 to those next to it. | Big damage with splash into the lanes beside. |  | 54% / 56% |
| Hailstorm | spell | 3 | Deal 2 damage to every enemy creature. | Board-wide damage to rival creatures. | dmg_all (2) | 51% / 50% |
| Frenzy | spell | 2 | One of your creatures attacks twice this round. | One creature strikes twice this round. |  | 47% / 46% |
| Banquet | spell | 3 | You heal 6. Draw a card. | Big healing for you, and a card. | heal_me (2) | 49% / 45% |
| Deep Study | utility | 3 | Draw 3 cards. | More card draw, a better rate. | draw (2) | 48% / 55% |
| War Drum | utility | 3 | Stays in play. Your creatures have +1 attack. | Lasting +1 attack for all your creatures. |  | 48% / 53% |
| Banish | spell | 5 | Destroy a creature. | Destroys anything: the dearest answer. | kill (3) | 49% / 49% |
| Meteor | spell | 5 | Deal 6 damage to your opponent. | Big damage to the player: a finisher. | face (2) | 51% / 57% |
| Zap | spell | 1 | Deal 1 damage to a creature. Draw a card. | Tiny damage that replaces itself. |  | 52% / 52% |
| Cleanse | spell | 0 | Cure your creature of poison, stun, chill and lost attack. Heal it by 1. | Free: undoes poison, stun, chill and weakening. |  | 52% / 55% |
| Bargain | utility | 0 | Draw 1 card. You lose 1 health. | Free card for 1 health. | pact (2) | 49% / 48% |
| Spirit Tap | utility | 0 | Give your creature -1 attack for the match. Gain 2 spirit. | Trades a creature's attack for spirit. |  | 50% / 49% |
| Siphon | spell | 2 | Deal 3 damage to a creature. You heal 2. | Damage to a creature that also heals you. |  | 50% / 47% |
| Rally Cry | spell | 2 | Your creatures have +2 attack this round. | Everyone hits harder this round. |  | 49% / 49% |
| Stoneskin | spell | 2 | One of your creatures gains 6 health. | Big lasting health for one creature. | hp (2) | 53% / 55% |
| Mass Mend | spell | 2 | Heal each of your creatures by 2. | Heals all your creatures a little. |  | 50% / 54% |
| Offering | utility | 1 | Sacrifice one of your creatures. Draw 2 cards and gain 1 spirit. | Trades a creature for cards and spirit. |  | 55% / 57% |
| Dispel | spell | 1 | Destroy enemy traps, their newest utility card and the field. | Clears the rival's traps, newest utility and the field. |  | 48% / 49% |
| Snap Trap | trap | 1 | The next creature your opponent plays takes 3 damage. | Hidden damage to the next creature played. |  | 51% / 51% |
| Vengeance | trap | 1 | When one of your creatures dies, your opponent takes 3 damage. | Hidden damage to the rival when yours falls. |  | 51% / 47% |
| Thorn Mail | gear | 1 | It gains 2 health and has Thorns. | Gear: health and Thorns. |  | 54% / 56% |
| Banner | gear | 1 | It and the creatures next to it have +1 attack. | Gear: attack for it and its neighbors. |  | 50% / 50% |
| Full Moon | field | 1 | Every creature has +1 attack. Draw a card. | Field: everyone hits harder, and a card. |  | 50% / 59% |
| Smite | spell | 4 | Deal 7 damage to a creature. | The biggest single-target damage. | dmg (3) | 50% / 50% |
| Chain Lightning | spell | 4 | Deal 3 damage to a creature, 2 to another and 1 to a third. | Damage spread over three creatures. |  | 50% / 48% |
| Crescendo | spell | 2 | Deal 2 damage to a creature, +2 for each spell you cast earlier this round. | Damage that grows with spells cast before it. |  | 48% / 44% |
| Execute | spell | 3 | Destroy a creature with 6 health or less. | Kills mid-sized creatures. | kill (3) | 52% / 50% |
| Plague | spell | 3 | Deal 1 damage to every enemy creature and poison them all. | Poisons the whole rival board. |  | 51% / 48% |
| Soul Pact | utility | 1 | Draw 3 cards. You lose 3 health. | Three cards for 3 health. | pact (2) | 52% / 52% |
| Overcharge | utility | 0 | Gain 2 spirit and draw a card. Next round you gain 2 less. | Spirit now, less next round. |  | 55% / 55% |
| Bone Altar | utility | 2 | Stays in play. Losing a creature deals 1 damage to your opponent. | Each of your falls hurts the rival. |  | 48% / 49% |
| Toll Gate | utility | 1 | Stays in play. Your opponent's spell, trap, gear and field cards cost 1 more. | Makes the rival's non-creature cards dearer. |  | 47% / 45% |
| Pitfall | trap | 1 | The next creature to hit you directly takes 2 damage and is stunned. | Hidden punishment for hitting you directly. |  | 54% / 54% |
| Twin Fang | gear | 1 | Each time it attacks, your opponent also takes 1 damage. | Gear: chip damage to the player on every attack. |  | 46% / 43% |
| Drought | field | 1 | Nothing can heal, neither creatures nor players. | Field: nobody heals. |  | 48% / 31% |
| Frost Nova | spell | 4 | Stun every enemy creature. | Stuns the whole rival board for a round. |  | 49% / 36% |
| Armory | utility | 2 | Stays in play. Creatures you play start with a ward. | Lasting ward on every creature you play. |  | 51% / 50% |
| Hush | trap | 1 | The next spell your opponent casts does nothing. | Hidden counter to the next spell. |  | 51% / 48% |
| Lifeline | gear | 1 | It has Regenerate: the first time it would die, it stays at 1 health. | Gear: Regenerate. |  | 52% / 54% |
| Fog | field | 2 | Spell cards cannot target creatures. | Field: no spell can pick a creature. |  | 47% / 38% |
| Inferno | spell | 6 | Deal 4 damage to every enemy creature. | The biggest board-wide damage. | dmg_all (2) | 50% / 59% |
| Second Wind | spell | 1 | Return your most recently killed creature to your hand. | Brings your last fallen creature back to hand. |  | 49% / 48% |
| Adrenaline | spell | 1 | One of your creatures has +3 attack this round. | Big attack for one creature, this round only. |  | 52% / 53% |
| Wild Growth | spell | 1 | One of your creatures gains +1 attack and +1 health. | Cheap lasting attack and health together. | grow (2) | 51% / 51% |
| Overgrowth | spell | 4 | One of your creatures gains +3 attack and +3 health. | Big lasting attack and health together. | grow (2) | 52% / 60% |
| Verdant Surge | spell | 2 | Each of your creatures gains +1 attack and +1 health. | Lasting +1/+1 for your whole board. |  | 50% / 54% |
| Hallowed Lane | utility | 2 | Your creature in this lane has +1 attack and takes 1 less damage. | Makes one of your lanes stronger for good. |  | 52% / 54% |
| Summoning Circle | utility | 2 | The next creature you play has +2 attack and +2 health. | Boosts the next creature you play. |  | 51% / 51% |
| Totem of Vigor | utility | 2 | Stays in play. Creatures you play start with +2 health. | Lasting extra health on every creature you play. |  | 51% / 52% |
| Kindred Fury | spell | 1 | Your creature gains +1 attack, plus 1 for each ally of its element. | Attack that grows with allies of the same element. |  | 51% / 51% |
| Pack Unity | spell | 1 | This round, your creatures that share an element have +2 attack. | This-round attack for creatures sharing an element. |  | 49% / 58% |
| Blood Price | spell | 1 | Your creature loses 2 health and deals 3 damage to the one facing it. | Your creature pays health to hit the one facing it. |  | 51% / 48% |
| Last Charge | spell | 1 | Sacrifice a creature. The one facing it takes its health as damage. | Your creature falls to hit the one facing it with its health. |  | 48% / 44% |
| Meditate | utility | 1 | Your creature loses all attack. Draw a card for each point, up to 3. | Trades a creature's attack for cards. |  | 48% / 48% |
| Shield Wall | spell | 1 | Your creature skips its next attack. Your others gain a ward. | One creature rests so the others get wards. |  | 51% / 57% |
| Devour | spell | 2 | Sacrifice a creature. Your strongest gains its attack and health. | Merges a creature into your strongest. |  | 49% / 54% |
| Bone Armor | spell | 1 | Your creature loses 2 health. It and the allies next to it gain a ward. | Your creature pays health for wards on it and beside it. |  | 52% / 56% |
| Life for Life | spell | 0 | Sacrifice your creature. You heal by the health it had. Draw a card. | Free: turns a creature into healing and a card. |  | 48% / 47% |
| Blood Rite | spell | 0 | You lose 2 health. One of your creatures gains +2 attack. | Free: you pay health for attack. |  | 51% / 55% |
| Overexert | spell | 1 | Your creature attacks twice this round, then skips its next attack. | Cheap double strike that tires the creature after. |  | 48% / 46% |
| Bog Trap | trap | 1 | The next creature your opponent plays is stunned. | Hidden stun for the next creature played. |  | 47% / 45% |
| Counter Charm | trap | 1 | The next utility card your opponent plays does nothing. | Hidden counter to the next utility card. |  | 44% / 41% |
| Sidestep | spell | 0 | Move your creature one lane over, swapping places if needed. | Free: moves your creature to another lane. |  | 54% / 53% |
| Shove | spell | 1 | Move an enemy creature one lane over, swapping places if needed. | Moves a rival creature to another lane. |  | 50% / 49% |
| Tidal Wave | spell | 3 | Return all enemy creatures with 3 health or less to hand. | Sends every small rival creature home. |  | 45% / 36% |
| Mirror Image | spell | 2 | Copy your creature into an empty lane. The copy has 1 health. | Copies your creature as a fragile double. |  | 52% / 46% |
| Doppelganger | spell | 4 | Copy an enemy creature into your empty lane at half health. | Steals a copy of a rival creature. |  | 46% / 28% |
| Steal Strength | spell | 2 | An enemy creature loses 2 attack this round. Yours facing it gains 2. | Moves attack from their creature to yours for the round. |  | 47% / 42% |
| Silence | spell | 1 | A creature loses its keywords and ability for the match. | Strips keywords and ability for good. |  | 51% / 45% |
| Weary | spell | 2 | An enemy creature misses its next two attacks. | Takes two blows away from one creature. |  | 53% / 47% |
| Disarm | spell | 0 | An enemy creature has 2 less attack this round. | Free: a rival creature hits for 2 less this round. |  | 52% / 50% |
| Provoke | spell | 1 | One of your creatures has Guard this round and gains 2 health. | Guard this round, and lasting health. |  | 50% / 48% |
| Take Wing | spell | 0 | One of your creatures has Flying this round. | Free: Flying this round. |  | 51% / 53% |
| Vampiric Kiss | spell | 0 | One of your creatures has Lifelink this round. | Free: Lifelink this round. |  | 50% / 49% |
| Stampede | spell | 2 | Your creatures gain Trample and +2 attack this round. | Your whole board tramples this round. |  | 49% / 49% |
| Hex | spell | 3 | An enemy creature loses its keywords and ability and has 1 attack. | Strips a creature and drops its attack to 1. |  | 48% / 40% |
| Shatter | spell | 1 | Destroy a creature's ward and gear. Deal 2 damage to it. | Breaks wards and gear, then hits. |  | 51% / 48% |
| Earthquake | spell | 3 | Deal 3 damage to every creature without Flying, including yours. | Big damage to every ground creature, both sides. |  | 51% / 37% |
| Rummage | utility | 0 | Discard the first card in your hand. Draw 2 cards. | Free: swaps your first card for two. |  | 54% / 54% |
| Kindred Call | utility | 1 | Draw a creature of the same element, or any card if there are none. | Searches for a creature of the same element. |  | 51% / 51% |
| Arcane Search | utility | 1 | Draw a spell or utility card, or any card if you have none left. | Searches for a spell or utility card. |  | 49% / 46% |
| Exhume | spell | 4 | Your best dead creature returns to an empty lane, at half health. | Brings your best fallen creature back into play. |  | 50% / 40% |
| Return to Earth | utility | 1 | Shuffle your dead creatures back into your deck. Draw a card. | Shuffles your fallen creatures back into the deck. |  | 50% / 54% |
| Gather the Fallen | utility | 2 | Draw a card for each of your creatures that has died, up to 3. | Draws for each creature of yours that has fallen. |  | 46% / 47% |
| Arcane Echo | utility | 1 | Draw a card, and 1 more for each spell you cast earlier this round. | Draws more the more spells you cast before it. |  | 51% / 51% |
| Momentum | utility | 1 | Gain 1 spirit, and 1 more for each spell you cast earlier this round. | Spirit that grows with spells cast before it. |  | 48% / 47% |
| Royal Decree | spell | 3 | Your creature gains 1 attack and 1 health for each level of its rarity. | A buff that only rare creatures get anything from. |  | 50% / 55% |
| Heirloom | utility | 1 | Draw a card, or 2 if you have an Epic or Mythic creature in play. | Draws more if you have an Epic or Mythic in play. |  | 49% / 50% |
| Prism Burst | spell | 2 | Deal 1 damage to a creature, +1 per element among your creatures. | Damage that grows with your elements in play. |  | 51% / 51% |
| Ossuary Bell | utility | 2 | Stays in play. When one of your creatures dies, gain 1 spirit. | Each of your falls gives you spirit. |  | 47% / 45% |
| Feather Cloak | gear | 1 | It has Flying. | Gear: Flying for the match. |  | 50% / 50% |
| War Harness | gear | 2 | It has Trample and +1 attack. | Gear: Trample and +1 attack for the match. |  | 45% / 46% |
| Blood Charm | gear | 1 | It has Lifelink. | Gear: Lifelink for the match. |  | 47% / 46% |
| Tower Shield | gear | 2 | It has Guard and +2 health. | Gear: Guard and health for the match. |  | 47% / 42% |
| Thunderstorm | field | 2 | At the end of each round, every creature takes 1 damage. | Field: every creature takes 1 each round. |  | 46% / 29% |
| Blood Moon | field | 2 | Every creature has Lifelink. | Field: every creature has Lifelink. |  | 49% / 59% |

## Creatures

Attack and health are each tier's, at Common (rarer cards are stronger). "Extras" are the points of the creature's keywords, ability and move; "Off" is how far that sits from the middle of its tier (flagged past 1.25).

| Creature | Tier | Atk/Hp | Move | Keywords | Ability | Extras | Off | Win % |
|---|---|---|---|---|---|---|---|---|
| Acorn Squirrel | 1 | 1/3 | Spit |  | When it dies: gain 2 spirit. | 1.60 | +0.60 | 53% / 48% |
| Bone Beetle | 1 | 1/3 | Sting |  | When an ally dies: +1 attack. | 1.10 | +0.10 | 48% / 44% |
| Bramble Hen | 1 | 2/3 | Bite | Guard |  | 0.50 | -0.50 | 48% / 44% |
| Burrow Fox | 1 | 2/3 | Bite |  | When played: draw a card. | 1.00 | +0.00 | 51% / 49% |
| Capling | 1 | 1/3 | Spit |  | When it dies: you heal 2. | 1.10 | +0.10 | 46% / 40% |
| Clay Basker | 1 | 2/3 | Bite | Enrage |  | 0.50 | -0.50 | 50% / 48% |
| Dew Slime | 1 | 2/3 | Bite |  | When played: you heal 2. | 0.70 | -0.30 | 48% / 45% |
| Gloom Bat | 1 | 1/3 | Charge | Lifelink |  | 1.25 | +0.25 | 47% / 44% |
| Lantern Capling | 1 | 1/3 | Spit |  | End of round: you heal 2. | 1.60 | +0.60 | 48% / 45% |
| Honey Beetle | 1 | 1/3 | Sting |  | When played: you heal 3. | 1.65 | +0.65 | 50% / 49% |
| Leaf Hare | 1 | 2/3 | Bite | Stealth |  | 0.25 | -0.75 | 48% / 44% |
| Meadow Hopper | 1 | 2/3 | Bite | Swift |  | 0.50 | -0.50 | 50% / 47% |
| Mire Slime | 1 | 2/3 | Bite | Regenerate |  | 0.75 | -0.25 | 50% / 46% |
| Mud Eel | 1 | 2/3 | Bite | Thorns |  | 0.50 | -0.50 | 50% / 47% |
| Burrow Pup | 1 | 2/3 | Bite | Guard |  | 0.50 | -0.50 | 48% / 44% |
| Prism Moth | 1 | 1/3 | Burst |  | When played: the allies next to it gain a ward. | 1.35 | +0.35 | 51% / 49% |
| Puff Moth | 1 | 1/3 | Burst | Flying |  | 1.35 | +0.35 | 51% / 48% |
| Reef Jelly | 1 | 1/3 | Sting | Thorns |  | 1.10 | +0.10 | 48% / 41% |
| Salt Gull | 1 | 2/3 | Bite | Flying |  | 0.75 | -0.25 | 53% / 53% |
| Sand Skink | 1 | 2/3 | Bite |  | When it dies: draw a card. | 0.80 | -0.20 | 51% / 49% |
| Shore Seal | 1 | 1/3 | Slam |  | Pack: +1 attack for each ally. | 1.40 | +0.40 | 45% / 41% |
| Snow Hare | 1 | 2/3 | Bite | Stealth |  | 0.25 | -0.75 | 48% / 43% |
| Snowcap Penguin | 1 | 2/3 | Bite | Swift |  | 0.50 | -0.50 | 49% / 46% |
| Spore Slime | 1 | 1/3 | Burst |  | When played: poison the creature facing it. | 1.20 | +0.20 | 47% / 42% |
| Steppe Runner | 1 | 1/3 | Charge | Swift |  | 1.00 | +0.00 | 49% / 44% |
| Tide Crab | 1 | 1/3 | Sting | Sturdy |  | 1.35 | +0.35 | 48% / 44% |
| Tidepool Snail | 1 | 2/3 | Bite | Sturdy | End of round: it heals 1. | 1.25 | +0.25 | 49% / 49% |
| Bark Stumpkin | 2 | 2/4 | Slam | Sturdy | End of round: it heals 1. | 2.05 | +0.70 | 54% / 55% |
| Pale Newt | 2 | 2/4 | Spit | Regenerate |  | 1.35 | +0.00 | 51% / 48% |
| Bog Toad | 2 | 2/4 | Spit |  | When played: return the creature facing it to hand if it costs 3 or less. | 1.50 | +0.15 | 52% / 54% |
| Candle Wisp | 2 | 2/4 | Spit |  | When it dies: it goes back to your hand, once. | 1.60 | +0.25 | 51% / 49% |
| Carrion Bird | 2 | 2/4 | Charge | Flying | When it dies: you heal 1. | 1.50 | +0.15 | 55% / 57% |
| Cave Bat | 2 | 2/4 | Charge | Lifelink |  | 1.25 | -0.10 | 49% / 47% |
| Cinder Imp | 2 | 2/4 | Spit |  | When played: deal 1 to the creature facing it. | 1.10 | -0.25 | 50% / 47% |
| Clover Stag | 2 | 2/4 | Charge |  | Rally: allies next to it have +2 attack. | 1.70 | +0.35 | 55% / 59% |
| Dune Scorpion | 2 | 2/4 | Sting | Stealth, Pierce |  | 1.35 | +0.00 | 49% / 41% |
| Dune Strider | 2 | 2/4 | Charge | Swift | Deals 1 more damage to your opponent. | 1.60 | +0.25 | 53% / 54% |
| Dust Devil | 2 | 2/4 | Burst | Enrage |  | 1.10 | -0.25 | 50% / 48% |
| Dust Jackal | 2 | 3/4 | Bite |  | Pack: +1 attack for each ally. | 0.60 | -0.75 | 51% / 54% |
| Russet Owl | 2 | 2/4 | Charge |  | Deals 1 more damage to your opponent. | 1.10 | -0.25 | 50% / 48% |
| Ember Salamander | 2 | 2/4 | Spit | Regenerate |  | 1.35 | +0.00 | 51% / 49% |
| Glimmer Wisp | 2 | 2/4 | Burst |  | Your first spell each round costs 1 less. | 1.20 | -0.15 | 49% / 45% |
| Deep Slime | 2 | 2/4 | Burst |  | When it dies: gain 2 spirit. | 1.60 | +0.25 | 49% / 47% |
| Grass Viper | 2 | 2/4 | Sting | Swift, Stealth |  | 1.35 | +0.00 | 49% / 47% |
| Harbor Pelican | 2 | 2/4 | Spit |  | When played: draw a card. | 1.60 | +0.25 | 51% / 50% |
| Harvest Boar | 2 | 2/4 | Charge |  | When played: gain 1 spirit. | 1.40 | +0.05 | 52% / 51% |
| Hollow Owl | 2 | 2/4 | Charge | Flying |  | 1.25 | -0.10 | 54% / 57% |
| Lantern Jelly | 2 | 2/4 | Burst |  | End of round: deal 1 to the creature facing it. | 1.40 | +0.05 | 48% / 44% |
| Cackle Hound | 2 | 3/4 | Bite |  | Pack: +1 attack for each ally. | 0.60 | -0.75 | 52% / 54% |
| Magma Slime | 2 | 2/4 | Burst |  | When it dies: deal 2 to the creature facing it. | 1.40 | +0.05 | 48% / 45% |
| Moss Wolf | 2 | 3/4 | Bite |  | When it kills a creature: +1 attack and +1 health. | 0.60 | -0.75 | 51% / 51% |
| Mycelid | 2 | 3/4 | Bite |  | When played: the creature facing it has 2 less attack. | 0.80 | -0.55 | 51% / 51% |
| Prickle Walker | 2 | 2/4 | Volley | Thorns |  | 1.30 | -0.05 | 47% / 41% |
| Reed Heron | 2 | 2/4 | Sting | Swift, Pierce |  | 1.60 | +0.25 | 51% / 51% |
| Rime Wisp | 2 | 2/4 | Burst | Chill |  | 1.10 | -0.25 | 52% / 50% |
| Veil Toad | 2 | 2/4 | Spit | Stealth |  | 0.85 | -0.50 | 46% / 40% |
| Shard Lizard | 2 | 3/4 | Bite |  | End of round: it gains +1 attack. | 0.80 | -0.55 | 52% / 53% |
| Soot Bat | 2 | 2/4 | Spit | Flying |  | 1.35 | +0.00 | 50% / 49% |
| Surf Otter | 2 | 3/4 | Bite |  | When it kills a creature: +1 attack and +1 health. | 0.60 | -0.75 | 53% / 55% |
| Tar Slime | 2 | 3/4 | Bite |  | Sap: steals 1 attack from what it hits. | 0.60 | -0.75 | 49% / 47% |
| Thistle Boar | 2 | 2/4 | Charge | Trample |  | 1.25 | -0.10 | 46% / 45% |
| Bramble Fox | 2 | 3/4 | Bite | Thorns |  | 0.50 | -0.85 | 53% / 55% |
| Thorn Spider | 2 | 2/4 | Spit |  | When played: stun the creature facing it. | 1.35 | +0.00 | 51% / 49% |
| Vault Scarab | 2 | 2/4 | Sting |  | When an ally dies: +1 attack. | 1.10 | -0.25 | 49% / 47% |
| Tusk Seal | 2 | 2/4 | Slam | Guard, Thorns |  | 1.80 | +0.45 | 47% / 43% |
| Ash Hound | 3 | 2/6 | Charge | Swift |  | 1.00 | -0.55 | 51% / 53% |
| Bloom Shambler | 3 | 2/6 | Volley |  | When played: your other creatures gain +2 health. | 1.80 | +0.25 | 50% / 50% |
| Dome Tortoise | 3 | 2/6 | Slam | Sturdy |  | 1.55 | +0.00 | 53% / 57% |
| Fern Raptor | 3 | 2/6 | Charge | Trample, Stealth |  | 1.50 | -0.05 | 51% / 52% |
| Frost Lynx | 3 | 3/6 | Bite | Trample |  | 0.75 | -0.80 | 50% / 53% |
| Furnace Beetle | 3 | 2/6 | Charge | Thorns, Sturdy |  | 1.75 | +0.20 | 56% / 61% |
| Gem Serpent | 3 | 2/6 | Burst |  | Sap: steals 1 attack from what it hits. | 1.20 | -0.35 | 51% / 54% |
| Geode Crab | 3 | 2/6 | Slam | Sturdy | When it dies: draw a card. | 2.35 | +0.80 | 49% / 50% |
| Gourd Golem | 3 | 2/6 | Slam | Guard | When it dies: your other creatures gain +2 attack. | 2.50 | +0.95 | 50% / 48% |
| Maple Stag | 3 | 2/6 | Charge | Trample | End of round: it heals 1. | 1.75 | +0.20 | 55% / 60% |
| Marsh Snapper | 3 | 3/6 | Bite | Sturdy |  | 0.75 | -0.80 | 51% / 55% |
| Mesa Ram | 3 | 2/6 | Charge | Trample | In the center lane: +1 attack. | 1.65 | +0.10 | 51% / 56% |
| Hoard Mimic | 3 | 3/6 | Bite | Stealth | When played: draw a card. | 1.25 | -0.30 | 48% / 50% |
| Ore Crawler | 3 | 2/6 | Sting | Pierce |  | 1.10 | -0.45 | 47% / 45% |
| Pasture Ram | 3 | 2/6 | Charge | Enrage |  | 1.00 | -0.55 | 51% / 55% |
| Quartz Ram | 3 | 2/6 | Charge | Trample |  | 1.25 | -0.30 | 49% / 51% |
| Rib Stalker | 3 | 3/6 | Bite | Lifelink | When it kills a creature: +1 attack and +1 health. | 1.35 | -0.20 | 51% / 56% |
| Hollow Armor | 3 | 2/6 | Slam | Guard, Regenerate |  | 2.05 | +0.50 | 50% / 50% |
| Shelf Tortoise | 3 | 2/6 | Slam | Guard | End of round: it heals 1. | 1.80 | +0.25 | 52% / 56% |
| Stalagmite Crab | 3 | 2/6 | Slam | Stealth, Sturdy |  | 1.80 | +0.25 | 51% / 53% |
| Gill Spider | 3 | 2/6 | Sting | Stealth | When it kills a creature: +1 attack and +1 health. | 1.45 | -0.10 | 50% / 51% |
| Storm Hawk | 3 | 2/6 | Charge | Flying |  | 1.25 | -0.30 | 56% / 62% |
| Sun Cobra | 3 | 2/6 | Spit |  | When played: deal 2 to the creature facing it. | 1.60 | +0.05 | 50% / 53% |
| Thunder Ram | 3 | 2/6 | Charge | Trample | Deals 1 more damage to your opponent. | 1.85 | +0.30 | 51% / 52% |
| Woolly Yak | 3 | 2/6 | Charge | Trample, Sturdy |  | 2.00 | +0.45 | 51% / 56% |
| Archive Serpent | 4 | 3/7 | Volley |  | +1 attack this round for each spell you cast. | 1.30 | -0.55 | 51% / 55% |
| Elder Bear | 4 | 3/7 | Slam | Guard, Enrage |  | 1.80 | -0.05 | 54% / 64% |
| Fen Croc | 4 | 3/7 | Charge | Trample | When it kills a creature: +1 attack and +1 health. | 1.85 | +0.00 | 50% / 57% |
| Ledge Gargoyle | 4 | 3/7 | Slam | Flying, Sturdy |  | 2.30 | +0.45 | 50% / 63% |
| Ice Golem | 4 | 3/7 | Volley | Chill | When it dies: deal 2 to the creature facing it. | 2.10 | +0.25 | 47% / 52% |
| Plains Bison | 4 | 3/7 | Charge | Trample | Pack: +1 attack for each ally. | 1.85 | +0.00 | 50% / 61% |
| Sandstone Golem | 4 | 3/7 | Slam | Guard, Sturdy |  | 2.05 | +0.20 | 47% / 49% |
| Field Warden | 4 | 3/7 | Volley | Guard | When an ally dies: +1 attack. | 1.80 | -0.05 | 48% / 49% |
| Star Stag | 4 | 3/7 | Charge | Stealth | Rally: allies next to it have +1 attack. | 1.35 | -0.50 | 50% / 60% |
| Tunnel Worm | 4 | 3/7 | Charge | Trample | When played: stun the creature facing it. | 2.00 | +0.15 | 50% / 53% |
| Winter Elk | 4 | 3/7 | Charge | Trample, Chill |  | 1.75 | -0.10 | 51% / 62% |
| Ossuary Walker | 5 | 4/9 | Slam | Guard | When an ally dies: +2 attack. | 2.30 | -0.25 | 50% / 57% |
| Crystal Golem | 5 | 4/9 | Volley | Sturdy | End of round: it gains a ward. | 2.55 | +0.00 | 51% / 67% |
| Elder Morel | 5 | 4/9 | Volley | Regenerate | When played: your other creatures gain +3 health. | 3.05 | +0.50 | 51% / 60% |
| Ember Drake | 5 | 4/9 | Volley | Flying | When played: deal 1 to every enemy creature. | 2.55 | +0.00 | 49% / 77% |
| Lava Golem | 5 | 4/9 | Slam | Thorns | When it dies: deal 3 to the creature facing it. | 2.50 | -0.05 | 51% / 63% |
| Sea Serpent | 5 | 4/9 | Volley |  | When played: return the creature facing it to hand if it costs 4 or less. | 2.00 | -0.55 | 51% / 63% |
| Standing Sentinel | 5 | 4/9 | Slam | Guard, Sturdy | End of round: deal 2 to the creature facing it. | 3.65 | +1.10 | 50% / 62% |
| The Harvest Warden | 6 | 5/11 | Slam | Guard | When it dies: your other creatures gain +2 attack. | 2.50 | -0.05 | 44% / 58% |
| The Ossuary Walker | 6 | 5/11 | Slam | Lifelink | When an ally dies: +2 attack. | 2.55 | +0.00 | 38% / 61% |
| The Broodmother | 6 | 5/11 | Sting | Lifelink | End of round: deal 2 to the creature facing it. | 2.95 | +0.40 | 44% / 54% |
| The Tide Mother | 6 | 5/11 | Volley | Lifelink | When played: return the creature facing it to hand if it costs 4 or less. | 2.75 | +0.20 | 44% / 72% |
| The Prism Sovereign | 6 | 5/11 | Volley | Pierce | Your first spell each round costs 2 less. | 2.50 | -0.05 | 48% / 76% |
| The Buried Colossus | 6 | 5/11 | Slam | Guard, Sturdy | In the center lane: +2 attack. | 2.85 | +0.30 | 43% / 68% |
| The Hollow King | 6 | 5/11 | Slam | Pierce | When played: destroy the creature facing it if it costs 4 or less. | 3.30 | +0.75 | 36% / 59% |
| The Elder Morel | 6 | 5/11 | Burst | Regenerate | End of round: you heal 3. | 2.85 | +0.30 | 44% / 82% |
| The Hollow Stag | 6 | 5/11 | Charge | Trample | Allies have +1 attack. | 2.15 | -0.40 | 50% / 71% |
| The Iron Warden | 6 | 5/11 | Slam | Guard, Thorns | End of round: it heals 2. | 2.80 | +0.25 | 50% / 67% |
| The Slime King | 6 | 5/11 | Slam | Regenerate | When it dies: it goes back to your hand, once. | 2.55 | +0.00 | 45% / 45% |
| The Pale Scholar | 6 | 5/11 | Burst | Flying | When played: draw a card. | 2.35 | -0.20 | 41% / 61% |
| The Storm Sentinel | 6 | 5/11 | Charge | Swift, Trample | Deals 2 more damage to your opponent. | 2.95 | +0.40 | 48% / 62% |
| Old Snapjaw | 6 | 6/11 | Bite | Trample, Stealth | When it kills a creature: +2 attack and +2 health. | 2.20 | -0.35 | 44% / 61% |
| The Glacier Heart | 6 | 5/11 | Slam | Sturdy, Chill | End of round: it gains +1 health. | 2.65 | +0.10 | 47% / 72% |
| The Cinder Tyrant | 6 | 6/11 | Bite | Trample, Enrage | When it dies: deal 2 to the creature facing it. | 2.05 | -0.50 | 52% / 69% |
| The Deep Wyrm | 6 | 5/11 | Volley | Flying | When played: deal 1 to every enemy creature. | 2.55 | +0.00 | 45% / 75% |

## Problems

None.
