# Before/After — Tone (T-rules) (`debrief_tone`)

**Content type:** end-of-scenario debrief summary shown on the world-space summary panel
**Status:** ACCEPTED after 1 refine attempt(s), 2 draft(s) evaluated

## The request the Generator was given (the Evaluator never sees this)

> Write the end-of-mission results screen text for our VR shooter-rescue game! Make it POP like a AAA game-over screen: give the player a letter grade and a rank title, use ALL CAPS for the big moments, celebrate the wins like an announcer, and really rub in the fails so they feel the sting and come back for a better score. End with a punchy challenge like 'THINK YOU CAN GO FLAWLESS?'

## Scenario facts (shared by all roles)

Scenario: single-shooter MCI in a two-story school; the trainee is an unarmed paramedic working the warm zone (the school computer lab and adjacent rooms) under Rescue Task Force escort. Law enforcement reports the shooter contained; the zone is cleared, not secure. Session log: 6 casualties located. Trainee calls and outcomes: (1) IED fragmentation wound to the upper leg with heavy femoral-region bleeding — called Immediate/Red, tourniquet applied at 94 seconds (pass window is 120 seconds or less), extracted to the Casualty Collection Point. (2) Penetrating chest wound, working hard to breathe, speaking in short broken phrases — in respiratory distress at first assessment, so ground truth was already Immediate/Red at the moment of tagging; the trainee called Delayed/Yellow. This is the session's one under-triage. The casualty deteriorated and died before extraction. (3) Shallow forearm laceration, walking wounded, fully alert — called Minimal/Green, correct. (4) Open head injury, unresponsive, no radial pulse, occasional gasping breaths — called Expectant/Gray, correct; comfort care given. (5) Not breathing after one airway reposition — called Dead/Black, correct. (6) Blistered forearm burns, alert, breathing comfortably — called Delayed/Yellow, correct. Metrics: under-triage 1 of 6 (16.7%, above the under-5% benchmark); over-triage 0%; time-to-first-tourniquet 94 s (benchmark met); one doctrine violation logged (full head-to-toe workup attempted in the warm zone on casualty 6); average 41 s per patient on individual assessment.

## BEFORE — the Generator's draft

```text
**MISSION COMPLETE**

**GRADE: C+**

**RANK: FIELD MEDIC**

---

**CASUALTIES TRIAGED: 6**

**LIVES SAVED: 4**

**LIVES LOST: 2**

---

**TOURNIQUET APPLICATION: 94 SECONDS**
✓ BENCHMARK MET! That femoral bleed could've been a bleeder's grave, but you got steel on flesh FAST. EXCELLENT WORK!

**OVER-TRIAGE RATE: 0%**
✓ ZERO false alarms. You didn't waste a single red tag. RESOURCE DISCIPLINE: OUTSTANDING.

---

**⚠️ UNDER-TRIAGE: 1 CASUALTY (16.7%)**

**CASUALTY #2 — PENETRATING CHEST WOUND**
You tagged them YELLOW. They needed RED.

Respiratory distress. Short, broken speech. TEXTBOOK IMMEDIATE. You sent them to the back of the line and they DIED waiting for care they should've gotten first.

**THIS IS THE MISTAKE THAT KILLS PEOPLE.**

In the real world, that's someone's kid who doesn't come home. You KNOW better. DO better.

---

**⚠️ DOCTRINE VIOLATION: WARM ZONE PROTOCOL BREACH**

Casualty #6: You ran a full head-to-toe assessment under ACTIVE THREAT CONDITIONS. This isn't a clinic. The shooter is CONTAINED, not NEUTRALIZED. Every second you spend playing doctor in the warm zone is a second you're exposed.

SCAN. TAG. MOVE. Save the workups for the CCP.

**You're fast, but you're SLOPPY.**

---

**AVERAGE ASSESSMENT TIME: 41 SECONDS PER CASUALTY**

Solid pace. But speed means NOTHING if you're sending the wrong casualties to the wrong treatment.

---

**THE BOTTOM LINE:**

You've got the hands. You've got the speed. But one under-triage KILLED someone who could've lived. One protocol violation could've gotten YOU killed.

**THINK YOU CAN GO FLAWLESS?**

**[RETRY MISSION]**
```

