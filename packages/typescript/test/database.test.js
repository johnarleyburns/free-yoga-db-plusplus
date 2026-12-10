import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

import {
  Database,
  loadDatabase,
  localeCandidates,
  normalizeLocale,
  searchable,
} from "../src/index.js";
import { loadDatabaseFromFile } from "../src/node.js";

const here = dirname(fileURLToPath(import.meta.url));
const preview = join(here, "../../../generated/free-yoga-db-plusplus.preview.json");
const parity = join(here, "../../../fixtures/parity.json");

let db;

test("loads the preview database", async () => {
  db = await loadDatabaseFromFile(preview);
  assert.ok(db instanceof Database);
  assert.equal(db.poses.size, 340);
  assert.equal(db.routines.size, 8);
  assert.equal(db.flows.size, 3);
  assert.equal(db.schemaVersion, "0.1.0");
  assert.equal(db.releaseStatus, "preview");
  assert.equal(db.licenses.database, "CC-BY-SA-4.0");
  assert.equal(db.licenses.code, "MIT");
  assert.equal(db.locales.length, 15);
});

test("semantic validation is clean", () => {
  assert.deepEqual(db.validate(), []);
});

test("required routines and durations", () => {
  const expected = {
    "sunrise-salute": 600,
    "evening-yin": 1800,
    "power-vinyasa": 2700,
    "ashtanga-primary": 5400,
    "hot-26": 5400,
    "restorative-sleep": 2700,
    "spine-breath-reset": 1200,
    "chair-yoga": 1800,
  };
  for (const [routineId, seconds] of Object.entries(expected)) {
    const routine = db.routine(routineId);
    assert.equal(routine.totalSec, seconds, routineId);
    assert.equal(routine.durationMatches, true, routineId);
  }
});

test("flows resolve and total their estimates", () => {
  for (const flow of db.flows.values()) {
    assert.ok(flow.steps.length > 0, flow.flowId);
    assert.equal(flow.durationMatches, true, flow.flowId);
  }
});

test("expands flows and rounds", () => {
  const routine = db.routine("sunrise-salute");
  const expanded = routine.expand(db);
  assert.equal(expanded.length, 60);
  assert.equal(expanded.reduce((sum, step) => sum + step.holdSec, 0), 600);
  assert.ok(expanded.every((step) => step.flowId));
  assert.equal(expanded[0].pose.poseId, "tadasana-namaskar");
  assert.equal(expanded.at(-1).pose.poseId, "tadasana-namaskar");
  assert.equal(expanded.at(-1).roundIndex, 5);
});

test("scales Ashtanga flow blocks to the routine total", () => {
  const routine = db.routine("ashtanga-primary");
  const expanded = routine.expand(db);
  assert.ok(expanded.length > routine.steps.length);
  assert.equal(expanded.reduce((sum, step) => sum + step.holdSec, 0), routine.totalSec);
  assert.ok(expanded.some((step) => step.scaled));
});

test("locale normalization and fallback", () => {
  assert.equal(normalizeLocale("pt_br"), "pt-BR");
  assert.deepEqual(localeCandidates("es-MX"), ["es-MX", "es", "en"]);
  assert.deepEqual(localeCandidates("zh-TW"), ["zh-TW", "zh-Hant", "zh", "en"]);
  assert.deepEqual(localeCandidates("en-GB"), ["en-GB", "en"]);
  assert.deepEqual(localeCandidates("fr_CA"), ["fr-CA", "fr", "en"]);
});

test("search folds diacritics", () => {
  assert.equal(searchable("Virabhadrāsana"), searchable("virabhadrasana"));
  const poses = db.searchPoses("warrior", "en", { limit: 5 });
  assert.ok(poses.length > 0);
  assert.ok(poses.some((pose) => pose.preferredName().toLowerCase().includes("warrior")));
  assert.ok(db.searchRoutines("sleep").length > 0);
});

test("muscle and pattern filters", () => {
  const hamstrings = db.posesForMuscle("hamstrings");
  assert.ok(hamstrings.length > 0);
  assert.ok(hamstrings.every((pose) => pose.directMuscles.includes("hamstrings")));
  const folds = db.posesForPattern("forward_fold");
  assert.ok(folds.length > 0);
  assert.ok(folds.every((pose) => pose.movementPatterns.includes("forward_fold")));
});

test("falls back to English text for a missing locale", () => {
  const pose = db.pose("mountain");
  assert.equal(pose.preferredName("xx"), pose.source.name);
  assert.equal(pose.description("xx"), pose.source.description);
  assert.deepEqual(pose.alignmentCues("xx"), pose.source.alignmentCues);
});

