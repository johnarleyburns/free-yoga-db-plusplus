#!/usr/bin/env python3
"""Validate the generated fydb++ preview database."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = ROOT / "generated/free-yoga-db-plusplus.preview.json"

MUSCLES = {
    "abdominals", "abductors", "adductors", "biceps", "calves", "chest",
    "forearms", "glutes", "hamstrings", "lats", "lower_back", "middle_back",
    "neck", "quadriceps", "shoulders", "traps", "triceps", "tibialis",
    "rotator_cuff", "hip_flexors",
}
BODY_POSITIONS = {
    "standing", "seated", "supine", "prone", "kneeling", "floor", "inverted",
    "arm_balance", "chair", "transition", "breath",
}
SAFETY_FLAGS = {
    "wrist_load", "knee_tracking", "neck_extension", "inversion", "heat",
    "balance_risk", "pregnancy_caution", "osteoporosis_caution",
    "recent_surgery_caution",
}
LOCALES = {
    "en", "es", "de", "zh-Hans", "zh-Hant", "pt-BR", "fr", "ja", "ko",
    "hi", "ar", "he", "ru", "nl", "it",
}


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    db = json.loads(path.read_text())
    errors: list[str] = []
    warnings: list[str] = []

    def err(msg: str) -> None:
        errors.append(msg)

    poses = db.get("poses", {})
    flows = db.get("flows", {})
    routines = db.get("routines", {})
    evidence = db.get("evidence", {}).get("references", {})
    muscles = set(db.get("muscleOntology", []))
    patterns = set(db.get("movementPatterns", []))
    metadata = db.get("metadata", {})
    counts = metadata.get("counts", {})

    if len(poses) != 340:
        err(f"expected 340 poses, found {len(poses)}")
    if len(routines) != 8:
        err(f"expected 8 routines, found {len(routines)}")
    if len(flows) != 3:
        err(f"expected 3 flows, found {len(flows)}")
    if counts.get("poses") != len(poses):
        err("metadata.counts.poses mismatch")
    if counts.get("routines") != len(routines):
        err("metadata.counts.routines mismatch")
    if counts.get("flows") != len(flows):
        err("metadata.counts.flows mismatch")

    for pid, pose in poses.items():
        if pose.get("poseId") != pid:
            err(f"{pid}: poseId/key mismatch")
        src = pose.get("source", {})
        cls = pose.get("classification", {})
        ann = pose.get("annotation", {})
        for field in ("name", "description", "license", "sourceRefs"):
            if not src.get(field):
                err(f"{pid}: missing source.{field}")
        if src.get("license") not in {"CC-BY-4.0", "CC-BY-SA-4.0"}:
            err(f"{pid}: unexpected license {src.get('license')!r}")
        refs = src.get("sourceRefs", [])
        if src.get("license") == "CC-BY-SA-4.0":
            if not any(r.startswith("open-yoga-poses:") for r in refs):
                err(f"{pid}: OYP license but no OYP sourceRef")
        if src.get("license") == "CC-BY-4.0":
            if not any(r.startswith("fydb:authored:") for r in refs):
                err(f"{pid}: authored license but no authored sourceRef")
        if cls.get("bodyPosition") not in BODY_POSITIONS:
            err(f"{pid}: invalid bodyPosition {cls.get('bodyPosition')!r}")
        for pattern in cls.get("movementPatterns", []):
            if pattern not in patterns:
                err(f"{pid}: unknown movement pattern {pattern!r}")
        for group in ("directMuscles", "indirectMuscles", "stabilizers"):
            for muscle in ann.get(group, []):
                if muscle not in muscles:
                    err(f"{pid}: unknown {group} muscle {muscle!r}")
        for flag in ann.get("safetyFlags", []):
            if flag not in SAFETY_FLAGS:
                err(f"{pid}: unknown safety flag {flag!r}")
        if pose.get("media", {}).get("status") not in {"no-media", "queued", "approved"}:
            err(f"{pid}: invalid media.status")

    for fid, flow in flows.items():
        if flow.get("flowId") != fid:
            err(f"{fid}: flowId/key mismatch")
        total = 0
        for i, step in enumerate(flow.get("steps", []), 1):
            if step.get("poseId") not in poses:
                err(f"{fid} step {i}: missing pose {step.get('poseId')!r}")
            total += step.get("holdSec", 0)
        if total != flow.get("estimatedSec"):
            err(f"{fid}: estimatedSec {flow.get('estimatedSec')} != {total}")

    for rid, routine in routines.items():
        if routine.get("routineId") != rid:
            err(f"{rid}: routineId/key mismatch")
        total = 0
        for i, step in enumerate(routine.get("steps", []), 1):
            if "poseId" in step and step["poseId"] not in poses:
                err(f"{rid} step {i}: missing pose {step['poseId']!r}")
            if "flowId" in step and step["flowId"] not in flows:
                err(f"{rid} step {i}: missing flow {step['flowId']!r}")
            if not step.get("section") or not step.get("cue"):
                err(f"{rid} step {i}: missing section/cue")
            total += step.get("holdSec", 0) * step.get("rounds", 1)
        if total != routine.get("minutes", 0) * 60:
            err(f"{rid}: total {total}s != {routine.get('minutes', 0)} min")
        for citation in routine.get("evidence", {}).get("scienceCitationIDs", []):
            if citation not in evidence:
                err(f"{rid}: missing science citation {citation!r}")
        for citation in routine.get("evidence", {}).get("safetyCitationIDs", []):
            if citation not in evidence:
                err(f"{rid}: missing safety citation {citation!r}")

    loc = metadata.get("localization", {})
    if loc.get("defaultLocale") != "en":
        err("localization.defaultLocale must be en")
    if set(loc.get("supportedLocales", [])) != LOCALES:
        err("localization.supportedLocales mismatch")
    if loc.get("fallbackPolicy") != "locale -> base language -> en":
        err("localization.fallbackPolicy mismatch")

    reviews_path = ROOT / "REVIEWS.json"
    if not reviews_path.is_file():
        err("REVIEWS.json missing")
    else:
        reviews = json.loads(reviews_path.read_text())
        for area in ("legal", "translation", "safety", "media"):
            entry = reviews.get("reviews", {}).get(area, {})
            if entry.get("status") != "complete":
                err(f"REVIEWS.json: {area} review is not complete")
            if not entry.get("date"):
                err(f"REVIEWS.json: {area} review has no date")

    print(f"Database: {path}")
    print(f"Poses: {len(poses)} (OYP: {sum(1 for p in poses.values() if p['source']['license']=='CC-BY-SA-4.0')}, authored: {sum(1 for p in poses.values() if p['source']['license']=='CC-BY-4.0')})")
    print(f"Routines: {len(routines)}; flows: {len(flows)}; evidence: {len(evidence)}")
    print(f"Locales: {len(LOCALES)}")
    for rid, routine in sorted(routines.items()):
        total = sum(s['holdSec'] * s.get('rounds', 1) for s in routine['steps'])
        print(f"  {rid}: {routine['minutes']} min / {total}s")
    if warnings:
        for w in warnings:
            print(f"WARN: {w}")
    if errors:
        print("\nERRORS:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        raise SystemExit(1)
    print("OK")


if __name__ == "__main__":
    main()
