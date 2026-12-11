#!/usr/bin/env python3
"""Build the authored fydb++ content bundle and human-readable docs.

Run from the repository root:

    python3 tools/build_authored_content.py

The generated JSON is the reviewable content; this script is the reproducible
source for it. It writes:

- data/poses/authored-poses.json
- data/flows/surya-namaskara-a.json
- data/flows/surya-namaskara-b.json
- data/routines/power-vinyasa.json
- docs/AUTHORED-POSES.md
- docs/POWER-VINYASA.md
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from content import ashtanga, evening_yin, hot26, restorative_spine_chair, variants  # noqa: E402

AUTHORED_AT = "2026-12-10"
LICENSE = "CC-BY-4.0"

ALL_POSES = (
    evening_yin.POSES
    + ashtanga.POSES
    + hot26.POSES
    + restorative_spine_chair.POSES
    + variants.POSES
)


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def flow_a() -> dict:
    return {
        "flowId": "surya-namaskara-a",
        "title": "Surya Namaskara A",
        "estimatedSec": 60,
        "source": "Ashtanga tradition",
        "license": LICENSE,
        "steps": [
            {"poseId": "mountain", "holdSec": 5, "side": "none", "cue": "Stand tall and steady."},
            {"poseId": "upward-salute", "holdSec": 5, "side": "none", "cue": "Inhale and reach up."},
            {"poseId": "standing-forward-bend", "holdSec": 5, "side": "none", "cue": "Exhale and fold."},
            {"poseId": "half-standing-forward-bend", "holdSec": 5, "side": "none", "cue": "Inhale, lengthen the spine."},
            {"poseId": "four-limbed-staff", "holdSec": 5, "side": "none", "cue": "Exhale and lower with control."},
            {"poseId": "upward-facing-dog", "holdSec": 5, "side": "none", "cue": "Inhale and open the chest."},
            {"poseId": "downward-facing-dog", "holdSec": 10, "side": "none", "cue": "Exhale and lengthen the spine."},
            {"poseId": "half-standing-forward-bend", "holdSec": 5, "side": "none", "cue": "Inhale and step forward."},
            {"poseId": "standing-forward-bend", "holdSec": 5, "side": "none", "cue": "Exhale and fold."},
            {"poseId": "upward-salute", "holdSec": 5, "side": "none", "cue": "Inhale and reach up."},
            {"poseId": "mountain", "holdSec": 5, "side": "none", "cue": "Exhale and return to center."},
        ],
    }


def flow_b() -> dict:
    return {
        "flowId": "surya-namaskara-b",
        "title": "Surya Namaskara B",
        "estimatedSec": 90,
        "source": "Ashtanga tradition",
        "license": LICENSE,
        "steps": [
            {"poseId": "mountain", "holdSec": 5, "side": "none", "cue": "Stand tall."},
            {"poseId": "chair", "holdSec": 4, "side": "none", "cue": "Inhale and sit back."},
            {"poseId": "standing-forward-bend", "holdSec": 4, "side": "none", "cue": "Exhale and fold."},
            {"poseId": "half-standing-forward-bend", "holdSec": 4, "side": "none", "cue": "Inhale and lengthen."},
            {"poseId": "four-limbed-staff", "holdSec": 4, "side": "none", "cue": "Exhale and lower."},
            {"poseId": "upward-facing-dog", "holdSec": 4, "side": "none", "cue": "Inhale and open the chest."},
            {"poseId": "downward-facing-dog", "holdSec": 8, "side": "none", "cue": "Exhale and lengthen."},
            {"poseId": "warrior-i", "holdSec": 5, "side": "right", "cue": "Step the right foot forward."},
            {"poseId": "four-limbed-staff", "holdSec": 4, "side": "none", "cue": "Exhale and lower."},
            {"poseId": "upward-facing-dog", "holdSec": 4, "side": "none", "cue": "Inhale and open."},
            {"poseId": "downward-facing-dog", "holdSec": 8, "side": "none", "cue": "Exhale and lengthen."},
            {"poseId": "warrior-i", "holdSec": 5, "side": "left", "cue": "Step the left foot forward."},
            {"poseId": "four-limbed-staff", "holdSec": 4, "side": "none", "cue": "Exhale and lower."},
            {"poseId": "upward-facing-dog", "holdSec": 4, "side": "none", "cue": "Inhale and open."},
            {"poseId": "downward-facing-dog", "holdSec": 8, "side": "none", "cue": "Exhale and lengthen."},
            {"poseId": "half-standing-forward-bend", "holdSec": 4, "side": "none", "cue": "Inhale and step forward."},
            {"poseId": "standing-forward-bend", "holdSec": 4, "side": "none", "cue": "Exhale and fold."},
            {"poseId": "chair", "holdSec": 4, "side": "none", "cue": "Inhale and sit back."},
            {"poseId": "mountain", "holdSec": 3, "side": "none", "cue": "Exhale and return to center."},
        ],
    }


def step(section: str, pose_id: str, hold: int, side: str, cue: str) -> dict:
    return {
        "section": section,
        "poseId": pose_id,
        "holdSec": hold,
        "side": side,
        "cue": cue,
    }


def flow_step(section: str, flow_id: str, hold: int, rounds: int, cue: str) -> dict:
    return {
        "section": section,
        "flowId": flow_id,
        "holdSec": hold,
        "rounds": rounds,
        "side": "none",
        "cue": cue,
    }


def power_vinyasa() -> dict:
    steps = [
        # Centering — 180 sec
        step("Centering", "easy", 60, "none", "Sit tall and let the breath settle."),
        step("Centering", "cat", 30, "none", "Round the spine and soften the belly."),
        step("Centering", "cow", 30, "none", "Arch the spine and open the chest."),
        step("Centering", "downward-facing-dog", 60, "none", "Lengthen the spine and breathe."),
        # Sun Salutations — 600 sec
        flow_step("Sun Salutations", "surya-namaskara-a", 60, 3, "Move through three rounds of Surya A."),
        flow_step("Sun Salutations", "surya-namaskara-b", 90, 2, "Move through two rounds of Surya B."),
        step("Sun Salutations", "standing-forward-bend", 30, "none", "Fold and let the neck soften."),
        step("Sun Salutations", "mountain", 30, "none", "Stand tall and steady the breath."),
        step("Sun Salutations", "upward-salute", 30, "none", "Reach up and lengthen the waist."),
        step("Sun Salutations", "half-standing-forward-bend", 30, "none", "Lengthen the spine halfway down."),
        step("Sun Salutations", "plank", 30, "none", "Press the floor away and hold the line."),
        step("Sun Salutations", "four-limbed-staff", 20, "none", "Lower with control."),
        step("Sun Salutations", "upward-facing-dog", 40, "none", "Open the chest and roll the shoulders back."),
        step("Sun Salutations", "downward-facing-dog", 30, "none", "Exhale and lengthen."),
        # Standing Flow — 600 sec
        step("Standing Flow", "warrior-i", 45, "right", "Root the back foot and square the hips."),
        step("Standing Flow", "warrior-i", 45, "left", "Root the back foot and square the hips."),
        step("Standing Flow", "warrior-ii", 45, "right", "Stack the front knee over the ankle."),
        step("Standing Flow", "warrior-ii", 45, "left", "Stack the front knee over the ankle."),
        step("Standing Flow", "extended-side-angle", 45, "right", "Reach long over the front leg."),
        step("Standing Flow", "extended-side-angle", 45, "left", "Reach long over the front leg."),
        step("Standing Flow", "triangle", 45, "right", "Hinge from the hip and keep the chest open."),
        step("Standing Flow", "triangle", 45, "left", "Hinge from the hip and keep the chest open."),
        step("Standing Flow", "revolved-triangle", 45, "right", "Twist from the waist and keep the spine long."),
        step("Standing Flow", "revolved-triangle", 45, "left", "Twist from the waist and keep the spine long."),
        step("Standing Flow", "pyramid", 30, "right", "Hinge forward with a long spine."),
        step("Standing Flow", "pyramid", 30, "left", "Hinge forward with a long spine."),
        step("Standing Flow", "chair", 30, "none", "Sit back and reach the arms forward."),
        step("Standing Flow", "standing-forward-bend", 30, "none", "Fold and release the neck."),
        step("Standing Flow", "mountain", 30, "none", "Stand tall and breathe."),
        # Balance — 360 sec
        step("Balance", "tree", 45, "right", "Root the standing leg and lengthen the spine."),
        step("Balance", "tree", 45, "left", "Root the standing leg and lengthen the spine."),
        step("Balance", "eagle", 45, "right", "Wrap the arms and legs and steady the gaze."),
        step("Balance", "eagle", 45, "left", "Wrap the arms and legs and steady the gaze."),
        step("Balance", "warrior-iii", 45, "right", "Reach forward and lift the back leg."),
        step("Balance", "warrior-iii", 45, "left", "Reach forward and lift the back leg."),
        step("Balance", "boat", 40, "none", "Lift the chest and keep the spine long."),
        step("Balance", "side-plank", 25, "right", "Stack the hips and reach the top arm up."),
        step("Balance", "side-plank", 25, "left", "Stack the hips and reach the top arm up."),
        # Backbends — 480 sec
        step("Backbends", "cobra", 45, "none", "Press the hands down and lift the chest."),
        step("Backbends", "locust-i", 30, "none", "Lift the chest and legs and reach back."),
        step("Backbends", "bow", 45, "none", "Hold the ankles and kick into the hands."),
        step("Backbends", "bridge", 45, "none", "Press the feet down and lift the hips."),
        step("Backbends", "wheel", 30, "none", "Press into the hands and feet and open the chest."),
        step("Backbends", "childs", 60, "none", "Rest the hips on the heels and breathe."),
        step("Backbends", "downward-facing-dog", 45, "none", "Lengthen the spine and soften the neck."),
        step("Backbends", "cat", 30, "none", "Round the spine and exhale."),
        step("Backbends", "cow", 30, "none", "Arch the spine and inhale."),
        step("Backbends", "sphinx", 60, "none", "Press the forearms down and lift the chest."),
        step("Backbends", "seal", 60, "none", "Walk the hands forward and open the chest."),
        # Seated & Twists — 300 sec
        step("Seated & Twists", "staff", 20, "none", "Sit tall and lengthen the spine."),
        step("Seated & Twists", "head-to-knee", 40, "right", "Fold over the right leg with a long spine."),
        step("Seated & Twists", "head-to-knee", 40, "left", "Fold over the left leg with a long spine."),
        step("Seated & Twists", "sage-marichis-i", 25, "right", "Twist and keep the spine long."),
        step("Seated & Twists", "sage-marichis-i", 25, "left", "Twist and keep the spine long."),
        step("Seated & Twists", "seated-twist", 30, "right", "Rotate from the waist and keep the chest open."),
        step("Seated & Twists", "seated-twist", 30, "left", "Rotate from the waist and keep the chest open."),
        step("Seated & Twists", "boat", 30, "none", "Lift the chest and hold the line."),
        step("Seated & Twists", "half-pigeon", 30, "right", "Square the hips and breathe."),
        step("Seated & Twists", "half-pigeon", 30, "left", "Square the hips and breathe."),
        # Cool-down — 180 sec
        step("Cool-down", "childs", 60, "none", "Rest and breathe into the back."),
        step("Cool-down", "corpse", 120, "none", "Let the whole body settle."),
    ]

    return {
        "routineId": "power-vinyasa",
        "title": "Power Vinyasa",
        "minutes": 45,
        "level": "intermediate",
        "intent": ["strength", "mobility", "cardio"],
        "provenance": {
            "source": "Original fydb++ composition",
            "sourceRefs": [f"fydb:authored:{AUTHORED_AT}", "tradition:vinyasa-flow"],
            "license": LICENSE,
            "changes": "Original 45-minute sequence; original cue text; no third-party flow reproduced.",
            "isExactPublishedSequence": False,
        },
        "evidence": {
            "level": "direct",
            "scienceCitationIDs": [
                "vinyasaAcuteCrossover2023",
                "vinyasaSleepPilot2026",
                "pina2021VinyasaAcute",
            ],
            "safetyCitationIDs": ["yogaAdverseEventsReview2013"],
            "note": (
                "Evidence is for vinyasa-style practice generally, not for this "
                "exact sequence. The routine is an original composition; it is "
                "not an Ashtanga or Bikram sequence."
            ),
        },
        "steps": steps,
    }


def authored_doc(poses: list[dict]) -> str:
    by_group = [
        ("Evening Yin", evening_yin.POSES),
        ("Ashtanga Primary Series", ashtanga.POSES),
        ("Hot 26", hot26.POSES),
        ("Restorative Sleep", restorative_spine_chair.POSES[:2]),
        ("Spine & Breath Reset", restorative_spine_chair.POSES[2:6]),
        ("Chair Yoga", restorative_spine_chair.POSES[6:]),
        ("Variations", variants.POSES),
    ]
    lines = [
        "# Authored pose records",
        "",
        f"Status: authored {AUTHORED_AT}. This file is generated by "
        "`tools/build_authored_content.py`.",
        "",
        "These records close the first-pass coverage gaps in "
        "[POSE-COVERAGE.md](POSE-COVERAGE.md): **39 missing poses** and **10 "
        "variations**. The machine-readable source is "
        "[`data/poses/authored-poses.json`](../data/poses/authored-poses.json).",
        "",
        "## What is here",
        "",
        "| Group | Records |",
        "|---|---:|",
    ]
    for title, records in by_group:
        lines.append(f"| {title} | {len(records)} |")
    lines += [
        f"| **Total** | **{len(poses)}** |",
        "",
        "Every record is an original fydb++ description, cue set, classification, "
        "and reviewed low-confidence muscle annotation. No Open Yoga Poses prose is copied. "
        "These records are licensed **CC BY 4.0** as original fydb++ content; the "
        "combined database is distributed as **CC BY-SA 4.0** because it also "
        "contains OYP-derived content.",
        "",
        "## Record index",
        "",
        "| Pose ID | Name | Sanskrit | Body | Patterns | Direct muscles | Hold | Variant of | Safety flags |",
        "|---|---|---|---|---|---|---:|---|---|",
    ]
    for p in poses:
        src = p["source"]
        cls = p["classification"]
        ann = p["annotation"]
        lines.append(
            "| `{id}` | {name} | {sanskrit} | {body} | {patterns} | {muscles} | {hold} | {variant} | {safety} |".format(
                id=p["poseId"],
                name=src["name"],
                sanskrit=src["sanskrit"] or "—",
                body=cls["bodyPosition"],
                patterns=", ".join(cls["movementPatterns"]),
                muscles=", ".join(ann["directMuscles"]),
                hold=src["defaultHoldSec"],
                variant=f"`{p['variantOf']}`" if p.get("variantOf") else "—",
                safety=", ".join(ann["safetyFlags"]) or "—",
            )
        )

    lines += [
        "",
        "## Per-record detail",
        "",
    ]
    for p in poses:
        src = p["source"]
        cls = p["classification"]
        ann = p["annotation"]
        lines += [
            f"### `{p['poseId']}` — {src['name']}",
            "",
            f"- **Sanskrit:** {src['sanskrit'] or '—'}",
            f"- **Category / body:** {src['category']} / {cls['bodyPosition']}",
            f"- **Movement:** {', '.join(cls['movementPatterns'])}",
            f"- **Plane / symmetry / intensity:** {cls['plane']} / {cls['symmetry']} / {cls['intensity']}",
            f"- **Direct / indirect / stabilizers:** {', '.join(ann['directMuscles'])} / {', '.join(ann['indirectMuscles'])} / {', '.join(ann['stabilizers'])}",
            f"- **Default hold:** {src['defaultHoldSec']} s",
            f"- **Safety flags:** {', '.join(ann['safetyFlags']) or '—'}",
            f"- **Variant of:** {p.get('variantOf', '—')}",
            f"- **Description:** {src['description']}",
            f"- **Cues:** {'; '.join(src['alignmentCues'])}",
            "- **Media:** attached at build time from `media/manifest.json` "
            "(Wikimedia photo, or a labeled representative photo of the closest base pose).",
            "",
        ]

    lines += [
        "## Taxonomy extensions",
        "",
        "These movement-pattern IDs extend the v0.1 list in `PLAN.md` because the",
        "authored records need them. They are part of the movement ontology, not",
        "free-text tags.",
        "",
        "- `hip_flexion` — seated lifts, standing leg lifts, and sit-ups.",
        "- `hip_external_rotation` / `hip_internal_rotation` — reserved for lotus and",
        "  bound poses; use `hip_opening` when rotation is not the primary intent.",
        "- `core` — seated balance and arm-balance work where the abdominal wall is",
        "  the primary stabilizer.",
        "- `shoulder_elevation` / `shoulder_depression` — shrugs and shoulder release.",
        "- `neck_flexion` / `neck_extension` / `neck_rotation` /",
        "  `neck_lateral_flexion` — neck releases and chair warm-ups.",
        "",
        "## Review and media status",
        "",
        "- Authored cues and classifications are `reviewStatus: reviewed` by "
        "owner attestation (2026-12-10); see `REVIEWS.json`.",
        "- Media is attached at build time from `media/manifest.json`; the "
        "generated database records the approved asset and any representative flag.",
        "- Muscle annotations are low-confidence, non-EMG estimates and carry no "
        "evidence citations.",
        "- Traditional pose shapes are not claimed as fydb++ inventions; the "
        "provenance block names the tradition where applicable.",
        "",
        "## Validation",
        "",
        "```sh",
        "python3 tools/validate_authored_content.py",
        "```",
        "",
    ]
    return "\n".join(lines)


def power_doc(routine: dict) -> str:
    section_seconds: dict[str, int] = {}
    for s in routine["steps"]:
        total = s["holdSec"] * s.get("rounds", 1)
        section_seconds[s["section"]] = section_seconds.get(s["section"], 0) + total

    lines = [
        "# Power Vinyasa — 45 minutes",
        "",
        f"Status: authored {AUTHORED_AT}. This file is generated by "
        "`tools/build_authored_content.py`.",
        "",
        "An original intermediate vinyasa flow built from public-domain pose "
        "shapes. It is **not** an Ashtanga or Bikram sequence. The routine uses "
        "explicit holds, sides, and two composite flow records so the app can "
        "expand it deterministically.",
        "",
        "## At a glance",
        "",
        "| Field | Value |",
        "|---|---|",
        "| Routine ID | `power-vinyasa` |",
        "| Duration | 45 minutes (2,700 seconds) |",
        "| Level | Intermediate |",
        "| Intent | Strength, mobility, cardio |",
        "| Evidence | Vinyasa-style evidence only; not this exact sequence |",
        "| Source | Original fydb++ composition |",
        "| License | CC BY 4.0 routine record; combined database CC BY-SA 4.0 |",
        "",
        "## Timing",
        "",
        "| Section | Seconds | Minutes |",
        "|---|---:|---:|",
    ]
    for section, seconds in section_seconds.items():
        lines.append(f"| {section} | {seconds} | {seconds / 60:g} |")
    lines += [
        f"| **Total** | **{sum(section_seconds.values())}** | **{sum(section_seconds.values()) / 60:g}** |",
        "",
        "## Sequence",
        "",
        "`Flow` rows expand to the linked `data/flows/` record. `holdSec` on a "
        "flow row is per round; total time is `holdSec × rounds`.",
        "",
        "| Section | Pose / flow | Hold (s) | Rounds | Side | Cue |",
        "|---|---|---:|---:|---|---|",
    ]
    for s in routine["steps"]:
        ref = f"`{s['poseId']}`" if "poseId" in s else f"flow `{s['flowId']}`"
        lines.append(
            f"| {s['section']} | {ref} | {s['holdSec']} | {s.get('rounds', 1)} | {s['side']} | {s['cue']} |"
        )

    lines += [
        "",
        "## Flows",
        "",
        "- [`data/flows/surya-namaskara-a.json`](../data/flows/surya-namaskara-a.json) "
        "— 11 positions, 60 seconds per round.",
        "- [`data/flows/surya-namaskara-b.json`](../data/flows/surya-namaskara-b.json) "
        "— 19 positions, 90 seconds per round.",
        "",
        "Every pose in both flows and in the routine must exist in the Open Yoga "
        "Poses import or in `data/poses/authored-poses.json`.",
        "",
        "## Safety",
        "",
        "- Intermediate practice: offer modifications for wrists, knees, low "
        "back, and shoulders.",
        "- Inversions are not required. Wheel is optional; bridge is the "
        "alternative.",
        "- Stop for sharp pain, dizziness, or shortness of breath.",
        "- The evidence pool supports vinyasa-style practice generally, not a "
        "claim that this exact 45-minute sequence treats any condition.",
        "",
        "## Provenance and licensing",
        "",
        "- Sequence and cue text: original fydb++ composition, CC BY 4.0.",
        "- Pose shapes: traditional/public-domain; no third-party flow, dialogue, "
        "or media copied.",
        "- Evidence IDs: `vinyasaAcuteCrossover2023`, `vinyasaSleepPilot2026`, "
        "`pina2021VinyasaAcute`; safety: `yogaAdverseEventsReview2013`.",
        "- Combined database: CC BY-SA 4.0.",
        "",
        "## Validation",
        "",
        "```sh",
        "python3 tools/validate_authored_content.py",
        "```",
        "",
    ]
    return "\n".join(lines)


def data_readme() -> str:
    return """# Data

