# Language support

Status: planning, 2026-12-10.

## 1. Recommendation

Support **five first-class languages**:

| Language | Primary audience | Package role | Priority |
|---|---|---|---|
| **Python** | Research, data science, CLI, reference implementation | Canonical loader, validator, search, export | P0 |
| **Swift** | Cladiron, iOS, iPadOS, watchOS, macOS | Foundation-only offline package | P0 |
| **Kotlin/JVM** | Android, JVM, server-side apps | `kotlinx.serialization` package | P0 |
| **TypeScript / JavaScript** | Web apps, notebooks, static sites, Node/Deno/Bun | Browser-safe ESM/CJS package + types | P0 |
| **R** | Biostatistics, epidemiology, clinical research | `jsonlite`-only package + data.frame helpers | P0 |

Also ship **language-neutral research exports**:

- JSON (canonical)
- JSON Schema
- CSV tables (poses, routines, steps, evidence, media, attribution)
- SQLite database
- optional Parquet for large analyses

This set is sufficient for the stated purposes:

- **Cladiron** needs Swift.
- **Android/JVM consumers** need Kotlin.
- **Research groups** need Python and R; SQLite/CSV covers Julia, SAS, SPSS,
  Stata, and ad-hoc analysis without another package.
- **Web users** need JavaScript/TypeScript.

This matches the current `free-exercise-db++` precedent: Python, Swift,
Kotlin/JVM, and R packages, plus a C health bridge. `free-exercise-db++` does
**not** currently ship a JavaScript/TypeScript package; fydb++ should add one
because the database is JSON and the web is a first-class consumer.

| Language | free-exercise-db++ today | fydb++ plan |
|---|---|---|
| Python | Yes, reference + CLI | Yes, reference + CLI |
| Swift | Yes, Foundation-only | Yes, Cladiron/Apple |
| Kotlin/JVM | Yes | Yes |
| R | Yes, `jsonlite`-only | Yes |
| C | Health bridge ABI | Defer full C ABI |
| JavaScript/TypeScript | No | **Yes, web-first** |
| Julia / Go / Rust / Java | No | Defer until demand |

## 2. Why these five

### Python

- The reference implementation and the place where schema validation, import,
  media audit, and evidence checks live.
- The easiest path for research groups to load JSON, query poses, and export
  pandas/CSV.
- A CLI is valuable for maintainers and CI.
- Do not make other languages depend on Python at runtime. Python is the
  reference, not a service.

### Swift

- Required by Cladiron.
- Foundation-only Swift 6; no Python, subprocess, network, UIKit, or SwiftUI
  dependency in the semantic package.
- Ship a code-only MIT package and a separate CC BY-SA data package/resource
  bundle.

### Kotlin/JVM

- Covers Android and plain JVM consumers.
- Use `kotlinx.serialization`; no Android SDK dependency in the core.
- Kotlin Multiplatform is **not** a v0.1 goal. Swift and JS cover the other
  platforms; adding KMP would duplicate them.

### TypeScript / JavaScript

- Web apps, static sites, notebooks, Node/Deno/Bun tools, and browser demos.
- Ship TypeScript types generated from the JSON Schema, an ESM build, and a CJS
  build. Plain JavaScript users consume the same package.
- No Node-only APIs in the core loader; support `fetch`, `File`, `Response`, and
  a plain JSON object.
- Keep the core small. Media rendering, routing, and UI are host concerns.

### R

- Research groups in biostatistics, epidemiology, and clinical trials expect a
  native R package, not a Python bridge.
- Keep dependencies to `jsonlite`; return canonical lists and opt-in
  `data.frame` views.
- Preserve stable IDs, missingness, confidence, and provenance columns.

## 3. What each package must do in v0.1

| Capability | Python | Swift | Kotlin | TS/JS | R |
|---|---|---|---|---|---|
| Load bundled database | Yes | Yes | Yes | Yes | Yes |
| Load from file/bytes/object | Yes | Yes | Yes | Yes | Yes |
| Typed models | Yes | Yes | Yes | Yes | Lists/data.frames |
| Pose/routine lookup | Yes | Yes | Yes | Yes | Yes |
| Search/filter | Yes | Yes | Yes | Yes | Yes |
| Evidence lookup | Yes | Yes | Yes | Yes | Yes |
| Media/attribution lookup | Yes | Yes | Yes | Yes | Yes |
| Localized names/instructions | Yes | Yes | Yes | Yes | Yes |
| Locale fallback | Yes | Yes | Yes | Yes | Yes |
| Validate references | Yes | Basic | Basic | Basic | Basic |
| Expand flows/rounds | Yes | Yes | Yes | Yes | Later |
| Compute routine duration | Yes | Yes | Yes | Yes | Yes |
| CSV/SQLite export | Yes | No | No | No | Yes |
| Browser support | No | No | No | Yes | No |
| CLI | Yes | No | No | Optional | No |

The JSON Schema and the Python reference are the contract. Other packages may
ship a smaller feature surface, but they must not silently reinterpret IDs,
licenses, durations, or evidence.

All packages also implement the same localization fallback from
[docs/MULTILINGUAL.md](MULTILINGUAL.md): `locale -> base language -> en`.
Supported locales are `en`, `es`, `de`, `zh-Hans`, `zh-Hant`, `pt-BR`, `fr`,
`ja`, `ko`, `hi`, `ar`, `he`, `ru`, `nl`, and `it`.

