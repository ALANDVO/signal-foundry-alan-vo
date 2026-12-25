"""Tests for the provider-agnostic LLM explanation service."""

import pytest

from app.core.llm import (
    LlmConfig,
    LlmExplanationRequest,
    LlmExplanationResponse,
    generate_explanation,
)


def test_llm_config_creation():
    """Test that LlmConfig can be created with required fields."""
    config = LlmConfig(provider="openai", model="gpt-4o-mini")
    assert config.provider == "openai"
    assert config.model == "gpt-4o-mini"


def test_llm_config_all_fields():
    """Test LlmConfig with all fields including optional ones."""
    config = LlmConfig(
        provider="anthropic",
        model="claude-3 Opus",
        base_url="https://api.anthropic.com",
        api_key="sk-ant-test",
    )
    assert config.provider == "anthropic"
    assert config.model == "claude-3 Opus"
    assert config.base_url == "https://api.anthropic.com"
    assert config.api_key == "sk-ant-test"


def test_generate_explanation_basic():
    """Test basic explanation generation."""
    config = LlmConfig(provider="openai", model="gpt-4o-mini")
    request = LlmExplanationRequest(
        opportunity_name="Test Deal",
        stage="proposal",
        amount=25000.0,
        probability=40,
        score=12000.0,
    )
    response = generate_explanation(config, request)
    assert isinstance(response, LlmExplanationResponse)
    assert response.provider == "openai"
    assert response.model == "gpt-4o-mini"
    assert "Test Deal" in response.explanation
    assert "proposal" in response.explanation
    assert "$25,000" in response.explanation or "$25000" in response.explanation


def test_generate_explanation_with_context():
    """Test explanation generation with context."""
    config = LlmConfig(provider="openai", model="gpt-4o-mini")
    request = LlmExplanationRequest(
        opportunity_name="Test Deal",
        stage="proposal",
        amount=25000.0,
        probability=40,
        score=12000.0,
        context="Medium-sized tech company looking to expand",
    )
    response = generate_explanation(config, request)
    assert "Context:" in response.explanation
    assert "Medium-sized tech company" in response.explanation


def test_generate_explanation_different_stages():
    """Test explanation generation with different stages."""
    config = LlmConfig(provider="openai", model="gpt-4o-mini")
    stages = [
        "prospecting",
        "qualification",
        "proposal",
        "negotiation",
        "closed_won",
        "closed_lost",
    ]
    for stage in stages:
        request = LlmExplanationRequest(
            opportunity_name="Test Deal",
            stage=stage,
            amount=10000.0,
            probability=50,
            score=5000.0,
        )
        response = generate_explanation(config, request)
        assert "Test Deal" in response.explanation
        assert stage in response.explanation


def test_llm_explanation_response_fields():
    """Test LlmExplanationResponse has all expected fields."""
    config = LlmConfig(provider="openai", model="gpt-4o-mini")
    request = LlmExplanationRequest(
        opportunity_name="Test Deal",
        stage="proposal",
        amount=25000.0,
        probability=40,
        score=12000.0,
    )
    response = generate_explanation(config, request)
    assert hasattr(response, "explanation")
    assert hasattr(response, "provider")
    assert hasattr(response, "model")
    # tokens_used is optional and may be None
    assert response.tokens_used is None  # Default is None
