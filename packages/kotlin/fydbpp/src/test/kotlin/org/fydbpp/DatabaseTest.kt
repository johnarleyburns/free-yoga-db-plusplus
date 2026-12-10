package org.fydbpp

import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.buildJsonArray
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import java.nio.file.Files
import java.nio.file.Path
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFailsWith
import kotlin.test.assertTrue

class DatabaseTest {
    private val preview: Path = Path.of(
        System.getProperty("fydbpp.preview")
            ?: "../../../generated/free-yoga-db-plusplus.preview.json",
    ).toAbsolutePath().normalize()

    private val db: Database by lazy {
        assertTrue(Files.isRegularFile(preview), "missing preview database at $preview")
        Database.load(preview)
    }

    @Test
    fun loadsPreviewDatabase() {
        assertEquals(340, db.poses.size)
        assertEquals(8, db.routines.size)
        assertEquals(3, db.flows.size)
        assertEquals("0.1.0", db.schemaVersion)
        assertEquals("preview", db.releaseStatus)
        assertEquals("CC-BY-SA-4.0", db.licenses.stringAt("database"))
        assertEquals("MIT", db.licenses.stringAt("code"))
        assertEquals(15, db.locales.size)
    }

    @Test
    fun semanticValidationIsClean() {
        assertEquals(emptyList(), db.validate())
    }

    @Test
    fun requiredRoutinesHaveExactDurations() {
        val expected = mapOf(
            "sunrise-salute" to 600,
            "evening-yin" to 1800,
            "power-vinyasa" to 2700,
            "ashtanga-primary" to 5400,
            "hot-26" to 5400,
            "restorative-sleep" to 2700,
            "spine-breath-reset" to 1200,
            "chair-yoga" to 1800,
        )
        assertEquals(expected.keys, db.routines.keys)
        for ((routineId, seconds) in expected) {
            val routine = db.routine(routineId)
            assertEquals(seconds, routine.totalSec, routineId)
            assertTrue(routine.durationMatches, routineId)
        }
    }

    @Test
    fun flowsResolveAndTotalTheirEstimates() {
        for (flow in db.flows.values) {
            assertTrue(flow.steps.isNotEmpty(), flow.flowId)
            assertTrue(flow.durationMatches, flow.flowId)
        }
    }

    @Test
    fun expandsFlowsAndRounds() {
        val routine = db.routine("sunrise-salute")
        val expanded = routine.expand(db)
        assertEquals(60, expanded.size)
        assertEquals(600, expanded.sumOf { it.holdSec })
        assertTrue(expanded.all { it.flowId != null })
        assertEquals("tadasana-namaskar", expanded.first().pose.poseId)
        assertEquals("tadasana-namaskar", expanded.last().pose.poseId)
        assertEquals(5, expanded.last().roundIndex)
    }

    @Test
    fun scalesAshtangaFlowBlocksToRoutineTotal() {
        val routine = db.routine("ashtanga-primary")
        val expanded = routine.expand(db)
        assertTrue(expanded.size > routine.steps.size)
        assertEquals(routine.totalSec, expanded.sumOf { it.holdSec })
        assertTrue(expanded.any { it.scaled })
    }

    @Test
    fun localeNormalizationAndFallback() {
        assertEquals("pt-BR", Locales.normalize("pt_br"))
        assertEquals(listOf("es-MX", "es", "en"), Locales.candidates("es-MX"))
        assertEquals(listOf("zh-TW", "zh-Hant", "zh", "en"), Locales.candidates("zh-TW"))
        assertEquals(listOf("en-GB", "en"), Locales.candidates("en-GB"))
        assertEquals(listOf("fr-CA", "fr", "en"), Locales.candidates("fr_CA"))
    }

    @Test
    fun searchFoldsDiacritics() {
        assertEquals(Locales.searchable("Virabhadrāsana"), Locales.searchable("virabhadrasana"))
        val poses = db.searchPoses("warrior", limit = 5)
        assertTrue(poses.isNotEmpty())
        assertTrue(poses.any { "warrior" in it.preferredName().lowercase() })
        assertTrue(db.searchRoutines("sleep").isNotEmpty())
    }

