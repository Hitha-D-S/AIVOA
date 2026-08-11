"""
services/groq_client.py — Groq API wrapper.

Design: Two model tiers with graceful fallback.

  Primary extraction model : gemma2-9b-it (as per assignment spec)
  Fallback extraction model : llama-3.1-8b-instant (if gemma2-9b-it is deprecated)
  Reasoning model          : llama-3.3-70b-versatile (for risk/CAPA/root cause)

The assignment explicitly requires gemma2-9b-it for extraction.
If Groq has deprecated it (they periodically do), we catch the model-not-found
error and automatically retry with llama-3.1-8b-instant so the pipeline keeps
working without manual intervention.

`call_with_json_output` is the core helper: it appends an explicit JSON-only
instruction, calls the model, and returns the parsed dict. On JSON parse
failure it retries once with a stricter prompt.
"""
import json
import re
import logging
from groq import Groq
from app.config import settings

logger = logging.getLogger(__name__)

# Groq client — single instance shared across all model calls
_groq = Groq(api_key=settings.groq_api_key)

# Models that indicate the primary model is unavailable (deprecated/not found)
_MODEL_UNAVAILABLE_INDICATORS = (
    "model_not_found",
    "decommissioned",
    "deprecated",
    "does not exist",
    "not found",
)

# Fallback extraction model if gemma2-9b-it is not available
_EXTRACTION_FALLBACK_MODEL = "llama-3.1-8b-instant"


def _extract_json(text: str) -> dict:
    """
    Extract JSON from a model response that may contain surrounding prose.
    Tries direct parse first; falls back to regex extraction of {...} block.
    """
    text = text.strip()
    # Direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Regex fallback: find the largest {...} block
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    raise ValueError(f"Could not extract JSON from model response: {text[:300]}")


def call_extraction_model(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.1,
) -> dict:
    """
    Call the extraction model. Tries the primary model (gemma2-9b-it by default)
    first. If Groq returns a deprecation/not-found error, automatically falls back
    to llama-3.1-8b-instant and logs a warning so the operator knows to update
    the .env configuration.
    """
    try:
        return _call_with_json_output(
            model=settings.extraction_model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
        )
    except Exception as e:
        error_str = str(e).lower()
        if any(indicator in error_str for indicator in _MODEL_UNAVAILABLE_INDICATORS):
            logger.warning(
                f"Primary extraction model '{settings.extraction_model}' unavailable "
                f"({e}). Falling back to '{_EXTRACTION_FALLBACK_MODEL}'. "
                f"Update EXTRACTION_MODEL in .env to suppress this warning."
            )
            return _call_with_json_output(
                model=_EXTRACTION_FALLBACK_MODEL,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=temperature,
            )
        raise


def call_reasoning_model(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.3,
) -> dict:
    """
    Call the reasoning model (llama-3.3-70b-versatile).
    Used for risk assessment, root cause analysis, and CAPA generation.
    """
    return _call_with_json_output(
        model=settings.reasoning_model,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=temperature,
    )


def call_reasoning_model_text(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.4,
) -> str:
    """
    Call the reasoning model expecting a plain text response (not JSON).
    Used for generating the copilot's conversational confirmation messages.
    """
    response = _groq.chat.completions.create(
        model=settings.reasoning_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
        max_tokens=512,
    )
    return response.choices[0].message.content.strip()


def _call_with_json_output(
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
) -> dict:
    """Internal: calls model, parses JSON, retries once on failure."""
    json_instruction = (
        "\n\nIMPORTANT: Your response MUST be a single valid JSON object only. "
        "No markdown fences, no explanation, no surrounding text. Just the JSON."
    )

    for attempt in range(2):
        extra = json_instruction if attempt == 1 else ""
        try:
            response = _groq.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt + extra},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_tokens=2048,
            )
            raw = response.choices[0].message.content
            return _extract_json(raw)
        except Exception as e:
            if attempt == 1:
                logger.error(f"Groq call failed after 2 attempts: {e}")
                raise
            logger.warning(f"Groq attempt {attempt + 1} failed: {e}. Retrying...")
