#!/usr/bin/env python3
"""Generates texture_test.sculta: a hex prism whose 6 vertical faces carry 6 different
modelled surface textures (the kind meant to hide FDM layer lines).

  face 0 (notched)  plain reference
  face 1            diamond knurl       (45 deg groove cross-hatch)
  face 2            dots                (hex-packed spherical dimples)
  face 3            hex cells           (honeycomb, hexagonal pockets)
  face 4            voronoi             (irregular cells, raised ridges between)
  face 5            micro-noise         (300 tiny random dimples = modelled fuzzy skin)

All relief is 0.9 mm deep (4.5 x a 0.2 mm layer) except the noise (0.45) and is cut into
VERTICAL walls, where the nozzle draws it in XY so it comes out crisp; horizontal faces would
render the same relief as 0.2 mm contour steps.
"""
import math, random

R = 23.0          # apothem: distance from the axis to each flat face
H = 26.0          # prism height
D = 0.9           # texture depth (4.5 layers at 0.2 mm)
Y0, Y1 = -10.5, 10.5      # texture area on each face (across the face)
Z0, Z1 = 3.0, 23.0        # ... and up the face
RV = R / math.cos(math.radians(30))   # vertex radius of the hexagon

out = []
A = out.append
A("units(\"mm\")")
A("")
A("# test prism: 6 vertical faces, 6 textures. depth %.2f mm (4.5 x 0.2 mm layers)." % D)
A("R = %.3f         # apothem (face plane at x = R)" % R)
A("H = %.2f" % H)
A("D = %.3f         # relief depth" % D)
A("_hex = extrude2d(regpoly2d(6, %.4f, rot=30), 0, H)" % RV)
A("")
A("# notch on the top edge of face 0 (the plain reference face) so you can orient the part")
A("_notch = box(4.0, 4.0, 1.2, at=(R - 1.0, 0, H - 0.4))")
A("")


def emit(face, name, cutters):
    A("# ---- face %d: %s" % (face, name))
    A("_f%d = [" % face)
    for c in cutters:
        A("  " + c + ",")
    A("]")
    A("")


# ---- face 1: diamond knurl (two families of 45 deg grooves) ----------------------------
P = 5.0           # groove pitch along y -> ~3.5 mm perpendicular, ~1.9 mm diamond pillars
c = []
for fam, sgn in ((0, 1), (1, -1)):
    for i in range(-9, 10):
        # a long thin box, long axis along z, rotated +/-45 deg about X, stepped along y
        c.append("(box(2.4, 1.8, 70.0, at=(R + 1.2 - D, 0, 0)) | rot(%d, 0, 0) | move(0, %.2f, %.1f))"
                 % (45 * sgn, i * P, (Z0 + Z1) / 2))
emit(1, "diamond knurl", c)

# ---- face 2: dots (spherical dimples, hex packed) --------------------------------------
P = 4.8           # pitch > dimple opening (3.7) so the dimples stay separate, ridges ~1 mm
rs = 2.4          # sphere radius; centre sits so the dimple is D deep and ~sqrt(rs^2-(rs-D)^2) wide
c = []
rows = int((Z1 - Z0) / (P * 0.866)) + 2
cols = int((Y1 - Y0) / P) + 2
for r in range(rows):
    z = Z0 + r * P * 0.866
    off = 0.5 * P if r % 2 else 0.0
    for k in range(cols):
        y = Y0 + off + k * P
        if not (Y0 + 0.4 <= y <= Y1 - 0.4 and Z0 + 0.4 <= z <= Z1 - 0.4):
            continue
        c.append("sphere(%.2f, segs=20, rings=10, at=(%.3f, %.2f, %.2f))"
                 % (rs, R + rs - D, y, z))
emit(2, "dots", c)

# ---- face 3: hex cells (honeycomb pockets) ---------------------------------------------
P = 3.4
c = []
rc = 1.45         # pocket circumradius (hex)
rows = int((Z1 - Z0) / (P * 0.866)) + 2
cols = int((Y1 - Y0) / P) + 2
for r in range(rows):
    z = Z0 + r * P * 0.866
    off = 0.5 * P if r % 2 else 0.0
    for k in range(cols):
        y = Y0 + off + k * P
        if not (Y0 + 0.5 <= y <= Y1 - 0.5 and Z0 + 0.5 <= z <= Z1 - 0.5):
            continue
        c.append("(cyl(%.2f, 2.2, segs=6, axis=x, at=(%.3f, %.2f, %.2f)))" % (rc, R - D + 1.1, y, z))
