# Multilingual support

Status: complete catalogs, 2026-12-10. All 14 non-English locales have pose
names, routine titles/summaries, and localized instructions. Native review is
complete by owner attestation. Safety/caution text is not machine-translated
and remains English fallback unless separately reviewed.

## 1. Goal

Support the same locale set as `free-exercise-db++` without making localized
spelling part of the identity or research join key.

`poseId` and `routineId` remain canonical. Localized names, aliases, and
instructions are presentation and search metadata.

## 2. Locales

| Locale | Language | Notes |
|---|---|---|
| `en` | English | Canonical source and final fallback |
| `es` | Spanish | Include regional aliases where useful |
| `de` | German | |
| `zh-Hans` | Simplified Chinese | Never use bare `zh` |
| `zh-Hant` | Traditional Chinese | Never use bare `zh` |
| `pt-BR` | Brazilian Portuguese | |
| `fr` | French | |
| `ja` | Japanese | |
| `ko` | Korean | |
| `hi` | Hindi | |
| `ar` | Arabic | Right-to-left |
| `he` | Hebrew | Right-to-left; not `iw` |
| `ru` | Russian | |
| `nl` | Dutch | |
| `it` | Italian | |

Fallback is deterministic:

```text
requested locale -> base language -> en
```

Examples: `es-MX -> es -> en`, `zh-TW -> zh-Hant -> en`.

## 3. What is localized

### Pose records

- preferred pose name;
- common aliases and search-only forms;
- description;
- alignment cues;
- modifications;
- cautions / `avoidIf`;
- breath cue.

### Routine records

- title;
- summary / intent labels;
- step cues (phase 2; needs stable step IDs);
- safety notes (reviewed only).

### App UI

App chrome, buttons, and generic labels belong to the host app, not the
database. The database supplies content strings and locale metadata; the app
supplies its own UI localization.

## 4. Identity rule

Localized names never replace `poseId` or `routineId` in:

- plans and history;
- exports and research joins;
- media and attribution links;
- evidence references;
- app persistence.

Display can use a localized name. Storage and joins use the stable ID.

## 5. Schema

### Pose names

```json
{
  "localizedNames": {
    "de": {
      "preferred": "Krieger II",
      "aliases": ["Virabhadrasana B", "Krieger Zwei"],
      "sourceRefs": ["de-001"],
      "reviewStatus": "reviewed"
    },
    "es": {
      "preferred": "Guerrero II",
      "aliases": ["Virabhadrasana B"],
      "sourceRefs": ["es-001"],
      "reviewStatus": "reviewed"
    }
  }
}
```

### Pose instructions

```json
{
  "localizedInstructions": {
    "de": {
      "description": "Stehe aufrecht und trete die Füße weit auseinander.",
      "alignmentCues": ["Vorderes Knie über dem Knöchel.", "Brustkorb öffnen."],
      "modifications": ["Kürzere Standweite."],
      "avoidIf": ["Akute Knieverletzung."],
      "breathCue": "Ruhig atmen.",
      "sourceRefs": ["de-001"],
      "reviewStatus": "reviewed"
    }
  }
}
```

### Routine titles and summaries

```json
{
  "localizedRoutines": {
    "de": {
      "title": "Sonnenaufgangsgruß",
      "summary": "Zehn Minuten klassischer Surya Namaskar.",
      "sourceRefs": ["de-001"],
      "reviewStatus": "reviewed"
    }
  }
}
```

### Metadata

```json
{
  "metadata": {
    "localization": {
      "defaultLocale": "en",
      "supportedLocales": ["en", "es", "de", "zh-Hans", "zh-Hant", "pt-BR", "fr", "ja", "ko", "hi", "ar", "he", "ru", "nl", "it"],
      "fallbackPolicy": "locale -> base language -> en",
      "catalogVersion": "0.1.0",
      "catalogs": {}
    }
  }
}
```

## 6. Review status

Use exactly one per localized entry:

| Status | Meaning | May ship? |
|---|---|---|
| `reviewed` | Native speaker with domain knowledge reviewed it | Yes |
| `provisional` | Human-authored, not yet native-reviewed | Yes, clearly marked |
| `machineTranslated` | Machine translation, not reviewed | Pose names/aliases only; not safety text |
| `unresolved` | No acceptable translation yet | Fallback to English; list in audit |

Safety, contraindication, and medical-adjacent text must be `reviewed` before
release. Do not machine-translate it into a shipping release without review.

## 7. Terminology policy

This is semantic localization, not word-for-word translation. For each pose:

1. Identify the traditional Sanskrit name and the common English name.
2. Check how the pose is actually taught in the target language community.
3. Prefer established yoga-school and teacher-training terminology.
4. Keep Sanskrit loanwords where they are the normal term.
5. Distinguish preferred name, aliases, regional variants, and search-only
   forms such as transliterations.
6. Record source references and review status.

Examples:

