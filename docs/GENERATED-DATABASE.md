# Generated database preview

Status: preview, 2026-12-10. This is not a v0.1 release.

## Artifact

- [`generated/free-yoga-db-plusplus.preview.json`](../generated/free-yoga-db-plusplus.preview.json)
- License: **CC BY-SA 4.0** because it contains Open Yoga Poses-derived content.

The preview merges:

- 291 Open Yoga Poses at commit `36b699f`
- 49 authored pose records and variations
- 3 composite flows
- 8 full-length routines
- 23 evidence references
- the 15-locale manifest

## Counts

```text
poses: 340 (291 OYP + 49 authored)
routines: 8
flows: 3
evidence references: 23
locales: 15
```

## Build

```sh
make build
```

or directly:

```sh
python3 tools/build_database.py
```

The builder reads:

- `data/upstream/open-yoga-poses/catalog.json`
- `data/poses/authored-poses.json`
- `data/flows/*.json`
- `data/routines/*.json`
- `resources/muscle-map.json`
- `resources/evidence.json`
- `translations/locale-manifest.json`

## Validate

```sh
make validate
```

or directly:

```sh
python3 tools/validate_database.py
python3 tools/validate_schema.py
```

`validate_database.py` checks counts, IDs, licenses, source references, pose
classification values, movement patterns, muscle ontology, safety flags, flow
references, routine references, routine durations, evidence IDs, and the locale
manifest. `validate_schema.py` checks the entire artifact against
`schemas/free-yoga-db-plusplus.schema.json` (requires `jsonschema`).

## What is provisional

- **OYP movement classification** is keyword-derived. Records with no match are
  `classification.status: "pending"`.
- **OYP muscle annotations** are low-confidence mappings of free-text labels.
  They are not EMG evidence. Unmapped labels are retained in
  `annotation.unmappedSourceLabels`.
- **Media** is empty; every record is `no-media`.
- **Translations** are not populated; the manifest and schema are ready.
- **Teacher review** of authored cues is still required.

## Why commit a preview

The preview makes the pipeline reproducible and reviewable before a release.
It is not the shipping database: it is explicitly marked
`metadata.releaseStatus: "preview"` and carries the provisional labels above.

## Release path

1. Review and refine OYP movement classification.
2. Review muscle mappings and evidence claims.
3. Populate media and translations.
4. Freeze a schema version.
5. Generate the release JSON, checksums, and packages.
6. Publish with attribution and license files.
