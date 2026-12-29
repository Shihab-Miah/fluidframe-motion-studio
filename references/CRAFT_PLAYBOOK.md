# FluidFrame Craft Playbook

This guide covers how to adapt the same core motion grammar across six different runtimes so every deliverable feels directed rather than auto-generated.

## 1. HTML / CSS / Micro-Interactions
- Animate `transform` and `opacity` only. Avoid animating `width`, `height`, `top`, `left`, or heavy `filter: blur()` on large cards.
- Import `lib/fluidframe-tokens.css` so asymmetric easing, staggered entry (`--ff-i`), background-tinted shadows, and `@media (prefers-reduced-motion: reduce)` are wired up from line one.
- Exits run **25–40% faster** than entrances. A card that takes `520ms` to arrive should clear in `240–320ms`.
- Hover states settle immediately (`140–220ms`); modals and drawers deserve `320–520ms`.

## 2. 2D Canvas & SVG Scenes
- Separate render state into **four depth buckets**:
  1. Background plane (`0.68x–0.85x` parallax, subtle atmospheric wash)
  2. Midground props (`0.9x–0.98x`, soft contrast)
  3. Primary subject + its projected tinted shadow (`1.0x`)
  4. Foreground framing elements (`1.3x–1.75x`, softened blur, low opacity edge pass)
- For spines, ropes, ribbons, banners, capes, fish, or snakes: use `KinematicChain` from `lib/fluidframe.js` so joints ride the head's historical arc path instead of oscillating independently.
- Drive organic creatures with **alternating push & coast phases** (strong impulse beats followed by quadratic drag decay), not constant velocity.
- Finish frames with a subtle vignette (20–38% darker corners) and very light anti-banding grain (`1.5–3%` alpha noise).

## 3. Three.js / WebGL
- Run physics with `evalSpring` or fixed-timestep accumulation (`dt` clamped to `<= 0.05s`) so high-refresh laptops and 30fps phones follow the exact same curve.
- Stick to **one dominant directional key light** paired with a dim cool/warm hemisphere fill and a subtle back rim to peel silhouettes off the dark floor.
- Keep bloom threshold high so only the brightest `3–6%` of pixels glow.

## 4. Remotion / React Video
- Tie every move to `frame / fps` using `makeBezier` or `evalSpring` — never `setTimeout`, `Math.random()` without a seed, or CSS transitions.
- Anchor text reveals and camera pushes directly onto word timestamps from voiceover or BPM beats.
- Respect `9:16` social overlays: keep critical captions out of the top `8%`, bottom `20%`, and rightmost `14%` column.

## 5. Python / FFmpeg / Blender Keyframes
- Bake deterministic trajectories ahead of time with:
  ```bash
  python3 scripts/motion_math.py --mode spring --preset taut --duration 1.2 --fps 30 --format csv --out curve.csv
  ```
- Export at least 3 busy-moment stills (entry midpoint, peak overlap/turn, final settle) and inspect them for clipped edges, illegible text contrast, or mismatched shadow directions before claiming completion.
- For dark gradient video encodes, add gentle dither/grain to prevent H.264 8-bit banding.

## 6. Follow-Through & Anticipation Checklist
- **Anticipation:** Before a decisive lunge, swipe, or slam, tuck back `3–8%` of travel distance for `80–150ms`.
- **Overlap:** Never stop every child element on the same frame. Let secondary labels, shadows, fins, hair, or captions lag `40–110ms` behind the leader.
- **Idle Life:** Even during a reading hold, keep `1–2%` breathing motion, faint drifting motes, or subtle light shimmer alive so the frame never turns into a dead JPEG.
