"""The closing poster (Fabio, 2026-12-04): after L14, Gómez sitting under the ceiba at the Quinta de los Molinos, the garden prints itself
as an ICAIC poster in greens, plate by plate, and the poster is the three riders of La Mejorana, Martí, Gómez and Maceo, from their own
sheets (tools/sprites/rider.py, gomez_rider.py) on the horses the Street rides (tools/ballpen/animals.py). Maceo on the golden horse:
"Maceo llega, en un caballo dorado" (Martí's diary, 5 May 1895).

The picture is laid out whole in colour at twice the design size, then split into inks: each plate is one ink, printed in order, the
greens from the palest to the darkest each over all that is darker, so the picture builds up as a print does; red and the black key last.
Writes Content/Images/BP1390POSTER0..6.png (the game's PosterPicture pulls them in that order) and registers them.
    py tools/title/poster.py [--preview out.png]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
IMAGES = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Images')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'media'))
import pictures
FONT = os.path.join(ROOT, 'PMGuanabo2x4', 'Content', 'Fonts', 'IMFellEnglish-Italic.ttf')
sys.path.insert(0, os.path.join(HERE, '..', 'ballpen'))
import build

W, H = 2732, 1536
PAPEL = (239, 231, 214)
#--- The inks, in the order they are pulled: four greens light to dark, turquesa, then red and the key.
INKS = [('pale', (206, 222, 160)), ('lime', (162, 192, 82)), ('mid', (88, 140, 72)), ('deep', (32, 78, 50)), ('turquesa', (22, 112, 106)),
        ('rojo', (179, 47, 38)), ('key', (20, 17, 14))]
GREENS = ['pale', 'lime', 'mid', 'deep']
PREFIX = 'BP1390POSTER'
GROUND = 1270


def load(name):
    return Image.open(pictures.place(name + '.png')).convert('RGBA')


def rotated(im, origin, angle_rad, scale):
    """The picture turned about its origin by angle and scaled; returns it and where its origin lands in it."""
    im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    ox, oy = origin[0] * scale, origin[1] * scale
    pad = int(max(im.size) * 1.5)
    big = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(im, (pad, pad))
    deg = -np.degrees(angle_rad)
    big = big.rotate(deg, resample=Image.BICUBIC, center=(pad + ox, pad + oy))
    return big, (pad + ox, pad + oy)


def put(canvas, im, origin, at, angle=0.0, scale=1.0, tint=None):
    pic, (px, py) = rotated(im, origin, angle, scale)
    if tint is not None:
        a = np.asarray(pic).astype(np.float32)
        a[..., :3] *= tint
        pic = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    canvas.alpha_composite(pic, (int(round(at[0] - px)), int(round(at[1] - py))))


def turn(v, a):
    c, s = np.cos(a), np.sin(a)
    return np.array([v[0] * c - v[1] * s, v[0] * s + v[1] * c])


def rigfile(prefix):
    import json
    return json.load(open(pictures.rig(prefix + '.rig.json'), encoding='utf-8'))


def horse_and_rider(canvas, horse, rider, root, k, stride, neck=-0.12, head=0.05):
    """A horse of the Street's rig at a walk, its hooves' line at root, and his rider on its saddle, as HorseRig and Horseback draw them."""
    r = rigfile(horse)['Parts']
    P = lambda part, pt: np.array(r[part][pt], float)
    root = np.array(root, float)
    body_o = P('Body', 'Origin')

    def on_body(pt):
        return (P('Body', pt) - body_o) * k

    shoulder = on_body('NeckAt')
    poll = shoulder + turn((P('Neck', 'HeadAt') - P('Neck', 'Origin')) * k, neck)
    far = np.array([0.7, 0.7, 0.7])
    pics = {n: load(horse + n) for n in ('BODY', 'NECK', 'HEAD', 'EAR', 'TAIL', 'FORELEG', 'HINDLEG', 'FORELOW', 'HINDLOW')}

    def leg(up, low, part, lowpart, at, angle, fold, tint=None):
        put(canvas, pics[up], P(part, 'Origin'), root + at, angle, k, tint)
        knee = at + turn((P(part, 'KneeAt') - P(part, 'Origin')) * k, angle)
        put(canvas, pics[low], P(lowpart, 'Origin'), root + knee, angle + fold, k, tint)

    rr = rigfile(rider)
    rider_pic, rider_far = load(rider), load(rr['Far'])
    rk = 1.2 / rr['Density'] * k
    saddle = root + np.array([-22.0, -124.0]) * k
    put(canvas, pics['EAR'], P('Ear', 'Origin'), root + poll + turn((P('Head', 'FarEarAt') - P('Head', 'Origin')) * k, neck + head), neck + head, k, far)
    leg('HINDLEG', 'HINDLOW', 'Hindleg', 'HindLow', on_body('FarHindAt'), stride * 0.3, 0.0, far)
    leg('FORELEG', 'FORELOW', 'Foreleg', 'ForeLow', on_body('FarForeAt'), -stride * 0.3, 0.6 * stride, far)
    put(canvas, rider_far, rr['Hip'], saddle, 0.0, rk, far)
    put(canvas, pics['TAIL'], P('Tail', 'Origin'), root + on_body('TailAt'), 0.15, k)
    put(canvas, pics['NECK'], P('Neck', 'Origin'), root + shoulder, neck, k)
    put(canvas, pics['BODY'], body_o, root, 0.0, k)
    leg('HINDLEG', 'HINDLOW', 'Hindleg', 'HindLow', on_body('HindAt'), -stride * 0.25, 0.4 * stride)
    leg('FORELEG', 'FORELOW', 'Foreleg', 'ForeLow', on_body('ForeAt'), stride * 0.35, 0.0)
    put(canvas, pics['HEAD'], P('Head', 'Origin'), root + poll, neck + head, k)
    put(canvas, pics['EAR'], P('Ear', 'Origin'), root + poll + turn((P('Head', 'EarAt') - P('Head', 'Origin')) * k, neck + head), neck + head, k)
    put(canvas, rider_pic, rr['Hip'], saddle, 0.0, rk)
    #--- The reins from the bit at the corner of the mouth to his fist, sagging.
    bit = root + poll + turn((np.array([53.0, 36.0]) - P('Head', 'Origin')) * k, neck + head)
    fist = saddle + (np.array(rr['Hand']) - np.array(rr['Hip'])) * rk
    d = ImageDraw.Draw(canvas)
    pts = [tuple(fist + (bit - fist) * t + np.array([0.0, 26.0 * 4 * t * (1 - t)])) for t in np.linspace(0, 1, 16)]
    d.line(pts, fill=(52, 34, 22, 255), width=6)


def silhouette(name, height):
    im = load(name)
    s = height / im.height
    return im.resize((round(im.width * s), round(height)), Image.LANCZOS)


def labels():
    """The picture as one ink a pixel: the landscape drawn in inks directly, the riders' colours posterised into them."""
    lab = np.full((H, W), -1, np.int16)
    ink = {n: i for i, (n, _) in enumerate(INKS)}
    yy, xx = np.mgrid[0:H, 0:W]
    #--- The sky pale at the top, a great sun in lime behind them, rays as stripes.
    lab[yy < GROUND] = ink['pale']
    sun = (xx - 1640) ** 2 + (yy - 760) ** 2 < 560 ** 2
    lab[sun] = ink['lime']
    for k in range(14):
        a = np.pi * (k / 13.0)
        ray = np.abs(np.sin(np.arctan2(yy - 760, xx - 1640) + a)) < 0.035
        lab[ray & ~sun & (yy < GROUND) & (((xx - 1640) ** 2 + (yy - 760) ** 2) > 620 ** 2)] = ink['lime']
    #--- The far hills in turquesa, the near rise in mid, the ground deep.
    far_top = 980 + 60 * np.sin(xx / 260.0) + 30 * np.sin(xx / 97.0 + 1.0)
    lab[(yy > far_top) & (yy < GROUND)] = ink['turquesa']
    near_top = 1120 + 40 * np.sin(xx / 330.0 + 2.0) + 18 * np.sin(xx / 71.0)
    lab[(yy > near_top) & (yy < GROUND + 40)] = ink['mid']
    lab[yy >= GROUND + 20] = ink['deep']
    #--- Tufts of grass in mid on the ground, the paper showing in a few.
    rnd = np.random.default_rng(1895)
    img = Image.fromarray(np.zeros((H, W), np.uint8))
    d = ImageDraw.Draw(img)
    for _ in range(260):
        x, y = rnd.uniform(0, W), rnd.uniform(GROUND + 40, H - 10)
        for b in range(rnd.integers(3, 7)):
            lean = rnd.uniform(-0.6, 0.6)
            h = rnd.uniform(18, 46)
            d.line([(x + b * 5, y), (x + b * 5 + lean * h, y - h)], fill=255, width=3)
    lab[np.asarray(img) > 0] = ink['mid']
    return lab


