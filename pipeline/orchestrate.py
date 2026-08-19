"""The loop: generate → judge → refine → re-judge, until pass or trip.

Also the writer of everything a grader reads: one before/after report per
task (`output/examples/<key>.md`), a chronological event log
(`output/loop_log.md`), and machine-readable totals
(`output/run_summary.json`). Every score and every REASON lands in the
artifacts verbatim — the run log is the evidence, so nothing is summarized on
the way to disk.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
import json

from . import breaker
from .breaker import ItemBreakerState, RunBreaker, is_passing, should_trip
from .roles import LiveEvaluator, LiveGenerator, LiveRefiner, RoleCallError
from .styleguide import REPO_ROOT, load_rules_block, rule_ids
from .tasks import TASKS, StyleTask, task_by_key
from .verdict import Verdict, VerdictParseError

# Anchored to the repo, not CWD-relative: a run launched from another
# directory must not scatter the graded evidence outside the repo.
DEFAULT_OUTPUT_DIR = REPO_ROOT / "output"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass(frozen=True)
class AttemptRecord:
    """One evaluated draft: the text and the judge's verdict on it."""

    index: int  # 0 = the generator's draft, 1+ = refiner rewrites
    draft: str
    verdict: Verdict


@dataclass
class ItemOutcome:
    task: StyleTask
    status: str = "pending"  # "accepted" | "escalated"
    trip_reason: str = ""
    attempts: int = 0  # refine attempts made
    transport_failures: int = 0
    records: list[AttemptRecord] = field(default_factory=list)
    unevaluated_draft: str | None = None  # a draft no verdict ever landed on

    @property
    def accepted(self) -> bool:
        return self.status == "accepted"

    @property
    def before(self) -> str | None:
        if self.records:
            return self.records[0].draft
        return self.unevaluated_draft

    @property
    def after(self) -> str | None:
        return self.records[-1].draft if self.accepted and self.records else None

    @property
    def scores(self) -> list[int]:
        return [record.verdict.score for record in self.records]


@dataclass
class RunResult:
    outcomes: list[ItemOutcome] = field(default_factory=list)
    aborted: bool = False
    abort_reason: str = ""
    skipped_keys: list[str] = field(default_factory=list)
    model: str = ""
    started: str = ""
    finished: str = ""
    generator_calls: int = 0
    evaluator_calls: int = 0
    refiner_calls: int = 0

    @property
    def accepted(self) -> list[ItemOutcome]:
        return [o for o in self.outcomes if o.accepted]

    @property
    def escalated(self) -> list[ItemOutcome]:
        return [o for o in self.outcomes if o.status == "escalated"]

    @property
    def drafts_evaluated(self) -> int:
        return sum(len(o.records) for o in self.outcomes)


