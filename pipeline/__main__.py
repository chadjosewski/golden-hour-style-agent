"""CLI entry point.

    uv run python -m pipeline --selftest        # offline checks, no API key
    uv run python -m pipeline                   # live run against Anthropic
    uv run python -m pipeline --task debrief_tone   # one task only
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import breaker
from .orchestrate import DEFAULT_OUTPUT_DIR, run_pipeline
from .tasks import TASKS


def _make_console_printable() -> None:
    """Stop an unencodable character from killing a run on its way to the console.

    Inherited from Assignment #6, where deliberately breaking a self-test
    proved the failure mode: on a default Windows console (cp1252) a report
    line containing an arrow or em dash raised ``UnicodeEncodeError``, and the
    one thing a failing check exists to produce — its report — was lost. Every
    REASON and rule name in this project uses em dashes and quotes, so stdout
    gets ``errors="replace"``; the artifact files are written as UTF-8
    explicitly and were never at risk.
    """
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(errors="replace")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m pipeline",
        description=(
            "Style Guide Agent for Golden Hour: a Generator→Evaluator→Refiner "
            "loop that enforces the GDD-derived text style guide with an LLM "
            "judge returning SCORE + REASON."
        ),
    )
    parser.add_argument(
        "--selftest",
        action="store_true",
        help="Run the offline self-test and exit. Needs no API key.",
    )
    parser.add_argument(
        "--task",
        action="append",
        metavar="KEY",
        choices=[t.key for t in TASKS],
        help=(
            "Run only this task (repeatable). Default: all "
            f"{len(TASKS)} demonstration tasks."
        ),
    )
    parser.add_argument(
        "--max-attempts",
        type=int,
        metavar="N",
        help=(
            "Override the circuit breaker's per-item refine budget "
            f"(default {breaker.MAX_REFINE_ATTEMPTS})."
        ),
    )
    parser.add_argument(
        "--out",
        type=Path,
        metavar="DIR",
        default=DEFAULT_OUTPUT_DIR,
        help=f"Output directory (default {DEFAULT_OUTPUT_DIR}).",
    )
    return parser


def apply_max_attempts_override(value: int) -> None:
    """Point the circuit breaker's per-item budget at ``value``.

    Rebound on the module rather than passed down a call chain because
    ``should_trip`` reads the module-level constant at call time — that is
    what makes the override reach the breaker at all. A function rather than
    two lines inside ``main`` so the self-test can prove the flag actually
    lands on the policy dial.
    """
    breaker.MAX_REFINE_ATTEMPTS = value


def main(argv: list[str] | None = None) -> int:
    _make_console_printable()
    args = build_parser().parse_args(argv)

    if args.selftest:
        # Imported lazily so a self-test run never constructs a role and never
        # touches the output directory.
        from .selftest import run_selftest

        return run_selftest()

    if args.max_attempts is not None:
        if args.max_attempts < 1:
            print(
                "Error: --max-attempts must be at least 1. A budget of 0 would "
                "escalate every item without ever attempting a correction.",
                file=sys.stderr,
            )
            return 2
        apply_max_attempts_override(args.max_attempts)

    print("Golden Hour Style Guide Agent — live (Anthropic)")
    print(
        f"Acceptance gate: score >= {breaker.PASS_SCORE}/10 with no violated "
        "rule; refine budget: "
        f"{breaker.MAX_REFINE_ATTEMPTS} attempt(s) per item"
    )
    print("")

    run = run_pipeline(output_dir=args.out, task_keys=args.task)

    print("")
    print("=" * 72)
    print(
        f"Processed {len(run.outcomes)} task(s) · "
        f"accepted {len(run.accepted)} · escalated {len(run.escalated)} · "
        f"{run.drafts_evaluated} draft(s) evaluated · "
        f"{run.generator_calls + run.evaluator_calls + run.refiner_calls} "
        "role call(s)"
    )
    print(f"Outputs written to {args.out}")
    for outcome in run.outcomes:
        if outcome.accepted and outcome.attempts == 0:
            print("")
            print(
                f"WARNING: examples/{outcome.task.key}.md was accepted on the "
                "FIRST draft — it demonstrates no correction. The assignment "
                "grades the before→after fix; rerun before submitting."
            )
    if run.escalated:
        print("")
        print(
            f"{len(run.escalated)} task(s) escalated to a human. Reports: "
            + ", ".join(f"examples/{o.task.key}.md" for o in run.escalated)
        )
    if run.aborted:
        print("")
        print(f"RUN ABORTED: {run.abort_reason}")
        return 1
    return 0


def _cli() -> int:
    """Top-level guard: report a clean message rather than a traceback."""
    try:
        return main()
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    except Exception as exc:  # noqa: BLE001 — this IS the top-level guard
        print(f"\nError: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(_cli())
