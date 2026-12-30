"""The shop: pages, cards, paper, coins, the counter and the stations. Everything here is a thing of the trade: a book's cover, a page turned, a sheet of paper, a paper cutter,
a rubber stamp, a drawer, a box of nails, a mill. What says "done" is a stamp coming down, not a chime.
The game's own figure, in all that is good news: two knocks and an answer (knock knock, and a thumb piano). Bad news has the knocks and no answer."""
from kit import *
from reg import snd

# ------------------------------------------------------------------ what several are made of
def cover(k, semis=0.0, t60=0.12, top=1400):
    """A book's cover coming down on wood."""
    return soft(die(lp(pitch(rec(['Softcover Tap 1', 'Softcover Tap 2', 'Hardcover Tap 2', 'Hardcover Tap 1'][k % 4]), semis), top), t60, 0.006), 1.2)
def stamp(r, k, semis=0.0):
    """A rubber stamp on paper, on a wooden counter: a round thunk with the paper giving under it."""
    a = die(lp(pitch(rec('Good Thunk'), semis - 1.0), 2400), 0.13, 0.008); b = soft(die(lp(pitch(rec(['HDrumS_HitMuted_v2_rr1_Sum', 'HDrumS_HitMuted_v2_rr2_Sum'][k % 2]), semis - 3), 900), 0.10), 1.5); c = soft(die(lp(rec('Caress Paper', 0.02 * k), 3800), 0.09), 4)
    return lay(a, (b, 0.0, 0.8), (c, 0.004, 0.14))
def knock(r, k, semis=0.0, t60=0.09):
    """A knuckle on the counter."""
    return die(lp(pitch(rec(['Cajon_hit1_mp_rr1', 'Cajon_hit1_mp_rr2', 'Cajon_hit3_mp_rr1', 'Cajon_hit2_mp_rr1'][k % 4]), semis + r.uniform(-0.3, 0.3)), 2000), t60, 0.004)
def tines(midi, d=1.0, t60=0.7, gain=1.0, k=0):
    """One tongue of a thumb piano, with a second hand's worth of dust in it: its own small buzz is what makes it a thing and not a tone."""
    return soft(lay((note('thumb', midi, d, t60, k), 0.0, gain), (note('thumb_soft', midi, d, t60 * 0.8), 0.006, gain * 0.5)), 0.8)
def sheet(name, t, d, top=6500, a=0.006, b=0.05): return lp(hp(bit(name, t, d, a, b), 260), top)
def coin(r, semis=0.0, t60=0.10):
    """One coin on another: a finger cymbal and a knife tapped, both stopped at once by the hand."""
    s = semis + r.uniform(-0.8, 0.8); return lay(die(hp(pitch(rec('Big Knife - Tap 3'), s), 900), t60 * 0.8), (die(hp(pitch(rec('Fing_Cymb'), s + 5.0), 1400), t60), 0.0008, 0.55), (die(pitch(rec('Small Can - Dent 1'), s + 3), 0.03), 0.0, 0.35))

# ------------------------------------------------------------------ pages and buttons
@snd('ui_click', 4, -26.0)
def ui_click(r, k):
    """A finger on a stack of cards: a small round tap, with the edge of a card in it."""
    return cut(lay(cover(k, [7, 9, 5, 8][k], 0.055, 2200), (die(lp(pitch(rec('Big Cube - Click %d' % (1 + k % 2)), -2 - k), 4200), 0.03), 0.001, 0.30)), 0.09, 0.05)
@snd('ui_hover', 3, -35.0, -6.0)
def ui_hover(r, k):
    """A fingertip passing over paper."""
    return cut(soft(lp(hp(bit('Fine Felt Tip Lines', [0.10, 0.22, 0.34][k], 0.05, 0.012, 0.03), 500), 3600), 8), 0.05, 0.03)
