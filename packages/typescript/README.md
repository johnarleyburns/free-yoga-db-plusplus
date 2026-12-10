# @fydbpp/core

Browser-safe JavaScript loader, search, and validation for
[Free Yoga DB++](../../README.md), with TypeScript declarations.

**License split:** this package is MIT code. It does **not** embed the database.
The database is a separate CC BY-SA 4.0 data artifact. If you bundle both, say
“MIT code; CC BY-SA 4.0 data.”

- ESM, no build step, no runtime dependencies
- Works in browsers, Node, Deno, and Bun
- Node-only file loading lives in the `./node` subpath
- No network access unless you pass a URL
- No mutation of the source document

## Install

```sh
npm install @fydbpp/core
```

or use this source directory directly.

## Load

```js
import { loadDatabase } from "@fydbpp/core";

const db = await loadDatabase(fetch("/data/free-yoga-db-plusplus.json"));
// Also accepted: a plain object, JSON text, Response, Blob, URL, or ArrayBuffer.

console.log(db.schemaVersion, db.releaseStatus);
console.log(db.poses.size, db.routines.size, db.flows.size);
```

Node file loading:

```js
import { loadDatabaseFromFile } from "@fydbpp/core/node";

const db = await loadDatabaseFromFile("./free-yoga-db-plusplus.json");
```

`loadDatabase` with a URL fetches it. Pass a custom `fetch` for tests or
non-standard runtimes:

```js
const db = await loadDatabase("https://example.test/db.json", { fetch: myFetch });
```

## Lookup and localized text

```js
const pose = db.pose("warrior-ii");
console.log(pose.preferredName("es"));   // es -> base -> en fallback
console.log(pose.description("ja"));
console.log(pose.directMuscles);
console.log(pose.safetyFlags);

const routine = db.routine("sunrise-salute");
console.log(routine.minutes, routine.totalSec, routine.durationMatches);
```

Pose and routine IDs are the stable identity. Localized names never replace
them. Fallback is per field: a missing localized description or cue falls back
to English without discarding other translated fields.

## Search and filters

```js
db.searchPoses("warrior");
db.searchPoses("", "en", { muscle: "hamstrings" });
db.searchPoses("", "en", { pattern: "forward_fold" });
db.searchRoutines("sleep");
db.routinesForIntent("mobility");
db.posesForMuscle("glutes");
db.posesForPattern("twist");
```

Search folds case and diacritics. It matches IDs, English names, Sanskrit,
localized preferred names, aliases, alternate names, categories, intents, and
localized routine titles/summaries.

## Flows and routine expansion

```js
const routine = db.routine("ashtanga-primary");
const timeline = routine.expand(db);
console.log(timeline.length, timeline.reduce((sum, step) => sum + step.holdSec, 0));
```

Expansion resolves every pose and flow, expands rounds, and returns
`ExpandedStep` records. A routine's flow-block `holdSec` is authoritative. If it
differs from the flow's `estimatedSec`, flow holds are distributed
proportionally so the routine total stays exact; those steps have
`expandedStep.scaled === true`.

This matters for the full Ashtanga Primary Series, whose Surya A/B blocks are
paced longer than the shared base flows.

## Evidence and media

```js
const reference = db.evidence("mustian2013YogasSleep");
for (const [mediaId, entry] of Object.entries(db.media)) {
  console.log(mediaId, entry.license, entry.status);
}
```

Evidence is routine-level. Pose muscle annotations are descriptive and carry
their own confidence/review status; they are not EMG claims.

## Validation

```js
const errors = db.validate();
if (errors.length) throw new Error(errors.join("\n"));
```

Validation checks counts, IDs, licenses, source references, classification
values, muscle ontology, safety flags, flow references, routine references,
durations, evidence IDs, localized entries, and media licenses.

For the normative JSON Schema, use the Python reference CLI or any JSON Schema
validator with `schemas/free-yoga-db-plusplus.schema.json`.

## Types

`src/index.d.ts` declares the document shape, wrappers, filters, validation,
and loader. Importing the package gives TypeScript these declarations
automatically through the `exports` map.

## Test

```sh
node --test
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
