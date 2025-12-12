# Agent Execution Core

**Production-minded LLM Agent**

A minimal but robust Python service that enables an AI CEO/Operator to execute tasks using natural language, tools, and structured reasoning traces.

***

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI HTTP API                         │
│                  (Task Orchestration Layer)                  │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                      Agent Core                              │
│   • State Management    • Execution Control                 │
│   • Tool Orchestration  • Trace Logging                     │
└────────┬────────────────────────────────┬───────────────────┘
         │                                │
         ▼                                ▼
┌──────────────────┐           ┌─────────────────────────┐
│   LLM Client     │           │    Tool Ecosystem       │
│  (Vercel AI SDK) │           │  • WebSearchTool        │
│                  │           │  • MathTool             │
│  • OpenAI        │           │  • GovernanceNoteTool   │
│  • Compatible    │           │  • [Extensible...]      │
└──────────────────┘           └─────────┬───────────────┘
                                         │
                                         ▼
                               ┌──────────────────┐
                               │  Storage Layer   │
                               │  (In-Memory)     │
                               └──────────────────┘
```

### Key Design Principles

1. **LLM Abstraction**: The `BaseLLMClient` interface allows swapping LLM providers. Currently uses Vercel AI SDK pattern via OpenAI.
2. **Tool Extensibility**: All tools inherit from `BaseTool` with standardized schemas and execution patterns.
3. **State & Tracing**: Complete execution history with timestamps, reasoning, and results for AI CEO analysis.
4. **Trigger.dev Ready**: Pre-configured for job scheduling and event-driven execution.
5. **Production Patterns**: Error handling, type hints, validation, and containerization.

***

## Quick Start

### Prerequisites

* Python 3.11+
* OpenAI API key (or compatible LLM endpoint)

### Local Setup

1. **Clone and setup environment:**

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

2. **Configure environment:**

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your API key
# OPENAI_API_KEY=sk-...
```

3. **Run the service:**

**Option A: Web UI (Streamlit) - Recommended for Demo**
```bash
# Run the interactive web interface
streamlit run streamlit_app.py

# Opens browser at http://localhost:8501
# Features:
# - Visual task execution
# - Real-time execution traces
# - Governance notes browser
# - Quick example tasks
```

**Option B: REST API (FastAPI) - For Integration**
```bash
# Start API server
uvicorn src.api.main:app --reload

# The API will be available at http://localhost:8000
# API docs at http://localhost:8000/docs
```

### Docker Setup

```bash
# Build and run with Docker Compose
docker-compose up --build

# The API will be available at http://localhost:8000
```

***

## 📚 Usage Examples

### Example 1: Streamlit Web UI (Recommended)

```bash
# Launch the interactive web interface
streamlit run streamlit_app.py
```

**Features:**
- 🎯 **Run Tasks** - Execute agent tasks with visual feedback
- 📊 **Execution Traces** - Step-by-step visualization with expandable details
- 📝 **Governance Notes** - Browse and manage proposal notes
- ⚙️ **Tool Configuration** - Enable/disable tools dynamically
- 💡 **Quick Examples** - Pre-built task templates
- 📥 **Export Traces** - Download execution logs as JSON

**Perfect for:**
- Demos and presentations
- Interactive testing
- Debugging agent behavior
- Stakeholder demonstrations

---

### Example 2: Single Tool Usage (Math)

```bash
# Run the example
python examples/example_single_tool.py
```

**What it does:** Uses only the MathTool to evaluate arithmetic expressions.

### Example 3: Multi-Tool Usage

```bash
# Run the example
python examples/example_multi_tool.py
```

**What it does:** Demonstrates the agent using multiple tools in sequence:

1. Web search for information
2. Math calculations on search results
3. Adding governance notes with findings

### Example 4: Governance Notes

```bash
# Run the example
python examples/example_governance.py
```

**What it does:** Shows how to add governance notes to proposals and retrieve them.

### Example 5: API Usage

```bash
# Start the API server
uvicorn src.api.main:app --reload

# In another terminal, run a task via API
curl -X POST "http://localhost:8000/run-task" \
  -H "Content-Type: application/json" \
  -d '{
    "goal": "Calculate (15 + 25) * 2",
    "tools": ["math_eval"]
  }'

# Get governance notes for a proposal
curl "http://localhost:8000/governance-notes/PROP-2024-001"
```

***

## 🔧 Available Tools

### 1. WebSearchTool (`web_search`)

Searches the web for information (currently uses mock data).

**Parameters:**

* `query` (string): Search query
* `max_results` (integer, optional): Maximum results to return

**Example:**

```json
{
  "tool_name": "web_search",
  "arguments": {
    "query": "AI governance frameworks",
    "max_results": 5
  }
}
```

### 2. MathTool (`math_eval`)

Safely evaluates arithmetic expressions with input validation.

**Parameters:**

* `expression` (string): Mathematical expression to evaluate

**Supported operations:** `+, -, *, /, //, %, **`
**Supported functions:** `abs(), round(), min(), max()`

**Example:**

```json
{
  "tool_name": "math_eval",
  "arguments": {
    "expression": "abs(-10) + max(5, 15)"
  }
}
```

### 3. GovernanceNoteTool (`add_governance_note`)

Adds governance notes to proposals for tracking decisions and discussions.

**Parameters:**

* `proposal_id` (string): Unique proposal identifier
* `note` (string): Note content

**Example:**

