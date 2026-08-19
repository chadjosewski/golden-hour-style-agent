# Incident Command & Comms

> **Status**: Draft
> **Author**: game-designer
> **Last Updated**: 2026-07-15
> **Last Verified**: 2026-07-15
> **Implements Pillar**: Pillar 3 (Doctrine, not heroics)

## Summary

The **METHANE** radio report structure and **Casualty Collection Point
(CCP)** designation/communication loop, plus recurring RTF radio traffic
(victim counts/conditions by location). This system turns "calling it in"
into a scored, doctrine-real communication skill rather than incidental
flavor dialogue. **This system is Vertical Slice tier, not MVP** — the POC's
core loop (locate, sort, treat, tag, extract, score) closes without it;
METHANE/radio-report scoring is deferred past the POC to the Vertical Slice
milestone (see `systems-index.md` Priority Tiers).

> **Quick reference** — Layer: `Feature` · Priority: `Vertical Slice` · Key deps: `Voice Command System, Scene & Zone Director, Triage System`

## Overview

Real MCI response depends as much on organized communication as on hands-on
care — a scene commander and incoming units need a clear, structured picture
of what's happening. This system gives the trainee that responsibility: a
correctly structured radio report is itself a scored, life-saving action.

Key facts driving this design:
- **METHANE** report structure (JESIP standard, increasingly adopted in US MCI training): Major incident declared, Exact location, Type of incident, Hazards present/suspected, Access/egress routes, Number and type of casualties, Emergency services present/required.
- The **Casualty Collection Point (CCP)** is a designated warm-zone (or edge-of-warm) location where casualties are assembled, secondarily triaged, and staged for transport — established by RTF/LE, linked onward to transport via an Ambulance Exchange Point (not itself simulated in the POC beyond CCP staging).
- RTF radio traffic follows a recognizable pattern: victim counts/conditions by location ("room 12, three red, one black") — a recurring communication beat the trainee should be trained to produce, not just receive.
- Runtime Text To Speech (Georgy Dev suite) is a fast-track candidate per product-owner direction (2026-07-16) for AI dispatch/RTF radio voice lines when this system is built — offline, 2800+ voices across 51 languages — consistent with the project's third-party acceleration strategy (see `game-concept.md` Technical Considerations); ratified by a Phase-3 ADR after a feasibility spike, same as the other named candidates.

## Player Fantasy

Calling in a clear, structured report is as much a life-saving action as any
hands-on intervention — your voice organizes the whole response around you.

## Detailed Design

### Core Rules

[To be designed] — the METHANE structure and CCP designation described above are the seed

### States and Transitions

[To be designed]

### Interactions with Other Systems

[To be designed]

## Formulas

[To be designed]

## Edge Cases

| Scenario | Expected Behavior | Rationale |
|----------|------------------|-----------|
| [To be designed] | | |

## Dependencies

| System | Direction | Nature of Dependency |
|--------|-----------|---------------------|
| Voice Command System | This depends on Voice Command System | METHANE report and radio traffic are voice-driven |
| Scene & Zone Director | This depends on Scene & Zone Director | Report content references current zone/threat state |
| Triage System | This depends on Triage System | Casualty count/type reporting references live triage categories |
| Scoring & Debrief | Scoring & Debrief depends on this | METHANE completeness is a scored metric |

## Tuning Knobs

| Parameter | Current Value | Safe Range | Effect of Increase | Effect of Decrease |
|-----------|--------------|------------|-------------------|-------------------|
| [To be designed] | | | | |

## Visual/Audio Requirements

| Event | Visual Feedback | Audio Feedback | Priority |
|-------|----------------|---------------|----------|
| METHANE report delivered | World-space checklist indicator showing which elements were included | Radio acknowledgment response | High |

## Game Feel

### Feel Reference

[To be designed]

### Input Responsiveness

[To be designed]

### Animation Feel Targets

[To be designed]

### Impact Moments

[To be designed]

### Weight and Responsiveness Profile

[To be designed]

### Feel Acceptance Criteria

- [ ] [To be designed]

## UI Requirements

| Information | Display Location | Update Frequency | Condition |
|-------------|-----------------|-----------------|-----------|
| CCP location marker | World-space, once designated | Once, on designation | Active for remainder of scenario |

## Cross-References

| This Document References | Target GDD | Specific Element Referenced | Nature |
|--------------------------|-----------|----------------------------|--------|
| "METHANE report is voice-driven" | `design/gdd/voice-command-system.md` | Command grammar / free-form dialogue resolution | Rule dependency |
| "Casualty count/type reporting references live triage categories" | `design/gdd/triage-system.md` | Live triage category state | Data dependency |
| "METHANE completeness is scored" | `design/gdd/scoring-and-debrief.md` | Communication scoring metric | Ownership handoff |

## Acceptance Criteria

- [ ] GIVEN the trainee delivers a radio report, WHEN it is evaluated, THEN each of the 7 METHANE elements present/absent is individually logged
- [ ] GIVEN a CCP is designated, WHEN casualties are extracted, THEN they are tracked as staged at that location
- [ ] Performance: System update completes within [X]ms — [To be designed]
- [ ] No hardcoded values in implementation — METHANE scoring weights are data-driven

## Open Questions

| Question | Owner | Deadline | Resolution |
|----------|-------|----------|-----------|
| Who designates the CCP in the POC — trainee, RTF AI, or scripted? | game-designer | Before Detailed Design is finalized | [To be designed] |
| Exact voice-report parsing tolerance (how loosely can METHANE elements be phrased and still register) | game-designer | Before Detailed Design is finalized | [To be designed] |
| Runtime Text To Speech as the AI dispatch/RTF radio-voice candidate (fast-track per product-owner direction, 2026-07-16) — feasibility spike + ratification when this system is built | unreal-specialist / technical-director | Before this system's implementation begins (Vertical Slice) | → ADR (Phase 3) — ratifies the candidate and records the exit path (e.g., pre-recorded VO lines) if the spike fails |

## Build Agents

This system is deferred with no POC build. The Authoring crew maintains this spec, with the Design-review agent crew re-reviewing it if it re-enters scope. Mapped in the compiled GDD's build-time agent plan (§12.1).