@snd('ui_open', 3, -24.0)
def ui_open(r, k):
    """A book opened: the page goes over and the cover comes to rest."""
    p = sheet(['Page Turn 1', 'Page Turn 2', 'Page Turn 1'][k], [0.05, 0.18, 1.16][k], 0.26, 5200, 0.03, 0.12); return cut(room(lay((p, 0.0, 0.62), (cover(k, [0, 1.5, -1][k], 0.10), 0.13, 0.75)), wet=0.05), 0.34, 0.14)
@snd('ui_close', 3, -24.0)
def ui_close(r, k):
    """The book shut."""
    p = sheet('Page Turn Fast', [0.12, 0.54, 1.98][k], 0.12, 4600, 0.02, 0.06); return cut(room(lay((p, 0.0, 0.42), (cover(k, [-2, -0.5, -3][k], 0.12, 1100), 0.075, 1.0)), wet=0.05), 0.28, 0.12)
@snd('confirm', 3, -20.0)
def confirm(r, k):
    """Done: the stamp comes down."""
    return cut(room(lay(stamp(r, k, [0, 1.2, -1.0][k]), (tines([69, 69, 64][k], 0.5, 0.34), 0.012, 0.34)), wet=0.08), 0.42, 0.2)
@snd('error', 3, -20.0)
def error(r, k):
    """Not like that: a palm laid twice on a slack drum, the second time lower."""
    s = [0, 1.0, -1.0][k]; a = die(lp(pitch(rec('LogDrumLo_MedM_v1_rr1_Sum'), 2 + s), 800), 0.11); b = die(lp(pitch(rec('LogDrumLo_MedM_v1_rr1_Sum'), -2.5 + s), 700), 0.14)
    return cut(room(lay(soft(a, 2.5), (soft(b, 2.5), 0.105, 1.0)), wet=0.05), 0.30, 0.12)

# ------------------------------------------------------------------ gold and the counter
@snd('coin', 4, -19.0)
def coin_(r, k):
    """Coins put down on the counter one after the other."""
    n = [3, 2, 4, 3][k]; t = 0.0; L = []
    for i in range(n): L += [(coin(r, [0, 2, -2, 1][(i + k) % 4], 0.12), t, 1.0 - 0.13 * i), (cover(i + k, 6, 0.04), t + 0.001, 0.45)]; t += r.uniform(0.045, 0.085)
    return cut(room(tilt(lay(*L), 0, -5, 300, 6500), wet=0.07), 0.36, 0.14)
@snd('till', 2, -16.5)
def till(r, k):
    """The drawer under the counter pulled open, the coins in it sliding forward, and its lock."""
    d = lp(bit('Drawer Move', [0.93, 0.95][k], 0.34, 0.01, 0.08), 3000); lock = die(lp(rec('Close Drawer 2'), 2200), 0.16); nails = tilt(pitch(rec('Shake Nail Box 3'), [3, 5][k]), 0, -4)
    return cut(room(lay((die(lp(rec('Pipe Wrench 1', 0.06), 5000), 0.05), 0.0, 0.30), (d, 0.03, 0.62), (lock, 0.33, 1.0), (nails, 0.345, 0.42), (coin(r, 1), 0.47, 0.35), (coin(r, -1), 0.56, 0.22), (tines(76, 0.6, 0.5), 0.345, 0.30)), wet=0.09), 0.9, 0.35)
@snd('bell', 2, -21.0)
def bell(r, k):
    """The bell over the shop door: a small cast hand bell on a spring, struck once and rocking after."""
    L = []; t = 0.0
    for i, g in enumerate([1.0, 0.42, 0.55, 0.22, 0.26, 0.10]): L.append((die(lp(pitch(rec('HB_3'), 1.0 + [0, 0.4][k] + 0.03 * i), 5200), 0.95 - 0.08 * i), t, g)); t += [0.11, 0.085, 0.12, 0.10, 0.14, 0.1][i] * [1.0, 1.08][k]
    return cut(room(lay(*L, (die(lp(rec('Drawer Move', 1.14), 1500), 0.08), 0.0, 0.25)), wet=0.14, t60=0.3), 1.35, 0.6)
