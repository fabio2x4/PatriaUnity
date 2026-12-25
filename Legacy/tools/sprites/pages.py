"""Writes a sheet as pages: rows packed onto PNGs under the repo's file limit and the GPU's texture limit, placed by At in the table."""
import argparse
import io
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None

ROOT = Path(__file__).resolve().parents[2]
IMAGES = ROOT / "PMGuanabo2x4" / "Content" / "Images" / "Sprites"
#--- The tables beside the sheets live in Content/Rigs (tools/media/pictures.py).
RIGS = ROOT / "PMGuanabo2x4" / "Content" / "Rigs"
MGCB = ROOT / "PMGuanabo2x4" / "Content" / "Content.mgcb"
# Texture pixels a page side may have: every GPU since about 2010 loads 8192.
SIDE = 8192
# PNG bytes a page is packed to, and the most it may come out at after saving: Fabio's git limit is 10MB.
BUDGET, LIMIT = 8_000_000, 9_500_000
# Clear sheet pixels kept between rows, so filtering never pulls one row's ink into another.
GUTTER = 1
# Rows anyone drawn from the sheet uses all the time (the companions use only these), packed first so they share page 0.
CORE = {"Stand", "Walk", "Run", "Jump"}


def png_bytes(image):
    buf = io.BytesIO()
    image.save(buf, "PNG")
    return buf.tell()


