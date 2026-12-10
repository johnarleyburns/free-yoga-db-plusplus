"""Authored routine records for the remaining seven Cladiron routines."""

from __future__ import annotations

AUTHORED_AT = "2026-12-10"
LICENSE = "CC-BY-4.0"


def step(section: str, pose_id: str, hold: int, side: str, cue: str) -> dict:
    return {
        "section": section,
        "poseId": pose_id,
        "holdSec": hold,
        "side": side,
        "cue": cue,
    }


def flow_step(section: str, flow_id: str, hold: int, rounds: int, cue: str) -> dict:
    return {
        "section": section,
        "flowId": flow_id,
        "holdSec": hold,
        "rounds": rounds,
        "side": "none",
        "cue": cue,
    }


def bilateral(
    section: str,
    pose_id: str,
    hold: int,
    cue: str,
    sides: tuple[str, str] = ("right", "left"),
) -> list[dict]:
    return [
        step(section, pose_id, hold, sides[0], cue),
        step(section, pose_id, hold, sides[1], cue),
    ]


def repeat_step(
    section: str,
    pose_id: str,
    hold: int,
    rounds: int,
    side: str,
    cue: str,
) -> dict:
    s = step(section, pose_id, hold, side, cue)
    s["rounds"] = rounds
    return s


def routine(
    routine_id: str,
    title: str,
    minutes: int,
    level: str,
    intent: list[str],
    source: str,
    source_refs: list[str],
    changes: str,
    evidence_ids: list[str],
    safety_ids: list[str],
    note: str,
    steps: list[dict],
    *,
    exact: bool = False,
) -> dict:
    return {
        "routineId": routine_id,
        "title": title,
        "minutes": minutes,
        "level": level,
        "intent": intent,
        "provenance": {
            "source": source,
            "sourceRefs": source_refs,
            "license": LICENSE,
            "changes": changes,
            "isExactPublishedSequence": exact,
        },
        "evidence": {
            "level": "direct",
            "scienceCitationIDs": evidence_ids,
            "safetyCitationIDs": safety_ids,
            "note": note,
        },
        "steps": steps,
    }


def surya_namaskar_classical() -> dict:
    return {
        "flowId": "surya-namaskar-classical",
        "title": "Classical 12-Step Surya Namaskar",
        "estimatedSec": 120,
        "source": "Classical Hatha/Sivananda-style Surya Namaskar",
        "license": LICENSE,
        "steps": [
            step("Flow", "tadasana-namaskar", 10, "none", "Pranamasana: stand in prayer."),
            step("Flow", "upward-salute", 10, "none", "Hasta Uttanasana: inhale and reach up."),
            step("Flow", "gorilla", 10, "none", "Padahastasana: exhale and fold."),
            step("Flow", "lunge", 10, "right", "Ashwa Sanchalanasana: right leg back."),
            step("Flow", "downward-facing-dog", 10, "none", "Parvatasana: press the hips up."),
            step("Flow", "eight-point", 10, "none", "Ashtanga Namaskara: lower to eight points."),
            step("Flow", "cobra", 10, "none", "Bhujangasana: inhale and lift the chest."),
            step("Flow", "downward-facing-dog", 10, "none", "Parvatasana: press back."),
            step("Flow", "lunge", 10, "left", "Ashwa Sanchalanasana: left leg back."),
            step("Flow", "gorilla", 10, "none", "Padahastasana: fold forward."),
            step("Flow", "upward-salute", 10, "none", "Hasta Uttanasana: inhale and reach up."),
            step("Flow", "tadasana-namaskar", 10, "none", "Pranamasana: return to prayer."),
        ],
    }


