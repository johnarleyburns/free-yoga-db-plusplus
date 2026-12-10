# fydbpp — R package

Native R loader, search, routine expansion, validation, and data-frame helpers
for [Free Yoga DB++](../../../README.md).

**License split:** this package is MIT code. It does **not** embed the database.
The database is a separate CC BY-SA 4.0 data artifact. If you bundle both, say
“MIT code; CC BY-SA 4.0 data.”

- R with `jsonlite`; no other runtime dependencies
- No network access and no mutation of source documents
- `testthat` for the optional test suite

## Install

From this directory:

```r
install.packages("jsonlite")
# then, from a shell:
# R CMD INSTALL .
```

## Load

```r
library(fydbpp)

db <- load_database("free-yoga-db-plusplus.json")
# Or set FYDBPP_DB / place the file in the working directory:
db <- load_database()

db$metadata$schemaVersion
length(db$poses)
length(db$routines)
```

## Lookup and localized text

```r
pose <- fydb_pose(db, "warrior-ii")
pose_name(pose, "es")             # es -> base -> en fallback
pose_description(pose, "ja")
pose_direct_muscles(pose)
pose_safety_flags(pose)

routine <- fydb_routine(db, "sunrise-salute")
routine_title(routine, "de")
routine_total_sec(routine)
routine_duration_matches(routine)
```

Pose and routine IDs are the stable identity. Localized names never replace
them. Fallback is per field: a missing localized description or cue falls back
to English without discarding other translated fields.

## Search and filters

```r
search_poses(db, "warrior")
search_poses(db, muscle = "hamstrings")
search_poses(db, pattern = "forward_fold")
search_routines(db, "sleep")
routines_for_intent(db, "mobility")
poses_for_muscle(db, "glutes")
poses_for_pattern(db, "twist")
```

Search folds case and diacritics. It matches IDs, English names, Sanskrit,
localized preferred names, aliases, alternate names, categories, intents, and
localized routine titles/summaries.

## Flows and routine expansion

```r
routine <- fydb_routine(db, "ashtanga-primary")
timeline <- routine_expand(routine, db)
nrow(timeline)
sum(timeline$holdSec)
```

`routine_expand()` returns a data frame with `index`, `section`, `poseId`,
`poseName`, `holdSec`, `side`, `cue`, `round`, `flowId`, and `scaled`. A
routine's flow-block `holdSec` is authoritative. If it differs from the flow's
`estimatedSec`, flow holds are distributed proportionally so the routine total
stays exact; those rows have `scaled = TRUE`.

## Evidence and validation

```r
reference <- fydb_evidence(db, "mustian2013YogasSleep")
errors <- validate_database(db)
stopifnot(length(errors) == 0)
```

Evidence is routine-level. Pose muscle annotations are descriptive and carry
their own confidence/review status; they are not EMG claims.

`validate_database()` checks counts, IDs, licenses, source references,
classification values, muscle ontology, safety flags, flow references, routine
references, durations, evidence IDs, and media licenses. For the normative JSON
Schema, use the Python reference CLI or any JSON Schema validator with
`schemas/free-yoga-db-plusplus.schema.json`.

## Research data frames

```r
poses <- poses_data_frame(db)
routines <- routines_data_frame(db)
```

The data frames preserve stable IDs, licenses, evidence IDs, movement patterns,
and muscle strings for joins and exports.

## Test

```r
testthat::test_local()
```

## Related

- [Database preview](../../../docs/GENERATED-DATABASE.md)
- [Schema](../../../docs/SCHEMA.md)
- [Multilingual policy](../../../docs/MULTILINGUAL.md)
- [Language support plan](../../../docs/LANGUAGE-SUPPORT.md)
