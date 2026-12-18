"""Creates the shared LLM client."""
from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI

from src.config import settings


@lru_cache(maxsize=1)
def get_llm() -> ChatGoogleGenerativeAI:
    """Return one reusable Gemini chat model (created on first use)."""
    if not settings.google_api_key:
        raise RuntimeError("GOOGLE_API_KEY is missing. Add it to your .env file.")
    return ChatGoogleGenerativeAI(
        model=settings.model_name,
        temperature=settings.temperature,
        google_api_key=settings.google_api_key,
        max_retries=6,  # waits and retries on rate-limit or network errors
    )