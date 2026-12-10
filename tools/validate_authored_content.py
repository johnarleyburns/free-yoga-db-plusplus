#!/usr/bin/env python3
"""Validate the authored fydb++ content bundle.

Usage:

    python3 tools/validate_authored_content.py

The validator uses the vendored OYP snapshot by default. Pass
`--oyp-catalog` to validate against a different pinned checkout.

Exit code 0 means every checked reference resolved and every routine totals its
declared minutes.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MUSCLES = {
    "abdominals",
    "abductors",
    "adductors",
    "biceps",
    "calves",
    "chest",
    "forearms",
    "glutes",
    "hamstrings",
    "lats",
    "lower_back",
    "middle_back",
    "neck",
    "quadriceps",
    "shoulders",
    "traps",
    "triceps",
    "tibialis",
    "rotator_cuff",
    "hip_flexors",
}

PATTERNS = {
    "squat",
    "lunge",
    "hip_hinge",
    "horizontal_push",
    "vertical_push",
    "horizontal_pull",
    "vertical_pull",
    "shoulder_flexion",
    "shoulder_extension",
    "shoulder_abduction",
    "shoulder_external_rotation",
    "shoulder_internal_rotation",
    "elbow_flexion",
    "elbow_extension",
    "hip_abduction",
    "hip_adduction",
    "hip_extension",
    "hip_flexion",
    "knee_extension",
    "knee_flexion",
    "ankle_dorsiflexion",
    "ankle_plantarflexion",
    "spinal_flexion",
    "spinal_extension",
    "spinal_rotation",
    "lateral_flexion",
    "forward_fold",
    "backbend",
    "twist",
    "side_bend",
    "hip_opening",
    "shoulder_opening",
    "balance",
    "inversion",
    "arm_balance",
    "breathwork",
    "rest",
    "transition",
    # Authored taxonomy extensions documented in docs/AUTHORED-POSES.md.
    "core",
    "shoulder_elevation",
    "shoulder_depression",
    "neck_flexion",
    "neck_extension",
    "neck_rotation",
    "neck_lateral_flexion",
}

BODY_POSITIONS = {
    "standing",
    "seated",
    "supine",
    "prone",
    "kneeling",
    "inverted",
    "arm_balance",
    "chair",
    "transition",
    "breath",
}

SAFETY_FLAGS = {
    "wrist_load",
    "knee_tracking",
    "neck_extension",
    "inversion",
    "heat",
    "balance_risk",
    "pregnancy_caution",
    "osteoporosis_caution",
    "recent_surgery_caution",
}

SIDES = {"none", "right", "left"}

LOCALES = {
    "en",
    "es",
    "de",
    "zh-Hans",
    "zh-Hant",
    "pt-BR",
    "fr",
    "ja",
    "ko",
    "hi",
    "ar",
    "he",
    "ru",
    "nl",
    "it",
}

REVIEW_STATUSES = {"reviewed", "provisional", "machineTranslated", "unresolved"}

EVIDENCE_IDS = {
    "suryaNamaskarSystematicReview2026",
    "stec2023SuryaStress",
    "suryaNamaskarRct2025",
    "yinYogaRct2018",
    "hylander2017YinYomi",
    "yinYogaAnxietyRct2024",
    "vinyasaAcuteCrossover2023",
    "vinyasaSleepPilot2026",
    "pina2021VinyasaAcute",
    "bieber2021AshtangaMDD",
    "ashtangaBalancePilot2015",
    "ashtangaBoneRct2015",
    "hotYogaSystematicReview2025",
    "bikramDepressionRct2021",
    "hunter2018BikramHeart",
    "hui2022HotYogaWellbeing",
    "mustian2013YogasSleep",
    "simon2021KundaliniGAD",
    "hofmann2015KundaliniProtocol",
    "yao2023ChairYogaOA",
    "park2017ChairYogaOA",
    "hotYogaAdverseSurvey2016",
    "yogaAdverseEventsReview2013",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text())


def pose_ids_from_oyp(path: Path | None) -> set[str]:
    if not path:
        return set()
    data = load_json(path)
    if isinstance(data, list):
        return {p["id"] for p in data}
    if isinstance(data, dict) and "poses" in data:
        return set(data["poses"])
    raise SystemExit(f"unrecognized OYP catalog shape: {path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    default_catalog = ROOT / "data/upstream/open-yoga-poses/catalog.json"
    parser.add_argument(
        "--oyp-catalog",
        type=Path,
        default=default_catalog if default_catalog.exists() else None,
        help=(
            "Path to Open Yoga Poses catalog.json. Defaults to the vendored "
            "snapshot when present."
        ),
    )
    parser.add_argument(
        "--poses",
        type=Path,
        default=ROOT / "data/poses/authored-poses.json",
    )
    parser.add_argument(
        "--flow",
        type=Path,
        action="append",
        default=None,
        help="Flow JSON; may be repeated. Defaults to data/flows/*.json.",
    )
    parser.add_argument(
        "--routine",
        type=Path,
        action="append",
        default=None,
        help="Routine JSON; may be repeated. Defaults to data/routines/*.json.",
    )
    args = parser.parse_args()

    errors: list[str] = []
    warnings: list[str] = []

    def err(msg: str) -> None:
        errors.append(msg)

    def warn(msg: str) -> None:
        warnings.append(msg)

    oyp_ids = pose_ids_from_oyp(args.oyp_catalog)
    unresolved: set[str] = set()
    bundle = load_json(args.poses)
    poses = bundle.get("poses", bundle)
    if not isinstance(poses, dict):
        raise SystemExit("authored poses file must contain a `poses` object")

    if len(poses) != 49:
        warn(f"expected 49 authored records, found {len(poses)}")

    def check_pose_ref(pid: str, context: str) -> None:
        if pid in poses or pid in oyp_ids:
            return
        if oyp_ids:
            err(f"{context}: pose {pid!r} not found")
        else:
            unresolved.add(pid)

    variant_count = 0
    for pid, p in poses.items():
        if p.get("poseId") != pid:
            err(f"{pid}: poseId does not match key")
        src = p.get("source", {})
        cls = p.get("classification", {})
        ann = p.get("annotation", {})
        for field in ("name", "description", "license", "sourceRefs"):
            if not src.get(field):
                err(f"{pid}: missing source.{field}")
        if not src.get("alignmentCues"):
            err(f"{pid}: missing alignmentCues")
        if src.get("license") not in {"CC-BY-4.0", "CC-BY-SA-4.0"}:
            err(f"{pid}: unexpected source license {src.get('license')!r}")
        if not cls.get("bodyPosition"):
            err(f"{pid}: missing classification.bodyPosition")
        elif cls["bodyPosition"] not in BODY_POSITIONS:
            err(f"{pid}: unknown body position {cls['bodyPosition']!r}")
        if not cls.get("movementPatterns"):
            err(f"{pid}: missing movementPatterns")
        for pattern in cls.get("movementPatterns", []):
            if pattern not in PATTERNS:
                err(f"{pid}: unknown movement pattern {pattern!r}")
        if src.get("defaultHoldSec", 0) <= 0:
            err(f"{pid}: defaultHoldSec must be positive")
        for group in ("directMuscles", "indirectMuscles", "stabilizers"):
            for muscle in ann.get(group, []):
                if muscle not in MUSCLES:
                    err(f"{pid}: unknown {group} muscle {muscle!r}")
        if not ann.get("directMuscles"):
            err(f"{pid}: missing directMuscles")
        if not ann.get("stabilizers"):
            err(f"{pid}: missing stabilizers")
        for flag in ann.get("safetyFlags", []):
            if flag not in SAFETY_FLAGS:
                err(f"{pid}: unknown safety flag {flag!r}")
        if p.get("media", {}).get("status") not in {"no-media", "approved", "queued"}:
            err(f"{pid}: invalid media.status")
        if p.get("variantOf"):
            variant_count += 1
            check_pose_ref(p["variantOf"], f"{pid}: variantOf base")

    if variant_count != 10:
        warn(f"expected 10 variations, found {variant_count}")

    flow_paths = args.flow or sorted((ROOT / "data/flows").glob("*.json"))
    flows: dict[str, dict] = {}
    for path in flow_paths:
        flow = load_json(path)
        fid = flow.get("flowId")
        if not fid:
            err(f"{path}: missing flowId")
            continue
        if fid in flows:
            err(f"{path}: duplicate flowId {fid}")
        flows[fid] = flow
        if not flow.get("steps"):
            err(f"{fid}: no steps")
            continue
        total = 0
        for i, step in enumerate(flow["steps"], 1):
            pid = step.get("poseId")
            if not pid:
                err(f"{fid} step {i}: missing poseId")
            else:
                check_pose_ref(pid, f"{fid} step {i}")
            hold = step.get("holdSec", 0)
            if hold <= 0:
                err(f"{fid} step {i}: holdSec must be positive")
            total += hold
            if step.get("side") not in SIDES:
                err(f"{fid} step {i}: invalid side {step.get('side')!r}")
            if not step.get("cue"):
                err(f"{fid} step {i}: missing cue")
        if flow.get("estimatedSec") != total:
            err(f"{fid}: estimatedSec {flow.get('estimatedSec')} != step total {total}")

    routine_paths = args.routine or sorted((ROOT / "data/routines").glob("*.json"))
    routine_ids: set[str] = set()
    routine_summaries: list[tuple[str, int, int, dict[str, int]]] = []
    for path in routine_paths:
        routine = load_json(path)
        rid = routine.get("routineId")
        if not rid:
            err(f"{path}: missing routineId")
            continue
        if rid in routine_ids:
            err(f"{path}: duplicate routineId {rid}")
        routine_ids.add(rid)
        minutes = routine.get("minutes")
        if not isinstance(minutes, int) or minutes <= 0:
            err(f"{rid}: minutes must be a positive integer")
            continue
        steps = routine.get("steps", [])
        if not steps:
            err(f"{rid}: no steps")
            continue
        total_seconds = 0
        section_seconds: dict[str, int] = {}
        for i, step in enumerate(steps, 1):
            section = step.get("section")
            if not section:
                err(f"{rid} step {i}: missing section")
            if step.get("side") not in SIDES:
                err(f"{rid} step {i}: invalid side {step.get('side')!r}")
            if not step.get("cue"):
                err(f"{rid} step {i}: missing cue")
            hold = step.get("holdSec", 0)
            rounds = step.get("rounds", 1)
            if hold <= 0:
                err(f"{rid} step {i}: holdSec must be positive")
            if not isinstance(rounds, int) or rounds <= 0:
                err(f"{rid} step {i}: rounds must be a positive integer")
            if "poseId" in step:
                check_pose_ref(step["poseId"], f"{rid} step {i}")
            elif "flowId" in step:
                fid = step["flowId"]
                if fid not in flows:
                    err(f"{rid} step {i}: flow {fid!r} not found")
            else:
                err(f"{rid} step {i}: needs poseId or flowId")
            step_seconds = hold * rounds
            total_seconds += step_seconds
            section_seconds[section] = section_seconds.get(section, 0) + step_seconds

        expected_seconds = minutes * 60
        if total_seconds != expected_seconds:
            err(f"{rid}: total {total_seconds}s, expected {expected_seconds}s")
        if rid == "power-vinyasa" and minutes != 45:
            err(f"{rid}: minutes must be 45")

        evidence = routine.get("evidence", {})
        for key in ("scienceCitationIDs", "safetyCitationIDs"):
            ids = evidence.get(key)
            if not isinstance(ids, list) or not ids:
                err(f"{rid}: evidence.{key} must be a non-empty list")
                continue
            for citation in ids:
                if citation not in EVIDENCE_IDS:
                    err(f"{rid}: unknown evidence ID {citation!r}")

        routine_summaries.append((rid, minutes, len(steps), section_seconds))

    manifest_path = ROOT / "translations/locale-manifest.json"
    if not manifest_path.exists():
        err("translations/locale-manifest.json is missing")
    else:
        manifest = load_json(manifest_path)
        if manifest.get("defaultLocale") != "en":
            err("translations: defaultLocale must be en")
        if set(manifest.get("supportedLocales", [])) != LOCALES:
            err("translations: supportedLocales must match the 15 fydb++ locales")
        if manifest.get("fallbackPolicy") != "locale -> base language -> en":
            err("translations: fallbackPolicy must be locale -> base language -> en")
        for locale, rel in manifest.get("catalogs", {}).items():
            if locale not in LOCALES or locale == "en":
                err(f"translations: invalid catalog locale {locale!r}")
                continue
            catalog_path = ROOT / "translations" / rel
            if not catalog_path.exists():
                err(f"translations: catalog {rel!r} is missing")
                continue
            entries = load_json(catalog_path)
            if isinstance(entries, dict):
                entries = entries.get("poses", entries)
            if not isinstance(entries, list):
                err(f"translations: catalog {rel!r} must be a list or a poses map")
                continue
            for entry in entries:
                pid = entry.get("poseId")
                if not pid:
                    err(f"translations {rel}: entry missing poseId")
                    continue
                check_pose_ref(pid, f"translations {rel}")
                if entry.get("locale") != locale:
                    err(f"translations {rel}: locale mismatch for {pid}")
                if not entry.get("preferred"):
                    err(f"translations {rel}: {pid} missing preferred name")
                if entry.get("reviewStatus") not in REVIEW_STATUSES:
                    err(f"translations {rel}: {pid} has invalid reviewStatus")
                if not entry.get("sourceRefs"):
                    err(f"translations {rel}: {pid} missing sourceRefs")

    print(f"Authored poses: {len(poses)} ({variant_count} variations)")
    print(f"Flows: {len(flows)}")
    print(f"Routines: {len(routine_summaries)}")
    print(f"Locales: {len(LOCALES)} (en + {len(LOCALES) - 1} non-English)")
    for rid, minutes, step_count, section_seconds in routine_summaries:
        print(f"  {rid}: {minutes} min, {step_count} steps")
        for section, seconds in section_seconds.items():
            print(f"    {section}: {seconds}s ({seconds / 60:g} min)")
    if oyp_ids:
        print(f"OYP catalog IDs available: {len(oyp_ids)}")
    elif unresolved:
        preview = ", ".join(sorted(unresolved)[:12])
        more = "" if len(unresolved) <= 12 else f" … (+{len(unresolved) - 12} more)"
        print(
            "OYP catalog not supplied; skipped "
            f"{len(unresolved)} OYP-only pose references: {preview}{more}"
        )
    else:
        print("OYP catalog not supplied; no unresolved OYP-only references.")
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
