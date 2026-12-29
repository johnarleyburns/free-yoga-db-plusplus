"""Read-only access to a Free Yoga DB++ document.

The package is code-only (MIT). It does not embed Open Yoga Poses-derived data;
callers load a database JSON file from a data package or a pinned release.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Iterator

from .localization import locale_candidates, normalize_locale, searchable

BODY_POSITIONS = {
    "standing", "seated", "supine", "prone", "kneeling", "floor", "inverted",
    "arm_balance", "chair", "transition", "breath",
}
PLANES = {"sagittal", "frontal", "transverse", "multi"}
SYMMETRIES = {"bilateral", "unilateral", "alternating"}
INTENSITIES = {"gentle", "moderate", "vigorous"}
LOADS = {"bodyweight", "prop_supported", "chair_supported"}
CONFIDENCES = {"none", "low", "medium", "high"}
SAFETY_FLAGS = {
    "wrist_load", "knee_tracking", "neck_extension", "inversion", "heat",
    "balance_risk", "pregnancy_caution", "osteoporosis_caution",
    "recent_surgery_caution",
}
REVIEW_STATUSES = {
    "reviewed", "provisional", "machineTranslated", "unresolved", "unreviewed",
    "pending",
}
MEDIA_STATUSES = {"no-media", "queued", "approved"}
SIDES = {"none", "right", "left"}
POSE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DISALLOWED_MEDIA_LICENSES = ("NC", "ND", "GFDL")


def default_database_path() -> Path:
    """Find a database in the environment, cwd, or a source checkout."""
    env = os.environ.get("FYDBPP_DB")
    candidates: list[Path] = []
    if env:
        candidates.append(Path(env))
    candidates.extend([
        Path.cwd() / "free-yoga-db-plusplus.json",
        Path.cwd() / "generated/free-yoga-db-plusplus.preview.json",
        Path(__file__).resolve().parents[3] / "generated/free-yoga-db-plusplus.preview.json",
        Path(__file__).resolve().parents[3] / "free-yoga-db-plusplus.json",
    ])
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(
        "no database found; pass --db, set FYDBPP_DB, or place "
        "free-yoga-db-plusplus.json in the working directory"
    )


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _required_string(record: dict[str, Any], field: str) -> bool:
    return isinstance(record.get(field), str) and bool(record[field].strip())


@dataclass(frozen=True)
class Pose:
    """A pose record with locale-aware accessors."""

    pose_id: str
    data: dict[str, Any]

    @property
    def source(self) -> dict[str, Any]:
        return self.data.get("source", {})

    @property
    def classification(self) -> dict[str, Any]:
        return self.data.get("classification", {})

    @property
    def annotation(self) -> dict[str, Any]:
        return self.data.get("annotation", {})

    @property
    def media(self) -> dict[str, Any]:
        return self.data.get("media", {})

    @property
    def sanskrit(self) -> str:
        return str(self.source.get("sanskrit", ""))

    @property
    def category(self) -> str:
        return str(self.source.get("category", ""))

    @property
    def direct_muscles(self) -> list[str]:
        return [m for m in _as_list(self.annotation.get("directMuscles")) if isinstance(m, str)]

    @property
    def indirect_muscles(self) -> list[str]:
        return [m for m in _as_list(self.annotation.get("indirectMuscles")) if isinstance(m, str)]

    @property
    def stabilizers(self) -> list[str]:
        return [m for m in _as_list(self.annotation.get("stabilizers")) if isinstance(m, str)]

    @property
    def safety_flags(self) -> list[str]:
        return [f for f in _as_list(self.annotation.get("safetyFlags")) if isinstance(f, str)]

    @property
    def movement_patterns(self) -> list[str]:
        return [p for p in _as_list(self.classification.get("movementPatterns")) if isinstance(p, str)]

    @property
    def review_status(self) -> str:
        return str(self.annotation.get("reviewStatus", "unreviewed"))

    @property
    def localization_status(self) -> str:
        return str(self.classification.get("status", "pending"))

    def localized_name_entry(self, locale: str | None = "en") -> dict[str, Any] | None:
        names = self.data.get("localizedNames", {})
        for candidate in locale_candidates(locale):
            entry = names.get(candidate)
            if isinstance(entry, dict):
                return entry
        return None

    def preferred_name(self, locale: str | None = "en") -> str:
        entry = self.localized_name_entry(locale)
        if entry and isinstance(entry.get("preferred"), str) and entry["preferred"].strip():
            return entry["preferred"]
        return str(self.source.get("name") or self.pose_id)

    def aliases(self, locale: str | None = "en") -> list[str]:
        entry = self.localized_name_entry(locale)
        if not entry:
            return []
        return [value for value in _as_list(entry.get("aliases")) if isinstance(value, str)]

    def _instruction_value(self, locale: str | None, field: str) -> Any:
        instructions = self.data.get("localizedInstructions", {})
        for candidate in locale_candidates(locale):
            entry = instructions.get(candidate)
            if not isinstance(entry, dict):
                continue
            value = entry.get(field)
            if value not in (None, "", []):
                return value
        return None

    def description(self, locale: str | None = "en") -> str:
        value = self._instruction_value(locale, "description")
        if isinstance(value, str) and value.strip():
            return value
        return str(self.source.get("description", ""))

    def alignment_cues(self, locale: str | None = "en") -> list[str]:
        value = self._instruction_value(locale, "alignmentCues")
        if isinstance(value, list) and value:
            return [str(item) for item in value]
        return [str(item) for item in _as_list(self.source.get("alignmentCues"))]

    def modifications(self, locale: str | None = "en") -> list[str]:
        value = self._instruction_value(locale, "modifications")
        if isinstance(value, list) and value:
            return [str(item) for item in value]
        return [str(item) for item in _as_list(self.source.get("modifications"))]

    def avoid_if(self, locale: str | None = "en") -> list[str]:
        value = self._instruction_value(locale, "avoidIf")
        if isinstance(value, list) and value:
            return [str(item) for item in value]
        return [str(item) for item in _as_list(self.source.get("avoidIf"))]

    def breath_cue(self, locale: str | None = "en") -> str:
        value = self._instruction_value(locale, "breathCue")
        if isinstance(value, str) and value.strip():
            return value
        return str(self.source.get("breathCue", ""))

    def good_for(self) -> str:
        return str(self.source.get("goodFor", ""))

    def to_dict(self) -> dict[str, Any]:
        return self.data


@dataclass(frozen=True)
class Flow:
    """A composite flow record."""

    flow_id: str
    data: dict[str, Any]

    @property
    def title(self) -> str:
        return str(self.data.get("title") or self.flow_id)

    @property
    def estimated_sec(self) -> int:
        return int(self.data.get("estimatedSec", 0))

    @property
    def steps(self) -> list[dict[str, Any]]:
        return [step for step in _as_list(self.data.get("steps")) if isinstance(step, dict)]

    @property
    def total_sec(self) -> int:
        return sum(int(step.get("holdSec", 0)) for step in self.steps)

    @property
    def duration_matches(self) -> bool:
        return self.total_sec == self.estimated_sec


@dataclass(frozen=True)
class ExpandedStep:
    """One pose occurrence after expanding flows and rounds.

    ``scaled`` is true when a routine's flow-block duration differs from the
    flow's own estimate. The routine block duration is authoritative, so holds
    are distributed proportionally to keep the routine total exact.
    """

    index: int
    section: str
    pose: Pose
    hold_sec: int
    side: str
    cue: str
    routine_step_index: int
    round_index: int
    flow_id: str | None = None
    flow_step_index: int | None = None
    scaled: bool = False


def _allocate_holds(total: int, holds: list[int]) -> list[int]:
    """Distribute ``total`` seconds across holds, preserving the exact sum."""
    if not holds:
        return []
    source_total = sum(holds)
    if source_total == total:
        return holds[:]
    if source_total <= 0:
        return [total] + [0] * (len(holds) - 1)
    raw = [hold * total / source_total for hold in holds]
    allocated = [int(value) for value in raw]
    remainder = total - sum(allocated)
    order = sorted(range(len(holds)), key=lambda index: (-(raw[index] - allocated[index]), index))
    for index in order[:remainder]:
        allocated[index] += 1
    return allocated


@dataclass(frozen=True)
class Routine:
    """A full-length routine record."""

    routine_id: str
    data: dict[str, Any]

    @property
    def title(self) -> str:
        return str(self.data.get("title") or self.routine_id)

    @property
    def minutes(self) -> int:
        return int(self.data.get("minutes", 0))

    @property
    def level(self) -> str:
        return str(self.data.get("level", ""))

    @property
    def intent(self) -> list[str]:
        return [value for value in _as_list(self.data.get("intent")) if isinstance(value, str)]

    @property
    def steps(self) -> list[dict[str, Any]]:
        return [step for step in _as_list(self.data.get("steps")) if isinstance(step, dict)]

    @property
    def total_sec(self) -> int:
        return sum(
            int(step.get("holdSec", 0)) * int(step.get("rounds", 1))
            for step in self.steps
        )

    @property
    def declared_sec(self) -> int:
        return self.minutes * 60

    @property
    def duration_matches(self) -> bool:
        return self.total_sec == self.declared_sec

    @property
    def evidence(self) -> dict[str, Any]:
        return self.data.get("evidence", {})

    def localized_entry(self, locale: str | None = "en") -> dict[str, Any] | None:
        routines = self.data.get("localizedRoutines", {})
        for candidate in locale_candidates(locale):
            entry = routines.get(candidate)
            if isinstance(entry, dict):
                return entry
        return None

    def localized_title(self, locale: str | None = "en") -> str:
        entry = self.localized_entry(locale)
        if entry and isinstance(entry.get("title"), str) and entry["title"].strip():
            return entry["title"]
        return self.title

    def localized_summary(self, locale: str | None = "en") -> str:
        entry = self.localized_entry(locale)
        if entry and isinstance(entry.get("summary"), str):
            return entry["summary"]
        return ""

    def expand(self, database: "Database") -> list[ExpandedStep]:
        """Expand pose steps, flow steps, and rounds into a linear timeline."""
        expanded: list[ExpandedStep] = []
        for step_index, step in enumerate(self.steps):
            rounds = int(step.get("rounds", 1))
            section = str(step.get("section", ""))
            cue = str(step.get("cue", ""))
            side = str(step.get("side", "none"))
            if "poseId" in step:
                pose = database.pose(str(step["poseId"]))
                for round_index in range(1, rounds + 1):
                    expanded.append(ExpandedStep(
                        index=len(expanded) + 1,
                        section=section,
                        pose=pose,
                        hold_sec=int(step.get("holdSec", 0)),
                        side=side,
                        cue=cue,
                        routine_step_index=step_index + 1,
                        round_index=round_index,
                    ))
                continue
            flow = database.flow(str(step["flowId"]))
            block_sec = int(step.get("holdSec", flow.total_sec))
            holds = _allocate_holds(block_sec, [int(item.get("holdSec", 0)) for item in flow.steps])
            scaled = block_sec != flow.total_sec
            for round_index in range(1, rounds + 1):
                for flow_step_index, (flow_step, hold_sec) in enumerate(zip(flow.steps, holds), 1):
                    expanded.append(ExpandedStep(
                        index=len(expanded) + 1,
                        section=str(flow_step.get("section", section)),
                        pose=database.pose(str(flow_step["poseId"])),
                        hold_sec=hold_sec,
                        side=str(flow_step.get("side", "none")),
                        cue=str(flow_step.get("cue", cue)),
                        routine_step_index=step_index + 1,
                        round_index=round_index,
                        flow_id=flow.flow_id,
                        flow_step_index=flow_step_index,
                        scaled=scaled,
                    ))
        return expanded


class Database:
    """Read-only access to a Free Yoga DB++ JSON document."""

    def __init__(self, document: dict[str, Any]):
        if not isinstance(document, dict):
            raise ValueError("database document must be a JSON object")
        for key in ("poses", "routines", "flows"):
            if not isinstance(document.get(key), dict):
                raise ValueError(f"database document must contain a {key} object")
        self._document = document
        self.poses: dict[str, Pose] = {
            key: Pose(key, value) for key, value in document["poses"].items()
            if isinstance(value, dict)
        }
        self.routines: dict[str, Routine] = {
            key: Routine(key, value) for key, value in document["routines"].items()
            if isinstance(value, dict)
        }
        self.flows: dict[str, Flow] = {
            key: Flow(key, value) for key, value in document["flows"].items()
            if isinstance(value, dict)
        }

    @classmethod
    def load(cls, path: str | Path | None = None) -> "Database":
        source = Path(path) if path is not None else default_database_path()
        return cls(json.loads(source.read_text(encoding="utf-8")))

    @classmethod
    def from_dict(cls, document: dict[str, Any]) -> "Database":
        return cls(document)

    @property
    def document(self) -> dict[str, Any]:
        return self._document

    def as_dict(self) -> dict[str, Any]:
        return self._document

    @property
    def metadata(self) -> dict[str, Any]:
        return self._document.get("metadata", {})

    @property
    def schema_version(self) -> str:
        return str(self.metadata.get("schemaVersion", ""))

    @property
    def release_status(self) -> str:
        return str(self.metadata.get("releaseStatus", ""))

    @property
    def licenses(self) -> dict[str, Any]:
        return self.metadata.get("licenses", {})

    @property
    def default_locale(self) -> str:
        return str(self.metadata.get("localization", {}).get("defaultLocale", "en"))

    @property
    def locales(self) -> list[str]:
        return [
            value for value in _as_list(
                self.metadata.get("localization", {}).get("supportedLocales")
            ) if isinstance(value, str)
        ]

    @property
    def muscle_ontology(self) -> list[str]:
        return [value for value in _as_list(self._document.get("muscleOntology")) if isinstance(value, str)]

    @property
    def movement_patterns(self) -> list[str]:
        return [value for value in _as_list(self._document.get("movementPatterns")) if isinstance(value, str)]

    @property
    def evidence_references(self) -> dict[str, Any]:
        return self._document.get("evidence", {}).get("references", {})

    @property
    def media(self) -> dict[str, Any]:
        return self._document.get("media", {})

    @property
    def translations(self) -> dict[str, Any]:
        return self._document.get("translations", {})

    def pose(self, pose_id: str) -> Pose:
        try:
            return self.poses[pose_id]
        except KeyError as exc:
            raise KeyError(f"unknown poseId: {pose_id}") from exc

    def routine(self, routine_id: str) -> Routine:
        try:
            return self.routines[routine_id]
        except KeyError as exc:
            raise KeyError(f"unknown routineId: {routine_id}") from exc

    def flow(self, flow_id: str) -> Flow:
        try:
            return self.flows[flow_id]
        except KeyError as exc:
            raise KeyError(f"unknown flowId: {flow_id}") from exc

    def evidence(self, reference_id: str) -> dict[str, Any]:
        try:
            value = self.evidence_references[reference_id]
        except KeyError as exc:
            raise KeyError(f"unknown evidenceId: {reference_id}") from exc
        if not isinstance(value, dict):
            raise KeyError(f"evidenceId is not an object: {reference_id}")
        return value

    def media_entry(self, media_id: str) -> dict[str, Any]:
        try:
            value = self.media[media_id]
        except KeyError as exc:
            raise KeyError(f"unknown mediaId: {media_id}") from exc
        if not isinstance(value, dict):
            raise KeyError(f"mediaId is not an object: {media_id}")
        return value

    def search_poses(
        self,
        query: str = "",
        locale: str | None = "en",
        *,
        muscle: str | None = None,
        pattern: str | None = None,
        limit: int | None = None,
    ) -> list[Pose]:
        needle = searchable(query)
        results: list[Pose] = []
        for pose in self.poses.values():
            if muscle and muscle not in pose.direct_muscles + pose.indirect_muscles + pose.stabilizers:
                continue
            if pattern and pattern not in pose.movement_patterns:
                continue
            values = [
                pose.pose_id,
                pose.source.get("name", ""),
                pose.sanskrit,
                pose.preferred_name(locale),
                *pose.aliases(locale),
                *_as_list(pose.source.get("altNames")),
                pose.source.get("goodFor", ""),
            ]
            if not needle or any(needle in searchable(str(value)) for value in values):
                results.append(pose)
        results.sort(key=lambda pose: (pose.preferred_name(locale).casefold(), pose.pose_id))
        return results[:limit] if limit is not None else results

    def search_routines(
        self,
        query: str = "",
        locale: str | None = "en",
        *,
        intent: str | None = None,
        level: str | None = None,
        limit: int | None = None,
    ) -> list[Routine]:
        needle = searchable(query)
        results: list[Routine] = []
        for routine in self.routines.values():
            if intent and intent not in routine.intent:
                continue
            if level and routine.level != level:
                continue
            values = [
                routine.routine_id,
                routine.title,
                routine.localized_title(locale),
                routine.localized_summary(locale),
                *routine.intent,
            ]
            if not needle or any(needle in searchable(str(value)) for value in values):
                results.append(routine)
        results.sort(key=lambda routine: routine.routine_id)
        return results[:limit] if limit is not None else results

    def poses_for_muscle(self, muscle: str) -> list[Pose]:
        return [pose for pose in self.poses.values() if muscle in pose.direct_muscles]

    def poses_for_pattern(self, pattern: str) -> list[Pose]:
        return [pose for pose in self.poses.values() if pattern in pose.movement_patterns]

    def routines_for_intent(self, intent: str) -> list[Routine]:
        return [routine for routine in self.routines.values() if intent in routine.intent]

    def iter_poses(self) -> Iterator[Pose]:
        return iter(self.poses.values())

    def iter_routines(self) -> Iterator[Routine]:
        return iter(self.routines.values())

    def validate(self) -> list[str]:
        """Return semantic errors; an empty list means the document is valid."""
        errors: list[str] = []
        doc = self._document
        metadata = self.metadata
        locales = set(self.locales)
        muscles = set(self.muscle_ontology)
        patterns = set(self.movement_patterns)
        evidence = self.evidence_references
        media = self.media

        def error(message: str) -> None:
            errors.append(message)

        if not metadata:
            error("metadata: missing")
        if not _required_string(metadata, "schemaVersion"):
            error("metadata: missing schemaVersion")
        if not isinstance(doc.get("muscleOntology"), list) or not doc.get("muscleOntology"):
            error("muscleOntology: must be a non-empty array")
        if not isinstance(doc.get("movementPatterns"), list) or not doc.get("movementPatterns"):
            error("movementPatterns: must be a non-empty array")
        if not isinstance(doc.get("media"), dict):
            error("media: must be an object")
        for collection in ("poses", "routines", "flows"):
            raw = doc.get(collection)
            wrapped = getattr(self, collection)
            if isinstance(raw, dict) and len(raw) != len(wrapped):
                error(f"{collection}: contains non-object records")
        counts = metadata.get("counts")
        if not isinstance(counts, dict):
            error("metadata: counts must be an object")
            counts = {}
        expected_counts = {
            "poses": len(self.poses),
            "routines": len(self.routines),
            "flows": len(self.flows),
            "media": len(media),
        }
        for field, value in expected_counts.items():
            if counts.get(field) != value:
                error(f"metadata.counts.{field}: expected {value}, found {counts.get(field)!r}")
        if "evidenceReferences" in counts and counts["evidenceReferences"] != len(evidence):
            error("metadata.counts.evidenceReferences mismatch")
        if not isinstance(metadata.get("licenses"), dict):
            error("metadata.licenses: missing")
        localization = metadata.get("localization")
        if not isinstance(localization, dict):
            error("metadata.localization: missing")
            localization = {}
        if self.default_locale not in locales:
            error("metadata.localization.defaultLocale is not supported")
        if not locales:
            error("metadata.localization.supportedLocales: empty")
        if len(locales) != len(self.locales):
            error("metadata.localization.supportedLocales: duplicates")
        if not _required_string(localization, "fallbackPolicy"):
            error("metadata.localization.fallbackPolicy: missing")

        for pose_id, pose in self.poses.items():
            prefix = f"poses.{pose_id}"
            data = pose.data
            if data.get("poseId") != pose_id:
                error(f"{prefix}: poseId/key mismatch")
            if not POSE_ID_RE.match(pose_id):
                error(f"{prefix}: invalid poseId format")
            source = pose.source
            for field in ("name", "description", "license"):
                if not _required_string(source, field):
                    error(f"{prefix}.source: missing {field}")
            if source.get("license") not in {"CC-BY-4.0", "CC-BY-SA-4.0"}:
                error(f"{prefix}.source: unexpected license {source.get('license')!r}")
            source_refs = _as_list(source.get("sourceRefs"))
            if not source_refs or not all(isinstance(ref, str) and ref for ref in source_refs):
                error(f"{prefix}.source.sourceRefs: must be non-empty strings")
            if source.get("license") == "CC-BY-SA-4.0" and not any(
                str(ref).startswith("open-yoga-poses:") for ref in source_refs
            ):
                error(f"{prefix}.source: OYP license without OYP sourceRef")
            if source.get("license") == "CC-BY-4.0" and not any(
                str(ref).startswith("fydb:authored:") for ref in source_refs
            ):
                error(f"{prefix}.source: authored license without authored sourceRef")
            if not isinstance(source.get("defaultHoldSec"), int) or source.get("defaultHoldSec", 0) < 1:
                error(f"{prefix}.source: invalid defaultHoldSec")

            classification = pose.classification
            if classification.get("bodyPosition") not in BODY_POSITIONS:
                error(f"{prefix}.classification: invalid bodyPosition")
            for pattern in pose.movement_patterns:
                if pattern not in patterns:
                    error(f"{prefix}.classification: unknown movement pattern {pattern!r}")
            if classification.get("plane") not in PLANES:
                error(f"{prefix}.classification: invalid plane")
            if classification.get("symmetry") not in SYMMETRIES:
                error(f"{prefix}.classification: invalid symmetry")
            if classification.get("intensity") not in INTENSITIES:
                error(f"{prefix}.classification: invalid intensity")
            if classification.get("load") not in LOADS:
                error(f"{prefix}.classification: invalid load")
            if classification.get("status") not in {"provisional", "reviewed", "pending"}:
                error(f"{prefix}.classification: invalid status")

            annotation = pose.annotation
            for group in ("directMuscles", "indirectMuscles", "stabilizers"):
                for muscle in _as_list(annotation.get(group)):
                    if muscle not in muscles:
                        error(f"{prefix}.annotation: unknown {group} muscle {muscle!r}")
            if annotation.get("confidence") not in CONFIDENCES:
                error(f"{prefix}.annotation: invalid confidence")
            if annotation.get("reviewStatus") not in REVIEW_STATUSES:
                error(f"{prefix}.annotation: invalid reviewStatus")
            for flag in pose.safety_flags:
                if flag not in SAFETY_FLAGS:
                    error(f"{prefix}.annotation: unknown safety flag {flag!r}")
            for reference_id in _as_list(annotation.get("evidenceRefs")):
                if reference_id not in evidence:
                    error(f"{prefix}.annotation: unknown evidence {reference_id!r}")

            media_entry = pose.media
            if media_entry.get("status") not in MEDIA_STATUSES:
                error(f"{prefix}.media: invalid status")
            for media_id in _as_list(media_entry.get("mediaIds")):
                if media_id not in media:
                    error(f"{prefix}.media: unknown mediaId {media_id!r}")
            primary = media_entry.get("primaryMediaId")
            if primary is not None and primary not in media:
                error(f"{prefix}.media: unknown primaryMediaId {primary!r}")

            self._validate_localized(prefix, "localizedNames", data.get("localizedNames"), locales, error)
            self._validate_localized(prefix, "localizedInstructions", data.get("localizedInstructions"), locales, error)
            variant_of = data.get("variantOf")
            if variant_of is not None and variant_of not in self.poses:
                error(f"{prefix}: unknown variantOf {variant_of!r}")

        for flow_id, flow in self.flows.items():
            prefix = f"flows.{flow_id}"
            if flow.data.get("flowId") != flow_id:
                error(f"{prefix}: flowId/key mismatch")
            if not _required_string(flow.data, "title"):
                error(f"{prefix}: missing title")
            if not isinstance(flow.data.get("estimatedSec"), int) or flow.estimated_sec < 1:
                error(f"{prefix}: invalid estimatedSec")
            if not _required_string(flow.data, "source"):
                error(f"{prefix}: missing source")
            if not _required_string(flow.data, "license"):
                error(f"{prefix}: missing license")
            if not flow.steps:
                error(f"{prefix}: empty steps")
            for index, step in enumerate(flow.steps, 1):
                if step.get("poseId") not in self.poses:
                    error(f"{prefix}.steps[{index}]: unknown poseId {step.get('poseId')!r}")
                if not isinstance(step.get("holdSec"), int) or step.get("holdSec", 0) < 1:
                    error(f"{prefix}.steps[{index}]: invalid holdSec")
                if step.get("side") not in SIDES:
                    error(f"{prefix}.steps[{index}]: invalid side")
                if not _required_string(step, "cue"):
                    error(f"{prefix}.steps[{index}]: missing cue")
            if not flow.duration_matches:
                error(f"{prefix}: step total {flow.total_sec}s != estimatedSec {flow.estimated_sec}s")

        for routine_id, routine in self.routines.items():
            prefix = f"routines.{routine_id}"
            if routine.data.get("routineId") != routine_id:
                error(f"{prefix}: routineId/key mismatch")
            if not _required_string(routine.data, "title"):
                error(f"{prefix}: missing title")
            if not isinstance(routine.data.get("minutes"), int) or routine.minutes < 1:
                error(f"{prefix}: invalid minutes")
            if not _required_string(routine.data, "level"):
                error(f"{prefix}: missing level")
            if not isinstance(routine.data.get("intent"), list):
                error(f"{prefix}: intent must be an array")
            if not isinstance(routine.data.get("provenance"), dict):
                error(f"{prefix}: provenance must be an object")
            evidence_block = routine.evidence
            if not isinstance(evidence_block, dict):
                error(f"{prefix}: evidence must be an object")
                evidence_block = {}
            if not _required_string(evidence_block, "level"):
                error(f"{prefix}: evidence.level missing")
            for field in ("scienceCitationIDs", "safetyCitationIDs"):
                for reference_id in _as_list(evidence_block.get(field)):
                    if reference_id not in evidence:
                        error(f"{prefix}: unknown {field} {reference_id!r}")
            if not routine.steps:
                error(f"{prefix}: empty steps")
            for index, step in enumerate(routine.steps, 1):
                has_pose = "poseId" in step
                has_flow = "flowId" in step
                if has_pose == has_flow:
                    error(f"{prefix}.steps[{index}]: must have exactly one of poseId/flowId")
                if has_pose and step.get("poseId") not in self.poses:
                    error(f"{prefix}.steps[{index}]: unknown poseId {step.get('poseId')!r}")
                if has_flow and step.get("flowId") not in self.flows:
                    error(f"{prefix}.steps[{index}]: unknown flowId {step.get('flowId')!r}")
                if not isinstance(step.get("holdSec"), int) or step.get("holdSec", 0) < 1:
                    error(f"{prefix}.steps[{index}]: invalid holdSec")
                rounds = step.get("rounds", 1)
                if not isinstance(rounds, int) or rounds < 1:
                    error(f"{prefix}.steps[{index}]: invalid rounds")
                if step.get("side") not in SIDES:
                    error(f"{prefix}.steps[{index}]: invalid side")
                if not _required_string(step, "section"):
                    error(f"{prefix}.steps[{index}]: missing section")
                if not _required_string(step, "cue"):
                    error(f"{prefix}.steps[{index}]: missing cue")
            if not routine.duration_matches:
                error(f"{prefix}: step total {routine.total_sec}s != minutes {routine.minutes}min")
            self._validate_localized(
                prefix, "localizedRoutines", routine.data.get("localizedRoutines"), locales, error
            )

        if not isinstance(doc.get("evidence"), dict):
            error("evidence: missing")
        else:
            if not isinstance(doc["evidence"].get("claims"), dict):
                error("evidence.claims: must be an object")
            if not isinstance(evidence, dict):
                error("evidence.references: must be an object")
            for reference_id, reference in evidence.items():
                prefix = f"evidence.references.{reference_id}"
                if not isinstance(reference, dict):
                    error(f"{prefix}: must be an object")
                    continue
                if reference.get("id") != reference_id:
                    error(f"{prefix}: id/key mismatch")
                if not _required_string(reference, "title"):
                    error(f"{prefix}: missing title")
                if not isinstance(reference.get("year"), int):
                    error(f"{prefix}: missing year")
                if not _required_string(reference, "type"):
                    error(f"{prefix}: missing type")
                if not any(_required_string(reference, field) for field in ("doi", "pmid", "url")):
                    error(f"{prefix}: needs a DOI, PMID, or URL")

        for media_id, entry in media.items():
            prefix = f"media.{media_id}"
            if not isinstance(entry, dict):
                error(f"{prefix}: must be an object")
                continue
            if entry.get("mediaId") != media_id:
                error(f"{prefix}: mediaId/key mismatch")
            # A record belongs to a pose, or is the cover of a routine.
            if "routineId" in entry:
                if "poseId" in entry:
                    error(f"{prefix}: has both poseId and routineId")
                if entry["routineId"] not in self.routines:
                    error(f"{prefix}: unknown routineId {entry['routineId']!r}")
            elif entry.get("poseId") not in self.poses:
                error(f"{prefix}: unknown poseId {entry.get('poseId')!r}")
            for field in (
                "type", "source", "filePageUrl", "sourceUrl", "author", "license",
                "licenseUrl", "attributionText", "sha256", "mimeType", "altText",
                "modelReleaseStatus", "reviewStatus", "status",
            ):
                if not _required_string(entry, field):
                    error(f"{prefix}: missing {field}")
            license_name = str(entry.get("license", "")).upper()
            if any(token in license_name for token in DISALLOWED_MEDIA_LICENSES):
                error(f"{prefix}: disallowed media license {entry.get('license')!r}")
            if entry.get("status") not in MEDIA_STATUSES:
                error(f"{prefix}: invalid status")

        translations = self.translations
        if not isinstance(translations, dict):
            error("translations: must be an object")
        else:
            manifest = translations.get("manifest")
            if manifest is not None:
                if not isinstance(manifest, dict):
                    error("translations.manifest: must be an object")
                elif set(_as_list(manifest.get("supportedLocales"))) != locales:
                    error("translations.manifest.supportedLocales mismatch")
            for field in ("catalogs", "instructionCatalogs"):
                catalogs = translations.get(field, {})
                if not isinstance(catalogs, dict):
                    error(f"translations.{field}: must be an object")
                    continue
                for locale in catalogs:
                    if locale not in locales:
                        error(f"translations.{field}: unsupported locale {locale!r}")

        return errors

    @staticmethod
    def _validate_localized(
        prefix: str,
        field: str,
        entries: Any,
        locales: set[str],
        error: Any,
    ) -> None:
        if entries is None:
            return
        if not isinstance(entries, dict):
            error(f"{prefix}.{field}: must be an object")
            return
        for locale, entry in entries.items():
            if locale not in locales:
                error(f"{prefix}.{field}: unsupported locale {locale!r}")
            if not isinstance(entry, dict):
                error(f"{prefix}.{field}.{locale}: must be an object")
                continue
            if entry.get("reviewStatus") not in REVIEW_STATUSES:
                error(f"{prefix}.{field}.{locale}: invalid reviewStatus")
            source_refs = _as_list(entry.get("sourceRefs"))
            if not source_refs or not all(isinstance(ref, str) and ref for ref in source_refs):
                error(f"{prefix}.{field}.{locale}: missing sourceRefs")
            if field == "localizedNames":
                if not _required_string(entry, "preferred"):
                    error(f"{prefix}.{field}.{locale}: missing preferred name")
                if not isinstance(entry.get("aliases"), list):
                    error(f"{prefix}.{field}.{locale}: aliases must be an array")
            elif field == "localizedInstructions":
                if not isinstance(entry.get("description"), str):
                    error(f"{prefix}.{field}.{locale}: missing description")
            elif field == "localizedRoutines":
                if not _required_string(entry, "title"):
                    error(f"{prefix}.{field}.{locale}: missing title")


def locale_chain(locale: str | None = None) -> list[str]:
    """Public helper mirroring the package fallback order."""
    return locale_candidates(normalize_locale(locale))
