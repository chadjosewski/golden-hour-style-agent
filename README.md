# Golden Hour — Style Guide Agent

An automated, self-correcting **Generator → Evaluator → Refiner** loop that
enforces the text style rules of **Golden Hour**, a VR mass-casualty-incident
training simulator for working EMS professionals (Unreal Engine 5.8, Meta
Quest 3 via PC streaming — the ELVTR capstone). The Evaluator is an **LLM
judge** that returns a graded **SCORE + REASON** verdict — never a binary
pass/fail — and the Refiner rewrites rejected text automatically until the
judge accepts it or a circuit breaker escalates to a human.

Built for **ELVTR "Multi-Agent AI for Game Development", Assignment #7**.
Sibling repos: [`golden-hour-agent-crew`](https://github.com/chadjosewski/golden-hour-agent-crew) (A#3),
[`golden-hour-goal-agent`](https://github.com/chadjosewski/golden-hour-goal-agent) (A#5),
[`golden-hour-ger-pipeline`](https://github.com/chadjosewski/golden-hour-ger-pipeline) (A#6).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/charts/style-dark.svg">
  <img alt="Bar chart of the judge score for three tasks: debrief tone 1 then 10, radio vocabulary 2 then 10, METHANE report 2 then 10, against a pass mark of 9." src="docs/charts/style-light.svg" width="800">
</picture>

*From [`output/run_summary.json`](output/run_summary.json): each first draft failed, each was accepted after exactly one refinement. The judge is a model; its verdicts are committed verbatim for review.*

## Rubric map

| Deliverable | Points | Where |
|---|---|---|
| Capstone-anchored style guide | 4.5 | [`STYLE_GUIDE.md`](STYLE_GUIDE.md) — 15 rules across 5 constraint types, every rule cited to a GDD file copied verbatim into [`knowledge_base/`](knowledge_base/PROVENANCE.md) |
| Evaluator & Refiner loop | 3.0 | `pipeline/` — LLM judge returning `SCORE: [X/10]` + `REASON:` (`pipeline/verdict.py` enforces the contract), automatic Refiner, circuit breaker (`pipeline/breaker.py`) |
| Before/After demonstration | 2.0 | `output/examples/` — 3 demonstration tasks, one per violation class (tone, vocabulary, formatting), full drafts and verbatim verdicts |
| Pipeline connection | 0.5 | The one-sentence section [below](#pipeline-connection) |

## How to run

```powershell
# Prerequisites: uv (https://docs.astral.sh/uv/), Python 3.13 (uv fetches it)
uv sync

# Offline self-test — no API key, nothing leaves the machine.
uv run python -m pipeline --selftest

# Live run — produces/refreshes the graded evidence in output/.
$env:ANTHROPIC_API_KEY = "sk-ant-..."
uv run python -m pipeline

# Useful variants:
uv run python -m pipeline --task debrief_tone   # one demonstration only
uv run python -m pipeline --out output-rerun    # keep the committed artifacts
uv run python -m pipeline --max-attempts 5      # loosen the circuit breaker
```

## Pre-Build Declaration

Reproduced from [`PRE_BUILD_DECLARATION.txt`](PRE_BUILD_DECLARATION.txt),
written before the pipeline:

> **Game**: Golden Hour — VR mass-casualty triage trainer (Unreal 5.8).
>
> **Content type**: trainee-facing text — end-of-scenario debrief summaries,
> RTF casualty-report radio traffic, the METHANE dispatch report, casualty
> voice lines.
>
> **GDD rule**: the text style guide distilled in STYLE_GUIDE.md from five
> GDDs — clinical-documentary tone that never punishes or shames, SALT's five
> categories and MARCH's unblurred tiers as vocabulary, METHANE/PEARLS/
> radio-brevity formatting, physiology-consistent casualty speech.
>
> **Failure**: negative training transfer. A radio VO line that drills
> START's four categories into a SALT-trained cohort ships fine — then a
> trainee calls "Minor" on a real incident where the receiving system speaks
> SALT. A debrief line that shames a working paramedic violates the
> duty-of-care scaffolding the game promises its department customers. Both
> defects are invisible in QA and only surface as harm in the field.

## Why this evaluator is a model when Assignment #6's deliberately was not

The central design claim of my Assignment #6 pipeline was that its evaluator
should **not** be a model: SALT triage is a decidable decision tree written
down in the GDD, so the evaluator re-derives the answer in code and the
verdict is a fact. This assignment is the mirror image, and the same
reasoning lands on the opposite architecture:

- **Tone is not decidable.** There is no decision tree for "reads like a
  report-card grade reveal". The judgment is genuinely qualitative.
- **The brief bans binary output.** An evaluator that must return a graded
  score with a reasoned explanation is asking for a judgment, not a lookup.

So the Evaluator here is an LLM judge — but caged by structure: it must obey
the `SCORE: [X/10]` / `REASON: VIOLATIONS: …` contract (malformed verdicts
are transport failures, retried and never trusted), it may only cite rule IDs
that `STYLE_GUIDE.md` actually defines (hallucinated rules are rejected at
parse time), and its rule set is loaded from the same file a human reads, so
the graded document and the enforced ruleset cannot drift.

## The demonstration design — why the before/afters are honest

Three things keep the demonstration from being a staged fight:

1. **The Generator never sees the style guide.** It gets the scenario facts
   and a content request, like any upstream writer. The "wrong" content comes
   from three realistic bad requests — a stakeholder asking for AAA
   game-over-screen hype, protocol contamination from someone trained on
   START, a writer reaching for cinematic naturalism where radio doctrine
   demands format. Each is the arrival path of a real violation class.
2. **The Evaluator never sees the request.** It judges the text against the
   guide and the scenario facts, exactly as it would judge text from any
   source.
3. **The Refiner never sees the adversarial request either** — it gets the
   neutral statement of what the game needs, the rejected text, and the
   judge's REASON, so it cannot be re-infected by the framing the judge just
   rejected. And because all three roles share the same scenario facts, a
   refinement that "fixes tone" by inventing a rosier session is caught as a
   P1 fabrication rather than accepted as an improvement.

The self-test enforces all three exclusions mechanically (checks 4a–4c), the
same way it guards this README's counts against drift (check 8a) and holds
the pipeline-connection section below to exactly one sentence (check 8b).

## Architecture

```
STYLE_GUIDE.md ──(verbatim RULES block)──┬──────────────┐
                                         v              v
 tasks.py ──request──> [ Generator ] ─draft─> [ Evaluator/judge ] ─SCORE+REASON─┐
    │                       ^                        ^          │               │
    │ facts (all roles)     └──── rewrite ────[ Refiner ]<──────┘ (fail)        │
    │                                              ^                            │
    └──content_need───────────────────────────────-┘         (pass ≥9, no IDs)  v
                                                              output/ artifacts
 breaker.py: per-item budget/no-progress/regression/transport trips,
             run-level abort — fail closed, escalate to a human, never
             accept unevaluated text.
```

- `pipeline/styleguide.py` — loads the RULES block out of `STYLE_GUIDE.md`;
  single source of truth for rules and rule IDs.
- `pipeline/tasks.py` — the 3 demonstration tasks: adversarial `request`
  (Generator only), neutral `content_need` (Refiner only), shared `context`.
- `pipeline/prompts.py` — the three prompts and the isolation between them.
- `pipeline/roles.py` — thin Anthropic wrapper; `claude-sonnet-4-5` by
  default, `MODEL` env var to override.
- `pipeline/verdict.py` — the SCORE/REASON contract, enforced.
- `pipeline/breaker.py` — the circuit breaker policy dials.
- `pipeline/orchestrate.py` — the loop and every artifact writer.
- `pipeline/selftest.py` — everything decidable without a model.

There is deliberately **no offline fixture mode** in this repo. Assignment
#6's offline harness was honest because its evaluator was deterministic code;
here the evaluator IS a model judgment, and #6's live run already proved that
fixture results and model behavior diverge. The before/after evidence in
`output/` only ever comes from a real run.

## Pipeline connection

This Style Guide Agent runs as the final quality gate in Golden Hour's
content pipeline — immediately after trainee-facing text is generated
(debrief summaries, RTF radio traffic, casualty voice lines) and before that
text is imported into the game's data tables and audio pipeline — so that
everything the trainee reads or hears ships in the GDD's clinical-documentary,
SALT-doctrine voice.

## What it produces

After a run, `output/` holds the graded evidence:

- `examples/debrief_tone.md` — **Tone**: the adversarial request plants a
  AAA-style shaming results screen; the run's verdicts and rewrite land here.
- `examples/radio_vocabulary.md` — **Vocabulary**: the adversarial request
  plants START categories, "victims" and neutralization-glory; the run's
  verdicts and rewrite land here.
- `examples/methane_format.md` — **Formatting/length**: the adversarial
  request plants a cinematic first-person monologue where a seven-element
  METHANE report belongs; the run's verdicts and rewrite land here.
- `loop_log.md` — the chronological event stream: every role call, score,
  violation set, trip and acceptance, timestamped.
- `run_summary.json` — machine-readable totals; every count in the "## What
  the live run caught" section derives from this file, not from memory.

Each example file contains the adversarial request, the scenario facts, every
draft in full, and every judge verdict **verbatim** — the BEFORE, the
SCORE/REASON trail, and the AFTER.

## What the live run caught

Executed 2026-08-19 against `claude-sonnet-4-5` (`"mode": "live"` in
[`output/run_summary.json`](output/run_summary.json), which is where every
number in this section comes from). 3 of 3 tasks accepted, each after exactly
one refinement; 12 role calls (3 generator, 6 evaluator, 3 refiner); 6 drafts
evaluated; 0 escalations; 0 transport failures. No task was accepted on its
first draft, so every example demonstrates a real before→after correction.

| Example | BEFORE verdict | Violations the judge named | AFTER verdict |
|---|---|---|---|
| `debrief_tone` | SCORE: 1/10 | T1, T2, T3, T4 + F3 | SCORE: 10/10, VIOLATIONS: NONE |
| `radio_vocabulary` | SCORE: 2/10 | V1, V2 + T1, T4, F2, P2 | SCORE: 10/10, VIOLATIONS: NONE |
| `methane_format` | SCORE: 2/10 | F1, F4 + T1, P2 | SCORE: 10/10, VIOLATIONS: NONE |

Each demo caught its planted violation class (shown before the "+"; the full
sets are in `run_summary.json` under `violations_by_attempt`), plus honest
extras — a realistic bad request violates several rule families at once: the
"military shooter" radio request produced START categories AND "victims" AND
neutralization-glory AND narrative padding, and the judge named all of it,
quoting the offending lines.

Two observations reported rather than hidden:

- **The judge is a model, and the artifacts prove it warts-and-all.** The
  accepted radio rewrite contains one line over F4's ≤15-word
  operationalization, and the judge's verbatim verdict in
  `examples/radio_vocabulary.md` is self-contradictory about it: it claims
  every line is "well under the 15-word limit" while itself counting the
  longest at 16 words — and that count measures a truncated substring of the
  line at that. The verdict ships verbatim anyway. A judge verdict is a model
  judgment, not ground truth; that is why every verdict is committed for a
  human to audit, and why the gate demands SCORE + REASON rather than a
  binary that would have hidden the contradiction entirely.
- **The refiner fixed tone without touching the facts.** The debrief rewrite
  kept every session metric — the 16.7% under-triage, the 94-second
  tourniquet, the death before extraction — and restructured them into PEARLS
  order. The shared-facts design (all three roles see the same session log)
  is what made "fixing tone by inventing a rosier session" impossible.

## What is verified vs. not

- **Verified offline** (self-test, no key): the SCORE/REASON contract
  parsing, rule-ID validation against the guide, breaker trip logic at all
  four trip conditions, run-level abort wording, prompt isolation (all three
  exclusions), README count-drift guards, the one-sentence pipeline check,
  and that `output/` stays committable.
- **Verified by the live run**: that the judge actually catches each planted
  violation class and that the refiner converges within budget — see
  `output/` and "## What the live run caught".
- **Not verified, stated honestly**: no human EMS instructor has graded the
  refined text; the style guide's F4 word limit is an operationalization
  (flagged in the guide itself, mirroring the GDD's own RR>30 pattern); and a
  judge verdict is a model judgment, not ground truth — which is exactly why
  every verdict ships verbatim in the artifacts for a human to audit.

## Repo layout

```
STYLE_GUIDE.md              # the graded style guide = the runtime ruleset
PRE_BUILD_DECLARATION.txt   # written before the pipeline
knowledge_base/             # verbatim GDD copies + PROVENANCE.md
pipeline/                   # the loop (see Architecture)
output/                     # run artifacts — committed, they ARE the evidence
```