```json
{
  "tool_name": "add_governance_note",
  "arguments": {
    "proposal_id": "PROP-2024-001",
    "note": "Approved by technical review committee"
  }
}
```

***

## API Endpoints

### `POST /run-task`

Execute an agent task.

**Request Body:**

```json
{
  "goal": "Research AI governance and summarize findings",
  "context": "Focus on decentralized frameworks",
  "tools": ["web_search"],
  "max_steps": 10
}
```

**Response:**

```json
{
  "result": {
    "status": "success",
    "output": "Final agent output...",
    "execution_time": 2.5,
    "trace": [
      {
        "step_number": 0,
        "timestamp": "2024-01-01T12:00:00",
        "action": "tool_call",
        "tool_name": "web_search",
        "tool_arguments": {...},
        "tool_result": {...}
      }
    ]
  }
}
```

### `GET /governance-notes/{proposal_id}`

Get all governance notes for a proposal.

**Response:**

```json
{
  "proposal_id": "PROP-2024-001",
  "notes": [
    "Initial review: proposal looks promising",
    "Technical review completed"
  ],
  "count": 2
}
```

### `GET /health`

Health check endpoint.

***

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_agent.py

# Run specific test
pytest tests/test_tools.py::TestMathTool::test_basic_arithmetic
```

***

## 🔌 Trigger.dev Integration

The service is designed to work with [Trigger.dev](https://trigger.dev) for scheduled and event-driven execution.

### Setup

1. Sign up at [trigger.dev](https://trigger.dev)

2. Get your API key

3. Add to `.env`:
   ```
   TRIGGER_API_KEY=your_key_here
   ```

4. Uncomment job definitions in `trigger_config.py`

5. Run:
   ```bash
   trigger dev  # Development mode
   trigger deploy  # Production deployment
   ```

### Example Jobs

* **HTTP-triggered tasks**: Execute agent tasks via HTTP endpoint
* **Scheduled governance checks**: Hourly proposal reviews
* **Event-driven analysis**: Trigger on proposal creation
* **Webhook research**: External research requests

See `trigger_config.py` for detailed examples.

***

## 🔮 Extension Roadmap

### Decentralized Infrastructure Integration

1. **Onchain Tools:**
   ```python
   class OnchainGovernanceTool(BaseTool):
       """Submit governance votes onchain"""
       async def execute(self, proposal_id: str, vote: str):
           # Web3 integration
           pass
   ```

2. **$OI Token Operations:**
   ```python
   class TokenAccountingTool(BaseTool):
       """Track and manage $OI token flows"""
       async def execute(self, operation: str, amount: float):
           # Token contract integration
           pass
   ```

3. **IPFS Storage:**
   Replace in-memory storage with IPFS for persistent, decentralized note storage.

### AI-Led Organization Features

1. **Periodic Scheduled Tasks:**
   * Daily governance proposal summaries
   * Weekly treasury analysis
   * Automated compliance checks

2. **Autonomous Decision Workflows:**
   * Multi-agent consensus mechanisms
   * Risk assessment pipelines
   * Automated proposal evaluation

3. **Sovereign AI CEO Integration:**
   * Replace OpenAI with internal model via `BaseLLMClient`
   * Custom reasoning strategies
   * Domain-specific fine-tuning

***

## Project Structure

```
project-root/
├── src/
│   ├── agent/
│   │   ├── core.py              # Main Agent class
│   │   ├── state.py             # Agent state management
│   │   └── trace.py             # Execution trace logging
│   ├── llm/
│   │   ├── base.py              # LLM abstraction interface
│   │   └── vercel_client.py     # Vercel AI SDK implementation
│   ├── tools/
│   │   ├── base.py              # Base tool interface
│   │   ├── web_search.py        # WebSearchTool
│   │   ├── math.py              # MathTool
│   │   └── governance.py        # GovernanceNoteTool
│   ├── api/
│   │   ├── main.py              # FastAPI app
│   │   └── models.py            # Pydantic models
│   ├── storage/
│   │   ├── base.py              # Storage interface
│   │   └── in_memory.py         # In-memory implementation
│   ├── schemas/
│   │   ├── tool_schemas.py      # Tool schema definitions
│   │   └── agent_schemas.py     # Agent I/O schemas
│   ├── config/
│   │   └── settings.py          # Configuration management
│   └── trigger/
│       └── jobs.py              # Trigger.dev job definitions
├── tests/
│   ├── test_agent.py            # Agent tests
│   ├── test_tools.py            # Tool tests
│   └── test_api.py              # API tests
├── examples/
│   ├── example_single_tool.py   # Single tool demo
│   ├── example_multi_tool.py    # Multi-tool demo
│   └── example_governance.py    # Governance demo
├── streamlit_app.py             # Streamlit web UI
├── Dockerfile                    # Docker configuration
├── docker-compose.yml           # Docker Compose setup
├── requirements.txt             # Python dependencies
├── pytest.ini                   # Test configuration
├── trigger_config.py            # Trigger.dev configuration
├── .env.example                 # Environment template
├── setup.py                     # Package installation
└── README.md                    # This file
```

***

## 🔐 Security Considerations

1. **API Keys**: Never commit `.env` files. Use `.env.example` as template.
2. **Input Validation**: All tool inputs are validated via Pydantic schemas.
3. **Safe Execution**: MathTool uses AST parsing to prevent code injection.
4. **Error Handling**: Comprehensive try-catch blocks prevent information leakage.

***

***
