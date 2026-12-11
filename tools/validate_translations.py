#!/usr/bin/env python3
"""Validate translation catalog completeness and merged generated records.

Every non-English locale declared by the manifest must have a name catalog,
an instruction catalog, and a routine catalog. Each catalog must cover every
pose or routine ID exactly once and be marked reviewed.
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_translations import ROOT, load_catalogs, supported_locales

GENERATED = ROOT / "generated/free-yoga-db-plusplus.preview.json"
EVIDENCE = ROOT / "translations/evidence.json"
MANIFEST = ROOT / "translations/locale-manifest.json"
REVIEW_STATUSES = {
    "reviewed",
    "provisional",
    "machineTranslated",
    "unresolved",
    "unreviewed",
    "pending",
}
CATALOG_KEYS = {
    "names": "catalogs",
    "instructions": "instructionCatalogs",
    "routines": "routineCatalogs",
}


def _coverage_errors(
    label: str, entries: dict[str, Any], expected_ids: set[str], errors: list[str]
) -> None:
    missing = sorted(expected_ids - set(entries))
    extra = sorted(set(entries) - expected_ids)
    if missing:
        errors.append(
            f"{label}: missing {len(missing)} entries (first: {', '.join(missing[:5])})"
        )
    if extra:
        errors.append(
            f"{label}: {len(extra)} unknown entries (first: {', '.join(extra[:5])})"
        )


def _check_manifest(manifest: dict[str, Any], errors: list[str]) -> set[str]:
    """Validate the manifest and return the non-English locales it declares."""
    locales = manifest.get("supportedLocales")
    if not isinstance(locales, list) or not locales:
        errors.append("translations/locale-manifest.json: supportedLocales missing")
        return set()
    if len(set(locales)) != len(locales):
        errors.append("translations/locale-manifest.json: duplicate supportedLocales")
    if manifest.get("defaultLocale") != "en":
        errors.append("translations/locale-manifest.json: defaultLocale must be 'en'")
    if manifest.get("status") != "complete":
        errors.append("translations/locale-manifest.json: status must be 'complete'")
    if manifest.get("fallbackPolicy") != "locale -> base language -> en":
        errors.append("translations/locale-manifest.json: unexpected fallbackPolicy")

    expected = set(locales) - {"en"}
    for kind, key in CATALOG_KEYS.items():
        declared = manifest.get(key)
        if not isinstance(declared, dict):
            errors.append(f"translations/locale-manifest.json: {key} missing")
            continue
        declared_locales = set(declared)
        if declared_locales != expected:
            missing = sorted(expected - declared_locales)
            extra = sorted(declared_locales - expected)
            if missing:
                errors.append(f"translations/locale-manifest.json: {key} missing {missing}")
            if extra:
                errors.append(f"translations/locale-manifest.json: {key} has unknown locales {extra}")
        for locale, relative in declared.items():
            subdir = "" if kind == "names" else f"{kind}/"
            wanted = f"translations/{subdir}{locale}.json"
            path = ROOT / relative
            if relative != wanted:
                errors.append(
                    f"translations/locale-manifest.json: {key}.{locale} "
                    f"must be {wanted}, not {relative}"
                )
            if not path.is_file():
                errors.append(f"translations/locale-manifest.json: missing catalog {relative}")
    return expected


def _nfc_ok(value: str) -> bool:
    return unicodedata.normalize("NFC", value) == value


ASSET_RE = re.compile(r"^(https?://|www\.)", re.I)
ASSET_FILE_RE = re.compile(r"\.(png|jpe?g|gif|webp|svg)$", re.I)


def _is_asset_reference(value: str) -> bool:
    text = value.strip()
    return bool(ASSET_RE.match(text) or ASSET_FILE_RE.search(text))


def _check_string_list(prefix: str, entry: dict[str, Any], field: str, errors: list[str]) -> None:
    value = entry.get(field)
    if value is None:
        return
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        errors.append(f"{prefix}.{field}: must be an array of strings")
        return
    for item in value:
        if not item.strip():
            errors.append(f"{prefix}.{field}: entries must be non-empty")
        elif _is_asset_reference(item):
            errors.append(f"{prefix}.{field}: asset URL or filename is not a name")
        elif not _nfc_ok(item):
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
    manifest = json.loads(MANIFEST.read_text())
    errors: list[str] = []
    expected_locales = _check_manifest(manifest, errors)
    locales = set(supported_locales())
    if locales != set(manifest.get("supportedLocales", [])):
        errors.append("translations/locale-manifest.json: locales disagree with the build")
    locales.discard("en")
    catalogs = load_catalogs()
    if set(catalogs["names"]) != expected_locales:
        errors.append("translation name catalogs do not cover exactly the declared locales")
    if set(catalogs["instructions"]) != expected_locales:
        errors.append("instruction catalogs do not cover exactly the declared locales")
    english_routines = catalogs["routines"].pop("en", None)
    if english_routines is None:
        errors.append("translations/routines/en.json: English routine source missing")
    if set(catalogs["routines"]) != expected_locales:
        errors.append("routine catalogs do not cover exactly the declared locales")

    pose_ids = set(poses)
    routine_ids = set(routines)
    for kind in ("names", "instructions"):
        for locale, entries in catalogs[kind].items():
            path = ROOT / "translations" / (f"{locale}.json" if kind == "names" else f"{kind}/{locale}.json")
            _coverage_errors(str(path.relative_to(ROOT)), entries, pose_ids, errors)
    for locale, entries in catalogs["routines"].items():
        _coverage_errors(
            f"translations/routines/{locale}.json",
            entries,
            routine_ids,
            errors,
        )
    if english_routines is not None:
        _coverage_errors("translations/routines/en.json", english_routines, routine_ids, errors)

    embedded = database.get("translations", {})
    for kind, key in CATALOG_KEYS.items():
        embedded_catalogs = embedded.get(key, {})
        if not isinstance(embedded_catalogs, dict):
            errors.append(f"generated database translations.{key} is not an object")
            continue
        for locale in expected_locales:
            if embedded_catalogs.get(locale) != catalogs[kind].get(locale):
                errors.append(
                    f"generated database translations.{key}.{locale} is stale or missing"
                )
        allowed_extra = {"en"} if kind == "routines" else set()
        unknown = set(embedded_catalogs) - expected_locales - allowed_extra
        if unknown:
            errors.append(f"generated database translations.{key} has unknown locales {sorted(unknown)}")
        if kind == "routines" and english_routines is not None:
            if embedded_catalogs.get("en") != english_routines:
                errors.append(
                    "generated database translations.routineCatalogs.en is stale or missing"
                )

    if EVIDENCE.is_file():
        evidence = json.loads(EVIDENCE.read_text())
        references = set(evidence.get("references", {}))
    else:
        references = set()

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
            elif _is_asset_reference(preferred):
                errors.append(f"{prefix}.preferred: asset URL or filename is not a name")
            elif not _nfc_ok(preferred):
                errors.append(f"{prefix}.preferred: not Unicode NFC")
            aliases = entry.get("aliases")
            if not isinstance(aliases, list) or not all(isinstance(item, str) for item in aliases):
                errors.append(f"{prefix}.aliases: must be an array of strings")
            _check_review_status(prefix, entry, errors)
            if entry.get("reviewStatus") != "reviewed":
                errors.append(
                    f"{prefix}: catalog is declared complete; "
                    "reviewStatus must be 'reviewed'"
                )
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
            if (
                poses[pose_id]["source"].get("breathCue")
                and (not isinstance(breath, str) or not breath.strip())
            ):
                errors.append(f"{prefix}.breathCue: must be non-empty")
            _check_review_status(prefix, entry, errors)
            if entry.get("reviewStatus") != "reviewed":
                errors.append(
                    f"{prefix}: catalog is declared complete; "
                    "reviewStatus must be 'reviewed'"
                )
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
            if not isinstance(summary, str) or not summary.strip():
                errors.append(f"{prefix}.summary: must be non-empty")
            elif not _nfc_ok(summary):
                errors.append(f"{prefix}.summary: must be a NFC string")
            _check_review_status(prefix, entry, errors)
            if entry.get("reviewStatus") != "reviewed":
                errors.append(
                    f"{prefix}: catalog is declared complete; "
                    "reviewStatus must be 'reviewed'"
                )
            _check_source_refs(prefix, entry, references, errors)
            merged = routines[routine_id].get("localizedRoutines", {}).get(locale)
            if merged != entry:
                errors.append(f"{prefix}: generated record is stale or missing")
            counts["routines"] += 1

    if english_routines is not None:
        counts["routines"] += len(english_routines)

    print(f"Translation locales: {len(locales)}")
    print(
        "Entries: "
        f"{counts['names']} names, {counts['instructions']} instruction sets, "
        f"{counts['routines']} routine title sets (including English source)"
    )
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(f"{len(errors)} translation error(s)")
    print("OK")


if __name__ == "__main__":
    main()
