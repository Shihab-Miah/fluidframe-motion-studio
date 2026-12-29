<p align="center">
  <img src="assets/logo.png" alt="FluidFrame Motion Studio Logo" width="136" />
</p>

# FluidFrame Motion Studio

An agent skill and zero-dependency motion toolkit for building animations that feel directed instead of auto-generated. Works across HTML/CSS, Canvas, SVG, Three.js, Remotion, and Python/FFmpeg pipelines.

Built by **Shihab Miah** ([github.com/Shihab-Miah](https://github.com/Shihab-Miah)) · MIT License

## Why use it

Quick AI animations usually share the same giveaway flaws: constant-speed `linear` timing, ten elements entering on frame zero, pure-black shadows, a dead static camera, and no audio cues. FluidFrame replaces guesswork with six concrete checks and working code:

1. **Validated Beat Sheets (`scripts/shot_plan_validator.py`)** — Catch bad timing, missing parallax depth, pure-black shadows, and locked cameras *before* coding.
2. **Real Physics & Path Math (`scripts/motion_math.py` + `lib/fluidframe.js`)** — Frame-rate-independent analytical springs, Newton-Raphson cubic-bezier curves, centripetal Catmull-Rom arc-length paths, and multi-link follow-through chains.
3. **CSS Tokens (`lib/fluidframe-tokens.css`)** — Asymmetric easing presets, stagger classes, tinted shadows, and `prefers-reduced-motion` support out of the box.
4. **Audio Cue Sheets (`scripts/audio_cue_sheet.py`)** — Export beat-aligned Markdown or CSV foley/ambience sheets (plus lightweight Web Audio helpers inside `fluidframe.js`).
5. **Automated Motion Linter (`scripts/motion_audit.py`)** — Scan HTML/CSS/JS/TS/Python files to spot `linear` motion tells, zero-stagger blocks, pure-black shadows, and missing camera depth.
6. **Self-Test Suite (`scripts/verify_all.py`)** — Verify math invariants, positive/negative validator cases, cue generation, and linter rules in under a second.

## Quickstart

Requires **Python 3.10+** (standard library only, zero `pip install`).

```bash
# Run self-tests
python3 scripts/verify_all.py

# Validate a shot plan
python3 scripts/shot_plan_validator.py examples/creature_swim_shot_plan.json

# Bake spring samples for Blender, After Effects, or Remotion
python3 scripts/motion_math.py --mode spring --preset taut --duration 1.2 --fps 60 --format csv

# Export a BPM-aligned audio cue sheet
python3 scripts/audio_cue_sheet.py examples/product_reveal_shot_plan.json --bpm 108

# Lint existing animation code for robotic tells
python3 scripts/motion_audit.py examples/bad_linear_demo.css
```

## Compatible Agents

Follows the portable `SKILL.md` format for **Claude Code**, **Cursor**, **Codex CLI**, **VS Code Copilot**, **Gemini CLI**, and **AntiGem**.

## More Projects

- GitHub: [github.com/Shihab-Miah](https://github.com/Shihab-Miah)
- LinkedIn: [linkedin.com/in/shihab-miah-925781280](https://www.linkedin.com/in/shihab-miah-925781280/)
