# Workflow and Agent Documentation

## Overview

This repository implements a **fast, deterministic FastAPI → LangChain workflow** that answers natural language questions about the `ak_country` Snowflake table. It orchestrates **four sequential agents** that pass structured metadata, SQL, execution results, and formatted responses through a shared context.

## Workflow Pattern

The workflow order is defined in `src/latest_ai_development/config/workflow.yaml` and executes the following stages:

1. **metadata_retrieval_agent** – collects live `ak_country` metadata via the generated `DisCountryAgenticTool`.
2. **sql_generation_agent** – validates the user request and metadata, emitting one read-only, ak_country-only SQL query and a validation note.
3. **query_execution_agent** – runs the validated SQL via `DisCountryAgenticTool`, returning the raw results or execution errors.
4. **response_generation_agent** – builds a concise natural language answer referencing query results, validation messages, and errors.

Each stage class inherits from `BaseStage`, validates required canonical inputs, and returns the canonical output keys defined in the stage contract.

## Stage Reference

| Stage | Purpose | Inputs | Outputs | Tool Usage |
| --- | --- | --- | --- | --- |
| `metadata_retrieval_agent` | Discover ak_country metadata for downstream validation. | _(none from caller)_ | `ak_country_metadata` | DisCountryAgenticTool (metadata mode) |
| `sql_generation_agent` | Generate and validate a single SQL SELECT query that respects ak_country schema + complexity limits. | `user_natural_language_query`, `ak_country_metadata`, `current_year`, `knowledge_context` | `validated_sql_query`, `validation_message` | None (chain with StrOutputParser) |
| `query_execution_agent` | Execute the validated query and return raw rows or errors. | `validated_sql_query`, `ak_country_metadata` | `query_results`, `execution_error` | DisCountryAgenticTool (query execution) |
| `response_generation_agent` | Provide a user-friendly response summarizing results or communicating failures. | `user_natural_language_query`, `validated_sql_query`, `validation_message`, `query_results`, `execution_error`, `current_year`, `knowledge_context` | `user_friendly_response` | None (StrOutputParser chain) |

## Agents & Chains

- `agents/metadata_retrieval_agent_builder.py` builds the agent that calls the generated Snowflake tool for metadata discovery.
- `chains/sql_generation_agent_chain_builder.py` assembles a JSON output chain that validates SQL with `JsonOutputParser`.
- `agents/query_execution_agent_builder.py` executes the validated SQL via the same Snowflake tool and uses helper parsers to normalize JSON responses.
- `chains/response_generation_agent_chain_builder.py` formats the final user response using a `StrOutputParser` chain.

The stage implementations live under `src/latest_ai_development/stages/` and call these builders while enforcing canonical input/output names.

## Execution Model

- FastAPI `/ask` accepts a single field: `user_natural_language_query` (optionally `knowledge_context`).
- FastAPI logs the `flow_run_id` for each request and returns `flow_run_id` plus `user_friendly_response` from the final stage.
- LangSmith tracing is wired via `src/latest_ai_development/config/stages.yaml` and the tracing utilities in `src/latest_ai_development/tracing.py`.

## Tools

- `DisCountryAgenticTool` (generated tool in `src/latest_ai_development/tools/`) provides two modes: metadata discovery and SQL execution. It handles Snowflake connections, pandas result formatting, and enforces read-only behavior. It is registered via `tools/tool_registry.py` and used only by the metadata retrieval and query execution agents.
- `custom_tool.py` remains as a reference example and is not used by the new workflow.

## Inputs & Outputs

- **Caller input**: `user_natural_language_query` (string), optional `knowledge_context` (string).
- **Final output**: `user_friendly_response` (string) returned by `/ask` along with `flow_run_id`.
- **No stage writes files**; the workflow runs entirely in memory, and outputs flow through the shared context dictionary.

## Tracing & Observability

- LangSmith tracing occurs when `TRACING_BACKEND=LANGSMITH` and consumes `LANGSMITH_API_KEY_SECRET` or `LANGCHAIN_API_KEY_SECRET`.
- Each stage is wrapped with `trace_stage_execution(...)`, and the workflow root is decorated with `@trace_workflow()` for end-to-end visibility.

## Additional Notes

- There is no persisted `report.md` output anymore. All answers flow through the API response.
- Stage configuration is stored in `src/latest_ai_development/config/stages.yaml`, so editing prompts, instructions, or model configs should be done there.
- The Snowflake tool uses environment variables prefixed with `DISCOUNTRYAGENTICTOOL` to override generated defaults; the PAT secret is mandatory for runtime execution.
