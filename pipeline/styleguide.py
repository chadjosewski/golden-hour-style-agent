"""Load the style guide and hand its rules to the prompts — from one file.

`STYLE_GUIDE.md` is both the graded document and the runtime ruleset. The
Evaluator and Refiner prompts embed the text between the RULES markers of that
exact file, so the rules a grader reads and the rules the judge enforces are
the same bytes. There is no second copy to drift.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
STYLE_GUIDE_PATH = REPO_ROOT / "STYLE_GUIDE.md"

RULES_BEGIN = "<!-- RULES:BEGIN -->"
RULES_END = "<!-- RULES:END -->"

# A rule ID is one family letter and one digit: T1..T4, V1..V5, F1..F4, P1..P2.
# The verdict parser uses the same pattern to read violations back out of the
# evaluator's REASON, which is what makes the breaker's no-progress check work.
RULE_ID_PATTERN = re.compile(r"\b([TVFP]\d)\b")


class StyleGuideError(RuntimeError):
    """The style guide file is missing or its RULES block is malformed."""


def load_rules_block(path: Path = STYLE_GUIDE_PATH) -> str:
    """Return the verbatim text between the RULES markers.

    Fails loudly rather than degrading: a pipeline that silently ran with an
    empty ruleset would accept everything and look like it was working.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise StyleGuideError(f"Cannot read the style guide at {path}: {exc}") from exc

    begin = text.find(RULES_BEGIN)
    end = text.find(RULES_END)
    if begin == -1 or end == -1 or end <= begin:
        raise StyleGuideError(
            f"{path.name} does not contain a well-formed "
            f"{RULES_BEGIN} … {RULES_END} block."
        )

    block = text[begin + len(RULES_BEGIN) : end].strip()
    if not block:
        raise StyleGuideError(f"The RULES block in {path.name} is empty.")
    return block


def rule_ids(rules_block: str) -> frozenset[str]:
    """Every rule ID defined in the rules block (bold-heading occurrences).

    Reads only the `**T1 — …**` definition lines rather than every mention, so
    a rule cross-referencing another rule does not double-count it.
    """
    ids = frozenset(
        match.group(1)
        for match in re.finditer(r"\*\*([TVFP]\d)\s*—", rules_block)
    )
    if not ids:
        raise StyleGuideError(
            "No rule IDs found in the RULES block — expected bold headings "
            "like '**T1 — …**'."
        )
    return ids
