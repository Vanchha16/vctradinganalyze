"""Strategies that decide by fixed rules and have no confidence score.

Their signals store `confidence = 0`, meaning "not applicable", never "0%".
Every place that shows or groups confidence reads this one tuple, so a new
rule-based strategy is added once. The website keeps the same list in
`frontend/lib/signal-confidence.ts` (`RULE_BASED_STRATEGIES`).
"""

from app.services.smc_crt.execution_safety import SMC_STRATEGY_NAME
from app.services.smc_crt_v2.rules import STRATEGY_NAME as SMC_V2_STRATEGY_NAME

#: smc-ict-crt-v1 (ADR-183) and smc-ict-crt-v2 design A (ADR-185).
RULE_BASED_STRATEGIES: tuple[str, ...] = (SMC_STRATEGY_NAME, SMC_V2_STRATEGY_NAME)
