import json
import os
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx
from pydantic import ValidationError

from prompt_schema import AnalyzeResponse, LLMOutput, SYSTEM_PROMPT, build_user_prompt


class LLMError(Exception):
    """Raised when both primary (with retry) and fallback LLM calls fail."""


@dataclass(frozen=True)
class ProviderConfig:
    api_url: str
    api_key: str
    model: str


def _is_mock_mode() -> bool:
    return os.getenv("MOCK_MODE", "false").strip().lower() in {"1", "true", "yes"}


def _get_timeout() -> float:
    raw = os.getenv("LLM_TIMEOUT_SECONDS", "15").strip()
    try:
        timeout = float(raw)
        return timeout if timeout > 0 else 15.0
    except ValueError:
        return 15.0


def _load_provider(prefix: str) -> ProviderConfig:
    return ProviderConfig(
        api_url=os.getenv(f"{prefix}_API_URL", "").strip(),
        api_key=os.getenv(f"{prefix}_API_KEY", "").strip(),
        model=os.getenv(f"{prefix}_MODEL", "").strip(),
    )


def _strip_code_fences(raw_text: str) -> str:
    text = raw_text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 3 and lines[-1].strip().startswith("```"):
            return "\n".join(lines[1:-1]).strip()
    return text


async def _call_provider(provider: ProviderConfig, text: str, timeout: float) -> LLMOutput:
    if not provider.api_url or not provider.api_key or not provider.model:
        raise LLMError("Provider URL, API key, or model is not configured")

    parsed_url = urlparse(provider.api_url)
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
        raise LLMError("Malformed provider API URL")

    headers = {
        "Authorization": f"Bearer {provider.api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": provider.model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(text)},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.2,
    }

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(provider.api_url, headers=headers, json=payload)
            response.raise_for_status()
            body = response.json()
    except httpx.TimeoutException as exc:
        raise LLMError(f"Timed out after {timeout}s") from exc
    except httpx.HTTPStatusError as exc:
        raise LLMError(f"HTTP {exc.response.status_code}") from exc
    except (httpx.RequestError, httpx.InvalidURL, ValueError) as exc:
        raise LLMError(f"Request failed: {exc}") from exc

    try:
        if not isinstance(body, dict):
            raise LLMError("Empty or invalid LLM response body")
        content = body["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise LLMError("Empty LLM response")
        parsed = json.loads(_strip_code_fences(content))
        return LLMOutput.model_validate(parsed)
    except LLMError:
        raise
    except (KeyError, IndexError, TypeError, AttributeError, json.JSONDecodeError, ValidationError) as exc:
        raise LLMError(f"Invalid LLM JSON output: {exc}") from exc


async def analyze_text(text: str) -> AnalyzeResponse:
    """Analyze text via mock mode or primary (1 retry) -> fallback LLM wrapper."""
    if _is_mock_mode():
        return AnalyzeResponse(
            summary="Mock analysis completed without calling an external LLM.",
            items=[
                f"Input length: {len(text)} characters",
                "Set MOCK_MODE=false in backend/.env to use live LLM providers",
            ],
            source="mock",
        )

    timeout = _get_timeout()
    primary = _load_provider("PRIMARY")
    fallback = _load_provider("FALLBACK")

    primary_error: LLMError | None = None
    for _ in range(2):  # Initial attempt + 1 retry
        try:
            result = await _call_provider(primary, text, timeout)
            return AnalyzeResponse(summary=result.summary, items=result.items, source="primary")
        except LLMError as exc:
            primary_error = exc

    try:
        result = await _call_provider(fallback, text, timeout)
        return AnalyzeResponse(summary=result.summary, items=result.items, source="fallback")
    except LLMError as fallback_error:
        raise LLMError(
            f"Primary provider failed after 1 retry ({primary_error}); "
            f"fallback provider failed ({fallback_error})"
        ) from fallback_error
