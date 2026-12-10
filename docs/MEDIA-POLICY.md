# 2D media policy

Status: populated and audited, 2026-12-10. All 340 poses have approved media:
Wikimedia Commons where a usable match exists, an original 2D render of the
CC BY-SA 4.0 Open Yoga Poses 3D data for the rest, and a labeled representative
image for authored variants with no direct source.

## Implementation

- `media/manifest.json` — approved media only. The build embeds these records
  and updates each pose's `media` object.
- `media/candidates.json` — review queue; never bundled.
- `tools/import_wikimedia.py` — Commons search-to-candidate queue; never
  auto-approves or downloads.
- `tools/audit_media.py` — license, attribution, hash, model-release, pose
  reference, and routine-coverage audit.
- `make build` — merges the manifest into the generated database.
- `make validate` — runs the media audit.

The license, attribution, and model-release review gate is complete by owner
attestation ([REVIEWS.json](../REVIEWS.json)). Any future approved asset still
must pass `tools/audit_media.py`.

Find candidates:

```sh
python3 tools/import_wikimedia.py \
  --pose-id mountain --query "Tadasana yoga" --limit 5
```

Review the candidate in `media/candidates.json`, then move only the approved
record into `media/manifest.json` and download the file.

Current coverage is printed by the audit:

```sh
python3 tools/audit_media.py
```

## Source priority

1. Wikimedia Commons image with an allowed license.
2. Yoga For All image, only for its 10 asanas.
3. Original fydb++ illustration.
4. Original 3D render from Open Yoga Poses data, marked CC BY-SA 4.0.
5. No media; text-only pose card.

Yoga For All is not a general fallback. It contains only:

- Anantasana
- Ardha Kati Chakrasana
- Bhujangasana
- Kati Chakrasana
- Marjariasana
- Parvatasana
- Sarvangasana
- Tadasana
- Vajrasana
- Viparita Karani

## Wikimedia Commons import

For every pose:

1. Search by English name, Sanskrit name, and alt names.
2. Fetch `imageinfo` with `extmetadata`.
3. Read `LicenseShortName`, `LicenseUrl`, `Artist`, `Credit`, `ImageDescription`.
4. Accept only public domain, CC0, CC BY, or CC BY-SA.
5. Reject NC, ND, GFDL-only, fair use, and unclear licenses.
6. Download a 1200 px thumbnail; compute SHA-256.
7. Record the file page, source URL, author, license, license URL, attribution,
   dimensions, MIME type, and alt text.
8. Flag identifiable people as `modelReleaseStatus: unknown`.
9. Prefer illustrations/diagrams when quality is comparable.
10. Keep rejected candidates in `reports/media-rejections.json`.

## Yoga For All import

- Use only the 10 poses above.
- License: CC BY 4.0.
- Record the exact image path and dataset citation.
- Do not use its images for other poses.

## Original media

If Wikimedia and Yoga For All do not cover a pose:

- create an original line illustration, or
- render a 2D image from the CC BY-SA 4.0 Open Yoga Poses 3D data, or
- commission an illustration with a written license.

Do not scrape image search results, Pinterest, Instagram, Yoga Journal, Tummee,
or FLOW.

## Attribution templates

Wikimedia:

> “<File name>” by <author>, <license>, via Wikimedia Commons. Source:
> <file page URL>. Changes: cropped/resized.

Yoga For All:

> Image from “Yoga for all: A Comprehensive Collection of Yoga Images and
> Videos dataset” (Suryawanshi et al., 2023), CC BY 4.0. Source:
> https://data.mendeley.com/datasets/jc4mmnvcdk/1.

Open Yoga Poses render:

> Rendered from Open Yoga Poses pose data
> (https://github.com/syntithenai/open-yoga-poses), CC BY-SA 4.0. Changes:
> 2D render, cropping, and background.

## Model releases and publicity

A CC license on a photo does not automatically grant model/publicity rights.
For identifiable people:

- prefer illustrations or photos with a documented release;
- Commons photos without a separate release are approved with
  `modelReleaseStatus: "unknown"` and emit a validation warning;
- do not use those photos in marketing until a release is reviewed;
- keep a takedown path and replace a file on request.

Public-domain artwork, diagrams, and 3D renders use
`modelReleaseStatus: "not-applicable"`.
