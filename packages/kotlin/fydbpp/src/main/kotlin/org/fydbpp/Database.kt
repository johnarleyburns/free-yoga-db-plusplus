package org.fydbpp

import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import java.nio.file.Files
import java.nio.file.Path
import java.util.Locale

/** Read-only access to a Free Yoga DB++ document. */
class Database private constructor(val document: JsonObject) {
    val poses: Map<String, Pose>
    val routines: Map<String, Routine>
    val flows: Map<String, Flow>

    init {
        require(document["poses"] is JsonObject) { "database document must contain a poses object" }
        require(document["routines"] is JsonObject) { "database document must contain a routines object" }
        require(document["flows"] is JsonObject) { "database document must contain a flows object" }
        val rawPoses = document.objectAt("poses")
        val rawRoutines = document.objectAt("routines")
        val rawFlows = document.objectAt("flows")
        poses = rawPoses.mapNotNull { (key, value) ->
            (value as? JsonObject)?.let { key to Pose(key, it) }
        }.toMap()
        routines = rawRoutines.mapNotNull { (key, value) ->
            (value as? JsonObject)?.let { key to Routine(key, it) }
        }.toMap()
        flows = rawFlows.mapNotNull { (key, value) ->
            (value as? JsonObject)?.let { key to Flow(key, it) }
        }.toMap()
    }

    val metadata: JsonObject get() = document.objectAt("metadata")
    val schemaVersion: String get() = metadata.stringAt("schemaVersion")
    val releaseStatus: String get() = metadata.stringAt("releaseStatus")
    val licenses: JsonObject get() = metadata.objectAt("licenses")
    val defaultLocale: String get() = metadata.objectAt("localization").stringAt("defaultLocale").ifBlank { "en" }
    val locales: List<String> get() = metadata.objectAt("localization").stringsAt("supportedLocales")
    val muscleOntology: List<String> get() = document.stringsAt("muscleOntology")
    val movementPatterns: List<String> get() = document.stringsAt("movementPatterns")
    val evidenceReferences: JsonObject get() = document.objectAt("evidence").objectAt("references")
    val media: JsonObject get() = document.objectAt("media")
    val translations: JsonObject get() = document.objectAt("translations")

    fun pose(poseId: String): Pose = poses[poseId] ?: throw NoSuchElementException("unknown poseId: $poseId")
    fun routine(routineId: String): Routine =
        routines[routineId] ?: throw NoSuchElementException("unknown routineId: $routineId")
    fun flow(flowId: String): Flow = flows[flowId] ?: throw NoSuchElementException("unknown flowId: $flowId")

    fun evidence(referenceId: String): JsonObject =
        evidenceReferences[referenceId] as? JsonObject
            ?: throw NoSuchElementException("unknown evidenceId: $referenceId")

    fun mediaEntry(mediaId: String): JsonObject =
        media[mediaId] as? JsonObject ?: throw NoSuchElementException("unknown mediaId: $mediaId")

    fun searchPoses(
        query: String = "",
        locale: String? = "en",
        muscle: String? = null,
        pattern: String? = null,
        limit: Int? = null,
    ): List<Pose> {
        val needle = Locales.searchable(query)
        val results = poses.values.filter { pose ->
            if (muscle != null && muscle !in (pose.directMuscles + pose.indirectMuscles + pose.stabilizers)) {
                return@filter false
            }
            if (pattern != null && pattern !in pose.movementPatterns) return@filter false
            if (needle.isEmpty()) return@filter true
            val values = buildList {
                add(pose.poseId)
                add(pose.source.stringAt("name"))
                add(pose.sanskrit)
                add(pose.preferredName(locale))
                addAll(pose.aliases(locale))
                addAll(pose.source.stringsAt("altNames"))
                add(pose.goodFor())
            }
            values.any { Locales.searchable(it).contains(needle) }
        }.sortedWith(
            compareBy({ it.preferredName(locale).lowercase(Locale.ROOT) }, { it.poseId }),
        )
        return if (limit != null) results.take(limit) else results
    }

    fun searchRoutines(
        query: String = "",
        locale: String? = "en",
        intent: String? = null,
        level: String? = null,
        limit: Int? = null,
    ): List<Routine> {
        val needle = Locales.searchable(query)
        val results = routines.values.filter { routine ->
            if (intent != null && intent !in routine.intent) return@filter false
            if (level != null && routine.level != level) return@filter false
            if (needle.isEmpty()) return@filter true
            val values = buildList {
                add(routine.routineId)
                add(routine.title)
                add(routine.localizedTitle(locale))
                add(routine.localizedSummary(locale))
                addAll(routine.intent)
            }
            values.any { Locales.searchable(it).contains(needle) }
        }.sortedBy { it.routineId }
        return if (limit != null) results.take(limit) else results
    }