def sunrise_salute() -> dict:
    return routine(
        "sunrise-salute",
        "Sunrise Salute",
        10,
        "beginner",
        ["mobility", "warm_up"],
        "Classical 12-step Surya Namaskar",
        ["tradition:surya-namaskar", "fydb:authored:2026-12-10"],
        "5 rounds; 10-minute pacing; original cue text.",
        ["suryaNamaskarSystematicReview2026", "stec2023SuryaStress", "suryaNamaskarRct2025"],
        ["yogaAdverseEventsReview2013"],
        "Evidence is for Surya Namaskar-style practice; this is the classical 12-step cycle, not Ashtanga A/B.",
        [
            flow_step(
                "Practice",
                "surya-namaskar-classical",
                120,
                5,
                "Move through five slow rounds, one breath per transition.",
            )
        ],
    )


def evening_yin() -> dict:
    return routine(
        "evening-yin",
        "Evening Yin",
        30,
        "restorative",
        ["mobility", "sleep", "stress"],
        "Original composition using Yin archetypes",
        ["tradition:yin-yoga", "fydb:authored:2026-12-10"],
        "Six five-minute holds; original cue text; no published flow reproduced.",
        ["yinYogaRct2018", "hylander2017YinYomi", "yinYogaAnxietyRct2024"],
        ["yogaAdverseEventsReview2013"],
        "Evidence is for Yin-style practice; this is an original 30-minute composition, not a published sequence.",
        [
            step("Yin", "bound-angle", 300, "none", "Let the knees fall open and breathe into the inner thighs."),
            step("Yin", "sphinx", 300, "none", "Press the forearms down and keep the low back long."),
            step("Yin", "half-shoelace-right", 300, "right", "Fold over the right leg with a long spine."),
            step("Yin", "half-shoelace-left", 300, "left", "Fold over the left leg with a long spine."),
            step("Yin", "yin-dragonfly", 300, "none", "Widen the legs and soften into the fold."),
            step("Yin", "corpse", 300, "none", "Let the whole body settle."),
        ],
    )


