"""Parse the Evaluator's reply into a Verdict: SCORE, REASON, violations.

The assignment prescribes the contract itself: the evaluator must "output your
response strictly as SCORE: [X/10] and REASON: [your detailed explanation]".
This module enforces exactly that, plus one structure INSIDE the reason — the
reason must lead with `VIOLATIONS: <rule IDs or NONE>` — so the circuit breaker
can compare violation sets across attempts without guessing at prose. Binary
pass/fail is banned by the brief; nothing in here reduces the verdict to a
boolean, the score and the reason both travel all the way to the run log.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .styleguide import RULE_ID_PATTERN


class VerdictParseError(RuntimeError):
    """The evaluator's reply did not honor the SCORE/REASON contract.

    The orchestrator treats this like a transport failure: the attempt produced
    no usable verdict, so it retries within the breaker's transport budget
    rather than crashing the run or, worse, inventing a score.
    """


# Accepts "SCORE: 7/10", "SCORE: [7/10]", "score: 7 / 10" — models are loose
# with brackets and spacing even when told to be strict, and rejecting a
# readable score over a bracket would burn a retry for nothing.
_SCORE_PATTERN = re.compile(r"SCORE:\s*\[?\s*(\d{1,2})\s*/\s*10\s*\]?", re.IGNORECASE)
_REASON_PATTERN = re.compile(r"REASON:\s*(.+)", re.IGNORECASE | re.DOTALL)
# The capture stops at the first period, em dash, or newline: the contract is
# "list, then prose", and a rule ID mentioned in the prose ("unlike F1, which
# is satisfied") must not leak into the violation set.
_VIOLATIONS_PATTERN = re.compile(r"VIOLATIONS:\s*([^\n.—]*)", re.IGNORECASE)


@dataclass(frozen=True)
class Verdict:
    """One evaluated attempt, exactly as the judge stated it."""

    score: int
    reason: str
    violated: frozenset[str]
    raw: str

    @property
    def score_line(self) -> str:
        return f"SCORE: {self.score}/10"


def parse_verdict(text: str, known_rule_ids: frozenset[str]) -> Verdict:
    """Model reply text → a validated Verdict.

    ``known_rule_ids`` comes from the style guide itself, so a judge that
    hallucinates a rule ID the guide never defined ("Q7") is caught here — an
    unknown ID in VIOLATIONS makes the verdict unusable rather than silently
    feeding a phantom rule into the refine loop.
    """
    score_match = _SCORE_PATTERN.search(text)
    if not score_match:
        raise VerdictParseError(
            "The reply contained no parseable 'SCORE: X/10' line. First 200 "
            f"characters: {text[:200]!r}"
        )
    score = int(score_match.group(1))
    # 0 is accepted even though the evaluator is instructed to use a 1-10
    # scale: judges sometimes emit 0 for maximally-awful text despite the
    # instruction, and a 0 is an unambiguous fail verdict, not a transport
    # failure — rejecting it would burn a retry for a verdict that was
    # perfectly usable.
    if not 0 <= score <= 10:
        raise VerdictParseError(
            f"SCORE was {score}, outside the 0–10 scale the evaluator is "
            "instructed to use."
        )

    reason_match = _REASON_PATTERN.search(text)
    if not reason_match:
        raise VerdictParseError("The reply contained no 'REASON:' section.")
    reason = reason_match.group(1).strip()
    if not reason:
        raise VerdictParseError("The REASON section was empty.")

    violations_match = _VIOLATIONS_PATTERN.search(reason)
    if not violations_match:
        raise VerdictParseError(
            "The REASON did not lead with a 'VIOLATIONS: …' list (or NONE). "
            "Without it the breaker cannot compare attempts."
        )
    violations_text = violations_match.group(1).strip()

    if not violations_text:
        raise VerdictParseError(
            "The VIOLATIONS list was empty — the capture ends at the first "
            "period, em dash, or newline, so a list must appear before any "
            "prose."
        )

    # Uppercase first: lowercase rule IDs are readable verdicts, and
    # rejecting them would burn a transport retry for nothing.
    found = frozenset(RULE_ID_PATTERN.findall(violations_text.upper()))

    if re.match(r"NONE\b", violations_text, re.IGNORECASE):
        if found:
            raise VerdictParseError(
                "The VIOLATIONS list started with 'NONE' but also named "
                f"rule ID(s): {', '.join(sorted(found))}. A NONE list that "
                "also names rule IDs is self-contradictory (e.g. 'NONE, "
                "though F4 is borderline') and must be retried, never "
                "silently accepted."
            )
        violated: frozenset[str] = frozenset()
    else:
        if not found:
            raise VerdictParseError(
                "The VIOLATIONS list was neither 'NONE' nor a recognizable set "
                f"of rule IDs: {violations_text!r}"
            )
        unknown = found - known_rule_ids
        if unknown:
            raise VerdictParseError(
                f"The VIOLATIONS list named rule ID(s) the style guide does not "
                f"define: {', '.join(sorted(unknown))}."
            )
        violated = found

    return Verdict(score=score, reason=reason, violated=violated, raw=text.strip())
