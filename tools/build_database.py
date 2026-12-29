#!/usr/bin/env python3
"""Build a preview fydb++ database from the OYP snapshot and authored content.

Output: generated/free-yoga-db-plusplus.preview.json

The preview is intentionally explicit about provisional classification: OYP
records keep their CC BY-SA 4.0 license, movement classification is derived by
keyword rules, and muscle annotations are low-confidence mapping of OYP
free-text labels. It is a pipeline artifact, not a v0.1 release.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from build_translations import apply_translations

ROOT = Path(__file__).resolve().parent.parent
GENERATED = ROOT / "generated/free-yoga-db-plusplus.preview.json"

MUSCLES = [
    "abdominals", "abductors", "adductors", "biceps", "calves", "chest",
    "forearms", "glutes", "hamstrings", "lats", "lower_back", "middle_back",
    "neck", "quadriceps", "shoulders", "traps", "triceps", "tibialis",
    "rotator_cuff", "hip_flexors",
]

MOVEMENTS = [
    "squat", "lunge", "hip_hinge", "horizontal_push", "vertical_push",
    "horizontal_pull", "vertical_pull", "shoulder_flexion",
    "shoulder_extension", "shoulder_abduction", "shoulder_external_rotation",
    "shoulder_internal_rotation", "elbow_flexion", "elbow_extension",
    "hip_abduction", "hip_adduction", "hip_extension", "hip_flexion",
    "hip_external_rotation", "hip_internal_rotation", "knee_extension",
    "knee_flexion", "ankle_dorsiflexion", "ankle_plantarflexion",
    "spinal_flexion", "spinal_extension", "spinal_rotation",
    "lateral_flexion", "forward_fold", "backbend", "twist", "side_bend",
    "hip_opening", "shoulder_opening", "balance", "inversion", "arm_balance",
    "breathwork", "rest", "transition", "core", "shoulder_elevation",
    "shoulder_depression", "neck_flexion", "neck_extension", "neck_rotation",
    "neck_lateral_flexion",
]

BODY_POSITION = {
    "standing": "standing",
    "floor": "floor",
    "arm-balance": "arm_balance",
    "inversion": "inverted",
    "chair": "chair",
    "breath": "breath",
    "transition": "transition",
}

PATTERN_RULES = [
    ("forward_fold", [
        "forward bend", "forward fold", "uttanasana", "paschimottanasana",
        "fold forward", "intense stretch", "seated forward", "standing forward",
        "wide-legged forward", "head to knee", "janu", "kurmasana", "tortoise",
        "child", "balasana", "west stretch", "pada hastasana",
        "downward-facing dog", "downward facing dog", "downward dog",
        "adho mukha shvanasana", "adho mukha svanasana",
    ]),
    ("backbend", [
        "backbend", "wheel", "cobra", "bhujangasana", "bow", "dhanurasana",
        "camel", "ustrasana", "bridge", "setu", "fish", "matsyasana", "locust",
        "shalabhasana", "sphinx", "dancer", "natarajasana", "crescent",
        "urdhva dhanurasana", "kapotasana",
    ]),
    ("twist", ["twist", "matsyendrasana", "parivritta", "revolved", "bharadvaja"]),
    ("side_bend", ["side bend", "parighasana", "chandrasana", "gate pose"]),
    ("balance", [
        "balancing", "tree", "vrksasana", "eagle", "garudasana", "warrior iii",
        "virabhadrasana c", "toe stand", "utthita hasta padangusthasana",
        "dancer", "natarajasana", "one-legged",
    ]),
    ("inversion", [
        "inversion", "headstand", "sirsasana", "shoulderstand", "sarvangasana",
        "plow", "halasana", "legs up", "viparita karani", "handstand",
        "forearm stand", "pincha",
    ]),
    ("arm_balance", [
        "crow", "bakasana", "rooster", "kukkutasana", "shoulder pressing",
        "bhujapidasana", "side plank", "eight-angle", "arm balance",
    ]),
    ("hip_opening", [
        "hip opening", "lotus", "padmasana", "pigeon", "kapotasana",
        "bound angle", "baddha konasana", "cow face", "gomukhasana", "frog",
        "mandukasana", "butterfly", "lizard", "goddess",
    ]),
    ("shoulder_opening", [
        "shoulder opening", "chest opening", "cow face", "gomukhasana",
        "eagle arms",
    ]),
    ("lunge", [
        "lunge", "anjaneyasana", "warrior i", "warrior ii", "crescent",
        "ashwa sanchalanasana",
    ]),
    ("squat", ["chair pose", "utkatasana", "squat", "malasana", "garland"]),
    ("breathwork", [
        "pranayama", "kapalabhati", "bhramari", "ujjayi", "alternate nostril",
        "three-part breath", "box breathing",
    ]),
    ("rest", ["savasana", "corpse", "reclining", "restorative"]),
    ("core", ["boat", "navasana", "plank", "chaturanga", "side plank"]),
    ("transition", ["transition", "jump", "vinyasa"]),
]


def load(path: Path):
    return json.loads(path.read_text())


def _keyword_match(needle: str, text: str) -> bool:
    """Match a keyword/phrase without matching inside a longer word."""
    pattern = r"(?<![a-z0-9])" + re.escape(needle) + r"(?![a-z0-9])"
    return re.search(pattern, text) is not None


def classify_patterns(pose: dict) -> list[str]:
    # Prefer the stable name/Sanskrit/category fields. Description text is only
    # used for multi-word phrases, so "crown" cannot match "crow" and
    # "arms rest" cannot match the rest-pose pattern.
    strong_text = " ".join(
        str(pose.get(k, "")) for k in ("name", "sanskrit", "category")
    ).lower()
    strong_text += " " + " ".join(str(value) for value in pose.get("altNames", []))
    detail_text = " ".join(
        str(pose.get(k, "")) for k in ("description", "goodFor")
    ).lower()
    patterns = [
        name
        for name, needles in PATTERN_RULES
        if any(
            _keyword_match(needle, strong_text)
            or (" " in needle and _keyword_match(needle, detail_text))
            for needle in needles
        )
    ]
    if pose.get("category") == "arm-balance" and "arm_balance" not in patterns:
        patterns.append("arm_balance")
    if pose.get("category") == "inversion" and "inversion" not in patterns:
        patterns.append("inversion")
    if pose.get("category") == "breath" and "breathwork" not in patterns:
        patterns.append("breathwork")
    if pose.get("category") == "transition" and "transition" not in patterns:
        patterns.append("transition")
    # Keep deterministic order and remove duplicates.
    return [p for p in MOVEMENTS if p in set(patterns)]


def infer_plane(patterns: list[str]) -> str:
    if "twist" in patterns:
        return "transverse"
    if "side_bend" in patterns:
        return "frontal"
    if any(p in patterns for p in ("forward_fold", "backbend", "lunge", "squat")):
        return "sagittal"
    return "multi"


def infer_symmetry(pose: dict) -> str:
    text = f"{pose.get('name', '')} {pose.get('sanskrit', '')}".lower()
    if any(w in text for w in ("right", "left", "eka pada", "one-legged", "one legged")):
        return "unilateral"
    if any(w in text for w in ("both", "dwi", "double")):
        return "bilateral"
    return "bilateral"


def infer_intensity(pose: dict) -> str:
    difficulty = pose.get("difficulty")
    if isinstance(difficulty, int):
        if difficulty <= 2:
            return "gentle"
        if difficulty == 3:
            return "moderate"
        return "vigorous"
    category = pose.get("category")
    if category in {"breath", "chair"}:
        return "gentle"
    if category in {"arm-balance", "inversion"}:
        return "vigorous"
    return "moderate"


def safety_flags(pose: dict, patterns: list[str]) -> list[str]:
    text = " ".join(
        str(pose.get(k, "")) for k in ("name", "sanskrit", "description", "avoidIf")
    ).lower()
    flags: set[str] = set()
    if "inversion" in patterns or pose.get("category") == "inversion":
        flags.add("inversion")
    if any(w in text for w in ("headstand", "shoulderstand", "plow", "neck")):
        flags.add("neck_extension")
    if "balance" in patterns:
        flags.add("balance_risk")
    if "wrist" in text:
        flags.add("wrist_load")
    if "knee" in text:
        flags.add("knee_tracking")
    if "pregnancy" in text:
        flags.add("pregnancy_caution")
    if "osteoporosis" in text:
        flags.add("osteoporosis_caution")
    if "recent surgery" in text or "surgery" in text:
        flags.add("recent_surgery_caution")
    return sorted(flags)


URL_LIKE = re.compile(r"^(https?://|www\.)", re.I)
FILE_LIKE = re.compile(r"\.(png|jpe?g|gif|webp|svg)$", re.I)


def clean_sanskrit(value: str) -> str:
    """Drop upstream values that are asset URLs rather than Sanskrit names."""
    text = (value or "").strip()
    if URL_LIKE.match(text) or FILE_LIKE.search(text):
        return ""
    return text


def oyp_pose(pose: dict, muscle_map: dict) -> dict:
    pid = pose["id"]
    patterns = classify_patterns(pose)
    raw_muscles = pose.get("muscles") or []
    direct: list[str] = []
    unmapped: list[str] = []
    for label in raw_muscles:
        entry = muscle_map.get(label)
        if not entry:
            unmapped.append(label)
            continue
        for muscle in entry.get("muscles", []):
            if muscle in MUSCLES and muscle not in direct:
                direct.append(muscle)
    direct = [m for m in MUSCLES if m in set(direct)]
    source = {
        "name": pose.get("name", ""),
        "sanskrit": clean_sanskrit(pose.get("sanskrit", "")),
        "altNames": pose.get("altNames", []),
        "category": pose.get("category", ""),
        "description": pose.get("description", ""),
        "goodFor": pose.get("goodFor", ""),
        "breathCue": pose.get("breathCue", ""),
        "props": pose.get("props", []),
        "modifications": pose.get("modifications", []),
        "deepen": pose.get("deepen", []),
        "avoidIf": pose.get("avoidIf", []),
        "commonMistakes": pose.get("commonMistakes", []),
        "alignmentCues": pose.get("alignmentCues", []),
        "defaultHoldSec": pose.get("defaultHoldSec", 30),
        "sourceRefs": [f"open-yoga-poses:{pid}"],
        "license": "CC-BY-SA-4.0",
        "provenance": (
            "Imported from Open Yoga Poses "
            "(https://github.com/syntithenai/open-yoga-poses), CC BY-SA 4.0. "
            "Classification, muscle mapping, and safety flags added by fydb++."
        ),
    }
    record = {
        "poseId": pid,
        "source": source,
        "classification": {
            "bodyPosition": BODY_POSITION.get(pose.get("category"), "floor"),
            "movementPatterns": patterns,
            "plane": infer_plane(patterns),
            "symmetry": infer_symmetry(pose),
            "intensity": infer_intensity(pose),
            "load": "chair_supported" if pose.get("category") == "chair" else "bodyweight",
            "props": pose.get("props", []),
            "status": "provisional" if patterns else "pending",
        },
        "annotation": {
            "directMuscles": direct,
            "indirectMuscles": [],
            "stabilizers": [],
            "confidence": "low" if direct else "none",
            "evidenceRefs": [],
            "safetyFlags": safety_flags(pose, patterns),
            "reviewStatus": "provisional" if direct else "unreviewed",
            "unmappedSourceLabels": sorted(set(unmapped)),
        },
        "media": {
            "primaryMediaId": None,
            "mediaIds": [],
            "status": "no-media",
            "note": "No approved 2D media yet; queued for Wikimedia/original illustration review.",
        },
        "localizedNames": {},
        "localizedInstructions": {},
    }
    base = pose.get("basePoseId")
    if base and base != pid:
        record["variantOf"] = base
        record["variantNote"] = "Open Yoga Poses basePoseId; not a fydb++ authored variant."
    return record


def main() -> None:
    oyp = load(ROOT / "data/upstream/open-yoga-poses/catalog.json")
    authored_bundle = load(ROOT / "data/poses/authored-poses.json")
    authored = authored_bundle["poses"]
    muscle_map = load(ROOT / "resources/muscle-map.json")["mappings"]
    evidence = load(ROOT / "resources/evidence.json")
    locale_manifest = load(ROOT / "translations/locale-manifest.json")
    media_manifest = load(ROOT / "media/manifest.json")
    media = media_manifest["media"]

    poses = {p["id"]: oyp_pose(p, muscle_map) for p in oyp}
    for pid, record in authored.items():
        if pid in poses:
            raise SystemExit(f"authored pose collides with OYP ID: {pid}")
        poses[pid] = record
    poses = dict(sorted(poses.items()))

    flows = {}
    for path in sorted((ROOT / "data/flows").glob("*.json")):
        flow = load(path)
        flows[flow["flowId"]] = flow
    flows = dict(sorted(flows.items()))

    routines = {}
    for path in sorted((ROOT / "data/routines").glob("*.json")):
        routine = load(path)
        routines[routine["routineId"]] = routine
    routines = dict(sorted(routines.items()))

    for rid, routine in routines.items():
        total = sum(s["holdSec"] * s.get("rounds", 1) for s in routine["steps"])
        if total != routine["minutes"] * 60:
            raise SystemExit(f"{rid}: total {total}s != {routine['minutes']} min")
        for step in routine["steps"]:
            if "poseId" in step and step["poseId"] not in poses:
                raise SystemExit(f"{rid}: missing pose {step['poseId']}")
            if "flowId" in step and step["flowId"] not in flows:
                raise SystemExit(f"{rid}: missing flow {step['flowId']}")
    for fid, flow in flows.items():
        for step in flow["steps"]:
            if step["poseId"] not in poses:
                raise SystemExit(f"{fid}: missing pose {step['poseId']}")
        if sum(s["holdSec"] for s in flow["steps"]) != flow["estimatedSec"]:
            raise SystemExit(f"{fid}: estimatedSec mismatch")

    translation_catalogs = apply_translations(poses, routines)
    translation_count = sum(
        len(entries)
        for group in translation_catalogs.values()
        for entries in group.values()
    )

    by_pose: dict[str, list[str]] = {}
    by_routine: dict[str, list[str]] = {}
    for media_id, entry in media.items():
        if entry.get("status") != "approved":
            raise SystemExit(
                f"media/{media_id}: only approved entries belong in media/manifest.json"
            )
        if "routineId" in entry:
            routine_id = entry["routineId"]
            if "poseId" in entry or routine_id not in routines:
                raise SystemExit(f"media/{media_id}: bad routineId {routine_id!r}")
            by_routine.setdefault(routine_id, []).append(media_id)
            continue
        pose_id = entry.get("poseId")
        if pose_id not in poses:
            raise SystemExit(f"media/{media_id}: unknown poseId {pose_id!r}")
        by_pose.setdefault(pose_id, []).append(media_id)
    for pose_id, pose in poses.items():
        # An entry marked "primary" leads; otherwise order by media ID.
        media_ids = sorted(
            by_pose.get(pose_id, []), key=lambda m: (not media[m].get("primary"), m)
        )
        if media_ids:
            pose["media"] = {
                "primaryMediaId": media_ids[0],
                "mediaIds": media_ids,
                "status": "approved",
                "note": "Approved 2D media from media/manifest.json.",
            }
        else:
            pose["media"] = {
                "primaryMediaId": None,
                "mediaIds": [],
                "status": "no-media",
                "note": "No approved 2D media yet; queued for Wikimedia/original illustration review.",
            }

    for routine_id, media_ids in by_routine.items():
        media_ids.sort(key=lambda m: (not media[m].get("primary"), m))
        routines[routine_id]["media"] = {
            "primaryMediaId": media_ids[0],
            "mediaIds": media_ids,
            "status": "approved",
            "note": "Approved 2D media from media/manifest.json.",
        }

    database = {
        "metadata": {
            "schemaVersion": "0.1.0",
            "releaseStatus": "preview",
            "generatedAt": "2026-12-10T00:00:00Z",
            "upstream": {
                "openYogaPoses": {
                    "repo": "syntithenai/open-yoga-poses",
                    "commit": "36b699fb4c7b05d707094539077a7270bc07f11e",
                    "catalogSha256": "c617498a1da3dca3bf4b6e4b57ac2a18a5f335d94bc1ea5938562bff72e35f16",
                    "license": "CC-BY-SA-4.0",
                }
            },
            "counts": {
                "poses": len(poses),
                "routines": len(routines),
                "flows": len(flows),
                "media": len(media),
                "evidenceReferences": len(evidence["references"]),
            },
            "licenses": {
                "code": "MIT",
                "originalAnnotations": "CC-BY-4.0",
                "openYogaPosesDerived": "CC-BY-SA-4.0",
                "database": "CC-BY-SA-4.0",
            },
            "attribution": {
                "openYogaPoses": (
                    "Pose data from Open Yoga Poses "
                    "(https://github.com/syntithenai/open-yoga-poses), "
                    "CC BY-SA 4.0. Changes: normalized anatomy, movement "
                    "classification, evidence annotations, authored 2D media, "
                    "and routine metadata added by Free Yoga DB++ contributors."
                ),
                "database": (
                    "Free Yoga DB++ database is CC BY-SA 4.0. Code, schemas, "
                    "and tools are MIT. See docs/LICENSING.md."
                ),
            },
            "localization": {
                "defaultLocale": "en",
                "supportedLocales": locale_manifest["supportedLocales"],
                "fallbackPolicy": locale_manifest["fallbackPolicy"],
                "catalogVersion": locale_manifest["schemaVersion"],
                "status": (
                    "complete catalogs loaded; owner-attested review"
                    if translation_count
                    else "schema-ready; translations pending"
                ),
            },
            "notes": [
                "Preview only, not a v0.1 release.",
                "OYP pose descriptions and cues remain CC BY-SA 4.0.",
                "OYP movement classification is keyword-derived; authored classifications are reviewed.",
                "Muscle annotations are low-confidence mappings of OYP free-text labels, not EMG evidence.",
                (
                    "Media manifest is empty; every pose is no-media."
                    if not media
                    else f"{len(media)} approved media record(s) embedded "
                    f"({len(media) - len(by_routine)} pose + {len(by_routine)} routine)."
                ),
                "Translation catalogs cover all supported locales and are owner-reviewed; localized safety text remains English fallback.",
            ],
        },
        "muscleOntology": MUSCLES,
        "movementPatterns": MOVEMENTS,
        "evidence": evidence,
        "poses": poses,
        "flows": flows,
        "routines": routines,
        "media": media,
        "translations": {
            "manifest": locale_manifest,
            "catalogs": translation_catalogs["names"],
            "instructionCatalogs": translation_catalogs["instructions"],
            "routineCatalogs": translation_catalogs["routines"],
        },
    }

    GENERATED.parent.mkdir(parents=True, exist_ok=True)
    GENERATED.write_text(json.dumps(database, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {GENERATED}")
    print(
        f"poses={len(poses)} routines={len(routines)} flows={len(flows)} "
        f"media={len(media)} translationEntries={translation_count}"
    )


if __name__ == "__main__":
    main()
