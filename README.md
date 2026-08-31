# NOTE

- This document is provided as a **starter template only**.
- Customers must review, update, and validate this content to ensure it meets their **functional, security, compliance, and operational requirements** before deployment.

# LangChain Python Country Data Workflow

## 1. Project Overview

This project exposes a FastAPI-rendered LangChain workflow that answers natural language questions about the `ak_country` table. The workflow is a **four-stage pipeline** that:

1. Retrieves the current `ak_country` metadata.
2. Validates user queries against that metadata and composes a single read-only SQL SELECT statement.
3. Executes the validated SQL via the generated `DisCountryAgenticTool` (Snowflake).
4. Formats the raw results or errors into a concise user-friendly answer returned directly by the `/ask` endpoint.

The workflow never persists outputs to disk; it only returns the final answer in the API response.

### Tech Stack

| Technology / Framework | Version / Note |
| --- | --- |
| Python | `>=3.11,<3.13` |
| LangChain | `>=0.3.20` |
| FastAPI | `>=0.115.8` |
| Uvicorn | `>=0.34.0` |
| Snowflake Connector | `snowflake-connector-python>=3.10.0` |
| pandas | `>=2.0.0` |
| dotenv | (for env loading) |

- **LangSmith tracing:** configurable via `TRACING_BACKEND=LANGSMITH`, `LANGSMITH_API_KEY_SECRET`, `LANGCHAIN_API_KEY_SECRET`, and `LANGSMITH_PROJECT`.
- **Tool integration:** uses the generated `DisCountryAgenticTool` for both metadata discovery and query execution.

## 2. Project Structure Highlights

```bash
src/
├── latest_ai_development/
│   ├── agents/                    # Tool-calling agent builders (metadata retrieval & query execution)
│   ├── chains/                    # Chain builders (SQL generation, response formatting)
│   ├── config/
│   │   ├── settings.py            # Runtime settings and path helpers
│   │   ├── workflow.yaml          # Workflow stage order & execution config
│   │   ├── stages.yaml            # Stage prompts, instructions, models, and tracing metadata
│   │   └── validators.py          # Startup validation logic
│   ├── prompts/                   # Prompt builder helpers for every stage
│   ├── stages/                    # BaseStage + generated stage implementations & registry
│   ├── tools/                     # Tool definitions (DisCountryAgenticTool, custom tool helpers)
│   ├── workflow.py                # Workflow controller and LangSmith tracing instrumentation
│   └── main.py                    # FastAPI app, /health, /ask, and CLI entrypoint
├── AGENTS.md                      # Updated workflow/agent documentation
├── README.md                      # Project overview, dependencies, API docs, and tool guidance
├── .env.example                  # Environment hints for tool secrets
├── pyproject.toml                # Dependency and metadata declarations (includes Snowflake and pandas)
└── uv.lock                        # Locked dependency graph (managed by main agent)
```

## 3. Workflow Stages

| Stage | Description | Inputs | Outputs | Tools |
| --- | --- | --- | --- | --- |
| `metadata_retrieval_agent` | Fetches live `ak_country` metadata via `DisCountryAgenticTool`. | *(none)* | `ak_country_metadata` | DisCountryAgenticTool |
| `sql_generation_agent` | Validates the user query and metadata before emitting a single read-only SQL query. | `user_natural_language_query`, `ak_country_metadata` | `validated_sql_query`, `validation_message` | (no tools) |
| `query_execution_agent` | Executes the SQL query via `DisCountryAgenticTool`, returning either results or errors. | `validated_sql_query` | `query_results`, `execution_error` | DisCountryAgenticTool |
| `response_generation_agent` | Synthesizes user-friendly text describing the query outcome or failure. | `user_natural_language_query`, `validated_sql_query`, `validation_message`, `query_results`, `execution_error` | `user_friendly_response` | (no tools) |

Each stage uses the shared context dictionary, and the workflow orchestrator runs them sequentially (`metadata_retrieval_agent → sql_generation_agent → query_execution_agent → response_generation_agent`).

## 4. Key Files

- **`src/latest_ai_development/main.py`** – Defines the FastAPI `/health` and `/ask` endpoints plus CLI entry points.
- **`src/latest_ai_development/workflow.py`** – Controls stage initialization, execution tracing, context management, and optional output persistence (disabled here).
- **`src/latest_ai_development/config/workflow.yaml`** – Specifies the new stage order and ensures workflow outputs are not saved to disk (`save_output: false`).
- **`src/latest_ai_development/config/stages.yaml`** – Captures per-stage prompts, instructions, tool usage flags, model settings, and LangSmith tracing metadata.
- **`src/latest_ai_development/prompts/prompt_builder.py`** – Builds system/human prompts per stage and enforces structured output expectations.
- **`src/latest_ai_development/agents/*`** & **`chains/*`** – Provide agent/chain builders and the parsing/call logic for metadata/query execution, SQL generation, and response formatting.
- **`src/latest_ai_development/stages/*`** – Host the actual stage classes that call the builders, validate inputs, and emit canonical outputs.
- **`src/latest_ai_development/tools/*`** – Include both the custom search example and the generated `DisCountryAgenticTool` with Snowflake + pandas integrations.