def ashtanga_primary() -> dict:
    sections: list[dict] = []

    sections += [
        step("Opening", "easy", 60, "none", "Sit and settle the breath."),
        step("Opening", "mountain", 60, "none", "Stand at the top of the mat."),
        flow_step("Surya Namaskara", "surya-namaskara-a", 90, 5, "Five rounds of Surya A."),
        flow_step("Surya Namaskara", "surya-namaskara-b", 120, 5, "Five rounds of Surya B."),
    ]

    sections += [
        step("Standing", "big-toe", 60, "none", "Hold the big toes and fold."),
        step("Standing", "gorilla", 60, "none", "Fold with the hands under the feet."),
        *bilateral("Standing", "utthita-trikonasana", 45, "Reach long over the front leg."),
        *bilateral("Standing", "revolved-triangle", 45, "Twist from the waist and keep the spine long."),
        *bilateral("Standing", "extended-side-angle", 45, "Stack the front knee and reach long."),
        *bilateral("Standing", "parivritta-parshva-konasana", 45, "Twist and keep the chest open."),
        step("Standing", "wide-legged-forward-bend-i", 40, "none", "Prasarita A: fold with a long spine."),
        step("Standing", "wide-legged-forward-bend-ii", 40, "none", "Prasarita B: hands on the hips."),
        step("Standing", "wide-legged-forward-bend-iv", 40, "none", "Prasarita C: clasp the hands behind."),
        step("Standing", "wide-legged-forward-bend-iii", 40, "none", "Prasarita D: hold the ankles."),
        *bilateral("Standing", "pyramid", 40, "Hinge forward with a long spine."),
        *bilateral("Standing", "standing-hand-to-big-toe", 30, "Hold the big toe and stand tall."),
        *bilateral("Standing", "extended-standing-hand-to-big-toe", 30, "Open the leg to the side."),
        *bilateral("Standing", "utthita-hasta-padangusthasana-c", 30, "Lift the leg forward, hands on the hips."),
        *bilateral("Standing", "standing-half-bound-lotus-forward-bend", 40, "Bind half lotus and fold."),
        step("Standing", "chair", 40, "none", "Sit back and reach the arms up."),
        *bilateral("Standing", "warrior-i", 45, "Square the hips and lift the chest."),
        *bilateral("Standing", "warrior-ii", 45, "Stack the front knee and reach wide."),
    ]

    sections += [
        step("Seated", "staff", 40, "none", "Sit tall and lengthen the spine."),
        step("Seated", "seated-forward-bend-i", 45, "none", "Paschimottanasana A: hold the feet."),
        step("Seated", "seated-forward-bend-ii", 45, "none", "Paschimottanasana B: hold the outer feet."),
        step("Seated", "seated-forward-bend-iii", 45, "none", "Paschimottanasana C: clasp the wrist."),
        step("Seated", "paschimottanasana-d", 45, "none", "Paschimottanasana D: wrist beyond the feet."),
        step("Seated", "upward-plank", 30, "none", "Purvottanasana: press the hips up."),
        *bilateral("Seated", "seated-half-bound-lotus-forward-bend", 45, "Bind half lotus and fold."),
        *bilateral("Seated", "trianga-mukhaikapada-paschimottanasana", 45, "Fold with one leg bent back."),
        *bilateral("Seated", "head-to-knee", 70, "Janu Sirsasana A: fold over the straight leg."),
        *bilateral("Seated", "head-to-knee-ii", 70, "Janu Sirsasana B: foot on the inner thigh."),
        *bilateral("Seated", "head-to-knee-iii", 70, "Janu Sirsasana C: foot on the opposite thigh."),
        *bilateral("Seated", "sage-marichis-i", 50, "Marichyasana A: bind and fold."),
        *bilateral("Seated", "sage-marichis-ii", 50, "Marichyasana B: half lotus and bind."),
        *bilateral("Seated", "sage-marichis-iii", 50, "Marichyasana C: twist and bind."),
        *bilateral("Seated", "sage-marichis-iv", 50, "Marichyasana D: half lotus, twist, bind."),
        repeat_step("Seated", "boat", 40, 5, "none", "Navasana: lift the chest and hold five rounds."),
        step("Seated", "shoulder-pressing", 30, "none", "Bhujapidasana: press the shoulders and balance."),
        step("Seated", "tortoise", 30, "none", "Kurmasana: fold under the arms."),
        step("Seated", "supta-kurmasana", 30, "none", "Cross the ankles behind the head and bind."),
        step("Seated", "embryo-in-womb", 30, "none", "Garbha Pindasana: roll the lotus."),
        step("Seated", "rooster", 20, "none", "Kukkutasana: lift the lotus on the arms."),
        step("Seated", "bound-angle", 30, "none", "Baddha Konasana: sit tall."),
        step("Seated", "wide-seated-fold", 40, "none", "Upavistha Konasana A: fold wide."),
        step("Seated", "upavistha-konasana-b", 40, "none", "Upavistha Konasana B: balance on the sit bones."),
        step("Seated", "supta-konasana", 30, "none", "Roll back and open the legs wide."),
        *bilateral("Seated", "supine-hand-to-big-toe", 40, "Hold the big toe and lengthen the leg."),
        step("Seated", "ubhaya-padangusthasana", 30, "none", "Balance and hold both big toes."),
        step("Seated", "urdhva-mukha-paschimottanasana", 30, "none", "Fold while balancing on the sit bones."),
        step("Seated", "setu-bandhasana", 30, "none", "Bridge onto the head with control."),
    ]

    sections += [
        repeat_step("Backbends", "wheel", 60, 3, "none", "Urdhva Dhanurasana: three rounds."),
        step("Backbends", "seated-forward-bend-i", 60, "none", "Counterpose: fold forward."),
    ]

    sections += [
        step("Finishing", "supported-shoulder-stand", 60, "none", "Salamba Sarvangasana: balance on the shoulders."),
        step("Finishing", "plow", 60, "none", "Halasana: lower the feet overhead."),
        step("Finishing", "deaf-mans", 60, "none", "Karnapidasana: knees beside the ears."),
        step("Finishing", "urdhva-padmasana", 60, "none", "Urdhva Padmasana: lotus in shoulderstand."),
        step("Finishing", "pindasana", 60, "none", "Pindasana: fold the lotus to the chest."),
        step("Finishing", "fish", 60, "none", "Matsyasana: open the chest."),
        step("Finishing", "uttana-padasana", 60, "none", "Uttana Padasana: extend the arms and legs."),
        step("Finishing", "supported-headstand", 60, "none", "Sirsasana: balance on the forearms and head."),
        step("Finishing", "baddha-padmasana", 60, "none", "Baddha Padmasana: bind the lotus."),
        step("Finishing", "yoga-mudra", 60, "none", "Yoga Mudra: fold in the bind."),
        step("Finishing", "lotus", 60, "none", "Padmasana: sit and breathe."),
        step("Finishing", "utpluthi", 30, "none", "Utpluthi: lift the lotus."),
        step("Finishing", "corpse", 200, "none", "Savasana: rest."),
    ]

    return routine(
        "ashtanga-primary",
        "Ashtanga Primary Series",
        90,
        "advanced",
        ["strength", "mobility", "focus"],
        "Traditional Ashtanga Primary Series",
        ["tradition:ashtanga-primary-series", "fydb:authored:2026-12-10"],
        "Full 90-minute pacing; original cue text; no abridgement of the traditional order.",
        ["bieber2021AshtangaMDD", "ashtangaBalancePilot2015", "ashtangaBoneRct2015"],
        ["yogaAdverseEventsReview2013"],
        "Evidence is for Ashtanga-style practice; the sequence is the full traditional Primary Series, with our own pacing and cues. School variations in side order and optional poses remain.",
        sections,
        exact=True,
    )