    @Test
    fun muscleAndPatternFilters() {
        val hamstrings = db.posesForMuscle("hamstrings")
        assertTrue(hamstrings.isNotEmpty())
        assertTrue(hamstrings.all { "hamstrings" in it.directMuscles })
        val folds = db.posesForPattern("forward_fold")
        assertTrue(folds.isNotEmpty())
        assertTrue(folds.all { "forward_fold" in it.movementPatterns })
    }

    @Test
    fun fallsBackToEnglishTextForMissingLocale() {
        val pose = db.pose("mountain")
        assertEquals(pose.source.stringAt("name"), pose.preferredName("ja"))
        assertEquals(pose.source.stringAt("description"), pose.description("ja"))
        assertEquals(pose.source.stringsAt("alignmentCues"), pose.alignmentCues("ja"))
    }

    @Test
    fun loadsPilotLocalizations() {
        val mountain = db.pose("mountain")
        assertEquals("Montaña", mountain.preferredName("es"))
        assertEquals("Montaña", mountain.preferredName("es-MX"))
        assertEquals("Berg", mountain.preferredName("de"))
        assertEquals(mountain.source.stringAt("name"), mountain.preferredName("ja"))
        assertTrue(mountain.aliases("es").contains("Tadasana"))
        val routine = db.routine("sunrise-salute")
        assertEquals("Saludo al Sol", routine.localizedTitle("es"))
        assertTrue(routine.localizedSummary("de").startsWith("Zehn Minut"))
        assertEquals(routine.title, routine.localizedTitle("ja"))
    }

    @Test
    fun usesLocalizedFieldsWithPerFieldFallback() {
        val document = db.document.toMutableMap()
        val poses = (document["poses"] as JsonObject).toMutableMap()
        val mountain = (poses["mountain"] as JsonObject).toMutableMap()
        val names = (mountain["localizedNames"] as JsonObject).toMutableMap()
        names["es"] = buildJsonObject {
            put("preferred", "Montaña")
            put("aliases", buildJsonArray { add(kotlinx.serialization.json.JsonPrimitive("Tadasana")) })
            put("sourceRefs", buildJsonArray { add(kotlinx.serialization.json.JsonPrimitive("test:es")) })
            put("reviewStatus", "reviewed")
        }
        val instructions = (mountain["localizedInstructions"] as JsonObject).toMutableMap()
        instructions["es"] = buildJsonObject {
            put("description", "Descripción en español")
            put("alignmentCues", buildJsonArray { })
            put("sourceRefs", buildJsonArray { add(kotlinx.serialization.json.JsonPrimitive("test:es")) })
            put("reviewStatus", "reviewed")
        }
        mountain["localizedNames"] = JsonObject(names)
        mountain["localizedInstructions"] = JsonObject(instructions)
        poses["mountain"] = JsonObject(mountain)
        document["poses"] = JsonObject(poses)

        val localized = Database.fromJson(JsonObject(document).toString())
        assertEquals("Montaña", localized.pose("mountain").preferredName("es-MX"))
        assertEquals("Descripción en español", localized.pose("mountain").description("es-MX"))
        assertEquals(
            localized.pose("mountain").source.stringsAt("alignmentCues"),
            localized.pose("mountain").alignmentCues("es-MX"),
        )
    }

    @Test
    fun evidenceLookupAndRoutineReferences() {
        assertEquals(2013, db.evidence("mustian2013YogasSleep").intAt("year"))
        for (routine in db.routines.values) {
            for (referenceId in routine.evidence.stringsAt("scienceCitationIDs")) {
                assertTrue(db.evidenceReferences.containsKey(referenceId), referenceId)
            }
        }
    }

