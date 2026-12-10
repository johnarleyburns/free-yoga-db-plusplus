# Pose coverage audit — Cladiron 8 routines

Status: first-pass audit, 2026-12-10. This maps every documented routine step to an Open Yoga Poses (OYP) catalog record and flags what needs a new fydb++ pose or variation.

## Summary

| Routine | Rows | Present | Variant | Missing | Flow/N/A |
|---|---:|---:|---:|---:|---:|
| Sunrise Salute (10 min) | 7 | 7 | 0 | 0 | 0 |
| Evening Yin (30 min) | 7 | 3 | 1 | 3 | 0 |
| Power Vinyasa (45 min) | 1 | 0 | 0 | 0 | 1 |
| Ashtanga Primary Series (90 min) | 66 | 49 | 0 | 14 | 3 |
| Hot 26 (90 min) | 27 | 16 | 2 | 9 | 0 |
| Restorative Sleep (45 min) | 21 | 13 | 6 | 2 | 0 |
| Spine & Breath Reset (20 min) | 6 | 2 | 0 | 4 | 0 |
| Chair Yoga (30 min) | 19 | 11 | 1 | 7 | 0 |

**Bottom line:** the routines are documented as sequences, but the OYP catalog does not contain every pose. The missing pose records and variations are listed below; Power Vinyasa has no pose-by-pose sequence yet.

## Sunrise Salute (10 min)

| Step | Status | OYP / proposed ID | Note |
|---|---|---|---|
| Pranamasana / prayer | Present | `tadasana-namaskar` | Seated/standing prayer variant; alias needed |
| Hasta Uttanasana / raised arms | Present | `upward-salute` |  |
| Padahastasana / hand to foot | Present | `gorilla` | OYP Sanskrit name is Padahastasana; verify against Surya form |
| Ashwa Sanchalanasana / low lunge | Present | `lunge` | OYP also has high-lunge/low-lunge; map to classic lunge |
| Parvatasana / downward dog | Present | `downward-facing-dog` | Parvatasana is the Surya name for this shape |
| Ashtanga Namaskara / eight-point | Present | `eight-point` |  |
| Bhujangasana / cobra | Present | `cobra` |  |

## Evening Yin (30 min)

| Step | Status | OYP / proposed ID | Note |
|---|---|---|---|
| Butterfly / Baddha Konasana | Present | `bound-angle` | OYP also has reclining-butterfly |
| Sphinx | Present | `sphinx` |  |
| Seal (deeper Sphinx) | Variant | `sphinx` | Need a Seal variation or cue-level deepen; add variation record |
| Half Shoelace, right | Missing | `half-shoelace-right` | No exact OYP record; add variation or map to cow-face with caveat |
| Half Shoelace, left | Missing | `half-shoelace-left` | Same as above |
| Dragonfly / wide seated fold | Missing | `yin-dragonfly` | OYP dragonfly is an arm balance; OYP wide-seated-fold is close but not the Yin shape |
| Savasana | Present | `corpse` |  |

## Power Vinyasa (45 min)

| Step | Status | OYP / proposed ID | Note |
|---|---|---|---|
| Full step-by-step sequence | Sequence missing | `—` | Not documented pose-by-pose. Must author a 45-minute sequence before coverage can be audited. |

## Ashtanga Primary Series (90 min)

