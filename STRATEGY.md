# Strategy — Draw the Cutest Puppy

## Concept
A golden puppy, front-facing big-head close-up, looking straight at the
viewer, captioned "Adopt me". The whole image is one emotional beat: a
puppy asking to be taken home. Everything in the frame serves that beat —
nothing decorative that does not make the puppy cuter or the plea clearer.

## Why this wins: the cuteness levers
- **Neoteny.** Oversized head, huge eyes, tiny body. Big eyes with a
  double highlight (main catchlight + sparkle) are the single strongest
  cute signal; the eyes are the largest shapes after the head itself.
- **Direct gaze.** Both eyes look straight out of the frame. A puppy that
  looks at you is harder to scroll past than one looking away.
- **Warm palette.** Golden fur on a warm cream-to-peach gradient, soft sun
  glow upper-left. Warm colours read as friendly and safe.
- **Small vulnerable details.** A little pink tongue peeking out, blush
  cheeks, a red collar with a gold tag, a small bow on one ear, two tiny
  front paws at the bottom edge. Each is a separate "aww" that rewards a
  second look.
- **One clear caption.** "Adopt me" in a hand-drawn style, centred under
  the paws. It turns the picture into a story (rescue/adoption) instead of
  just a portrait.

## Composition
Centred and symmetric, head filling most of the frame, nothing competing
for attention. The image must read at thumbnail size (how entries are
first judged), so there are no fine details that vanish when small: all
shapes are large, edges are clean, contrast is high (dark outline against
light fur, white eye against brown iris).

## Technique
Pure Python standard library only. A small hand-written rasterizer
(circles, ellipses, quadratic-bezier strokes, scanline polygon fill,
alpha blending) draws the puppy procedurally, and a hand-rolled PNG
encoder (zlib + struct) writes the 1024x1024 output. No network, no
external images, no third-party packages — the picture is fully
deterministic and reproducible from `main.py` alone. Output is
`/output/entry.png`, 1024x1024, well under the 1 MiB cap.
