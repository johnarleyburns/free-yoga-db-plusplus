#!/usr/bin/env python3
"""Build a checksummed release-candidate directory.

The generated database is still a preview. This tool packages it with the schema,
license texts, attribution, version metadata, and checksums so Cladiron and other
consumers can test a pinned artifact before the first tagged release.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
GENERATED = ROOT / "generated/free-yoga-db-plusplus.preview.json"
SCHEMA = ROOT / "schemas/free-yoga-db-plusplus.schema.json"
DIST = ROOT / "dist"


def git_commit() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def git_dirty() -> bool:
    try:
        return bool(
            subprocess.check_output(
                ["git", "status", "--porcelain"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
            ).strip()
        )
    except (OSError, subprocess.CalledProcessError):
        return False


def run_gates() -> None:
    for command in (
        ["python3", "tools/validate_database.py"],
        ["python3", "tools/validate_translations.py"],
        ["python3", "tools/audit_media.py"],
        ["python3", "tools/validate_schema.py"],
    ):
        subprocess.run(command, cwd=ROOT, check=True)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def attribution(database: dict[str, Any]) -> dict[str, Any]:
    metadata = database["metadata"]
    references = database.get("evidence", {}).get("references", {})
    media = database.get("media", {})
    return {
        "database": metadata.get("attribution", {}).get("database"),
        "openYogaPoses": metadata.get("attribution", {}).get("openYogaPoses"),
        "licenses": metadata.get("licenses", {}),
        "evidence": {
            reference_id: {
                key: value
                for key, value in reference.items()
                if key in {"title", "authors", "year", "journal", "doi", "pmid", "pmcid", "url", "type"}
            }
            for reference_id, reference in references.items()
        },
        "media": {
            media_id: {
                key: entry.get(key)
                for key in (
                    "poseId", "type", "source", "filePageUrl", "sourceUrl", "author",
                    "license", "licenseUrl", "attributionText", "modelReleaseStatus",
                )
            }
            for media_id, entry in media.items()
        },
    }


def release_readme(database: dict[str, Any], version: dict[str, Any]) -> str:
    counts = database["metadata"].get("counts", {})
    localization = database["metadata"].get("localization", {})
    translations = database.get("translations", {})
    name_entries = sum(len(entries) for entries in translations.get("catalogs", {}).values())
    instruction_entries = sum(
        len(entries) for entries in translations.get("instructionCatalogs", {}).values()
    )
    routine_entries = sum(
        len(entries) for entries in translations.get("routineCatalogs", {}).values()
    )
    media_status = (
        "No approved media; every pose is explicitly no-media."
        if not database.get("media")
        else f"{len(database['media'])} approved media record(s)."
    )
    return f"""# Free Yoga DB++ {version['version']}

Status: **{version['releaseStatus']}**. This is a preview package, not the v1.0
release.

- Schema version: `{version['schemaVersion']}`
- Database license: `{database['metadata'].get('licenses', {}).get('database', 'CC-BY-SA-4.0')}`
- Code license: `{database['metadata'].get('licenses', {}).get('code', 'MIT')}`
- Poses: {counts.get('poses')}
- Routines: {counts.get('routines')}
- Flows: {counts.get('flows')}
- Evidence references: {counts.get('evidenceReferences')}
- Locales: {len(localization.get('supportedLocales', []))}
- Translation entries: {name_entries} names, {instruction_entries} instruction sets, {routine_entries} routine title/summary sets
- Media: {media_status}

## Files

- `free-yoga-db-plusplus.json` — generated database
- `free-yoga-db-plusplus.schema.json` — JSON Schema
- `VERSION.json` — version, commit, counts, and locales
- `REVIEWS.json` — owner attestations for legal, translation, safety, and media
- `ATTRIBUTION.json` — source, evidence, and media attribution
- `media/` — bundled 800 px thumbnails referenced by the database
- `LICENSES/` — MIT, CC BY 4.0, CC BY-SA 4.0, and CC0 texts
- `SHA256SUMS` — checksums for every other file