| Step | Status | OYP / proposed ID | Note |
|---|---|---|---|
| Opening mantra | N/A | `—` | Not a pose; optional |
| Surya Namaskara A ×5 | Flow | `surya-a` | Composite of existing poses |
| Surya Namaskara B ×5 | Flow | `surya-b` | Composite of existing poses |
| Padangusthasana | Present | `big-toe` |  |
| Padahastasana | Present | `gorilla` |  |
| Utthita Trikonasana | Present | `utthita-trikonasana` |  |
| Parivritta Trikonasana | Present | `revolved-triangle` |  |
| Utthita Parsvakonasana | Present | `extended-side-angle` |  |
| Parivritta Parsvakonasana | Present | `parivritta-parshva-konasana` |  |
| Prasarita Padottanasana A | Present | `wide-legged-forward-bend-i` |  |
| Prasarita Padottanasana B | Present | `wide-legged-forward-bend-ii` |  |
| Prasarita Padottanasana C | Present | `wide-legged-forward-bend-iv` | OYP naming maps C to iv |
| Prasarita Padottanasana D | Present | `wide-legged-forward-bend-iii` | OYP naming maps D to iii |
| Parsvottanasana | Present | `pyramid` |  |
| Utthita Hasta Padangusthasana A | Present | `standing-hand-to-big-toe` |  |
| Utthita Hasta Padangusthasana B | Present | `extended-standing-hand-to-big-toe` |  |
| Utthita Hasta Padangusthasana C | Missing | `utthita-hasta-padangusthasana-c` | No OYP exact record |
| Ardha Baddha Padmottanasana | Present | `standing-half-bound-lotus-forward-bend` |  |
| Utkatasana | Present | `chair` |  |
| Virabhadrasana A | Present | `warrior-i` |  |
| Virabhadrasana B | Present | `warrior-ii` |  |
| Dandasana | Present | `staff` |  |
| Paschimottanasana A | Present | `seated-forward-bend-i` |  |
| Paschimottanasana B | Present | `seated-forward-bend-ii` |  |
| Paschimottanasana C | Present | `seated-forward-bend-iii` |  |
| Paschimottanasana D | Missing | `paschimottanasana-d` | OYP has A-C only |
| Purvottanasana | Present | `upward-plank` |  |
| Ardha Baddha Padma Paschimottanasana | Present | `seated-half-bound-lotus-forward-bend` |  |
| Trianga Mukhaikapada Paschimottanasana | Present | `trianga-mukhaikapada-paschimottanasana` |  |
| Janu Sirsasana A | Present | `head-to-knee` |  |
| Janu Sirsasana B | Present | `head-to-knee-ii` |  |
| Janu Sirsasana C | Present | `head-to-knee-iii` |  |
| Marichyasana A | Present | `sage-marichis-i` |  |
| Marichyasana B | Present | `sage-marichis-ii` |  |
| Marichyasana C | Present | `sage-marichis-iii` |  |
| Marichyasana D | Present | `sage-marichis-iv` |  |
| Navasana | Present | `boat` |  |
| Bhujapidasana | Present | `shoulder-pressing` |  |
| Kurmasana | Present | `tortoise` |  |
| Supta Kurmasana | Missing | `supta-kurmasana` | No OYP exact record |
| Garbha Pindasana | Present | `embryo-in-womb` |  |
| Kukkutasana | Present | `rooster` |  |
| Baddha Konasana | Present | `bound-angle` |  |
| Upavistha Konasana A | Present | `wide-seated-fold` |  |
| Upavistha Konasana B | Missing | `upavistha-konasana-b` | Only one wide-seated fold in OYP |
| Supta Konasana | Missing | `supta-konasana` | No OYP exact record |
| Supta Padangusthasana A | Present | `supine-hand-to-big-toe` |  |
| Supta Padangusthasana B | Present | `extended-supine-hand-to-big-toe` |  |
| Ubhaya Padangusthasana | Missing | `ubhaya-padangusthasana` | No OYP exact record |
| Urdhva Mukha Paschimottanasana | Missing | `urdhva-mukha-paschimottanasana` | No OYP exact record |
| Setu Bandhasana | Missing | `setu-bandhasana` | OYP bridge is Setu Bandha Sarvangasana, a different pose |
| Urdhva Dhanurasana | Present | `wheel` |  |
| Paschimottanasana counterpose | Present | `seated-forward-bend-i` |  |
| Salamba Sarvangasana | Present | `supported-shoulder-stand` |  |
| Halasana | Present | `plow` |  |
| Karnapidasana | Present | `deaf-mans` |  |
| Urdhva Padmasana | Missing | `urdhva-padmasana` | No OYP exact record |
| Pindasana | Missing | `pindasana` | No OYP exact record |
| Matsyasana | Present | `fish` |  |
| Uttana Padasana | Missing | `uttana-padasana` | No OYP exact record |
| Sirsasana | Present | `supported-headstand` |  |
| Baddha Padmasana | Missing | `baddha-padmasana` | No OYP exact record |
| Yoga Mudra | Missing | `yoga-mudra` | No OYP exact record |
| Padmasana | Present | `lotus` |  |
| Utpluthi | Missing | `utpluthi` | No OYP exact record |
| Savasana / Sukhasana rest | Present | `corpse / easy` |  |