    fun posesForMuscle(muscle: String): List<Pose> =
        poses.values.filter { muscle in it.directMuscles }

    fun posesForPattern(pattern: String): List<Pose> =
        poses.values.filter { pattern in it.movementPatterns }

    fun routinesForIntent(intent: String): List<Routine> =
        routines.values.filter { intent in it.intent }

    /** Return semantic errors; an empty list means the document is valid. */
    fun validate(): List<String> {
        val errors = mutableListOf<String>()
        fun error(message: String) = errors.add(message)

        val metadata = this.metadata
        val locales = this.locales.toSet()
        val muscles = this.muscleOntology.toSet()
        val patterns = this.movementPatterns.toSet()
        val evidence = this.evidenceReferences
        val media = this.media

        if (metadata.stringAt("schemaVersion").isBlank()) error("metadata: missing schemaVersion")
        val counts = metadata.objectAt("counts")
        mapOf(
            "poses" to poses.size,
            "routines" to routines.size,
            "flows" to flows.size,
            "media" to media.size,
        ).forEach { (field, actual) ->
            if (counts.intAt(field, -1) != actual) {
                error("metadata.counts.$field: expected $actual, found ${counts.intAt(field, -1)}")
            }
        }
        if (!metadata.containsKey("licenses")) error("metadata.licenses: missing")
        if (defaultLocale !in locales) error("metadata.localization.defaultLocale is not supported")
        if (locales.isEmpty()) error("metadata.localization.supportedLocales: empty")
        if (metadata.objectAt("localization").stringAt("fallbackPolicy").isBlank()) {
            error("metadata.localization.fallbackPolicy: missing")
        }

        for ((poseId, pose) in poses) {
            val prefix = "poses.$poseId"
            if (pose.data.stringAt("poseId") != poseId) error("$prefix: poseId/key mismatch")
            if (!POSE_ID_RE.matches(poseId)) error("$prefix: invalid poseId format")
            val source = pose.source
            for (field in listOf("name", "description", "license")) {
                if (source.stringAt(field).isBlank()) error("$prefix.source: missing $field")
            }
            if (source.stringAt("license") !in setOf("CC-BY-4.0", "CC-BY-SA-4.0")) {
                error("$prefix.source: unexpected license")
            }
            val sourceRefs = source.stringsAt("sourceRefs")
            if (sourceRefs.isEmpty()) error("$prefix.source.sourceRefs: empty")
            if (source.stringAt("license") == "CC-BY-SA-4.0" &&
                sourceRefs.none { it.startsWith("open-yoga-poses:") }
            ) {
                error("$prefix.source: OYP license without OYP sourceRef")
            }
            if (source.stringAt("license") == "CC-BY-4.0" &&
                sourceRefs.none { it.startsWith("fydb:authored:") }
            ) {
                error("$prefix.source: authored license without authored sourceRef")
            }
            if (source.intAt("defaultHoldSec", 0) < 1) error("$prefix.source: invalid defaultHoldSec")

            if (pose.classification.stringAt("bodyPosition") !in BODY_POSITIONS) {
                error("$prefix.classification: invalid bodyPosition")
            }
            for (pattern in pose.movementPatterns) {
                if (pattern !in patterns) error("$prefix.classification: unknown movement pattern $pattern")
            }
            if (pose.classification.stringAt("plane") !in PLANES) error("$prefix.classification: invalid plane")
            if (pose.classification.stringAt("symmetry") !in SYMMETRIES) {
                error("$prefix.classification: invalid symmetry")
            }
            if (pose.classification.stringAt("intensity") !in INTENSITIES) {
                error("$prefix.classification: invalid intensity")
            }
            if (pose.classification.stringAt("load") !in LOADS) error("$prefix.classification: invalid load")

            for ((group, values) in listOf(
                "directMuscles" to pose.directMuscles,
                "indirectMuscles" to pose.indirectMuscles,
                "stabilizers" to pose.stabilizers,
            )) {
                for (muscle in values) {
                    if (muscle !in muscles) error("$prefix.annotation: unknown $group muscle $muscle")
                }
            }
            if (pose.annotation.stringAt("confidence") !in CONFIDENCES) {
                error("$prefix.annotation: invalid confidence")
            }
            if (pose.annotation.stringAt("reviewStatus") !in REVIEW_STATUSES) {
                error("$prefix.annotation: invalid reviewStatus")
            }
            for (flag in pose.safetyFlags) {
                if (flag !in SAFETY_FLAGS) error("$prefix.annotation: unknown safety flag $flag")
            }
            for (referenceId in pose.annotation.stringsAt("evidenceRefs")) {
                if (!evidence.containsKey(referenceId)) error("$prefix.annotation: unknown evidence $referenceId")
            }
            if (pose.media.stringAt("status") !in MEDIA_STATUSES) error("$prefix.media: invalid status")
            for (mediaId in pose.media.stringsAt("mediaIds")) {
                if (!media.containsKey(mediaId)) error("$prefix.media: unknown mediaId $mediaId")
            }
            val variantOf = pose.data.stringAt("variantOf")
            if (variantOf.isNotBlank() && variantOf !in poses) error("$prefix: unknown variantOf $variantOf")
            (pose.data["localizedNames"] as? JsonObject)?.let {
                validateLocalized(prefix, "localizedNames", it, locales, ::error)
            }
            (pose.data["localizedInstructions"] as? JsonObject)?.let {
                validateLocalized(prefix, "localizedInstructions", it, locales, ::error)
            }
        }

        for ((flowId, flow) in flows) {
            val prefix = "flows.$flowId"
            if (flow.data.stringAt("flowId") != flowId) error("$prefix: flowId/key mismatch")
            if (flow.data.stringAt("title").isBlank()) error("$prefix: missing title")
            if (flow.estimatedSec < 1) error("$prefix: invalid estimatedSec")
            if (flow.data.stringAt("source").isBlank()) error("$prefix: missing source")
            if (flow.data.stringAt("license").isBlank()) error("$prefix: missing license")
            if (flow.steps.isEmpty()) error("$prefix: empty steps")
            flow.steps.forEachIndexed { index, step ->
                val position = index + 1
                if (step.stringAt("poseId") !in poses) {
                    error("$prefix.steps[$position]: unknown poseId ${step.stringAt("poseId")}")
                }
                if (step.intAt("holdSec", 0) < 1) error("$prefix.steps[$position]: invalid holdSec")
                if (step.stringAt("side") !in SIDES) error("$prefix.steps[$position]: invalid side")
                if (step.stringAt("cue").isBlank()) error("$prefix.steps[$position]: missing cue")
            }
            if (!flow.durationMatches) {
                error("$prefix: step total ${flow.totalSec}s != estimatedSec ${flow.estimatedSec}s")
            }
        }

        for ((routineId, routine) in routines) {
            val prefix = "routines.$routineId"
            if (routine.data.stringAt("routineId") != routineId) error("$prefix: routineId/key mismatch")
            if (routine.data.stringAt("title").isBlank()) error("$prefix: missing title")
            if (routine.minutes < 1) error("$prefix: invalid minutes")
            if (routine.data.stringAt("level").isBlank()) error("$prefix: missing level")
            if (routine.data["intent"] !is JsonArray) error("$prefix: intent must be an array")
            if (routine.data["provenance"] !is JsonObject) error("$prefix: provenance must be an object")
            if (routine.evidence.stringAt("level").isBlank()) error("$prefix: evidence.level missing")
            for (field in listOf("scienceCitationIDs", "safetyCitationIDs")) {
                for (referenceId in routine.evidence.stringsAt(field)) {
                    if (!evidence.containsKey(referenceId)) error("$prefix: unknown $field $referenceId")
                }
            }
            if (routine.steps.isEmpty()) error("$prefix: empty steps")
            routine.steps.forEachIndexed { index, step ->
                val position = index + 1
                val hasPose = step.containsKey("poseId")
                val hasFlow = step.containsKey("flowId")
                if (hasPose == hasFlow) {
                    error("$prefix.steps[$position]: must have exactly one of poseId/flowId")
                }
                if (hasPose && step.stringAt("poseId") !in poses) {
                    error("$prefix.steps[$position]: unknown poseId ${step.stringAt("poseId")}")
                }
                if (hasFlow && step.stringAt("flowId") !in flows) {
                    error("$prefix.steps[$position]: unknown flowId ${step.stringAt("flowId")}")
                }
                if (step.intAt("holdSec", 0) < 1) error("$prefix.steps[$position]: invalid holdSec")
                if (step.intAt("rounds", 1) < 1) error("$prefix.steps[$position]: invalid rounds")
                if (step.stringAt("side") !in SIDES) error("$prefix.steps[$position]: invalid side")
                if (step.stringAt("section").isBlank()) error("$prefix.steps[$position]: missing section")
                if (step.stringAt("cue").isBlank()) error("$prefix.steps[$position]: missing cue")
            }
            if (!routine.durationMatches) {
                error("$prefix: step total ${routine.totalSec}s != minutes ${routine.minutes}min")
            }
            (routine.data["localizedRoutines"] as? JsonObject)?.let {
                validateLocalized(prefix, "localizedRoutines", it, locales, ::error)
            }
        }

        val evidenceBlock = document["evidence"]
        if (evidenceBlock !is JsonObject) {
            error("evidence: missing")
        } else {
            if (evidenceBlock["claims"] !is JsonObject) error("evidence.claims: must be an object")
            for ((referenceId, element) in evidence) {
                val prefix = "evidence.references.$referenceId"
                val reference = element as? JsonObject
                if (reference == null) {
                    error("$prefix: must be an object")
                    continue
                }
                if (reference.stringAt("id") != referenceId) error("$prefix: id/key mismatch")
                if (reference.stringAt("title").isBlank()) error("$prefix: missing title")
                if (reference["year"] !is JsonPrimitive || reference.intAt("year", 0) == 0) {
                    error("$prefix: missing year")
                }
                if (reference.stringAt("type").isBlank()) error("$prefix: missing type")
                if (listOf("doi", "pmid", "url").none { reference.stringAt(it).isNotBlank() }) {
                    error("$prefix: needs a DOI, PMID, or URL")
                }
            }
        }

        for ((mediaId, element) in media) {
            val prefix = "media.$mediaId"
            val entry = element as? JsonObject
            if (entry == null) {
                error("$prefix: must be an object")
                continue
            }
            if (entry.stringAt("mediaId") != mediaId) error("$prefix: mediaId/key mismatch")
            // A record belongs to a pose, or is the cover of a routine.
            if ("routineId" in entry) {
                if ("poseId" in entry) error("$prefix: has both poseId and routineId")
                if (entry.stringAt("routineId") !in routines) error("$prefix: unknown routineId ${entry.stringAt("routineId")}")
            } else if (entry.stringAt("poseId") !in poses) error("$prefix: unknown poseId ${entry.stringAt("poseId")}")
            for (field in listOf(
                "type", "source", "filePageUrl", "sourceUrl", "author", "license",
                "licenseUrl", "attributionText", "sha256", "mimeType", "altText",
                "modelReleaseStatus", "reviewStatus", "status",
            )) {
                if (entry.stringAt(field).isBlank()) error("$prefix: missing $field")
            }
            val licenseName = entry.stringAt("license").uppercase(Locale.ROOT)
            if (listOf("NC", "ND", "GFDL").any { it in licenseName }) {
                error("$prefix: disallowed media license ${entry.stringAt("license")}")
            }
            if (entry.stringAt("status") !in MEDIA_STATUSES) error("$prefix: invalid status")
        }

        for (field in listOf("catalogs", "instructionCatalogs")) {
            val catalogs = translations[field]
            if (catalogs != null && catalogs !is JsonObject) {
                error("translations.$field: must be an object")
                continue
            }
            (catalogs as? JsonObject)?.keys?.forEach { locale ->
                if (locale !in locales) error("translations.$field: unsupported locale $locale")
            }
        }

        return errors
    }

