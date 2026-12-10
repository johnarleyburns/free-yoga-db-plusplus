"""The fydbpp command-line interface."""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any, Iterable

from . import Database, __version__
from .database import default_database_path


def _dump(value: Any, as_json: bool) -> None:
    if as_json:
        sys.stdout.write(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
        return
    if isinstance(value, str):
        sys.stdout.write(value.rstrip() + "\n")
    else:
        print(value)


def _database(args: argparse.Namespace) -> Database:
    path = getattr(args, "db", None)
    return Database.load(path) if path else Database.load(default_database_path())


def _pose_summary(pose: Any, locale: str) -> str:
    muscles = ", ".join(pose.direct_muscles) or "none"
    patterns = ", ".join(pose.movement_patterns) or "pending"
    flags = ", ".join(pose.safety_flags) or "none"
    return (
        f"{pose.pose_id}  {pose.preferred_name(locale)}"
        f"{f' ({pose.sanskrit})' if pose.sanskrit else ''}\n"
        f"  category: {pose.category or 'unknown'}\n"
        f"  patterns: {patterns}\n"
        f"  direct muscles: {muscles}\n"
        f"  safety flags: {flags}\n"
        f"  review: {pose.review_status}; media: {pose.media.get('status', 'unknown')}"
    )


def _routine_summary(routine: Any, locale: str) -> str:
    return (
        f"{routine.routine_id}  {routine.localized_title(locale)}\n"
        f"  {routine.minutes} min ({routine.total_sec}s), {routine.level}\n"
        f"  intent: {', '.join(routine.intent) or 'none'}\n"
        f"  steps: {len(routine.steps)}; evidence: {routine.evidence.get('level', 'none')}"
    )


def _cmd_info(args: argparse.Namespace) -> int:
    db = _database(args)
    metadata = db.metadata
    counts = metadata.get("counts", {})
    localization = metadata.get("localization", {})
    if args.as_json:
        _dump({
            "schemaVersion": db.schema_version,
            "releaseStatus": db.release_status,
            "counts": counts,
            "licenses": db.licenses,
            "locales": db.locales,
            "defaultLocale": db.default_locale,
            "fallbackPolicy": localization.get("fallbackPolicy"),
        }, True)
        return 0
    print(f"Free Yoga DB++ {db.schema_version} ({db.release_status or 'release'})")
    print(f"Poses: {counts.get('poses', len(db.poses))}")
    print(f"Routines: {counts.get('routines', len(db.routines))}")
    print(f"Flows: {counts.get('flows', len(db.flows))}")
    print(f"Evidence references: {counts.get('evidenceReferences', len(db.evidence_references))}")
    print(f"Media: {counts.get('media', len(db.media))}")
    print(f"Locales: {len(db.locales)} ({', '.join(db.locales)})")
    print(f"Fallback: {localization.get('fallbackPolicy', 'locale -> base language -> en')}")
    print(f"Code: {db.licenses.get('code', 'MIT')}; data: {db.licenses.get('database', 'CC-BY-SA-4.0')}")
    return 0


def _cmd_poses(args: argparse.Namespace) -> int:
    db = _database(args)
    results = db.search_poses(
        args.query or "",
        args.locale,
        muscle=args.muscle,
        pattern=args.pattern,
        limit=args.limit,
    )
    if args.as_json:
        _dump([
            {
                "poseId": pose.pose_id,
                "name": pose.preferred_name(args.locale),
                "sanskrit": pose.sanskrit,
                "category": pose.category,
                "movementPatterns": pose.movement_patterns,
                "directMuscles": pose.direct_muscles,
                "safetyFlags": pose.safety_flags,
                "reviewStatus": pose.review_status,
                "mediaStatus": pose.media.get("status"),
            }
            for pose in results
        ], True)
        return 0
    for pose in results:
        print(f"{pose.pose_id}\t{pose.preferred_name(args.locale)}\t{pose.category or '-'}")
    print(f"{len(results)} pose(s)")
    return 0


def _cmd_pose(args: argparse.Namespace) -> int:
    db = _database(args)
    pose = db.pose(args.pose_id)
    if args.as_json:
        _dump(pose.to_dict(), True)
        return 0
    print(_pose_summary(pose, args.locale))
    description = pose.description(args.locale)
    if description:
        print(f"\n{description}")
    if pose.alignment_cues(args.locale):
        print("\nCues:")
        for cue in pose.alignment_cues(args.locale):
            print(f"  - {cue}")
    if pose.avoid_if(args.locale):
        print("\nAvoid if:")
        for item in pose.avoid_if(args.locale):
            print(f"  - {item}")
    return 0


def _cmd_routines(args: argparse.Namespace) -> int:
    db = _database(args)
    results = db.search_routines(
        args.query or "",
        args.locale,
        intent=args.intent,
        level=args.level,
        limit=args.limit,
    )
    if args.as_json:
        _dump([
            {
                "routineId": routine.routine_id,
                "title": routine.localized_title(args.locale),
                "minutes": routine.minutes,
                "level": routine.level,
                "intent": routine.intent,
                "evidenceLevel": routine.evidence.get("level"),
            }
            for routine in results
        ], True)
        return 0
    for routine in results:
        print(
            f"{routine.routine_id}\t{routine.minutes} min\t{routine.level}\t"
            f"{routine.localized_title(args.locale)}"
        )
    print(f"{len(results)} routine(s)")
    return 0


def _cmd_routine(args: argparse.Namespace) -> int:
    db = _database(args)
    routine = db.routine(args.routine_id)
    if args.expand:
        expanded = routine.expand(db)
        payload = [
            {
                "index": step.index,
                "section": step.section,
                "poseId": step.pose.pose_id,
                "poseName": step.pose.preferred_name(args.locale),
                "holdSec": step.hold_sec,
                "side": step.side,
                "cue": step.cue,
                "round": step.round_index,
                "flowId": step.flow_id,
            }
            for step in expanded
        ]
        if args.as_json:
            _dump(payload, True)
        else:
            for step in expanded:
                print(
                    f"{step.index:3d}  {step.hold_sec:4d}s  {step.pose.pose_id:32s} "
                    f"{step.side:5s}  {step.cue}"
                )
            print(f"{len(expanded)} expanded step(s); {sum(s.hold_sec for s in expanded)}s")
        return 0
    if args.as_json:
        _dump(routine.data, True)
        return 0
    print(_routine_summary(routine, args.locale))
    print("\nSteps:")
    for index, step in enumerate(routine.steps, 1):
        target = step.get("poseId") or f"flow:{step.get('flowId')}"
        rounds = step.get("rounds", 1)
        suffix = f" x{rounds}" if rounds != 1 else ""
        print(f"  {index:2d}. {step.get('section', '-'):18s} {target} {step.get('holdSec')}s{suffix}")
    if not routine.duration_matches:
        print(
            f"\nWARNING: steps total {routine.total_sec}s, declared {routine.declared_sec}s",
            file=sys.stderr,
        )
    return 0


def _cmd_flows(args: argparse.Namespace) -> int:
    db = _database(args)
    if args.flow_id:
        flow = db.flow(args.flow_id)
        if args.as_json:
            _dump(flow.data, True)
            return 0
        print(f"{flow.flow_id}  {flow.title}")
        print(f"  {flow.estimated_sec}s; {len(flow.steps)} steps")
        for index, step in enumerate(flow.steps, 1):
            print(f"  {index:2d}. {step.get('poseId')} {step.get('holdSec')}s {step.get('side', 'none')}")
        return 0
    if args.as_json:
        _dump([
            {"flowId": flow.flow_id, "title": flow.title, "estimatedSec": flow.estimated_sec, "steps": len(flow.steps)}
            for flow in db.flows.values()
        ], True)
        return 0
    for flow in db.flows.values():
        print(f"{flow.flow_id}\t{flow.estimated_sec}s\t{flow.title}")
    return 0


def _cmd_search(args: argparse.Namespace) -> int:
    db = _database(args)
    poses = db.search_poses(args.query, args.locale, limit=args.limit)
    routines = db.search_routines(args.query, args.locale, limit=args.limit)
    if args.as_json:
        _dump({
            "poses": [
                {"poseId": pose.pose_id, "name": pose.preferred_name(args.locale)}
                for pose in poses
            ],
            "routines": [
                {"routineId": routine.routine_id, "title": routine.localized_title(args.locale)}
                for routine in routines
            ],
        }, True)
        return 0
    print("Poses:")
    for pose in poses:
        print(f"  {pose.pose_id}\t{pose.preferred_name(args.locale)}")
    print("Routines:")
    for routine in routines:
        print(f"  {routine.routine_id}\t{routine.localized_title(args.locale)}")
    return 0


def _cmd_evidence(args: argparse.Namespace) -> int:
    db = _database(args)
    if args.reference_id:
        reference = db.evidence(args.reference_id)
        _dump(reference if args.as_json else _evidence_text(args.reference_id, reference), args.as_json)
        return 0
    if args.as_json:
        _dump(db.evidence_references, True)
        return 0
    for reference_id in sorted(db.evidence_references):
        reference = db.evidence_references[reference_id]
        print(f"{reference_id}\t{reference.get('year', '?')}\t{reference.get('title', '')}")
    return 0


def _evidence_text(reference_id: str, reference: dict[str, Any]) -> str:
    lines = [f"{reference_id}: {reference.get('title', '')}"]
    for field in ("authors", "journal", "year", "doi", "pmid", "pmcid", "url", "type", "claimScope"):
        if reference.get(field):
            lines.append(f"  {field}: {reference[field]}")
    return "\n".join(lines)


def _cmd_locales(args: argparse.Namespace) -> int:
    from .localization import locale_candidates

    db = _database(args)
    if args.as_json:
        _dump({
            "defaultLocale": db.default_locale,
            "supportedLocales": db.locales,
            "chains": {locale: locale_candidates(locale) for locale in db.locales},
        }, True)
        return 0
    print(f"Default: {db.default_locale}")
    for locale in db.locales:
        print(f"  {locale:8s} -> {' -> '.join(locale_candidates(locale))}")
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    db = _database(args)
    errors = db.validate()
    schema_errors: list[str] = []
    schema_path = None
    if args.schema:
        schema_path = Path(args.schema)
    elif args.schema_default:
        candidate = Path(__file__).resolve().parents[3] / "schemas/free-yoga-db-plusplus.schema.json"
        if candidate.is_file():
            schema_path = candidate
    if schema_path:
        try:
            import jsonschema
        except ImportError:
            print("jsonschema is required for --schema", file=sys.stderr)
            return 2
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        validator = jsonschema.Draft202012Validator(schema)
        schema_errors = [
            f"{'/'.join(str(part) for part in error.path) or '<root>'}: {error.message}"
            for error in sorted(validator.iter_errors(db.document), key=lambda e: list(e.path))
        ]
    all_errors = errors + schema_errors
    if all_errors:
        for message in all_errors:
            print(f"ERROR: {message}", file=sys.stderr)
        print(f"{len(all_errors)} error(s)", file=sys.stderr)
        return 1
    print(f"OK: {len(db.poses)} poses, {len(db.routines)} routines, {len(db.flows)} flows")
    if schema_path:
        print(f"Schema: {schema_path}")
    return 0


def _pose_row(pose: Any) -> dict[str, Any]:
    return {
        "pose_id": pose.pose_id,
        "name": pose.source.get("name", ""),
        "sanskrit": pose.sanskrit,
        "category": pose.category,
        "description": pose.source.get("description", ""),
        "body_position": pose.classification.get("bodyPosition", ""),
        "movement_patterns": "|".join(pose.movement_patterns),
        "plane": pose.classification.get("plane", ""),
        "symmetry": pose.classification.get("symmetry", ""),
        "intensity": pose.classification.get("intensity", ""),
        "load": pose.classification.get("load", ""),
        "direct_muscles": "|".join(pose.direct_muscles),
        "indirect_muscles": "|".join(pose.indirect_muscles),
        "stabilizers": "|".join(pose.stabilizers),
        "confidence": pose.annotation.get("confidence", ""),
        "safety_flags": "|".join(pose.safety_flags),
        "review_status": pose.review_status,
        "license": pose.source.get("license", ""),
        "source_refs": "|".join(str(ref) for ref in pose.source.get("sourceRefs", [])),
    }


def _routine_row(routine: Any) -> dict[str, Any]:
    evidence = routine.evidence
    return {
        "routine_id": routine.routine_id,
        "title": routine.title,
        "minutes": routine.minutes,
        "level": routine.level,
        "intent": "|".join(routine.intent),
        "evidence_level": evidence.get("level", ""),
        "science_citation_ids": "|".join(evidence.get("scienceCitationIDs", [])),
        "safety_citation_ids": "|".join(evidence.get("safetyCitationIDs", [])),
        "license": routine.data.get("provenance", {}).get("license", ""),
    }


def _write_csv(path: Path, rows: Iterable[dict[str, Any]], fieldnames: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _cmd_export(args: argparse.Namespace) -> int:
    db = _database(args)
    output = Path(args.output)
    pose_rows = [_pose_row(pose) for pose in db.poses.values()]
    routine_rows = [_routine_row(routine) for routine in db.routines.values()]
    routine_step_rows = []
    for routine in db.routines.values():
        for index, step in enumerate(routine.steps, 1):
            routine_step_rows.append({
                "routine_id": routine.routine_id,
                "step_index": index,
                "section": step.get("section", ""),
                "pose_id": step.get("poseId", ""),
                "flow_id": step.get("flowId", ""),
                "hold_sec": step.get("holdSec", 0),
                "rounds": step.get("rounds", 1),
                "side": step.get("side", "none"),
                "cue": step.get("cue", ""),
            })
    flow_rows = [{
        "flow_id": flow.flow_id,
        "title": flow.title,
        "estimated_sec": flow.estimated_sec,
        "steps": len(flow.steps),
        "source": flow.data.get("source", ""),
        "license": flow.data.get("license", ""),
    } for flow in db.flows.values()]
    flow_step_rows = []
    for flow in db.flows.values():
        for index, step in enumerate(flow.steps, 1):
            flow_step_rows.append({
                "flow_id": flow.flow_id,
                "step_index": index,
                "pose_id": step.get("poseId", ""),
                "hold_sec": step.get("holdSec", 0),
                "side": step.get("side", "none"),
                "cue": step.get("cue", ""),
            })
    evidence_rows = []
    for reference_id, reference in db.evidence_references.items():
        evidence_rows.append({
            "reference_id": reference_id,
            "title": reference.get("title", ""),
            "authors": reference.get("authors", ""),
            "year": reference.get("year", ""),
            "journal": reference.get("journal", ""),
            "doi": reference.get("doi", ""),
            "pmid": reference.get("pmid", ""),
            "pmcid": reference.get("pmcid", ""),
            "url": reference.get("url", ""),
            "type": reference.get("type", ""),
            "claim_scope": reference.get("claimScope", ""),
        })
    media_rows = [{
        "media_id": media_id,
        "pose_id": entry.get("poseId", ""),
        "type": entry.get("type", ""),
        "source": entry.get("source", ""),
        "license": entry.get("license", ""),
        "status": entry.get("status", ""),
    } for media_id, entry in db.media.items()]

    if args.format == "csv":
        if output.suffix.lower() == ".csv":
            print("CSV export needs a directory, not a .csv file", file=sys.stderr)
            return 2
        output.mkdir(parents=True, exist_ok=True)
        tables = {
            "poses.csv": (pose_rows, list(pose_rows[0]) if pose_rows else []),
            "routines.csv": (routine_rows, list(routine_rows[0]) if routine_rows else []),
            "routine_steps.csv": (routine_step_rows, list(routine_step_rows[0]) if routine_step_rows else []),
            "flows.csv": (flow_rows, list(flow_rows[0]) if flow_rows else []),
            "flow_steps.csv": (flow_step_rows, list(flow_step_rows[0]) if flow_step_rows else []),
            "evidence.csv": (evidence_rows, list(evidence_rows[0]) if evidence_rows else []),
            "media.csv": (media_rows, ["media_id", "pose_id", "type", "source", "license", "status"]),
        }
        for filename, (rows, fields) in tables.items():
            _write_csv(output / filename, rows, fields)
        print(f"wrote {len(tables)} CSV tables to {output}")
        return 0

    if args.format == "sqlite":
        output.parent.mkdir(parents=True, exist_ok=True)
        if output.exists():
            output.unlink()
        connection = sqlite3.connect(output)
        try:
            with connection:
                connection.execute(
                    "CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)"
                )
                connection.executemany(
                    "INSERT INTO metadata (key, value) VALUES (?, ?)",
                    [
                        ("schemaVersion", db.schema_version),
                        ("releaseStatus", db.release_status),
                        ("databaseLicense", str(db.licenses.get("database", ""))),
                        ("payload", json.dumps(db.document, ensure_ascii=False)),
                    ],
                )
                for table, rows in (
                    ("poses", pose_rows),
                    ("routines", routine_rows),
                    ("routine_steps", routine_step_rows),
                    ("flows", flow_rows),
                    ("flow_steps", flow_step_rows),
                    ("evidence", evidence_rows),
                    ("media", media_rows),
                ):
                    if not rows:
                        continue
                    columns = list(rows[0])
                    connection.execute(
                        f"CREATE TABLE {table} ({', '.join(column + ' TEXT' for column in columns)})"
                    )
                    connection.executemany(
                        f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join('?' for _ in columns)})",
                        [
                            tuple(
                                json.dumps(row[column], ensure_ascii=False)
                                if isinstance(row[column], (list, dict)) else row[column]
                                for column in columns
                            )
                            for row in rows
                        ],
                    )
        finally:
            connection.close()
        print(f"wrote SQLite database to {output}")
        return 0

    print(f"unsupported format: {args.format}", file=sys.stderr)
    return 2


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--db",
        default=argparse.SUPPRESS,
        help="path to the database JSON (default: FYDBPP_DB or repository preview)",
    )
    common.add_argument("--locale", default=argparse.SUPPRESS, help="BCP-47 locale (default: en)")
    common.add_argument("--json", dest="as_json", action="store_true", default=argparse.SUPPRESS, help="emit JSON")

    parser = argparse.ArgumentParser(
        prog="fydbpp",
        description="Free Yoga DB++ reference CLI",
        parents=[common],
    )
    parser.add_argument("--version", action="version", version=f"fydbpp {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    info = subparsers.add_parser("info", parents=[common], help="database metadata and counts")
    info.set_defaults(func=_cmd_info)

    poses = subparsers.add_parser("poses", parents=[common], help="list or filter poses")
    poses.add_argument("query", nargs="?", default="")
    poses.add_argument("--muscle")
    poses.add_argument("--pattern")
    poses.add_argument("--limit", type=int)
    poses.set_defaults(func=_cmd_poses)

    pose = subparsers.add_parser("pose", parents=[common], help="show one pose")
    pose.add_argument("pose_id")
    pose.set_defaults(func=_cmd_pose)

    routines = subparsers.add_parser("routines", parents=[common], help="list or filter routines")
    routines.add_argument("query", nargs="?", default="")
    routines.add_argument("--intent")
    routines.add_argument("--level")
    routines.add_argument("--limit", type=int)
    routines.set_defaults(func=_cmd_routines)

    routine = subparsers.add_parser("routine", parents=[common], help="show one routine")
    routine.add_argument("routine_id")
    routine.add_argument("--expand", action="store_true", help="expand flows and rounds")
    routine.set_defaults(func=_cmd_routine)

    flows = subparsers.add_parser("flows", parents=[common], help="list flows or show one")
    flows.add_argument("flow_id", nargs="?")
    flows.set_defaults(func=_cmd_flows)

    search = subparsers.add_parser("search", parents=[common], help="search poses and routines")
    search.add_argument("query")
    search.add_argument("--limit", type=int)
    search.set_defaults(func=_cmd_search)

    evidence = subparsers.add_parser("evidence", parents=[common], help="list or show evidence")
    evidence.add_argument("reference_id", nargs="?")
    evidence.set_defaults(func=_cmd_evidence)

    locales = subparsers.add_parser("locales", parents=[common], help="show locale fallback chains")
    locales.set_defaults(func=_cmd_locales)

    validate = subparsers.add_parser("validate", parents=[common], help="validate the database")
    validate.add_argument("--schema", help="JSON Schema path")
    validate.add_argument(
        "--schema-default",
        action="store_true",
        help="also use schemas/free-yoga-db-plusplus.schema.json from a source checkout",
    )
    validate.set_defaults(func=_cmd_validate)

    export = subparsers.add_parser("export", parents=[common], help="export CSV or SQLite")
    export.add_argument("--format", choices=["csv", "sqlite"], required=True)
    export.add_argument("--output", required=True)
    export.set_defaults(func=_cmd_export)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "locale"):
        args.locale = "en"
    if not hasattr(args, "as_json"):
        args.as_json = False
    try:
        return int(args.func(args))
    except (FileNotFoundError, KeyError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