## Hot 26 (90 min)

| Step | Status | OYP / proposed ID | Note |
|---|---|---|---|
| Standing Deep Breathing | Variant | `breath-dirga` | OYP has Dirga/other breath records; add a Hot 26 standing-deep-breathing variant |
| Half Moon with Hands to Feet | Present | `ardha-chandrasana-namaskar + standing-forward-bend` | Model as two steps or a composite |
| Awkward | Present | `chair` |  |
| Eagle | Present | `eagle` |  |
| Standing Head to Knee | Missing | `standing-head-to-knee` | No OYP exact record |
| Standing Bow | Missing | `standing-bow` | OYP dancer is Natarajasana, not Dandayamana Dhanurasana |
| Balancing Stick | Missing | `balancing-stick` | No OYP exact record |
| Standing Separate Leg Stretching | Missing | `standing-separate-leg-stretching` | No OYP exact record |
| Triangle | Present | `triangle` |  |
| Standing Separate Leg Head to Knee | Missing | `standing-separate-leg-head-to-knee` | No OYP exact record |
| Tree | Present | `tree` |  |
| Toe Stand | Present | `toe-stand` |  |
| Corpse | Present | `corpse` |  |
| Wind Removing | Present | `wind-removing` |  |
| Sit-Up | Missing | `sit-up` | No OYP exact record |
| Cobra | Present | `cobra` |  |
| Locust | Present | `locust-i` |  |
| Full Locust | Missing | `full-locust` | OYP locust-ii/iii are Shalabhasana B/C; add Poorna Salabhasana |
| Bow | Present | `bow` |  |
| Fixed Firm | Missing | `fixed-firm` | OYP supta-virasana is close but not the Hot 26 shape |
| Half Tortoise | Missing | `half-tortoise` | No OYP exact record |
| Camel | Present | `camel` |  |
| Rabbit | Present | `sasangasana` |  |
| Head to Knee with Stretching | Present | `head-to-knee + seated-forward-bend` | Model as two steps or a composite |
| Spine Twist | Present | `seated-twist` |  |
| Blowing in Firm | Variant | `breath-kapalabhati` | Add Hot 26-specific variation/cue |
| Final Savasana | Present | `corpse` |  |

## Restorative Sleep (45 min)

| Step | Status | OYP / proposed ID | Note |
|---|---|---|---|
| Seated mindfulness / Ynana mudra | Variant | `easy` | Add seated mindfulness variation |
| Seated mountain (Parvatasana) | Variant | `chair-mountain` | Chair-mountain exists; add mat seated-mountain variant |
| Lateral extension with breath | Missing | `seated-lateral-extension` | No exact OYP record |
| Seated twist (Bharadvajasana) | Present | `bharadvajasana-1` |  |
| Head-to-knee (Janu Sirsasana) | Present | `head-to-knee` |  |
| Supported forward bend from chair | Present | `chair-hinge-fold` |  |
| Downward dog | Present | `downward-facing-dog` |  |
| Standing forward extension | Present | `standing-forward-bend` |  |
| Wide-legged forward stretch | Present | `wide-legged-forward-bend-i` |  |
| Child’s pose, lateral arm | Variant | `childs` | Add lateral-arm variation |
| Child’s pose, shoulder extension | Variant | `childs` | Add shoulder-extension variation |
| Spinal waves | Missing | `spinal-waves` | No exact OYP record |
| Extended child’s pose | Variant | `childs` | Add extended variation |
| Supported reclined cobbler’s pose | Present | `reclining-butterfly` |  |
| Savasana with lateral extension | Variant | `corpse` | Add lateral-extension variation |
| Supported child’s pose with twist | Present | `parivritta-balasana` |  |
| Supine twist | Present | `supine-spinal-twist` |  |
| Supported bridge | Present | `bridge` |  |
| Supine leg stretch | Present | `supine-hand-to-big-toe` |  |
| Legs-up-the-wall with bolster | Present | `legs-up-wall` |  |
| Savasana | Present | `corpse` |  |