test("loads localizations", () => {
  const mountain = db.pose("mountain");
  assert.equal(mountain.preferredName("es"), "Montaña");
  assert.equal(mountain.preferredName("es-MX"), "Montaña");
  assert.equal(mountain.preferredName("de"), "Berg");
  assert.equal(mountain.preferredName("xx"), mountain.source.name);
  assert.ok(mountain.aliases("es").includes("Tadasana"));
  const routine = db.routine("sunrise-salute");
  assert.equal(routine.localizedTitle("es"), "Saludo al Sol");
  assert.ok(routine.localizedSummary("de").startsWith("Zehn Minut"));
  assert.equal(routine.localizedTitle("xx"), routine.title);
  assert.ok(db.translations.catalogs.es);
  assert.ok(db.translations.instructionCatalogs.es);
});

test("uses localized fields with per-field fallback", () => {
  const document = structuredClone(db.document);
  const pose = document.poses.mountain;
  pose.localizedNames.es = {
    preferred: "Montaña",
    aliases: ["Tadasana"],
    sourceRefs: ["test:es"],
    reviewStatus: "reviewed",
  };
  pose.localizedInstructions.es = {
    description: "Descripción en español",
    alignmentCues: [],
    sourceRefs: ["test:es"],
    reviewStatus: "reviewed",
  };
  const localized = Database.fromDocument(document);
  assert.equal(localized.pose("mountain").preferredName("es-MX"), "Montaña");
  assert.equal(localized.pose("mountain").description("es-MX"), "Descripción en español");
  assert.deepEqual(localized.pose("mountain").alignmentCues("es-MX"), pose.source.alignmentCues);
});

test("evidence lookup and routine references", () => {
  assert.equal(db.evidence("mustian2013YogasSleep").year, 2013);
  for (const routine of db.routines.values()) {
    for (const referenceId of routine.evidence.scienceCitationIDs ?? []) {
      assert.ok(db.evidenceReferences[referenceId], referenceId);
    }
  }
});

test("validation detects broken references and durations", () => {
  const document = structuredClone(db.document);
  document.routines["sunrise-salute"].steps[0].flowId = "missing-flow";
  const broken = Database.fromDocument(document);
  assert.ok(broken.validate().some((error) => error.includes("unknown flowId")));

  const wrongDuration = structuredClone(db.document);
  wrongDuration.routines["sunrise-salute"].minutes = 11;
  assert.ok(Database.fromDocument(wrongDuration).validate().some((error) => error.includes("step total")));
});

test("matches the cross-language parity fixture", async () => {
  const fixture = JSON.parse(await readFile(parity, "utf8"));
  assert.equal(fixture.counts.poses, db.poses.size);
  assert.equal(fixture.counts.routines, db.routines.size);
  assert.equal(fixture.counts.flows, db.flows.size);
  for (const [poseId, expected] of Object.entries(fixture.poses)) {
    const pose = db.pose(poseId);
    for (const [locale, name] of Object.entries(expected.preferred)) {
      assert.equal(pose.preferredName(locale), name);
    }
    assert.deepEqual(pose.movementPatterns, expected.movementPatterns);
    assert.deepEqual(pose.directMuscles, expected.directMuscles);
  }
  for (const [routineId, expected] of Object.entries(fixture.routines)) {
    const routine = db.routine(routineId);
    assert.equal(routine.minutes, expected.minutes);
    assert.equal(routine.totalSec, expected.totalSec);
    const expanded = routine.expand(db);
    assert.equal(expanded.length, expected.expandedSteps);
    assert.equal(expanded.reduce((sum, step) => sum + step.holdSec, 0), expected.expandedSec);
    assert.equal(expanded.filter((step) => step.scaled).length, expected.scaledSteps);
    for (const [locale, title] of Object.entries(expected.title)) {
      assert.equal(routine.localizedTitle(locale), title);
    }
  }
  for (const [locale, chain] of Object.entries(fixture.localeChains)) {
    assert.deepEqual(localeCandidates(locale), chain);
  }
  for (const [referenceId, expected] of Object.entries(fixture.evidence)) {
    assert.equal(db.evidence(referenceId).year, expected.year);
    assert.equal(db.evidence(referenceId).type, expected.type);
  }
});

test("loadDatabase accepts objects, JSON, text, and fetch", async () => {
  const text = await readFile(preview, "utf8");
  const fromObject = await loadDatabase(JSON.parse(text));
  assert.equal(fromObject.poses.size, 340);
  const fromJsonString = await loadDatabase(text);
  assert.equal(fromJsonString.poses.size, 340);
  const fromResponse = await loadDatabase(new Response(text));
  assert.equal(fromResponse.poses.size, 340);
  const fromFetch = await loadDatabase("https://example.test/fydbpp.json", {
    fetch: async () => new Response(text),
  });
  assert.equal(fromFetch.poses.size, 340);
});