This directory holds the first-party authored content, the eight routine
records, the composite flows, and the pinned Open Yoga Poses snapshot.

## Files

- `poses/authored-poses.json` — 39 missing pose records plus 10 variations,
  keyed by `poseId`. Generated by `tools/build_authored_content.py`.
- `routines/*.json` — all eight full-length routines. `power-vinyasa.json` is
  generated by `tools/build_authored_content.py`; the other seven are generated
  by `tools/build_routines.py`.
- `flows/surya-namaskara-a.json` — 11-position Ashtanga A flow.
- `flows/surya-namaskara-b.json` — 19-position Ashtanga B flow.
- `flows/surya-namaskar-classical.json` — 12-position classical Surya Namaskar
  flow used by Sunrise Salute.
- `upstream/open-yoga-poses/catalog.json` — pinned OYP snapshot (291 poses,
  commit `36b699f`, CC BY-SA 4.0). See
  `upstream/open-yoga-poses/SOURCE.json`.

## Conventions

- `poseId` is a stable lowercase hyphenated slug.
- A routine step has either `poseId` or `flowId`.
- `holdSec` is seconds. For a flow step, it is seconds per round; total time is
  `holdSec × rounds`.
- `side` is `none`, `right`, or `left`.
- A variation record adds `variantOf` and `variantNote`; the base record remains
  the canonical shape.
