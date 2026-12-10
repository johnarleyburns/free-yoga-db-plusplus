# Resources

Shared annotation resources used by the build.

- `muscle-map.json` — maps the 75 Open Yoga Poses free-text muscle labels into
  the 20-muscle ontology. Empty mappings are non-muscle labels such as
  `balance`, `nervous system`, or `face`.
- `evidence.json` — the 23 evidence references used by the eight routines.
  Routine-level evidence is the primary unit; pose-level muscle annotations are
  not evidence.

Both files are original fydb++ annotations, licensed CC BY 4.0. The generated
database containing OYP-derived content is CC BY-SA 4.0.

## Muscle mapping policy

- Mappings are low-confidence and provisional.
- Do not treat a mapped label as an EMG claim.
- Ambiguous labels stay in `annotation.unmappedSourceLabels` when they cannot
  be mapped.
- A qualified reviewer should refine the map before a v0.1 release.

## Evidence policy

- IDs are stable and shared with the Cladiron yoga plan.
- Do not invent a second ID for the same study.
- Routine records reference these IDs through `scienceCitationIDs` and
  `safetyCitationIDs`.
- Add a reference only with a title, year, and DOI/PMID/URL.
