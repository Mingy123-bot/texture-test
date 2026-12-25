# texture-test — modelled surface textures to hide FDM layer lines

A hex prism, 46 mm across flats × 26 mm tall, with **six different modelled textures on its six
vertical faces** (one is left plain as the reference). Print it once to see which relief
actually hides layer lines on your printer.

```
./build.sh        # gen.py -> texture_test.sculta -> parts/texture_test.stl + preview.png
```

| face | texture | parameters |
|---|---|---|
| 0 | **plain** (notched at the top) | reference |
| 1 | **diamond knurl** | ±45° grooves, 5 mm pitch, 1.8 mm wide, 0.9 deep |
| 2 | **dots** | Ø3.7 spherical dimples, hex packed, 4.8 mm pitch, 0.9 deep |
| 3 | **hex cells** | hexagonal pockets r 1.45, 3.4 mm pitch, 0.9 deep |
| 4 | **voronoi** | 26 random convex cells, 0.55 mm inset → ~1.1 mm ridges, 0.9 deep |
| 5 | **micro-noise** | 300 random dimples r 0.7–1.15, 0.45 deep (modelled fuzzy skin) |

Every texture is cut into a **vertical** wall over a 21 × 20 mm area with a plain border, and
the relief depth is **0.9 mm = 4.5 × a 0.2 mm layer**.

## What the options are (short version of the research)

Two independent ways to get a textured surface:

1. **Slicer fuzzy skin** — no model change, the slicer wobbles the outer wall in XY.
   - Bambu Studio / OrcaSlicer / PrusaSlicer / Cura. Walls only: the top and bottom surfaces
     never get the effect (they are printed as infill paths, the head does not wobble in Z).
   - Settings that are recommended for "hide the layer lines": thickness **0.1–0.3 mm**, point
     distance **0.2–0.5 mm**, outer walls only, off the first layer, away from fits/holes.
   - Noise types (Bambu/Orca): Classic (sandpaper), Perlin, Billow, Ridged Multifractal,
     Voronoi (cells), Ripple (waves; OrcaSlicer also has Extrusion/Combined modes).
   - It hides layer lines, the Z seam and ringing; it costs print time and dimensional accuracy.
2. **A texture in the model** — real geometry in the STL, so any slicer prints it, and it works
   on top/sloped faces too.
   - OrcaSlicer 2.5+ has "Texture displacement" (43 tileable height maps, depth / tile size /
     rotation / projection, can be baked into the mesh); CNC Kitchen's **BumpMesh**,
     TextureAnySTL, PlainMesh and similar web tools displace an STL from a height map; or model
     it in CAD (that is what `gen.py` does here).

Rules that decide whether a modelled texture works:

- **Put it on vertical walls.** The relief is drawn by the nozzle's XY path and comes out
  crisp. On a horizontal face the same relief is drawn by layer steps — 0.4 mm of relief is
  two 0.2 mm contours, so it reads as rings, not a texture.
- **Depth ≥ 3–4 × layer height** (0.6–1.0 mm at 0.2 mm layers). 0.2–0.4 mm works as a subtle
  matte that still breaks up the banding; deeper reads as "stone/bark".
- **Period ≥ ~3–4 mm** so the pattern survives the nozzle width (0.4 mm) and one line width of
  a bump does not just print as a scratch.
- **Avoid long straight horizontal stripes** (they make the layer lines stand out) and big
  axis-aligned crosses (they add VFAs). Irregular and small geometric patterns distract best —
  knurling, voronoi/crystal cells, dots and noise are the ones that keep coming up as winners
  (CNC Kitchen's test: knurling, crystal, dots).
- Keep the relief off mating faces, holes and the first layer; it makes the part oversize by
  the relief depth.

## Print recipe

- 0.4 mm nozzle, **0.2 mm layers**, 3 walls, 10–20 % infill, **no supports** (every texture is a
  vertical wall), PLA. Print it as exported: the hexagon sits on the bed.
- The plain face 0 has a notch on its top edge so you can find the reference under a grazing
  light. Turn the part slowly — the pattern that hides the banding is the one where you stop
  seeing stripes as you rotate it.
- To compare against the free option, slice a second copy with **fuzzy skin** on
  (outer walls only, thickness 0.2, point distance 0.2, Voronoi noise) — same part, two tests.

## Files

| file | what |
|---|---|
| `gen.py` | writes `texture_test.sculta`: the hex prism + the six cutter sets (voronoi cells are clipped in Python) |
| `texture_test.sculta` | the generated source (rebuilt by `gen.py`) |
| `render.py` | face-on contact sheet `preview.png` (rotates the prism so each face faces the camera, renders with sculta) |
| `build.sh` | gen → strict eval → STL → contact sheet |

Model: `WT=ok NM=0`, 17 106 tris, 46.6 cm³, bbox 46 × 53.1 × 26 mm, sits on z=0.
