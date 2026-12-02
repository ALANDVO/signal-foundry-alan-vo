"""Deterministic offline scoring algorithm for CRM opportunities.

Provides a provider-agnostic, reproducible score calculation based on
opportunity data. The algorithm is deliberately simple and deterministic:
  score = (amount * probability / 100) + (stage_weight * 1000)
where stage_weight varies by OpportunityStage.
"""

from __future__ import annotations

from typing import Dict

from app.models.opportunity import OpportunityStage


# Stage weights reflect progression value in the sales funnel.
# Higher weights for later stages (negotiation, closed-won) and lower for early stages.
_STAGE_WEIGHTS: Dict[OpportunityStage, int] = {
    OpportunityStage.PROSPECTING: 0,
    OpportunityStage.QUALIFICATION: 1,
    OpportunityStage.PROPOSAL: 2,
    OpportunityStage.NEGOTIATION: 3,
    OpportunityStage.CLOSED_WON: 4,
    OpportunityStage.CLOSED_LOST: 0,
}


def compute_opportunity_score(
    amount: float | None,
    probability: int,
    stage: OpportunityStage,
) -> float:
    """Compute a deterministic score for an opportunity.

    The score combines the expected monetary value (amount * probability / 100)
    with a stage-progression bonus to prioritize opportunities that are further
    along the funnel.

    Args:
        amount: Opportunity amount in currency units (may be None; treated as 0).
        probability: Integer probability percentage (0-100).
        stage: The opportunity's current stage.

    Returns:
        A float score where higher values indicate higher priority.
    """
    expected = (amount or 0.0) * probability / 100.0
    stage_bonus = _STAGE_WEIGHTS[stage] * 1000
    return round(expected + stage_bonus, 2)


def compute_opportunity_scores(
    opportunities: list[OpportunityStage, float, int],
) -> list[float]:
    """Compute scores for a list of opportunities.

    Args:
        opportunities: List of (amount, probability, stage) tuples.

    Returns:
        List of corresponding scores in the same order.
    """
    return [compute_opportunity_score(amt, prob, st) for amt, prob, st in opportunities]
