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
| `media` | object | yes | `primaryMediaId`, `mediaIds` |
| `localizedNames` | object | no | BCP-47 keys |
| `localizedInstructions` | object | no | BCP-47 keys |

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
| `steps[].poseId` | string | yes | Must resolve in `poses` |
| `steps[].holdSec` | integer | yes | 1–600 |
| `steps[].side` | enum | no | none/right/left |
| `steps[].section` | string | no | Section heading |
| `steps[].cue` | string | no | Original fydb++ cue |

## `media`

Keyed by `mediaId`. Each record has:

| Field | Type | Required |
|---|---|---|
| `mediaId` | string | yes |
| `poseId` | string | yes |
| `type` | enum | yes | photo/illustration/render |
| `source` | enum | yes | wikimedia-commons/yoga-for-all/original/open-yoga-poses |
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
| `modelReleaseStatus` | enum | yes | not-applicable/unknown/reviewed |
| `reviewStatus` | enum | yes | candidate/approved/rejected |

## Validation invariants

- Unique pose IDs and routine IDs.
- Every routine step resolves to a pose.
- Every evidence ID resolves in `evidence.references`.
- Every media file has a complete license block.
- No NC/ND/GFDL-only media.
- Every OYP-derived record has `license: CC-BY-SA-4.0`.
- Every adult/identifiable-person photo has a model-release status.
