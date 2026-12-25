"""Paint and animate a Christmas night using Python and Pillow.

Run: python paint_night.py
All artwork is drawn here; no downloaded assets are required.
"""

from pathlib import Path
import math
import random
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 1200, 900
FRAMES = 48
RNG = random.Random(2512)
TAU = math.tau
GIFTS = [(392, 704, 52, 43, (154, 29, 51), (246, 190, 78)),
         (445, 713, 59, 58, (17, 102, 99), (248, 195, 92)),
         (510, 718, 47, 34, (188, 89, 34), (255, 218, 128)),
         (632, 712, 64, 55, (164, 27, 48), (250, 191, 69)),
         (704, 720, 48, 38, (26, 91, 123), (242, 192, 89)),
         (765, 704, 49, 46, (126, 47, 76), (244, 188, 93))]


def color_mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def font(size, bold=False, serif=False):
    names = (
        ["georgiab.ttf", "Georgia Bold.ttf", "DejaVuSerif-Bold.ttf"]
        if serif and bold else
        ["georgia.ttf", "Georgia.ttf", "DejaVuSerif.ttf"]
        if serif else
        ["segoeuib.ttf", "DejaVuSans-Bold.ttf"] if bold else
        ["segoeui.ttf", "DejaVuSans.ttf"]
    )
    for name in names:
        for folder in (Path("C:/Windows/Fonts"),
                       Path("/usr/share/fonts/truetype/dejavu"),
                       Path("/Library/Fonts"), Path(".")):
            try:
                return ImageFont.truetype(str(folder / name), size)
            except OSError:
                pass
    return ImageFont.load_default(size=size)


def glow_sprite(radius, rgb, strength=150):
    """A soft, transparent radial light, reused throughout the scene."""
    size = radius * 2 + 1
    sprite = Image.new("RGBA", (size, size))
    px = sprite.load()
    for y in range(size):
        for x in range(size):
            d = math.hypot(x - radius, y - radius) / radius
            if d < 1:
                alpha = int(strength * (1 - d) ** 1.65)
                px[x, y] = (*rgb, alpha)
    return sprite


def stamp(im, sprite, x, y):
    im.alpha_composite(sprite, (round(x - sprite.width / 2),
                                round(y - sprite.height / 2)))


def star(draw, x, y, r, fill, points=5, inner=0.43):
    vertices = []
    for n in range(points * 2):
        angle = -math.pi / 2 + n * math.pi / points
        radius = r if n % 2 == 0 else r * inner
        vertices.append((x + radius * math.cos(angle),
                         y + radius * math.sin(angle)))
    draw.polygon(vertices, fill=fill)


def centered_text(draw, y, text, face, fill):
    draw.text((W / 2, y), text, font=face, fill=fill, anchor="mt")


def tracked_text(draw, y, text, face, fill, spacing):
    widths = [draw.textlength(c, font=face) for c in text]
    x = (W - sum(widths) - spacing * (len(text) - 1)) / 2
    for c, width in zip(text, widths):
        draw.text((x, y), c, font=face, fill=fill, anchor="lt")
        x += width + spacing


def pine(draw, x, base, height, shade, snow=True):
    """A distant fir with irregular, snow-tipped tiers."""
    width = height * RNG.uniform(.27, .39)
    draw.line((x, base - height * .7, x, base + 2),
              fill=(40, 43, 48), width=max(1, int(height / 35)))
    for j in range(8, 0, -1):
        t = j / 8
        yy = base - height + height * t
        spread = width * t
        top = yy - height * .22
        draw.polygon([(x, top), (x - spread, yy + height * .07),
                      (x - spread * .46, yy + height * .035),
                      (x, yy + height * .08),
                      (x + spread, yy + height * .055)],
                     fill=shade)
        if snow:
            icy = color_mix(shade, (155, 193, 215), .50)
            draw.line([(x - spread * .78, yy + height * .035),
                       (x - spread * .18, yy - height * .015),
                       (x + spread * .65, yy + height * .025)],
                      fill=icy, width=max(1, int(height / 45)))


