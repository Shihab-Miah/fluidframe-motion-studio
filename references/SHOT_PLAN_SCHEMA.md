# `shot_plan.json` Schema Reference

Every FluidFrame animation begins with a validated JSON plan checked by `scripts/shot_plan_validator.py`.

```json
{
  "project": {
    "title": "string (required)",
    "aspect": "16:9 | 9:16 | 1:1 | 4:5",
    "fps": "24 | 25 | 30 | 50 | 60 | 120",
    "duration_sec": 4.2,
    "medium": "HTML/CSS | Canvas | SVG | Three.js | Remotion | Python"
  },
  "lighting": {
    "key_angle_deg": 225,
    "shadow_tint_hex": "#162229",
    "grain_pct": 2.5,
    "vignette_pct": 30
  },
  "safe_zones": {
    "respect_vertical_ui": true
  },
  "audio": {
    "bpm": 108,
    "ambience": "Subtle room tone or scene bed"
  },
  "layers": [
    { "name": "background", "parallax": 0.72 },
    { "name": "subject", "parallax": 1.0 },
    { "name": "foreground", "parallax": 1.48 }
  ],
  "shots": [
    {
      "id": "s1_intro",
      "start_sec": 0.0,
      "end_sec": 1.4,
      "motion_kind": "organic | ui | spinner | gear | clock | conveyor | ticker",
      "action": "Concrete description of what moves, direction, and secondary follow-through",
      "easing": "spring:silky | cubic-bezier(0.14, 1.0, 0.28, 1.0)",
      "group_count": 4,
      "stagger_ms": 50,
      "camera": { "zoom_start": 1.0, "zoom_end": 1.08, "pan": [0, -12] },
      "sound_cue": "Soft filtered whoosh + low thud",
      "sound_category": "foley | ui | impact | music | ambience"
    }
  ]
}
```

Validation blocks:
- Missing project metadata or invalid aspect/FPS
- Pure black shadow tints (`#000`, `#000000`, `black`)
- Fewer than 2 depth layers
- `linear` easing on `organic` or `ui` motion (only mechanical loops may be linear)
- `group_count > 1` without `stagger_ms`
- Locked camera across all shots (zero zoom or pan change anywhere)
