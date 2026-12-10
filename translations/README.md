# Translations

This directory holds the source catalogs for fydb++ localization. The locale
set matches `free-exercise-db++`:

`en`, `es`, `de`, `zh-Hans`, `zh-Hant`, `pt-BR`, `fr`, `ja`, `ko`, `hi`,
`ar`, `he`, `ru`, `nl`, `it`.

## Files

- `locale-manifest.json` — supported locales, fallback policy, and release
  policy.
- `<locale>.json` — pose names, aliases, and search forms (created as
  translations land).
- `instructions/<locale>.json` — pose descriptions, alignment cues,
  modifications, and cautions (created as translations land).

## Release policy

- English remains the canonical source and the final fallback.
- `poseId` and `routineId` are the stable identity. Localized names never
  replace them in plans, history, exports, or research joins.
- Pose names and aliases may ship as `provisional` or `machineTranslated` when
  the status is preserved.
- Safety, contraindication, and medical-adjacent text must be `reviewed` by a
  native speaker with domain knowledge. Do not machine-translate it into a
  release without review.
- Arabic and Hebrew require RTL layout and search tests.
- Chinese requires explicit `zh-Hans` / `zh-Hant` selection; a bare `zh` is not
  a supported catalog key.
- Fallback is deterministic: `locale -> base language -> en`. For example,
  `es-MX -> es -> en` and `zh-TW -> zh-Hant -> en`.

## Entry shape

```json
{
  "poseId": "warrior-ii",
  "locale": "de",
  "preferred": "Krieger II",
  "aliases": ["Virabhadrasana B"],
  "sourceRefs": ["de-001"],
  "reviewStatus": "reviewed"
}
```

Instruction entries add `description`, `alignmentCues`, `modifications`,
`avoidIf`, and `breathCue`, with the same source and review fields.

## Validation

Every localized entry must:

- use a supported BCP-47 locale;
- preserve the English `poseId`;
- have non-empty preferred text;
- have a `reviewStatus` of `reviewed`, `provisional`, `machineTranslated`, or
  `unresolved`;
- resolve every `sourceRef`;
- be Unicode-normalized and searchable by alias;
- keep safety text reviewed before release.

See [docs/MULTILINGUAL.md](../docs/MULTILINGUAL.md) for the full plan.
