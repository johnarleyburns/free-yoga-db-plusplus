package org.fydbpp

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlin.math.floor

/** One pose occurrence after expanding flows and rounds. */
data class ExpandedStep(
    val index: Int,
    val section: String,
    val pose: Pose,
    val holdSec: Int,
    val side: String,
    val cue: String,
    val routineStepIndex: Int,
    val roundIndex: Int,
    val flowId: String? = null,
    val flowStepIndex: Int? = null,
    val scaled: Boolean = false,
)

class Pose(val poseId: String, val data: JsonObject) {
    val source: JsonObject get() = data.objectAt("source")
    val classification: JsonObject get() = data.objectAt("classification")
    val annotation: JsonObject get() = data.objectAt("annotation")
    val media: JsonObject get() = data.objectAt("media")
    val sanskrit: String get() = source.stringAt("sanskrit")
    val category: String get() = source.stringAt("category")
    val directMuscles: List<String> get() = annotation.stringsAt("directMuscles")
    val indirectMuscles: List<String> get() = annotation.stringsAt("indirectMuscles")
    val stabilizers: List<String> get() = annotation.stringsAt("stabilizers")
    val safetyFlags: List<String> get() = annotation.stringsAt("safetyFlags")
    val movementPatterns: List<String> get() = classification.stringsAt("movementPatterns")
    val reviewStatus: String get() = annotation.stringAt("reviewStatus").ifBlank { "unreviewed" }
    val localizationStatus: String get() = classification.stringAt("status").ifBlank { "pending" }

    fun localizedNameEntry(locale: String? = "en"): JsonObject? {
        val names = data.objectAt("localizedNames")
        return Locales.candidates(locale).firstNotNullOfOrNull { names[it] as? JsonObject }
    }

    fun preferredName(locale: String? = "en"): String {
        val entry = localizedNameEntry(locale)
        val preferred = entry?.stringAt("preferred").orEmpty()
        return preferred.ifBlank { source.stringAt("name").ifBlank { poseId } }
    }

    fun aliases(locale: String? = "en"): List<String> =
        localizedNameEntry(locale)?.stringsAt("aliases") ?: emptyList()

    private fun instructionValue(locale: String?, field: String): JsonElement? {
        val instructions = data.objectAt("localizedInstructions")
        for (candidate in Locales.candidates(locale)) {
            val entry = instructions[candidate] as? JsonObject ?: continue
            val value = entry[field] ?: continue
            if (!value.isNullOrEmptyValue()) return value
        }
        return null
    }

    fun description(locale: String? = "en"): String {
        val value = instructionValue(locale, "description")
        if (value is JsonPrimitive && value.isString && value.content.isNotBlank()) return value.content
        return source.stringAt("description")
    }

    fun alignmentCues(locale: String? = "en"): List<String> {
        val value = instructionValue(locale, "alignmentCues") as? JsonArray
        return value?.stringValues()?.takeIf { it.isNotEmpty() } ?: source.stringsAt("alignmentCues")
    }

    fun modifications(locale: String? = "en"): List<String> {
        val value = instructionValue(locale, "modifications") as? JsonArray
        return value?.stringValues()?.takeIf { it.isNotEmpty() } ?: source.stringsAt("modifications")
    }

    fun avoidIf(locale: String? = "en"): List<String> {
        val value = instructionValue(locale, "avoidIf") as? JsonArray
        return value?.stringValues()?.takeIf { it.isNotEmpty() } ?: source.stringsAt("avoidIf")
    }

    fun breathCue(locale: String? = "en"): String {
        val value = instructionValue(locale, "breathCue")
        if (value is JsonPrimitive && value.isString && value.content.isNotBlank()) return value.content
        return source.stringAt("breathCue")
    }

    fun goodFor(): String = source.stringAt("goodFor")
}

class Flow(val flowId: String, val data: JsonObject) {
    val title: String get() = data.stringAt("title").ifBlank { flowId }
    val estimatedSec: Int get() = data.intAt("estimatedSec")
    val steps: List<JsonObject> get() = data.objectsAt("steps")
    val totalSec: Int get() = steps.sumOf { it.intAt("holdSec") }
    val durationMatches: Boolean get() = totalSec == estimatedSec
}

