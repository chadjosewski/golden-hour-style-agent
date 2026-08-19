"""The three live roles, sharing one thin Anthropic client wrapper.

There is no offline fixture harness in this repo, and that is a decision, not
an omission. Assignment #6's offline mode was honest because its evaluator was
deterministic code — the same rules ran with or without a network. Here the
evaluator IS a model judgment; a fixture pretending to be one would
manufacture exactly the evidence this assignment grades ("what the evaluator
caught"), and #6's live run already proved fixture results and model behavior
diverge. So: the self-test covers everything decidable without a model, and
the before/after evidence only ever comes from a real run.
"""

from __future__ import annotations

import os

from .prompts import (
    build_evaluator_prompt,
    build_generator_prompt,
    build_refiner_prompt,
)
from .tasks import StyleTask
from .verdict import Verdict, parse_verdict

DEFAULT_MODEL = "claude-sonnet-4-5"
MAX_TOKENS = 4096


class RoleCallError(RuntimeError):
    """A role call produced nothing usable — transport, rate limit, empty reply.

    The orchestrator counts these against the breaker's transport budget and
    retries; it never converts them into a content judgment about text that
    was never produced.
    """


class MissingApiKeyError(RuntimeError):
    """The live run was requested with no ``ANTHROPIC_API_KEY`` in the environment."""


def resolve_model() -> str:
    """Model id from the ``MODEL`` env var, defaulting to Sonnet."""
    return os.environ.get("MODEL", DEFAULT_MODEL) or DEFAULT_MODEL


def require_api_key() -> str:
    """Return the API key, or fail fast with an actionable message.

    Read from the process environment only — never from a file in the repo,
    and never logged. This bypasses the SDK's own credential-profile fallback
    chain on purpose: a run must be attributable to a deliberately-set key,
    not to whatever profile happened to be lying around.
    """
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        raise MissingApiKeyError(
            "ANTHROPIC_API_KEY is not set, so the live pipeline cannot run.\n"
            'Set it in PowerShell with:  $env:ANTHROPIC_API_KEY = "sk-ant-..."\n'
            "The offline self-test needs no key:  uv run python -m pipeline "
            "--selftest"
        )
    return key


def strip_code_fences(text: str) -> str:
    """Remove a wrapping markdown fence if the model added one despite orders.

    Only strips a fence that wraps the WHOLE reply — a fence inside the
    content (which the style guide would reject anyway) is left for the
    evaluator to see and judge.
    """
    cleaned = text.strip()
    if not cleaned.startswith("```"):
        return cleaned
    first_newline = cleaned.find("\n")
    if first_newline == -1 or not cleaned.rstrip().endswith("```"):
        return cleaned
    body = cleaned[first_newline + 1 :].rstrip()
    return body[: -len("```")].strip()


class _AnthropicRole:
    """Shared Anthropic client plumbing for the three live roles."""

    def __init__(self, *, model: str | None = None) -> None:
        # Imported here rather than at module top so `--selftest` works even in
        # an environment where the SDK is present but unusable, and so importing
        # this module never touches the network.
        import anthropic

        self.model = model or resolve_model()
        self.calls = 0
        self._client = anthropic.Anthropic(api_key=require_api_key())

    def _complete(self, prompt: str) -> str:
        """Send one prompt, return the concatenated text of the reply."""
        self.calls += 1
        try:
            message = self._client.messages.create(
                model=self.model,
                max_tokens=MAX_TOKENS,
                messages=[{"role": "user", "content": prompt}],
            )
        except Exception as exc:
            # Deliberately broad: transport errors, rate limits and status
            # errors all mean the same thing here — this attempt produced no
            # usable content. Narrowing to the SDK's exception hierarchy would
            # couple the pipeline to SDK version details for no behavioural
            # gain. The SDK does not put the API key in exception text.
            raise RoleCallError(
                f"The model call failed: {type(exc).__name__}: {exc}"
            ) from exc

        parts = [
            block.text
            for block in message.content
            if getattr(block, "type", None) == "text"
        ]
        if not parts:
            raise RoleCallError(
                "The reply contained no text blocks "
                f"(stop_reason={getattr(message, 'stop_reason', 'unknown')})."
            )
        return "\n".join(parts)


class LiveGenerator(_AnthropicRole):
    """The content author. Sees the request and the facts — never the rules."""

    def generate(self, task: StyleTask) -> str:
        content = strip_code_fences(self._complete(build_generator_prompt(task)))
        if not content:
            raise RoleCallError("The generator returned an empty draft.")
        return content


class LiveEvaluator(_AnthropicRole):
    """The LLM judge. Sees the rules and the text — never the request.

    Raises ``VerdictParseError`` (from `verdict.py`) when the reply breaks the
    SCORE/REASON contract; the orchestrator treats that as a transport-class
    failure and retries within budget.
    """

    def __init__(
        self, *, known_rule_ids: frozenset[str], model: str | None = None
    ) -> None:
        super().__init__(model=model)
        self._known_rule_ids = known_rule_ids

    def evaluate(self, task: StyleTask, content: str, rules_block: str) -> Verdict:
        reply = self._complete(build_evaluator_prompt(task, content, rules_block))
        return parse_verdict(reply, self._known_rule_ids)


class LiveRefiner(_AnthropicRole):
    """The fixer. Sees the rules, the neutral need, the text, and the verdict."""

    def refine(
        self, task: StyleTask, content: str, reason: str, rules_block: str
    ) -> str:
        refined = strip_code_fences(
            self._complete(build_refiner_prompt(task, content, reason, rules_block))
        )
        if not refined:
            raise RoleCallError("The refiner returned an empty rewrite.")
        return refined
