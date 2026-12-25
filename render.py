#!/usr/bin/env python3
"""Contact sheet of the 6 vertical faces: rotates the prism in a copy of the source so each
face points at the camera, renders with sculta, and tiles the 6 views into preview.png."""
import os, subprocess, tempfile
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "texture_test.sculta")).read()
NAMES = ["0 plain (reference)", "1 diamond knurl", "2 dots", "3 hex cells",
         "4 voronoi", "5 micro-noise"]


def render_face(k):
    ang = (270 - 60 * k + 360) % 360          # put face k's normal at -Y (front view)
    src = SRC + "\nprism = prism | rot(0,0,%d)\n" % ang
    with tempfile.TemporaryDirectory() as td:
        sc = os.path.join(td, "f.sculta"); open(sc, "w").write(src)
        png = os.path.join(td, "f.png")
        subprocess.run(["npx", "-y", "sculta-3d", "render", "--scene", "--size", "420",
                        "--view", "front", "--out", png, sc],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=HERE)
        return Image.open(png).convert("RGB")


if __name__ == "__main__":
    tiles = [render_face(k) for k in range(6)]
    w, h = tiles[0].size
    sheet = Image.new("RGB", (w * 3, h * 2), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(tiles):
        x, y = (i % 3) * w, (i // 3) * h
        sheet.paste(t, (x, y))
        d.text((x + 6, y + 4), NAMES[i], fill=(0, 0, 0))
    sheet.save(os.path.join(HERE, "preview.png"))
    print("wrote preview.png", sheet.size)
