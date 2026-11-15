from langchain_openai import ChatOpenAI

from agents.enums import LLMProvider
from helpers.config import get_settings

PROVIDERS = {
    LLMProvider.OPENROUTER: {
        "base_url": "https://openrouter.ai/api/v1",
        "model": "openrouter/free",
    },
    LLMProvider.COHERE: {
        "base_url": "https://api.cohere.ai/compatibility/v1",
        "model": "command-a-plus-05-2026",
    },
}


def build_llm() -> ChatOpenAI:
    settings = get_settings()
    provider = LLMProvider(settings.LLM_PROVIDER)
    api_keys = {
        LLMProvider.OPENROUTER: settings.OPENROUTER_API_KEY,
        LLMProvider.COHERE: settings.COHERE_API_KEY,
    }
    config = PROVIDERS[provider]

    return ChatOpenAI(
        model=config["model"],
        base_url=config["base_url"],
        api_key=api_keys[provider],
        temperature=0,
    )