    private fun validateLocalized(
        prefix: String,
        field: String,
        entries: JsonObject,
        locales: Set<String>,
        error: (String) -> Unit,
    ) {
        for ((locale, element) in entries) {
            val entryPrefix = "$prefix.$field.$locale"
            if (locale !in locales) error("$prefix.$field: unsupported locale $locale")
            val entry = element as? JsonObject
            if (entry == null) {
                error("$entryPrefix: must be an object")
                continue
            }
            if (entry.stringAt("reviewStatus") !in REVIEW_STATUSES) {
                error("$entryPrefix: invalid reviewStatus")
            }
            if (entry.stringsAt("sourceRefs").isEmpty()) error("$entryPrefix: missing sourceRefs")
        }
    }

    companion object {
        private val POSE_ID_RE = Regex("^[a-z0-9][a-z0-9-]*$")
        private val BODY_POSITIONS = setOf(
            "standing", "seated", "supine", "prone", "kneeling", "floor", "inverted",
            "arm_balance", "chair", "transition", "breath",
        )
        private val PLANES = setOf("sagittal", "frontal", "transverse", "multi")
        private val SYMMETRIES = setOf("bilateral", "unilateral", "alternating")
        private val INTENSITIES = setOf("gentle", "moderate", "vigorous")
        private val LOADS = setOf("bodyweight", "prop_supported", "chair_supported")
        private val CONFIDENCES = setOf("none", "low", "medium", "high")
        private val SAFETY_FLAGS = setOf(
            "wrist_load", "knee_tracking", "neck_extension", "inversion", "heat",
            "balance_risk", "pregnancy_caution", "osteoporosis_caution",
            "recent_surgery_caution",
        )
        private val REVIEW_STATUSES = setOf(
            "reviewed", "provisional", "machineTranslated", "unresolved", "unreviewed",
            "pending",
        )
        private val MEDIA_STATUSES = setOf("no-media", "queued", "approved")
        private val SIDES = setOf("none", "right", "left")

        private val json = Json { ignoreUnknownKeys = true }

        fun fromJson(text: String): Database {
            val element = json.parseToJsonElement(text)
            return Database(element as? JsonObject ?: throw IllegalArgumentException("database root must be an object"))
        }

        fun load(path: Path): Database = fromJson(Files.readString(path))
    }
}
