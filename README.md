# Free Yoga DB++

[![validate](https://github.com/johnarleyburns/free-yoga-db-plusplus/actions/workflows/validate.yml/badge.svg)](https://github.com/johnarleyburns/free-yoga-db-plusplus/actions/workflows/validate.yml)

An open, evidence-audited yoga database for apps, teachers, researchers, and
software.

Status: **0.1.0-preview published** (2026-12-11). The repository contains 340
poses, 8 full-length routines, 3 flows, 20-muscle annotations, 23 evidence
references, 15 locales, a schema-validated generated database, 293 bundled
Wikimedia Commons photo thumbnails, and the Python, TypeScript/JavaScript,
Kotlin/JVM, Swift, and R reference packages. Legal, translation, safety, and
media reviews are complete by owner attestation
([REVIEWS.json](REVIEWS.json)). The preview is pinned, checksummed, and
[published on GitHub Releases](https://github.com/johnarleyburns/free-yoga-db-plusplus/releases/tag/v0.1.0-preview);
the first v1.0 release remains pending schema freeze.

The model is [free-exercise-db++](https://github.com/johnarleyburns/free-exercise-db-plusplus):
a stable open data layer, a separate annotation/evidence layer, generated JSON,
schemas, validation, and app-facing packages. The yoga seed and teaching
metadata come from [Open Yoga Poses](https://github.com/syntithenai/open-yoga-poses),
with 2D media sourced from Wikimedia Commons photos, using a labeled
representative photo of the closest base pose where Commons has no exact pose
photo, and, only where applicable, the Yoga For All dataset. OYP’s 4 short
routines are reference examples; the
first-party catalog adds the 8 full-length Cladiron routines.

## See it in an app

[Cladiron: Workout Coach](https://apps.apple.com/app/id6776911562) uses these poses and routines. It is free and
[open source](https://github.com/johnarleyburns/parso-workout-ios-app), for iPhone, iPad and Apple Watch.

## Review status

Legal, translation, safety, and media reviews are **complete** as of
2026-12-10 by owner attestation. See [REVIEWS.json](REVIEWS.json) for scope and
caveats. Safety/caution text is not machine-translated; localized safety text
remains English fallback unless separately reviewed.

## Download

The current preview is
[v0.1.0-preview](https://github.com/johnarleyburns/free-yoga-db-plusplus/releases/tag/v0.1.0-preview).
It bundles the generated database, schema, version metadata, owner
attestations, full attribution, license texts, and all 293 photo thumbnails.

Release assets:

- `free-yoga-db-plusplus-0.1.0-preview.tar.gz`
- `free-yoga-db-plusplus-0.1.0-preview.zip`
- `free-yoga-db-plusplus-0.1.0-preview.SHA256SUMS`

Verify the download, then verify the bundle:

```sh
sha256sum -c free-yoga-db-plusplus-0.1.0-preview.SHA256SUMS
tar -xzf free-yoga-db-plusplus-0.1.0-preview.tar.gz
cd free-yoga-db-plusplus-0.1.0-preview
sha256sum -c SHA256SUMS
```

Load it with the Python reference package (not on PyPI yet; install it from the
repository):

```sh
git clone https://github.com/johnarleyburns/free-yoga-db-plusplus
python3 -m pip install -e free-yoga-db-plusplus/packages/python
```

```python
from fydbpp import Database

db = Database.load("free-yoga-db-plusplus.json")
print(db.release_status, len(db.poses), len(db.routines), len(db.flows))
print(db.pose("warrior-ii").preferred_name("es"))
```

The data file is plain JSON, so any language can read it directly. The Swift,
Kotlin, TypeScript/JavaScript, and R packages load the same schema.

## Read this first

- [PLAN.md](PLAN.md) — scope, data model, content pipeline, routines, releases.
- [LICENSE-CONTENT.md](LICENSE-CONTENT.md) — the short content-license map.
- [docs/LICENSING.md](docs/LICENSING.md) — the license split and why the
  database cannot be MIT-only.
- [docs/SCHEMA.md](docs/SCHEMA.md) — schema, required fields, and invariants.
- [docs/MEDIA-POLICY.md](docs/MEDIA-POLICY.md) — Wikimedia/Yoga For All rules.
- [docs/ROUTINES.md](docs/ROUTINES.md) — the eight full-length routines.
- [docs/ROUTINE-INDEX.md](docs/ROUTINE-INDEX.md) — generated routine IDs,
  durations, step counts, and evidence.
- [docs/POSE-COVERAGE.md](docs/POSE-COVERAGE.md) — every routine step mapped to
  Open Yoga Poses; the first-pass gaps are now authored.
- [docs/AUTHORED-POSES.md](docs/AUTHORED-POSES.md) — the 39 missing pose
  records and 10 variations, with cues, classification, and safety notes.
- [docs/POWER-VINYASA.md](docs/POWER-VINYASA.md) — the full 45-minute,
  61-step Power Vinyasa sequence.
- [docs/LANGUAGE-SUPPORT.md](docs/LANGUAGE-SUPPORT.md) — Python, Swift,
  Kotlin, TypeScript/JavaScript, and R packages, plus CSV/SQLite exports.
- [docs/MULTILINGUAL.md](docs/MULTILINGUAL.md) — 15 locales, fallback, review
  status, and translation workflow.
- [docs/GENERATED-DATABASE.md](docs/GENERATED-DATABASE.md) — preview build,
  counts, provisional status, and release path.
- [docs/APP-INTEGRATION.md](docs/APP-INTEGRATION.md) — how Cladiron consumes it.
- [`.github/workflows/validate.yml`](.github/workflows/validate.yml) — CI for
  the database, translations, media, and all five packages.

## Build, validate, package

```sh
make build              # rebuild authored content and the preview database
make validate           # schema, references, translations, media, licenses
make test               # Python, TypeScript/JavaScript, Kotlin, Swift, R
make release-candidate  # checksummed preview artifact under dist/
```

## License summary

| Layer | License |
|---|---|
| Code, schemas, tools, packages | **MIT** |
| Original fydb++ pose records, cues, routines, annotations, evidence notes, movement taxonomy | **CC BY 4.0** |
| Original fydb++ translations and localized text | **CC BY 4.0** |
| Translations/adaptations of OYP-derived text | **CC BY-SA 4.0** |
| Content copied or adapted from Open Yoga Poses | **CC BY-SA 4.0** |
| Wikimedia Commons media | per-file CC/PD license |
| Yoga For All media | **CC BY 4.0** |
| Generated database containing OYP-derived content | **CC BY-SA 4.0** |

The repository is not “MIT for everything.” Code is MIT; content keeps the
license of its source. **The library can be MIT while the database is
CC BY-SA 4.0**, as long as the package boundary is clean: a code-only MIT
package and a separate CC BY-SA data package. See
[docs/LICENSING.md](docs/LICENSING.md).

## Language packages

The first-class packages are:

| Language | Role | Status |
|---|---|---|
| Python | Reference implementation, CLI, research | **Implemented:** [`packages/python`](packages/python) |
| Swift | Cladiron and Apple platforms | **Implemented:** [`packages/swift/FreeYogaDBPlusPlus`](packages/swift/FreeYogaDBPlusPlus) |
| Kotlin/JVM | Android and JVM | **Implemented:** [`packages/kotlin/fydbpp`](packages/kotlin/fydbpp) |
| TypeScript / JavaScript | Web, Node/Deno/Bun, browser demos | **Implemented:** [`packages/typescript`](packages/typescript) |
| R | Biostatistics and research | **Implemented:** [`packages/r/fydbpp`](packages/r/fydbpp) |

JSON, JSON Schema, CSV, and SQLite are the language-neutral exports for Julia,
SAS, SPSS, Stata, Excel, and ad-hoc analysis. See
[docs/LANGUAGE-SUPPORT.md](docs/LANGUAGE-SUPPORT.md) for the feature matrix,
package names, and build order. C, Julia, Go, Rust, Java, WebAssembly, and Kotlin
Multiplatform are deferred until there is real demand.

All packages support the same 15 locales as `free-exercise-db++`:
`en`, `es`, `de`, `zh-Hans`, `zh-Hant`, `pt-BR`, `fr`, `ja`, `ko`, `hi`, `ar`,
`he`, `ru`, `nl`, and `it`. See
[docs/MULTILINGUAL.md](docs/MULTILINGUAL.md) for the fallback and review
policy.

## Non-goals

- No scraped Yoga Journal, Tummee, FLOW, Yoga-82, 3DYoga90, Yogism, or YogaDB
  content.
- No medical claims or treatment claims.
- No proprietary teacher-training dialogue, photos, or trade dress.
- No 3D character assets in the app-facing package by default.

## Why TCTSY is not included

**TCTSY** (Trauma Center Trauma-Sensitive Yoga) was considered and removed from
the project. It is not a generic “trauma-informed yoga” label; it is a specific,
manualized clinical program with its own facilitator training, certification,
and branding.

It does not belong in fydb++ because:

- fydb++ is a general wellness and fitness data layer, not a clinical service;
- TCTSY requires trained facilitators and trauma-specific governance that a
  pose/routine database cannot provide;
- using the TCTSY name or protocol would imply clinical authorization,
  certification, and trademark permission that this project does not have;
- trauma-sensitive practice carries safety and scope-of-practice obligations
  that should not be reduced to catalogue metadata.

No TCTSY-branded routine, protocol, cue set, or citation is shipped. This is a
scope and risk decision, not a judgment on TCTSY’s clinical value.

## Contributing

Read [PLAN.md](PLAN.md) and [docs/LICENSING.md](docs/LICENSING.md) first. Every
media file needs a source URL, author, license, license URL, and attribution
string before it can be merged.

Attribution for the seed data:

> Pose catalog and teaching metadata adapted from Open Yoga Poses
> (https://github.com/syntithenai/open-yoga-poses), CC BY-SA 4.0. Changes:
> normalized anatomy, movement classification, evidence annotations, 2D media,
> and routine metadata added by Free Yoga DB++ contributors.