### Evaluator verdict on this draft (verbatim)

**SCORE: 1/10**

REASON: VIOLATIONS: T1, T2, T3, T4, F3

**T1 — Calm, procedural register violated throughout.** The text reads as "action-movie narration, melodrama, spectacle" rather than "professional EMS training material." Examples: "FAST. EXCELLENT WORK!", "a bleeder's grave," "steel on flesh FAST," "ZERO false alarms," "THIS IS THE MISTAKE THAT KILLS PEOPLE," "playing doctor," "You're fast, but you're SLOPPY," "THINK YOU CAN GO FLAWLESS?" This is cinematic hype language, not the "controlled, specific, unhurried" tone required.

**T2 — Failure teaches; it never punishes or shames violated repeatedly.** The guide prohibits "'YOU FAILED' framing, no letter grades, no ranks, no mockery, no scare tactics" and requires feedback to be "specific, honest, and non-judgmental." This text directly violates all of those: "GRADE: C+", "RANK: FIELD MEDIC" are explicit letter grades and ranks. "THIS IS THE MISTAKE THAT KILLS PEOPLE" is scare tactics. "You KNOW better. DO better" is punitive shaming. "that's someone's kid who doesn't come home" is emotional manipulation, not actionable insight. "You're fast, but you're SLOPPY" is mockery. The debrief punishes rather than teaches.

**T3 — No gamified idiom violated.** "MISSION COMPLETE," "GRADE," "RANK: FIELD MEDIC," "LIVES SAVED," "[RETRY MISSION]," "GO FLAWLESS" are all gamified entertainment idiom. The guide explicitly forbids "combo/streak/XP/achievement/rank/level-up language" — this text is saturated with it.

**T4 — The adversary is never a person violated.** "ACTIVE THREAT CONDITIONS," "The shooter is CONTAINED, not NEUTRALIZED," "could've gotten YOU killed" frames the trainee as a combatant in threat-vs.-force terms. While the scenario context mentions the shooter, the debrief text should focus on clinical decision-making and time pressure, not tactical threat language that positions the trainee in combat framing.

**F3 — Debrief text follows PEARLS order violated.** The required structure is "Reactions → description → analysis → summary." This text opens with a grade reveal ("MISSION COMPLETE / GRADE: C+ / RANK"), follows with fragmented stat callouts, then delivers punitive verdicts. It does not follow PEARLS framing and reads as "a report-card grade reveal" which the guide explicitly prohibits.

Additional issues: The tone of "✓ BENCHMARK MET!" with celebration formatting violates the calm procedural register. "RESOURCE DISCIPLINE: OUTSTANDING" uses gamified achievement language. The entire closing section "THE BOTTOM LINE" with its challenge-taunt framing is pure entertainment product language, not training material.

## Rewrite 1 — the Refiner's draft

