# Media

This directory holds the 2D media manifest and review queue.

- `manifest.json` — approved, release-ready media records keyed by `mediaId`.
  The build embeds these records and marks each pose's media status.
- `candidates.json` — review queue. Candidates are **not** bundled and must not
  be treated as approved.

Approved 800 px thumbnails live under `media/thumbs/` and are committed so a
clean CI run can audit them. Full-resolution files stay under `media/full/` and
are gitignored. Poses without a suitable Commons image use an original 2D render
of the Open Yoga Poses 3D data; authored variants with no direct source use a
labeled representative image. See
[docs/MEDIA-POLICY.md](../docs/MEDIA-POLICY.md).

## Add media

1. Find a Wikimedia Commons file (first priority), a Yoga For All image for one
   of its 10 asanas, an original illustration, or an Open Yoga Poses render.
2. Record the file page, source URL, author, license, license URL, attribution,
   dimensions, MIME type, and alt text.
3. Download the approved image, resize to an 800 px thumbnail, compute
   SHA-256, and commit it under `media/thumbs/`. Full-resolution files stay
   under the gitignored `media/full/`.
4. Set `reviewStatus: "approved"` and `status: "approved"` in
   `manifest.json`. Photos of identifiable people need
   `modelReleaseStatus: "reviewed"` or a documented `not-applicable`; a
   license-cleared Commons photo without a separate release uses `unknown` and
   is excluded from marketing use.
5. Run:

```sh
make build
python3 tools/audit_media.py
```

The audit rejects NC/ND/GFDL-only licenses, missing attribution, missing
hashes, and broken pose references. Approved Commons photos with an unknown
model release produce a warning rather than a hard failure. It also prints
routine media coverage.

## Candidate queue

`candidates.json` is for candidates that still need review. It uses the same
license fields but does not require a downloaded file or hash. Nothing in the
candidate queue reaches the generated database.

## Relevant docs

- [Media policy](../docs/MEDIA-POLICY.md)
- [Licensing](../docs/LICENSING.md)
- [Generated database](../docs/GENERATED-DATABASE.md)
