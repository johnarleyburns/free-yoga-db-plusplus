# Free Yoga DB++

An open, evidence-audited yoga database for apps, teachers, researchers, and
software.

Status: **planning**. This repository currently contains the design plan, not
the finished database or tooling.

The model is [free-exercise-db++](https://github.com/johnarleyburns/free-exercise-db-plusplus):
a stable open data layer, a separate annotation/evidence layer, generated JSON,
schemas, validation, and app-facing packages. The yoga seed and teaching
metadata come from [Open Yoga Poses](https://github.com/syntithenai/open-yoga-poses),
with 2D media sourced from Wikimedia Commons and, only where applicable,
the Yoga For All dataset. OYP’s 4 short routines are reference examples; the
first-party catalog adds the 8 full-length Cladiron routines.

## Read this first

- [PLAN.md](PLAN.md) — scope, data model, content pipeline, routines, releases.
- [LICENSE-CONTENT.md](LICENSE-CONTENT.md) — the short content-license map.
- [docs/LICENSING.md](docs/LICENSING.md) — the license split and why the
  database cannot be MIT-only.
- [docs/SCHEMA.md](docs/SCHEMA.md) — planned JSON shape.
- [docs/MEDIA-POLICY.md](docs/MEDIA-POLICY.md) — Wikimedia/Yoga For All rules.
- [docs/ROUTINES.md](docs/ROUTINES.md) — the eight full-length routines to port.
- [docs/POSE-COVERAGE.md](docs/POSE-COVERAGE.md) — every routine step mapped to
  Open Yoga Poses, with the missing records/variations flagged.
- [docs/APP-INTEGRATION.md](docs/APP-INTEGRATION.md) — how Cladiron consumes it.

## License summary

| Layer | License |
|---|---|
| Code, schemas, tools, packages | **MIT** |
| Original fydb++ annotations, evidence notes, movement taxonomy | **CC BY 4.0** |
| Content copied or adapted from Open Yoga Poses | **CC BY-SA 4.0** |
| Wikimedia Commons media | per-file CC/PD license |
| Yoga For All media | **CC BY 4.0** |
| Generated database containing OYP-derived content | **CC BY-SA 4.0** |

The repository is not “MIT for everything.” Code is MIT; content keeps the
license of its source. **The library can be MIT while the database is
CC BY-SA 4.0**, as long as the package boundary is clean: a code-only MIT
package and a separate CC BY-SA data package. See
[docs/LICENSING.md](docs/LICENSING.md).

## Non-goals

- No scraped Yoga Journal, Tummee, FLOW, Yoga-82, 3DYoga90, Yogism, or YogaDB
  content.
- No medical claims or treatment claims.
- No proprietary teacher-training dialogue, photos, or trade dress.
- No 3D character assets in the app-facing package by default.

## Contributing

Read [PLAN.md](PLAN.md) and [docs/LICENSING.md](docs/LICENSING.md) first. Every
media file needs a source URL, author, license, license URL, and attribution
string before it can be merged.

Attribution for the seed data:

> Pose catalog and teaching metadata adapted from Open Yoga Poses
> (https://github.com/syntithenai/open-yoga-poses), CC BY-SA 4.0. Changes:
> normalized anatomy, movement classification, evidence annotations, 2D media,
> and routine metadata added by Free Yoga DB++ contributors.
