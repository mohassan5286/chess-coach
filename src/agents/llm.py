from langchain_openai import ChatOpenAI

from agents.enums import LLMProvider
from core.config import get_settings

PROVIDERS = {
    LLMProvider.OPENROUTER: {
        "base_url": "https://openrouter.ai/api/v1",
        "model": "openrouter/free",
        "key": "OPENROUTER_API_KEY",
    },
    LLMProvider.COHERE: {
        "base_url": "https://api.cohere.ai/compatibility/v1",
        "model": "command-a-plus-05-2026",
        "key": "COHERE_API_KEY",
    },
}


def build_llm() -> ChatOpenAI:
    settings = get_settings()
    provider = PROVIDERS[LLMProvider(settings.LLM_PROVIDER)]

    return ChatOpenAI(
        model=provider["model"],
        base_url=provider["base_url"],
        api_key=getattr(settings, provider["key"]),
        temperature=0,
    )
