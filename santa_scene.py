"""Paint Santa's flight and gift delivery over the Christmas scene."""

import math
from PIL import Image, ImageChops, ImageDraw

SCALE = 3
SIZE = (210, 165)


def santa_sprite(phase):
    """Draw a small, shaded Santa facing left, with a moving mitten."""
    im = Image.new("RGBA", (SIZE[0] * SCALE, SIZE[1] * SCALE))
    d = ImageDraw.Draw(im)

    def box(coords):
        return tuple(round(v * SCALE) for v in coords)

    def ellipse(coords, fill):
        d.ellipse(box(coords), fill=fill)

    def poly(points, fill):
        d.polygon([box(p) for p in points], fill=fill)

    def line(points, fill, width=1):
        d.line([box(p) for p in points], fill=fill, width=round(width * SCALE),
               joint="curve")

    def ball(coords, dark, light):
        x0, y0, x1, y1 = coords
        ellipse(coords, dark)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        for step in range(12, 0, -1):
            f = step / 13
            x, y = cx - rx * .25, cy - ry * .30
            col = tuple(round(a + (b - a) * (1 - f) ** .55)
                        for a, b in zip(dark, light))
            ellipse((x-rx*f, y-ry*f, x+rx*f, y+ry*f), col)

    # A fluttering cape and boots trail behind him.
    flutter = 4 * math.sin(phase * math.tau * 5)
    poly([(104, 57), (145, 58), (187, 80 + flutter), (201, 103 + flutter),
          (169, 99), (145, 109), (114, 88)], (105, 21, 42))
    poly([(120, 61), (153, 69), (190, 91 + flutter), (163, 89),
          (139, 100)], (169, 32, 47))
    line([(147, 65), (176, 82 + flutter), (194, 97 + flutter)], (230, 77, 64), 2)
    line([(113, 101), (139, 120), (156, 121)], (112, 20, 34), 15)
    line([(108, 102), (126, 132), (143, 137)], (161, 28, 40), 15)
    poly([(151, 112), (162, 113), (174, 119), (177, 125), (151, 127)],
         (29, 28, 34))
    poly([(138, 129), (149, 128), (162, 136), (163, 142), (139, 143)],
         (35, 29, 33))
    line([(151, 124), (174, 123)], (125, 91, 65), 2)
    line([(139, 140), (160, 140)], (135, 98, 67), 2)

    # The sack sits behind the coat.
    ball((133, 36, 191, 96), (104, 62, 34), (208, 151, 73))
    poly([(144, 45), (143, 32), (151, 37), (157, 30), (164, 39),
          (171, 35), (168, 47)], (174, 111, 54))
    line([(144, 44), (168, 47)], (247, 192, 95), 3)
    line([(153, 46), (145, 56), (142, 62)], (238, 182, 86), 2)
    line([(177, 55), (183, 66), (181, 79)], (233, 177, 91), 2)
    # Coat, fur hem and belt.
    ball((74, 53, 143, 116), (117, 18, 37), (230, 48, 47))
    ellipse((77, 101, 139, 116), (188, 204, 209))
    ellipse((77, 99, 139, 111), (244, 239, 217))
    poly([(78, 88), (139, 88), (141, 98), (79, 99)], (46, 32, 36))
    box_coords = (91, 87, 107, 100)
    d.rounded_rectangle(box(box_coords), radius=2*SCALE, fill=(245, 190, 78))
    d.rectangle(box((95, 90, 103, 97)), fill=(55, 37, 32))
    line([(118, 60), (131, 85), (136, 102)], (224, 168, 77), 3)

    # The arm reaches back into the sack, then swings forward to offer a gift.
    hand = hand_position(phase)
    hx, hy = hand
    elbow = (int((96 + hx) / 2 + 3), int((65 + hy) / 2 + 9))
    line([(99, 64), elbow, (hx, hy)], (118, 21, 36), 16)
    line([(99, 62), elbow, (hx, hy)], (206, 39, 42), 12)
    ellipse((hx-8, hy-7, hx+6, hy+7), (232, 224, 203))
    ball((hx-13, hy-8, hx+1, hy+6), (111, 23, 37), (223, 51, 48))

    # Face, beard, moustache, hat and pom-pom.
    ball((52, 27, 99, 67), (169, 91, 67), (255, 198, 148))
    ellipse((57, 38, 61, 43), (45, 37, 40))
    ellipse((71, 39, 75, 44), (45, 37, 40))
    ellipse((51, 44, 62, 52), (238, 140, 116))
    for coords in [(54, 48, 79, 69), (62, 50, 88, 78), (72, 48, 96, 70),
                   (59, 61, 83, 83), (69, 67, 86, 88)]:
        ball(coords, (166, 193, 202), (255, 249, 226))
    ellipse((50, 47, 68, 55), (255, 247, 222))
    ellipse((65, 48, 81, 56), (255, 247, 222))
    poly([(49, 31), (58, 14), (74, 5), (91, 10), (110, 25), (125, 31),
          (112, 35), (92, 25), (81, 34)], (158, 22, 37))
    poly([(54, 29), (62, 16), (75, 9), (90, 13), (108, 27), (91, 21),
          (77, 24)], (221, 43, 42))
    line([(63, 20), (73, 12), (82, 12)], (255, 105, 74), 2)
    ellipse((48, 26, 98, 37), (182, 202, 205))
    ellipse((48, 25, 97, 34), (255, 247, 222))
    ball((116, 26, 130, 40), (173, 196, 202), (255, 247, 222))
    return im.resize(SIZE, Image.Resampling.LANCZOS), hand


