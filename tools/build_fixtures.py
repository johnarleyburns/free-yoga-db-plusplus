#!/usr/bin/env python3
"""Generate the cross-language parity fixture from the preview database.

Run deliberately after a data change, review the diff, and commit it. Every
language package asserts against this file so IDs, counts, fallback, totals,
and evidence stay aligned.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "packages/python"))

from fydbpp import Database  # noqa: E402

GENERATED = ROOT / "generated/free-yoga-db-plusplus.preview.json"
FIXTURE = ROOT / "fixtures/parity.json"

POSE_IDS = ["mountain", "warrior-ii", "triangle", "childs", "corpse"]
ROUTINE_IDS = [
    "ashtanga-primary", "chair-yoga", "evening-yin", "hot-26",
    "power-vinyasa", "restorative-sleep", "spine-breath-reset", "sunrise-salute",
]
EVIDENCE_IDS = ["mustian2013YogasSleep", "suryaNamaskarSystematicReview2026", "yao2023ChairYogaOA"]
LOCALES = ["en", "es", "de", "ja"]


def main() -> None:
    db = Database.load(GENERATED)
    fixture = {
        "schemaVersion": "0.1.0",
        "databaseSchemaVersion": db.schema_version,
        "releaseStatus": db.release_status,
        "counts": {
            "poses": len(db.poses),
            "routines": len(db.routines),
            "flows": len(db.flows),
            "evidenceReferences": len(db.evidence_references),
            "media": len(db.media),
        },
        "localeChains": {
            "es-MX": ["es-MX", "es", "en"],
            "zh-TW": ["zh-TW", "zh-Hant", "zh", "en"],
            "en-GB": ["en-GB", "en"],
            "fr-CA": ["fr-CA", "fr", "en"],
        },
        "poses": {},
        "routines": {},
        "evidence": {},
    }
    for pose_id in POSE_IDS:
        pose = db.pose(pose_id)
        fixture["poses"][pose_id] = {
            "preferred": {locale: pose.preferred_name(locale) for locale in LOCALES},
            "aliases": {locale: pose.aliases(locale) for locale in ("es", "ja")},
            "movementPatterns": pose.movement_patterns,
            "directMuscles": pose.direct_muscles,
            "safetyFlags": pose.safety_flags,
        }
    for routine_id in ROUTINE_IDS:
        routine = db.routine(routine_id)
        expanded = routine.expand(db)
        fixture["routines"][routine_id] = {
            "title": {locale: routine.localized_title(locale) for locale in LOCALES},
            "minutes": routine.minutes,
            "totalSec": routine.total_sec,
            "expandedSteps": len(expanded),
            "expandedSec": sum(step.hold_sec for step in expanded),
            "scaledSteps": sum(1 for step in expanded if step.scaled),
        }
    for reference_id in EVIDENCE_IDS:
        reference = db.evidence(reference_id)
        fixture["evidence"][reference_id] = {
            "year": reference["year"],
            "type": reference["type"],
        }
    FIXTURE.parent.mkdir(parents=True, exist_ok=True)
    FIXTURE.write_text(json.dumps(fixture, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {FIXTURE}")
    print(f"poses={len(fixture['poses'])} routines={len(fixture['routines'])}")


if __name__ == "__main__":
    main()
