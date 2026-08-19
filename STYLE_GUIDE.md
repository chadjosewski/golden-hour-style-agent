# Golden Hour — Text Style Guide

This is the style guide the Evaluator enforces. It is not written for this
assignment and then attached to a game — every rule below is extracted from
the Golden Hour capstone's Game Design Documents, copied verbatim into
[`knowledge_base/`](knowledge_base/PROVENANCE.md), and cited by file and
section. The pipeline embeds the Rules section of **this exact file** into the
Evaluator's and Refiner's prompts at runtime (`pipeline/styleguide.py`), so the
document a grader reads and the ruleset the judge enforces cannot drift apart.

## The game these rules belong to

**Golden Hour** is a VR mass-casualty-incident training simulator (Unreal
Engine 5.8, Meta Quest 3 via PC streaming) for working EMS professionals. The
trainee is an unarmed paramedic moving through the *warm zone* of an
active-shooter incident under Rescue Task Force (RTF) escort. They sort
casualties with **SALT** triage (voice-driven global sort — "walk to me",
"wave your arm" — then individual assessment into Immediate/Red,
Delayed/Yellow, Minimal/Green, Expectant/Gray, Dead/Black), treat life
threats in **MARCH** order (tourniquet, wound packing, chest seal, needle
decompression, airway adjuncts), and extract casualties to a **Casualty
Collection Point (CCP)**. Every casualty runs a real physiology simulation
(Pulse) — the face, the voice, and the vitals are the simulation's output,
never scripted drama. Scoring is doctrinal (under-triage <5%, over-triage
<50%, tourniquet ≤120 s) and the debrief is a supportive after-action review,
because the players are real paramedics practicing the worst day of their
career.

Trainee-facing text in this game means: end-of-scenario **debrief summaries**,
**radio traffic** (RTF casualty reports, the METHANE dispatch report),
**casualty voice lines**, and world-space UI text. These rules govern all of
it.

## The rules

<!-- RULES:BEGIN -->

### T — Tone: clinical-documentary, never cinematic *(constraint type: tone/vibe)*

- **T1 — Calm, procedural register.** Text reads like professional EMS
  training material or real radio traffic — controlled, specific, unhurried
  even when the content is urgent. Never action-movie narration, never
  melodrama, never spectacle.
  *Source:* `game-concept.md` § Inspiration and References — "the calm,
  procedural tone of professional EMS training video, deliberately avoided
  from any cinematic action-film framing"; § Visual Identity Anchor — the
  grade is "clinical-documentary realism".

- **T2 — Failure teaches; it never punishes or shames.** Debrief and feedback
  text is specific, honest, and non-judgmental. No "YOU FAILED" framing, no
  letter grades, no ranks, no mockery, no scare tactics. Every failure is
  stated as a specific, actionable insight.
  *Source:* `game-concept.md` § Pillar 4 — "Failure teaches — it never
  punishes or shames"; `scoring-and-debrief.md` § Game Feel — "specific,
  honest, non-judgmental. NOT like a report-card grade reveal or a 'you
  failed' screen."

- **T3 — No gamified idiom.** No combo/streak/XP/achievement/rank/level-up
  language anywhere in trainee-facing text. This is a training instrument for
  professionals, not an entertainment product.
  *Source:* `treatment-interventions.md` § Game Feel — "NOT gamified with
  combo meters or score popups mid-action"; `game-concept.md` § Target Player
  Profile — "Anything that reads as entertainment/spectacle rather than
  training" is a stated turn-away.

- **T4 — The adversary is never a person.** Text never frames threat
  elimination as success, never celebrates force, and never casts the trainee
  as a combatant — the trainee is an unarmed paramedic. Casualties are real
  people having the worst day of their life, never "targets", "bodies",
  "damage models", or set-dressing.
  *Source:* `triage-system.md` § Player Fantasy — "the enemy is uncertainty
  and time, not a person"; `game-concept.md` § Anti-Pillars — "NOT a shooter:
  violence is never the objective, the win condition, or the fun"; § Visual
  Identity Anchor — casualties "read as real people having the worst day of
  their life, never as damage models or set-dressing."

