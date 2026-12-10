# fydbpp — Python reference package

Python loader, search, validation, export, and CLI for
[Free Yoga DB++](../../README.md).

**License split:** this package is MIT code. It does **not** embed the database.
The database is a separate CC BY-SA 4.0 data artifact. If you bundle both, say
“MIT code; CC BY-SA 4.0 data.”

- Python 3.10+
- Standard library only for loading, lookup, search, validation, CSV, and SQLite
- Optional `jsonschema` extra for schema validation
- No network access and no mutation of source documents

## Install

From this directory:

```sh
python3 -m pip install -e .
```

or install the schema extra:

```sh
python3 -m pip install -e '.[schema]'
```

## Load

```python
from fydbpp import Database

db = Database.load("free-yoga-db-plusplus.json")
# Or, in a source checkout, discover the preview automatically:
db = Database.load()

print(db.schema_version, db.release_status)
print(len(db.poses), len(db.routines), len(db.flows))
```

`Database.load()` with no path checks `FYDBPP_DB`, then
`free-yoga-db-plusplus.json` or `generated/free-yoga-db-plusplus.preview.json`
in the working directory, then the source checkout.

## Lookup and localized text

```python
pose = db.pose("warrior-ii")
print(pose.preferred_name("es"))      # es -> base -> en fallback
print(pose.description("ja"))
print(pose.direct_muscles)
print(pose.safety_flags)

routine = db.routine("sunrise-salute")
print(routine.minutes, routine.total_sec, routine.duration_matches)
```

Pose and routine IDs are the stable identity. Localized names never replace
them. The fallback order is `locale -> base language -> en`. Per-field fallback
is used for instructions: a missing localized description or cue falls back to
the English source without discarding other translated fields.

## Search and filters

```python
db.search_poses("warrior")
db.search_poses(muscle="hamstrings")
db.search_poses(pattern="forward_fold")
db.search_routines("sleep")
db.routines_for_intent("mobility")
db.poses_for_muscle("glutes")
db.poses_for_pattern("twist")
```

Search folds case and diacritics. It matches IDs, English names, Sanskrit,
localized preferred names, aliases, categories, intents, and localized routine
titles/summaries.

## Flows and routine expansion

```python
routine = db.routine("ashtanga-primary")
timeline = routine.expand(db)
print(len(timeline), sum(step.hold_sec for step in timeline))
```

Expansion resolves every pose and flow, expands rounds, and produces a linear
timeline. A routine's flow-block `holdSec` is authoritative. If it differs from
the flow's own `estimatedSec`, the flow holds are distributed proportionally so
the routine total stays exact; those steps have `ExpandedStep.scaled == True`.

This matters for the full Ashtanga Primary Series, whose Surya A/B blocks are
paced longer than the shared base flows.

## Evidence and media

```python
reference = db.evidence("mustian2013YogasSleep")
for media_id, entry in db.media.items():
    print(media_id, entry["license"], entry["status"])
```

Evidence is routine-level. Pose muscle annotations are descriptive and carry
their own confidence/review status; they are not EMG claims.

## Validation

```python
errors = db.validate()
assert not errors, errors
```

Semantic validation checks counts, IDs, licenses, source references,
classification values, muscle ontology, safety flags, flow references, routine
references, durations, evidence IDs, localized entries, and media licenses.

With `jsonschema` installed, validate against the normative schema too:

```sh
fydbpp validate --schema ../../schemas/free-yoga-db-plusplus.schema.json
# In a source checkout:
fydbpp validate --schema-default
```

## CLI

```sh
fydbpp info
fydbpp poses --muscle hamstrings
fydbpp poses --pattern backbend --limit 10
fydbpp pose warrior-ii
fydbpp routines --intent sleep
fydbpp routine ashtanga-primary
fydbpp routine sunrise-salute --expand
fydbpp flows
fydbpp search "hip opening"
fydbpp evidence mustian2013YogasSleep
fydbpp locales
fydbpp validate --schema-default
fydbpp export --format csv --output exports/csv
fydbpp export --format sqlite --output exports/fydbpp.sqlite
```

Every command accepts `--db PATH`, `--locale LOCALE`, and `--json`. Global
options may appear before or after the subcommand.

CSV export writes `poses.csv`, `routines.csv`, `routine_steps.csv`,
`flows.csv`, `flow_steps.csv`, `evidence.csv`, and `media.csv`. SQLite export
keeps the same tables plus a `metadata` table containing the schema version,
release status, database license, and the complete JSON payload.

## Test

```sh
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

From the repository root:

```sh
make test
```

## Related

- [Database preview](../../docs/GENERATED-DATABASE.md)
- [Schema](../../docs/SCHEMA.md)
- [Multilingual policy](../../docs/MULTILINGUAL.md)
- [Language support plan](../../docs/LANGUAGE-SUPPORT.md)