class _ItemEscalation(Exception):
    """Raised inside an item when the breaker trips mid-stage."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def _with_transport_retries(state: ItemBreakerState, log: list[str], stage: str, fn):
    """Run one role call, retrying on transport-class failures within budget.

    ``VerdictParseError`` is transport-class on purpose: a judge reply that
    broke the SCORE/REASON contract produced no usable verdict, which is the
    same operational fact as a dropped connection — retry it, count it, and
    never convert it into a judgment about the text.
    """
    while True:
        try:
            return fn()
        except (RoleCallError, VerdictParseError) as exc:
            state.transport_failures += 1
            log.append(
                f"- `{_now_iso()}` **{stage}** transport failure "
                f"{state.transport_failures}/{breaker.MAX_TRANSPORT_FAILURES}: "
                f"{exc}"
            )
            # Escalate here ONLY when the transport budget itself is
            # exhausted. Budget/no-progress/regression are content-rule
            # judgments and belong to the post-evaluation check in run_item
            # alone — a transport blip must consume transport budget, never
            # assert a judgment about text no judge ever saw. (Calling the
            # full should_trip here was a bug: after the 3rd refine,
            # state.attempts == 3, so a transient failure on the final
            # rewrite's evaluator call fired the attempt-budget content rule
            # — a false reason about a draft the judge never saw.)
            if state.transport_failures >= breaker.MAX_TRANSPORT_FAILURES:
                trip, reason = should_trip(state)
                raise _ItemEscalation(reason) from exc


def run_item(
    task: StyleTask,
    generator: LiveGenerator,
    evaluator: LiveEvaluator,
    refiner: LiveRefiner,
    rules_block: str,
    log: list[str],
) -> ItemOutcome:
    """Run one task through the full loop. Never raises; returns an outcome."""
    outcome = ItemOutcome(task=task)
    state = ItemBreakerState(key=task.key)
    log.append(f"\n### {task.key} — {task.violation_class}\n")

    try:
        draft = _with_transport_retries(
            state, log, "generator", lambda: generator.generate(task)
        )
        log.append(f"- `{_now_iso()}` **generator** produced a draft ({len(draft)} chars)")

        while True:
            outcome.unevaluated_draft = draft
            verdict = _with_transport_retries(
                state,
                log,
                "evaluator",
                lambda d=draft: evaluator.evaluate(task, d, rules_block),
            )
            outcome.records.append(
                AttemptRecord(index=len(outcome.records), draft=draft, verdict=verdict)
            )
            outcome.unevaluated_draft = None
            violated = ", ".join(sorted(verdict.violated)) or "NONE"
            log.append(
                f"- `{_now_iso()}` **evaluator** verdict on attempt "
                f"{len(outcome.records) - 1}: {verdict.score_line} — "
                f"violations: {violated}"
            )

            if is_passing(verdict):
                outcome.status = "accepted"
                log.append(
                    f"- `{_now_iso()}` **ACCEPTED** after {state.attempts} "
                    "refine attempt(s)"
                )
                break

            state.history.append(verdict.violated)
            trip, reason = should_trip(state)
            if trip:
                raise _ItemEscalation(reason)

            draft = _with_transport_retries(
                state,
                log,
                "refiner",
                lambda d=draft, v=verdict: refiner.refine(
                    task, d, v.reason, rules_block
                ),
            )
            state.attempts += 1
            log.append(
                f"- `{_now_iso()}` **refiner** rewrite {state.attempts} "
                f"({len(draft)} chars)"
            )

    except _ItemEscalation as esc:
        outcome.status = "escalated"
        outcome.trip_reason = esc.reason
        log.append(f"- `{_now_iso()}` **ESCALATED**: {esc.reason}")

    outcome.attempts = state.attempts
    outcome.transport_failures = state.transport_failures
    return outcome


def run_pipeline(
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    task_keys: list[str] | None = None,
) -> RunResult:
    rules_block = load_rules_block()
    known_ids = rule_ids(rules_block)

    generator = LiveGenerator()
    evaluator = LiveEvaluator(known_rule_ids=known_ids)
    refiner = LiveRefiner()

    tasks = (
        [task_by_key(key) for key in task_keys] if task_keys else list(TASKS)
    )

    result = RunResult(model=generator.model, started=_now_iso())
    run_breaker = RunBreaker()
    log: list[str] = []

    # A crash or Ctrl+C partway through the task loop must not discard the
    # evidence already earned by the tasks that finished before it — the
    # finally block below always finalizes and writes whatever outcomes
    # exist so far. Nothing follows it, so the normal path writes exactly
    # once.
    try:
        for position, task in enumerate(tasks):
            outcome = run_item(task, generator, evaluator, refiner, rules_block, log)
            result.outcomes.append(outcome)
            run_breaker.record(
                escalated=not outcome.accepted, trip_reason=outcome.trip_reason
            )
            abort, abort_reason = run_breaker.should_abort_run()
            if abort:
                result.aborted = True
                result.abort_reason = abort_reason
                result.skipped_keys = [t.key for t in tasks[position + 1 :]]
                log.append(f"\n- `{_now_iso()}` **RUN ABORTED**: {abort_reason}")
                break
    finally:
        result.finished = _now_iso()
        result.generator_calls = generator.calls
        result.evaluator_calls = evaluator.calls
        result.refiner_calls = refiner.calls

        _write_artifacts(result, log, output_dir)

    return result


# =========================================================================
# Artifact writers
# =========================================================================


def _example_report(outcome: ItemOutcome) -> str:
    task = outcome.task
    lines: list[str] = []
    lines.append(f"# Before/After — {task.violation_class} (`{task.key}`)")
    lines.append("")
    lines.append(f"**Content type:** {task.content_type}")
    if outcome.accepted:
        lines.append(
            f"**Status:** ACCEPTED after {outcome.attempts} refine attempt(s), "
            f"{len(outcome.records)} draft(s) evaluated"
        )
    else:
        lines.append(f"**Status:** ESCALATED — {outcome.trip_reason}")
    lines.append("")
    lines.append("## The request the Generator was given (the Evaluator never sees this)")
    lines.append("")
    lines.append(f"> {task.request}")
    lines.append("")
    lines.append("## Scenario facts (shared by all roles)")
    lines.append("")
    lines.append(task.context)
    lines.append("")

    if outcome.before is None:
        lines.append("## No draft was produced")
        lines.append("")
        lines.append(
            "Every generator call failed at the transport level; see the trip "
            "reason above and `loop_log.md`."
        )
        return "\n".join(lines) + "\n"

    for record in outcome.records:
        label = (
            "BEFORE — the Generator's draft"
            if record.index == 0
            else f"Rewrite {record.index} — the Refiner's draft"
        )
        lines.append(f"## {label}")
        lines.append("")
        lines.append("```text")
        lines.append(record.draft)
        lines.append("```")
        lines.append("")
        lines.append(f"### Evaluator verdict on this draft (verbatim)")
        lines.append("")
        lines.append(f"**{record.verdict.score_line}**")
        lines.append("")
        lines.append(f"REASON: {record.verdict.reason}")
        lines.append("")

    if outcome.unevaluated_draft is not None:
        lines.append("## Final draft (never judged — transport escalation)")
        lines.append("")
        lines.append("```text")
        lines.append(outcome.unevaluated_draft)
        lines.append("```")
        lines.append("")

    if outcome.accepted:
        lines.append("## AFTER — the accepted text")
        lines.append("")
        lines.append("```text")
        lines.append(outcome.after or "")
        lines.append("```")
        lines.append("")

    return "\n".join(lines) + "\n"


def _write_artifacts(result: RunResult, log: list[str], output_dir: Path) -> None:
    examples_dir = output_dir / "examples"
    examples_dir.mkdir(parents=True, exist_ok=True)

    for outcome in result.outcomes:
        path = examples_dir / f"{outcome.task.key}.md"
        path.write_text(_example_report(outcome), encoding="utf-8")

    header = [
        "# Style Guide Agent — run log",
        "",
        f"- Mode: live (Anthropic), model `{result.model}`",
        f"- Started: `{result.started}` · finished: `{result.finished}`",
        "- Full drafts and verbatim verdicts per task: `examples/<key>.md`",
        "",
        "## Event stream",
    ]
    (output_dir / "loop_log.md").write_text(
        "\n".join(header + log) + "\n", encoding="utf-8"
    )

    summary = {
        "mode": "live",
        "model": result.model,
        "started": result.started,
        "finished": result.finished,
        "pass_score": breaker.PASS_SCORE,
        "max_refine_attempts": breaker.MAX_REFINE_ATTEMPTS,
        "tasks": [
            {
                "key": o.task.key,
                "violation_class": o.task.violation_class,
                "status": o.status,
                "refine_attempts": o.attempts,
                "transport_failures": o.transport_failures,
                "scores": o.scores,
                "violations_by_attempt": [
                    sorted(r.verdict.violated) for r in o.records
                ],
                "trip_reason": o.trip_reason,
            }
            for o in result.outcomes
        ],
        "totals": {
            "tasks_run": len(result.outcomes),
            "accepted": len(result.accepted),
            "escalated": len(result.escalated),
            "drafts_evaluated": result.drafts_evaluated,
            "generator_calls": result.generator_calls,
            "evaluator_calls": result.evaluator_calls,
            "refiner_calls": result.refiner_calls,
        },
        "aborted": result.aborted,
        "abort_reason": result.abort_reason,
        "skipped_tasks": result.skipped_keys,
    }
    (output_dir / "run_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