def mountain(im, ridge, bottom, body, snow):
    """Shade a jagged alpine ridge with several scales of ridged noise."""
    rnd = random.Random(700 + bottom)
    top = min(y for x, y in ridge) - 8
    height = bottom - top
    # Stretched noise fields produce long gullies on the mountain faces.
    fields = []
    for nx, ny in [(20, 5), (49, 12), (110, 27), (250, 63), (520, 130)]:
        noise = Image.frombytes("L", (nx, ny),
                               bytes(rnd.randrange(256) for _ in range(nx * ny)))
        fields.append(noise.resize((W + 160, height), Image.Resampling.BICUBIC).load())
    skyline = []
    segment = 0
    fine = [rnd.uniform(-1, 1) for _ in range(W // 5 + 2)]
    for x in range(W):
        while segment < len(ridge) - 2 and x > ridge[segment + 1][0]:
            segment += 1
        ax, ay = ridge[segment]
        bx, by = ridge[segment + 1]
        u = (x - ax) / (bx - ax)
        f = x / 5
        k = int(f)
        jag = fine[k] * (1 - f + k) + fine[k + 1] * (f - k)
        skyline.append(round(ay + (by - ay) * u + 3.5 * jag))
    relief = []
    for y in range(height):
        row = []
        shift = int(y * .52)
        for x in range(W):
            values = [field[x + shift, y] for field in fields]
            row.append(sum((128 - abs(v - 128)) * w for v, w in
                           zip(values, (1.0, .52, .28, .15, .08))))
        relief.append(row)
    pix = im.load()
    for y in range(1, height - 1):
        for x in range(1, W - 1):
            yy = y + top
            if yy < skyline[x]:
                continue
            slope = (relief[y][x - 1] - relief[y][x + 1]) * 3.2
            slope += (relief[y - 1][x] - relief[y + 1][x]) * 1.8
            depth = yy - skyline[x]
            snowline = 24 + (relief[y][x] - 75) * .75
            snow_amount = max(0, min(1, (snowline - depth) / 13))
            snow_amount *= max(.30, min(1, .78 + slope / 70))
            shade = max(-20, min(22, slope))
            rock = color_mix(body, snow, .13 + .13 * (relief[y][x] / 128))
            col = color_mix(rock, snow, snow_amount)
            pix[x, yy] = (*[max(0, min(255, round(c + shade))) for c in col], 255)


def house(im, x, y, scale):
    """A timber cottage with snow on the roof and lit windows."""
    d = ImageDraw.Draw(im)
    s = scale
    def p(a, b):
        return (x + a * s, y + b * s)
    d.polygon([p(-30, 0), p(30, 0), p(30, -34), p(-30, -34)],
              fill=(82, 54, 52))
    for yy in (-4, -9, -29):
        d.line([p(-30, yy), p(30, yy)], fill=(65, 44, 43), width=1)
    d.polygon([p(30, 0), p(43, -8), p(43, -39), p(30, -34)],
              fill=(53, 43, 47))
    d.polygon([p(-37, -32), p(0, -64), p(35, -32)], fill=(51, 37, 44))
    d.polygon([p(0, -64), p(14, -69), p(49, -39), p(35, -32)],
              fill=(75, 91, 108))
    d.line([p(-38, -34), p(0, -65), p(14, -70), p(49, -40)],
           fill=(192, 215, 226), width=max(2, round(5 * s)))
    d.rectangle([p(18, -64), p(24, -51)], fill=(75, 58, 57))
    light = glow_sprite(30, (255, 167, 55), 150)
    smoke = glow_sprite(13, (164, 189, 211), 55)
    stamp(im, smoke, *p(21, -72))
    stamp(im, smoke, *p(27, -80))
    for xx in (-18, 13):
        stamp(im, light, *p(xx, -19))
        d = ImageDraw.Draw(im)
        d.rectangle([p(xx - 5, -25), p(xx + 5, -13)], fill=(255, 199, 91))
        d.line([p(xx, -25), p(xx, -13)], fill=(114, 65, 38), width=1)
        d.line([p(xx - 5, -19), p(xx + 5, -19)], fill=(114, 65, 38), width=1)
    d.rectangle([p(-4, -16), p(4, 0)], fill=(42, 32, 36))


def gift(im, x, y, w, h, front, ribbon):
    """Draw a three-sided present, ribbon and tied bow."""
    d = ImageDraw.Draw(im)
    depth = w * .19
    rise = depth * .55
    d.polygon([(x, y), (x + w, y), (x + w, y - h), (x, y - h)],
              fill=front)
    for row in range(round(h)):
        shade = color_mix(front, (255, 223, 170), .12 * (1 - row / h))
        d.line((x, y - h + row, x + w, y - h + row), fill=shade)
    # A tiny repeating foil pattern on the wrapping paper.
    for yy in range(round(y - h + 7), round(y - 3), 9):
        for xx in range(round(x + 5), round(x + w - 3), 9):
            d.point((xx, yy), fill=color_mix(front, ribbon, .55))
    d.polygon([(x + w, y), (x + w + depth, y - rise),
               (x + w + depth, y - h - rise), (x + w, y - h)],
              fill=color_mix(front, (9, 16, 32), .36))
    d.polygon([(x, y - h), (x + depth, y - h - rise),
               (x + w + depth, y - h - rise), (x + w, y - h)],
              fill=color_mix(front, (255, 228, 175), .25))
    mid = x + w * .46
    band = max(4, w * .15)
    d.rectangle((mid - band / 2, y - h, mid + band / 2, y), fill=ribbon)
    d.polygon([(mid - band / 2, y - h), (mid + band / 2, y - h),
               (mid + band / 2 + depth, y - h - rise),
               (mid - band / 2 + depth, y - h - rise)], fill=ribbon)
    by = y - h - rise * .5
    d.arc((mid - w * .30, by - w * .24, mid + 2, by + 3),
          170, 360, fill=ribbon, width=max(2, round(w * .055)))
    d.arc((mid - 2, by - w * .23, mid + w * .30, by + 3),
          180, 355, fill=ribbon, width=max(2, round(w * .055)))
    d.line((mid, by, mid - w * .22, by + h * .22),
           fill=ribbon, width=max(2, round(w * .045)))
    d.ellipse((mid - 3, by - 3, mid + 4, by + 3), fill=ribbon)


def paint_background():
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    stops = [(0, (5, 10, 31)), (190, (12, 25, 56)),
             (385, (22, 53, 83)), (550, (46, 81, 110)),
             (H, (16, 36, 65))]
    for (ya, ca), (yb, cb) in zip(stops, stops[1:]):
        for y in range(ya, yb):
            d.line((0, y, W, y), fill=color_mix(ca, cb, (y - ya) / (yb - ya)))
    # A faint band of aurora and a field of distant stars.
    haze = Image.new("RGBA", (W, H))
    hd = ImageDraw.Draw(haze)
    for i in range(5):
        pts = [(x, 295 + i * 12 + 24 * math.sin(x / 180 + i * .25))
               for x in range(0, W + 10, 10)]
        hd.line(pts, fill=(49, 175, 154, 18), width=22)
    im = Image.alpha_composite(im, haze.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im)
    for _ in range(2400):
        x, y = RNG.randrange(W), RNG.randrange(0, 435)
        if 240 < x < 960 and y < 179:
            continue
        c = RNG.choice([(65, 91, 128), (86, 116, 153),
                        (115, 145, 177), (161, 183, 205)])
        r = RNG.choices([1, 2], [95, 5])[0]
        d.ellipse((x, y, x + r, y + r), fill=c)
    for _ in range(32):
        x, y = RNG.randrange(20, W - 20), RNG.randrange(18, 395)
        if 240 < x < 960 and y < 179:
            continue
        star(d, x, y, RNG.uniform(2, 4.5), (191, 214, 232), 4, .20)
    # Crescent cut from a luminous disk.
    stamp(im, glow_sprite(125, (116, 191, 255), 125), 905, 260)
    moon = Image.new("RGBA", (130, 130))
    md = ImageDraw.Draw(moon)
    md.ellipse((12, 12, 116, 116), fill=(255, 239, 185, 255))
    md.ellipse((43, 0, 133, 95), fill=(0, 0, 0, 0))
    im.alpha_composite(moon, (841, 196))
    d = ImageDraw.Draw(im)
    ridge = [(0, 409), (42, 389), (87, 398), (158, 342), (182, 359),
             (228, 391), (262, 374), (335, 418), (404, 365), (447, 395),
             (488, 412), (540, 390), (609, 425), (678, 396), (717, 405),
             (800, 345), (832, 373), (884, 404), (924, 378), (990, 419),
             (1078, 355), (1100, 367), (1140, 395), (1200, 377)]
    mountain(im, ridge, 570, (34, 60, 91), (135, 165, 190))
    ridge2 = [(0, 459), (56, 429), (113, 444), (191, 410), (250, 454),
              (321, 433), (403, 466), (488, 439), (574, 472), (655, 444),
              (728, 459), (815, 416), (867, 442), (938, 424), (1010, 463),
              (1090, 420), (1155, 446), (1200, 426)]
    mountain(im, ridge2, 515, (25, 52, 79), (100, 140, 171))
    for x in range(-10, W + 15, 9):
        pine(d, x + RNG.randint(-4, 4), RNG.randint(508, 536),
             RNG.randint(24, 69), RNG.choice([(21, 46, 66), (26, 53, 72),
                                               (31, 61, 79)]))
    d.polygon([(0, 540), (135, 528), (258, 548), (400, 531),
               (600, 552), (813, 535), (1000, 520), (1200, 540),
               (1200, 710), (0, 710)], fill=(90, 126, 153))
    for x, y, s in [(68, 560, .85), (143, 546, 1.08), (225, 567, .76),
                    (295, 570, .63), (905, 570, .63),
                    (951, 556, .88), (1030, 540, 1.1), (1124, 563, .86)]:
        house(im, x, y, s)
    d = ImageDraw.Draw(im)
    for x in list(range(-8, 300, 18)) + list(range(920, 1215, 18)):
        pine(d, x, RNG.randint(576, 600), RNG.randint(22, 57),
             RNG.choice([(20, 47, 63), (26, 55, 69)]))
    # Paint the snow as a continuous field, with blue shadows and warm
    # reflected light near the tree. Fine grain gives the drifts texture.
    pix = im.load()
    for x in range(W):
        edge = 580 + 10 * math.sin(x / 143 + .8)
        wave = 18 * math.sin(x / 160) + 8 * math.sin(x / 73)
        for y in range(int(edge), H):
            t = (y - edge) / (H - edge)
            drift = 7 * math.sin((y + wave) / 25) + 3 * math.sin((y + wave) / 9)
            warm = 27 * math.exp(-((x - 600) / 230) ** 2 - ((y - 695) / 58) ** 2)
            grain = RNG.uniform(-3.5, 3.5)
            rgb = (89 - 65*t + drift + grain + warm,
                   127 - 77*t + drift + grain + warm * .65,
                   158 - 75*t + drift + grain + warm * .12)
            pix[x, y] = (*[max(0, min(255, round(v))) for v in rgb], 255)
    d = ImageDraw.Draw(im)
    for _ in range(1700):
        x, y = RNG.randrange(W), RNG.randrange(600, H)
        r = 1 if RNG.random() < .9 else 2
        c = RNG.choice([(124, 157, 180), (145, 173, 192), (103, 140, 167)])
        d.line((x, y, x + r, y), fill=c)
    for x, base, h in [(-5, 624, 169), (22, 615, 110),
                       (1172, 617, 120), (1202, 633, 188)]:
        pine(d, x, base, h, (13, 36, 52))
    return im


def paint_tree(im):
    d = ImageDraw.Draw(im)
    shadow = glow_sprite(160, (20, 39, 52), 115).resize((480, 48))
    stamp(im, shadow, 600, 699)
    d.rectangle((582, 617, 618, 694), fill=(85, 51, 36))
    d.rectangle((590, 622, 602, 690), fill=(121, 75, 43))
    # The dark interior supports hundreds of individually painted needle sprays.
    d.polygon([(600, 238), (425, 660), (775, 660)], fill=(10, 40, 32))
    greens = [(12, 53, 39), (15, 68, 47), (20, 79, 53), (25, 91, 60),
              (34, 103, 67), (47, 115, 75), (66, 127, 84), (85, 138, 96)]

    def bough(ox, oy, tx, ty, t):
        angle = math.atan2(ty - oy, tx - ox)
        length = math.hypot(tx - ox, ty - oy)
        d.line((ox, oy, tx, ty), fill=(19, 49, 32), width=4)
        count = max(5, int(length / 9))
        for k in range(count):
            u = (k + RNG.random() * .7) / count
            bx = ox + (tx - ox) * u
            by = oy + (ty - oy) * u + 7 * math.sin(math.pi * u)
            for side in (-1, 1):
                a = angle + side * RNG.uniform(.42, .98)
                size = RNG.uniform(9, 18) * (.75 + t * .35) * (1 - .28 * u)
                ex, ey = bx + size * math.cos(a), by + size * math.sin(a)
                d.line((bx, by + 2, ex, ey + 2), fill=(8, 38, 28), width=5)
                d.line((bx, by, ex, ey), fill=greens[2], width=2)
                spray_shade = RNG.choices(range(len(greens)), [2, 4, 6, 8, 7, 4, 2, 1])[0]
                for n in range(7):
                    v = (n + .5) / 7
                    nx, ny = bx + (ex - bx) * v, by + (ey - by) * v
                    for sign in (-1, 1):
                        na = a + sign * RNG.uniform(.48, 1.12)
                        nl = RNG.uniform(3.5, 8.5) * (1 - .28 * v)
                        shade = greens[max(0, min(7, spray_shade + RNG.choice([-1, 0, 0, 1])))]
                        d.line((nx, ny, nx + nl * math.cos(na),
                                ny + nl * math.sin(na)), fill=shade, width=1)

    for level in range(23, 0, -1):
        t = level / 23
        yy = 247 + t * 409
        spread = 252 * t ** .94
        for side in (-1, 1):
            for branch in range(3):
                reach = spread * (1 - branch * .20) * RNG.uniform(.95, 1.03)
                ty = yy - branch * 8 + RNG.uniform(-4, 4)
                bough(600, yy - 26 - branch * 5, 600 + side * reach, ty, t)
        # Short sprays across the front conceal the trunk and break up the tiers.
        for _ in range(3):
            xx = 600 + RNG.uniform(-.42, .42) * spread
            bough(600, yy - 23, xx, yy + RNG.uniform(-5, 4), t)
    # Fixed ornaments with metallic highlights.
    for i in range(52):
        t = math.sqrt(RNG.uniform(.035, .94))
        yy = 247 + 411 * t
        xx = 600 + RNG.uniform(-.83, .83) * 250 * t
        r = RNG.uniform(4.5, 9) * (.7 + .5 * t)
        base = RNG.choice([(185, 26, 48), (222, 45, 54), (208, 145, 48)])
        d.line((xx, yy - r - 4, xx, yy - r + 1), fill=(210, 163, 76), width=1)
        d.ellipse((xx-r, yy-r, xx+r, yy+r), fill=base)
        for ring in range(7, 0, -1):
            rr = r * ring / 9
            cx, cy = xx - r * .25, yy - r * .30
            shade = color_mix(base, (255, 218, 147), (8 - ring) / 17)
            d.ellipse((cx-rr, cy-rr, cx+rr, cy+rr), fill=shade)
        d.arc((xx-r+1, yy-r+1, xx+r-1, yy+r-1), 15, 145,
              fill=color_mix(base, (255, 229, 167), .45), width=2)
        d.ellipse((xx-r*.52, yy-r*.65, xx-r*.12, yy-r*.25),
                  fill=(255, 217, 157))
    return im


def paint_scene(with_tree_mask=False):
    background = paint_background()
    im = paint_tree(background.copy())
    tree_mask = None
    if with_tree_mask:
        difference = ImageChops.difference(background.convert("RGB"), im.convert("RGB"))
        tree_mask = difference.convert("L").point(lambda v: 255 if v > 10 else 0)
        tree_mask = tree_mask.filter(ImageFilter.MaxFilter(3))
    stamp(im, glow_sprite(100, (255, 179, 65), 160), 600, 232)
    d = ImageDraw.Draw(im)
    star(d, 600, 232, 27, (208, 125, 37))
    star(d, 600, 230, 24, (255, 213, 100))
    star(d, 597, 227, 14, (255, 244, 183))
    return (im, tree_mask) if with_tree_mask else im


def letter_landscape(im):
    """Letter the landscape edition of the card."""
    d = ImageDraw.Draw(im)
    tracked_text(d, 23, "T H E  W I N T E R  C O L L E C T I O N",
                 font(12), (223, 185, 113), 1)
    centered_text(d, 43, "MERRY CHRISTMAS", font(62, True, True), (255, 229, 169))
    centered_text(d, 124, "May Your Christmas Be Filled With Happiness, Love & Magic!",
                  font(23, False, True), (231, 222, 205))
    d.line((465, 166, 575, 166), fill=(148, 115, 65), width=1)
    d.line((625, 166, 735, 166), fill=(148, 115, 65), width=1)
    star(d, 600, 166, 7, (238, 196, 119), 4, .35)
    centered_text(d, 831, "A  C H R I S T M A S  N I G H T",
                  font(15), (218, 213, 189))
    star(d, 436, 839, 5, (218, 190, 130), 4, .25)
    star(d, 764, 839, 5, (218, 190, 130), 4, .25)
    return im


def letter_portrait(frame):
    """Reframe and reletter the scene for a narrow screen."""
    im = frame.crop((220, 0, 980, 900)).resize((760, 1000), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(im)
    def line(y, words, face, fill):
        d.text((380, y), words, font=face, fill=fill, anchor="mt")
    line(21, "THE WINTER COLLECTION", font(13), (223, 185, 113))
    line(44, "MERRY CHRISTMAS", font(54, True, True), (255, 229, 169))
    line(112, "May Your Christmas Be Filled With", font(25, False, True), (231, 222, 205))
    line(145, "Happiness, Love & Magic!", font(25, False, True), (231, 222, 205))
    d.line((270, 193, 360, 193), fill=(148, 115, 65))
    d.line((400, 193, 490, 193), fill=(148, 115, 65))
    star(d, 380, 193, 7, (238, 196, 119), 4, .35)
    line(925, "A CHRISTMAS NIGHT", font(15), (218, 213, 189))
    return im


def animate(base, frame_count=FRAMES):
    warm = glow_sprite(12, (255, 172, 46), 200)
    bright = glow_sprite(21, (255, 198, 87), 220)
    gift_glow = glow_sprite(48, (255, 184, 73), 95)
    soft_snow = glow_sprite(14, (207, 228, 246), 95)
    glow_levels = []
    for level in range(5):
        sprite = warm.copy()
        sprite.putalpha(sprite.getchannel("A").point(
            lambda a, level=level: int(a * (.18 + .20 * level))))
        glow_levels.append(sprite)
    lights = []
    for row in range(6):
        t = .14 + row * .145
        spread = 248 * t
        for j in range(12 + row * 5):
            u = j / (11 + row * 5)
            xx = 600 + spread * (2 * u - 1) * (-1 if row % 2 else 1)
            y = 250 + 407 * t + 11 * math.sin(math.pi * u) + 9 * u
            lights.append((xx, y, RNG.random() * TAU))
    for _ in range(95):
        t = math.sqrt(RNG.uniform(.03, .95))
        lights.append((600 + RNG.uniform(-.90, .90) * 245 * t,
                       250 + 407 * t, RNG.random() * TAU))
    snow = [(RNG.uniform(0, W), RNG.uniform(0, H + 60),
             RNG.choice([1, 1, 2, 2, 3]), RNG.random() * TAU,
             RNG.choice([1, 1, 2])) for _ in range(420)]
    sparks = [(RNG.uniform(-1, 1), RNG.uniform(.08, 1), RNG.random() * TAU)
              for _ in range(75)]
    near_snow = [(RNG.uniform(0, W), RNG.uniform(0, H + 60), RNG.random() * TAU)
                 for _ in range(22)]
    frames = []
    for frame in range(frame_count):
        phase = frame / FRAMES
        im = base.copy()
        # Each present floats gently on its own loop, with a warm halo.
        for i, (x, y, w, h, front, ribbon) in enumerate(GIFTS):
            lift = round(3 * math.sin(phase * TAU + i * .85))
            stamp(im, gift_glow, x + w / 2, y - h / 2 + lift)
            gift(im, x, y + lift, w, h, front, ribbon)
        d = ImageDraw.Draw(im)
        for xx, yy, p in lights:
            power = (math.sin(phase * TAU * 2 + p) + 1) / 2
            stamp(im, bright if power > .93 else glow_levels[min(4, int(power * 5))],
                  xx, yy)
            d = ImageDraw.Draw(im)
            r = 1.4 + power * 1.4
            d.ellipse((xx-r, yy-r, xx+r, yy+r),
                      fill=(255, round(191 + 53 * power), round(83 + 91 * power)))
        for u, t, p in sparks:
            xx = 600 + u * (250 * t + 24) + 5 * math.sin(phase * TAU + p)
            yy = 242 + 420 * t + 5 * math.cos(phase * TAU + p)
            power = (math.sin(phase * TAU * 3 + p) + 1) / 2
            if power > .78:
                star(d, xx, yy, 3.5 * power, (255, 223, 137), 4, .25)
        d = ImageDraw.Draw(im)
        # Each flake wraps seamlessly after an integral number of descents.
        for x, y, r, p, speed in snow:
            yy = (y + phase * (H + 60) * speed) % (H + 60) - 30
            xx = (x + 18 * math.sin(phase * TAU + p)
                  + 8 * math.sin(phase * TAU * 2 + p)) % W
            if 0 <= yy < H and not (yy < 180 and 200 < xx < 1000):
                c = (177, 204, 222) if r == 1 else (218, 233, 242)
                d.ellipse((xx-r, yy-r, xx+r, yy+r), fill=c)
                if r == 3:
                    d.line((xx-2, yy-3, xx+1, yy+3), fill=(235, 245, 250))
        for x, y, p in near_snow:
            yy = (y + phase * (H + 60)) % (H + 60) - 30
            xx = (x + 28 * math.sin(phase * TAU + p)) % W
            if 190 < yy < H:
                stamp(im, soft_snow, xx, yy)
        frames.append(im.convert("RGB"))
    return frames


def main():
    from make_music import write_music
    from santa_scene import add_santa

    print("Painting the winter landscape...", flush=True)
    scene, tree_mask = paint_scene(with_tree_mask=True)
    print("Animating snow and lights...", flush=True)
    raw_frames = animate(scene)
    santa_frames = 96
    print("Animating Santa's flight and gift delivery...", flush=True)
    frames = [letter_landscape(add_santa(raw_frames[i % FRAMES], tree_mask, i / santa_frames))
              for i in range(santa_frames)]
    frames[62].save(HERE / "christmas-night-still.png", optimize=True)
    frames[62].crop((300, 190, 1050, 740)).resize(
        (420, 308), Image.Resampling.LANCZOS).save(HERE / "winter-postcard.png", optimize=True)
    print("Encoding the looping WebP...", flush=True)
    frames[0].save(HERE / "christmas-night.webp", save_all=True,
                   append_images=frames[1:], duration=120, loop=0,
                   quality=90, method=4)
    del frames
    print("Encoding the mobile edition...", flush=True)
    portrait = [letter_portrait(add_santa(raw_frames[i % FRAMES], tree_mask,
                                         i / santa_frames, mobile=True))
                for i in range(santa_frames)]
    portrait[0].save(HERE / "christmas-night-portrait.webp", save_all=True,
                     append_images=portrait[1:], duration=120, loop=0,
                     quality=88, method=4)
    print("Synthesizing Christmas bells...", flush=True)
    write_music(HERE / "christmas-bells.wav")
    print("Done. Run python christmas_server.py to open the card.", flush=True)


if __name__ == "__main__":
    main()