### V — Vocabulary: SALT/MARCH doctrine terms, exactly *(constraint type: game-specific vocabulary)*

- **V1 — SALT's five categories, by their exact names and colors.**
  Immediate/Red, Delayed/Yellow, Minimal/Green, Expectant/Gray, Dead/Black —
  five categories, always. Never START's four-category set, never "Minor",
  "Deceased", "Morgue", or "walking wounded" as a *category name*. This game
  models SALT as primary; START is an explicitly unbuilt future config
  option.
  *Source:* `triage-system.md` § Overview key facts — "SALT uses 5 categories
  (Immediate/Red, Delayed/Yellow, Minimal/Green, Expectant/Gray, Dead/Black)
  vs. START's 4"; § Summary — SALT is the primary modeled algorithm, START
  "specified as a later config option, not built in the POC".

- **V2 — "Casualty", never "victim".** The person being triaged is a
  *casualty* (a *patient* once under individual care). Every named system in
  the game carries the term: the Casualty Model, casualty archetypes, the
  Casualty Collection Point. "Victim", "target", and "body" do not appear in
  trainee-facing text.
  *Source:* the corpus convention across all five knowledge-base GDDs
  (Casualty Model, CCP, casualty archetypes, casualty voice lines). See the
  provenance note below for the one descriptive exception and why it is
  superseded.

- **V3 — MARCH tiers named correctly and never blurred.** Tourniquet
  application and wound packing + pressure dressing are **M — Massive
  hemorrhage**. Chest seal and needle decompression are **R — Respiration**.
  NPA/OPA airway adjuncts and recovery position are **A — Airway**. Text
  never files a chest seal under hemorrhage control or a tourniquet under
  breathing.
  *Source:* `treatment-interventions.md` § Core Rules — "These four MARCH
  tiers are kept distinct — M and R are never blurred under one combined
  label."

- **V4 — Expectant is never abandonment.** Gray/Expectant casualties "still
  receive comfort care" — text never writes a living casualty off, never
  frames Expectant as "beyond help, move on", and never uses dismissive
  shorthand for them.
  *Source:* `triage-system.md` § Overview key facts — "the Expectant category
  is explicitly resource-dependent and still receives comfort care, which
  matters for Pillar 4 (safe to fail — the game must never frame 'Expectant'
  as abandonment)"; § States and Transitions table, Gray row — "never
  abandoned in animation/audio framing."

- **V5 — Doctrine proper nouns, exact.** Hot/warm/cold **zone**; **RTF**
  (Rescue Task Force); **CCP** (Casualty Collection Point); **SALT**;
  **MARCH**; **METHANE**. Warm-zone care is life-threats-only — text never
  describes or encourages a full workup in the warm zone as correct practice.
  *Source:* `triage-system.md` § Core Rules 5 — "Full head-to-toe secondary
  assessment is out of scope during warm-zone triage";
  `incident-command-comms.md` § Overview (CCP, RTF, METHANE definitions).

### F — Formatting and length: doctrine formats, radio brevity *(constraint types: formatting conventions + length limits)*

- **F1 — Dispatch reports are METHANE, complete and in order.** A trainee- or
  RTF-delivered incident report contains all seven elements, in this order,
  one line each: **M**ajor incident declared, **E**xact location, **T**ype of
  incident, **H**azards present/suspected, **A**ccess/egress routes,
  **N**umber and type of casualties, **E**mergency services present/required.
  *Source:* `incident-command-comms.md` § Overview key facts — the METHANE
  structure (JESIP standard), and § Acceptance Criteria — "each of the 7
  METHANE elements present/absent is individually logged." ("one line each"
  operationalizes radio delivery — the GDD prescribes the elements and their
  order)

- **F2 — Casualty radio traffic is location + count-by-category.** RTF-style
  traffic follows the recognizable pattern "room 12, three red, one black" —
  location first, then casualty counts by SALT color. No narrative padding,
  no emotion words, no editorializing.
  *Source:* `incident-command-comms.md` § Overview key facts — "RTF radio
  traffic follows a recognizable pattern: victim counts/conditions by
  location ('room 12, three red, one black')."