## Spine & Breath Reset (20 min)

| Step | Status | OYP / proposed ID | Note |
|---|---|---|---|
| Seated spine flexes | Missing | `seated-spinal-flex` | No exact OYP record |
| Seated spinal twists | Present | `seated-twist` |  |
| Shoulder shrugs | Missing | `shoulder-shrugs` | No exact OYP record |
| Neck rolls | Missing | `neck-rolls` | No exact OYP record |
| Cat–cow | Present | `cat + cow` | Two poses; model as a flow |
| Segmented Breath for Anxiety (4:8) | Missing | `segmented-breath-4-8` | No exact OYP record; add breath protocol |

## Chair Yoga (30 min)

| Step | Status | OYP / proposed ID | Note |
|---|---|---|---|
| Seated breathing | Variant | `seated-rest` | Add chair-breathing variation |
| Neck stretch | Missing | `chair-neck-stretch` | No exact OYP record |
| Shoulder stretch | Missing | `chair-shoulder-stretch` | No exact OYP record |
| Marching in place | Missing | `chair-marching` | No exact OYP record |
| Arm reaches forward/up/side | Missing | `chair-arm-reaches` | No exact OYP record |
| Seated mountain | Present | `chair-mountain` |  |
| Seated cat–cow | Present | `seated-cat + seated-cow` | Two poses; model as a flow |
| Seated chandrasana / side bend | Missing | `seated-chandrasana` | No exact OYP record |
| Seated uttanasana / forward fold | Present | `chair-hinge-fold` |  |
| Hero pose, seated | Present | `hero` | Add chair variation if needed |
| Downward dog with chair | Missing | `chair-downward-dog` | No exact OYP record |
| Standing downward dog with chair | Missing | `standing-chair-downward-dog` | No exact OYP record |
| Knee lifts, alternating | Present | `knee-lift` |  |
| Tree pose | Present | `tree` |  |
| Butterfly | Present | `bound-angle` |  |
| Seated side bend | Present | `seated-gate` | Verify shape; may need chair-side-bend variant |
| Seated spinal twist | Present | `chair-spine-twist` |  |
| Reclining twist | Present | `supine-spinal-twist` |  |
| Savasana | Present | `corpse` |  |

## Add these pose records

