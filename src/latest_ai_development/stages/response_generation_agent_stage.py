from __future__ import annotations

import logging
import time
from typing import Any

from latest_ai_development.chains.response_generation_agent_chain_builder import (
    build_response_generation_chain,
)
from latest_ai_development.config.settings import get_stages_config
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class ResponseGenerationAgentStage(BaseStage):
    component_name = "response_generation_agent"

    def __init__(self) -> None:
        self.chain = build_response_generation_chain()
        self.stage_cfg = get_stages_config()["response_generation_agent"]

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"

        user_query = str(inputs.get("user_natural_language_query") or "").strip()

        if not user_query:
            logger.error(
                "Response generation stage validation failed | flow_run_id=%s | component=%s | missing=user_natural_language_query",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: user_natural_language_query")

        logger.info(
            "Response generation stage started | flow_run_id=%s | component=%s",
            flow_run_id,
            self.component_name,
        )

        started_at = time.perf_counter()
        try:
            result = self.chain.invoke(
                {
                    "user_natural_language_query": user_query,
                    "validated_sql_query": str(inputs.get("validated_sql_query") or ""),
                    "validation_message": str(inputs.get("validation_message") or ""),
                    "query_results": str(inputs.get("query_results") or ""),
                    "execution_error": str(inputs.get("execution_error") or ""),
                    "current_year": str(inputs.get("current_year") or ""),
                    "knowledge_context": str(inputs.get("knowledge_context") or ""),
                }
            )
        except Exception:
            logger.exception(
                "Response generation stage execution failed | flow_run_id=%s | component=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                time.perf_counter() - started_at,
            )
            raise

        duration = time.perf_counter() - started_at
        logger.info(
            "Response generation stage completed | flow_run_id=%s | component=%s | response_chars=%d | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            len(result or ""),
            duration,
        )

        return {
            "user_friendly_response": str(result or "").strip(),
        }
