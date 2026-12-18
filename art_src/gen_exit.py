"""The way out of a cave or a ruin: a ladder up a shaft, and the daylight that falls down it. Writes assets/world/exit_ladder.png and exit_shaft.png."""
from PIL import Image
OUT = (0x26, 0x1c, 0x24, 255); W1 = (0x8a, 0x5a, 0x34, 255); W2 = (0xb8, 0x82, 0x4a, 255); W3 = (0x5e, 0x3c, 0x26, 255)
S1 = (0xb4, 0xae, 0xa0, 255); S2 = (0x86, 0x80, 0x78, 255); S3 = (0x5a, 0x54, 0x56, 255); ROPE = (0xe8, 0xd0, 0x8a, 255)
def ladder():
    w, h = 26, 52; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); px = im.load()
    def box(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < w and 0 <= y < h: px[x, y] = c
    # a ring of pale stone on the floor where the ladder stands, so the spot reads from a distance
    for y in range(40, 52):
        for x in range(0, 26):
            dx = (x - 12.5) / 12.5; dy = (y - 45.5) / 6.0; d = dx * dx + dy * dy
            if d <= 1.0: px[x, y] = OUT if d > 0.80 else (S2 if d > 0.50 else S1)
    box(7, 43, 18, 47, S3); box(8, 44, 17, 46, (0x2e, 0x26, 0x30, 255))       # the foot of the shaft: a dark square the ladder stands in
    # rails
    for x0 in (6, 17):
        box(x0 - 1, 2, x0 + 2, 46, OUT); box(x0, 2, x0 + 1, 45, W1); box(x0, 2, x0, 45, W2)
    for y0 in range(6, 44, 6):                                                # rungs
        box(7, y0 - 1, 18, y0 + 2, OUT); box(7, y0, 18, y0 + 1, W1); box(8, y0, 17, y0, W2); box(7, y0 + 1, 18, y0 + 1, W3)
    for x0 in (6, 17):                                                        # rope lashings at the top
        box(x0 - 1, 3, x0 + 2, 4, ROPE)
    for y in range(0, 12):                                                    # the top goes up out of sight
        a = y / 12.0
        for x in range(w):
            r, g, b, al = px[x, y]
            if al: px[x, y] = (r, g, b, int(al * a))
    im.save('assets/world/exit_ladder.png')
def shaft():
    w, h = 40, 96; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); px = im.load()
    for y in range(h):
        half = 7 + 9 * y / h
        for x in range(w):
            d = abs(x - 19.5) / half
            if d < 1.0:
                a = (1.0 - d) ** 1.5 * (0.25 + 0.75 * y / h) * 150
                a = int(a / 24) * 24                                          # a few flat steps, not a smooth gradient
                px[x, y] = (255, 236, 170, a)
    im.save('assets/world/exit_shaft.png')
ladder(); shaft()
