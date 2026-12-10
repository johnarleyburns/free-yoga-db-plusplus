#!/usr/bin/env python3
"""Load and merge fydb++ translation catalogs.

Catalog files are optional. Supported locations:

- translations/<locale>.json            pose names and aliases
- translations/instructions/<locale>.json  pose instructions and cautions
- translations/routines/<locale>.json  routine titles and summaries

Each file has the shape:

    {
      "schemaVersion": "0.1.0",
      "locale": "es",
      "entries": {
        "warrior-ii": { ... }
      }
    }

The build embeds the entries into pose/routine records and also keeps the full
catalogs under the generated database's translations object.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
LOCALE_MANIFEST = ROOT / "translations/locale-manifest.json"


def supported_locales(root: Path = ROOT) -> list[str]:
    manifest = json.loads((root / "translations/locale-manifest.json").read_text())
    return list(manifest["supportedLocales"])


def _load_file(path: Path, locale: str) -> dict[str, dict[str, Any]]:
    if not path.is_file():
        return {}
    data = json.loads(path.read_text())
    if not isinstance(data, dict):
        raise SystemExit(f"{path}: catalog must be a JSON object")
    if data.get("locale") != locale:
        raise SystemExit(f"{path}: locale must be {locale!r}")
    entries = data.get("entries", {})
    if not isinstance(entries, dict):
        raise SystemExit(f"{path}: entries must be an object")
    for entry_id, entry in entries.items():
        if not isinstance(entry, dict):
            raise SystemExit(f"{path}: entry {entry_id!r} must be an object")
    return entries


def load_catalogs(root: Path = ROOT) -> dict[str, dict[str, dict[str, dict[str, Any]]]]:
    """Return name, instruction, and routine catalogs keyed by locale."""
    names: dict[str, dict[str, dict[str, Any]]] = {}
    instructions: dict[str, dict[str, dict[str, Any]]] = {}
    routines: dict[str, dict[str, dict[str, Any]]] = {}
    for locale in supported_locales(root):
        name_entries = _load_file(root / "translations" / f"{locale}.json", locale)
        instruction_entries = _load_file(
            root / "translations/instructions" / f"{locale}.json", locale
        )
        routine_entries = _load_file(
            root / "translations/routines" / f"{locale}.json", locale
        )
        if name_entries:
            names[locale] = name_entries
        if instruction_entries:
            instructions[locale] = instruction_entries
        if routine_entries:
            routines[locale] = routine_entries
    return {
        "names": names,
        "instructions": instructions,
        "routines": routines,
    }


def apply_translations(
    poses: dict[str, dict[str, Any]],
    routines: dict[str, dict[str, Any]],
    root: Path = ROOT,
) -> dict[str, dict[str, dict[str, dict[str, Any]]]]:
    """Merge catalogs into pose/routine records and return the catalogs."""
    catalogs = load_catalogs(root)

    for locale, entries in catalogs["names"].items():
        for pose_id, entry in entries.items():
            if pose_id not in poses:
                raise SystemExit(f"translations/{locale}.json: unknown poseId {pose_id!r}")
            poses[pose_id].setdefault("localizedNames", {})[locale] = entry

    for locale, entries in catalogs["instructions"].items():
        for pose_id, entry in entries.items():
            if pose_id not in poses:
                raise SystemExit(
                    f"translations/instructions/{locale}.json: unknown poseId {pose_id!r}"
                )
            poses[pose_id].setdefault("localizedInstructions", {})[locale] = entry

    for locale, entries in catalogs["routines"].items():
        for routine_id, entry in entries.items():
            if routine_id not in routines:
                raise SystemExit(
                    f"translations/routines/{locale}.json: unknown routineId {routine_id!r}"
                )
            routines[routine_id].setdefault("localizedRoutines", {})[locale] = entry

    return catalogs
