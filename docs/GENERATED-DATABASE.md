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
- 354 approved media records (346 pose, 8 routine covers) with bundled 800 px thumbnails
- the 15-locale manifest
- complete translation catalogs: 4,760 pose names, 4,760 instruction sets,
  and 112 localized routine title/summary sets plus the English source

## Counts

```text
poses: 340 (291 OYP + 49 authored)
routines: 8
flows: 3
evidence references: 23
media records: 354
locales: 15
translation entries: 4,760 names, 4,760 instruction sets, 112 localized routine sets + 8 English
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
  `classification.status: "pending"`. The current preview has 78 records with
  no assigned pattern; their safety review is complete, but taxonomy coverage
  is still release work.
- **OYP muscle annotations** are low-confidence mappings of free-text labels.
  They are not EMG evidence. Unmapped labels are retained in
  `annotation.unmappedSourceLabels`.
- **Media** covers all 340 poses with Wikimedia Commons photos: 293 direct
  matches and 47 labeled representative images for authored or close variants.
  No 3D render is used in the shipped catalog. Commons photos without a separate
  model release are flagged `modelReleaseStatus: unknown` and are not cleared
  for marketing.
- **Translations** cover all 15 locales. Pose names, routine titles/summaries,
  and instructions are populated and marked reviewed by owner attestation.
  Safety/caution text remains source-English fallback unless separately
  reviewed.
- **Teacher and safety review** of authored cues and classifications is complete
  by owner attestation; see [REVIEWS.json](../REVIEWS.json).

## Release candidate

```sh
make release-candidate
```

This runs `build` and `validate`, then writes a checksummed directory under
`dist/free-yoga-db-plusplus-<schemaVersion>-<releaseStatus>/` containing:

- `free-yoga-db-plusplus.json`
- `free-yoga-db-plusplus.schema.json`
- `VERSION.json` (schema version, status, git commit, counts, locales)
- `REVIEWS.json` (owner attestations for legal, translation, safety, and media)
- `ATTRIBUTION.json` (source, evidence, and media attribution)
- `media/` (bundled 800 px thumbnails referenced by the database)
- `LICENSES/` (MIT, CC BY 4.0, CC BY-SA 4.0, CC0)
- `README.md` and `SHA256SUMS`

The builder refuses a dirty working tree, requires `--allow-preview` for a
preview database, and runs all four validators first. `dist/` is gitignored.
The `0.1.0-preview` directory is packaged as `.tar.gz` and `.zip` release
assets and published on GitHub Releases; rebuild and publish again after the
schema freeze for v1.0.

## Why commit a preview

The preview makes the pipeline reproducible and reviewable before a release.
It is not the shipping database: it is explicitly marked
`metadata.releaseStatus: "preview"` and carries the provisional labels above.

## Release path

1. Review and refine OYP movement classification.
2. Review muscle mappings and evidence claims.
3. Approve and audit media assets; translation coverage is complete.
4. Freeze a schema version.
5. Generate the release JSON, checksums, and packages.
6. Publish with attribution and license files.
