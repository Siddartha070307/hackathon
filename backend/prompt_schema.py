from typing import Literal

from pydantic import BaseModel, Field, field_validator

SYSTEM_PROMPT = """You are a concise text analysis assistant.
Return ONLY valid JSON matching this exact schema:
{
  "summary": "A clear 1-2 sentence summary of the input text.",
  "items": ["Key point or action item 1", "Key point or action item 2"]
}
Rules:
- "summary" must be a non-empty string.
- "items" must be a non-empty array of concise strings.
- Do not include markdown fences or extra keys."""


def build_user_prompt(text: str) -> str:
    """Format the input text for the analysis prompt."""
    return f"Analyze the following text:\n\n{text}"


class AnalyzeRequest(BaseModel):
    """Incoming payload for POST /analyze."""

    text: str = Field(..., min_length=1, max_length=10000)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("text must not be empty")
        return stripped


class LLMOutput(BaseModel):
    """Validated JSON structure returned by the LLM."""

    summary: str = Field(..., min_length=1)
    items: list[str] = Field(..., min_length=1)

    @field_validator("summary")
    @classmethod
    def clean_summary(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("summary must not be empty")
        return stripped

    @field_validator("items")
    @classmethod
    def clean_items(cls, value: list[str]) -> list[str]:
        cleaned = [item.strip() for item in value if item and item.strip()]
        if not cleaned:
            raise ValueError("items must contain at least one non-empty string")
        return cleaned


class AnalyzeResponse(LLMOutput):
    """API response returned by POST /analyze."""

    source: Literal["primary", "fallback", "mock"]