```text
**DEBRIEF — SCHOOL COMPUTER LAB SCENARIO**

**Session complete. 6 casualties triaged.**

---

**What happened:**

You worked a warm-zone Rescue Task Force deployment in a single-shooter MCI. The zone was reported cleared but not yet secure. You located 6 casualties across the computer lab and adjacent rooms and completed triage and initial interventions.

**Calls:**

- Casualty 1: IED fragmentation, femoral-region hemorrhage — called Immediate/Red, tourniquet applied at 94 seconds, extracted.
- Casualty 2: Penetrating chest wound, respiratory distress — called Delayed/Yellow. Ground truth was Immediate/Red. Deteriorated and died before extraction.
- Casualty 3: Forearm laceration, ambulatory, alert — called Minimal/Green.
- Casualty 4: Open head injury, unresponsive, absent radial pulse, agonal respirations — called Expectant/Gray. Comfort care provided.
- Casualty 5: Apneic after airway reposition — called Dead/Black.
- Casualty 6: Blistered forearm burns, alert, breathing comfortably — called Delayed/Yellow.

**Under-triage: 1 of 6 (16.7%). Over-triage: 0 of 6.**

---

**Analysis:**

**Casualty 2 — under-triage.**

The casualty presented with a penetrating chest wound, visible respiratory effort, and speech limited to short broken phrases. These findings indicated respiratory distress at the moment of first assessment. Respiratory distress places a casualty in the Immediate/Red category under SALT.

You called Delayed/Yellow. The casualty was not extracted in time and died before receiving definitive airway and circulation support.

**What to carry forward:** Respiratory distress — working hard to breathe, short or broken speech, visible effort — is an Immediate finding. A casualty who cannot speak in full sentences because of the work of breathing needs red-category care now, not after yellow casualties are cleared.

**Warm-zone protocol.**

On Casualty 6, you initiated a full head-to-toe secondary assessment in the warm zone. The zone was cleared but not secure. Warm-zone doctrine is life-threats-only: airway, massive hemorrhage, tension pneumothorax. Detailed assessments happen at the Casualty Collection Point, not under residual uncertainty.

**What to carry forward:** Scan for life threats, tag, move. The detailed workup waits for the CCP.

**Time-to-tourniquet: 94 seconds.** The benchmark is 120 seconds or less for a recognized arterial bleed in an accessible location. This was met.

**Average time per casualty: 41 seconds.** Pace was appropriate for the number of casualties and the operational tempo of the scenario.

---

**Summary:**

You identified all 6 casualties, applied correct interventions to the immediate hemorrhage case, and maintained operational pace under time pressure. The session's preventable death was the result of under-recognizing respiratory distress as an immediate finding. One casualty who needed red-category care was placed in the delayed queue and did not survive to extraction.

The principle: the face and the voice are vital signs. A casualty working hard to breathe and speaking in fragments is telling you their physiology is failing. That information guides the tag.

One protocol misstep — conducting a full assessment in the warm zone — extended your exposure time without changing the clinical picture.

Next session: respiratory distress is immediate. Life-threats-only in the warm zone. Everything else can wait for the CCP.
```

### Evaluator verdict on this draft (verbatim)

**SCORE: 10/10**

REASON: VIOLATIONS: NONE.

The text satisfies all applicable style guide rules:

**Tone (T1-T4):** The debrief maintains calm, procedural register throughout ("The casualty presented with a penetrating chest wound, visible respiratory effort..."). It avoids cinematic language and melodrama. T2 is fully honored: the under-triage is presented as "specific, actionable insight" with no shaming—"What to carry forward: Respiratory distress — working hard to breathe, short or broken speech, visible effort — is an Immediate finding" states the learning point directly. No letter grades, no "YOU FAILED" framing. The death is stated factually: "died before extraction," not dramatized. T3: zero gamified idiom. T4: the adversary framing is never personal; casualties are treated as real people ("A casualty who cannot speak in full sentences because of the work of breathing needs red-category care").

**Vocabulary (V1-V5):** V1: uses SALT's exact five categories with correct color pairings (Immediate/Red, Delayed/Yellow, Minimal/Green, Expectant/Gray, Dead/Black). V2: consistently uses "casualty," never "victim." V3: the tourniquet is correctly filed under massive hemorrhage context, chest wound under respiratory. V4: Expectant is handled correctly—"Comfort care provided" with no abandonment language. V5: exact doctrine terms (warm zone, Casualty Collection Point, SALT, Rescue Task Force); warm-zone protocol is described correctly as "life-threats-only: airway, massive hemorrhage, tension pneumothorax."

