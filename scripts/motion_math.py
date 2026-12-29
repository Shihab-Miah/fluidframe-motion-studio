"""Pure Python stdlib physics, easing, spline, and kinematic curve toolkit.

Part of FluidFrame Motion Studio v1.0.0
Author: Shihab Miah (https://github.com/Shihab-Miah)
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import dataclass
from typing import Callable, List, Sequence, Tuple


Point2D = Tuple[float, float]


def clamp(value: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if value < lo else (hi if value > hi else value)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def cubic_bezier(p1x: float, p1y: float, p2x: float, p2y: float) -> Callable[[float], float]:
    """Return an easing function solving x(u) = t with Newton-Raphson + bisection fallback."""
    cx = 3.0 * p1x
    bx = 3.0 * (p2x - p1x) - cx
    ax = 1.0 - cx - bx

    cy = 3.0 * p1y
    by = 3.0 * (p2y - p1y) - cy
    ay = 1.0 - cy - by

    def sample_x(u: float) -> float:
        return ((ax * u + bx) * u + cx) * u

    def sample_y(u: float) -> float:
        return ((ay * u + by) * u + cy) * u

    def deriv_x(u: float) -> float:
        return (3.0 * ax * u + 2.0 * bx) * u + cx

    def solve(t: float) -> float:
        if t <= 0.0:
            return 0.0
        if t >= 1.0:
            return 1.0
        u = t
        for _ in range(8):
            err = sample_x(u) - t
            if abs(err) < 1e-7:
                return sample_y(u)
            d = deriv_x(u)
            if abs(d) < 1e-6:
                break
            u -= err / d
        lo, hi = 0.0, 1.0
        u = clamp(u, lo, hi)
        for _ in range(16):
            val = sample_x(u)
            if abs(val - t) < 1e-7:
                break
            if val < t:
                lo = u
            else:
                hi = u
            u = 0.5 * (lo + hi)
        return sample_y(u)

    return solve


EASING_PRESETS: dict[str, Tuple[float, float, float, float]] = {
    "arrival": (0.14, 1.0, 0.28, 1.0),
    "departure": (0.68, 0.0, 0.86, 0.0),
    "glide": (0.62, 0.0, 0.34, 1.0),
    "snap-settle": (0.22, 1.32, 0.44, 1.0),
    "heavy-land": (0.18, 0.92, 0.26, 1.0),
    "gentle-drift": (0.42, 0.0, 0.58, 1.0),
}


def get_easing(name: str) -> Callable[[float], float]:
    key = name.strip().lower()
    if key not in EASING_PRESETS:
        raise ValueError(f"Unknown easing preset '{name}'. Available: {', '.join(sorted(EASING_PRESETS))}")
    return cubic_bezier(*EASING_PRESETS[key])


@dataclass(frozen=True)
class SpringConfig:
    stiffness: float = 190.0
    damping: float = 24.0
    mass: float = 1.0

    @property
    def omega0(self) -> float:
        return math.sqrt(self.stiffness / self.mass)

    @property
    def zeta(self) -> float:
        return self.damping / (2.0 * math.sqrt(self.stiffness * self.mass))


SPRING_PRESETS: dict[str, SpringConfig] = {
    "silky": SpringConfig(stiffness=155.0, damping=25.0, mass=1.0),
    "taut": SpringConfig(stiffness=310.0, damping=28.0, mass=1.0),
    "buoyant": SpringConfig(stiffness=220.0, damping=16.0, mass=1.0),
    "weighted": SpringConfig(stiffness=135.0, damping=22.0, mass=1.6),
    "micro": SpringConfig(stiffness=420.0, damping=34.0, mass=0.9),
}


def analytical_spring(
    t: float,
    start: float = 0.0,
    target: float = 1.0,
    v0: float = 0.0,
    cfg: SpringConfig = SPRING_PRESETS["silky"],
) -> Tuple[float, float]:
    """Exact closed-form damped harmonic oscillator (frame-rate independent).

    Returns (position, velocity) at time t >= 0.
    """
    if t <= 0.0:
        return start, v0
    x0 = start - target
    w0 = cfg.omega0
    zeta = cfg.zeta

    if zeta < 1.0 - 1e-6:
        wd = w0 * math.sqrt(1.0 - zeta * zeta)
        env = math.exp(-zeta * w0 * t)
        a = x0
        b = (v0 + zeta * w0 * x0) / wd
        cos_t = math.cos(wd * t)
        sin_t = math.sin(wd * t)
        disp = env * (a * cos_t + b * sin_t)
        vel = env * (
            (-zeta * w0 * a + wd * b) * cos_t
            + (-zeta * w0 * b - wd * a) * sin_t
        )
    elif zeta > 1.0 + 1e-6:
        root = math.sqrt(zeta * zeta - 1.0)
        r1 = -w0 * (zeta - root)
        r2 = -w0 * (zeta + root)
        c1 = (v0 - r2 * x0) / (r1 - r2)
        c2 = x0 - c1
        e1 = math.exp(r1 * t)
        e2 = math.exp(r2 * t)
        disp = c1 * e1 + c2 * e2
        vel = c1 * r1 * e1 + c2 * r2 * e2
    else:
        env = math.exp(-w0 * t)
        c1 = x0
        c2 = v0 + w0 * x0
        disp = env * (c1 + c2 * t)
        vel = env * (c2 - w0 * (c1 + c2 * t))

    return target + disp, vel


def catmull_rom_point(p0: Point2D, p1: Point2D, p2: Point2D, p3: Point2D, u: float, alpha: float = 0.5) -> Point2D:
    """Centripetal Catmull-Rom interpolation (alpha=0.5 avoids cusps and self-loops)."""

    def tj(ti: float, a: Point2D, b: Point2D) -> float:
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        return ti + max(1e-5, d ** alpha)

    t0 = 0.0
    t1 = tj(t0, p0, p1)
    t2 = tj(t1, p1, p2)
    t3 = tj(t2, p2, p3)
    tt = lerp(t1, t2, clamp(u))

    def blend(a: Point2D, b: Point2D, ta: float, tb: float) -> Point2D:
        w = (tt - ta) / max(1e-6, tb - ta)
        return (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w)

    a1 = blend(p0, p1, t0, t1)
    a2 = blend(p1, p2, t1, t2)
    a3 = blend(p2, p3, t2, t3)
    b1 = blend(a1, a2, t0, t2)
    b2 = blend(a2, a3, t1, t3)
    return blend(b1, b2, t1, t2)


class ArcLengthSpline:
    """Arc-length parameterized spline so speed stays uniform along curved paths."""

    def __init__(self, control_points: Sequence[Point2D], samples_per_seg: int = 24) -> None:
        if len(control_points) < 2:
            raise ValueError("Need at least 2 control points.")
        pts = list(control_points)
        # Pad ends by reflection so tangents remain smooth at endpoints
        first_pad = (2.0 * pts[0][0] - pts[1][0], 2.0 * pts[0][1] - pts[1][1])
        last_pad = (2.0 * pts[-1][0] - pts[-2][0], 2.0 * pts[-1][1] - pts[-2][1])
        padded = [first_pad] + pts + [last_pad]

        self.samples: List[Tuple[float, float, float]] = []
        dist = 0.0
        prev: Point2D | None = None
        for i in range(len(pts) - 1):
            p0, p1, p2, p3 = padded[i], padded[i + 1], padded[i + 2], padded[i + 3]
            start_j = 0 if i == 0 else 1
            for j in range(start_j, samples_per_seg + 1):
                u = j / samples_per_seg
                pt = catmull_rom_point(p0, p1, p2, p3, u)
                if prev is not None:
                    dist += math.hypot(pt[0] - prev[0], pt[1] - prev[1])
                self.samples.append((dist, pt[0], pt[1]))
                prev = pt
        self.total_length = dist

    def sample_distance(self, s: float) -> Point2D:
        if s <= 0.0:
            return (self.samples[0][1], self.samples[0][2])
        if s >= self.total_length:
            return (self.samples[-1][1], self.samples[-1][2])
        lo, hi = 0, len(self.samples) - 1
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if self.samples[mid][0] <= s:
                lo = mid
            else:
                hi = mid
        s0, x0, y0 = self.samples[lo]
        s1, x1, y1 = self.samples[hi]
        f = (s - s0) / max(1e-6, s1 - s0)
        return (lerp(x0, x1, f), lerp(y0, y1, f))

    def sample_progress(self, t: float) -> Point2D:
        return self.sample_distance(clamp(t) * self.total_length)


def bake_curve(
    mode: str,
    preset: str,
    duration: float,
    fps: int,
    start: float = 0.0,
    target: float = 1.0,
) -> List[dict]:
    """Bake frame-by-frame samples suitable for Blender, After Effects, or Remotion."""
    frames = max(1, int(round(duration * fps)))
    rows: List[dict] = []
    if mode == "spring":
        cfg = SPRING_PRESETS[preset]
        for f in range(frames + 1):
            t = f / fps
            val, vel = analytical_spring(t, start=start, target=target, cfg=cfg)
            rows.append({"frame": f, "time": round(t, 4), "value": round(val, 6), "velocity": round(vel, 6)})
    elif mode == "ease":
        fn = get_easing(preset)
        prev_val = start
        for f in range(frames + 1):
            t = f / fps
            p = clamp(t / max(1e-6, duration))
            val = lerp(start, target, fn(p))
            vel = 0.0 if f == 0 else (val - prev_val) * fps
            rows.append({"frame": f, "time": round(t, 4), "value": round(val, 6), "velocity": round(vel, 6)})
            prev_val = val
    else:
        raise ValueError(f"Unsupported mode '{mode}'. Use 'spring' or 'ease'.")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Bake FluidFrame easing/spring curves to JSON or CSV.")
    parser.add_argument("--mode", choices=["spring", "ease"], default="spring")
    parser.add_argument("--preset", default="silky", help="Preset name from SPRING_PRESETS or EASING_PRESETS")
    parser.add_argument("--duration", type=float, default=1.2)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--target", type=float, default=1.0)
    parser.add_argument("--format", choices=["json", "csv"], default="json")
    parser.add_argument("--out", default="", help="Optional output file path")
    args = parser.parse_args()

    rows = bake_curve(args.mode, args.preset, args.duration, args.fps, args.start, args.target)
    if args.format == "csv":
        if args.out:
            with open(args.out, "w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=["frame", "time", "value", "velocity"])
                writer.writeheader()
                writer.writerows(rows)
        else:
            print("frame,time,value,velocity")
            for r in rows:
                print(f"{r['frame']},{r['time']},{r['value']},{r['velocity']}")
    else:
        payload = json.dumps(rows, indent=2)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(payload + "\n")
        else:
            print(payload)


if __name__ == "__main__":
    main()
