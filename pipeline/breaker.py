"""The Circuit Breaker: when to stop refining and hand the problem to a human.

The brief demands a loop that runs without human intervention — and a loop
that runs without human intervention needs an explicit answer to "when do you
stop?". Without one it either spins forever on text the model cannot fix, or
quietly accepts a draft that stopped improving two attempts ago. The breaker
converts both into an explicit escalation with a readable reason, the same
fail-closed stance as Assignment #6's breaker, adapted from violation-code
sets to judge verdicts.

Two levels, as in #6:

* **Per item** (`ItemBreakerState` + `should_trip`) — this text is not
  converging.
* **Per run** (`RunBreaker`) — the run itself is unhealthy and should stop.

Both levels distinguish a *content* problem (the text keeps breaking a rule)
from a *transport* problem (a role call returned nothing usable, or the judge
broke the SCORE/REASON contract). They are different failures with different
fixes, and reporting one as the other sends whoever reads the escalation to
the wrong place.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .verdict import Verdict

# =========================================================================
# POLICY DIAL — the project owner's tuning knobs for this pipeline.
# Constants rather than buried literals precisely so that "how strict is the
# gate" and "how many retries is too many" stay visible, arguable decisions.
# =========================================================================

# A draft is accepted when the judge scores at or above this AND names no
# violated rule. Both conditions, deliberately: a 9/10 that still names a
# broken rule is not enforcement, and the refiner is explicitly instructed to
# target 10/10 — but demanding a literal 10 from a probabilistic judge would
# convert judge noise into escalations. One point of tolerance, zero named
# violations.
PASS_SCORE = 9

MAX_REFINE_ATTEMPTS = 3
# An item's lifetime spans ~8 role calls in a one-shot graded run; the SDK's
# internal retries soften transport errors but not contract violations, and
# 2 was tight enough that one rate-limit blip plus one malformed judge reply
# would forfeit a graded example.
MAX_TRANSPORT_FAILURES = 3  # role calls that returned nothing usable, per item
TRIP_ON_NO_PROGRESS = True  # same violation set on two consecutive attempts
TRIP_ON_REGRESSION = True  # violation count grew vs the previous attempt
RUN_ABORT_ESCALATION_RATIO = 0.5

# Every transport trip reason starts with this, so a report writer can tell a
# transport escalation from a content escalation without parsing prose.
TRANSPORT_TRIP_PREFIX = "transport failure"


def is_transport_trip(reason: str) -> bool:
    """True when a trip reason describes a failed role call, not bad text."""
    return reason.startswith(TRANSPORT_TRIP_PREFIX)


def is_passing(verdict: Verdict) -> bool:
    """The acceptance gate, in one place."""
    return verdict.score >= PASS_SCORE and not verdict.violated


@dataclass
class ItemBreakerState:
    """Per-item refine history.

    ``history`` holds one frozenset of violated rule IDs per *failed evaluated
    attempt*, oldest first — including the initial draft's evaluation. Sets
    rather than lists because two verdicts naming the same rules in a
    different order have made no progress, and the breaker must see that as
    identical.

    ``transport_failures`` counts attempts where a role call itself failed —
    a rate limit, a dropped connection, a judge reply that broke the
    SCORE/REASON contract. Those are deliberately **not** in ``history``: no
    draft was judged, so they say nothing about the text. Mixing them in would
    let a network outage masquerade as "the refiner is not making progress" —
    a confident diagnosis of a problem that does not exist.
    """

    key: str
    attempts: int = 0  # refine attempts made
    history: list[frozenset[str]] = field(default_factory=list)
    transport_failures: int = 0


def should_trip(state: ItemBreakerState) -> tuple[bool, str]:
    """Return (trip, human-readable reason).

    The reason string is written to be read by a person in an escalation
    report, not parsed, so it explains the judgement rather than naming the
    constant. Checked in priority order: transport, then budget, then
    stagnation, then regression.
    """

    # 0. Transport. Checked first because when it fires, nothing below it has
    #    any evidence to reason about: no verdict was produced. Failure
    #    stance, stated deliberately: **fail closed**. The item escalates to a
    #    human unevaluated rather than being accepted unevaluated — text
    #    nobody judged is exactly the text this gate exists to keep out of the
    #    game.
    if state.transport_failures >= MAX_TRANSPORT_FAILURES:
        return (
            True,
            f"{TRANSPORT_TRIP_PREFIX}: {state.transport_failures} role call(s) "
            "for this item returned nothing usable (limit is "
            f"MAX_TRANSPORT_FAILURES = {MAX_TRANSPORT_FAILURES}). No verdict "
            "was produced, so this says nothing about the text — it is a "
            "transport or reply-format problem for a human to look at",
        )

    # 1. Attempt budget. The unconditional ceiling — no amount of
    #    promising-looking movement buys a fourth attempt.
    if state.attempts >= MAX_REFINE_ATTEMPTS:
        return (
            True,
            f"attempt budget exhausted: {state.attempts} refine attempt(s) "
            "were made and the judge still rejects the text (limit is "
            f"MAX_REFINE_ATTEMPTS = {MAX_REFINE_ATTEMPTS})",
        )

    # 2. No progress. The same violation set on two consecutive attempts means
    #    the refiner is re-emitting an equivalent draft — a third identical
    #    attempt is not going to be different. Unlike #6, an EMPTY repeated
    #    set also trips here: two consecutive verdicts that score below the
    #    gate while naming no violated rule mean the judge is withholding a
    #    fixable finding, and the refiner has nothing to work on.
    if TRIP_ON_NO_PROGRESS and len(state.history) >= 2:
        last, previous = state.history[-1], state.history[-2]
        if last == previous:
            if last:
                return (
                    True,
                    "no progress: the same rule(s) were violated on two "
                    f"consecutive attempts ({', '.join(sorted(last))}). The "
                    "refiner is returning an equivalent draft rather than "
                    "fixing the finding",
                )
            return (
                True,
                "no progress: the judge scored below the acceptance gate on "
                "two consecutive attempts while naming no violated rule, so "
                "there is no finding for the refiner to fix. The judge's full "
                "REASONs are in the log for a human to read",
            )

    # 3. Regression. If a correction broke more than it fixed, continuing
    #    tends to compound the damage rather than recover from it.
    if TRIP_ON_REGRESSION and len(state.history) >= 2:
        if len(state.history[-1]) > len(state.history[-2]):
            return (
                True,
                "regression: the rewrite violated more rules than the draft "
                f"it replaced ({len(state.history[-2])} → "
                f"{len(state.history[-1])} violations)",
            )

    return (False, "")


@dataclass
class RunBreaker:
    """Run-level health check.

    A per-item breaker catches a bad *item*; it cannot see that the whole run
    is failing. If a majority of items are escalating, the problem is not any
    one piece of text — it is the prompt, the model, the guide itself, or the
    transport underneath all three, and no additional retries will fix it.

    ``transport_escalated`` is tracked separately from ``escalated`` so the
    abort message can name which of those it is: content and transport
    failures are read by different people and fixed in different places.
    """

    completed: int = 0
    escalated: int = 0
    transport_escalated: int = 0

    def record(self, *, escalated: bool, trip_reason: str = "") -> None:
        """Record one finished item, accepted or escalated.

        An escalation recorded with no reason counts as a content failure —
        the conservative default: it points a reader at the rules rather than
        blaming an outage that may not have happened.
        """
        self.completed += 1
        if escalated:
            self.escalated += 1
            if is_transport_trip(trip_reason):
                self.transport_escalated += 1

    @property
    def content_escalated(self) -> int:
        """Escalations caused by text breaking rules, not by failed calls."""
        return self.escalated - self.transport_escalated

    @property
    def escalation_ratio(self) -> float:
        """Escalated share of finished items; 0.0 before anything finishes."""
        if self.completed == 0:
            return 0.0
        return self.escalated / self.completed

    def should_abort_run(self) -> tuple[bool, str]:
        """Return (abort, human-readable reason).

        Requires at least 3 completed items before it can fire: aborting a run
        because one or two early items escalated would make a small handful
        of hard pieces of text look like a systemic failure. At this repo's
        default 3-task size an earlier abort could only skip the final graded
        demonstration while each item's own breaker already bounds its cost;
        the run-level verdict still lands in the summary and the exit code.
        """
        if self.completed < 3:
            return (False, "")
        if self.escalation_ratio <= RUN_ABORT_ESCALATION_RATIO:
            return (False, "")

        headline = (
            f"run aborted: {self.escalated} of {self.completed} completed "
            f"items escalated ({self.escalation_ratio:.0%}), above the "
            f"{RUN_ABORT_ESCALATION_RATIO:.0%} tolerance. "
        )

        if self.transport_escalated == self.escalated:
            return (
                True,
                headline + "Every one of those escalations was a "
                f"{TRANSPORT_TRIP_PREFIX}: the role calls returned nothing "
                "usable, so no text was ever judged. This says nothing about "
                "the drafts, the prompts or the style guide — it is an API "
                "key, rate limit or network problem. Fix that and re-run; "
                "there is no design decision waiting here",
            )

        if self.transport_escalated:
            return (
                True,
                headline + f"{self.transport_escalated} of them were "
                "transport failures (role calls that returned nothing usable) "
                f"and {self.content_escalated} were content failures, so this "
                "run is failing for two unrelated reasons at once. Clear the "
                "transport problem and re-run before reading the content "
                "escalations as evidence about the prompts or the guide",
            )

        return (
            True,
            headline + "A majority of items failing is a prompt, model, or "
            "style-guide problem for a human to resolve — more retries will "
            "not fix it",
        )
