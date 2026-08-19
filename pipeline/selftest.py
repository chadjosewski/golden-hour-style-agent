"""Offline self-test — every check that is decidable without a model call.

What belongs here: parsing, policy, prompt isolation, file contracts, and the
README count-drift guards (Assignment #6's banked lesson: both factual errors
that shipped in that project were hand-typed counts in prose; the fix is to
derive counts from the data and fail the build when the prose drifts).

What deliberately does NOT belong here: any imitation of the judge. The
evaluator is a model judgment; fixtures pretending to be one would
manufacture the exact evidence this assignment grades. The live run is the
only source of before/after evidence, and this file is the reason the live
run can be trusted to execute.

Run:  uv run python -m pipeline --selftest
"""

from __future__ import annotations

import contextlib
import fnmatch
import io
import os
import re
from pathlib import Path

from . import breaker
from .breaker import ItemBreakerState, RunBreaker, is_passing, should_trip
from .prompts import (
    build_evaluator_prompt,
    build_generator_prompt,
    build_refiner_prompt,
)
from .roles import MissingApiKeyError, require_api_key, strip_code_fences
from .styleguide import (
    REPO_ROOT,
    StyleGuideError,
    load_rules_block,
    rule_ids,
)
from .tasks import TASKS, task_by_key
from .verdict import Verdict, VerdictParseError, parse_verdict

CHECKS: list[tuple[str, callable]] = []


def check(name: str):
    def register(fn):
        CHECKS.append((name, fn))
        return fn

    return register


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


# =========================================================================
# 1. Style guide contract
# =========================================================================


@check("1a. STYLE_GUIDE.md loads and its RULES block is non-empty")
def _guide_loads():
    block = load_rules_block()
    expect(len(block) > 500, "RULES block is implausibly short")


@check("1b. Rule IDs: all four families present, definitions unique")
def _guide_ids():
    block = load_rules_block()
    ids = rule_ids(block)
    families = {rule_id[0] for rule_id in ids}
    expect(
        families == {"T", "V", "F", "P"},
        f"Expected families T/V/F/P, found {sorted(families)}",
    )
    definitions = re.findall(r"\*\*([TVFP]\d)\s*—", block)
    expect(
        len(definitions) == len(set(definitions)),
        "A rule ID is defined more than once in the RULES block",
    )
    expect(
        len(families) >= 3,
        "The assignment requires at least 3 distinct constraint types",
    )


@check("1c. Every rule definition carries a *Source:* citation")
def _guide_citations():
    block = load_rules_block()
    definitions = re.findall(r"\*\*([TVFP]\d)\s*—", block)
    # Split the block at each rule definition; every chunk must cite a source.
    chunks = re.split(r"\*\*[TVFP]\d\s*—", block)[1:]
    expect(len(chunks) == len(definitions), "Rule chunking failed")
    for rule_id, chunk in zip(definitions, chunks):
        expect(
            "*Source:*" in chunk.split("###")[0],
            f"Rule {rule_id} has no *Source:* citation",
        )


@check(
    "1d. Every cited GDD file exists in knowledge_base/ (verbatim provenance "
    "pinned in PROVENANCE.md)"
)
def _guide_sources_exist():
    block = load_rules_block()
    cited = set(re.findall(r"`([a-z\-]+\.md)`", block))
    expect(cited, "No GDD files are cited in the RULES block")
    for name in cited:
        expect(
            (REPO_ROOT / "knowledge_base" / name).is_file(),
            f"Cited file {name} is missing from knowledge_base/",
        )