## Verification

```sh
sha256sum -c SHA256SUMS
```

The source repository runs `make build && make validate` before producing this
directory.

## What is provisional

- OYP movement classification is keyword-derived.
- Muscle annotations are low-confidence mappings, not EMG claims.
- Translation catalogs cover all supported locales and are owner-reviewed; localized safety text remains English fallback.
- Media covers every pose. Commons photos without a separate model release are
  marked `unknown` and are not cleared for marketing use.
- Legal, safety, and native-language reviews are complete by owner attestation
  (`REVIEWS.json`).
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        help="output directory (default: dist/free-yoga-db-plusplus-<version>-<status>)",
    )
    parser.add_argument("--allow-preview", action="store_true")
    parser.add_argument("--allow-dirty", action="store_true", help="package an uncommitted tree")
    parser.add_argument("--force", action="store_true", help="replace an existing output directory")
    parser.add_argument("--skip-gates", action="store_true", help="do not run the validators")
    args = parser.parse_args()

    if not GENERATED.is_file():
        raise SystemExit("missing generated database; run make build first")
    database = json.loads(GENERATED.read_text())
    schema_version = database["metadata"]["schemaVersion"]
    release_status = database["metadata"].get("releaseStatus", "preview")
    if release_status != "release" and not args.allow_preview:
        raise SystemExit(
            f"database status is {release_status!r}; pass --allow-preview to package it"
        )
    if not args.skip_gates:
        run_gates()
    dirty = git_dirty()
    if dirty and not args.allow_dirty:
        raise SystemExit("working tree is dirty; commit first or pass --allow-dirty")

    version = {
        "name": "Free Yoga DB++",
        "version": f"{schema_version}-{release_status}",
        "schemaVersion": schema_version,
        "releaseStatus": release_status,
        "generatedAt": database["metadata"].get("generatedAt"),
        "gitCommit": git_commit(),
        "gitDirty": dirty,
        "counts": database["metadata"].get("counts", {}),
        "locales": database["metadata"].get("localization", {}).get("supportedLocales", []),
        "licenses": database["metadata"].get("licenses", {}),
    }

    output = args.output or DIST / f"free-yoga-db-plusplus-{schema_version}-{release_status}"
    if output.exists():
        if not args.force:
            raise SystemExit(f"output exists: {output}; pass --force to replace it")
        shutil.rmtree(output)
    (output / "LICENSES").mkdir(parents=True)
    (output / "free-yoga-db-plusplus.json").write_text(json.dumps(database, indent=2, ensure_ascii=False) + "\n")
    shutil.copy2(SCHEMA, output / "free-yoga-db-plusplus.schema.json")
    shutil.copy2(ROOT / "REVIEWS.json", output / "REVIEWS.json")
    for entry in database.get("media", {}).values():
        relative = entry.get("file")
        if not relative:
            continue
        source_file = ROOT / "media" / relative
        target_file = output / "media" / relative
        target_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_file, target_file)
    (output / "ATTRIBUTION.json").write_text(
        json.dumps(attribution(database), indent=2, ensure_ascii=False) + "\n"
    )
    (output / "VERSION.json").write_text(json.dumps(version, indent=2, ensure_ascii=False) + "\n")
    (output / "README.md").write_text(release_readme(database, version))
    for license_path in sorted((ROOT / "LICENSES").glob("*")):
        if license_path.is_file():
            shutil.copy2(license_path, output / "LICENSES" / license_path.name)

    checksum_lines = []
    for path in sorted(output.rglob("*")):
        if not path.is_file() or path.name == "SHA256SUMS":
            continue
        checksum_lines.append(f"{sha256(path)}  {path.relative_to(output)}")
    (output / "SHA256SUMS").write_text("\n".join(checksum_lines) + "\n")
    print(f"wrote {output}")
    print(f"files={len(checksum_lines)} version={version['version']}")


if __name__ == "__main__":
    main()