@snd('checkout', 2, -20.0)
def checkout(r, k):
    """Somebody at the counter with something to buy: two knuckles on the wood, and a thumb piano answers."""
    return cut(room(lay((knock(r, 0, 1), 0.0, 0.8), (knock(r, 1, 1.6), 0.135, 0.95), (tines([69, 71][k], 0.9, 0.62), 0.30, 0.72), (tines([64, 64][k], 0.9, 0.62), 0.305, 0.42)), wet=0.10, t60=0.25), 1.05, 0.45)
@snd('chest', 2, -15.5)
def chest(r, k):
    """A chest found: the hasp, the old hinge, the lid back against the wall."""
    hinge = lp(pitch(bit('Metal Hinge 1', [1.78, 2.48][k], 0.42, 0.03, 0.12), -7), 3600); lid = die(lp(pitch(rec('Close Drawer 1', 1.22), -2), 1600), 0.24)
    return cut(room(lay((die(lp(rec('Pipe Wrench 2', 0.07), 4600), 0.05), 0.0, 0.5), (cover(2, 2), 0.004, 0.4), (hinge, 0.09, 0.42), (lid, 0.60, 1.0), (die(lp(rec('HDrumL_HitMuted_v2_rr1_Sum'), 600), 0.25), 0.60, 0.7), (tilt(pitch(rec('Shake Nail Box 3'), 6), 0, -6), 0.63, 0.26), (tines(64, 0.8, 0.7), 0.74, 0.40), (tines(71, 0.8, 0.7), 0.745, 0.32)), wet=0.12, t60=0.3), 1.5, 0.6)

# ------------------------------------------------------------------ taking up and putting down
@snd('pickup', 4, -21.0)
def pickup(r, k):
    """Something dropped in the bag: cloth, and the thing coming to rest on the others."""
    s = [0, 2, -2, 4][k]; cloth = lp(pitch(bit(['Gentle Swish', 'Classic Swish 1', 'Classic Swish 3', 'Classic Swish 2'][k], 0.02, 0.16, 0.02, 0.08), -3), 2200)
    return cut(room(lay((cloth, 0.0, 0.34), (cover(k, 4 + s, 0.07, 1500), 0.055, 0.85), (note('thumb_soft', [64, 66, 61, 69][k], 0.2, 0.11), 0.058, 0.36)), wet=0.04), 0.24, 0.1)
@snd('place', 3, -18.5)
def place_(r, k):
    """Something heavy set down on a wooden floor: it lands, rocks once, and stands."""
    s = [0, -2, 1.5][k]; a = die(lp(pitch(rec('Big Thump', 0.0), 2 + s), 1100), 0.2); b = die(lp(pitch(rec('Good Thunk'), -5 + s), 1700), 0.12)
    return cut(room(lay(a, (b, 0.002, 0.7), (die(lp(pitch(rec('Good Thunk'), -2 + s), 1500), 0.07), [0.12, 0.10, 0.14][k], 0.28), (soft(die(lp(pitch(rec('LShaker_Hit_rr1_Mid'), -9), 1900), 0.12), 5), 0.02, 0.14)), wet=0.08), 0.42, 0.18)
@snd('grab', 4, -27.0)
def grab(r, k):
    """Fingers closing on a tool."""
    return cut(lay((cover(k, 6 + k, 0.05, 1700), 0.0, 0.8), (sheet('Fine Felt Writing 1', [0.14, 0.38, 0.86, 1.26][k], 0.06, 2600, 0.01, 0.04), 0.0, 0.3)), 0.10, 0.05)
@snd('fumble', 3, -21.0)
def fumble(r, k):
    """It slipped: it knocks on the bench, tips, and knocks again."""
    s = [0, 1.5, -1.5][k]; L = [(die(lp(pitch(rec(['Big Cube - Drop 1', 'Small Cube - Drop 1', 'Big Cube - Drop 2'][(k + i) % 3]), s - 4 + r.uniform(-1, 1)), 2600), 0.08), t, g) for i, (t, g) in enumerate([(0.0, 1.0), (0.13, 0.62), (0.215, 0.36), (0.27, 0.18)])]
    return cut(room(lay(*L, (cover(k, 0, 0.09), 0.0, 0.5)), wet=0.07), 0.42, 0.15)
