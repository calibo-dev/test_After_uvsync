from __future__ import annotations

import logging
import time
from typing import Any

from latest_ai_development.agents.agent_utils import extract_final_message_text
from latest_ai_development.agents.metadata_retrieval_agent_builder import (
    build_metadata_retrieval_agent,
)
from latest_ai_development.config.settings import get_stages_config
from latest_ai_development.prompts.prompt_builder import (
    build_metadata_agent_user_prompt,
)
from latest_ai_development.stages.base_stage import BaseStage

logger = logging.getLogger(__name__)


class MetadataRetrievalAgentStage(BaseStage):
    component_name = "metadata_retrieval_agent"

    def __init__(self) -> None:
        self.agent = build_metadata_retrieval_agent()
        self.stage_cfg = get_stages_config()["metadata_retrieval_agent"]

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        flow_run_id = str(inputs.get("flow_run_id") or "unknown").strip() or "unknown"

        logger.info(
            "Metadata retrieval stage started | flow_run_id=%s | component=%s",
            flow_run_id,
            self.component_name,
        )

        started_at = time.perf_counter()
        try:
            user_prompt = build_metadata_agent_user_prompt(self.stage_cfg)
            result = self.agent.invoke(
                {
                    "messages": [
                        {"role": "user", "content": user_prompt},
                    ]
                }
            )
            metadata = extract_final_message_text(result).strip()
        except Exception:
            logger.exception(
                "Metadata retrieval execution failed | flow_run_id=%s | component=%s | elapsed=%.2fs",
                flow_run_id,
                self.component_name,
                time.perf_counter() - started_at,
            )
            raise

        duration = time.perf_counter() - started_at
        logger.info(
            "Metadata retrieval stage completed | flow_run_id=%s | component=%s | metadata_chars=%d | elapsed=%.2fs",
            flow_run_id,
            self.component_name,
            len(metadata),
            duration,
        )

        return {
            "ak_country_metadata": metadata,
        }
