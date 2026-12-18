"""What stands outside the shop to bring people in, and the notice boards around the square that fliers are posted on.

REFERENCE: a small high-street shop front in a storybook town. A SANDWICH BOARD is an A-frame of two chalk boards hinged at the top,
knee to waist high, a card drawn on it. STREET BANNERS are tall narrow cloth banners hung from a brass arm on a pole, swallow-tailed
at the bottom, in the shop's red and gold. An AWNING is a sloped canvas of broad red and cream stripes with a scalloped edge.
STRING LIGHTS are a sagging wire with small warm bulbs every few pixels. The LED SIGN is a dark box with rows of lit dots spelling
CARDS in amber, a glow round it, flickering between two frames. A NOTICE BOARD is a cork board in a wooden frame on two posts with
a little roof, old papers pinned to it at angles; a posted flier is a cream sheet with a red card on it and a pin.
Drawn by hand, pixel by pixel, lit from the upper left, with a dark line round each thing."""
import os
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/world'); INK = (36, 26, 38, 255)
def C(h): h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
def canvas(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
def rect(im, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), C(col) if isinstance(col, str) else col)
def px(im, x, y, col):
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), C(col) if isinstance(col, str) else col)
def outline(im):
    src = im.copy(); p = src.load()
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y][3] == 0 and any(0 <= x + dx < im.width and 0 <= y + dy < im.height and p[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): im.putpixel((x, y), INK)
    return im

def board():
    im = canvas(16, 22)
    for y in range(3, 19):                                             # the two legs of the A, splaying toward the ground
        k = (y - 3) // 6; rect(im, 3 - k, y, 12 + k, y, '#6a4a30')
    rect(im, 4, 4, 11, 15, '#2f3a34'); rect(im, 4, 4, 11, 4, '#46564c')    # the chalk board
    rect(im, 3, 2, 12, 3, '#8a6240'); rect(im, 3, 2, 12, 2, '#a87c52')     # the hinge bar
    rect(im, 6, 6, 9, 11, '#f4ecd9'); rect(im, 7, 7, 8, 9, '#c0392b'); px(im, 6, 6, '#fdf9ee')      # a card, chalked
    for x in (5, 7, 9): px(im, x, 13, '#d8d0c0')                       # a line of writing
    rect(im, 1, 19, 3, 20, '#5a3c26'); rect(im, 12, 19, 14, 20, '#5a3c26')  # feet
    return outline(im)

def banner():
    im = canvas(14, 40)
    rect(im, 2, 2, 3, 38, '#8a6a2a'); rect(im, 2, 2, 2, 38, '#c9973a'); rect(im, 1, 37, 4, 38, '#5a4420')     # the pole
    rect(im, 2, 3, 11, 4, '#c9973a'); px(im, 11, 3, '#f2cc6a'); px(im, 1, 1, '#f2cc6a'); px(im, 2, 1, '#c9973a')   # the arm and the finial
    for y in range(5, 27):
        for x in range(5, 12):
            if y > 23 and abs(x - 8) < (y - 23): continue             # the swallow tail
            im.putpixel((x, y), C('#b8322a') if x > 5 else C('#d8463a'))
    rect(im, 5, 5, 11, 6, '#e8b230'); rect(im, 5, 20, 11, 20, '#e8b230')
    rect(im, 7, 9, 9, 13, '#f4ecd9'); px(im, 8, 11, '#b8322a'); rect(im, 7, 16, 9, 16, '#f2cc6a')              # a card on the cloth
    return outline(im)

def awning():
    im = canvas(52, 14)
    for y in range(1, 10):
        for x in range(1 + (9 - y) // 3, 51 - (9 - y) // 3):
            stripe = ((x + 2) // 5) % 2 == 0; base = '#c8463a' if stripe else '#f1e6c8'; lit = '#de5a4c' if stripe else '#fdf6e0'
            im.putpixel((x, y), C(lit if y < 3 else base))
    for x in range(1, 51):                                             # the scalloped edge
        if ((x + 2) // 5) % 2 == 0: px(im, x, 10, '#a8362c'); px(im, x, 11, '#a8362c') if (x + 2) % 5 not in (0, 4) else None
        else: px(im, x, 10, '#d8ccac'); px(im, x, 11, '#d8ccac') if (x + 2) % 5 not in (0, 4) else None
    return outline(im)

def lights():
    im = canvas(72, 24)
    for f in range(2):
        oy = f * 12
        for x in range(72):
            sag = round(3 * (1 - ((x % 24) / 12.0 - 1) ** 2)); px(im, x, oy + 2 + sag, '#3a3038')
            if x % 6 == 3:
                on = ((x // 6) + f) % 2 == 0; col = '#ffe08a' if on else '#c98a3a'
                px(im, x, oy + 3 + sag, col); px(im, x, oy + 4 + sag, col); px(im, x - 1, oy + 4 + sag, col) if on else None; px(im, x + 1, oy + 4 + sag, col) if on else None
                if on: px(im, x, oy + 5 + sag, '#fff6d0')
    return im

FONT = {'C': ['###', '#..', '#..', '#..', '###'], 'A': ['.#.', '#.#', '###', '#.#', '#.#'], 'R': ['##.', '#.#', '##.', '#.#', '#.#'], 'D': ['##.', '#.#', '#.#', '#.#', '##.'], 'S': ['.##', '#..', '.#.', '..#', '##.']}
def led():
    im = canvas(30, 26)
    for f in range(2):
        oy = f * 13
        rect(im, 1, oy + 1, 28, oy + 11, '#1a1420'); rect(im, 2, oy + 2, 27, oy + 10, '#0e0a14'); rect(im, 1, oy + 1, 28, oy + 1, '#3a3048')
        lit = '#ffb030' if f == 0 else '#ffd870'; dim = '#3a2a18'
        for i, ch in enumerate('CARDS'):
            for r, row in enumerate(FONT[ch]):
                for c, bit in enumerate(row): px(im, 4 + i * 5 + c - (1 if i else 0) + (1 if i else 0), oy + 4 + r, lit if bit == '#' else dim)
        px(im, 3, oy + 3, '#7af0ff' if f == 0 else '#ff7ab0'); px(im, 26, oy + 9, '#ff7ab0' if f == 0 else '#7af0ff')
    out = canvas(30, 26); out.alpha_composite(im)
    top = outline(out.crop((0, 0, 30, 13))); bot = outline(out.crop((0, 13, 30, 26))); out.paste(top, (0, 0)); out.paste(bot, (0, 13)); return out

def notice(flier):
    im = canvas(26, 30)
    rect(im, 4, 8, 5, 28, '#6a4a30'); rect(im, 20, 8, 21, 28, '#6a4a30'); rect(im, 4, 8, 4, 28, '#8a6240'); rect(im, 20, 8, 20, 28, '#8a6240')      # the posts
    rect(im, 2, 6, 23, 21, '#7a5636'); rect(im, 3, 7, 22, 20, '#c8a070'); rect(im, 3, 7, 22, 7, '#dcb888')                                          # the frame and the cork
    for y in range(2, 6): rect(im, 1 + (5 - y), y, 24 - (5 - y), y, '#8a4a3a' if y > 2 else '#a85c48')                                              # a little roof
    rect(im, 5, 9, 8, 13, '#e8e0cc'); px(im, 6, 9, '#c0392b'); rect(im, 6, 11, 7, 11, '#8a8090')                                                    # old papers
    rect(im, 17, 14, 20, 18, '#d8d8c8'); px(im, 18, 14, '#3f6fb0'); rect(im, 18, 16, 19, 16, '#8a8090')
    if flier:                                                                                                                                       # your flier, front and centre
        rect(im, 10, 9, 15, 17, '#fdf6e0'); rect(im, 10, 17, 15, 17, '#e0d4b4'); rect(im, 11, 11, 14, 14, '#c0392b'); px(im, 12, 12, '#f2cc6a'); rect(im, 11, 16, 14, 16, '#8a8090'); px(im, 12, 9, '#e8b230'); px(im, 13, 9, '#e8b230')
    else: rect(im, 11, 10, 13, 12, '#b8905e')                                                                                                       # a paler patch where something used to hang
    return outline(im)

if __name__ == '__main__':
    made = {'storefront_board': board(), 'storefront_banner': banner(), 'storefront_awning': awning(), 'storefront_lights': lights(), 'storefront_led': led(), 'notice_board': notice(False), 'notice_board_flier': notice(True)}
    for k, im in made.items(): im.save(f'{OUT}/{k}.png')
    pv = Image.new('RGBA', (220, 44), (120, 120, 112, 255)); x = 2
    for im in made.values(): pv.alpha_composite(im, (x, 2)); x += im.width + 4
    pv.resize((pv.width * 5, pv.height * 5), Image.NEAREST).convert('RGB').save('/tmp/storefront.png'); print(len(made), 'storefront pictures written')
