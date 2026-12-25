"""The stances of the Stand row side by side as a GIF matrix: the row of today on top, then A to D (marti_poses.STANDS), each at three paces.
Nothing is baked. Run: py tools/sprites/stand_options.py marti|gomez|maceo [out.gif]; the choice is marti_poses.STAND_STYLE and the code's StandFrameSeconds."""
import importlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))

WHO = sys.argv[1] if len(sys.argv) > 1 else "marti"
#--- A man's own module first: it sets his height before Marti's rig is read.
importlib.import_module(WHO)
import marti
import pages

OUT = Path(sys.argv[2] if len(sys.argv) > 2 else f"stand_{WHO}.gif")
LENGTH = 24
#--- Seconds a breath, one for each column, and the GIF's own step; the whole loop holds each of them a whole number of times.
PACES, STEP, LOOP = (2.4, 1.8, 1.2), 0.06, 7.2
PAPER, INK, RED = (236, 228, 208), (20, 17, 14), (179, 47, 38)
WIDE, SIZE, SKY = 84, (156, 264), 12
CELL = (WIDE + 14, marti.MARGIN + marti.ROW_H + 6 - SKY)


def cell(img):
    """One frame on paper, cut to the cell and scaled to the matrix."""
    d = marti.DENSITY
    bg = Image.new("RGBA", (CELL[0] * d, CELL[1] * d), PAPER + (255,))
    bg.alpha_composite(img.crop(((marti.MARGIN - 14) * d, SKY * d, marti.MARGIN * d + WIDE * d, (SKY + CELL[1]) * d)))
    return bg.convert("RGB").resize(SIZE, Image.LANCZOS)


def today(rig):
    """The row now on the sheet, so it can be seen beside the rest."""
    rows, strips, d, *_ = pages.strips_of(marti.SHEET)
    k = next(i for i, r in enumerate(rows) if r["State"] == "Stand" and not r.get("Carry"))
    row, strip = rows[k], strips[k]
    pl, pt, _ = row.get("Pad", [0, 0, 0])
    w = pl + row["FrameWidth"]
    out = []
    for f in range(row["FrameLength"]):
        full = Image.new("RGBA", ((marti.MARGIN + WIDE + 40) * d, (marti.MARGIN * 2 + marti.ROW_H) * d), (0, 0, 0, 0))
        full.alpha_composite(strip.crop((f * w * d, 0, (f + 1) * w * d, strip.height)), ((marti.MARGIN - pl) * d, (marti.MARGIN - pt) * d))
        out.append(cell(full))
    return out


def main():
    rig = marti.Rig()
    made = {}
    for style in marti.poses.STANDS:
        marti.poses.STAND_STYLE = style
        made[style] = [cell(marti.render(rig, p, WIDE)[0]) for p in marti.poses.row("Stand", None, 70, LENGTH, rig)]
    now = today(rig)
    try:
        font = ImageFont.truetype("arialbd.ttf", 15)
    except OSError:
        font = ImageFont.load_default()
    left, top, gap = 14, 34, 10
    names = {"A": "upright", "B": "at ease", "C": "ready", "D": "hand at coat"}
    columns = [("today", None, None)] + [(f"{s}{i + 1}  {p} s", s, p) for s in made for i, p in enumerate(PACES)]
    #--- Two bands: today, A, B above; C, D below.
    bands = [columns[:7], columns[7:]]
    size = (left * 2 + 7 * (SIZE[0] + gap), 2 * (SIZE[1] + top + gap))
    frames = []
    for n in range(round(LOOP / STEP)):
        t = n * STEP
        im = Image.new("RGB", size, PAPER)
        dr = ImageDraw.Draw(im)
        for b, band in enumerate(bands):
            for c, (name, style, pace) in enumerate(band):
                x, y = left + c * (SIZE[0] + gap), b * (SIZE[1] + top + gap) + top
                strip = now if style is None else made[style]
                f = int(t / 0.2) % len(strip) if style is None else int(t / pace * len(strip) + 1e-6) % len(strip)
                im.paste(strip[f], (x, y))
                dr.text((x, y - 28), name if style is None else f"{name[:2]}  {names[style]}, {pace} s", fill=RED if style is None else INK, font=font)
        frames.append(im)
    base = frames[0].quantize(96, dither=Image.NONE)
    frames = [f.quantize(palette=base, dither=Image.NONE) for f in frames]
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=round(STEP * 1000), loop=0)
    print(OUT, size, len(frames), "frames", OUT.stat().st_size // 1024, "KB")


main()