class Routine(val routineId: String, val data: JsonObject) {
    val title: String get() = data.stringAt("title").ifBlank { routineId }
    val minutes: Int get() = data.intAt("minutes")
    val level: String get() = data.stringAt("level")
    val intent: List<String> get() = data.stringsAt("intent")
    val steps: List<JsonObject> get() = data.objectsAt("steps")
    val totalSec: Int get() = steps.sumOf { it.intAt("holdSec") * it.intAt("rounds", 1) }
    val declaredSec: Int get() = minutes * 60
    val durationMatches: Boolean get() = totalSec == declaredSec
    val evidence: JsonObject get() = data.objectAt("evidence")

    fun localizedEntry(locale: String? = "en"): JsonObject? {
        val routines = data.objectAt("localizedRoutines")
        return Locales.candidates(locale).firstNotNullOfOrNull { routines[it] as? JsonObject }
    }

    fun localizedTitle(locale: String? = "en"): String =
        localizedEntry(locale)?.stringAt("title")?.takeIf { it.isNotBlank() } ?: title

    fun localizedSummary(locale: String? = "en"): String =
        localizedEntry(locale)?.stringAt("summary").orEmpty()

    fun expand(database: Database): List<ExpandedStep> {
        val expanded = mutableListOf<ExpandedStep>()
        steps.forEachIndexed { stepIndex, step ->
            val rounds = step.intAt("rounds", 1)
            val section = step.stringAt("section")
            val cue = step.stringAt("cue")
            val side = step.stringAt("side").ifBlank { "none" }
            val poseId = step.stringAt("poseId")
            if (poseId.isNotBlank()) {
                val pose = database.pose(poseId)
                for (roundIndex in 1..rounds) {
                    expanded.add(
                        ExpandedStep(
                            index = expanded.size + 1,
                            section = section,
                            pose = pose,
                            holdSec = step.intAt("holdSec"),
                            side = side,
                            cue = cue,
                            routineStepIndex = stepIndex + 1,
                            roundIndex = roundIndex,
                        ),
                    )
                }
                return@forEachIndexed
            }
            val flow = database.flow(step.stringAt("flowId"))
            val blockSec = step.intAt("holdSec", flow.totalSec)
            val holds = allocateHolds(blockSec, flow.steps.map { it.intAt("holdSec") })
            val scaled = blockSec != flow.totalSec
            for (roundIndex in 1..rounds) {
                flow.steps.forEachIndexed { flowIndex, flowStep ->
                    expanded.add(
                        ExpandedStep(
                            index = expanded.size + 1,
                            section = flowStep.stringAt("section").ifBlank { section },
                            pose = database.pose(flowStep.stringAt("poseId")),
                            holdSec = holds[flowIndex],
                            side = flowStep.stringAt("side").ifBlank { "none" },
                            cue = flowStep.stringAt("cue").ifBlank { cue },
                            routineStepIndex = stepIndex + 1,
                            roundIndex = roundIndex,
                            flowId = flow.flowId,
                            flowStepIndex = flowIndex + 1,
                            scaled = scaled,
                        ),
                    )
                }
            }
        }
        return expanded
    }
}

private fun allocateHolds(total: Int, holds: List<Int>): List<Int> {
    if (holds.isEmpty()) return emptyList()
    val sourceTotal = holds.sum()
    if (sourceTotal == total) return holds
    if (sourceTotal <= 0) return listOf(total) + List(holds.size - 1) { 0 }
    val raw = holds.map { it.toDouble() * total / sourceTotal }
    val allocated = raw.map { floor(it).toInt() }.toMutableList()
    var remainder = total - allocated.sum()
    val order = raw.indices.sortedWith(
        compareByDescending<Int> { raw[it] - allocated[it] }.thenBy { it },
    )
    for (index in order) {
        if (remainder <= 0) break
        allocated[index] += 1
        remainder -= 1
    }
    return allocated
}
