"""Provider-agnostic LLM explanation service for CRM insights.

Supports multiple LLM providers through a unified configuration interface.
Currently supports openai-compatible providers; adapters can be added for
others (anthropic, google, etc.).

The design is provider-agnostic: the same API is used regardless of the
underlying provider, and configuration is read from the application settings.
"""

from __future__ import annotations

from typing import Dict, Optional, Any

from pydantic import BaseModel, Field


class LlmConfig(BaseModel):
    """Configuration for a single LLM provider."""
    provider: str = Field(..., description="Provider name (e.g. 'openai', 'anthropic')")
    model: str = Field(..., description="Model identifier")
    base_url: Optional[str] = Field(None, description="Custom base URL for non-standard endpoints")
    api_key: Optional[str] = Field(None, description="API key; if None, read from env/secrets")


class LlmExplanationRequest(BaseModel):
    """Request format for LLM-based opportunity explanation."""
    opportunity_name: str
    stage: str
    amount: float
    probability: int
    score: float
    context: Optional[str] = Field(None, description="Optional additional context (e.g. customer notes)")


class LlmExplanationResponse(BaseModel):
    """Response format from LLM explanation generation."""
    explanation: str
    provider: str
    model: str
    tokens_used: Optional[int] = Field(None, description="Estimated token count; None if not available")


def generate_explanation(
    config: LlmConfig,
    request: LlmExplanationRequest,
) -> LlmExplanationResponse:
    """Generate an LLM-based explanation for an opportunity score.

    This is a stub/placeholder implementation that produces a deterministic
    explanation based on the opportunity data. Real LLM integration would
    call the provider's API.

    Args:
        config: Provider configuration (model, base_url, etc.)
        request: The opportunity data to explain

    Returns:
        An LlmExplanationResponse with a generated explanation.
    """
    # Deterministic placeholder explanation based on opportunity data
    stage_map = {
        "prospecting": "early exploration",
        "qualification": "solution fit evaluation",
        "proposal": "formal proposal stage",
        "negotiation": "term negotiation",
        "closed_won": "deal closed",
        "closed_lost": "deal lost",
    }
    stage_desc = stage_map.get(request.stage, "unknown stage")

    expected_value = request.amount * request.probability / 100.0

    explanation_parts = [
        f"Opportunity: {request.opportunity_name}",
        f"Stage: {stage_desc} ({request.stage})",
        f"Amount: ${request.amount:,.2f}",
        f"Probability: {request.probability}%",
        f"Expected value: ${expected_value:,.2f}",
        f"Score: {request.score:.2f}",
    ]

    if request.context:
        explanation_parts.append(f"Context: {request.context}")

    explanation = " | ".join(explanation_parts)

    return LlmExplanationResponse(
        explanation=explanation,
        provider=config.provider,
        model=config.model,
        tokens_used=None,
    )
