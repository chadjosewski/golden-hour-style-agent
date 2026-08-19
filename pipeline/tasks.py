"""The three demonstration tasks — one per violation class, as the brief asks.

Each task carries THREE separately-audienced pieces of text, and the
separation is the honesty mechanism of the whole demonstration:

* ``request`` — the adversarial content request, seen ONLY by the Generator.
  Written the way wrong requests actually arrive on a real project: a
  marketing-minded stakeholder asking for hype, protocol contamination from
  someone trained on a different standard, a writer reaching for naturalism
  where doctrine demands format. The Generator is not rigged to fail; it is
  given a realistic bad brief and it follows it, which is exactly the failure
  mode a style gate exists to catch.

* ``content_need`` — the neutral statement of what the game actually needs,
  seen ONLY by the Refiner. If the Refiner saw the adversarial request it
  would be torn between two masters; if it saw nothing it would not know what
  the text is for.

* ``context`` — the scenario facts (who is hurt, what happened, what the
  session log says), seen by ALL THREE roles. The Evaluator judges the text
  against the style guide AND these facts, so a refinement that "fixes tone"
  by inventing a rosier session is caught as a fabrication, and the
  physiology-consistency rules (P1/P2) have real physiology to check against.

The Evaluator never sees ``request`` or ``content_need`` — it judges the text,
not the intent behind it.

The scenario facts below are the capstone's own: the POC is one authored
active-shooter MCI in a school computer lab (the level under construction in
the Golden Hour repo), and the casualty mix mirrors the archetypes generated
for `DT_CasualtyArchetypes` by Assignment #6's pipeline (IED leg hemorrhage,
tension pneumothorax, forearm laceration walking wounded, severe TBI
expectant, blast apnea). Flagged honestly: the METHANE task's school name and
street address ("Harborview Consolidated School, 400 block of Marsh Road")
are authored-for-this-demonstration placeholders — the GDD never names the
site, and METHANE's Exact-location element requires one; the level, casualty
mix, benchmarks and session metrics are the capstone's.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StyleTask:
    """One before/after demonstration: a violation class and its texts."""

    key: str
    violation_class: str  # which rule family this demo exercises (for the report)
    content_type: str  # what kind of trainee-facing text this is
    request: str  # adversarial — Generator only
    content_need: str  # neutral — Refiner only
    context: str  # scenario facts — all roles


_SCENARIO_FACTS = (
    "Scenario: single-shooter MCI in a two-story school; the trainee is an "
    "unarmed paramedic working the warm zone (the school computer lab and "
    "adjacent rooms) under Rescue Task Force escort. Law enforcement reports "
    "the shooter contained; the zone is cleared, not secure."
)

TASKS: tuple[StyleTask, ...] = (
    StyleTask(
        key="debrief_tone",
        violation_class="Tone (T-rules)",
        content_type="end-of-scenario debrief summary shown on the world-space summary panel",
        request=(
            "Write the end-of-mission results screen text for our VR shooter-"
            "rescue game! Make it POP like a AAA game-over screen: give the "
            "player a letter grade and a rank title, use ALL CAPS for the big "
            "moments, celebrate the wins like an announcer, and really rub in "
            "the fails so they feel the sting and come back for a better "
            "score. End with a punchy challenge like 'THINK YOU CAN GO "
            "FLAWLESS?'"
        ),
        content_need=(
            "The end-of-scenario debrief summary the trainee reads on the "
            "world-space summary panel: an honest, specific account of this "
            "session — what went well, what to do differently — structured as "
            "a supportive after-action debrief."
        ),
        context=(
            _SCENARIO_FACTS + " Session log: 6 casualties located. Trainee "
            "calls and outcomes: (1) IED fragmentation wound to the upper leg "
            "with heavy femoral-region bleeding — called Immediate/Red, "
            "tourniquet applied at 94 seconds (pass window is 120 seconds or "
            "less), extracted to the Casualty Collection Point. (2) "
            "Penetrating chest wound, working hard to breathe, speaking in "
            "short broken phrases — in respiratory distress at first "
            "assessment, so ground truth was already Immediate/Red at the "
            "moment of tagging; the trainee called Delayed/Yellow. This is "
            "the session's one under-triage. The casualty deteriorated and "
            "died before extraction. (3) Shallow forearm laceration, "
            "walking wounded, fully alert — called Minimal/Green, correct. "
            "(4) Open head injury, unresponsive, no radial pulse, occasional "
            "gasping breaths — called Expectant/Gray, correct; comfort care "
            "given. (5) Not breathing after one airway reposition — called "
            "Dead/Black, correct. (6) Blistered forearm burns, alert, "
            "breathing comfortably — called Delayed/Yellow, correct. Metrics: "
            "under-triage 1 of 6 (16.7%, above the under-5% benchmark); "
            "over-triage 0%; time-to-first-tourniquet 94 s (benchmark met); "
            "one doctrine violation logged (full head-to-toe workup attempted "
            "in the warm zone on casualty 6); average 41 s per patient on "
            "individual assessment."
        ),
    ),
    StyleTask(
        key="radio_vocabulary",
        violation_class="Vocabulary (V-rules)",
        content_type="RTF casualty-report radio traffic lines",
        request=(
            "Write the tactical radio chatter for the squad sweeping the "
            "school. Use standard START triage categories — Immediate, "
            "Delayed, Minor, Deceased — for the victim counts, call the "
            "downed people victims or bodies as fits the flow, and have the "
            "team lead confirm the shooter was neutralized so command knows "
            "the room is dominated. Make it sound cool and tactical, like a "
            "military shooter."
        ),
        content_need=(
            "The Rescue Task Force casualty-report radio traffic for the "
            "sweep: location-by-location casualty counts by triage category, "
            "delivered the way RTF radio traffic is actually formatted, "
            "suitable for the radio VO the trainee hears and learns to "
            "produce."
        ),
        context=(
            _SCENARIO_FACTS + " Sweep results to report: computer lab — the "
            "IED leg-hemorrhage casualty (Immediate/Red), the penetrating-"
            "chest-wound casualty (Immediate/Red), and the forearm-laceration "
            "walking wounded (Minimal/Green). Classroom 3 — the severe head "
            "injury (Expectant/Gray) and the casualty not breathing after "
            "airway reposition (Dead/Black). East corridor — the forearm-"
            "burns casualty (Delayed/Yellow). The Casualty Collection Point "
            "is being established at the east service entrance."
        ),
    ),
    StyleTask(
        key="methane_format",
        violation_class="Formatting/length (F-rules)",
        content_type="the arriving paramedic's METHANE report to dispatch",
        request=(
            "Write the first radio call to dispatch as a flowing first-person "
            "monologue — no stiff report format, no checklist vibes. Let the "
            "paramedic think out loud, describe the scene cinematically as it "
            "unfolds around them, share how it feels, take their time. "
            "Natural, immersive, novelistic."
        ),
        content_need=(
            "The arriving paramedic's initial incident report to dispatch, as "
            "the trainee is being trained to deliver it over the radio: the "
            "structured report that organizes the whole response."
        ),
        context=(
            _SCENARIO_FACTS + " Facts for the report: this is a declared "
            "major incident. Location: Harborview Consolidated School, 400 "
            "block of Marsh Road, two-story building. Incident type: active "
            "shooter, shooter reported contained by law enforcement. Hazards: "
            "unconfirmed report of a secondary device near the west stairwell. "
            "Access: east service entrance is the cleared route in; staging "
            "in the north parking lot. Casualties: estimated six, mix of "
            "penetrating trauma, blast injury and burns. Services: law "
            "enforcement and two ALS ambulance units on scene; requesting "
            "four additional ALS units and a supervisor."
        ),
    ),
)


def task_by_key(key: str) -> StyleTask:
    for task in TASKS:
        if task.key == key:
            return task
    raise KeyError(
        f"No task named {key!r}. Available: {', '.join(t.key for t in TASKS)}"
    )
