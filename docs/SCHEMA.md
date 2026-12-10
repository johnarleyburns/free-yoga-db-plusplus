# Planned schema

This is the v0.1 shape. The JSON Schema will be stricter than these examples.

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
  "routines": {},
  "media": {}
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

## `poses`

Keyed by `poseId`. Each record has:

| Field | Type | Required | Notes |
|---|---|---|---|
| `poseId` | string | yes | Stable, lowercase, hyphenated |
| `source` | object | yes | Names, Sanskrit, description, cues, props, source refs |
| `classification` | object | yes | Body position, patterns, plane, symmetry, intensity |
| `annotation` | object | yes | Muscles, confidence, evidence refs, safety flags |
| `media` | object | yes | `primaryMediaId`, `mediaIds`, `status` |
| `localizedNames` | object | no | BCP-47 keys |
| `localizedInstructions` | object | no | BCP-47 keys |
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
| `steps[].side` | enum | no | none/right/left |
| `steps[].section` | string | no | Section heading |
| `steps[].cue` | string | no | Original fydb++ cue |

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

## Validation invariants

- Unique pose IDs, flow IDs, and routine IDs.
- Every routine step has exactly one of `poseId` or `flowId`.
- Every pose, flow step, and `variantOf` reference resolves.
- Every evidence ID resolves in `evidence.references`.
- Every media file has a complete license block.
- Every flow’s step total equals its `estimatedSec`.
- Every routine’s `holdSec × rounds` total equals its declared minutes.
- No NC/ND/GFDL-only media.
- Every OYP-derived record has `license: CC-BY-SA-4.0`.
- Every adult/identifiable-person photo has a model-release status.
