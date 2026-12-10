#!/usr/bin/env python3
"""Validate translation catalogs and their merged generated records."""

from __future__ import annotations

import json
import sys
import unicodedata
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_translations import ROOT, load_catalogs, supported_locales

GENERATED = ROOT / "generated/free-yoga-db-plusplus.preview.json"
EVIDENCE = ROOT / "translations/evidence.json"
REVIEW_STATUSES = {
    "reviewed",
    "provisional",
    "machineTranslated",
    "unresolved",
    "unreviewed",
    "pending",
}


def _nfc_ok(value: str) -> bool:
    return unicodedata.normalize("NFC", value) == value


def _check_string_list(prefix: str, entry: dict[str, Any], field: str, errors: list[str]) -> None:
    value = entry.get(field)
    if value is None:
        return
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        errors.append(f"{prefix}.{field}: must be an array of strings")
        return
    for item in value:
        if not _nfc_ok(item):
            errors.append(f"{prefix}.{field}: not Unicode NFC")


def _check_review_status(prefix: str, entry: dict[str, Any], errors: list[str]) -> None:
    status = entry.get("reviewStatus")
    if status not in REVIEW_STATUSES:
        errors.append(f"{prefix}.reviewStatus: unknown status {status!r}")


def _check_source_refs(
    prefix: str, entry: dict[str, Any], references: set[str], errors: list[str]
) -> None:
    source_refs = entry.get("sourceRefs")
    if not isinstance(source_refs, list) or not source_refs:
        errors.append(f"{prefix}.sourceRefs: must be a non-empty array")
        return
    for reference in source_refs:
        if not isinstance(reference, str) or not reference:
            errors.append(f"{prefix}.sourceRefs: entries must be non-empty strings")
        elif reference not in references:
            errors.append(f"{prefix}.sourceRefs: unknown reference {reference!r}")


def main() -> None:
    if not GENERATED.is_file():
        raise SystemExit(f"missing generated database: {GENERATED}; run make build first")
    database = json.loads(GENERATED.read_text())
    poses = database.get("poses", {})
    routines = database.get("routines", {})
    locales = set(supported_locales())
    catalogs = load_catalogs()

    if EVIDENCE.is_file():
        evidence = json.loads(EVIDENCE.read_text())
        references = set(evidence.get("references", {}))
    else:
        references = set()

    errors: list[str] = []
    counts = {"names": 0, "instructions": 0, "routines": 0}

    for locale, entries in catalogs["names"].items():
        if locale not in locales:
            errors.append(f"translations/{locale}.json: unsupported locale")
            continue
        for pose_id, entry in entries.items():
            prefix = f"translations/{locale}.json:{pose_id}"
            if pose_id not in poses:
                errors.append(f"{prefix}: unknown poseId")
                continue
            preferred = entry.get("preferred")
            if not isinstance(preferred, str) or not preferred.strip():
                errors.append(f"{prefix}.preferred: must be non-empty")
            elif not _nfc_ok(preferred):
                errors.append(f"{prefix}.preferred: not Unicode NFC")
            aliases = entry.get("aliases")
            if not isinstance(aliases, list) or not all(isinstance(item, str) for item in aliases):
                errors.append(f"{prefix}.aliases: must be an array of strings")
            _check_review_status(prefix, entry, errors)
            _check_source_refs(prefix, entry, references, errors)
            merged = poses[pose_id].get("localizedNames", {}).get(locale)
            if merged != entry:
                errors.append(f"{prefix}: generated record is stale or missing")
            counts["names"] += 1

    for locale, entries in catalogs["instructions"].items():
        if locale not in locales:
            errors.append(f"translations/instructions/{locale}.json: unsupported locale")
            continue
        for pose_id, entry in entries.items():
            prefix = f"translations/instructions/{locale}.json:{pose_id}"
            if pose_id not in poses:
                errors.append(f"{prefix}: unknown poseId")
                continue
            description = entry.get("description")
            if not isinstance(description, str) or not description.strip():
                errors.append(f"{prefix}.description: must be non-empty")
            elif not _nfc_ok(description):
                errors.append(f"{prefix}.description: not Unicode NFC")
            for field in ("alignmentCues", "modifications", "avoidIf"):
                _check_string_list(prefix, entry, field, errors)
            breath = entry.get("breathCue")
            if breath is not None and (not isinstance(breath, str) or not _nfc_ok(breath)):
                errors.append(f"{prefix}.breathCue: must be a NFC string")
            _check_review_status(prefix, entry, errors)
            _check_source_refs(prefix, entry, references, errors)
            if entry.get("avoidIf") and entry.get("reviewStatus") != "reviewed":
                errors.append(f"{prefix}.avoidIf: safety text must be reviewed")
            merged = poses[pose_id].get("localizedInstructions", {}).get(locale)
            if merged != entry:
                errors.append(f"{prefix}: generated record is stale or missing")
            counts["instructions"] += 1

    for locale, entries in catalogs["routines"].items():
        if locale not in locales:
            errors.append(f"translations/routines/{locale}.json: unsupported locale")
            continue
        for routine_id, entry in entries.items():
            prefix = f"translations/routines/{locale}.json:{routine_id}"
            if routine_id not in routines:
                errors.append(f"{prefix}: unknown routineId")
                continue
            title = entry.get("title")
            if not isinstance(title, str) or not title.strip():
                errors.append(f"{prefix}.title: must be non-empty")
            elif not _nfc_ok(title):
                errors.append(f"{prefix}.title: not Unicode NFC")
            summary = entry.get("summary")
            if summary is not None and (not isinstance(summary, str) or not _nfc_ok(summary)):
                errors.append(f"{prefix}.summary: must be a NFC string")
            _check_review_status(prefix, entry, errors)
            _check_source_refs(prefix, entry, references, errors)
            merged = routines[routine_id].get("localizedRoutines", {}).get(locale)
            if merged != entry:
                errors.append(f"{prefix}: generated record is stale or missing")
            counts["routines"] += 1

    print(f"Translation locales: {len(locales)}")
    print(
        "Entries: "
        f"{counts['names']} names, {counts['instructions']} instruction sets, "
        f"{counts['routines']} routine title sets"
    )
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(f"{len(errors)} translation error(s)")
    print("OK")


if __name__ == "__main__":
    main()