def hot_26() -> dict:
    steps: list[dict] = []
    steps += [
        step("Standing Series", "standing-deep-breathing", 240, "none", "Stand tall and breathe through the nose and mouth."),
        step("Standing Series", "ardha-chandrasana-namaskar", 70, "right", "Half Moon: reach to the right."),
        step("Standing Series", "ardha-chandrasana-namaskar", 70, "left", "Half Moon: reach to the left."),
        step("Standing Series", "ardha-chandrasana-namaskar", 70, "right", "Half Moon: second round, right."),
        step("Standing Series", "ardha-chandrasana-namaskar", 70, "left", "Half Moon: second round, left."),
        step("Standing Series", "gorilla", 60, "none", "Hands to Feet: fold forward."),
        step("Standing Series", "chair", 40, "none", "Awkward: part 1, sit back."),
        step("Standing Series", "chair", 40, "none", "Awkward: part 2, arms forward."),
        step("Standing Series", "chair", 40, "none", "Awkward: part 3, stay low."),
        step("Standing Series", "chair", 40, "none", "Awkward: second round, part 1."),
        step("Standing Series", "chair", 40, "none", "Awkward: second round, part 2."),
        step("Standing Series", "chair", 40, "none", "Awkward: second round, part 3."),
        step("Standing Series", "eagle", 45, "right", "Eagle: wrap and balance, right."),
        step("Standing Series", "eagle", 45, "left", "Eagle: wrap and balance, left."),
        step("Standing Series", "eagle", 45, "right", "Eagle: second round, right."),
        step("Standing Series", "eagle", 45, "left", "Eagle: second round, left."),
        step("Standing Series", "standing-head-to-knee", 75, "right", "Standing Head to Knee: right."),
        step("Standing Series", "standing-head-to-knee", 75, "left", "Standing Head to Knee: left."),
        step("Standing Series", "standing-head-to-knee", 75, "right", "Standing Head to Knee: second round, right."),
        step("Standing Series", "standing-head-to-knee", 75, "left", "Standing Head to Knee: second round, left."),
        step("Standing Series", "standing-bow", 75, "right", "Standing Bow: right."),
        step("Standing Series", "standing-bow", 75, "left", "Standing Bow: left."),
        step("Standing Series", "standing-bow", 75, "right", "Standing Bow: second round, right."),
        step("Standing Series", "standing-bow", 75, "left", "Standing Bow: second round, left."),
        step("Standing Series", "balancing-stick", 40, "right", "Balancing Stick: right."),
        step("Standing Series", "balancing-stick", 40, "left", "Balancing Stick: left."),
        step("Standing Series", "balancing-stick", 40, "right", "Balancing Stick: second round, right."),
        step("Standing Series", "balancing-stick", 40, "left", "Balancing Stick: second round, left."),
        step("Standing Series", "standing-separate-leg-stretching", 80, "none", "Wide-legged fold: first round."),
        step("Standing Series", "standing-separate-leg-stretching", 80, "none", "Wide-legged fold: second round."),
        step("Standing Series", "triangle", 60, "right", "Triangle: right."),
        step("Standing Series", "triangle", 60, "left", "Triangle: left."),
        step("Standing Series", "triangle", 60, "right", "Triangle: second round, right."),
        step("Standing Series", "triangle", 60, "left", "Triangle: second round, left."),
        step("Standing Series", "standing-separate-leg-head-to-knee", 60, "right", "Wide-legged head to knee: right."),
        step("Standing Series", "standing-separate-leg-head-to-knee", 60, "left", "Wide-legged head to knee: left."),
        step("Standing Series", "standing-separate-leg-head-to-knee", 60, "right", "Wide-legged head to knee: second round, right."),
        step("Standing Series", "standing-separate-leg-head-to-knee", 60, "left", "Wide-legged head to knee: second round, left."),
        step("Standing Series", "tree", 80, "right", "Tree: right."),
        step("Standing Series", "tree", 80, "left", "Tree: left."),
        step("Standing Series", "toe-stand", 40, "right", "Toe Stand: right."),
        step("Standing Series", "toe-stand", 40, "left", "Toe Stand: left."),
        step("Standing Series", "corpse", 360, "none", "Corpse: rest after the standing series."),
    ]

    steps += [
        step("Floor Series", "wind-removing", 180, "none", "Wind Removing: three positions."),
        step("Floor Series", "sit-up", 60, "none", "Sit-Up: first round."),
        step("Floor Series", "sit-up", 60, "none", "Sit-Up: second round."),
        step("Floor Series", "cobra", 80, "none", "Cobra: first round."),
        step("Floor Series", "cobra", 80, "none", "Cobra: second round."),
        step("Floor Series", "locust-i", 40, "none", "Locust: first set."),
        step("Floor Series", "locust-i", 40, "none", "Locust: second set."),
        step("Floor Series", "locust-i", 40, "none", "Locust: third set."),
        step("Floor Series", "locust-i", 40, "none", "Locust: fourth set."),
        step("Floor Series", "full-locust", 80, "none", "Full Locust: first round."),
        step("Floor Series", "full-locust", 80, "none", "Full Locust: second round."),
        step("Floor Series", "bow", 80, "none", "Bow: first round."),
        step("Floor Series", "bow", 80, "none", "Bow: second round."),
        step("Floor Series", "fixed-firm", 80, "none", "Fixed Firm: first round."),
        step("Floor Series", "fixed-firm", 80, "none", "Fixed Firm: second round."),
        step("Floor Series", "half-tortoise", 80, "none", "Half Tortoise: first round."),
        step("Floor Series", "half-tortoise", 80, "none", "Half Tortoise: second round."),
        step("Floor Series", "camel", 80, "none", "Camel: first round."),
        step("Floor Series", "camel", 80, "none", "Camel: second round."),
        step("Floor Series", "sasangasana", 80, "none", "Rabbit: first round."),
        step("Floor Series", "sasangasana", 80, "none", "Rabbit: second round."),
        step("Floor Series", "head-to-knee", 60, "right", "Head to Knee: right."),
        step("Floor Series", "head-to-knee", 60, "left", "Head to Knee: left."),
        step("Floor Series", "seated-forward-bend-i", 60, "none", "Head to Knee: both legs."),
        step("Floor Series", "seated-twist", 80, "right", "Spine Twist: right."),
        step("Floor Series", "seated-twist", 80, "left", "Spine Twist: left."),
        step("Floor Series", "blowing-in-firm", 180, "none", "Blowing in Firm: short rounds."),
        step("Floor Series", "corpse", 300, "none", "Final Savasana."),
    ]

    return routine(
        "hot-26",
        "Hot 26",
        90,
        "intermediate-hot",
        ["strength", "mobility", "heat"],
        "Traditional 26+2 hot-yoga sequence",
        ["tradition:hot-26", "fydb:authored:2026-12-10"],
        "Full 90-minute pacing; original cue text; generic name; no Bikram dialogue or branding.",
        ["hotYogaSystematicReview2025", "bikramDepressionRct2021", "hunter2018BikramHeart", "hui2022HotYogaWellbeing"],
        ["hotYogaAdverseSurvey2016", "yogaAdverseEventsReview2013"],
        "Evidence is for hot-yoga practice; the 26+2 order is traditional. Heat is optional; the app must offer an unheated version and heat-safety guidance.",
        steps,
        exact=True,
    )


