#!/usr/bin/env python3
"""Audit media manifests, licenses, hashes, and routine coverage."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
GENERATED = ROOT / "generated/free-yoga-db-plusplus.preview.json"
MANIFEST = ROOT / "media/manifest.json"
CANDIDATES = ROOT / "media/candidates.json"

MEDIA_TYPES = {"photo", "illustration", "render"}
SOURCES = {"wikimedia-commons", "yoga-for-all", "original", "open-yoga-poses"}
MODEL_RELEASE = {"not-applicable", "unknown", "reviewed"}
REVIEW = {"candidate", "approved", "rejected"}
STATUS = {"no-media", "queued", "approved"}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def load(path: Path) -> Any:
    return json.loads(path.read_text())


def license_ok(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    normalized = value.upper().replace("_", "-")
    if any(token in normalized for token in ("NC", "ND", "GFDL", "FAIR")):
        return False
    return normalized.startswith(("CC0", "CC-BY", "PUBLIC DOMAIN", "PD-"))


def check_common(
    prefix: str,
    entry: dict[str, Any],
    poses: dict[str, Any],
    routines: dict[str, Any],
    errors: list[str],
) -> None:
    if bool(entry.get("poseId")) == bool(entry.get("routineId")):
        errors.append(f"{prefix}: needs exactly one of poseId or routineId")
    if entry.get("routineId") and entry["routineId"] not in routines:
        errors.append(f"{prefix}: unknown routineId {entry['routineId']!r}")
    for field in ("type", "source"):
        if not entry.get(field):
            errors.append(f"{prefix}: missing {field}")
    if entry.get("poseId") and entry["poseId"] not in poses:
        errors.append(f"{prefix}: unknown poseId {entry['poseId']!r}")
    if entry.get("type") not in MEDIA_TYPES:
        errors.append(f"{prefix}: invalid type {entry.get('type')!r}")
    if entry.get("source") not in SOURCES:
        errors.append(f"{prefix}: invalid source {entry.get('source')!r}")
    if not license_ok(entry.get("license")):
        errors.append(f"{prefix}: disallowed or missing license {entry.get('license')!r}")
    for field in ("filePageUrl", "sourceUrl", "author", "licenseUrl", "attributionText"):
        if not isinstance(entry.get(field), str) or not entry[field].strip():
            errors.append(f"{prefix}: missing {field}")


def main() -> None:
    if not GENERATED.is_file():
        raise SystemExit(f"missing generated database: {GENERATED}; run make build first")
    db = load(GENERATED)
    poses = db.get("poses", {})
    routines = db.get("routines", {})
    flows = db.get("flows", {})

    manifest = load(MANIFEST)
    media = manifest.get("media", {})
    candidates = load(CANDIDATES).get("candidates", {})
    errors: list[str] = []
    warnings: list[str] = []
    unknown_release: list[str] = []

    for media_id, entry in media.items():
        prefix = f"media/{media_id}"
        if not isinstance(entry, dict):
            errors.append(f"{prefix}: must be an object")
            continue
        check_common(prefix, entry, poses, routines, errors)
        if entry.get("mediaId") != media_id:
            errors.append(f"{prefix}: mediaId/key mismatch")
        if entry.get("reviewStatus") != "approved":
            errors.append(f"{prefix}: manifest entries must have reviewStatus approved")
        if entry.get("status") != "approved":
            errors.append(f"{prefix}: manifest entries must have status approved")
        if entry.get("modelReleaseStatus") not in MODEL_RELEASE:
            errors.append(f"{prefix}: invalid modelReleaseStatus")
        if (
            entry.get("type") == "photo"
            and entry.get("status") == "approved"
            and entry.get("modelReleaseStatus") not in {"reviewed", "not-applicable"}
        ):
            if (
                entry.get("source") == "wikimedia-commons"
                and entry.get("modelReleaseStatus") == "unknown"
            ):
                unknown_release.append(media_id)
            else:
                errors.append(
                    f"{prefix}: approved photo needs a reviewed or "
                    "not-applicable model release"
                )
        if not isinstance(entry.get("width"), int) or entry["width"] < 1:
            errors.append(f"{prefix}: invalid width")
        if not isinstance(entry.get("height"), int) or entry["height"] < 1:
            errors.append(f"{prefix}: invalid height")
        if not isinstance(entry.get("mimeType"), str) or not entry["mimeType"].startswith("image/"):
            errors.append(f"{prefix}: invalid mimeType")
        if not isinstance(entry.get("altText"), str) or not entry["altText"].strip():
            errors.append(f"{prefix}: missing altText")
        if not isinstance(entry.get("sha256"), str) or not SHA256_RE.match(entry["sha256"]):
            errors.append(f"{prefix}: sha256 must be 64 lowercase hex characters")
        file_name = entry.get("file")
        if not isinstance(file_name, str) or not file_name:
            errors.append(f"{prefix}: approved media needs a file path")
        else:
            path = ROOT / "media" / file_name
            if not path.is_file():
                errors.append(f"{prefix}: missing file {path}")
            else:
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                if digest != entry.get("sha256"):
                    errors.append(f"{prefix}: sha256 mismatch")
        owner = poses.get(entry.get("poseId", "")) or routines.get(entry.get("routineId", ""))
        if owner:
            owner_media = owner.get("media", {})
            if owner_media.get("status") != "approved" or media_id not in owner_media.get("mediaIds", []):
                errors.append(f"{prefix}: generated pose or routine media does not include this record")

    for candidate_id, entry in candidates.items():
        prefix = f"candidates/{candidate_id}"
        if not isinstance(entry, dict):
            errors.append(f"{prefix}: must be an object")
            continue
        check_common(prefix, entry, poses, routines, errors)
        if entry.get("reviewStatus") not in REVIEW:
            errors.append(f"{prefix}: invalid reviewStatus")
        if entry.get("modelReleaseStatus") not in MODEL_RELEASE:
            errors.append(f"{prefix}: invalid modelReleaseStatus")

    covered = {
        pose_id for pose_id, pose in poses.items()
        if pose.get("media", {}).get("status") == "approved"
    }
    print(f"Media records: {len(media)}; approved poses: {len(covered)}/{len(poses)}")
    print(f"Candidate queue: {len(candidates)}")

    for routine_id, routine in sorted(routines.items()):
        if routine.get("media", {}).get("status") != "approved":
            errors.append(f"routines/{routine_id}: no approved cover media")

    print("Routine coverage:")
    for routine_id, routine in sorted(routines.items()):
        needed: set[str] = set()
        for step in routine.get("steps", []):
            if "poseId" in step:
                needed.add(step["poseId"])
            elif "flowId" in step:
                needed.update(s["poseId"] for s in flows.get(step["flowId"], {}).get("steps", []))
        have = needed & covered
        print(
            f"  {routine_id}: {len(have)}/{len(needed)} poses with approved media "
            f"({len(needed) - len(have)} no-media)"
        )
    if unknown_release:
        print(
            f"WARN: {len(unknown_release)} approved Commons photo(s) have "
            "modelReleaseStatus=unknown; not cleared for marketing use"
        )
    if warnings:
        for warning in warnings:
            print(f"WARN: {warning}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(f"{len(errors)} media error(s)")
    print("OK")


if __name__ == "__main__":
    main()
