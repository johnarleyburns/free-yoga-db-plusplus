# Schema

This is the v0.1 shape. The normative draft is
[`schemas/free-yoga-db-plusplus.schema.json`](../schemas/free-yoga-db-plusplus.schema.json);
it is stricter than these examples and is enforced by
`tools/validate_schema.py`.

## Top level

```json
{
  "metadata": {},
  "muscleOntology": [],
  "movementPatterns": [],
  "evidence": {
    "references": {},
    "claims": {}
  },
  "poses": {},
  "flows": {},
  "routines": {},
  "media": {},
  "translations": {}
}
```

## `metadata`

Required:

- `schemaVersion`
- `generatedAt`
- `upstream.openYogaPoses.repo`
- `upstream.openYogaPoses.commit`
- `upstream.openYogaPoses.catalogSha256`
- `upstream.openYogaPoses.license`
- `counts.poses`
- `counts.routines`
- `counts.media`
- `licenses.code`
- `licenses.originalAnnotations`
- `licenses.openYogaPosesDerived`
- `licenses.database`
- `localization.defaultLocale`
- `localization.supportedLocales`
- `localization.fallbackPolicy`
- `localization.catalogVersion`

## `poses`

Keyed by `poseId`. Each record has:

| Field | Type | Required | Notes |
|---|---|---|---|
| `poseId` | string | yes | Stable, lowercase, hyphenated |
| `source` | object | yes | Names, Sanskrit, description, cues, props, source refs |
| `classification` | object | yes | Body position, patterns, plane, symmetry, intensity |
| `annotation` | object | yes | Muscles, confidence, evidence refs, safety flags |
| `media` | object | yes | `primaryMediaId`, `mediaIds`, `status` |
| `localizedNames` | object | no | BCP-47 keys; `preferred`, `aliases`, `sourceRefs`, `reviewStatus` |
| `localizedInstructions` | object | no | BCP-47 keys; description, cues, modifications, cautions, breath cue |
| `variantOf` | string | no | Base pose ID for a variation |
| `variantNote` | string | no | What changes from the base pose |

## `routines`

Keyed by `routineId`. Each record has:

| Field | Type | Required | Notes |
|---|---|---|---|
| `routineId` | string | yes | Stable |
| `title` | string | yes | |
| `minutes` | integer | yes | Full length; no abridgement |
| `level` | enum | yes | beginner/all-levels/intermediate/advanced |
| `intent` | string[] | yes | mobility, sleep, anxiety, strength, etc. |
| `provenance` | object | yes | Source, license, changes, sourceRefs |
| `evidence` | object | yes | Level, science/safety IDs, note |
| `steps` | array | yes | Ordered |
| `steps[].poseId` | string | one of | Must resolve in `poses` |
| `steps[].flowId` | string | one of | Must resolve in `flows` |
| `steps[].holdSec` | integer | yes | 1–3600; per round for flows |
| `steps[].rounds` | integer | no | Default 1; total = `holdSec × rounds` |
| `steps[].side` | enum | yes | none/right/left |
| `steps[].section` | string | yes | Section heading |
| `steps[].cue` | string | yes | Original fydb++ cue |
| `localizedRoutines` | object | no | BCP-47 keys; `title`, `summary`, `sourceRefs`, `reviewStatus` |

## `flows`

Keyed by `flowId`. Each record has:

| Field | Type | Required | Notes |
|---|---|---|---|
| `flowId` | string | yes | Stable |
| `title` | string | yes | |
| `estimatedSec` | integer | yes | Must equal the sum of step holds |
| `source` | string | yes | Tradition or composition |
| `license` | string | yes | Code/data license of the flow record |
| `steps` | array | yes | Ordered pose IDs, holds, sides, cues |

## `media`

Keyed by `mediaId`. Each record has:

| Field | Type | Required |
|---|---|---|
| `mediaId` | string | yes |
| `poseId` | string | yes |
| `type` | enum | yes |
| `source` | enum | yes |
| `filePageUrl` | string | yes |
| `sourceUrl` | string | yes |
| `author` | string | yes |
| `license` | string | yes |
| `licenseUrl` | string | yes |
| `attributionText` | string | yes |
| `sha256` | string | yes |
| `width` | integer | yes |
| `height` | integer | yes |
| `mimeType` | string | yes |
| `altText` | string | yes |
| `modelReleaseStatus` | enum | yes |
| `reviewStatus` | enum | yes |
| `status` | enum | yes |

`status` is `no-media`, `queued`, or `approved`.

## `translations`

Keyed by BCP-47 locale. Each locale bundle contains pose-name and instruction
entries merged from `translations/<locale>.json` and
`translations/instructions/<locale>.json`. English is the default and fallback.
See [MULTILINGUAL.md](MULTILINGUAL.md).

## Validation invariants

- Unique pose IDs, flow IDs, and routine IDs.
- Every routine step has exactly one of `poseId` or `flowId`.
- Every pose, flow step, and `variantOf` reference resolves.
- Every evidence ID resolves in `evidence.references`.
- Every media file has a complete license block.
- Every flow’s step total equals its `estimatedSec`.
- Every routine’s `holdSec × rounds` total equals its declared minutes.
- A routine flow block’s `holdSec` is authoritative when expanding a run. If it
  differs from the flow’s `estimatedSec`, flow step holds are scaled
  proportionally so the expanded timeline still matches the routine total.
- No NC/ND/GFDL-only media.
- Every OYP-derived record has `license: CC-BY-SA-4.0`.
- Every adult/identifiable-person photo has a model-release status.
- Every localized entry uses a supported BCP-47 locale from
  `translations/locale-manifest.json`.
- Every localized entry has a non-empty preferred name, resolved `sourceRefs`,
  and a known `reviewStatus`.
- Safety text is `reviewed` before release; machine translation is not accepted
  for cautions.
