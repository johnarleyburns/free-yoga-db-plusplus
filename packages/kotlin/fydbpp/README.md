# fydbpp — Kotlin/JVM package

Kotlin/JVM loader, search, routine expansion, and validation for
[Free Yoga DB++](../../../README.md).

**License split:** this package is MIT code. It does **not** embed the database.
The database is a separate CC BY-SA 4.0 data artifact. If you bundle both, say
“MIT code; CC BY-SA 4.0 data.”

- Kotlin/JVM, JVM toolchain 17
- `kotlinx.serialization-json` for parsing; no Android SDK dependency
- No network access and no mutation of source documents
- Android callers can consume the JVM artifact; Kotlin Multiplatform is not a
  v0.1 goal

## Build and test

```sh
./gradlew test
```

From the repository root:

```sh
make test
```

## Load

```kotlin
import org.fydbpp.Database
import java.nio.file.Path

val db = Database.load(Path.of("free-yoga-db-plusplus.json"))
// Or from a string:
val fromText = Database.fromJson(jsonText)

println(db.schemaVersion)
println(db.poses.size)
println(db.routines.size)
```

The loader keeps `JsonObject` records and exposes typed wrappers, so callers can
read any extra field without waiting for a model update.

## Lookup and localized text

```kotlin
val pose = db.pose("warrior-ii")
println(pose.preferredName("es"))   // es -> base -> en fallback
println(pose.description("ja"))
println(pose.directMuscles)
println(pose.safetyFlags)

val routine = db.routine("sunrise-salute")
println("${routine.minutes} min, ${routine.totalSec}s, ${routine.durationMatches}")
```

Pose and routine IDs are the stable identity. Localized names never replace
them. Fallback is per field: a missing localized description or cue falls back
to English without discarding other translated fields.

## Search and filters

```kotlin
db.searchPoses("warrior")
db.searchPoses(muscle = "hamstrings")
db.searchPoses(pattern = "forward_fold")
db.searchRoutines("sleep")
db.routinesForIntent("mobility")
db.posesForMuscle("glutes")
db.posesForPattern("twist")
```

Search folds case and diacritics. It matches IDs, English names, Sanskrit,
localized preferred names, aliases, alternate names, categories, intents, and
localized routine titles/summaries.

## Flows and routine expansion

```kotlin
val routine = db.routine("ashtanga-primary")
val timeline = routine.expand(db)
println("${timeline.size} steps, ${timeline.sumOf { it.holdSec }}s")
```

Expansion resolves every pose and flow, expands rounds, and returns
`ExpandedStep` records. A routine's flow-block `holdSec` is authoritative. If it
differs from the flow's `estimatedSec`, flow holds are distributed
proportionally so the routine total stays exact; those steps have
`scaled == true`.

This matters for the full Ashtanga Primary Series, whose Surya A/B blocks are
paced longer than the shared base flows.

## Evidence and media

```kotlin
val reference = db.evidence("mustian2013YogasSleep")
for ((mediaId, entry) in db.media) {
    println("$mediaId $entry")
}
```

Evidence is routine-level. Pose muscle annotations are descriptive and carry
their own confidence/review status; they are not EMG claims.

## Validation

```kotlin
val errors = db.validate()
check(errors.isEmpty()) { errors.joinToString("\n") }
```

Validation checks counts, IDs, licenses, source references, classification
values, muscle ontology, safety flags, flow references, routine references,
durations, evidence IDs, localized entries, and media licenses.

For the normative JSON Schema, use the Python reference CLI or any JSON Schema
validator with `schemas/free-yoga-db-plusplus.schema.json`.

## Related

- [Database preview](../../../docs/GENERATED-DATABASE.md)
- [Schema](../../../docs/SCHEMA.md)
- [Multilingual policy](../../../docs/MULTILINGUAL.md)
- [Language support plan](../../../docs/LANGUAGE-SUPPORT.md)