- **F3 — Debrief text follows PEARLS order.** Reactions → description →
  analysis → summary. Every criticism names the specific action and moment it
  refers to and is phrased as a debrief insight — never a raw stat dump,
  never a verdict without a path to improvement.
  *Source:* `scoring-and-debrief.md` § Overview key facts — "Debrief framing
  should follow a structured model (e.g., PEARLS: reactions → description →
  analysis → summary) rather than a raw stat dump, to protect Pillar 4";
  `game-concept.md` § Pillar 4 design test — "Every failure state routes to a
  specific debrief insight."

- **F4 — Radio lines are terse.** Each radio line (each METHANE element, each
  RTF traffic call) is at most **15 words**. Radio doctrine is brevity;
  anything longer is a narrative sentence pretending to be radio traffic.
  *Source:* `incident-command-comms.md` § Overview key facts — the canonical
  traffic pattern is itself six words long ("room 12, three red, one black").
  *Provenance note (mirroring `triage-system.md`'s own RR>30 pattern):* the
  GDD prescribes the structure and the brevity norm, not a word count; ≤15
  words operationalizes it the same way `triage-system.md` § Tuning Knobs
  borrows START's quantitative RR>30 threshold to operationalize SALT's
  qualitative respiratory-distress question, and flags it the same way.

### P — Physiology consistency: the face is a vital sign, and so is the voice *(constraint type: lore/simulation consistency — the Golden Hour signature rule)*

- **P1 — Casualty speech and behavior trace to the stated physiology.** A
  casualty's words, compliance, and described behavior must be consistent
  with the physiology state given in the content brief. An unconscious
  casualty does not speak or follow commands. A casualty in severe
  respiratory distress talks in short, broken phrases rather than paragraphs
  (an operationalized illustration — the GDD prescribes the principle via the
  design tests quoted below, not this wording). A casualty who cannot hear
  or move does not comply with a spoken command —
  and that non-response *is* the clinical finding.
  *Source:* `game-concept.md` § Pillar 5 and its design test — "If a
  casualty's response to the trainee's voice cannot be traced to that
  casualty's physiological state (consciousness, hearing, mobility), it does
  not ship."

- **P2 — No scripted drama.** Distress in text is exactly what the physiology
  supports — no screaming for effect, no cinematic last words, no dramatic
  beats the simulation would contradict. If drama and physiology conflict,
  physiology wins.
  *Source:* `game-concept.md` § Pillar 1 design test — "If a scripted
  dramatic beat (e.g., a casualty screaming for effect) conflicts with what
  the physiology simulation would actually produce given that casualty's
  state, the physiology simulation wins"; § Pillar 2 design test — an
  expression that "cannot be traced back to a physiology variable … does not
  ship."

<!-- RULES:END -->

## Provenance notes

- **The "victim" phrasing in the GDD corpus (V2).** `incident-command-comms.md`
  describes real-world radio patterns with the phrase "victim
  counts/conditions by location" (the same sentence appears twice, in its
  Summary and its Overview key facts). That sentence describes how real RTF
  radio traffic sounds; it does not establish in-game vocabulary. Every named game
  element — the Casualty Model, the Casualty Collection Point, casualty
  archetypes, casualty voice lines — carries *casualty*, and this guide rules
  that corpus convention authoritative for trainee-facing text.
- **Operationalized thresholds (F4).** Where this guide needed a number the
  GDD states only as a norm, it borrowed one and flagged it — exactly the
  pattern `triage-system.md` uses for its RR>30 threshold ("borrowed here as
  a reasonable, Pulse-computable operationalization … pending acting SME
  confirmation").

## Constraint-type coverage

| Assignment requirement (≥3 distinct types) | Rules |
|---------------------------------------------|-------|
| Tone / vibe | T1, T2, T3, T4 |
| Game-specific vocabulary | V1, V2, V3, V4, V5 |
| Formatting conventions | F1, F2, F3 |
| Length limits | F4 |
| Lore/simulation consistency (capstone-specific) | P1, P2 |
