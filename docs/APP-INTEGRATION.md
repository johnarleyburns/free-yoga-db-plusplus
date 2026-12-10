# App integration

## Cladiron

Cladiron bundles a pinned fydb++ release and treats it as the canonical pose
and routine catalog. The fydb++ loader/package is MIT; the bundled database and
media are CC BY-SA 4.0 or their per-file CC licenses.

### Bundled files

- `free-yoga-db-plusplus.json`
- `media/thumbs/` for the poses used by the eight routines
- `LICENSES/`
- `ATTRIBUTION.json`

### App-owned runtime

Cladiron still owns:

- `MindfulnessSession` persistence;
- `YogaRoutinePlan` expansion;
- `YogaRoutineRunner`;
- weekly Mindfulness ring;
- HealthKit write/read;
- Watch sync and Watch UI.

Cladiron does **not** re-author the pose catalog or routine steps in code. It
loads them from fydb++.

### Mapping

| Cladiron type | fydb++ source |
|---|---|
| `Asana` | `poses[poseId]` |
| `AsanaCatalog` | `poses` |
| `YogaRoutine` | `routines[routineId]` |
| `YogaStep` | `routines[routineId].steps[]` |
| flow step | `steps[].flowId` + `data/flows/` record |
| step rounds | `steps[].rounds`; total time is `holdSec × rounds` |
| pose variation | `poses[poseId].variantOf` + `variantNote` |
| localized pose name | `poses[poseId].localizedNames[locale]` |
| localized instructions | `poses[poseId].localizedInstructions[locale]` |
| localized routine | `routines[routineId].localizedRoutines[locale]` |
| locale fallback | `locale -> base language -> en` |
| `RoutineProvenance` | `routines[routineId].provenance` |
| `scienceCitationIDs` | `routines[routineId].evidence.scienceCitationIDs` |
| `safetyCitationIDs` | `routines[routineId].evidence.safetyCitationIDs` |
| `evidenceNote` | `routines[routineId].evidence.note` |
| pose media | `poses[poseId].media` + `media` records |
| attribution | `media[mediaId].attributionText` + `metadata.licenses` |

### Build-time validation

The app build must fail if:

- the fydb++ schema is invalid;
- a routine step references a missing pose;
- a science/safety ID is missing;
- a pose in the eight routines has no approved media and no explicit
  `noMedia` state;
- a media record lacks source, author, license, license URL, or attribution;
- the pinned fydb++ version does not match the checksum in the app repo.

### Offline behavior

Everything is bundled. No network call is required to list poses, run a
routine, or show the Source/The Science/Attribution sheets.

### Watch

The Watch needs only:

- routine title, minutes, level;
- ordered pose names and cues;
- hold seconds and side;
- evidence labels and IDs (for display);
- no images required in v1.

### Attribution UI

Add a “Yoga data sources” screen:

- Free Yoga DB++ (MIT code; CC BY-SA 4.0 database)
- Open Yoga Poses (CC BY-SA 4.0)
- Wikimedia Commons contributors (per-image licenses)
- Yoga For All (CC BY 4.0), where used
- evidence citations (per routine)

### Version pinning

Cladiron pins:

```json
{
  "fydbVersion": "0.1.0",
  "fydbSha256": "<sha256>",
  "openYogaPosesCommit": "<commit>"
}
```

Updating fydb++ is a deliberate PR with schema validation, media audit, and a
visual diff of the eight routines.