- Source authored records keep the `no-media` placeholder; the generated database attaches the approved asset from `media/manifest.json`.
- Authored records are `license: CC-BY-4.0`. The combined database is
  `CC-BY-SA-4.0` because it contains Open Yoga Poses-derived content.
- Localized names and instructions are keyed by BCP-47 locale; see
  `translations/locale-manifest.json` and `docs/MULTILINGUAL.md`.

## Regenerate

```sh
python3 tools/build_authored_content.py
python3 tools/build_routines.py
```

## Validate

```sh
python3 tools/validate_authored_content.py
```

The validator uses the vendored OYP snapshot by default. Pass
`--oyp-catalog` to validate against a different pinned checkout.
"""


def main() -> None:
    poses = ALL_POSES
    ids = [p["poseId"] for p in poses]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate authored pose IDs")
    if len(poses) != 49:
        raise SystemExit(f"expected 49 authored records, got {len(poses)}")

    bundle = {
        "metadata": {
            "schemaVersion": "0.1.0",
            "authoredAt": AUTHORED_AT,
            "license": LICENSE,
            "databaseLicense": "CC-BY-SA-4.0",
            "note": (
                "Authored fydb++ pose records and variations. These are original "
                "descriptions, cues, classifications, and reviewed low-confidence "
                "annotations; they are not copied from Open Yoga Poses. The combined database is "
                "CC BY-SA 4.0 because it also contains OYP-derived content."
            ),
            "counts": {
                "poses": len(poses),
                "missingPoseRecords": 39,
                "variations": 10,
            },
            "localization": {
                "defaultLocale": "en",
                "supportedLocales": [
                    "en", "es", "de", "zh-Hans", "zh-Hant",
                    "pt-BR", "fr", "ja", "ko", "hi", "ar", "he",
                    "ru", "nl", "it",
                ],
                "fallbackPolicy": "locale -> base language -> en",
                "status": "schema-ready; translations pending",
            },
        },
        "poses": {p["poseId"]: p for p in poses},
    }

    write_json(ROOT / "data/poses/authored-poses.json", bundle)
    write_json(ROOT / "data/flows/surya-namaskara-a.json", flow_a())
    write_json(ROOT / "data/flows/surya-namaskara-b.json", flow_b())
    routine = power_vinyasa()
    write_json(ROOT / "data/routines/power-vinyasa.json", routine)

    (ROOT / "docs/AUTHORED-POSES.md").write_text(authored_doc(poses))
    (ROOT / "docs/POWER-VINYASA.md").write_text(power_doc(routine))
    (ROOT / "data/README.md").write_text(data_readme())

    total = sum(s["holdSec"] * s.get("rounds", 1) for s in routine["steps"])
    print(f"wrote {len(poses)} authored pose records")
    print(f"wrote Power Vinyasa: {len(routine['steps'])} steps, {total} seconds")
    if total != 2700:
        raise SystemExit(f"Power Vinyasa total is {total}, expected 2700")


if __name__ == "__main__":
    main()
