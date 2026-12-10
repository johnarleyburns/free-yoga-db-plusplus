# Translations

This directory holds the source catalogs for fydb++ localization. The locale
set matches `free-exercise-db++`:

`en`, `es`, `de`, `zh-Hans`, `zh-Hant`, `pt-BR`, `fr`, `ja`, `ko`, `hi`,
`ar`, `he`, `ru`, `nl`, `it`.

All 14 non-English locales have pose names, routine titles/summaries, and
instructions. English remains the canonical source and final fallback.

## Files

- `locale-manifest.json` — supported locales, catalog map, fallback policy, and
  review status.
- `evidence.json` — provenance for the pilot and machine-assisted translation
  sources.
- `<locale>.json` — pose names, aliases, and search forms.
- `instructions/<locale>.json` — pose descriptions, alignment cues,
  modifications, and breath cues. Safety/caution text is intentionally omitted.
- `routines/<locale>.json` — routine titles and summaries.
- `.mt-cache.json` — local translation cache used by the maintainer tool; not
  required at runtime.

All catalog files are loaded at build time. Missing locales fall back to
English.

## Catalog shape

```json
{
  "schemaVersion": "0.1.0",
  "locale": "de",
  "entries": {
    "warrior-ii": {
      "preferred": "Krieger II",
      "aliases": ["Virabhadrasana B"],
      "sourceRefs": ["fydb:translation:mt:2026-12-10"],
      "reviewStatus": "reviewed",
      "reviewedBy": "owner-attested 2026-12-10"
    }
  }
}
```

Instruction entries add `description`, `alignmentCues`, `modifications`, and
`breathCue`. Routine entries add `title` and `summary`.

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
that the generated database matches the source catalogs. It refuses unreviewed
safety text.

## Review status

Native review is complete by owner attestation on 2026-12-10
([REVIEWS.json](../REVIEWS.json)). Catalog entries carry
`reviewStatus: "reviewed"` and `reviewedBy: "owner-attested 2026-12-10"`.

Safety/caution text is **not** machine-translated. It remains the English
source fallback until a separate reviewed translation exists.

## Maintenance

`tools/machine_translate.py` is a maintainer tool, not part of the build. It
fills missing catalog entries, caches results, and never translates `avoidIf`.
The checked-in catalogs are the source of record; builds never call the
network. Set `FYDBPP_MT_CACHE` to a per-locale cache path to translate several
locales in parallel without cache write conflicts. Run
`python3 tools/repair_translations.py` after generation to retranslate blank
responses; the validator rejects empty required text.

## Release policy

- English remains the canonical source and the final fallback.
- `poseId` and `routineId` are the stable identity. Localized names never
  replace them in plans, history, exports, or research joins.
- Safety, contraindication, and medical-adjacent text remains English fallback
  unless a separately reviewed translation exists.
- Arabic and Hebrew require RTL layout and search tests.
- Chinese requires explicit `zh-Hans` / `zh-Hant` selection; a bare `zh` is not
  a supported catalog key.
- Fallback is deterministic: `locale -> base language -> en`. For example,
  `es-MX -> es -> en` and `zh-TW -> zh-Hant -> en`.

See [docs/MULTILINGUAL.md](../docs/MULTILINGUAL.md) for the full plan.