def restorative_sleep() -> dict:
    steps: list[dict] = []
    steps += [
        step("Seated Wind-Down", "seated-mindfulness", 120, "none", "Sit and let the breath settle."),
        step("Seated Wind-Down", "seated-mountain-mat", 60, "none", "Lengthen the spine and lift the arms."),
        *bilateral("Seated Wind-Down", "seated-lateral-extension", 60, "Reach and lengthen the side body."),
        *bilateral("Seated Wind-Down", "bharadvajasana-1", 60, "Twist gently and breathe."),
        *bilateral("Seated Wind-Down", "head-to-knee", 60, "Fold over the straight leg."),
        step("Seated Wind-Down", "chair-hinge-fold", 60, "none", "Fold forward with support."),
    ]
    steps += [
        step("Standing Release", "downward-facing-dog", 60, "none", "Lengthen the spine."),
        step("Standing Release", "standing-forward-bend", 60, "none", "Fold and release the neck."),
        step("Standing Release", "wide-legged-forward-bend-i", 60, "none", "Wide-legged fold."),
        step("Standing Release", "childs-lateral-arm", 60, "none", "Child's pose with a side reach."),
        step("Standing Release", "childs-shoulder-extension", 60, "none", "Child's pose with arms back."),
        step("Standing Release", "spinal-waves", 60, "none", "Move slowly through spinal waves."),
        step("Standing Release", "childs-extended", 120, "none", "Extended child's pose."),
    ]
    steps += [
        step("Supported Restorative", "reclining-butterfly", 300, "none", "Supported reclined cobbler's pose."),
        step("Supported Restorative", "savasana-lateral-extension", 180, "none", "Savasana with a side reach."),
        *bilateral("Supported Restorative", "parivritta-balasana", 120, "Supported child's pose with a twist."),
        *bilateral("Supported Restorative", "supine-spinal-twist", 90, "Supine twist."),
        step("Supported Restorative", "bridge", 120, "none", "Supported bridge."),
        *bilateral("Supported Restorative", "supine-hand-to-big-toe", 60, "Supine leg stretch."),
        step("Supported Restorative", "legs-up-wall", 300, "none", "Legs up the wall with a bolster."),
        step("Supported Restorative", "corpse", 180, "none", "Savasana."),
    ]
    return routine(
        "restorative-sleep",
        "Restorative Sleep",
        45,
        "all-levels",
        ["sleep", "stress", "rest"],
        "Condensed YOCAS components",
        ["yocas:mustian-2013", "fydb:authored:2026-12-10"],
        "Condensed 75-minute YOCAS sessions to 45 minutes; prop-supported subset; original cues.",
        ["mustian2013YogasSleep"],
        ["yogaAdverseEventsReview2013"],
        "This is a 45-minute adaptation of published YOCAS components, not the YOCAS program and not a treatment for insomnia.",
        steps,
    )


