from latest_ai_development.stages.metadata_retrieval_agent_stage import (
    MetadataRetrievalAgentStage,
)
from latest_ai_development.stages.query_execution_agent_stage import (
    QueryExecutionAgentStage,
)
from latest_ai_development.stages.response_generation_agent_stage import (
    ResponseGenerationAgentStage,
)
from latest_ai_development.stages.sql_generation_agent_stage import SqlGenerationAgentStage


STAGE_REGISTRY = {
    "metadata_retrieval_agent": MetadataRetrievalAgentStage,
    "sql_generation_agent": SqlGenerationAgentStage,
    "query_execution_agent": QueryExecutionAgentStage,
    "response_generation_agent": ResponseGenerationAgentStage,
}