def posterise(rgba, lab):
    """The riders' colours into the inks by darkness: the darkest the key, then deep, mid, lime; the lightest paper left pale."""
    a = np.asarray(rgba).astype(np.float32)
    alpha = a[..., 3] > 100
    lum = a[..., 0] * 0.3 + a[..., 1] * 0.55 + a[..., 2] * 0.15
    ink = {n: i for i, (n, _) in enumerate(INKS)}
    out = lab.copy()
    out[alpha & (lum >= 196)] = -1
    out[alpha & (lum < 196)] = ink['pale']
    out[alpha & (lum < 168)] = ink['lime']
    out[alpha & (lum < 132)] = ink['mid']
    out[alpha & (lum < 96)] = ink['deep']
    out[alpha & (lum < 56)] = ink['key']
    return out


def scene():
    """The landscape's palms, the three riders, the title: in colour, to be posterised."""
    pal = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    figures = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    #--- His royal palms: far ones small on the hills, near ones tall at the sides.
    palms = []
    for name, x, h, near in (('Palm05', 300, 1500, True), ('Palm02', 2600, 1560, True), ('Palm04', 760, 520, False), ('Palm03', 2050, 420, False),
                             ('Palm06', 1240, 460, False), ('Palm04', 2620, 600, False)):
        im = silhouette(name, h)
        foot = GROUND + 60 if near else 1060 + 60 * np.sin(x / 260.0)
        palms.append((im, (x - im.width // 2, int(foot - h)), near))
    #--- The three, east-going, Martí a little behind, Maceo nearest on the golden horse.
    horse_and_rider(figures, 'BP944HORSEW', 'SS003MARTIRIDE_INK', (860, GROUND - 10), 3.0, 0.5)
    horse_and_rider(figures, 'BP943HORSEB', 'SS004GOMEZRIDE_INK', (1420, GROUND + 6), 3.2, -0.4)
    horse_and_rider(figures, 'BP945HORSEG', 'SS005MACEORIDE_INK', (1990, GROUND + 22), 3.4, 0.3)
    return palms, figures


def main(preview=None):
    lab = labels()
    palms, figures = scene()
    ink = {n: i for i, (n, _) in enumerate(INKS)}
    for im, (x, y), near in palms:
        a = np.zeros((H, W), bool)
        alpha = np.asarray(im)[..., 3] > 60
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + im.width), min(H, y + im.height)
        a[y0:y1, x0:x1] = alpha[y0 - y:y1 - y, x0 - x:x1 - x]
        lab[a] = ink['deep'] if near else ink['mid']
    lab = posterise(figures, lab)
    #--- The title in red, the poster's one warm ink, and a key line under it.
    title = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(title)
    d.text((150, 60), 'Patria', font=ImageFont.truetype(FONT, 360), fill=255)
    d.text((170, 470), 'Martí  ·  Gómez  ·  Maceo', font=ImageFont.truetype(FONT, 78), fill=255)
    t = np.asarray(title) > 128
    lab[t] = ink['rojo']
    sub = np.zeros_like(t)
    sub[440:H] = True
    lab[t & sub] = ink['key']
    #--- The plates: each green over all darker, red and key alone; a little tooth in the ink.
    rnd = np.random.default_rng(1899)
    tooth = (rnd.random((H, W)) > 0.035)
    order = {n: i for i, n in enumerate(GREENS)}
    names = []
    for i, (name, rgb) in enumerate(INKS):
        if name in order:
            mask = np.isin(lab, [ink[g] for g in GREENS[order[name]:]] + [ink['key']])
        else:
            mask = lab == i
        a = np.zeros((H, W, 4), np.uint8)
        a[..., :3] = rgb
        a[..., 3] = (mask & tooth) * 255
        im = Image.fromarray(a, 'RGBA').filter(ImageFilter.GaussianBlur(0.6))
        n = f'{PREFIX}{i}'
        im.save(pictures.place(n + '.png'))
        names.append(n)
    build.register(names, {n: False for n in names})
    if preview:
        out = Image.new('RGBA', (W, H), PAPEL + (255,))
        for n in names:
            out.alpha_composite(Image.open(pictures.place(n + '.png')))
        out.convert('RGB').resize((W // 2, H // 2), Image.LANCZOS).save(preview)
    print(' '.join(names))


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None)