@snd('clack', 4, -20.5)
def clack(r, k):
    """Two pieces of hard wood meeting: a lever set, a stop dropped."""
    s = [0, 1.4, -1.4, 0.7][k]; return cut(room(lay(die(lp(pitch(rec(['wood_click_f_rr1', 'wood_click_f_rr2', 'wood_click3_vl1', 'wood_click3_vl2'][k]), -7 + s), 2700), 0.07), (die(lp(pitch(rec('Cajon_hit1_mp_rr1'), 2 + s), 1500), 0.08), 0.0, 0.7), (die(lp(rec('Model D - Switch 1', 0.0), 3000), 0.04), 0.016, 0.16)), wet=0.08), 0.22, 0.1)
@snd('build', 3, -17.5)
def build(r, k):
    """Three blows of a hammer on a nail, each sinking it further, and the board under it."""
    L = []
    for i, t in enumerate([0.0, 0.17, 0.345]): L += [(die(lp(pitch(rec('Cajon_hit1_f_rr%d' % (1 + (i + k) % 2)), 1 - 1.3 * i + [0, 1, -1][k]), 1900), 0.12), t, [0.75, 0.85, 1.0][i]), (die(lp(hp(pitch(rec('Anvil_Hit2_v1_rr1_Mid'), -4 - 1.5 * i), 500), 4200), 0.055), t, 0.30), (die(lp(pitch(rec('HDrumL_HitMuted_v2_rr1_Sum'), -2 * i), 500), 0.13), t, 0.45)]
    return cut(room(lay(*L), wet=0.09), 0.66, 0.2)
@snd('equip', 3, -20.5)
def equip(r, k):
    """Gear put on: a strap drawn through and its buckle."""
    strap = lp(pitch(bit(['Big Knife - Sheath 1', 'Small Knife - Sheath 1', 'Big Knife - Sheath 2'][k], [0.72, 0.18, 0.74][k], 0.24, 0.03, 0.06), -9), 2400); buckle = die(lp(pitch(rec('metal_interaction2'), 2 + k), 4200), 0.09)
    return cut(room(lay((strap, 0.0, 0.5), (cover(k, 2, 0.09), 0.17, 0.75), (buckle, 0.185, 0.36), (die(lp(rec('Click Button 1', 0.0), 4000), 0.03), 0.20, 0.14)), wet=0.05), 0.36, 0.14)

# ------------------------------------------------------------------ cards and paper
@snd('card', 5, -22.5)
def card(r, k):
    """A card laid on the table: it slides off the thumb and lies flat."""
    t = [1.54, 1.98, 2.32, 3.14, 3.94][k]; return cut(lay((sheet('Riffle Turn Page 1', t - 0.012, 0.07, 6000, 0.01, 0.035), 0.0, 0.7), (cover(k, 6 + k % 3, 0.05, 1900), 0.034, 0.85)), 0.13, 0.05)
@snd('paper', 4, -24.0)
def paper(r, k):
    """A sheet taken up and laid down."""
    a = sheet(['Paper Flutter 3', 'Page Turn 3', 'Page Turn 2', 'Paper Flutter'][k], [0.0, 0.70, 1.52, 0.02][k], 0.32, 5000, 0.03, 0.14); return cut(room(lay((a, 0.0, 0.85), (cover(k, 4, 0.06, 1200), 0.20, 0.22)), wet=0.04), 0.36, 0.14)
@snd('snip', 4, -18.5)
def snip(r, k):
    """The blade through a stack of paper, down onto the bed."""
    x = lp(hp(rec('Cut Paper %d' % [2, 5, 6, 8][k], 0.0, 0.34), 180), 7000); return cut(room(lay((tilt(x, 0, -4), 0.0, 0.8), (cover(k, 0, 0.09), [0.20, 0.17, 0.16, 0.15][k], 0.7)), wet=0.06), 0.36, 0.12)