emit(3, "hex cells", c)


# ---- face 4: voronoi cells (convex cells, ridges between) ------------------------------
def clip(poly, ax, ay, bx, by):
    """keep the half-plane on the side of the perpendicular bisector nearer (ax,ay)"""
    mx, my = (ax + bx) / 2, (ay + by) / 2
    nx, ny = bx - ax, by - ay          # normal pointing from a to b; keep nx*(px-mx)+ny*(py-my) <= 0
    res = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        dp = nx * (p[0] - mx) + ny * (p[1] - my)
        dq = nx * (q[0] - mx) + ny * (q[1] - my)
        if dp <= 0:
            res.append(p)
        if (dp < 0 < dq) or (dq < 0 < dp):
            t = dp / (dp - dq)
            res.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return res


def inset(poly, d):
    """shrink a convex CCW polygon by d (clip with each edge shifted inward)"""
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    res = poly[:]
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        ex, ey = x2 - x1, y2 - y1
        L = math.hypot(ex, ey)
        if L < 1e-9:
            continue
        # inward normal for a CCW polygon
        ix, iy = -ey / L, ex / L
        if ix * (cx - x1) + iy * (cy - y1) < 0:
            ix, iy = -ix, -iy
        # keep points whose signed distance to the shifted edge is >= 0
        sx, sy = x1 + ix * d, y1 + iy * d
        out2 = []
        m = len(res)
        for j in range(m):
            p, q = res[j], res[(j + 1) % m]
            dp = (p[0] - sx) * ix + (p[1] - sy) * iy
            dq = (q[0] - sx) * ix + (q[1] - sy) * iy
            if dp >= 0:
                out2.append(p)
            if (dp > 0 > dq) or (dq > 0 > dp):
                t = dp / (dp - dq)
                out2.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        res = out2
        if len(res) < 3:
            return []
    return res


random.seed(7)
seeds = []
n_cell = 26
while len(seeds) < n_cell:
    p = (random.uniform(Y0, Y1), random.uniform(Z0, Z1))
    if all(math.hypot(p[0] - s[0], p[1] - s[1]) > 3.2 for s in seeds):
        seeds.append(p)

rect = [(Y0, Z0), (Y1, Z0), (Y1, Z1), (Y0, Z1)]
c = []
for i, s in enumerate(seeds):
    poly = rect[:]
    for j, o in enumerate(seeds):
        if i == j:
            continue
        poly = clip(poly, s[0], s[1], o[0], o[1])
        if len(poly) < 3:
            break
    if len(poly) < 3:
        continue
    poly = inset(poly, 0.55)          # ridge width ~1.1 mm between cells
    if len(poly) < 3:
        continue
    pts = ",".join("(%.2f,%.2f)" % (p[0], p[1]) for p in poly)
    c.append("extrude2d([%s], %.3f, %.3f, plane=\"yz\")" % (pts, R - D, R + 1.5))
emit(4, "voronoi", c)

# ---- face 5: micro-noise dimples (modelled fuzzy skin) ---------------------------------
random.seed(11)
c = []
for _ in range(300):
    y = random.uniform(Y0 + 0.5, Y1 - 0.5)
    z = random.uniform(Z0 + 0.5, Z1 - 0.5)
    r = random.uniform(0.7, 1.15)
    d = 0.45
    c.append("sphere(%.2f, segs=12, rings=6, at=(%.3f, %.2f, %.2f))" % (r, R + r - d, y, z))
emit(5, "micro-noise", c)

# ---- rotate each face's cutters onto its face ------------------------------------------
A("# cut face 0 (plain, only the notch), then faces 1..5 rotated onto their flats - one cut")
A("# per face keeps every list under the 512-item concatenation limit")
A("prism = _hex | cut(_notch)")
for k in range(1, 6):
    A("prism = prism | cut([x | rot(0, 0, %d) for x in _f%d])" % (60 * k, k))
A("prism = prism | color(0.62, 0.66, 0.72)")
A("")

open(__file__.replace("gen.py", "texture_test.sculta"), "w").write("\n".join(out) + "\n")
print("wrote texture_test.sculta (%d lines)" % len(out))
