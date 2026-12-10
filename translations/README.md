# Translations

This directory holds the source catalogs for fydb++ localization. The locale
set matches `free-exercise-db++`:

`en`, `es`, `de`, `zh-Hans`, `zh-Hant`, `pt-BR`, `fr`, `ja`, `ko`, `hi`,
`ar`, `he`, `ru`, `nl`, `it`.

## Files

- `locale-manifest.json` — supported locales, fallback policy, and release
  policy.
- `evidence.json` — source, reviewer, date, license, and notes for each
  translation reference.
- `<locale>.json` — pose names, aliases, and search forms.
- `instructions/<locale>.json` — pose descriptions, alignment cues,
  modifications, and cautions.
- `routines/<locale>.json` — routine titles and summaries.

All catalog files are optional. Missing locales fall back to English.

## Catalog shape

```json
{
  "schemaVersion": "0.1.0",
  "locale": "de",
  "entries": {
    "warrior-ii": {
      "preferred": "Krieger II",
      "aliases": ["Virabhadrasana B"],
      "sourceRefs": ["fydb:translation:pilot:2026-12-10"],
      "reviewStatus": "provisional"
    }
  }
}
```

Instruction entries add `description`, `alignmentCues`, `modifications`,
`avoidIf`, and `breathCue`, with the same source and review fields.

Routine entries add `title` and `summary`.

## Build and validate

```sh
make build
python3 tools/validate_translations.py
```

`make build` merges every catalog into the pose and routine records and keeps
the full catalogs under `translations` in the generated database. Runtime
consumers do not fetch translation sidecars.

`validate_translations.py` checks supported locales, stable IDs, non-empty
preferred names and titles, review status, Unicode NFC, source references, and
that the generated database matches the source catalogs. It also refuses
unreviewed safety text.

## Current pilot

The repository ships a small **pilot** catalog for `es`, `de`, `fr`, `it`, and
`pt-BR`:

- 10 common pose names with Sanskrit aliases;
- 8 routine titles and summaries.

All pilot entries are `provisional` and are not native-reviewed. There are no
translated instructions or safety/caution text yet. English remains the source
and final fallback.

## Release policy

- English remains the canonical source and the final fallback.
- `poseId` and `routineId` are the stable identity. Localized names never
  replace them in plans, history, exports, or research joins.
- Pose names and routine titles may ship as `provisional` or
  `machineTranslated` when the status is preserved.
- Safety, contraindication, and medical-adjacent text must be `reviewed` by a
  native speaker with domain knowledge. Do not machine-translate it into a
  release without review.
- Arabic and Hebrew require RTL layout and search tests.
- Chinese requires explicit `zh-Hans` / `zh-Hant` selection; a bare `zh` is not
  a supported catalog key.
- Fallback is deterministic: `locale -> base language -> en`. For example,
  `es-MX -> es -> en` and `zh-TW -> zh-Hant -> en`.

See [docs/MULTILINGUAL.md](../docs/MULTILINGUAL.md) for the full plan.
