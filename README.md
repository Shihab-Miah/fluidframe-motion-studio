<p align="center">
  <a href="https://github.com/Shihab-Miah/fluidframe-motion-studio">
    <img src="assets/logo.png" alt="FluidFrame Motion Studio" width="144" />
  </a>
</p>

<h1 align="center">FluidFrame Motion Studio</h1>

<p align="center">
  <strong>Turn stiff AI animations into smooth, directed motion with real physics, validated shot plans, audio cue sheets, and automated linting.</strong>
</p>

<p align="center">
  <a href="https://github.com/Shihab-Miah/fluidframe-motion-studio/actions/workflows/ci.yml"><img src="https://github.com/Shihab-Miah/fluidframe-motion-studio/actions/workflows/ci.yml/badge.svg" alt="FluidFrame CI" /></a>
  <a href="https://www.agensi.io/skills/fluidframe-motion-studio"><img src="https://img.shields.io/badge/Agensi_Skill-%244.99-2F665E?style=flat-square" alt="Agensi Skill" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-D94E34?style=flat-square" alt="MIT License" /></a>
  <a href="#quickstart"><img src="https://img.shields.io/badge/Dependencies-Zero-181A1B?style=flat-square" alt="Zero Dependencies" /></a>
</p>

---

Most quick animations fall flat for the same five reasons: constant-speed `linear` timing, every element entering on frame zero, pure-black drop shadows, a locked camera, and zero sound cues.

**FluidFrame Motion Studio** fixes that with a portable `SKILL.md` workflow plus small, zero-dependency Python and JavaScript tools you can run anywhere: HTML/CSS, 2D Canvas, SVG, Three.js, Remotion, Blender, or Python/FFmpeg.

## What's Inside

| Module | What it does |
| :--- | :--- |
| **[`scripts/shot_plan_validator.py`](scripts/shot_plan_validator.py)** | Checks `shot_plan.json` *before* writing animation code (aspect ratio, FPS, safe zones, single key light, parallax depths, easing, stagger spacing, camera moves, audio coverage). |
| **[`scripts/motion_math.py`](scripts/motion_math.py)** | Pure Python stdlib analytical damped springs, Newton-Raphson cubic-bezier solver, centripetal Catmull-Rom arc-length splines, and frame-by-frame `JSON`/`CSV` curve baking. |
| **[`lib/fluidframe.js`](lib/fluidframe.js)** | Zero-dependency ES module runtime: `evalSpring`, `makeBezier`, `ArcPath`, `KinematicChain` (follow-through spine solver), `CameraRig` (lagged parallax projection), `shadowVector`, and Web Audio cues (`tick`, `subThud`, `airSweep`). |
| **[`lib/fluidframe-tokens.css`](lib/fluidframe-tokens.css)** | Ready-to-import CSS custom properties for asymmetric enter/exit curves, staggered reveals, background-tinted shadows, and `prefers-reduced-motion` support. |
| **[`scripts/audio_cue_sheet.py`](scripts/audio_cue_sheet.py)** | Exports timestamped Markdown or CSV foley/ambience cue sheets snapped cleanly to any BPM grid. |
| **[`scripts/motion_audit.py`](scripts/motion_audit.py)** | Static linter for HTML, CSS, JS, TS, JSX, TSX, and Python that catches `linear` organic/UI timing, pure-black shadows, missing reduced-motion rules, zero stagger, and flat camera loops. |
| **[`scripts/verify_all.py`](scripts/verify_all.py)** | Self-test suite verifying math invariants, positive/negative validator checks, cue generation, and linter rules. |

Docs live under [`references/`](references/) (`CRAFT_PLAYBOOK.md`, `TIMING_AND_LIGHTING.md`, `SHOT_PLAN_SCHEMA.md`), with ready-to-run samples in [`examples/`](examples/).

## Quickstart

Requires **Python 3.10+** (standard library only, zero `pip install`). Works cleanly with **Node 18+** for `lib/fluidframe.js`.

```bash
git clone https://github.com/Shihab-Miah/fluidframe-motion-studio.git
cd fluidframe-motion-studio

# Run the self-test suite
python3 scripts/verify_all.py

# Validate a shot plan before building
python3 scripts/shot_plan_validator.py examples/creature_swim_shot_plan.json

# Bake spring samples for Blender, After Effects, or Remotion
python3 scripts/motion_math.py --mode spring --preset taut --duration 1.2 --fps 60 --format csv

# Export a BPM-aligned audio cue sheet
python3 scripts/audio_cue_sheet.py examples/product_reveal_shot_plan.json --bpm 108

# Scan existing animation files for flat/robotic tells
python3 scripts/motion_audit.py examples/bad_linear_demo.css
```

## Spring & Easing Presets

| Spring | Stiffness `k` | Damping `c` | Mass `m` | Feel |
| :--- | ---: | ---: | ---: | :--- |
| `silky` | 155 | 25 | 1.0 | Smooth rest, almost zero overshoot |
| `taut` | 310 | 28 | 1.0 | Quick snap, crisp settle |
| `buoyant` | 220 | 16 | 1.0 | Lively bounce for playful turns |
| `weighted` | 135 | 22 | 1.6 | Heavy inertia for large panels |
| `micro` | 420 | 34 | 0.9 | Immediate response for toggles & buttons |

## Compatible Agents

Uses the open `SKILL.md` format for **Claude Code**, **Cursor**, **Codex CLI**, **VS Code Copilot**, **Gemini CLI**, and **AntiGem**.

Copy this repo folder into your agent's skills directory (or grab the ready-to-install bundle on [Agensi ($4.99 to support development)](https://www.agensi.io/skills/fluidframe-motion-studio)).

## Author & More Projects

Built by **Shihab Miah** · Global IT Engineering @ Kyungsung University (`Busan, South Korea`)
- GitHub: [github.com/Shihab-Miah](https://github.com/Shihab-Miah)
- LinkedIn: [linkedin.com/in/shihab-miah-925781280](https://www.linkedin.com/in/shihab-miah-925781280/)
- Agensi: [agensi.io/creators/shihab-miah](https://agensi.io/creators/shihab-miah)

Released under the [MIT License](LICENSE).