@snd('seal', 3, -17.5)
def seal(r, k):
    """The pack sealer: the foil gathered, the bar brought down, a breath as it lets go."""
    foil = lp(bit('Crinkly Plastic', [0.0, 4.58, 0.6][k], 0.16, 0.01, 0.06), 6500); bar = die(lp(pitch(rec('Close Drawer 2'), -1 + k), 1800), 0.14); puff = soft(lp(bit('Plop - Wheeze 1', 0.08, 0.2, 0.02, 0.14), 3200), 20)
    return cut(room(lay((foil, 0.0, 0.34), (bar, 0.13, 1.0), (die(lp(rec('Pipe Wrench 1', 0.23), 4200), 0.04), 0.132, 0.22), (puff, 0.23, 0.20)), wet=0.08), 0.46, 0.16)
@snd('press', 3, -17.5)
def press(r, k):
    """The press gives its impression: the lever comes round and iron and oak meet on the paper."""
    creak = lp(pitch(bit('Rummage 2', [1.60, 2.64, 5.08][k], 0.2, 0.02, 0.08), -3), 1800); plate = die(lp(pitch(rec('Hammer Strike'), -5 + k), 1200), 0.2); iron = die(lp(pitch(rec('BrakeDrum1_YarnM_v1_rr1_Mid'), -9), 1500), 0.14)
    return cut(room(lay((creak, 0.0, 0.34), (plate, 0.16, 1.0), (die(lp(rec('HDrumL_HitMuted_v3_rr1_Sum'), 420), 0.24), 0.16, 0.8), (iron, 0.162, 0.30), (sheet('Caress Paper', 0.0, 0.10, 3600), 0.17, 0.12)), wet=0.10), 0.56, 0.2)

# ------------------------------------------------------------------ the stations
@snd('ratchet', 5, -26.0)
def ratchet(r, k):
    """One tooth of a wheel going past its catch."""
    x = lp(bit('Ratchet Muted 3', [0.02, 0.26, 0.32, 0.46, 0.60][k] - 0.004, 0.06, 0.001, 0.03), 4200); return cut(lay((die(x, 0.05), 0.0, 0.6), (cover(k, 9, 0.035, 2000), 0.0, 0.7)), 0.08, 0.04)
@snd('grind', 4, -25.0)
def grind(r, k):
    """One push of the mill's stone over the seeds."""
    a = lp(pitch(bit('Big Metal Brush 1', [0.02, 0.5, 1.0, 1.6][k], 0.24, 0.04, 0.12), -14), 1900); b = lp(pitch(bit('Chair Roll 1', [0.1, 0.6, 1.2, 1.9][k], 0.36, 0.05, 0.14), 2), 900); c = place(*[(die(lp(pitch(rec('LShaker_Hit_rr%d_Mid' % (1 + i % 2)), r.uniform(-10, -5)), 2300), 0.05), 0.03 + 0.28 * r.random(), r.uniform(0.2, 0.8)) for i in range(7)])
    return cut(room(lay((a, 0.0, 0.7), (b, 0.0, 0.9), (c, 0.0, 0.28)), wet=0.06), 0.42, 0.16)
@snd('water', 4, -24.0)
def water(r, k):
    """The vat rocked: water going from one side to the other."""
    a = lp(pitch(bit('Bottle - Shake 1', [0.0, 0.34, 1.5, 2.22][k], 0.42, 0.03, 0.16), -4), 1800); b = lp(pitch(bit('Bottle - Shake 2', [0.46, 1.80, 2.16, 0.6][k], 0.36, 0.03, 0.14), -5), 2200); return cut(room(lay((hp(a, 130, 3), 0.0, 1.0), (hp(b, 130, 3), 0.05, 0.6)), wet=0.08), 0.5, 0.2)