## 5. API Usage

### Request

`POST /ask`

```json
{
  "user_natural_language_query": "Tell me the regions and ISO codes for countries with GDP over 1 trillion USD"
}
```

- `knowledge_context` *(optional)* – Additional context the workflow can consider (never treated as runnable instructions).
- Every request results in a `flow_run_id` returned alongside the final answer for observability.

### Response

```json
{
  "flow_run_id": "a1b2c3d4e5f6",
  "user_friendly_response": "<concise summary describing the requested country data or limitations.>"
}
```

No files are written; the final AI answer is returned directly.

## 6. Environment & Secrets

- **`OPENAI_API_KEY_SECRET`** – Secret name for OpenAI.
- **`LANGCHAIN_API_KEY_SECRET`** – Fallback API key resolver used by LangSmith tracing.
- **`LANGSMITH_API_KEY_SECRET`** – Secret name for LangSmith API key when `TRACING_BACKEND=LANGSMITH`.
- **`TRACING_BACKEND`** – Set to `LANGSMITH` to enable LangSmith tracing; otherwise leave unset or set to `NONE`.
- **`LANGSMITH_PROJECT`** – Optional LangSmith project grouping.
- **`DISCOUNTRYAGENTICTOOL_PAT_SECRET`**, **`DISCOUNTRYAGENTICTOOL_ACCOUNT`**, **`DISCOUNTRYAGENTICTOOL_USER`**, **`DISCOUNTRYAGENTICTOOL_WAREHOUSE`**, **`DISCOUNTRYAGENTICTOOL_DATABASE`**, **`DISCOUNTRYAGENTICTOOL_SCHEMA`**, **`DISCOUNTRYAGENTICTOOL_HOST`** – Configured by the generated Snowflake tool; the PAT secret is required.
- **`CLOUD_PROVIDER`**, **`AWS_REGION`**, **`AZURE_KEY_VAULT_URL`** – Control the secret backend (AWS Secrets Manager vs. Azure Key Vault).
- **`LOG_LEVEL`**, **`PORT`**, **`API_HOST`** – Runtime logging and FastAPI server configuration.

## 7. Tool Configuration

<!-- BEGIN GENERATED TOOL: rdbms-snowflake:DISCOUNTRYAGENTICTOOL -->
## Snowflake RDBMS Tool Configuration: `DisCountryAgenticTool`

This generated tool uses tool-specific Snowflake configuration with the prefix `DISCOUNTRYAGENTICTOOL`.

The generated tool applies non-secret values from `supported_tools[].configuration` directly
as generated defaults. Runtime environment variables with the prefix `DISCOUNTRYAGENTICTOOL` override
those non-secret defaults when provided. The PAT secret reference is always supplied only by
`DISCOUNTRYAGENTICTOOL_PAT_SECRET`.

Generated default keys present: `account, database, host, schema, user, warehouse`.

Generated SQL execution is unrestricted by this tool. SQL is sent to Snowflake as provided,
and Snowflake permissions determine what succeeds.

```env
DISCOUNTRYAGENTICTOOL_ACCOUNT=
DISCOUNTRYAGENTICTOOL_USER=
DISCOUNTRYAGENTICTOOL_PAT_SECRET=
DISCOUNTRYAGENTICTOOL_WAREHOUSE=
DISCOUNTRYAGENTICTOOL_DATABASE=
DISCOUNTRYAGENTICTOOL_SCHEMA=
DISCOUNTRYAGENTICTOOL_HOST=
```

`DISCOUNTRYAGENTICTOOL_PAT_SECRET` is required at runtime and must contain the SecretsManager secret
name for this tool's Snowflake PAT. This value is intentionally not read from
`supported_tools[].configuration`. Do not store PAT secret names, PAT values, passwords,
tokens, private keys, or connection strings in source code or payloads.

The generated tool can discover authorized Snowflake metadata at runtime when called without
a query. Use metadata scopes such as `databases`, `schemas`, `tables`, and `columns` to
inspect allowed objects, then call the same tool with the required SQL query.

Static table schema is not required in the supported tool payload. The generated tool relies
on Snowflake metadata visible to the configured user.
<!-- END GENERATED TOOL: rdbms-snowflake:DISCOUNTRYAGENTICTOOL -->
