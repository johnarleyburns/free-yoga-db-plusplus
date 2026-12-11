# Free Yoga DB++ — creation plan

Status: planning and partial implementation. The authored pose records, eight
routine JSON records, composite flows, OYP snapshot, validation tooling, and a
generated preview database are in the repository. The `0.1.0-preview` package is
published on GitHub Releases; v1.0 is pending schema freeze.

## 1. Purpose

Build **Free Yoga DB++** (`fydb++`) as the yoga equivalent of
[free-exercise-db++](https://github.com/johnarleyburns/free-exercise-db-plusplus):

- a stable, versioned yoga pose and routine database;
- an annotation layer with normalized anatomy and movement classification;
- an evidence layer with citations and explicit claim scope;
- 2D media with per-file licensing and attribution;
- generated JSON, JSON Schema, validation, and app-facing packages;
- a clean integration path for Cladiron’s Yoga + Mindfulness feature.

The first consumer is Cladiron, but the database must be useful to any yoga app,
teacher, or researcher.

## 2. Relationship to the existing projects

### 2.1 free-exercise-db++

Reuse its architecture and conventions:

- one generated JSON database plus a JSON Schema;
- a metadata block with source hashes and counts;
- stable IDs;
- a normalized muscle ontology;
- movement/pattern classification;
- evidence references attached to annotations;
- generated packages for apps;
- release notes and checksums.

Do **not** reuse its exercise records. It has no yoga data.

### 2.2 Open Yoga Poses

Use [Open Yoga Poses](https://github.com/syntithenai/open-yoga-poses) as the
seed for pose IDs, English/Sanskrit names, categories, and teaching fields. It
is CC BY-SA 4.0. OYP’s 4 short routines are reference examples, not part of the
Cladiron catalog; they may be imported later as `source: open-yoga-poses`
community routines if useful.

Rules:

- preserve the OYP pose ID where possible;
- keep a `sourceRefs` entry on every field or record that is copied/adapted from
  OYP;
- attribute OYP in the database metadata, per-record source block, and repo
  README;
- do not relicense OYP-derived content as MIT or CC BY 4.0;
- any adapted OYP content remains CC BY-SA 4.0.

If a permissive database is required later, run a separate clean-room rewrite
of all OYP-derived fields. That is **Track B**, not this plan.

## 3. Scope

### 3.1 v0.1 — usable core

- 291 seed poses from Open Yoga Poses plus 49 authored records (39 missing
  poses and 10 variations), with stable IDs and source references.
- Normalized 20-muscle ontology.
- Movement classification for every pose.
- Evidence references for the 8 Cladiron routines.
- 8 full-length routines with ordered steps, holds, sides, sections, cues, and
  provenance.
- 2D media coverage for the poses used by the 8 routines, with a documented
  fallback for gaps.
- Generated `free-yoga-db-plusplus.json` + schema.
- Validation and CI.
- Localization schema and the 15-locale manifest.
- Python, Swift, Kotlin, TypeScript/JavaScript, and R packages.

### 3.2 v1.0 — complete catalog

- 2D media coverage for all 340 poses or an explicit “no approved media” state.
- Localized names/instructions for all 15 supported locales.
- Full evidence review of pose-level muscle claims where evidence exists.
- Routine coverage beyond the initial 8.
- Published release with checksums and app integration notes.

### 3.3 Out of scope

- 3D character meshes in the app-facing package.
- Scraped content from Yoga Journal, Tummee, FLOW, Yoga-82, 3DYoga90, Yogism,
  or YogaDB.
- Medical diagnosis, treatment claims, or individualized prescriptions.
- Proprietary teacher-training dialogue or trademarked style branding.
- A routine builder UI in the database repo.

## 4. Licensing model

This is the most important design decision.

### 4.1 License split

| Layer | License |
|---|---|
| Code, schemas, tools, packages | **MIT** |
| Original fydb++ pose records, cues, routines, annotations, evidence notes, movement taxonomy | **CC BY 4.0** |
| Original fydb++ translations and localized text | **CC BY 4.0** |
| Translations/adaptations of OYP-derived text | **CC BY-SA 4.0** |
| Content copied/adapted from Open Yoga Poses | **CC BY-SA 4.0** |
| Wikimedia Commons media | per-file CC/PD license |
| Yoga For All media | **CC BY 4.0** |
| Generated database containing OYP-derived content | **CC BY-SA 4.0** |

### 4.2 Why the database is not MIT-only

Open Yoga Poses is CC BY-SA 4.0. If fydb++ copies or adapts its catalog fields,
the adapted content must stay CC BY-SA 4.0. A database that contains that
content is therefore distributed under CC BY-SA 4.0 as a whole, even though the
code and tooling are MIT.

This is not a blocker for Cladiron (GPLv3-or-later), but it is a real
obligation: attribution, a link to the license, and sharing of changes to the
CC BY-SA content. Legal review is complete as of 2026-12-10 by owner
attestation; see [REVIEWS.json](REVIEWS.json).

### 4.3 Per-file licensing

Use [REUSE](https://reuse.software/) conventions:

- `LICENSES/MIT.txt`
- `LICENSES/CC-BY-4.0.txt`
- `LICENSES/CC-BY-SA-4.0.txt`
- `LICENSES/CC0-1.0.txt`
- `REUSE.toml` with path-based defaults;
- per-record `license` and `sourceRefs` in the JSON;
- per-media `license`, `licenseUrl`, `author`, `attributionText`.

### 4.4 Allowed media licenses

Allowed:

- Public domain
- CC0 1.0
- CC BY 2.0, 2.5, 3.0, 4.0
- CC BY-SA 2.0, 2.5, 3.0, 4.0

Rejected:

- CC BY-NC (any version)
- CC BY-ND (any version)
- GFDL-only
- “fair use”
- no license / unclear license
- screenshots or scans of copyrighted books
- images with visible third-party logos or watermarks

## 5. Repository layout

```text
free-yoga-db-plusplus/
  README.md
  PLAN.md
  LICENSE
  REUSE.toml
  LICENSES/
  schemas/
    free-yoga-db-plusplus.schema.json
    media.schema.json
    routine.schema.json
  resources/
    muscles.json
    movements.json
    equipment.json
    evidence.json
    licenses.json
  data/
    poses/
    routines/
    media-manifest.json
    source-map.json
  generated/
    free-yoga-db-plusplus.json
    free-yoga-db-plusplus.min.json
    checksums.txt
  media/
    thumbs/
    full/
  tools/
    import_open_yoga_poses.py
    import_wikimedia.py
    validate.py
    build.py
    audit_licenses.py
  packages/
    python/
    swift/
  docs/
    LICENSING.md
    SCHEMA.md
    MEDIA-POLICY.md
    ROUTINES.md
    MULTILINGUAL.md
    APP-INTEGRATION.md
  translations/
    locale-manifest.json
    README.md
    <locale>.json
    instructions/
  tests/
```

## 6. Data model

### 6.1 Top-level database

```json
{
  "metadata": {
    "schemaVersion": "0.1.0",
    "generatedAt": "2026-12-10T00:00:00Z",
    "upstream": {
      "openYogaPoses": {
        "repo": "syntithenai/open-yoga-poses",
        "commit": "<commit>",
        "catalogSha256": "<sha256>",
        "license": "CC-BY-SA-4.0"
      }
    },
    "counts": {
      "poses": 340,
      "routines": 8,
      "media": 0
    },
    "licenses": {
      "code": "MIT",
      "originalAnnotations": "CC-BY-4.0",
      "openYogaPosesDerived": "CC-BY-SA-4.0",
      "database": "CC-BY-SA-4.0"
    },
    "localization": {
      "defaultLocale": "en",
      "supportedLocales": [
        "en", "es", "de", "zh-Hans", "zh-Hant", "pt-BR", "fr",
        "ja", "ko", "hi", "ar", "he", "ru", "nl", "it"
      ],
      "fallbackPolicy": "locale -> base language -> en",
      "catalogVersion": "0.1.0"
    }
  },
  "muscleOntology": [],
  "movementPatterns": [],
  "evidence": {
    "references": {},
    "claims": {}
  },
  "poses": {},
  "routines": {},
  "media": {}
}
```

### 6.2 Pose record

```json
{
  "poseId": "warrior-ii",
  "source": {
    "name": "Warrior II Pose",
    "sanskrit": "Virabhadrasana B",
    "altNames": ["Warrior 2"],
    "category": "standing",
    "description": "…",
    "goodFor": "…",
    "breathCue": "…",
    "props": ["block"],
    "modifications": ["…"],
    "deepen": ["…"],
    "avoidIf": ["…"],
    "commonMistakes": ["…"],
    "alignmentCues": ["…"],
    "defaultHoldSec": 30,
    "sourceRefs": ["open-yoga-poses:warrior-ii"],
    "license": "CC-BY-SA-4.0"
  },
  "classification": {
    "bodyPosition": "standing",
    "movementPatterns": ["lunge", "hip_opening", "shoulder_opening"],
    "plane": "frontal",
    "symmetry": "unilateral",
    "intensity": "moderate",
    "props": ["none"]
  },
  "annotation": {
    "directMuscles": ["quadriceps", "glutes"],
    "indirectMuscles": ["hamstrings", "abdominals"],
    "stabilizers": ["calves", "lower_back"],
    "confidence": "medium",
    "evidenceRefs": [],
    "safetyFlags": ["knee_tracking", "shoulder_elevation"],
    "reviewStatus": "provisional"
  },
  "media": {
    "primaryMediaId": "wikimedia-warrior-ii-01",
    "mediaIds": ["wikimedia-warrior-ii-01"],
    "status": "approved"
  },
  "localizedNames": {},
  "localizedInstructions": {}
}
```

Variation records add `variantOf` and `variantNote`. The base record remains
canonical; the variation record carries only the changed shape, cues, and
safety notes. Media `status` is `no-media`, `queued`, or `approved`.

`localizedNames` is keyed by BCP-47 locale and holds `preferred`, `aliases`,
`sourceRefs`, and `reviewStatus`. `localizedInstructions` is keyed by locale and
holds translated description, alignment cues, modifications, cautions, and
breath cue. See [docs/MULTILINGUAL.md](docs/MULTILINGUAL.md).

### 6.3 Routine record

```json
{
  "routineId": "sunrise-salute",
  "title": "Sunrise Salute",
  "minutes": 10,
  "level": "beginner",
  "intent": ["mobility", "warm_up"],
  "provenance": {
    "source": "classical-surya-namaskar",
    "sourceRefs": ["fydb:routine:sunrise-salute"],
    "license": "CC-BY-4.0",
    "changes": "5 rounds, 10-minute pacing, original cue text"
  },
  "evidence": {
    "level": "direct",
    "scienceCitationIDs": [],
    "safetyCitationIDs": [],
    "note": "…"
  },
  "steps": [
    {
      "section": "Warm-up",
      "poseId": "mountain",
      "holdSec": 30,
      "side": "none",
      "cue": "…"
    },
    {
      "section": "Sun Salutations",
      "flowId": "surya-namaskara-a",
      "holdSec": 60,
      "rounds": 3,
      "side": "none",
      "cue": "Move through three rounds of Surya A."
    }
  ],
  "localizedRoutines": {}
}
```

A step has either `poseId` or `flowId`. For a flow step, `holdSec` is seconds
per round and total time is `holdSec × rounds`. The flow record lists the
ordered pose IDs in `data/flows/`.

`localizedRoutines` is keyed by locale and holds a localized title, summary,
source references, and review status. Step-cue localization is a later phase
and requires stable step IDs.

### 6.4 Media record

```json
{
  "mediaId": "wikimedia-warrior-ii-01",
  "poseId": "warrior-ii",
  "type": "photo",
  "source": "wikimedia-commons",
  "filePageUrl": "https://commons.wikimedia.org/wiki/File:…",
  "sourceUrl": "https://upload.wikimedia.org/…",
  "author": "…",
  "license": "CC-BY-SA-4.0",
  "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
  "attributionText": "…",
  "sha256": "…",
  "width": 1200,
  "height": 1600,
  "mimeType": "image/jpeg",
  "altText": "…",
  "modelReleaseStatus": "unknown",
  "reviewStatus": "approved"
}
```

## 7. Normalized muscle ontology

Reuse the exact 20-muscle ontology from free-exercise-db++ so the two databases
can interoperate:

```text
abdominals
abductors
adductors
biceps
calves
chest
forearms
glutes
hamstrings
lats
lower_back
middle_back
neck
quadriceps
shoulders
traps
triceps
tibialis
rotator_cuff
hip_flexors
```

Open Yoga Poses currently uses 75 free-text muscle strings. The import tool
must map them into this ontology, with an explicit `muscleMap` resource and a
review queue for ambiguous labels.

Initial mapping examples:

| OYP label | fydb++ muscle | Notes |
|---|---|---|
| `core` | `abdominals` | plus `lower_back` where the source text says spinal support |
| `quads` / `quadriceps` | `quadriceps` | canonical |
| `hamstrings` | `hamstrings` | canonical |
| `glutes` / `standing-leg glutes` | `glutes` | canonical |
| `spinal erectors` / `spinal extensors` | `lower_back` | canonical |
| `postural muscles` | `lower_back` + `abdominals` | ambiguous; review required |
| `IT band` | `abductors` | approximate; review required |
| `side body` | `abdominals` + `lats` | approximate; review required |
| `hip flexors` | `hip_flexors` | canonical |
| `rotator cuff` | `rotator_cuff` | canonical |
| `tibialis` | `tibialis` | canonical |

Rules:

- direct/indirect/stabilizer roles are separate arrays;
- no muscle claim without a confidence value;
- no pose-level EMG claim unless a citation exists;
- ambiguous mappings stay `reviewStatus: provisional` and are listed in
  `reports/muscle-review.json`.

## 8. Movement classification

Yoga needs a taxonomy that is richer than strength training but still
machine-readable.

### 8.1 Body position

```text
standing
seated
supine
prone
kneeling
floor
inverted
arm_balance
chair
transition
breath
```

`floor` is a generic OYP category for records that cannot yet be resolved to
seated, supine, prone, or kneeling. The preview database marks those records
provisional; refine them before v0.1.

### 8.2 Movement patterns

Reuse free-exercise-db++ patterns where they fit, and add yoga-specific ones:

```text
squat
lunge
hip_hinge
horizontal_push
vertical_push
horizontal_pull
vertical_pull
shoulder_flexion
shoulder_extension
shoulder_abduction
shoulder_external_rotation
shoulder_internal_rotation
elbow_flexion
elbow_extension
hip_abduction
hip_adduction
hip_extension
hip_flexion
hip_external_rotation
hip_internal_rotation
knee_extension
knee_flexion
ankle_dorsiflexion
ankle_plantarflexion
spinal_flexion
spinal_extension
spinal_rotation
lateral_flexion
forward_fold
backbend
twist
side_bend
hip_opening
shoulder_opening
balance
inversion
arm_balance
breathwork
rest
transition
core
shoulder_elevation
shoulder_depression
neck_flexion
neck_extension
neck_rotation
neck_lateral_flexion
```

`core`, `shoulder_elevation`, `shoulder_depression`, and the neck patterns are
authored extensions needed by the Hot 26, Spine & Breath, and Chair Yoga
records. They are documented in [docs/AUTHORED-POSES.md](docs/AUTHORED-POSES.md).

### 8.3 Other classification fields

- `plane`: `sagittal`, `frontal`, `transverse`, `multi`.
- `symmetry`: `bilateral`, `unilateral`, `alternating`.
- `intensity`: `gentle`, `moderate`, `vigorous`.
- `load`: `bodyweight`, `prop_supported`, `chair_supported`.
- `props`: normalized equipment IDs from `resources/equipment.json`.
- `safetyFlags`: `wrist_load`, `knee_tracking`, `neck_extension`,
  `inversion`, `heat`, `balance_risk`, `pregnancy_caution`,
  `osteoporosis_caution`, `recent_surgery_caution`.

## 9. Evidence layer

### 9.1 Evidence references

Every reference gets a stable ID, citation, type, DOI/PMID/URL, and claim
scope. Start with the Cladiron yoga evidence pool:

```text
suryaNamaskarSystematicReview2026
stec2023SuryaStress
suryaNamaskarRct2025
yinYogaRct2018
hylander2017YinYomi
yinYogaAnxietyRct2024
vinyasaAcuteCrossover2023
vinyasaSleepPilot2026
pina2021VinyasaAcute
bieber2021AshtangaMDD
ashtangaBalancePilot2015
ashtangaBoneRct2015
hotYogaSystematicReview2025
bikramDepressionRct2021
hunter2018BikramHeart
hui2022HotYogaWellbeing
mustian2013YogasSleep
simon2021KundaliniGAD
hofmann2015KundaliniProtocol
yao2023ChairYogaOA
park2017ChairYogaOA
hotYogaAdverseSurvey2016
yogaAdverseEventsReview2013
```

### 9.2 Claims

Each claim has:

- `claimId`;
- `scope`: `pose`, `style`, `routine`, `component`;
- `evidenceLevel`: `direct`, `generalYogaOnly`, `none`;
- `confidence`: `high`, `moderate`, `low`;
- `references`;
- `caveats`;
- `reviewStatus`.

Rules:

- Routine-level evidence is the primary unit for Cladiron’s “The Science”
  sheet.
- Pose-level muscle evidence is optional and must not be invented.
- No medical claims. Use “associated with” language.
- A routine with no direct evidence is not admitted to the Cladiron catalog.
- Safety references are separate from efficacy references.

## 10. 2D media policy

### 10.1 Source priority

1. Wikimedia Commons photo of the exact asana.
2. Wikimedia Commons photo of the closest cataloged base asana, recorded as a
   labeled representative image when no exact photo exists.
3. Original fydb++ illustration.
4. No media; show a text-only pose card.

Yoga For All does **not** cover all poses. It is a 10-pose dataset, not a
general fallback.

### 10.2 Wikimedia workflow

For each pose:

1. Search Commons by English name, Sanskrit name, and alt names.
2. Pull `imageinfo` with `extmetadata`.
3. Accept only public-domain/CC0/CC BY/CC BY-SA licenses.
4. Reject NC, ND, GFDL-only, fair use, and unclear licenses.
5. Download a reasonable thumbnail (e.g. 1200 px longest side) and compute
   SHA-256.
6. Record author, license, license URL, file page, attribution string, and
   alt text.
7. Flag photos with identifiable people as `modelReleaseStatus: unknown` until
   reviewed.
8. Prefer illustrations/diagrams where available.
9. Keep a rejected-candidates log.

### 10.3 Yoga For All workflow

- Use only for its 10 asanas:
  Anantasana, Ardha Kati Chakrasana, Bhujangasana, Kati Chakrasana,
  Marjariasana, Parvatasana, Sarvangasana, Tadasana, Vajrasana, Viparita Karani.
- License: CC BY 4.0.
- Attribute the dataset and the paper.
- Record `source: yoga-for-all` and the exact image path.
- Do not use it for unrelated poses.

### 10.4 Attribution templates

Wikimedia:

> “<File name>” by <author>, <license>, via Wikimedia Commons. Source:
> <file page URL>. Changes: cropped/resized.

Yoga For All:

> Image from “Yoga for all: A Comprehensive Collection of Yoga Images and
> Videos dataset” (Suryawanshi et al., 2023), CC BY 4.0. Source: <dataset URL>.

Open Yoga Poses:

> Pose catalog and teaching metadata adapted from Open Yoga Poses
> (https://github.com/syntithenai/open-yoga-poses), CC BY-SA 4.0. Changes:
> normalized anatomy, movement classification, evidence annotations, 2D media,
> and routine metadata added by Free Yoga DB++ contributors.

## 11. Full-length routines to port

All eight Cladiron routines move into fydb++ as first-party routine records.
The source sequences and cues remain in
`plans/yoga/2026-12-10/02-routines.md` and `06-new-routines.md`; fydb++ is the
runtime source of truth.

| Routine ID | Title | Minutes | Level | Evidence anchor |
|---|---|---:|---|---|
| `sunrise-salute` | Sunrise Salute | 10 | beginner | `suryaNamaskarSystematicReview2026`, `stec2023SuryaStress`, `suryaNamaskarRct2025` |
| `evening-yin` | Evening Yin | 30 | restorative | `yinYogaRct2018`, `hylander2017YinYomi`, `yinYogaAnxietyRct2024` |
| `power-vinyasa` | Power Vinyasa | 45 | intermediate | `vinyasaAcuteCrossover2023`, `vinyasaSleepPilot2026`, `pina2021VinyasaAcute` |
| `ashtanga-primary` | Ashtanga Primary Series | 90 | advanced | `bieber2021AshtangaMDD`, `ashtangaBalancePilot2015`, `ashtangaBoneRct2015` |
| `hot-26` | Hot 26 | 90 | intermediate-hot | `hotYogaSystematicReview2025`, `bikramDepressionRct2021`, `hunter2018BikramHeart`, `hui2022HotYogaWellbeing` |
| `restorative-sleep` | Restorative Sleep | 45 | all-levels | `mustian2013YogasSleep` |
| `spine-breath-reset` | Spine & Breath Reset | 20 | all-levels | `simon2021KundaliniGAD`, `hofmann2015KundaliniProtocol` |
| `chair-yoga` | Chair Yoga | 30 | beginner | `yao2023ChairYogaOA`, `park2017ChairYogaOA` |

Rules:

- Keep full-length durations. Do not abridge Ashtanga or Hot 26.
- Every step references a pose ID in the database.
- Bilateral steps use `side: right/left`.
- Routines carry provenance, evidence, safety IDs, and media.
- Cues are original fydb++ text; do not copy OYP cues or third-party dialogue.

**Coverage status:** [docs/POSE-COVERAGE.md](docs/POSE-COVERAGE.md) maps every
documented step to OYP. The first-pass gaps — **39 missing pose records** and
**10 variations** — are authored in
[`data/poses/authored-poses.json`](data/poses/authored-poses.json), and
**Power Vinyasa** has a complete 45-minute sequence in
[`data/routines/power-vinyasa.json`](data/routines/power-vinyasa.json). See
[docs/AUTHORED-POSES.md](docs/AUTHORED-POSES.md) and
[docs/POWER-VINYASA.md](docs/POWER-VINYASA.md).

## 12. Validation and CI

### 12.1 Schema validation

- JSON Schema for the database, media manifest, flow, and routine formats.
- Unique pose IDs, flow IDs, and routine IDs.
- Every routine step has exactly one of `poseId` or `flowId`.
- Every pose, flow step, and `variantOf` reference resolves.
- Every science/safety citation resolves to an evidence reference.
- Every media record has source URL, author, license, license URL, and
  attribution.
- Every flow’s step total equals `estimatedSec`; every routine’s
  `holdSec × rounds` total equals its declared minutes.
- Every OYP-derived record has `sourceRefs` and `license: CC-BY-SA-4.0`.

### 12.2 Content validation

- No NC/ND/GFDL-only media.
- No empty names, descriptions, or categories.
- No pose with `defaultHoldSec <= 0`.
- No routine with zero steps.
- No routine with a missing `scienceCitationIDs` array.
- No duplicate media hashes.
- No dead source URLs (link check, with allowlist for blocked publishers).

### 12.3 CI jobs

```text
make validate       # schema + referential integrity
make audit-licenses # media/source license audit
make check-links    # source URLs
make build          # generated JSON + checksums
make test           # unit tests
```

## 13. Packages and app integration

The language-support decision is in
[docs/LANGUAGE-SUPPORT.md](docs/LANGUAGE-SUPPORT.md). First-class packages:
Python, Swift, Kotlin/JVM, TypeScript/JavaScript, and R, plus JSON/CSV/SQLite
exports. C, Julia, Go, Rust, Java, WebAssembly, and Kotlin Multiplatform are
deferred until demand.

All packages implement the same 15-locale fallback from
[docs/MULTILINGUAL.md](docs/MULTILINGUAL.md): `locale -> base language -> en`.
Localized names never replace stable pose or routine IDs.

### 13.1 Python

```python
from fydbpp import Database

db = Database.load("free-yoga-db-plusplus.json")
db.routine("sunrise-salute")
db.pose("warrior-ii")
```

### 13.2 Swift

```swift
import FreeYogaDBPlusPlus

let db = try FreeYogaDBPlusPlus.load(from: .dataPackage)
let routine = try db.routine(id: "sunrise-salute")
```

Package split:

- **`FreeYogaDBPlusPlus`** — MIT code: schemas, loader, validation, search,
  evidence lookup. No embedded OYP-derived records.
- **`FreeYogaDBPlusPlusData`** — CC BY-SA 4.0 content: the generated database,
  media manifest, and attribution. This is a separate package/resource bundle so
  the MIT code stays clean.

If a single package embeds both, its metadata must say “MIT code; CC BY-SA 4.0
data,” and it is not an MIT-only package.

### 13.3 Kotlin, JavaScript/TypeScript, and R

```kotlin
val db = Database.load(File("free-yoga-db-plusplus.json"))
val routine = db.routine("sunrise-salute")
```

```ts
import { loadDatabase } from "@fydbpp/core";
import data from "@fydbpp/data";

const db = loadDatabase(data);
const routine = db.routine("sunrise-salute");
```

```r
db <- load_database()       # bundled data package
routine <- routine(db, "sunrise-salute")
```

Working package names and the feature matrix are in
[docs/LANGUAGE-SUPPORT.md](docs/LANGUAGE-SUPPORT.md). Code remains MIT; data
remains CC BY-SA 4.0.

### 13.4 Cladiron

Cladiron bundles a pinned fydb++ release:

- `free-yoga-db-plusplus.json`
- selected `media/thumbs/` assets
- `LICENSES/` and attribution manifest

The app still owns:

- `MindfulnessSession` persistence;
- `YogaRoutinePlan` expansion and timing;
- `YogaRoutineRunner`;
- weekly Mindfulness ring;
- HealthKit write/read;
- Watch sync and Watch UI.

The app does **not** own the canonical pose/routine catalog anymore. It reads
it from fydb++.

## 14. Milestones

### M0 — repo and licensing (this plan)

- Public repo with README, PLAN, licensing docs.
- Decide Track A (OYP-derived, CC BY-SA) vs Track B (clean-room, permissive).
- Legal review of CC BY-SA 4.0 + GPLv3/App Store. **Complete 2026-12-10 by
  owner attestation.**

### M1 — schema and import

- JSON Schema. **Draft added and enforced in `make validate`.**
- OYP import tool with source hash. **Preview import added.**
- Pose ID/name/Sanskrit normalization. **Preview mapping added.**
- Muscle mapping resource. **75-label mapping added.**
- First generated database with 340 poses and no media. **Preview generated.**

### M2 — evidence and routines

- Evidence reference registry.
- 8 routine records with full steps. **Authored 2026-12-10.**
- Routine-level evidence and safety IDs.
- Validation that every step resolves and every routine totals its minutes.
- Localization schema and 15-locale manifest. **Authored 2026-12-10.**
- Translation catalogs and validator. **All 14 non-English locales populated
  and owner-reviewed 2026-12-10.**

### M3 — media

- Wikimedia import tool and license audit. **Manifest, candidate importer,
  audit, and coverage report added 2026-12-10.**
- Media coverage report for the 8 routines. **Audit prints coverage; all 340
  poses and 100% of routine steps are covered.**
- Yoga For All fallback for its 10 poses.
- Original illustration queue for gaps. **All 340 poses now use Wikimedia
  Commons photos: 293 direct matches and 47 labeled representative photos of the
  closest base pose; no OYP renders remain in the shipped catalog.**

### M4 — packages and Cladiron

- Python, Swift, Kotlin, TypeScript/JavaScript, and R packages. **All five
  reference packages added 2026-12-10.**
- CSV and SQLite exports. **Python exporter added.**
- 15-locale fallback APIs in every package. **Done.**
- Pinned release + checksums. **`v0.1.0-preview` published 2026-12-11 with
  `.tar.gz`, `.zip`, and artifact checksums.**
- Cladiron integration PR.
- Source/The Science/Attribution sheets.

### M5 — v1.0

- Full media coverage or explicit no-media states. **All 340 poses covered by
  Wikimedia Commons photos; 340 flagged with unknown model release and excluded
  from marketing use.**
- Full localization catalogs for the 15 locales. **Done; safety text remains
  English fallback by policy.**
- Release notes and public announcement.

## 15. Risks and open decisions

1. **CC BY-SA share-alike.** The database as a whole will be CC BY-SA 4.0 if it
   contains OYP-derived content. If the product requires a permissive database,
   choose Track B (clean-room rewrite) and accept a longer content authoring
   process.
2. **Wikimedia image quality and rights.** Many yoga photos have identifiable
   people and unclear model releases. Prefer illustrations/diagrams; flag
   photos for review.
3. **Yoga For All coverage.** Only 10 poses. It cannot be the general fallback.
4. **OYP maturity.** New project, small contributor base, generated from
   SynthYoga. Treat its teaching fields as a seed, not gospel.
5. **Evidence overreach.** Pose-level muscle claims often lack direct EMG
   evidence. Use routine-level evidence and mark pose-level claims
   provisional.
6. **Trademark risk.** Hot 26 is a generic name for the Bikram sequence; do not
   use Bikram branding/dialogue. Avoid “Iyengar,” “Viniyoga,” and other
   protected style names in routine names.
7. **App size.** 2D thumbnails are small; 3D bodies are not bundled. Keep the
   app package lean.

## 16. Acceptance criteria for v0.1

- `free-yoga-db-plusplus.json` validates against the schema.
- 340 poses (291 OYP + 49 authored), 8 routines, 20-muscle ontology, movement
  classification.
- Every routine step resolves to a pose or flow.
- Every routine has evidence and safety IDs and totals its declared minutes.
- Every media record has a complete license/attribution block.
- No NC/ND/GFDL-only media.
- The 15-locale manifest and localization schema validate.
- Python, Swift, Kotlin, TypeScript/JavaScript, and R packages load the
  database.
- Cladiron can render the routine picker, source sheet, science sheet, and
  pose media from fydb++ without a network call.

## 17. References

- [free-exercise-db](https://github.com/yuhonas/free-exercise-db)
- [free-exercise-db++](https://github.com/johnarleyburns/free-exercise-db-plusplus)
- [Open Yoga Poses](https://github.com/syntithenai/open-yoga-poses)
- [Open Yoga Poses viewer](https://syntithenai.github.io/open-yoga-poses/)
- [Yoga For All dataset](https://data.mendeley.com/datasets/jc4mmnvcdk/1)
- [Creative Commons licenses](https://creativecommons.org/licenses/)
- [REUSE](https://reuse.software/)
- Cladiron yoga plan: `plans/yoga/2026-12-10/`
