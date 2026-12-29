"""Generate a beat-synced Markdown and CSV audio cue sheet from shot_plan.json.

Part of FluidFrame Motion Studio v1.0.0
Author: Shihab Miah (https://github.com/Shihab-Miah)
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, List


def snap_to_beat(sec: float, bpm: float | None) -> float:
    if not bpm or bpm <= 0:
        return sec
    beat = 60.0 / bpm
    return round(round(sec / beat) * beat, 3)


def build_cues(plan: dict[str, Any], bpm: float | None = None) -> List[dict[str, Any]]:
    meta = plan.get("project", {})
    fps = int(meta.get("fps", 30))
    cues: List[dict[str, Any]] = []

    amb = str(plan.get("audio", {}).get("ambience", "")).strip()
    if amb:
        cues.append({
            "time_sec": 0.0,
            "beat_aligned_sec": 0.0,
            "frame": 0,
            "shot_id": "BED",
            "category": "ambience",
            "cue": amb,
            "mix_note": "-28 to -22 LUFS under main voice/SFX",
        })

    for idx, shot in enumerate(plan.get("shots", [])):
        t0 = float(shot.get("start_sec", 0.0))
        t_aligned = snap_to_beat(t0, bpm)
        cue = str(shot.get("sound_cue", "")).strip()
        if not cue:
            continue
        cat = str(shot.get("sound_category", "foley")).strip()
        mix = str(shot.get("mix_note", "-18 to -12 dB peak relative to voice")).strip()
        cues.append({
            "time_sec": round(t0, 3),
            "beat_aligned_sec": t_aligned,
            "frame": int(round(t_aligned * fps)),
            "shot_id": str(shot.get("id", f"shot_{idx + 1}")),
            "category": cat,
            "cue": cue,
            "mix_note": mix,
        })

    return cues


def render_markdown(title: str, cues: List[dict[str, Any]], bpm: float | None) -> str:
    lines = [
        f"# Audio Cue Sheet — {title}",
        "",
        f"Beat grid: {'none (raw shot timestamps)' if not bpm else f'{bpm:g} BPM'}",
        "",
        "| Time (s) | Beat-Aligned (s) | Frame | Shot | Category | Sound Cue | Mix Note |",
        "| ---: | ---: | ---: | :--- | :--- | :--- | :--- |",
    ]
    for c in cues:
        lines.append(
            f"| {c['time_sec']:.2f} | {c['beat_aligned_sec']:.2f} | {c['frame']} | "
            f"{c['shot_id']} | {c['category']} | {c['cue']} | {c['mix_note']} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build an audio cue sheet from shot_plan.json.")
    parser.add_argument("plan_path", type=Path)
    parser.add_argument("--bpm", type=float, default=0.0, help="Optional music BPM to snap cues onto")
    parser.add_argument("--format", choices=["md", "csv"], default="md")
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    plan = json.loads(args.plan_path.read_text(encoding="utf-8"))
    bpm = args.bpm if args.bpm > 0 else plan.get("audio", {}).get("bpm")
    cues = build_cues(plan, bpm=float(bpm) if bpm else None)
    title = plan.get("project", {}).get("title", "Untitled")

    if args.format == "csv":
        if args.out:
            with open(args.out, "w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(
                    fh,
                    fieldnames=["time_sec", "beat_aligned_sec", "frame", "shot_id", "category", "cue", "mix_note"],
                )
                writer.writeheader()
                writer.writerows(cues)
        else:
            print("time_sec,beat_aligned_sec,frame,shot_id,category,cue,mix_note")
            for c in cues:
                print(
                    f"{c['time_sec']},{c['beat_aligned_sec']},{c['frame']},"
                    f"{c['shot_id']},{c['category']},\"{c['cue']}\",\"{c['mix_note']}\""
                )
    else:
        md = render_markdown(title, cues, float(bpm) if bpm else None)
        if args.out:
            Path(args.out).write_text(md, encoding="utf-8")
        else:
            print(md)


if __name__ == "__main__":
    main()