@snd('plop', 4, -20.5)
def plop(r, k):
    """Something let go into the vat."""
    a = die(lp(pitch(rec(['Knock the Melon 3', 'Tap the Melon 1', 'Knock the Melon 2', 'Tap the Melon 2'][k]), 7 + k), 1500), 0.10); b = lp(pitch(bit('Bottle - Shake 1', [0.34, 0.44, 0.62, 1.54][k], 0.22, 0.01, 0.1), -1), 2400); c = die(lp(pitch(rec('Bottle Pop 2'), -8 - k), 1600), 0.07)
    return cut(room(lay((a, 0.0, 0.8), (c, 0.004, 0.55), (hp(b, 130, 3), 0.03, 0.42), (die(lp(pitch(rec('Bottle Pop 2'), -3 - k), 1800), 0.04), 0.15, 0.22)), wet=0.08), 0.36, 0.14)
@snd('pour', 3, -19.5)
def pour(r, k):
    """A measure poured out: the stream, and the jar's own note going up as it fills."""
    d = 0.85; x = bit('Sink and Faucet', [12.0, 20.0, 31.0][k], d, 0.05, 0.2); f = np.linspace(330, 760, len(x)) * [1.0, 1.08, 0.93][k]; jar = svf(x, f, 6.0); g = place(*[(die(lp(pitch(rec('Bottle Pop 2'), r.uniform(-9, 2)), 2000), 0.04), 0.05 + d * 0.8 * r.random(), r.uniform(0.2, 0.7)) for i in range(9)])
    return cut(room(lay((jar, 0.0, 1.0), (lp(x, 3000), 0.0, 0.42), (g, 0.0, 0.26)), wet=0.08), 0.95, 0.25)
@snd('bellows', 3, -20.0)
def bellows(r, k):
    """The bellows pushed: leather, and the fire answering."""
    d = 0.6; e = env(d, [(0, 0), (0.12, 0.7), (0.30, 1), (d, 0)], 1.3); air = lp(bit('Air Vent', [3.0, 11.0, 20.0][k], d, 0.01, 0.01), 1500) * e; roar = lp(pitch(bit('Woom %d' % [3, 4, 2][k], 0.02, 0.8, 0.03, 0.3), 1), 500); lea = lp(pitch(bit('Rummage 2', [1.62, 2.66, 5.1][k], 0.12, 0.02, 0.06), -5), 1500)
    return cut(room(lay((lea, 0.0, 0.3), (air, 0.03, 0.75), (roar, 0.10, 0.8)), wet=0.06), 0.8, 0.3)
@snd('anvil', 4, -17.0)
def anvil(r, k):
    """The hammer on hot iron on the anvil: a blow that is taken in, and a short plain ring under it."""
    s = [0, 0.7, -0.8, 0.3][k]; a = die(tilt(pitch(rec('Anvil_Hit2_v%d_rr1_Mid' % [1, 2, 1, 2][k]), -5 + s), 0, -7, 300, 3800), 0.34, 0.004); b = die(lp(pitch(rec('BrakeDrum1_YarnM_v%d_rr1_Mid' % [1, 2, 3, 1][k]), -3 + s), 2400), 0.22); w = die(lp(pitch(rec('Hammer Strike'), -2 + s), 1300), 0.12)
    return cut(room(lay((w, 0.0, 1.0), (a, 0.0, 0.42), (b, 0.0, 0.40), (die(lp(pitch(rec('Anvil_Hit2_v1_rr1_Mid'), -2 + s), 3200), 0.08), [0.13, 0.15, 0.12, 0.14][k], 0.10)), wet=0.12, t60=0.25), 0.62, 0.28)
