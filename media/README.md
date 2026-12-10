# Media

This directory holds the 2D media manifest and review queue.

- `manifest.json` — approved, release-ready media records keyed by `mediaId`.
  The build embeds these records and marks each pose's media status.
- `candidates.json` — review queue. Candidates are **not** bundled and must not
  be treated as approved.

Media starts empty by design. Every pose is `no-media` until a source is
reviewed. See [docs/MEDIA-POLICY.md](../docs/MEDIA-POLICY.md).

## Add media

1. Find a Wikimedia Commons file (first priority), a Yoga For All image for one
   of its 10 asanas, an original illustration, or an Open Yoga Poses render.
2. Record the file page, source URL, author, license, license URL, attribution,
   dimensions, MIME type, and alt text.
3. Download the approved image, compute SHA-256, and store the file under
   `media/full/`; thumbnails go under `media/thumbs/`. Both are gitignored.
4. Set `reviewStatus: "approved"` and `status: "approved"` in
   `manifest.json`. Photos of identifiable people need
   `modelReleaseStatus: "reviewed"` or a documented `not-applicable`.
5. Run:

```sh
make build
python3 tools/audit_media.py
```

The audit rejects NC/ND/GFDL-only licenses, missing attribution, missing
hashes, unknown model releases on approved photos, and broken pose references.
It also prints routine media coverage.

## Candidate queue

`candidates.json` is for candidates that still need review. It uses the same
license fields but does not require a downloaded file or hash. Nothing in the
candidate queue reaches the generated database.

## Relevant docs

- [Media policy](../docs/MEDIA-POLICY.md)
- [Licensing](../docs/LICENSING.md)
- [Generated database](../docs/GENERATED-DATABASE.md)
