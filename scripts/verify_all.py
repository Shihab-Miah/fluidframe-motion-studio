"""Self-test suite for FluidFrame Motion Studio v1.0.0.

Author: Shihab Miah (https://github.com/Shihab-Miah)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import audio_cue_sheet
import motion_audit
import motion_math
import shot_plan_validator


def test_math() -> None:
    # Bezier endpoints exact
    ease = motion_math.get_easing("arrival")
    assert ease(0.0) == 0.0 and ease(1.0) == 1.0
    assert 0.5 < ease(0.25) < 1.0, "Arrival ease should accelerate fast then settle softly"

    # Analytical spring matches start, settles at target, frame-rate independent
    p0, _ = motion_math.analytical_spring(0.0, start=0.0, target=100.0)
    assert abs(p0 - 0.0) < 1e-6
    p_end, v_end = motion_math.analytical_spring(3.0, start=0.0, target=100.0, cfg=motion_math.SPRING_PRESETS["taut"])
    assert abs(p_end - 100.0) < 0.05 and abs(v_end) < 0.5

    # Arc-length spline spacing uniform
    spline = motion_math.ArcLengthSpline([(0, 0), (120, 40), (240, -30), (360, 0)])
    assert spline.total_length > 360
    mid = spline.sample_progress(0.5)
    assert 150 < mid[0] < 210

    baked = motion_math.bake_curve("spring", "silky", duration=1.0, fps=30)
    assert len(baked) == 31
    print("PASS test_math")


def test_validator() -> None:
    for sample in ["product_reveal_shot_plan.json", "creature_swim_shot_plan.json"]:
        plan = json.loads((ROOT / "examples" / sample).read_text(encoding="utf-8"))
        errs, warns = shot_plan_validator.validate_plan(plan)
        assert not errs, f"{sample} unexpectedly failed: {errs}"
        print(f"PASS validator({sample}) warnings={len(warns)}")

    # Negative check: linear organic motion + locked camera + pure black shadow must fail
    bad = {
        "project": {"title": "Bad", "aspect": "16:9", "fps": 30, "duration_sec": 2.0},
        "lighting": {"key_angle_deg": 45, "shadow_tint_hex": "#000000"},
        "layers": [{"name": "bg", "parallax": 1.0}],
        "shots": [
            {"id": "s1", "start_sec": 0, "end_sec": 2, "action": "slide", "easing": "linear", "camera": {"zoom_start": 1, "zoom_end": 1}}
        ],
    }
    errs, _ = shot_plan_validator.validate_plan(bad)
    assert len(errs) >= 4, f"Expected >=4 errors on bad plan, got: {errs}"
    print(f"PASS validator(negative) caught {len(errs)} errors")


def test_cues_and_audit() -> None:
    plan = json.loads((ROOT / "examples" / "creature_swim_shot_plan.json").read_text(encoding="utf-8"))
    cues = audio_cue_sheet.build_cues(plan, bpm=96)
    assert len(cues) >= 3
    md = audio_cue_sheet.render_markdown(plan["project"]["title"], cues, 96)
    assert "| Time (s) |" in md

    errs, warns = motion_audit.audit_file(ROOT / "examples" / "bad_linear_demo.css")
    assert len(errs) >= 1 and len(warns) >= 1, f"Expected linter to catch tells, got errs={errs}, warns={warns}"

    clean_errs, _ = motion_audit.audit_file(ROOT / "lib" / "fluidframe-tokens.css")
    assert not clean_errs, f"Own CSS tokens failed audit: {clean_errs}"
    print("PASS test_cues_and_audit")


if __name__ == "__main__":
    test_math()
    test_validator()
    test_cues_and_audit()
    print("\nALL FLUIDFRAME SELF-TESTS PASSED.")