@snd('blimp', 1, -16.5)
def blimp(r, k):
    """The blimp casts off: ropes let go, the propeller finds its pace, and the great bag of it goes up with a low horn."""
    d = 3.2; t = T(d); x = bit('Large Fan', 6.0, d, 0.01, 0.01); rate = np.interp(t, [0, 1.2, d], [5.0, 13.0, 19.0]); ph = 2 * np.pi * np.cumsum(rate) / SR; chop = 0.25 + 0.75 * (0.5 + 0.5 * np.cos(ph)) ** 2.2; e = env(d, [(0, 0.0), (0.4, 0.6), (1.4, 1.0), (2.4, 0.7), (d, 0)])
    fan = lp(x, 900) * chop * e; horn = lp(pitch(rec('Didgeridoo1_Sus2_Main', 0.2, 2.4), 3), 900); horn = soft(horn[:N(1.5)], 160) * env(len(horn[:N(1.5)]) / SR, [(0, 1), (0.9, 0.9), (1.5, 0)])[:len(horn[:N(1.5)])]
    rope = place(*[(die(lp(pitch(rec('Good Thunk'), -4 + i), 1500), 0.12), 0.05 + 0.24 * i, 0.9 - 0.2 * i) for i in range(3)], (lp(pitch(bit('Pull Tape 1', 0.14, 0.4, 0.04, 0.2), -12), 1500), 0.1, 0.3))
    return cut(room(lay((fan, 0.0, 1.0), (horn, 0.75, 0.5), (rope, 0.0, 0.8), (lp(pitch(bit('Twirl 4', 0.1, 1.2, 0.2, 0.5), -5), 1200), 1.5, 0.35)), wet=0.12, t60=0.5), d, 0.8)

# ------------------------------------------------------------------ how the work went
@snd('work_rough', 2, -17.5)
def work_rough(r, k):
    """Finished, but rough: two knocks, and nobody answers."""
    return cut(room(lay((knock(r, 2, -2 + k), 0.0, 0.8), (knock(r, 3, -4 + k, 0.12), 0.14, 1.0)), wet=0.07), 0.40, 0.18)
@snd('work_good', 2, -16.0)
def work_good(r, k):
    """Finished well: two knocks and an answer."""
    return cut(room(lay((knock(r, 0, 0), 0.0, 0.62), (knock(r, 1, 0.6), 0.115, 0.72), (tines(69, 0.9, 0.62), 0.23, 0.9), (tines(64, 0.9, 0.6), 0.234, 0.5)), wet=0.09, t60=0.25), 0.95, 0.4)
@snd('work_great', 2, -15.0)
def work_great(r, k):
    """Finished beautifully: two knocks and everybody answers, thumb pianos, a balafon and a hand on a frame drum."""
    A = [(tines(64, 1.3, 1.0), 0.0, 0.75), (tines(69, 1.3, 1.0), 0.012, 0.8), (tines(76, 1.3, 0.9), 0.030, 0.72), (note('balafon', 69, 0.6, 0.45), 0.004, 0.5), (note('harp', 57, 1.3, 1.2), 0.0, 0.5), (die(lp(rec('HDrumL_Hit_v2_rr%d_Sum' % (1 + k)), 500), 0.5), 0.0, 0.6), (die(lp(rec('LShaker_Hit_rr1_Mid'), 5200), 0.12), 0.0, 0.16)]
    return cut(room(lay((knock(r, 0, 0), 0.0, 0.42), (knock(r, 1, 0.6), 0.115, 0.5), (place(*A), 0.23, 1.0), (tines(74, 1.0, 0.8), 0.47, 0.36), (tines(76, 1.0, 0.9), 0.58, 0.36)), wet=0.10, t60=0.3), 1.6, 0.7)
@snd('beat_good', 3, -17.5)
def beat_good(r, k):
    """A step done well enough: a soft beater on a wooden key, stopped by the hand."""
    return cut(room(lay((note('balafon', [64, 64, 64][k] + r.uniform(-0.1, 0.1), 0.3, 0.13), 0.0, 1.0), (cover(k, 5, 0.05), 0.0, 0.4)), wet=0.06), 0.26, 0.12)
@snd('beat_perfect', 3, -16.5)
def beat_perfect(r, k):
    """A step done perfectly: the same key left to ring, and a tongue of the thumb piano with it."""
    return cut(room(lay((note('balafon', 69, 0.6, 0.30), 0.0, 0.8), (tines(76, 0.7, 0.5, 1.0, k % 2), 0.004, 0.62), (cover(k, 5, 0.05), 0.0, 0.32)), wet=0.09, t60=0.25), 0.62, 0.3)
