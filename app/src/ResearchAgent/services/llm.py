from __future__ import annotations

from typing import Type, TypeVar

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel

from app.src.ResearchAgent.config.settings import settings

T = TypeVar("T", bound=BaseModel)


def get_llm() -> ChatGroq:
    return ChatGroq(
        model=settings.llm.model,
        temperature=settings.llm.temperature,
        max_tokens=settings.llm.max_tokens,
        timeout=settings.llm.timeout,
        max_retries=settings.llm.max_retries,
    )


def structured_invoke(schema: Type[T], system_prompt: str, user_prompt: str) -> T:
    """
    ChatGroq + LangChain structured output.
    Raises on failure; nodes catch and record the error.
    """
    llm = get_llm().with_structured_output(schema)
    return llm.invoke(
        [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]
    )