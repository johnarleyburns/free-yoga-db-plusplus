"""Tests for the fydbpp Python reference package."""

from __future__ import annotations

import copy
import csv
import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from fydbpp import Database, locale_candidates, normalize_locale, searchable
from fydbpp.cli import main
from fydbpp.database import default_database_path

ROOT = Path(__file__).resolve().parents[3]
PREVIEW = ROOT / "generated/free-yoga-db-plusplus.preview.json"
PARITY = ROOT / "fixtures/parity.json"


class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db = Database.load(PREVIEW)

    def test_preview_counts_and_license(self) -> None:
        self.assertEqual(len(self.db.poses), 340)
        self.assertEqual(len(self.db.routines), 8)
        self.assertEqual(len(self.db.flows), 3)
        self.assertEqual(self.db.schema_version, "0.1.0")
        self.assertEqual(self.db.release_status, "preview")
        self.assertEqual(self.db.licenses["database"], "CC-BY-SA-4.0")
        self.assertEqual(self.db.licenses["code"], "MIT")
        self.assertEqual(len(self.db.locales), 15)

    def test_semantic_validation_is_clean(self) -> None:
        self.assertEqual(self.db.validate(), [])

    def test_required_routines_exist(self) -> None:
        expected = {
            "sunrise-salute", "evening-yin", "power-vinyasa",
            "ashtanga-primary", "hot-26", "restorative-sleep",
            "spine-breath-reset", "chair-yoga",
        }
        self.assertEqual(set(self.db.routines), expected)

    def test_routine_durations_match(self) -> None:
        expected = {
            "sunrise-salute": 600, "evening-yin": 1800, "power-vinyasa": 2700,
            "ashtanga-primary": 5400, "hot-26": 5400,
            "restorative-sleep": 2700, "spine-breath-reset": 1200,
            "chair-yoga": 1800,
        }
        for routine_id, seconds in expected.items():
            routine = self.db.routine(routine_id)
            self.assertEqual(routine.total_sec, seconds, routine_id)
            self.assertTrue(routine.duration_matches, routine_id)

    def test_flow_durations_match(self) -> None:
        for flow in self.db.flows.values():
            self.assertTrue(flow.duration_matches, flow.flow_id)
            self.assertGreater(len(flow.steps), 0)

    def test_expand_flow_and_rounds(self) -> None:
        routine = self.db.routine("sunrise-salute")
        expanded = routine.expand(self.db)
        self.assertEqual(len(expanded), 60)
        self.assertEqual(sum(step.hold_sec for step in expanded), 600)
        self.assertTrue(all(step.flow_id for step in expanded))
        self.assertEqual(expanded[0].pose.pose_id, "tadasana-namaskar")
        self.assertEqual(expanded[-1].round_index, 5)
        self.assertEqual(expanded[-1].pose.pose_id, "tadasana-namaskar")

    def test_expand_pose_rounds(self) -> None:
        routine = self.db.routine("ashtanga-primary")
        expanded = routine.expand(self.db)
        self.assertGreater(len(expanded), len(routine.steps))
        self.assertEqual(sum(step.hold_sec for step in expanded), routine.total_sec)
        self.assertTrue(any(step.scaled for step in expanded))

    def test_locale_normalization(self) -> None:
        self.assertEqual(normalize_locale("pt_br"), "pt-BR")
        self.assertEqual(locale_candidates("es-MX"), ["es-MX", "es", "en"])
        self.assertEqual(locale_candidates("zh-TW"), ["zh-TW", "zh-Hant", "zh", "en"])
        self.assertEqual(locale_candidates("en-GB"), ["en-GB", "en"])
        self.assertEqual(locale_candidates("fr_CA"), ["fr-CA", "fr", "en"])

    def test_search_is_diacritic_insensitive(self) -> None:
        self.assertEqual(searchable("Virabhadrāsana"), searchable("virabhadrasana"))
        results = self.db.search_poses("warrior", limit=5)
        self.assertTrue(results)
        self.assertTrue(any("warrior" in pose.preferred_name().casefold() for pose in results))
        routines = self.db.search_routines("sleep")
        self.assertTrue(routines)

    def test_muscle_and_pattern_filters(self) -> None:
        hamstrings = self.db.poses_for_muscle("hamstrings")
        self.assertTrue(hamstrings)
        for pose in hamstrings:
            self.assertIn("hamstrings", pose.direct_muscles)
        bends = self.db.poses_for_pattern("forward_fold")
        self.assertTrue(bends)
        for pose in bends:
            self.assertIn("forward_fold", pose.movement_patterns)

    def test_pose_fallback_for_missing_locale(self) -> None:
        pose = self.db.pose("mountain")
        self.assertEqual(pose.preferred_name("xx"), pose.source["name"])
        self.assertEqual(pose.description("xx"), pose.source["description"])
        self.assertEqual(pose.alignment_cues("xx"), pose.source["alignmentCues"])

    def test_localizations(self) -> None:
        mountain = self.db.pose("mountain")
        self.assertEqual(mountain.preferred_name("es"), "Montaña")
        self.assertEqual(mountain.preferred_name("es-MX"), "Montaña")
        self.assertEqual(mountain.preferred_name("de"), "Berg")
        self.assertEqual(mountain.preferred_name("xx"), mountain.source["name"])
        self.assertIn("Tadasana", mountain.aliases("es"))
        routine = self.db.routine("sunrise-salute")
        self.assertEqual(routine.localized_title("es"), "Saludo al Sol")
        self.assertEqual(routine.localized_summary("de")[:10], "Zehn Minut")
        self.assertEqual(routine.localized_title("xx"), routine.title)
        self.assertIn("es", self.db.translations["catalogs"])
        self.assertIn("es", self.db.translations["instructionCatalogs"])

    def test_localized_field_fallback(self) -> None:
        document = copy.deepcopy(self.db.document)
        pose = document["poses"]["mountain"]
        pose["localizedNames"]["es"] = {
            "preferred": "Montaña",
            "aliases": ["Tadasana"],
            "sourceRefs": ["test:es"],
            "reviewStatus": "reviewed",
        }
        pose["localizedInstructions"]["es"] = {
            "description": "Descripción en español",
            "alignmentCues": [],
            "sourceRefs": ["test:es"],
            "reviewStatus": "reviewed",
        }
        localized = Database.from_dict(document)
        self.assertEqual(localized.pose("mountain").preferred_name("es-MX"), "Montaña")
        self.assertEqual(localized.pose("mountain").description("es-MX"), "Descripción en español")
        # Empty localized cues fall back field-by-field to the English source.
        self.assertEqual(
            localized.pose("mountain").alignment_cues("es-MX"),
            localized.pose("mountain").source["alignmentCues"],
        )

    def test_evidence_lookup(self) -> None:
        reference = self.db.evidence("mustian2013YogasSleep")
        self.assertEqual(reference["year"], 2013)
        for routine in self.db.routines.values():
            for reference_id in routine.evidence.get("scienceCitationIDs", []):
                self.assertIn(reference_id, self.db.evidence_references)

    def test_validation_detects_broken_references(self) -> None:
        document = copy.deepcopy(self.db.document)
        routine = document["routines"]["sunrise-salute"]
        routine["steps"][0]["flowId"] = "missing-flow"
        broken = Database.from_dict(document)
        errors = broken.validate()
        self.assertTrue(any("unknown flowId" in error for error in errors))

    def test_validation_detects_duration_mismatch(self) -> None:
        document = copy.deepcopy(self.db.document)
        document["routines"]["sunrise-salute"]["minutes"] = 11
        broken = Database.from_dict(document)
        errors = broken.validate()
        self.assertTrue(any("minutes" in error and "step total" in error for error in errors))

    def test_cross_language_parity_fixture(self) -> None:
        fixture = json.loads(PARITY.read_text())
        self.assertEqual(fixture["counts"]["poses"], len(self.db.poses))
        self.assertEqual(fixture["counts"]["routines"], len(self.db.routines))
        self.assertEqual(fixture["counts"]["flows"], len(self.db.flows))
        for pose_id, expected in fixture["poses"].items():
            pose = self.db.pose(pose_id)
            for locale, name in expected["preferred"].items():
                self.assertEqual(pose.preferred_name(locale), name)
            self.assertEqual(pose.movement_patterns, expected["movementPatterns"])
            self.assertEqual(pose.direct_muscles, expected["directMuscles"])
        for routine_id, expected in fixture["routines"].items():
            routine = self.db.routine(routine_id)
            self.assertEqual(routine.minutes, expected["minutes"])
            self.assertEqual(routine.total_sec, expected["totalSec"])
            expanded = routine.expand(self.db)
            self.assertEqual(len(expanded), expected["expandedSteps"])
            self.assertEqual(sum(step.hold_sec for step in expanded), expected["expandedSec"])
            self.assertEqual(sum(1 for step in expanded if step.scaled), expected["scaledSteps"])
            for locale, title in expected["title"].items():
                self.assertEqual(routine.localized_title(locale), title)
        for locale, chain in fixture["localeChains"].items():
            self.assertEqual(locale_candidates(locale), chain)
        for reference_id, expected in fixture["evidence"].items():
            reference = self.db.evidence(reference_id)
            self.assertEqual(reference["year"], expected["year"])
            self.assertEqual(reference["type"], expected["type"])

    def test_default_path_env(self) -> None:
        import os
        from unittest.mock import patch

        with patch.dict(os.environ, {"FYDBPP_DB": str(PREVIEW)}):
            self.assertEqual(default_database_path(), PREVIEW)


class CliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db_args = ["--db", str(PREVIEW)]

    def run_cli(self, *args: str) -> tuple[int, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main([*self.db_args, *args])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_info(self) -> None:
        code, out, err = self.run_cli("info")
        self.assertEqual(code, 0, err)
        self.assertIn("Poses: 340", out)
        self.assertIn("Routines: 8", out)

    def test_info_json(self) -> None:
        code, out, err = self.run_cli("info", "--json")
        self.assertEqual(code, 0, err)
        payload = json.loads(out)
        self.assertEqual(payload["counts"]["poses"], 340)
        self.assertEqual(len(payload["locales"]), 15)

    def test_pose_and_routine(self) -> None:
        code, out, err = self.run_cli("pose", "mountain")
        self.assertEqual(code, 0, err)
        self.assertIn("mountain", out)
        code, out, err = self.run_cli("routine", "sunrise-salute", "--expand")
        self.assertEqual(code, 0, err)
        self.assertIn("60 expanded step(s); 600s", out)

    def test_search_and_evidence(self) -> None:
        code, out, err = self.run_cli("search", "warrior", "--json")
        self.assertEqual(code, 0, err)
        payload = json.loads(out)
        self.assertTrue(payload["poses"])
        code, out, err = self.run_cli("evidence", "mustian2013YogasSleep")
        self.assertEqual(code, 0, err)
        self.assertIn("mustian2013YogasSleep", out)

    def test_validate(self) -> None:
        code, out, err = self.run_cli("validate", "--schema-default")
        self.assertEqual(code, 0, err)
        self.assertIn("OK: 340 poses", out)

    def test_locales(self) -> None:
        code, out, err = self.run_cli("locales")
        self.assertEqual(code, 0, err)
        self.assertIn("zh-Hant", out)
        self.assertIn("pt-BR", out)

    def test_export_csv(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            code, out, err = self.run_cli("export", "--format", "csv", "--output", directory)
            self.assertEqual(code, 0, err)
            base = Path(directory)
            self.assertTrue((base / "poses.csv").is_file())
            with (base / "poses.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 340)
            self.assertIn("pose_id", rows[0])
            with (base / "routine_steps.csv").open(encoding="utf-8") as handle:
                steps = list(csv.DictReader(handle))
            self.assertGreater(len(steps), 250)

    def test_export_sqlite(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "fydbpp.sqlite"
            code, out, err = self.run_cli("export", "--format", "sqlite", "--output", str(output))
            self.assertEqual(code, 0, err)
            connection = sqlite3.connect(output)
            try:
                poses = connection.execute("SELECT COUNT(*) FROM poses").fetchone()[0]
                routines = connection.execute("SELECT COUNT(*) FROM routines").fetchone()[0]
                metadata = dict(connection.execute("SELECT key, value FROM metadata"))
            finally:
                connection.close()
            self.assertEqual(poses, 340)
            self.assertEqual(routines, 8)
            self.assertEqual(metadata["schemaVersion"], "0.1.0")

    def test_missing_database_is_an_error(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(["--db", "/nonexistent/fydbpp.json", "info"])
        self.assertEqual(code, 1)
        self.assertIn("error:", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