    @Test
    fun validationDetectsBrokenReferencesAndDurations() {
        val document = db.document.toMutableMap()
        val routines = (document["routines"] as JsonObject).toMutableMap()
        val sunrise = (routines["sunrise-salute"] as JsonObject).toMutableMap()
        val steps = (sunrise["steps"] as kotlinx.serialization.json.JsonArray).toMutableList()
        val first = (steps[0] as JsonObject).toMutableMap()
        first["flowId"] = kotlinx.serialization.json.JsonPrimitive("missing-flow")
        steps[0] = JsonObject(first)
        sunrise["steps"] = kotlinx.serialization.json.JsonArray(steps)
        routines["sunrise-salute"] = JsonObject(sunrise)
        document["routines"] = JsonObject(routines)

        val broken = Database.fromJson(JsonObject(document).toString())
        assertTrue(broken.validate().any { "unknown flowId" in it })

        val wrong = db.document.toMutableMap()
        val wrongRoutines = (wrong["routines"] as JsonObject).toMutableMap()
        val wrongSunrise = (wrongRoutines["sunrise-salute"] as JsonObject).toMutableMap()
        wrongSunrise["minutes"] = kotlinx.serialization.json.JsonPrimitive(11)
        wrongRoutines["sunrise-salute"] = JsonObject(wrongSunrise)
        wrong["routines"] = JsonObject(wrongRoutines)
        assertTrue(Database.fromJson(JsonObject(wrong).toString()).validate().any { "step total" in it })
    }

    @Test
    fun matchesCrossLanguageParityFixture() {
        val fixturePath = Path.of("../../../fixtures/parity.json").toAbsolutePath().normalize()
        assertTrue(Files.isRegularFile(fixturePath), "missing parity fixture at $fixturePath")
        val fixture = Json.parseToJsonElement(Files.readString(fixturePath)) as JsonObject
        val counts = fixture.objectAt("counts")
        assertEquals(db.poses.size, counts.intAt("poses"))
        assertEquals(db.routines.size, counts.intAt("routines"))
        assertEquals(db.flows.size, counts.intAt("flows"))

        for ((poseId, element) in fixture.objectAt("poses")) {
            val expected = element as JsonObject
            val pose = db.pose(poseId)
            val preferred = expected.objectAt("preferred")
            for ((locale, name) in preferred) {
                assertEquals((name as kotlinx.serialization.json.JsonPrimitive).content, pose.preferredName(locale))
            }
            assertEquals(expected.stringsAt("movementPatterns"), pose.movementPatterns)
            assertEquals(expected.stringsAt("directMuscles"), pose.directMuscles)
        }

        for ((routineId, element) in fixture.objectAt("routines")) {
            val expected = element as JsonObject
            val routine = db.routine(routineId)
            assertEquals(expected.intAt("minutes"), routine.minutes)
            assertEquals(expected.intAt("totalSec"), routine.totalSec)
            val expanded = routine.expand(db)
            assertEquals(expected.intAt("expandedSteps"), expanded.size)
            assertEquals(expected.intAt("expandedSec"), expanded.sumOf { it.holdSec })
            assertEquals(expected.intAt("scaledSteps"), expanded.count { it.scaled })
            val titles = expected.objectAt("title")
            for ((locale, title) in titles) {
                assertEquals((title as kotlinx.serialization.json.JsonPrimitive).content, routine.localizedTitle(locale))
            }
        }

        for ((locale, element) in fixture.objectAt("localeChains")) {
            assertEquals((element as JsonArray).stringValues(), Locales.candidates(locale))
        }

        for ((referenceId, element) in fixture.objectAt("evidence")) {
            val expected = element as JsonObject
            val reference = db.evidence(referenceId)
            assertEquals(expected.intAt("year"), reference.intAt("year"))
            assertEquals(expected.stringAt("type"), reference.stringAt("type"))
        }
    }

    @Test
    fun rejectsUnknownIds() {
        assertFailsWith<NoSuchElementException> { db.pose("not-a-pose") }
        assertFailsWith<NoSuchElementException> { db.routine("not-a-routine") }
        assertFailsWith<NoSuchElementException> { db.flow("not-a-flow") }
    }
}
