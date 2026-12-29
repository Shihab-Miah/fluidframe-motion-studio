"""Validate a FluidFrame shot_plan.json before generating animation code.

Checks structural completeness, consistent key-light direction, multi-plane parallax
depth separation, camera movement coverage, non-linear organic/UI easing, stagger
spacing, and beat-aligned audio cues.

Part of FluidFrame Motion Studio v1.0.0
Author: Shihab Miah (https://github.com/Shihab-Miah)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, List, Tuple

ALLOWED_ASPECTS = {"9:16", "16:9", "1:1", "4:5"}
ALLOWED_FPS = {24, 25, 30, 50, 60, 120}
ALLOWED_MECHANICAL_HINTS = {"spinner", "clock", "gear", "conveyor", "ticker", "progress-loop"}


def is_linear_easing(value: str) -> bool:
    v = value.strip().lower()
    return v == "linear" or v.replace(" ", "") == "cubic-bezier(0,0,1,1)"


def validate_plan(plan: dict[str, Any]) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    meta = plan.get("project")
    if not isinstance(meta, dict):
        errors.append("Missing 'project' object.")
        return errors, warnings

    title = meta.get("title", "").strip()
    if not title:
        errors.append("'project.title' must be a non-empty string.")

    aspect = meta.get("aspect", "")
    if aspect not in ALLOWED_ASPECTS:
        errors.append(f"'project.aspect' must be one of {sorted(ALLOWED_ASPECTS)}, got '{aspect}'.")

    fps = meta.get("fps")
    if fps not in ALLOWED_FPS:
        errors.append(f"'project.fps' must be one of {sorted(ALLOWED_FPS)}, got '{fps}'.")

    duration = meta.get("duration_sec", 0)
    if not isinstance(duration, (int, float)) or duration <= 0:
        errors.append("'project.duration_sec' must be a positive number.")

    lighting = plan.get("lighting")
    if not isinstance(lighting, dict):
        errors.append("Missing 'lighting' object (single key-light angle & tinted shadow color required).")
    else:
        angle = lighting.get("key_angle_deg")
        if not isinstance(angle, (int, float)) or not (0 <= angle < 360):
            errors.append("'lighting.key_angle_deg' must be a number in [0, 360).")
        shadow_hex = str(lighting.get("shadow_tint_hex", "")).strip().lower()
        if shadow_hex in {"#000", "#000000", "black"}:
            errors.append("'lighting.shadow_tint_hex' should be tinted with the background color, not pure black.")
        elif not shadow_hex.startswith("#"):
            warnings.append("'lighting.shadow_tint_hex' should be a hex color matching the scene mood.")
        grain = lighting.get("grain_pct", 0)
        if isinstance(grain, (int, float)) and grain > 8:
            warnings.append(f"'lighting.grain_pct'={grain}% is heavy; 1.5-4% reads cleanest.")

    layers = plan.get("layers")
    if not isinstance(layers, list) or len(layers) < 2:
        errors.append("'layers' must list at least 2 depth planes (e.g. background + subject).")
    else:
        depths = set()
        for idx, layer in enumerate(layers):
            if not isinstance(layer, dict):
                errors.append(f"layers[{idx}] must be an object.")
                continue
            d = layer.get("parallax")
            if not isinstance(d, (int, float)) or d <= 0:
                errors.append(f"layers[{idx}].parallax must be a positive float.")
            else:
                depths.add(round(float(d), 2))
        if len(depths) < 2:
            warnings.append("All layers share the same parallax multiplier; vary depths (e.g. 0.75, 1.0, 1.45) for real depth.")

    shots = plan.get("shots")
    if not isinstance(shots, list) or not shots:
        errors.append("'shots' must contain at least one timed beat.")
        return errors, warnings

    has_camera_move = False
    for idx, shot in enumerate(shots):
        label = shot.get("id", f"shots[{idx}]")
        t0 = shot.get("start_sec")
        t1 = shot.get("end_sec")
        if not isinstance(t0, (int, float)) or not isinstance(t1, (int, float)) or t1 <= t0:
            errors.append(f"{label}: invalid start_sec/end_sec window ({t0} -> {t1}).")
        elif isinstance(duration, (int, float)) and t1 > duration + 1e-3:
            errors.append(f"{label}: end_sec ({t1}) exceeds project.duration_sec ({duration}).")

        if not str(shot.get("action", "")).strip():
            errors.append(f"{label}: missing 'action' description.")

        easing = str(shot.get("easing", "")).strip()
        kind = str(shot.get("motion_kind", "organic")).strip().lower()
        if not easing:
            errors.append(f"{label}: missing 'easing' curve or spring preset.")
        elif is_linear_easing(easing) and kind not in ALLOWED_MECHANICAL_HINTS:
            errors.append(
                f"{label}: linear easing used for '{kind}' motion. Use an asymmetric bezier/spring "
                f"or set motion_kind to one of {sorted(ALLOWED_MECHANICAL_HINTS)}."
            )

        cam = shot.get("camera")
        if isinstance(cam, dict):
            z0 = cam.get("zoom_start", 1.0)
            z1 = cam.get("zoom_end", 1.0)
            pan = cam.get("pan", [0, 0])
            if z0 != z1 or (isinstance(pan, list) and any(v != 0 for v in pan)):
                has_camera_move = True
            if isinstance(z0, (int, float)) and isinstance(z1, (int, float)) and abs(z1 - z0) > 0.45:
                warnings.append(f"{label}: large zoom swing ({z0}->{z1}) can feel abrupt unless motivated.")
        else:
            warnings.append(f"{label}: no 'camera' block defined.")

        sound = str(shot.get("sound_cue", "")).strip()
        if not sound:
            warnings.append(f"{label}: missing 'sound_cue' (add foley, ambience, or musical hit).")

        if shot.get("group_count", 1) > 1 and not shot.get("stagger_ms"):
            errors.append(f"{label}: group_count > 1 requires non-zero 'stagger_ms' (typically 30-80ms).")

    if not has_camera_move:
        errors.append("Camera is locked across every shot. Add at least one subtle push-in, pull-back, or pan.")

    if aspect == "9:16" and not plan.get("safe_zones", {}).get("respect_vertical_ui", False):
        warnings.append("9:16 shot plan should set safe_zones.respect_vertical_ui=true (clear top 8%, bottom 20%, right buttons).")

    return errors, warnings


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a FluidFrame shot_plan.json file.")
    parser.add_argument("plan_path", type=Path, help="Path to shot_plan.json")
    args = parser.parse_args()

    try:
        data = json.loads(args.plan_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"FAIL: could not parse JSON ({exc})", file=sys.stderr)
        sys.exit(2)

    errors, warnings = validate_plan(data)
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERROR: {e}")

    if errors:
        print(f"\nShot plan FAILED with {len(errors)} error(s) and {len(warnings)} warning(s).")
        sys.exit(1)
    print(f"Shot plan PASSED ({len(warnings)} warning(s)). Ready to build animation.")


if __name__ == "__main__":
    main()