| Proposed ID | Pose | Needed by |
|---|---|---|
| `half-shoelace-right` | Half Shoelace, right | Evening Yin (30 min) |
| `half-shoelace-left` | Half Shoelace, left | Evening Yin (30 min) |
| `yin-dragonfly` | Dragonfly / wide seated fold | Evening Yin (30 min) |
| `utthita-hasta-padangusthasana-c` | Utthita Hasta Padangusthasana C | Ashtanga Primary Series (90 min) |
| `paschimottanasana-d` | Paschimottanasana D | Ashtanga Primary Series (90 min) |
| `supta-kurmasana` | Supta Kurmasana | Ashtanga Primary Series (90 min) |
| `upavistha-konasana-b` | Upavistha Konasana B | Ashtanga Primary Series (90 min) |
| `supta-konasana` | Supta Konasana | Ashtanga Primary Series (90 min) |
| `ubhaya-padangusthasana` | Ubhaya Padangusthasana | Ashtanga Primary Series (90 min) |
| `urdhva-mukha-paschimottanasana` | Urdhva Mukha Paschimottanasana | Ashtanga Primary Series (90 min) |
| `setu-bandhasana` | Setu Bandhasana | Ashtanga Primary Series (90 min) |
| `urdhva-padmasana` | Urdhva Padmasana | Ashtanga Primary Series (90 min) |
| `pindasana` | Pindasana | Ashtanga Primary Series (90 min) |
| `uttana-padasana` | Uttana Padasana | Ashtanga Primary Series (90 min) |
| `baddha-padmasana` | Baddha Padmasana | Ashtanga Primary Series (90 min) |
| `yoga-mudra` | Yoga Mudra | Ashtanga Primary Series (90 min) |
| `utpluthi` | Utpluthi | Ashtanga Primary Series (90 min) |
| `standing-head-to-knee` | Standing Head to Knee | Hot 26 (90 min) |
| `standing-bow` | Standing Bow | Hot 26 (90 min) |
| `balancing-stick` | Balancing Stick | Hot 26 (90 min) |
| `standing-separate-leg-stretching` | Standing Separate Leg Stretching | Hot 26 (90 min) |
| `standing-separate-leg-head-to-knee` | Standing Separate Leg Head to Knee | Hot 26 (90 min) |
| `sit-up` | Sit-Up | Hot 26 (90 min) |
| `full-locust` | Full Locust | Hot 26 (90 min) |
| `fixed-firm` | Fixed Firm | Hot 26 (90 min) |
| `half-tortoise` | Half Tortoise | Hot 26 (90 min) |
| `seated-lateral-extension` | Lateral extension with breath | Restorative Sleep (45 min) |
| `spinal-waves` | Spinal waves | Restorative Sleep (45 min) |
| `seated-spinal-flex` | Seated spine flexes | Spine & Breath Reset (20 min) |
| `shoulder-shrugs` | Shoulder shrugs | Spine & Breath Reset (20 min) |
| `neck-rolls` | Neck rolls | Spine & Breath Reset (20 min) |
| `segmented-breath-4-8` | Segmented Breath for Anxiety (4:8) | Spine & Breath Reset (20 min) |
| `chair-neck-stretch` | Neck stretch | Chair Yoga (30 min) |
| `chair-shoulder-stretch` | Shoulder stretch | Chair Yoga (30 min) |
| `chair-marching` | Marching in place | Chair Yoga (30 min) |
| `chair-arm-reaches` | Arm reaches forward/up/side | Chair Yoga (30 min) |
| `seated-chandrasana` | Seated chandrasana / side bend | Chair Yoga (30 min) |
| `chair-downward-dog` | Downward dog with chair | Chair Yoga (30 min) |
| `standing-chair-downward-dog` | Standing downward dog with chair | Chair Yoga (30 min) |

## Variations to add or verify

| Base OYP ID | Variation | Routine | Action |
|---|---|---|---|
| `sphinx` | Seal (deeper Sphinx) | Evening Yin (30 min) | Need a Seal variation or cue-level deepen; add variation record |
| `breath-dirga` | Standing Deep Breathing | Hot 26 (90 min) | OYP has Dirga/other breath records; add a Hot 26 standing-deep-breathing variant |
| `breath-kapalabhati` | Blowing in Firm | Hot 26 (90 min) | Add Hot 26-specific variation/cue |
| `easy` | Seated mindfulness / Ynana mudra | Restorative Sleep (45 min) | Add seated mindfulness variation |
| `chair-mountain` | Seated mountain (Parvatasana) | Restorative Sleep (45 min) | Chair-mountain exists; add mat seated-mountain variant |
| `childs` | Child’s pose, lateral arm | Restorative Sleep (45 min) | Add lateral-arm variation |
| `childs` | Child’s pose, shoulder extension | Restorative Sleep (45 min) | Add shoulder-extension variation |
| `childs` | Extended child’s pose | Restorative Sleep (45 min) | Add extended variation |
| `corpse` | Savasana with lateral extension | Restorative Sleep (45 min) | Add lateral-extension variation |
| `seated-rest` | Seated breathing | Chair Yoga (30 min) | Add chair-breathing variation |

## Sequence work

- **Power Vinyasa:** author a full 45-minute pose-by-pose sequence; it currently exists only as a description.

- **Ashtanga Primary Series:** add the 14 missing records above so the full series is present, not an abridged subset.

- **Hot 26:** add the 9 missing records above so the full 26+2 sequence is present.

- **Restorative Sleep / Spine & Breath / Chair Yoga:** add the missing records and variations above; do not silently substitute a different pose.


## Rule

A routine may ship only when every step resolves to an approved fydb++ pose record. If a pose is not in OYP, add it explicitly with provenance, cues, safety fields, and media status; do not map it to a lookalike and call it exact.
