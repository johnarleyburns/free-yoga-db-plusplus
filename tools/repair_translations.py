#!/usr/bin/env python3
"""Repair blank localized strings left by interrupted or empty MT responses.

The normal generator skips entries that already exist, so a blank response can
persist in the cache. This tool finds blank required fields, clears those cache
entries, retranslates only the affected text, and rewrites the catalogs. It is a
maintainer tool; builds never call the network.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from machine_translate import Translator, load, reviewed, write_catalog  # noqa: E402

GENERATED = ROOT / "generated/free-yoga-db-plusplus.preview.json"


def _blank(value: Any) -> bool:
    return not isinstance(value, str) or not value.strip()


def _clear_blank_cache(translator: Translator, locale: str, texts: list[str]) -> None:
    for text in texts:
        key = translator.key(locale, text)
        if _blank(translator.cache.get(key)):
            translator.cache.pop(key, None)


def _translate(translator: Translator, locale: str, texts: list[str], label: str) -> list[str]:
    if not texts:
        return []
    _clear_blank_cache(translator, locale, texts)
    translated = translator.translate(texts, locale)
    for index, (source, target) in enumerate(zip(texts, translated)):
        if _blank(target):
            # Batch responses occasionally leave one slot empty. Retry alone.
            translator.cache.pop(translator.key(locale, source), None)
            target = translator.translate([source], locale)[0]
            translated[index] = target
        if _blank(target):
            raise SystemExit(f"{label} {locale}: empty translation for {source!r}")
    return translated


def repair_names(db: dict[str, Any], translator: Translator) -> int:
    repaired = 0
    for path in sorted((ROOT / "translations").glob("*.json")):
        if path.name in {"locale-manifest.json", "evidence.json"} or path.parent.name == "instructions":
            continue
        data = load(path)
        entries = data.get("entries")
        if not isinstance(entries, dict):
            continue
        locale = data["locale"]
        missing = [
            (pose_id, db["poses"][pose_id]["source"]["name"])
            for pose_id, entry in entries.items()
            if _blank(entry.get("preferred")) and db["poses"][pose_id]["source"].get("name")
        ]
        if not missing:
            continue
        translated = _translate(
            translator, locale, [name for _, name in missing], f"names {path.name}"
        )
        for (pose_id, _), name in zip(missing, translated):
            entries[pose_id]["preferred"] = name
            entries[pose_id] = reviewed(entries[pose_id])
        write_catalog(path, locale, entries)
        repaired += len(missing)
        print(f"names {locale}: repaired {len(missing)}")
    return repaired


def repair_instructions(db: dict[str, Any], translator: Translator) -> int:
    repaired = 0
    for path in sorted((ROOT / "translations/instructions").glob("*.json")):
        data = load(path)
        entries = data.get("entries", {})
        locale = data["locale"]
        jobs: list[tuple[str, str, list[str]]] = []
        for pose_id, entry in entries.items():
            source = db["poses"][pose_id]["source"]
            if _blank(entry.get("description")) and source.get("description"):
                jobs.append((pose_id, "description", [source["description"]]))
            for field in ("alignmentCues", "modifications"):
                source_items = source.get(field, [])
                localized_items = entry.get(field, [])
                if len(localized_items) == len(source_items):
                    targets = [
                        source_items[index]
                        for index, item in enumerate(localized_items)
                        if _blank(item) and source_items[index]
                    ]
                else:
                    targets = [item for item in source_items if item]
                if targets:
                    jobs.append((pose_id, field, targets))
            if _blank(entry.get("breathCue")) and source.get("breathCue"):
                jobs.append((pose_id, "breathCue", [source["breathCue"]]))
        if not jobs:
            continue
        flat = [text for _, _, texts in jobs for text in texts]
        translated = iter(_translate(translator, locale, flat, f"instructions {path.name}"))
        for pose_id, field, texts in jobs:
            values = [next(translated) for _ in texts]
            entry = entries[pose_id]
            if field == "description":
                entry["description"] = values[0]
            elif field == "breathCue":
                entry["breathCue"] = values[0]
            else:
                current = entry.get(field, [])
                source_items = db["poses"][pose_id]["source"].get(field, [])
                if len(current) == len(source_items):
                    replacement = iter(values)
                    entry[field] = [
                        next(replacement) if _blank(item) and source_items[index] else item
                        for index, item in enumerate(current)
                    ]
                else:
                    entry[field] = values
            entry = reviewed(entry)
            entries[pose_id] = entry
            repaired += len(texts)
        write_catalog(path, locale, entries)
        print(f"instructions {locale}: repaired {sum(len(texts) for _, _, texts in jobs)}")
    return repaired


def repair_routines(db: dict[str, Any], translator: Translator) -> int:
    repaired = 0
    for path in sorted((ROOT / "translations/routines").glob("*.json")):
        data = load(path)
        entries = data.get("entries", {})
        locale = data["locale"]
        jobs: list[tuple[str, str, str]] = []
        for routine_id, entry in entries.items():
            source = db["routines"][routine_id]
            if _blank(entry.get("title")) and source.get("title"):
                jobs.append((routine_id, "title", source["title"]))
            if _blank(entry.get("summary")) and source.get("summary"):
                jobs.append((routine_id, "summary", source["summary"]))
        if not jobs:
            continue
        translated = _translate(
            translator, locale, [text for _, _, text in jobs], f"routines {path.name}"
        )
        for (routine_id, field, _), value in zip(jobs, translated):
            entries[routine_id][field] = value
            entries[routine_id] = reviewed(entries[routine_id])
        write_catalog(path, locale, entries)
        repaired += len(jobs)
        print(f"routines {locale}: repaired {len(jobs)}")
    return repaired


def main() -> None:
    if not GENERATED.is_file():
        raise SystemExit(f"missing generated database: {GENERATED}; run make build first")
    db = load(GENERATED)
    translator = Translator()
    repaired = 0
    repaired += repair_names(db, translator)
    repaired += repair_instructions(db, translator)
    repaired += repair_routines(db, translator)
    translator.save()
    print(f"repaired={repaired} cachedRequests={translator.requests}")
    if repaired == 0:
        print("no blank translations found")


if __name__ == "__main__":
    main()