def hand_position(phase):
    if phase < .30:
        return (55, 68)
    if phase < .48:
        u = (phase - .30) / .18
        return (round(55 + 94*u), round(68 - 19*u))
    if phase < .52:
        return (149, 49)
    if phase < .66:
        u = (phase - .52) / .14
        return (round(149 - 99*u), round(49 + 26*u))
    return (50, 75)


def flight_position(phase, mobile=False):
    return (600 + (250 if mobile else 360) * math.sin(math.pi * phase),
            500 - 115 * math.sin(math.pi * phase)
            + 22 * math.sin(math.tau * phase))


def small_present():
    im = Image.new("RGBA", (30, 31))
    d = ImageDraw.Draw(im)
    d.polygon([(4, 12), (23, 12), (27, 9), (8, 9)], fill=(246, 92, 65))
    d.polygon([(23, 12), (27, 9), (27, 24), (23, 28)], fill=(137, 25, 45))
    d.rectangle((4, 12, 23, 28), fill=(194, 36, 53))
    d.rectangle((12, 11, 15, 28), fill=(255, 201, 91))
    d.arc((7, 3, 15, 12), 170, 355, fill=(255, 204, 95), width=2)
    d.arc((14, 3, 22, 12), 180, 360, fill=(255, 204, 95), width=2)
    return im


def add_santa(frame, tree_mask, phase, mobile=False):
    """Composite the flight behind the tree and release a present on the return."""
    sprite, hand = santa_sprite(phase)
    cx, cy = flight_position(phase, mobile)
    if phase < .5:
        sprite = sprite.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        hand = (SIZE[0] - hand[0], hand[1])
    turn = 1 - .35 * math.exp(-((phase - .5) / .045) ** 2)
    width = round(SIZE[0] * turn)
    sprite = sprite.resize((width, SIZE[1]), Image.Resampling.LANCZOS)
    left, top = round(cx - width / 2), round(cy - SIZE[1] / 2)
    overlay = Image.new("RGBA", frame.size)
    trail = ImageDraw.Draw(overlay)
    for n in range(1, 18):
        past = phase - n * .006
        if past <= 0:
            continue
        tx, ty = flight_position(past, mobile)
        tx += (n % 4 - 1.5) * 4
        ty += (n % 5 - 2) * 5
        r = max(1, 4 - n / 5)
        trail.polygon([(tx-r, ty), (tx, ty-r), (tx+r, ty), (tx, ty+r)],
                      fill=(255, 209, 107, max(50, 230 - n*9)))
    overlay.alpha_composite(sprite, (left, top))
    # The tree hides Santa and his trail as he emerges and returns.
    overlay.putalpha(ImageChops.multiply(overlay.getchannel("A"),
                                         ImageChops.invert(tree_mask)))
    result = frame.convert("RGBA")
    result.alpha_composite(overlay)
    if .52 <= phase < .96:
        present = small_present()
        if phase < .66:
            hx = left + hand[0] * width / SIZE[0]
            hy = top + hand[1] - 8
        else:
            release_x, release_y = flight_position(.66, mobile)
            u = min(1, (phase - .66) / .20)
            hx = (release_x - SIZE[0] / 2 + 50) * (1-u) + 790*u
            hy = (release_y - SIZE[1] / 2 + 67) * (1-u) + 688*u - 30*math.sin(math.pi*u)
        if phase > .91:
            shrink = max(.1, (.96 - phase) / .05)
            present = present.resize((max(1, round(30*shrink)),
                                      max(1, round(31*shrink))),
                                     Image.Resampling.LANCZOS)
        result.alpha_composite(present, (round(hx - 15), round(hy - 15)))
    return result.convert("RGB")