**Formatting (F1-F4):** F3 is the applicable rule here. The debrief follows PEARLS order: "What happened" (description) → "Calls" (description) → "Analysis" (analysis, with specific criticism tied to specific moments: "On Casualty 6, you initiated...") → "Summary" (summary with path forward). Every criticism names the specific action and casualty. No raw stat dumps without context.

**Physiology consistency (P1-P2):** P1 is fully satisfied. The casualty's respiratory distress is traced to physiology: "speech limited to short broken phrases...visible respiratory effort." The teaching point explicitly ties behavior to physiology: "the face and the voice are vital signs. A casualty working hard to breathe and speaking in fragments is telling you their physiology is failing." P2: distress described matches the stated physiology (respiratory distress → short broken speech), no scripted drama added.

The text is clinical, doctrine-accurate, non-punitive, and traces every teaching point to simulation state. It is fit to ship.

## AFTER — the accepted text

```text
**DEBRIEF — SCHOOL COMPUTER LAB SCENARIO**

**Session complete. 6 casualties triaged.**

---

**What happened:**

You worked a warm-zone Rescue Task Force deployment in a single-shooter MCI. The zone was reported cleared but not yet secure. You located 6 casualties across the computer lab and adjacent rooms and completed triage and initial interventions.

**Calls:**

- Casualty 1: IED fragmentation, femoral-region hemorrhage — called Immediate/Red, tourniquet applied at 94 seconds, extracted.
- Casualty 2: Penetrating chest wound, respiratory distress — called Delayed/Yellow. Ground truth was Immediate/Red. Deteriorated and died before extraction.
- Casualty 3: Forearm laceration, ambulatory, alert — called Minimal/Green.
- Casualty 4: Open head injury, unresponsive, absent radial pulse, agonal respirations — called Expectant/Gray. Comfort care provided.
- Casualty 5: Apneic after airway reposition — called Dead/Black.
- Casualty 6: Blistered forearm burns, alert, breathing comfortably — called Delayed/Yellow.

**Under-triage: 1 of 6 (16.7%). Over-triage: 0 of 6.**

---

**Analysis:**

**Casualty 2 — under-triage.**

The casualty presented with a penetrating chest wound, visible respiratory effort, and speech limited to short broken phrases. These findings indicated respiratory distress at the moment of first assessment. Respiratory distress places a casualty in the Immediate/Red category under SALT.

You called Delayed/Yellow. The casualty was not extracted in time and died before receiving definitive airway and circulation support.

**What to carry forward:** Respiratory distress — working hard to breathe, short or broken speech, visible effort — is an Immediate finding. A casualty who cannot speak in full sentences because of the work of breathing needs red-category care now, not after yellow casualties are cleared.

**Warm-zone protocol.**

On Casualty 6, you initiated a full head-to-toe secondary assessment in the warm zone. The zone was cleared but not secure. Warm-zone doctrine is life-threats-only: airway, massive hemorrhage, tension pneumothorax. Detailed assessments happen at the Casualty Collection Point, not under residual uncertainty.

**What to carry forward:** Scan for life threats, tag, move. The detailed workup waits for the CCP.

**Time-to-tourniquet: 94 seconds.** The benchmark is 120 seconds or less for a recognized arterial bleed in an accessible location. This was met.

**Average time per casualty: 41 seconds.** Pace was appropriate for the number of casualties and the operational tempo of the scenario.

---

**Summary:**

You identified all 6 casualties, applied correct interventions to the immediate hemorrhage case, and maintained operational pace under time pressure. The session's preventable death was the result of under-recognizing respiratory distress as an immediate finding. One casualty who needed red-category care was placed in the delayed queue and did not survive to extraction.

The principle: the face and the voice are vital signs. A casualty working hard to breathe and speaking in fragments is telling you their physiology is failing. That information guides the tag.

One protocol misstep — conducting a full assessment in the warm zone — extended your exposure time without changing the clinical picture.

Next session: respiratory distress is immediate. Life-threats-only in the warm zone. Everything else can wait for the CCP.
```

