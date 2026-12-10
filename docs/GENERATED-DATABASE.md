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
- 90 provisional translation entries (50 pose names, 40 routine titles and
  summaries)

## Counts

```text
poses: 340 (291 OYP + 49 authored)
routines: 8
flows: 3
evidence references: 23
locales: 15
translation entries: 90 (5 locales, names/titles only)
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
- `translations/*.json`
- `translations/instructions/*.json`
- `translations/routines/*.json`
- `media/manifest.json`

## Validate

```sh
make validate
```

or directly:

```sh
python3 tools/validate_database.py
python3 tools/validate_translations.py
python3 tools/audit_media.py
python3 tools/validate_schema.py
```

`validate_database.py` checks counts, IDs, licenses, source references, pose
classification values, movement patterns, muscle ontology, safety flags, flow
references, routine references, routine durations, evidence IDs, and the locale
manifest. `validate_translations.py` checks source catalogs against the merged
records, review status, source refs, and NFC normalization. `audit_media.py`
checks approved media licenses, attribution, hashes, model releases, pose
references, and routine coverage. `validate_schema.py` checks the entire
artifact against
`schemas/free-yoga-db-plusplus.schema.json` (requires `jsonschema`).

## What is provisional

- **OYP movement classification** is keyword-derived. Records with no match are
  `classification.status: "pending"`. The current preview has 78 pending
  records; classification coverage and review are release work.
- **OYP muscle annotations** are low-confidence mappings of free-text labels.
  They are not EMG evidence. Unmapped labels are retained in
  `annotation.unmappedSourceLabels`.
- **Media** is empty; every record is `no-media`.
- **Translations** are a five-locale pilot: 10 pose names and all 8 routine
  titles/summaries. All entries are `provisional`. Instructions and safety text
  are not translated.
- **Teacher review** of authored cues is still required.

## Release candidate

```sh
make release-candidate
```

This runs `build` and `validate`, then writes a checksummed directory under
`dist/free-yoga-db-plusplus-<schemaVersion>-<releaseStatus>/` containing:

- `free-yoga-db-plusplus.json`
- `free-yoga-db-plusplus.schema.json`
- `VERSION.json` (schema version, status, git commit, counts, locales)
- `ATTRIBUTION.json` (source, evidence, and media attribution)
- `LICENSES/` (MIT, CC BY 4.0, CC BY-SA 4.0, CC0)
- `README.md` and `SHA256SUMS`

The builder refuses a dirty working tree, requires `--allow-preview` for a
preview database, and runs all four validators first. `dist/` is gitignored;
publish the directory as a release asset when the legal and content gates
close.

## Why commit a preview

The preview makes the pipeline reproducible and reviewable before a release.
It is not the shipping database: it is explicitly marked
`metadata.releaseStatus: "preview"` and carries the provisional labels above.

## Release path

1. Review and refine OYP movement classification.
2. Review muscle mappings and evidence claims.
3. Expand the translation pilot to all poses and locales; populate media.
4. Freeze a schema version.
5. Generate the release JSON, checksums, and packages.
6. Publish with attribution and license files.
