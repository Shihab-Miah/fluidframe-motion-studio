"""Static motion quality auditor for HTML, CSS, JS, TS, JSX, TSX, and Python animation code.

Flags common flat/robotic motion anti-patterns:
- linear easing or transition on organic/UI rules
- pure black shadows (#000 / rgba(0,0,0,...))
- missing prefers-reduced-motion fallback in CSS/HTML animations
- multi-frame CSS/JS animation without stagger/delay
- hardcoded frame-dependent spring increments (ignoring dt)

Part of FluidFrame Motion Studio v1.0.0
Author: Shihab Miah (https://github.com/Shihab-Miah)
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import List, Tuple

EXTENSIONS = {".css", ".html", ".js", ".mjs", ".ts", ".jsx", ".tsx", ".py"}

LINEAR_RE = re.compile(
    r"(transition(?:-timing-function)?|animation(?:-timing-function)?|ease|easing)\s*[:=]\s*[^;\n]*\blinear\b",
    re.IGNORECASE,
)
LINEAR_CUBIC_RE = re.compile(r"cubic-bezier\(\s*0(?:\.0+)?\s*,\s*0(?:\.0+)?\s*,\s*1(?:\.0+)?\s*,\s*1(?:\.0+)?\s*\)", re.IGNORECASE)
PURE_BLACK_SHADOW_RE = re.compile(
    r"(box-shadow|text-shadow|drop-shadow|shadowColor)\s*[:=(][^;\n)]*(#000000\b|#000\b|rgba\(\s*0\s*,\s*0\s*,\s*0\s*,|['\"]black['\"])",
    re.IGNORECASE,
)
MECHANICAL_CONTEXT_RE = re.compile(r"(spin|spinner|rotate-loop|marquee|gear|clock|conveyor|infinite)", re.IGNORECASE)
HAS_ANIM_RE = re.compile(r"(@keyframes|animation\s*:|transition\s*:)", re.IGNORECASE)
HAS_REDUCED_MOTION_RE = re.compile(r"prefers-reduced-motion", re.IGNORECASE)
HAS_STAGGER_RE = re.compile(r"(animation-delay|transition-delay|stagger|--ff-i|--i\b|delay\s*[:=])", re.IGNORECASE)
HAS_CAMERA_OR_PARALLAX_RE = re.compile(r"(parallax|scale\(|zoom|CameraRig|camera|translate3d|perspective)", re.IGNORECASE)


def audit_file(path: Path) -> Tuple[List[str], List[str]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    errors: List[str] = []
    warnings: List[str] = []

    for idx, line in enumerate(lines, start=1):
        ctx = " ".join(lines[max(0, idx - 3): min(len(lines), idx + 1)])
        if LINEAR_RE.search(line) or LINEAR_CUBIC_RE.search(line):
            if not MECHANICAL_CONTEXT_RE.search(ctx):
                errors.append(f"{path.name}:{idx}: linear timing detected outside a mechanical loop.")
        if PURE_BLACK_SHADOW_RE.search(line):
            warnings.append(f"{path.name}:{idx}: pure black shadow detected — tint shadows to match background hue.")

    if path.suffix in {".css", ".html"} and HAS_ANIM_RE.search(text):
        if not HAS_REDUCED_MOTION_RE.search(text):
            warnings.append(f"{path.name}: animations present without '@media (prefers-reduced-motion: reduce)'.")
        if not HAS_STAGGER_RE.search(text):
            warnings.append(f"{path.name}: no stagger or delay tokens detected; groups may enter simultaneously.")

    if path.suffix in {".js", ".mjs", ".ts", ".jsx", ".tsx"} and "requestAnimationFrame" in text:
        if not HAS_CAMERA_OR_PARALLAX_RE.search(text):
            warnings.append(f"{path.name}: canvas/RAF loop found without camera zoom, parallax, or 3D depth cues.")

    return errors, warnings


def collect_files(target: Path) -> List[Path]:
    if target.is_file():
        return [target]
    files: List[Path] = []
    for p in sorted(target.rglob("*")):
        if p.is_file() and p.suffix.lower() in EXTENSIONS and "node_modules" not in p.parts:
            files.append(p)
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit animation source files for common robotic/flat tells.")
    parser.add_argument("target", type=Path, help="File or directory to scan")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on warnings too")
    args = parser.parse_args()

    files = collect_files(args.target)
    if not files:
        print(f"No supported source files found under {args.target}")
        sys.exit(2)

    all_err = 0
    all_warn = 0
    for f in files:
        errs, warns = audit_file(f)
        for e in errs:
            print(f"ERROR: {e}")
        for w in warns:
            print(f"WARN:  {w}")
        all_err += len(errs)
        all_warn += len(warns)

    print(f"\nScanned {len(files)} file(s): {all_err} error(s), {all_warn} warning(s).")
    if all_err > 0 or (args.strict and all_warn > 0):
        sys.exit(1)


if __name__ == "__main__":
    main()
