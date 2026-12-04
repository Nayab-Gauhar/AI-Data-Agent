# AI Data Agent

An experimental **LangGraph-powered data assistant** that accepts natural-language requests and routes them to either a PostgreSQL SQL-analysis workflow or an API-based ETL workflow.

## What it can do

- **Route requests:** A LangGraph router classifies a request as an ETL task or a SQL question.
- **Explore PostgreSQL:** Reads table and column metadata plus sample rows to provide context for SQL generation.
- **Generate SQL:** Refines a natural-language question and generates PostgreSQL SQL. The prompt requests only relevant columns and defaults to 10 rows.
- **Review SQL:** Sends the generated query through an LLM-based judge step before execution.
- **Extract API data:** Fetches JSON from an API endpoint and writes it as CSV, newline-delimited JSON, or Parquet.
- **Transform data:** Uses Pandas code generated from the user's transformation request to process an existing file.

## Architecture

The top-level graph routes the request to one of two specialist workflows:

```mermaid
flowchart TD
    A[User request] --> B[LangGraph router]
    B -->|SQL question| C[SQL analyst]
    B -->|ETL request| D[ETL analyst]
    C --> E[Final answer]
    D --> F[Operation result]
```

### SQL analyst workflow

```mermaid
flowchart TD
    A[User question] --> B[Refine question]
    B --> C[Load PostgreSQL schema context]
    C --> D[Generate SQL]
    D --> E[LLM safety judge]
    E -->|Approved| F[Execute query]
    E -->|Rejected| G[Return rejection]
    F --> H[Summarise result]
```

### ETL analyst workflow

The ETL agent exposes tools for extracting API data and transforming an existing data file. For transformations, it sends a preview of the data and the user's request to an LLM to generate Pandas code.

## Graph visualisations

The repository includes graph images generated during development:

- Main data agent: ![Main data agent graph](data_agent_graph.png)
- ETL analyst: ![ETL analyst graph](etl_analyst_graph.png)
- SQL analyst: ![SQL analyst graph](sql_analyst_graph.png)

## Tech stack

- Python 3.12+
- [LangChain](https://python.langchain.com/) and [LangGraph](https://langchain-ai.github.io/langgraph/)
- [Pandas](https://pandas.pydata.org/) and Requests
- PostgreSQL with Psycopg
- [uv](https://docs.astral.sh/uv/) for dependency management
- An OpenAI-compatible LLM endpoint

## Getting started

### Prerequisites

Install Python 3.12 or newer, uv, and PostgreSQL.

### 1. Clone and install

```bash
git clone https://github.com/Nayab-Gauhar/AI-Data-Agent.git
cd AI-Data-Agent
uv sync
```

### 2. Configure environment variables

Create a local environment file:

```bash
cp .env.example .env
```

Set your PostgreSQL connection values and the API key used by the configured LLM endpoint:

```dotenv
CUSTOM_API_KEY=your_api_key

host=localhost
port=5432
database=your_database
user=your_database_user
password=your_database_password
```

Optional LangSmith tracing variables:

```dotenv
LANGCHAIN_TRACING_V2=false
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_API_KEY=
LANGCHAIN_PROJECT=
```

**LLM endpoint:** The current client in `src/data_agent/utils/llm_pick.py` points to `http://localhost:20128/v1`. Start an OpenAI-compatible inference gateway at that address, or change `BASE_URL` in that file. The model identifiers configured there must be supported by your gateway.

### 3. Run the example

```bash
uv run python -m data_agent.main
```

This runs the sample request in `src/data_agent/main.py`. To try another request, change the `HumanMessage` content in that file or invoke the compiled `data_agent` graph from your own Python code.

Example requests:

- "Show me the available tables and briefly explain their columns."
- "Fetch this API endpoint and save the result as CSV."
- "Filter the extracted file to keep only rows matching a condition and save the result."

## Data and output formats

Sample CSV files are stored under `src/data_agent/data/`.

The current API extractor expects the response JSON to contain a top-level `results` array. Supported output formats are:

- `csv`
- `json` (written as newline-delimited JSON)
- `parquet`

Generated files are written beneath the package's `src/data_agent/` directory, using the output folder supplied to the ETL tool.

## Project layout

```text
src/data_agent/
├── agents/
│   ├── data_agent.py       # Top-level request router
│   ├── sql_analyst.py      # PostgreSQL question-to-SQL workflow
│   └── etl_analyst.py      # API extraction and Pandas transformation workflow
├── Models/
│   └── schema.py           # LangGraph state and structured-output schemas
├── utils/
│   ├── Database.py         # PostgreSQL connection and query helpers
│   ├── etl_tools.py        # Extraction, transformation and file operations
│   └── llm_pick.py         # LLM client configuration
├── data/                   # Sample and generated data
└── main.py                 # Example entry point
```

## Security notes and current limitations

This is a learning/prototype project, not a hardened data platform.

- **Do not treat the LLM SQL judge as a security boundary.** The workflow relies on model-generated SQL and a model-based approval step. Use a dedicated PostgreSQL account with only the minimum required SELECT privileges. Never connect it to a production database with write permissions.
- **Generated Pandas code is executed with Python `exec()`.** Do not run untrusted transformation requests or point the agent at sensitive files or systems. Use an isolated environment until proper sandboxing and validation are implemented.
- The API extractor currently assumes a `results` field and does not yet provide a general pagination strategy.
- The LLM endpoint URL and model identifiers are currently configured in code rather than environment variables.

## Development

The project includes pytest as a development dependency. Add automated tests for routing, SQL safety, database operations, API response parsing, and ETL transformations as the project evolves.

## Author

**Nayab Gauhar**

- GitHub: [@Nayab-Gauhar](https://github.com/Nayab-Gauhar)
- Repository: [AI-Data-Agent](https://github.com/Nayab-Gauhar/AI-Data-Agent)
