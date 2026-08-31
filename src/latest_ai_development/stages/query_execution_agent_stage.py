from __future__ import annotations

import logging
import time
from typing import Any

from langchain_core.output_parsers import JsonOutputParser

from latest_ai_development.agents.agent_utils import extract_final_message_text
from latest_ai_development.agents.query_execution_agent_builder import (
    build_query_execution_agent,
)
from latest_ai_development.config.settings import get_stages_config
from latest_ai_development.prompts.prompt_builder import (
    build_query_execution_agent_user_prompt,
)
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class QueryExecutionAgentStage(BaseStage):
    component_name = "query_execution_agent"

    def __init__(self) -> None:
        self.agent = build_query_execution_agent()
        self.stage_cfg = get_stages_config()["query_execution_agent"]
        self._parser = JsonOutputParser()

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"

        validated_sql_query = str(inputs.get("validated_sql_query") or "").strip()
        metadata = str(inputs.get("ak_country_metadata") or "").strip()

        if not validated_sql_query:
            logger.error(
                "Query execution stage validation failed | flow_run_id=%s | component=%s | missing=validated_sql_query",
                flow_run_id,
                self.component_name,
            )
            raise ValueError("Missing required input: validated_sql_query")

        logger.info(
            "Query execution stage started | flow_run_id=%s | component=%s",
            flow_run_id,
            self.component_name,
        )

        started_at = time.perf_counter()
        format_instructions = self._parser.get_format_instructions()
        prompt = build_query_execution_agent_user_prompt(
            self.stage_cfg,
            validated_sql_query,
            metadata,
            format_instructions,
        )

        try:
            result = self.agent.invoke(
                {
                    "messages": [
                        {"role": "user", "content": prompt},
                    ]
                }
            )
            payload = extract_final_message_text(result)
            try:
                parsed = self._parser.parse(payload or "")
            except Exception as parse_exc:
                logger.warning(
                    "Query execution parsing failed | flow_run_id=%s | component=%s | error=%s",
                    flow_run_id,
                    self.component_name,
                    parse_exc,
                )
                parsed = {
                    "query_results": "",
                    "execution_error": f"Failed to parse query execution output: {parse_exc}",
                }
        except Exception:
            logger.exception(
                "Query execution stage execution failed | flow_run_id=%s | component=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                time.perf_counter() - started_at,
            )
            raise

        duration = time.perf_counter() - started_at

        duration = time.perf_counter() - started_at
        logger.info(
            "Query execution stage completed | flow_run_id=%s | component=%s | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            duration,
        )

        query_results = parsed.get("query_results")
        execution_error = parsed.get("execution_error")

        return {
            "query_results": str(query_results or "").strip(),
            "execution_error": str(execution_error or "").strip(),
        }
