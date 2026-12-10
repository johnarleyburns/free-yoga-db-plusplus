"""Shared constructors for authored Free Yoga DB++ content.

These records are original fydb++ authoring: descriptions, cues, safety text,
classification, and provisional muscle annotations. They do not copy Open Yoga
Poses prose. The generated database containing these records is distributed as
CC BY-SA 4.0 because it also contains OYP-derived content.
"""

from __future__ import annotations

AUTHORED_AT = "2026-12-10"
SOURCE_REF = f"fydb:authored:{AUTHORED_AT}"
DEFAULT_LICENSE = "CC-BY-4.0"


def pose(
    pose_id: str,
    name: str,
    sanskrit: str,
    category: str,
    body_position: str,
    movement_patterns: list[str],
    plane: str,
    symmetry: str,
    intensity: str,
    direct: list[str],
    indirect: list[str],
    stabilizers: list[str],
    hold: int,
    description: str,
    good_for: str,
    cues: list[str],
    *,
    alt_names: list[str] | None = None,
    breath: str = "Breathe steadily; do not force the range.",
    props: list[str] | None = None,
    modifications: list[str] | None = None,
    deepen: list[str] | None = None,
    avoid_if: list[str] | None = None,
    mistakes: list[str] | None = None,
    safety_flags: list[str] | None = None,
    load: str = "bodyweight",
    variant_of: str | None = None,
    variant_note: str | None = None,
    confidence: str = "low",
    review_status: str = "provisional",
) -> dict:
    """Build one authored pose record in the planned fydb++ shape."""
    if not pose_id or not name or not description or not cues:
        raise ValueError(f"incomplete authored pose: {pose_id!r}")

    alt = alt_names or []
    props = props or []
    modifications = modifications or [
        "Use a wall or chair for support.",
        "Reduce the depth of the pose.",
    ]
    deepen = deepen or ["Breathe slowly and stay within a comfortable range."]
    avoid_if = avoid_if or ["Stop for sharp pain, dizziness, or numbness."]
    mistakes = mistakes or ["Holding the breath.", "Forcing the end range."]
    safety_flags = safety_flags or []

    source_refs = [SOURCE_REF]
    if variant_of:
        source_refs.append(f"variant-of:{variant_of}")

    record = {
        "poseId": pose_id,
        "source": {
            "name": name,
            "sanskrit": sanskrit,
            "altNames": alt,
            "category": category,
            "description": description,
            "goodFor": good_for,
            "breathCue": breath,
            "props": props,
            "modifications": modifications,
            "deepen": deepen,
            "avoidIf": avoid_if,
            "commonMistakes": mistakes,
            "alignmentCues": cues,
            "defaultHoldSec": hold,
            "sourceRefs": source_refs,
            "license": DEFAULT_LICENSE,
            "provenance": (
                "Original fydb++ description, cues, classification, and "
                f"provisional annotation authored {AUTHORED_AT}; no "
                "third-party prose copied."
            ),
        },
        "classification": {
            "bodyPosition": body_position,
            "movementPatterns": movement_patterns,
            "plane": plane,
            "symmetry": symmetry,
            "intensity": intensity,
            "load": load,
            "props": props,
            "status": "provisional",
        },
        "annotation": {
            "directMuscles": direct,
            "indirectMuscles": indirect,
            "stabilizers": stabilizers,
            "confidence": confidence,
            "evidenceRefs": [],
            "safetyFlags": safety_flags,
            "reviewStatus": review_status,
        },
        "media": {
            "primaryMediaId": None,
            "mediaIds": [],
            "status": "no-media",
            "note": (
                "No approved 2D media yet; queued for Wikimedia Commons or "
                "original illustration review in M3."
            ),
        },
        "localizedNames": {},
        "localizedInstructions": {},
    }

    if variant_of:
        record["variantOf"] = variant_of
        record["variantNote"] = variant_note or (
            f"Authored variation of `{variant_of}`; use the base record for "
            "the common shape and this record for the variation."
        )

    return record