def spine_breath_reset() -> dict:
    steps = [
        step("Spine", "seated-spinal-flex", 60, "none", "Inhale to arch, exhale to round."),
        *bilateral("Spine", "seated-twist", 60, "Twist gently and breathe."),
        step("Shoulders", "shoulder-shrugs", 120, "none", "Lift and release the shoulders."),
        step("Neck", "neck-rolls", 120, "none", "Roll the neck slowly and gently."),
        step("Spine", "cat", 60, "none", "Round the spine."),
        step("Spine", "cow", 60, "none", "Arch the spine."),
        step("Breath", "segmented-breath-4-8", 660, "none", "Inhale for four, exhale for eight; no retention."),
    ]
    return routine(
        "spine-breath-reset",
        "Spine & Breath Reset",
        20,
        "all-levels",
        ["stress", "breath", "mobility"],
        "20-minute home-practice sequence from the Simon 2021 GAD trial",
        ["trial:simon-2021", "protocol:hofmann-2015", "fydb:authored:2026-12-10"],
        "Original cue text; neutral name; no lineage branding; exact home-practice sequence.",
        ["simon2021KundaliniGAD", "hofmann2015KundaliniProtocol"],
        ["yogaAdverseEventsReview2013"],
        "This is the 20-minute home-practice component of a trial, not a stand-alone treatment for anxiety.",
        steps,
        exact=True,
    )