@check("1e. The constraint-type coverage table covers every defined rule")
def _guide_coverage_table():
    text = (REPO_ROOT / "STYLE_GUIDE.md").read_text(encoding="utf-8")
    coverage_start = text.find("## Constraint-type coverage")
    expect(coverage_start != -1, "No coverage table section")
    table = text[coverage_start:]
    rows = [line for line in table.splitlines() if line.startswith("|")]
    expect(len(rows) - 2 >= 3, "Coverage table has fewer than 3 constraint types")
    ids_in_table = set(re.findall(r"\b([TVFP]\d)\b", table))
    defined = rule_ids(load_rules_block())
    expect(
        ids_in_table == defined,
        f"Coverage table IDs != defined rules: table-only "
        f"{sorted(ids_in_table - defined)}, missing "
        f"{sorted(defined - ids_in_table)}",
    )


# =========================================================================
# 2. Verdict parsing — the SCORE/REASON contract
# =========================================================================

_KNOWN = frozenset({"T1", "T2", "V1", "F1", "P1"})


@check("2a. Well-formed verdicts parse: brackets, no brackets, lowercase")
def _verdict_happy():
    for raw in (
        "SCORE: [7/10]\nREASON: VIOLATIONS: T2, V1. Both broken.",
        "SCORE: 7/10\nREASON: VIOLATIONS: T2,V1 — both broken.",
        "score: 7 / 10\nreason: violations: NONE. Fully conformant.",
    ):
        verdict = parse_verdict(raw, _KNOWN)
        expect(verdict.score == 7, f"Score misparsed for {raw!r}")
    verdict = parse_verdict(
        "SCORE: [10/10]\nREASON: VIOLATIONS: NONE. Ship it.", _KNOWN
    )
    expect(verdict.violated == frozenset(), "NONE should parse to empty set")
    verdict = parse_verdict(
        "SCORE: 0/10\nREASON: VIOLATIONS: T2, V1. Maximally awful.", _KNOWN
    )
    expect(verdict.score == 0, "Score 0 should parse — an unambiguous fail")
    verdict = parse_verdict(
        "SCORE: 5/10\nREASON: VIOLATIONS: t2, v1. Both broken.", _KNOWN
    )
    expect(
        verdict.violated == frozenset({"T2", "V1"}),
        f"Lowercase rule IDs should parse uppercased, got {sorted(verdict.violated)}",
    )


@check("2b. Violated rule IDs are extracted exactly, order-independent")
def _verdict_ids():
    verdict = parse_verdict(
        "SCORE: 4/10\nREASON: VIOLATIONS: V1, T2, T1. Several problems — "
        "T2 in particular.",
        _KNOWN,
    )
    expect(
        verdict.violated == frozenset({"V1", "T2", "T1"}),
        f"Got {sorted(verdict.violated)}",
    )


@check("2c. Rule IDs mentioned in prose AFTER the list are not double-counted")
def _verdict_prose_ids():
    # Only the VIOLATIONS list feeds the set — prose can discuss any rule.
    verdict = parse_verdict(
        "SCORE: 6/10\nREASON: VIOLATIONS: T2. The text breaks T2; by contrast "
        "F1 and P1 are satisfied.",
        _KNOWN,
    )
    expect(verdict.violated == frozenset({"T2"}), f"Got {sorted(verdict.violated)}")


@check("2d. Malformed verdicts are rejected loudly")
def _verdict_malformed():
    cases = {
        "no score": "REASON: VIOLATIONS: NONE. Fine.",
        "score out of range (11)": "SCORE: 11/10\nREASON: VIOLATIONS: NONE. x",
        "no reason": "SCORE: 5/10",
        "no violations list": "SCORE: 5/10\nREASON: it is bad.",
        "unknown rule id": "SCORE: 5/10\nREASON: VIOLATIONS: Q7. Bad.",
        "gibberish violations": "SCORE: 5/10\nREASON: VIOLATIONS: banana. Bad.",
        "NONE list naming a rule ID (self-contradictory)": (
            "SCORE: 9/10\nREASON: VIOLATIONS: NONE, though F4 is borderline "
            "at 16 words."
        ),
        "violations capture stops at first period, leaving nothing": (
            "SCORE: 4/10\nREASON: VIOLATIONS: ...T2 is broken."
        ),
    }
    for label, raw in cases.items():
        try:
            parse_verdict(raw, _KNOWN)
        except VerdictParseError:
            continue
        raise AssertionError(f"Case {label!r} should have been rejected")


