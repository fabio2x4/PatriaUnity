"""Turns a run of --shots frames into one GIF, so motion can be judged before it is played.

    PMGuanabo2x4.exe --level L25 --start 5550,350 --hold Right --shot out\\pool.png --shot-at 1 --shots 30 --shot-step 0.1
    py tools/shots/strip.py out\\pool.png [--crop x,y,w,h] [--scale 0.5] [--out pool.gif]

The frames are pool_000.png, pool_001.png and so on beside the --shot path; each is shown for --shot-step.
"""
import argparse
import glob
import os

from PIL import Image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("shot", help="the --shot path the strip was saved beside")
    parser.add_argument("--crop", help="x,y,w,h in design pixels")
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=0.1, help="seconds a frame, as --shot-step")
    parser.add_argument("--out")
    args = parser.parse_args()

    stem, ext = os.path.splitext(args.shot)
    paths = sorted(glob.glob(stem + "_[0-9][0-9][0-9]" + ext))

    if not paths:
        raise SystemExit("no frames beside " + args.shot)

    frames = []

    for path in paths:
        image = Image.open(path).convert("RGB")

        if args.crop:
            x, y, w, h = (int(v) for v in args.crop.split(","))
            image = image.crop((x, y, x + w, y + h))

        if args.scale != 1.0:
            image = image.resize((round(image.width * args.scale), round(image.height * args.scale)), Image.LANCZOS)

        frames.append(image.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))

    out = args.out or stem + ".gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=int(args.step * 1000), loop=0, disposal=1)
    print(out, len(frames), "frames")


if __name__ == "__main__":
    main()