def round_bits(image, bits):
    """Rounds the last colour bits off, for a sheet that would not otherwise fit; clear pixels stay all zero."""
    if not bits:
        return image
    a = np.asarray(image).copy()
    step = 1 << bits
    a[..., :3] = np.minimum((a[..., :3].astype(np.int32) + step // 2) // step * step, 256 - step)
    a[a[..., 3] == 0] = 0
    return Image.fromarray(a)


def pack(rows, strips, density, budget):
    """Places each row's strip as [page, x, y] in sheet pixels: core rows first, then tallest and widest first, onto
    shelves as tall as the first strip on them."""
    side = SIDE // density
    sizes = [png_bytes(s) for s in strips]
    dims = [(s.width // density, s.height // density) for s in strips]
    order = sorted(range(len(rows)), key=lambda i: (rows[i]["State"] not in CORE, -dims[i][1], -dims[i][0], i))
    at = [None] * len(rows)
    page, shelves, used = 0, [], 0
    for i in order:
        w, h = dims[i][0] + GUTTER, dims[i][1] + GUTTER
        if w > side:
            raise ValueError(f"row {i} {rows[i]['State']} is {w} wide, over a page's {side}")
        if shelves and used + sizes[i] > budget:
            page, shelves, used = page + 1, [], 0
        # A shelf is [y, height, filled width].
        shelf = next((s for s in shelves if h <= s[1] and s[2] + w <= side), None)
        if shelf is None:
            y = shelves[-1][0] + shelves[-1][1] if shelves else 0
            if y + h > side:
                page, shelves, used, y = page + 1, [], 0, 0
            shelf = [y, h, 0]
            shelves.append(shelf)
        at[i] = [page, shelf[2], shelf[0]]
        shelf[2] += w
        used += sizes[i]
    return at


def spans(strip, row, density, row_h):
    """Each frame's drawn columns [left, right) in cell pixels: a column counts when two of its pixels are half opaque."""
    pl, pt, _ = row.get("Pad", [0, 0, 0])
    w, d = row["FrameWidth"], density
    a = np.asarray(strip.convert("RGBA"))[..., 3] >= 128
    out = []
    for f in range(row["FrameLength"]):
        x0 = (f * (pl + w) + pl) * d
        cols = a[pt * d:(pt + row_h) * d, x0:x0 + w * d].sum(axis=0) >= 2 * d
        hit = np.flatnonzero(cols)
        out.append([int(hit[0] // d), int(-(-(hit[-1] + 1) // d))] if hit.size else [0, w])
    return out


def write_spans(sheet):
    """Adds or refreshes each row's Span in an existing table without repacking its pages."""
    rows, strips, d, h, _, _ = strips_of(sheet)
    path = RIGS / f"{sheet}.anim.json"
    lines = path.read_text(encoding="utf-8").split("\n")
    n = 0
    for i, line in enumerate(lines):
        if line.startswith("    {") and n < len(rows):
            trail = "," if line.rstrip().endswith(",") else ""
            r = json.loads(line.strip().rstrip(","))
            r["Span"] = spans(strips[n], rows[n], d, h)
            lines[i] = "    " + json.dumps(r, separators=(", ", ": ")) + trail
            n += 1
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"  {sheet}: {n} rows spanned")


def page_names(sheet, count):
    return [sheet] + [f"{sheet}_{p}" for p in range(1, count)]


def write(sheet, rows, strips, density, row_h, bits=0, marks=None, fronts=None):
    """Packs and saves the pages, the table beside them and their entries in Content.mgcb; drops pages a smaller bake no longer
    needs. A strip is its row's frames side by side, each its Pad's left columns and the cell, its Pad's top, the cell's
    row_h and its Pad's bottom tall; At points to the strip's top left. Marks are points the code reads, as {name: value}.
    Fronts, one a row or None, are (strip, [left, top, width, height]): what is drawn over a thing in his hand, each frame
    that box of the cell; the row's Front is [page, x, y] of that strip and the box."""
    fronts = fronts or [None] * len(rows)
    count_rows = len(rows)
    boxes = [f[1] if f else None for f in fronts]
    owner = [i for i, f in enumerate(fronts) if f]
    rows = list(rows) + [{"State": rows[i]["State"]} for i in owner]
    strips = [round_bits(s, bits) for s in list(strips) + [fronts[i][0] for i in owner]]
    budget = BUDGET
    while True:
        at = pack(rows, strips, density, budget)
        count = max(a[0] for a in at) + 1
        pages = []
        for p in range(count):
            mine = [i for i in range(len(rows)) if at[i][0] == p]
            w = max(at[i][1] + strips[i].width // density for i in mine)
            h = max(at[i][2] + strips[i].height // density for i in mine)
            page = Image.new("RGBA", (w * density, h * density), (0, 0, 0, 0))
            for i in mine:
                page.paste(strips[i], (at[i][1] * density, at[i][2] * density))
            pages.append(page)
        sizes = [png_bytes(p) for p in pages]
        if max(sizes) <= LIMIT:
            break
        budget = int(budget * 0.9)

    names = page_names(sheet, count)
    for name, page in zip(names, pages):
        page.save(IMAGES / f"{name}.png")
    for stale in IMAGES.glob(f"{sheet}_*.png"):
        if re.fullmatch(rf"{re.escape(sheet)}_\d+", stale.stem) and stale.stem not in names:
            stale.unlink()

    table = [dict(r, At=a, Span=r.get("Span") or spans(s, r, density, row_h)) for r, a, s in zip(rows[:count_rows], at, strips)]
    for n, i in enumerate(owner):
        table[i]["Front"] = at[count_rows + n] + boxes[i]
    lines = ['{', f'  "Sheet": "{sheet}",', f'  "FrameHeight": {row_h},', f'  "Density": {density},'] + (
        ['  "Marks": ' + json.dumps(marks, separators=(", ", ": ")) + ','] if marks else []) + [
             '  "Pages": ' + json.dumps(names, separators=(", ", ": ")) + ',', '  "Rows": [']
    lines.append(",\n".join("    " + json.dumps(r, separators=(", ", ": ")) for r in table))
    lines += ['  ]', '}']
    (RIGS / f"{sheet}.anim.json").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sync_mgcb(sheet, names)
    for name, page, size in zip(names, pages, sizes):
        print(f"  {name}.png {page.size[0]}x{page.size[1]} {size / 1e6:.1f}MB")
    return names


def sync_mgcb(sheet, names):
    """Gives every page a build entry copied from the sheet's own, and removes entries of pages that are gone."""
    text = MGCB.read_bytes().decode("utf-8")
    block = re.compile(r"#begin Images/Sprites/(?P<name>[^\n]+?)\.png\n.*?/build:Images/Sprites/(?P=name)\.png\n\n?", re.S)
    own = next((m for m in block.finditer(text) if m.group("name") == sheet), None)
    if own is None:
        #--- A look's first bake: its sheet entered after the same man's pen sheet, as that one is.
        ink = sheet.rsplit("_", 1)[0] + "_INK"
        like = next(m for m in block.finditer(text) if m.group("name") == ink)
        text = text[:like.start()] + like.group(0).rstrip("\n").replace(ink, sheet) + "\n\n" + text[like.start():]
        own = next(m for m in block.finditer(text) if m.group("name") == sheet)
    for m in reversed(list(block.finditer(text))):
        name = m.group("name")
        if re.fullmatch(rf"{re.escape(sheet)}_\d+", name) and name not in names:
            text = text[:m.start()] + text[m.end():]
    have = {m.group("name") for m in block.finditer(text)}
    insert = text.index(own.group(0)) + len(own.group(0))
    added = "".join(own.group(0).replace(f"Images/Sprites/{sheet}.png", f"Images/Sprites/{n}.png") for n in names[1:] if n not in have)
    if not own.group(0).endswith("\n\n") and added:
        added = "\n" + added.rstrip("\n") + "\n"
    text = text[:insert] + added + text[insert:]
    MGCB.write_bytes(text.encode("utf-8"))


def strips_of(sheet):
    """An existing sheet's rows and the strip of cells each has, read back through its table, paged or not."""
    table = json.loads((RIGS / f"{sheet}.anim.json").read_text(encoding="utf-8"))
    d, h = table.get("Density", 1), table["FrameHeight"]
    names = table.get("Pages") or [sheet]
    images = [Image.open(IMAGES / f"{n}.png").convert("RGBA") for n in names]
    rows, strips, fronts = [], [], []
    for i, r in enumerate(table["Rows"]):
        page, x, y = r.get("At", [0, 0, i * h])
        pl, pt, pb = r.get("Pad", [0, 0, 0])
        w = (pl + r["FrameWidth"]) * r["FrameLength"]
        strips.append(images[page].crop((x * d, y * d, (x + w) * d, (y + pt + h + pb) * d)))
        front = None
        if "Front" in r:
            fp, fx, fy, fl, ft, fw, fh = r["Front"]
            front = (images[fp].crop((fx * d, fy * d, (fx + fw * r["FrameLength"]) * d, (fy + fh) * d)), [fl, ft, fw, fh])
        fronts.append(front)
        rows.append({k: v for k, v in r.items() if k not in ("At", "Front")})
    return rows, strips, d, h, table.get("Marks"), fronts


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Repack an existing sheet into pages, cells unchanged.")
    ap.add_argument("sheets", nargs="+", help="sheet names, as SS005MACEO")
    ap.add_argument("--spans", action="store_true", help="only write each row's Span into the table, pages untouched")
    args = ap.parse_args()
    for s in args.sheets:
        if args.spans:
            write_spans(s)
            continue
        rows, strips, d, h, marks, fronts = strips_of(s)
        print(s)
        write(s, rows, strips, d, h, marks=marks, fronts=fronts)