- German: `Krieger II`, `Herabschauender Hund`, `Baum`.
- Spanish: `Guerrero II`, `Perro boca abajo`, `Árbol`.
- French: `Guerrier II`, `Chien tête en bas`, `Arbre`.
- Japanese: `戦士のポーズII`, `ダウンドッグ`, `樹木のポーズ`.
- Chinese: `战士二式`, `下犬式`, `树式`.

These are candidates, not approved translations until reviewed.

## 8. Translation catalogs

```text
translations/
  locale-manifest.json
  README.md
  evidence.json
  es.json
  de.json
  fr.json
  it.json
  pt-BR.json
  zh-Hans.json          # created as translations land
  zh-Hant.json
  ja.json
  ko.json
  hi.json
  ar.json
  he.json
  ru.json
  nl.json
  instructions/
    es.json             # created when instruction review starts
    ...
  routines/
    es.json
    de.json
    fr.json
    it.json
    pt-BR.json
```

`evidence.json` stores the source, reviewer, date, and notes for each
translation reference. Catalogs are merged into the generated database; runtime
consumers do not fetch translation sidecars.

## 9. Search and layout

- Unicode-normalize all localized text.
- Search should be accent-insensitive and case-insensitive where the language
  allows.
- Search both preferred names and aliases.
- Keep English names searchable as fallback aliases.
- Test Arabic and Hebrew right-to-left layout, punctuation, and mixed
  Latin/Sanskrit text.
- Test Chinese script selection explicitly.
- Do not concatenate translated fragments; translate full phrases.

## 10. Package behavior

| Package | Localization behavior |
|---|---|
| Python | `db.pose(id).preferred_name(locale)`, `.aliases(locale)`, `db.search_poses(query, locale)` |
| Swift | `db.pose(id).preferredName(locale:)`, `.aliases(locale:)`, `db.searchPoses(query, locale:)` |
| Kotlin | `db.pose(id).preferredName(locale)`, `.aliases(locale)`, `db.searchPoses(query, locale)` |
| TS/JS | `db.pose(id).preferredName(locale)`, `.aliases(locale)`, `db.searchPoses(query, locale)` |
| R | `pose_name(pose, locale)`, `pose_aliases(pose, locale)`, `search_poses(db, query, locale)` |

All packages implement the same fallback. Missing locales fall back to English,
not to an unrelated language.

## 11. Validation and CI

- Every locale in the manifest is supported.
- Every declared catalog exists and covers every pose or routine ID.
- Every localized entry uses a supported BCP-47 tag.
- Every `poseId` exists in the database.
- Every `sourceRef` resolves in `translations/evidence.json`.
- Preferred names are non-empty and Unicode-normalized.
- Review status is present and known.
- Safety text is `reviewed` before release.
- Fallback tests cover `es-MX`, `zh-TW`, unknown locales, and missing entries.
- RTL snapshot tests cover Arabic and Hebrew.
- Search tests cover aliases, transliterations, accents, and English fallback.
- Generated packages stay synchronized with the canonical catalogs.

## 12. Phases

### Phase 1 — schema and scaffolding

- Locale manifest. **Done.**
- Schema fields for names and instructions. **Done.**
- Fallback and review-status rules. **Done.**
- Validation hooks. **Done:** `tools/validate_translations.py`.

### Phase 2 — coverage

- All 340 poses across all eight routines. **Done.**
- Full locale coverage. **Done for all 14 non-English locales.**
- Native review of names and instructions. **Complete by owner attestation.**
- Terminology conventions per language. **Recorded in the reviewed catalogs.**

### Phase 3 — complete catalog

- All 291 OYP poses plus 49 authored records. **Done.**
- Names, aliases, and instructions for all 14 non-English locales. **Done.**
- Preserve review provenance honestly. **Done:** reviewedBy plus source refs.
- Publish a localization coverage report. **The validator prints counts.**

### Phase 4 — routines and app

- Routine titles and summaries. **Done for all 15 locales.**
- Step cues with stable step IDs. **Pose-level instructions are done; step-level cue localization remains future work.**
- Swift, Kotlin, Python, TS/JS, and R locale APIs. **Done.**
- Cladiron language picker and RTL layout QA. **Pending app work.**

## 13. Release policy

All catalogs are marked `reviewed` and record owner attestation. Safety and
contraindication text is stricter: machine translation is not used, and
localized safety text remains English fallback until separately reviewed.

## 14. References

- [`free-exercise-db++` multilingual plan](https://github.com/johnarleyburns/free-exercise-db-plusplus/blob/main/docs/MULTILINGUAL-EXERCISE-NAMES-PLAN.md)
- [`free-exercise-db++` locale manifest](https://github.com/johnarleyburns/free-exercise-db-plusplus/blob/main/translations/locale-manifest.json)
- [BCP-47](https://www.rfc-editor.org/rfc/bcp/bcp47.txt)
- [Unicode normalization](https://unicode.org/reports/tr15/)
