# Licensing

Free Yoga DB++ is **not** a single-license repository. Code is MIT; content
keeps the license of its source.

## 1. License map

| Path / layer | License | Notes |
|---|---|---|
| `tools/`, `packages/`, `schemas/` | **MIT** | Code and schema tooling |
| Original fydb++ pose records, cues, routines, annotations, evidence notes, movement taxonomy | **CC BY 4.0** | Authored by fydb++ contributors |
| Original fydb++ translations and localized text | **CC BY 4.0** | Translations of original fydb++ content |
| Translations/adaptations of OYP-derived text | **CC BY-SA 4.0** | Share-alike; attribution required |
| Content copied/adapted from Open Yoga Poses | **CC BY-SA 4.0** | Share-alike; attribution required |
| Wikimedia Commons media | per-file CC/PD | Recorded in `media-manifest.json` |
| Yoga For All media | **CC BY 4.0** | Only its 10 asanas |
| Generated database containing OYP-derived content | **CC BY-SA 4.0** | The database as a whole |

## 2. Why the database cannot be MIT-only

Open Yoga Poses publishes its pose catalog and teaching fields under
CC BY-SA 4.0. If fydb++ copies or adapts those fields, the adapted content must
remain CC BY-SA 4.0.

That means:

- the code can be MIT;
- original annotations can be CC BY 4.0;
- the generated database is CC BY-SA 4.0 because it contains OYP-derived
  content;
- downstream users must attribute OYP and fydb++, link the license, and share
  changes to the CC BY-SA content.

If a permissive database is a hard requirement, do **not** copy OYP catalog
fields. Run a clean-room rewrite (Track B): use OYP only as a reference and
author new names, descriptions, cues, and classifications.

### 2.1 Can the library be MIT while the database is CC BY-SA?

**Yes.** That is the default model:

- `packages/`, `tools/`, `schemas/`, and other code are MIT;
- `data/`, `generated/free-yoga-db-plusplus.json`, and `media/` are content,
  under CC BY-SA 4.0 or the per-file media license;
- MIT code may read, validate, and serve CC BY-SA data;
- the data does **not** become MIT because the loader is MIT;
- the code does **not** become CC BY-SA because it reads the data.

The boundary matters:

1. **Code-only package:** `FreeYogaDBPlusPlus` (MIT) contains loaders, schema
   types, and validation. It ships no database records. This is clean MIT.
2. **Data package:** `FreeYogaDBPlusPlusData` (CC BY-SA 4.0) contains the
   generated database and media manifest. This is clearly content-licensed.
3. **Combined package:** if one package embeds both, its metadata must say
   “MIT code; CC BY-SA 4.0 data,” and downstream users must comply with both.
   Do not label the combined package “MIT” without qualification.
4. **Fixtures/tests:** any test fixture copied/adapted from OYP is CC BY-SA 4.0
   and must be tagged as such.
5. **Generated code from data:** do not generate Swift/Python source that
   embeds OYP-derived text into an MIT-only source file. Load it from the data
   package at runtime instead.

This split is why the repo can have an MIT library and a CC BY-SA database at
the same time.

## 3. Required attribution

### Open Yoga Poses

> Pose catalog and teaching metadata adapted from Open Yoga Poses
> (https://github.com/syntithenai/open-yoga-poses), CC BY-SA 4.0. Changes:
> normalized anatomy, movement classification, evidence annotations, 2D media,
> and routine metadata added by Free Yoga DB++ contributors.

### Wikimedia Commons

Per file:

> “<File name>” by <author>, <license>, via Wikimedia Commons. Source:
> <file page URL>. Changes: cropped/resized.

### Yoga For All

> Image from “Yoga for all: A Comprehensive Collection of Yoga Images and
> Videos dataset” (Suryawanshi et al., 2023), CC BY 4.0. Source:
> https://data.mendeley.com/datasets/jc4mmnvcdk/1.

## 4. Allowed and rejected licenses

Allowed media:

- Public domain
- CC0 1.0
- CC BY 2.0, 2.5, 3.0, 4.0
- CC BY-SA 2.0, 2.5, 3.0, 4.0

Rejected:

- CC BY-NC
- CC BY-ND
- GFDL-only
- fair use
- no license / unclear license
- copyrighted book scans
- watermarked or logo-bearing images

## 5. Per-file metadata

Every content record and media file must carry:

- `license`
- `licenseUrl` where applicable
- `sourceRefs`
- `attributionText`
- `changes` (for adapted content)
- `sha256` (media)

Use `REUSE.toml` and `LICENSES/` for repository-level defaults. The JSON
database repeats the license metadata so consumers do not have to parse the
repository.

## 6. Legal review

Status: **complete 2026-12-10 by owner attestation**; see
[REVIEWS.json](../REVIEWS.json). The checklist below is retained for future
changes:

- confirm CC BY-SA 4.0 compatibility with the app’s GPLv3-or-later terms and
  App Store exception;
- confirm whether the generated database is a derivative/adaptation;
- confirm model-release/publicity rights for Wikimedia and Yoga For All photos;
- confirm trademark treatment for Hot 26 and any style names.

This document is not legal advice.
