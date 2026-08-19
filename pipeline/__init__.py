"""Golden Hour Style Guide Agent — Generator → Evaluator → Refiner over text.

ELVTR "Multi-Agent AI for Game Development", Assignment #7.

The architectural inversion from Assignment #6, stated once here and enforced
everywhere: #6's evaluator is deliberately NOT a model call, because SALT
triage is a decidable decision tree written down in a GDD. Tone and voice are
NOT decidable, and this assignment explicitly forbids binary pass/fail — so
this evaluator is deliberately an LLM judge returning SCORE + REASON. Same
GER skeleton, opposite evaluator, each for a statable reason.
"""

__version__ = "0.1.0"