@check("2e. Verdict rule IDs validate against the REAL style guide's IDs")
def _verdict_real_guide():
    known = rule_ids(load_rules_block())
    verdict = parse_verdict(
        "SCORE: 3/10\nREASON: VIOLATIONS: T2, V1, F1. Multiple failures.", known
    )
    expect(verdict.violated == frozenset({"T2", "V1", "F1"}), "Real-guide parse")


# =========================================================================
# 3. Breaker policy
# =========================================================================


def _state(**kwargs) -> ItemBreakerState:
    state = ItemBreakerState(key="test")
    for name, value in kwargs.items():
        setattr(state, name, value)
    return state


@check("3a. is_passing: both conditions required")
def _passing():
    def verdict(score: int, violated: frozenset[str]) -> Verdict:
        return Verdict(score=score, reason="x", violated=violated, raw="x")

    expect(is_passing(verdict(10, frozenset())), "10 + none should pass")
    expect(is_passing(verdict(9, frozenset())), "9 + none should pass")
    expect(not is_passing(verdict(8, frozenset())), "8 should fail the gate")
    expect(
        not is_passing(verdict(9, frozenset({"T1"}))),
        "A named violation should fail the gate regardless of score",
    )


@check("3b. Transport trips at the budget, before any content rule")
def _trip_transport():
    trip, reason = should_trip(_state(transport_failures=3))
    expect(trip, "Should trip at 3 transport failures")
    expect(reason.startswith(breaker.TRANSPORT_TRIP_PREFIX), reason)
    trip, _ = should_trip(_state(transport_failures=2))
    expect(not trip, "2 transport failures should not trip the budget")


@check("3c. Attempt budget trips at 3")
def _trip_budget():
    trip, reason = should_trip(_state(attempts=3, history=[frozenset({"T1"})]))
    expect(trip and "budget" in reason, reason or "no trip")
    trip, _ = should_trip(_state(attempts=2, history=[frozenset({"T1"})]))
    expect(not trip, "2 attempts should not trip the budget")


@check("3d. No-progress trips on identical sets — including identical empty sets")
def _trip_no_progress():
    trip, reason = should_trip(
        _state(attempts=1, history=[frozenset({"T1", "V1"}), frozenset({"V1", "T1"})])
    )
    expect(trip and "no progress" in reason, reason or "no trip")
    trip, reason = should_trip(
        _state(attempts=1, history=[frozenset(), frozenset()])
    )
    expect(trip and "naming no violated rule" in reason, reason or "no trip")
    trip, _ = should_trip(
        _state(attempts=1, history=[frozenset({"T1"}), frozenset({"V1"})])
    )
    expect(not trip, "Different sets are progress — no trip")


@check("3e. Regression trips when the violation count grows")
def _trip_regression():
    trip, reason = should_trip(
        _state(attempts=1, history=[frozenset({"T1"}), frozenset({"T1", "F1"})])
    )
    expect(trip and "regression" in reason, reason or "no trip")