def chair_yoga() -> dict:
    steps: list[dict] = []
    steps += [
        step("Warm-Up", "chair-breathing", 60, "none", "Sit back and breathe naturally."),
        step("Warm-Up", "chair-neck-stretch", 60, "none", "Tilt the ear toward the shoulder."),
        step("Warm-Up", "chair-shoulder-stretch", 60, "none", "Bring one arm across the chest."),
        step("Warm-Up", "chair-marching", 60, "none", "March slowly in the chair."),
        step("Warm-Up", "chair-arm-reaches", 60, "none", "Reach forward, up, and out."),
    ]
    steps += [
        step("Seated Main", "chair-mountain", 120, "none", "Sit tall and ground the feet."),
        step("Seated Main", "seated-cat", 60, "none", "Round the spine."),
        step("Seated Main", "seated-cow", 60, "none", "Arch the spine."),
        *bilateral("Seated Main", "seated-chandrasana", 60, "Side bend with the arm overhead."),
        step("Seated Main", "chair-hinge-fold", 120, "none", "Fold forward with support."),
        step("Seated Main", "hero", 120, "none", "Sit in hero pose or a comfortable seat."),
        step("Seated Main", "chair-downward-dog", 120, "none", "Hands on the chair, hips back."),
    ]
    steps += [
        step("Standing Balance", "standing-chair-downward-dog", 60, "none", "Stand and hinge with the chair."),
        step("Standing Balance", "knee-lift", 120, "none", "Lift the knees alternately."),
        *bilateral("Standing Balance", "tree", 60, "Tree pose with hand support."),
    ]
    steps += [
        step("Cool-Down", "bound-angle", 120, "none", "Butterfly with the feet together."),
        *bilateral("Cool-Down", "seated-gate", 30, "Seated side bend."),
        *bilateral("Cool-Down", "chair-spine-twist", 30, "Seated spinal twist."),
        *bilateral("Cool-Down", "supine-spinal-twist", 60, "Reclining twist."),
        step("Cool-Down", "corpse", 120, "none", "Savasana."),
    ]
    return routine(
        "chair-yoga",
        "Chair Yoga",
        30,
        "beginner",
        ["mobility", "balance", "strength"],
        "Condensed Yao 2023 chair session",
        ["doi:10.3390/healthcare11071024", "fydb:authored:2026-12-10"],
        "Condensed 110-minute session to 30 minutes; original cue text; removed the 10-minute break.",
        ["yao2023ChairYogaOA", "park2017ChairYogaOA"],
        ["yogaAdverseEventsReview2013"],
        "The Yao sequence is quasi-experimental; chair yoga is not proven to treat knee osteoarthritis. Use a firm, non-wheeled chair and support within reach.",
        steps,
    )


def all_routines() -> list[dict]:
    return [
        sunrise_salute(),
        evening_yin(),
        ashtanga_primary(),
        hot_26(),
        restorative_sleep(),
        spine_breath_reset(),
        chair_yoga(),
    ]
