from __future__ import annotations

from typing import Any

from langchain.agents import create_agent

from latest_ai_development.config.settings import get_stages_config
from latest_ai_development.llm.llm_factory import get_llm, get_fallback_llms
from latest_ai_development.llm.model_attempt_logging import (
    LoggedModelFallbackMiddleware,
    ModelAttemptLoggingMiddleware,
    get_model_attempts,
)
from latest_ai_development.prompts.prompt_builder import build_agent_system_prompt
from latest_ai_development.tools.dis_country_agentic_tool import DisCountryAgenticTool


def build_metadata_retrieval_agent() -> Any:
    stages_config = get_stages_config()
    stage_cfg = stages_config.get("metadata_retrieval_agent")

    if not stage_cfg:
        raise ValueError("Missing 'metadata_retrieval_agent' configuration in stages.yaml")

    model_config = stage_cfg.get("model")
    primary_attempt, fallback_attempts = get_model_attempts(
        "metadata_retrieval_agent",
        model_config,
    )
    primary_llm = get_llm(model_config, section="primary")
    fallback_llms = get_fallback_llms(model_config)

    middleware = []
    if fallback_llms:
        middleware.append(
            LoggedModelFallbackMiddleware(
                primary_attempt,
                fallback_attempts,
                fallback_llms[0],
                *fallback_llms[1:],
            )
        )
    else:
        middleware.append(ModelAttemptLoggingMiddleware(primary_attempt))

    return create_agent(
        model=primary_llm,
        tools=[DisCountryAgenticTool()],
        system_prompt=build_agent_system_prompt(stage_cfg),
        middleware=middleware,
        name="metadata_retrieval_agent",
    )