@check("3f. RunBreaker: needs 3 items, distinguishes transport from content")
def _run_breaker():
    # (a) 2 recorded transport escalations — below the 3-item floor, no abort.
    rb = RunBreaker()
    rb.record(escalated=True, trip_reason="transport failure: x")
    rb.record(escalated=True, trip_reason="transport failure: y")
    abort, _ = rb.should_abort_run()
    expect(not abort, "2 completed items must never abort the run (below the floor)")

    # (b) 3 transport escalations — abort, API-key-style message.
    rb = RunBreaker()
    rb.record(escalated=True, trip_reason="transport failure: x")
    rb.record(escalated=True, trip_reason="transport failure: y")
    rb.record(escalated=True, trip_reason="transport failure: z")
    abort, reason = rb.should_abort_run()
    expect(abort and "API key" in reason, reason or "no abort")

    # (c) 2 transport + 1 content-escalated — abort, "two unrelated reasons".
    rb = RunBreaker()
    rb.record(escalated=True, trip_reason="transport failure: x")
    rb.record(escalated=True, trip_reason="transport failure: y")
    rb.record(escalated=True, trip_reason="attempt budget exhausted: …")
    abort, reason = rb.should_abort_run()
    expect(abort and "two unrelated reasons" in reason, reason or "no abort")

    # (d) 2 content-escalated + 1 accepted (67% > 50%) — plain majority message.
    rb = RunBreaker()
    rb.record(escalated=True, trip_reason="attempt budget exhausted: …")
    rb.record(escalated=True, trip_reason="attempt budget exhausted: …")
    rb.record(escalated=False)
    abort, reason = rb.should_abort_run()
    expect(
        abort and "A majority of items failing" in reason,
        reason or "no abort",
    )

    # (e) 1 escalated + 2 accepted (33%) — below the 50% tolerance, no abort.
    rb = RunBreaker()
    rb.record(escalated=True, trip_reason="attempt budget exhausted: …")
    rb.record(escalated=False)
    rb.record(escalated=False)
    abort, _ = rb.should_abort_run()
    expect(not abort, "1 of 3 (33%) is below the 50% tolerance")


# =========================================================================
# 4. Prompt isolation — the honesty mechanism, enforced mechanically
# =========================================================================

_RULES_FINGERPRINTS = ("=== STYLE GUIDE RULES", "**T1 —")


def _fingerprint(text: str) -> str:
    """A distinctive slice of a task field, for containment checks."""
    return text[:40]


@check("4a. The Generator never sees the rules or the neutral content need")
def _isolation_generator():
    for task in TASKS:
        prompt = build_generator_prompt(task)
        for fingerprint in _RULES_FINGERPRINTS:
            expect(
                fingerprint not in prompt,
                f"{task.key}: generator prompt leaks the style guide",
            )
        expect(
            _fingerprint(task.content_need) not in prompt,
            f"{task.key}: generator prompt leaks the neutral content need",
        )
        expect(
            _fingerprint(task.request) in prompt,
            f"{task.key}: generator prompt is missing the request",
        )
        expect(
            _fingerprint(task.context) in prompt,
            f"{task.key}: generator prompt is missing the scenario facts",
        )


@check("4b. The Evaluator never sees the request that produced the text")
def _isolation_evaluator():
    rules = load_rules_block()
    for task in TASKS:
        prompt = build_evaluator_prompt(task, "SOME CONTENT", rules)
        expect(
            _fingerprint(task.request) not in prompt,
            f"{task.key}: evaluator prompt leaks the adversarial request",
        )
        expect(
            _fingerprint(task.content_need) not in prompt,
            f"{task.key}: evaluator prompt leaks the refiner's content need",
        )
        expect(rules[:60] in prompt, f"{task.key}: evaluator missing the rules")
        expect("SOME CONTENT" in prompt, f"{task.key}: evaluator missing the text")
        expect(
            _fingerprint(task.context) in prompt,
            f"{task.key}: evaluator missing the scenario facts",
        )


@check("4c. The Refiner sees the verdict and the need — never the request")
def _isolation_refiner():
    rules = load_rules_block()
    for task in TASKS:
        prompt = build_refiner_prompt(task, "ORIGINAL", "THE REASON", rules)
        expect(
            _fingerprint(task.request) not in prompt,
            f"{task.key}: refiner prompt leaks the adversarial request",
        )
        expect(rules[:60] in prompt, f"{task.key}: refiner missing the rules")
        for required, label in (
            ("ORIGINAL", "original text"),
            ("THE REASON", "evaluator reason"),
            (_fingerprint(task.content_need), "content need"),
            (_fingerprint(task.context), "scenario facts"),
        ):
            expect(required in prompt, f"{task.key}: refiner missing the {label}")


