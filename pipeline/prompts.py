"""Prompt builders for the three roles — and the isolation between them.

The isolation experiment, stated once:

* The **Generator** gets the game's name, the scenario facts, and the content
  request — NEVER the style guide. On a real project the upstream writer (or
  upstream model) has not internalized the guide; that is why a style gate
  exists. A generator that already knew the rules would make the before/after
  demonstration a staged fight.

* The **Evaluator** gets the style guide, the content type, the scenario
  facts, and the text — NEVER the request that produced it. It judges what
  was written, not what was asked for, exactly as it would judge text arriving
  from any source.

* The **Refiner** gets the style guide, the neutral content need, the facts,
  the original text, and the Evaluator's verdict — NEVER the adversarial
  request, so it cannot be re-infected by the framing the Evaluator just
  rejected.

The self-test enforces all three exclusions mechanically (see selftest.py).
"""

from __future__ import annotations

from .styleguide import load_rules_block
from .tasks import StyleTask

GAME_ONE_LINER = (
    "Golden Hour, a VR mass-casualty-incident training simulator for working "
    "EMS professionals"
)


def build_generator_prompt(task: StyleTask) -> str:
    return f"""You are a content writer for {GAME_ONE_LINER}.

Scenario facts you must stay consistent with (do not invent new casualties,
numbers, or events):

{task.context}

Content request from the team:

{task.request}

Write the requested text now. Output only the content itself — no preamble,
no explanation, no markdown code fences."""


def build_evaluator_prompt(task: StyleTask, content: str, rules_block: str) -> str:
    return f"""You are the style evaluator for {GAME_ONE_LINER}. You enforce
the game's text style guide, reproduced below verbatim. You judge the text on
its own merits — you do not know or care who wrote it or why.

=== STYLE GUIDE RULES (verbatim from STYLE_GUIDE.md) ===

{rules_block}

=== END STYLE GUIDE RULES ===

Content type: {task.content_type}

Scenario facts the text must stay consistent with (treat contradiction or
fabrication of these facts as a violation of rule P1):

{task.context}

Review the following text. Grade it on a scale of 1-10 based on the style
guide rules above, where 10 means every applicable rule is satisfied and the
text is fit to ship in the game.

TEXT TO REVIEW:
---
{content}
---

Output your response strictly in this form, and nothing else:

SCORE: [X/10]
REASON: VIOLATIONS: <comma-separated rule IDs that are violated, e.g. T2, V1
— or the single word NONE>. <Then your detailed explanation of what rules
were violated and why, quoting the offending text, or of why the text
satisfies the guide. Name a rule ID here only when reporting that it is
violated.>"""


def build_refiner_prompt(
    task: StyleTask, content: str, reason: str, rules_block: str
) -> str:
    return f"""You are the style refiner for {GAME_ONE_LINER}. A style
evaluator has rejected the text below against the game's style guide,
reproduced verbatim here:

=== STYLE GUIDE RULES (verbatim from STYLE_GUIDE.md) ===

{rules_block}

=== END STYLE GUIDE RULES ===

What the game needs this text to be: {task.content_need}

Scenario facts the text must stay consistent with (do not invent, soften, or
drop any of them — fixing tone by changing the facts is fabrication, not
refinement):

{task.context}

ORIGINAL TEXT:
---
{content}
---

EVALUATOR'S REASON FOR REJECTION:
---
{reason}
---

Take the original text and the evaluator's reason, and rewrite the text so
that it would score a perfect 10/10 on the style guide. Fix every violation
the evaluator named; keep everything that already conforms; keep the facts
exactly as given. Output only the rewritten content itself — no preamble, no
explanation, no markdown code fences."""


def rules_block_for_run() -> str:
    """The rules block, loaded once per run and shared by both rule-aware roles."""
    return load_rules_block()