## 4. Package names and licensing

Working names:

| Ecosystem | Code package (MIT) | Data package (CC BY-SA 4.0) |
|---|---|---|
| Python | `fydbpp` | `fydbpp-data` |
| Swift | `FreeYogaDBPlusPlus` | `FreeYogaDBPlusPlusData` |
| Kotlin/JVM | `fydbpp` | `fydbpp-data` |
| npm | `@fydbpp/core` | `@fydbpp/data` |
| R | `fydbpp` (code + bundled data) | bundled data clearly labeled |

Rules:

- A code-only package contains loaders, schema types, search, validation, and
  evidence lookup. It contains **no OYP-derived text**.
- A data package contains the generated database, media manifest, and
  attribution. It is **CC BY-SA 4.0**.
- A combined package must say **“MIT code; CC BY-SA 4.0 data”** in its README,
  package metadata, and about screen.
- Do not generate Swift/Kotlin/TypeScript source files that embed OYP-derived
  descriptions or cues. Load them from the data package at runtime.
- Every package ships the license texts and an attribution manifest.

## 5. Research exports

The fastest way to support Julia, SAS, SPSS, Stata, and Excel users is not more
language packages. It is better exports:

- `poses.csv`
- `routines.csv`
- `routine_steps.csv`
- `evidence.csv`
- `media.csv`
- `attribution.csv`
- `free-yoga-db-plusplus.sqlite`
- optional `poses.parquet`

Each table keeps stable IDs, source references, license fields, confidence,
review status, and missingness. Provide a codebook and a CITATION.cff so
research groups can cite a pinned release.

## 6. Build order

### v0.1

1. Canonical JSON + JSON Schema + generated checksums.
2. Python reference package and CLI.
3. Swift package for Cladiron.
4. Kotlin/JVM package.
5. TypeScript/JavaScript package with generated types.
6. R package with `jsonlite`.
7. CSV and SQLite exports.
8. Localization schema, 15-locale manifest, and fallback APIs in every package.

### v0.2

- Cross-language fixture parity for load, lookup, search, duration, evidence,
  and media attribution.
- Browser demo using `@fydbpp/core` + `@fydbpp/data`.
- R data.frame helpers and Python pandas helpers.
- Release automation and package publishing.

### Later, only on demand

- C ABI for embedded/native hosts.
- Julia package.
- Go and Rust packages.
- Java package (Kotlin/JVM already interoperates).
- WebAssembly build.
- Kotlin Multiplatform.

Do not add a language just for completeness. Each package is a maintenance
contract: tests, releases, schema migrations, and license audits.

## 7. Testing and parity

- One shared fixture suite: load, pose lookup, routine lookup, search by
  name/Sanskrit/alias, muscle filter, safety filter, routine duration, evidence
  lookup, and media attribution.
- Python generates the expected outputs; every package must match the fields it
  claims to support.
- JSON Schema validation runs in CI for the canonical database.
- CI matrix: Python 3.12, Swift 6, Kotlin 2.x/JVM, Node 20/22 + TypeScript, R 4.x.
- Publish a feature matrix per release so users know which package implements
  which capability.
- Do not claim full semantic parity across all languages until the fixture suite
  proves it.

## 8. Implementation status

As of 2026-12-10:

| Package | Path | Status |
|---|---|---|
| Python | `packages/python` | Implemented: loader, search, expansion, validation, CSV/SQLite export, CLI; 27 tests pass |
| TypeScript/JavaScript | `packages/typescript` | Implemented: browser-safe ESM loader, search, expansion, validation, types, Node file subpath; 16 tests pass |
| Kotlin/JVM | `packages/kotlin/fydbpp` | Implemented: loader, search, expansion, validation; 15 tests pass |
| Swift | `packages/swift/FreeYogaDBPlusPlus` | Implemented: Foundation-only loader, search, expansion, validation; 15 tests pass on Linux |
| R | `packages/r/fydbpp` | Implemented: loader, search, expansion, validation, data frames; tests run when `Rscript`/`testthat` are installed |

All packages use the same locale chain, stable IDs, flow-block scaling rule,
and evidence/media lookup conventions. The Swift data package
(`FreeYogaDBPlusPlusData`) is still a release-time artifact; the code package
does not embed OYP-derived content.

`fixtures/parity.json` is the shared contract: counts, locale chains, selected
pose names/muscles/patterns, routine totals/expansion/scaling, and evidence.
Regenerate it deliberately with `make parity` after a data change. All five
packages assert against it.

Package publishing is the remaining v0.1 package work.

## 9. Decision summary

**Yes:** Swift, Kotlin, Python, R, and JavaScript/TypeScript are sufficient for
Cladiron, app consumers, web users, and research groups.

**Add:** CSV/SQLite exports. They cover more research tooling than a Julia or Go
package would.

**Defer:** C ABI, Julia, Go, Rust, Java, WebAssembly, and Kotlin Multiplatform
until there is real demand.

## 10. References

- [free-exercise-db++](https://github.com/johnarleyburns/free-exercise-db-plusplus)
  — Python, Swift, Kotlin/JVM, R, and C bridge precedent.
- [JSON Schema](https://json-schema.org/) — language-neutral contract.
- [REUSE](https://reuse.software/) — per-file licensing.
- [Citation File Format](https://citation-file-format.github.io/) — release
  citation metadata.