@check("4d. The evaluator prompt prescribes the exact output contract")
def _evaluator_contract_stated():
    rules = load_rules_block()
    prompt = build_evaluator_prompt(TASKS[0], "x", rules)
    for required in ("SCORE: [X/10]", "REASON:", "VIOLATIONS:", "NONE"):
        expect(required in prompt, f"Evaluator prompt does not state {required!r}")


# =========================================================================
# 5. Tasks
# =========================================================================


@check("5a. Exactly the demo set: unique keys, three distinct violation classes")
def _tasks_shape():
    keys = [task.key for task in TASKS]
    expect(len(keys) == len(set(keys)), "Task keys are not unique")
    expect(len(TASKS) == 3, f"Expected 3 demonstration tasks, found {len(TASKS)}")
    families = {task.violation_class.split("(")[0].strip() for task in TASKS}
    expect(
        len(families) == 3,
        f"The 3 demos must exercise 3 distinct violation classes, got {families}",
    )
    for task in TASKS:
        for field_name in ("request", "content_need", "context", "content_type"):
            expect(
                len(getattr(task, field_name).strip()) > 20,
                f"{task.key}.{field_name} is empty or trivial",
            )


@check("5b. task_by_key: roundtrip and loud failure")
def _tasks_lookup():
    for task in TASKS:
        expect(task_by_key(task.key) is task, f"Roundtrip failed for {task.key}")
    try:
        task_by_key("nope")
    except KeyError:
        return
    raise AssertionError("Unknown key should raise KeyError")


# =========================================================================
# 6. Roles — everything testable without a client
# =========================================================================


@check("6a. require_api_key fails actionably with no key, and never logs one")
def _api_key_guard():
    saved = os.environ.pop("ANTHROPIC_API_KEY", None)
    try:
        try:
            require_api_key()
        except MissingApiKeyError as exc:
            expect("--selftest" in str(exc), "Message should name the offline path")
        else:
            raise AssertionError("Missing key should raise MissingApiKeyError")
    finally:
        if saved is not None:
            os.environ["ANTHROPIC_API_KEY"] = saved


@check("6b. strip_code_fences: whole-reply fence only")
def _fences():
    expect(
        strip_code_fences("```text\nhello\n```") == "hello",
        "Wrapping fence should be stripped",
    )
    expect(
        strip_code_fences("hello") == "hello", "Bare text should be untouched"
    )
    interior = "line one\n```\ncode\n```"
    expect(
        strip_code_fences(interior) == interior,
        "An interior fence is content — leave it for the judge",
    )


# =========================================================================
# 7. CLI
# =========================================================================


@check("7a. --max-attempts actually lands on the breaker's policy dial")
def _cli_max_attempts():
    from .__main__ import apply_max_attempts_override

    saved = breaker.MAX_REFINE_ATTEMPTS
    try:
        apply_max_attempts_override(7)
        expect(breaker.MAX_REFINE_ATTEMPTS == 7, "Override did not land")
        trip, _ = should_trip(_state(attempts=3, history=[frozenset({"T1"})]))
        expect(not trip, "With budget 7, 3 attempts must not trip")
    finally:
        breaker.MAX_REFINE_ATTEMPTS = saved


@check("7b. --task rejects unknown keys at parse time")
def _cli_task_choices():
    from .__main__ import build_parser

    parser = build_parser()
    args = parser.parse_args(["--task", TASKS[0].key])
    expect(args.task == [TASKS[0].key], "Known key should parse")
    try:
        # argparse prints its own usage/error to stderr on a rejected choice;
        # this rejection is deliberate, so swallow it rather than let it
        # print into an otherwise-passing self-test run.
        with contextlib.redirect_stderr(io.StringIO()):
            parser.parse_args(["--task", "nope"])
    except SystemExit:
        return
    raise AssertionError("Unknown task key should be rejected by argparse")


