# Full-length routines

These eight routines come from the Cladiron yoga plan
(`plans/yoga/2026-12-10/02-routines.md` and `06-new-routines.md`). All eight are
now first-party fydb++ routine records under [`data/routines/`](../data/routines/).
A generated summary with exact step counts and seconds is in
[ROUTINE-INDEX.md](ROUTINE-INDEX.md).

| Routine ID | Title | Minutes | Level | Source | Evidence |
|---|---|---:|---|---|---|
| `sunrise-salute` | Sunrise Salute | 10 | beginner | Classical 12-step Surya Namaskar | `suryaNamaskarSystematicReview2026`, `stec2023SuryaStress`, `suryaNamaskarRct2025` |
| `evening-yin` | Evening Yin | 30 | restorative | Original composition using Paul Grilley’s Yin archetypes | `yinYogaRct2018`, `hylander2017YinYomi`, `yinYogaAnxietyRct2024` |
| `power-vinyasa` | Power Vinyasa | 45 | intermediate | Original composition | `vinyasaAcuteCrossover2023`, `vinyasaSleepPilot2026`, `pina2021VinyasaAcute` |
| `ashtanga-primary` | Ashtanga Primary Series | 90 | advanced | Full traditional Primary Series | `bieber2021AshtangaMDD`, `ashtangaBalancePilot2015`, `ashtangaBoneRct2015` |
| `hot-26` | Hot 26 | 90 | intermediate-hot | Full Bikram 26+2 order, generic name | `hotYogaSystematicReview2025`, `bikramDepressionRct2021`, `hunter2018BikramHeart`, `hui2022HotYogaWellbeing` |
| `restorative-sleep` | Restorative Sleep | 45 | all-levels | Condensed YOCAS components | `mustian2013YogasSleep` |
| `spine-breath-reset` | Spine & Breath Reset | 20 | all-levels | Exact 20-min GAD-trial home sequence | `simon2021KundaliniGAD`, `hofmann2015KundaliniProtocol` |
| `chair-yoga` | Chair Yoga | 30 | beginner | Condensed Yao 2023 chair session | `yao2023ChairYogaOA`, `park2017ChairYogaOA` |

## Coverage status

[docs/POSE-COVERAGE.md](POSE-COVERAGE.md) maps every documented step to Open
Yoga Poses. The first-pass gaps — **39 missing pose records** and **10
variations** — are authored in
[`data/poses/authored-poses.json`](../data/poses/authored-poses.json). All
**eight routine records** are in [`data/routines/`](../data/routines/), and the
vendored OYP catalog is in
[`data/upstream/open-yoga-poses/`](../data/upstream/open-yoga-poses/). See
[AUTHORED-POSES.md](AUTHORED-POSES.md) and [ROUTINE-INDEX.md](ROUTINE-INDEX.md).

## Porting rules

1. **No abridgement.** Ashtanga Primary Series and Hot 26 stay full length.
2. **Stable pose IDs.** Every step references a `poseId` or a `flowId` in the database.
3. **Sides and holds.** Bilateral steps use `side: right/left`; holds are
   explicit seconds.
4. **Original cues.** Do not copy Open Yoga Poses cues or third-party teacher
   dialogue.
5. **Provenance.** Every routine carries source, license, changes, and
   `sourceRefs`.
6. **Evidence.** Every routine carries `scienceCitationIDs`,
   `safetyCitationIDs`, an evidence level, and a caveat note.
7. **Safety.** Hot 26 keeps heat/hydration guidance; Ashtanga keeps inversion
   cautions; Chair Yoga keeps chair/balance cautions.
8. **Media.** Every pose in these routines needs an approved 2D image, an
   explicit “no media” state, or a queued illustration.

## Routine JSON shape

```json
{
  "routineId": "sunrise-salute",
  "title": "Sunrise Salute",
  "minutes": 10,
  "level": "beginner",
  "intent": ["mobility", "warm_up"],
  "provenance": {
    "source": "classical-surya-namaskar",
    "sourceRefs": ["open-yoga-poses:…"],
    "license": "CC-BY-SA-4.0",
    "changes": "5 rounds, 10-minute pacing, original cue text"
  },
  "evidence": {
    "level": "direct",
    "scienceCitationIDs": ["…"],
    "safetyCitationIDs": ["yogaAdverseEventsReview2013"],
    "note": "…"
  },
  "steps": [
    {
      "section": "Warm-up",
      "poseId": "mountain",
      "holdSec": 30,
      "side": "none",
      "cue": "Stand tall, feet grounded."
    }
  ]
}
```

## Routine sources

- Sunrise Salute: `02-routines.md` §6.1.
- Evening Yin: `02-routines.md` §9.
- Power Vinyasa: `02-routines.md` §10.
- Ashtanga Primary Series: `02-routines.md` §7.
- Hot 26: `02-routines.md` §5.
- Restorative Sleep: `06-new-routines.md` §2.
- Spine & Breath Reset: `06-new-routines.md` §3.
- Chair Yoga: `06-new-routines.md` §4.