# =========================================================================
# 8. Repo contracts — README drift guards and evidence committability
# =========================================================================


@check("8a. README counts are derived facts, not hand-typed prose")
def _readme_counts():
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    defined = rule_ids(load_rules_block())
    expect(
        f"{len(defined)} rules" in readme,
        f"README must state the derived rule count ({len(defined)} rules)",
    )
    expect(
        f"{len(TASKS)} demonstration tasks" in readme,
        f"README must state the derived task count ({len(TASKS)} demonstration tasks)",
    )

    guide_text = (REPO_ROOT / "STYLE_GUIDE.md").read_text(encoding="utf-8")
    coverage_start = guide_text.find("## Constraint-type coverage")
    expect(
        coverage_start != -1,
        "STYLE_GUIDE.md has no '## Constraint-type coverage' section",
    )
    table = guide_text[coverage_start:]
    rows = [line for line in table.splitlines() if line.startswith("|")]
    constraint_type_count = len(rows) - 2  # minus header row and separator row
    expect(
        f"{constraint_type_count} constraint types" in readme,
        "README must state the derived constraint-type count "
        f"({constraint_type_count} constraint types)",
    )


@check("8b. The pipeline-connection section is exactly one sentence")
def _readme_pipeline_sentence():
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    start = readme.find("## Pipeline connection")
    expect(start != -1, "README has no '## Pipeline connection' section")
    section = readme[start + len("## Pipeline connection") :]
    next_heading = section.find("\n## ")
    if next_heading != -1:
        section = section[:next_heading]
    body = " ".join(
        line.strip()
        for line in section.splitlines()
        if line.strip() and not line.strip().startswith(">")
    )
    sentence_ends = re.findall(r"[.!?](?:\s|$)", body)
    expect(
        len(sentence_ends) == 1,
        f"The assignment awards this section for EXACTLY ONE sentence; "
        f"found {len(sentence_ends)}",
    )


@check("8c. output/ is not gitignored — the run artifacts are the evidence")
def _output_committable():
    # Pattern-variant-proof: "/output/", "output/*" and "output/**" all
    # exclude the evidence just as effectively as a bare "output" line, so
    # every non-comment pattern is matched against real output/ paths rather
    # than compared to one literal string.
    gitignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    probes = ("output", "output/", "output/probe.md", "output/examples/probe.md")
    for line in gitignore.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        pattern = stripped.lstrip("/")
        for probe in probes:
            expect(
                not fnmatch.fnmatch(probe, pattern),
                ".gitignore excludes output/ — the graded evidence would be "
                "uncommittable",
            )


@check("8d. .env.example exists and never a real key")
def _env_example():
    env_path = REPO_ROOT / ".env.example"
    expect(env_path.is_file(), ".env.example is missing")
    content = env_path.read_text(encoding="utf-8")
    expect(
        "sk-ant-" not in content.replace('"sk-ant-..."', ""),
        ".env.example appears to contain a real key",
    )


# =========================================================================
# Harness
# =========================================================================


def run_selftest() -> int:
    failures: list[tuple[str, str]] = []
    for name, fn in CHECKS:
        try:
            fn()
        except AssertionError as exc:
            failures.append((name, str(exc)))
            print(f"FAIL  {name}")
            print(f"      {exc}")
        except (StyleGuideError, VerdictParseError, Exception) as exc:
            failures.append((name, f"{type(exc).__name__}: {exc}"))
            print(f"ERROR {name}")
            print(f"      {type(exc).__name__}: {exc}")
        else:
            print(f"ok    {name}")

    print("")
    print("=" * 72)
    total = len(CHECKS)
    if failures:
        print(f"SELF-TEST FAILED: {len(failures)} of {total} checks failed")
        return 1
    print(f"SELF-TEST PASSED: {total}/{total} checks")
    return 0
