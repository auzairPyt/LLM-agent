# 📚 Complete Codebase Explanation

**Agent Execution Core - Technical Deep Dive**

---

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface                            │
│              (HTTP API / Python Scripts)                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FastAPI Layer                                │
│                  (src/api/main.py)                               │
│  • POST /run-task                                               │
│  • GET /governance-notes/{id}                                   │
│  • Health checks                                                │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Agent Core                                  │
│                  (src/agent/core.py)                            │
│  • Orchestrates execution                                       │
│  • Manages conversation flow                                    │
│  • Coordinates LLM + Tools                                      │
└──────────┬──────────────────────────────┬──────────────────────┘
           │                              │
           ▼                              ▼
┌─────────────────────┐         ┌─────────────────────────────────┐
│    LLM Client       │         │        Tool Ecosystem           │
│  (src/llm/)         │         │      (src/tools/)               │
│                     │         │                                 │
│  • Vercel AI SDK    │         │  • WebSearchTool                │
│  • OpenAI API       │         │  • MathTool                     │
│  • Swappable        │         │  • GovernanceNoteTool           │
└──────────┬──────────┘         └──────────┬──────────────────────┘
           │                               │
           │                               ▼
           │                    ┌─────────────────────┐
           │                    │   Storage Layer     │
           │                    │  (src/storage/)     │
           │                    │                     │
           │                    │  • In-memory        │
           │                    │  • Ready for DB/IPFS│
           │                    └─────────────────────┘
           │
           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    State Management                              │
│                  (src/agent/state.py)                           │
│  • Conversation history                                         │
│  • Execution trace                                              │
│  • Step-by-step logs                                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Directory Structure Deep Dive

### **1. `src/agent/` - The Brain of the System**

This is where all the orchestration happens.

#### **`core.py` - Main Agent Class**

**Purpose:** The central coordinator that manages the entire execution flow.

**Key Class:**
```python
class Agent:
    def __init__(self, llm_client, tools, max_steps):
        """
        Initialize agent with:
        - LLM client for decision making
        - Tools it can use
        - Max steps to prevent infinite loops
        """

    async def run(self, goal, context, tool_names):
        """
        Main execution method:
        1. Create state to track execution
        2. Enter conversation loop with LLM
        3. Execute tools when requested
        4. Return final result + trace
        """
```

**Execution Flow:**
1. **Initialize State**: Create `AgentState` to track everything
2. **Get Tool Definitions**: Convert tools to OpenAI function format
3. **Main Loop** (up to `max_steps`):
   - Send messages + tool definitions to LLM
   - If LLM wants to call a tool:
     - Execute the tool
     - Add result to conversation
     - Continue loop
   - If LLM provides final answer:
     - Record result
     - Return to user
4. **Return Result**: Status, output, and complete trace

**Example Flow:**
```python
# User: "Calculate (10 + 5) * 2"

# Step 1: Agent asks LLM
LLM Response: {
    "tool_calls": [{
        "function": {
            "name": "math_eval",
            "arguments": {"expression": "(10 + 5) * 2"}
        }
    }]
}

# Step 2: Agent executes tool
tool_result = await math_tool.execute(expression="(10 + 5) * 2")
# Returns: 30

# Step 3: Agent tells LLM the result
Messages: [
    {"role": "user", "content": "Calculate (10 + 5) * 2"},
    {"role": "assistant", "tool_calls": [...]},
    {"role": "tool", "content": "30"}
]

# Step 4: LLM provides final answer
LLM Response: {
    "content": "The result is 30"
}

# Step 5: Agent returns to user
```

**Key Methods:**
- `register_tool(tool)` - Add new tool to agent
- `get_tool_definitions()` - Get all tools in OpenAI format
- `_filter_tools(tool_names)` - Filter to specific tools
- `_execute_tool(name, args, tools)` - Execute a tool safely

---

#### **`state.py` - Memory Management**

**Purpose:** Tracks the entire conversation and execution history.

**Key Class:**
```python
class AgentState:
    def __init__(self, goal, context):
        self.goal = goal                    # User's goal
        self.context = context              # Additional context
        self.steps = []                     # Execution trace
        self.messages = []                  # Conversation history
        self.current_step = 0               # Current step number
        self.start_time = datetime.utcnow() # When started
```

**What It Tracks:**

1. **Messages** (for LLM conversation):
```python
[
    {"role": "system", "content": "You are an AI agent..."},
    {"role": "user", "content": "Calculate 2+2"},
    {"role": "assistant", "tool_calls": [...]},
    {"role": "tool", "content": "4"},
    {"role": "assistant", "content": "The answer is 4"}
]
```

2. **Execution Steps** (for audit trail):
```python
[
    ExecutionStep(
        step_number=0,
        action="tool_call",
        tool_name="math_eval",
        tool_arguments={"expression": "2+2"},
        tool_result=4,
        timestamp="2024-01-01T12:00:00"
    ),
    ExecutionStep(
        step_number=1,
        action="final_answer",
        reasoning="The answer is 4",
        timestamp="2024-01-01T12:00:02"
    )
]
```

**Key Methods:**
- `add_step()` - Record execution step
- `add_message()` - Add message to conversation
- `add_tool_result_message()` - Add tool result in correct format
- `get_execution_time()` - Calculate total execution time
- `get_trace()` - Get complete execution trace
- `get_messages()` - Get conversation history

**Why This Matters:**
- **Transparency**: AI CEO can see exactly what happened
- **Debugging**: Easy to find where things went wrong
- **Compliance**: Audit trail for all decisions
- **Learning**: Can analyze patterns in agent behavior

---

#### **`trace.py` - Execution Trace Logging**

**Purpose:** Formats and displays execution traces in human-readable format.

**Key Class:**
```python
class TraceLogger:
    @staticmethod
    def format_step(step: ExecutionStep) -> str:
        """Format a single step prettily"""

    @staticmethod
    def format_trace(steps: List[ExecutionStep]) -> str:
        """Format entire trace"""

    @staticmethod
    def save_trace(steps, filename):
        """Save trace to JSON file"""
```

**Example Output:**
```
=== Execution Trace ===

[Step 0] 2024-01-01T12:00:00 - TOOL_CALL
  Tool: math_eval
  Arguments: {
    "expression": "(10 + 5) * 2"
  }
  Result: 30
--------------------------------------------------------------------------------

[Step 1] 2024-01-01T12:00:02 - FINAL_ANSWER
  Reasoning: The result is 30
--------------------------------------------------------------------------------
```

---

### **2. `src/llm/` - Talking to AI Models**

This abstracts the LLM provider so you can swap between OpenAI, Claude, local models, etc.

#### **`base.py` - Abstract LLM Interface**

**Purpose:** Define the contract that ALL LLM clients must implement.

```python
class BaseLLMClient(ABC):
    @abstractmethod
    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate a response from the LLM.

        Args:
            messages: Conversation history
            tools: Available tools in OpenAI format
            temperature: Creativity (0-2)
            max_tokens: Max response length

        Returns:
            {
                "content": "Response text",
                "tool_calls": [...],  # If LLM wants to call tools
                "finish_reason": "stop" or "tool_calls"
            }
        """
        pass
```

**Why Abstract?**
- Swap OpenAI with Claude, Gemini, or local model
- Mock for testing
- Support multiple providers simultaneously

**Example - Adding a New Provider:**
```python
class ClaudeClient(BaseLLMClient):
    async def generate_response(self, messages, tools, ...):
        # Call Claude API instead of OpenAI
        response = await anthropic.messages.create(...)
        return {
            "content": response.content,
            "tool_calls": [],  # Convert to standard format
            "finish_reason": "stop"
        }
```

---

#### **`vercel_client.py` - OpenAI Implementation**

**Purpose:** Concrete implementation using OpenAI API (Vercel AI SDK pattern).

**Key Class:**
```python
class VercelAIClient(BaseLLMClient):
    def __init__(self, api_key, model, base_url):
        """
        Initialize OpenAI client.

        Args:
            api_key: OpenAI API key
            model: Model name (gpt-4, gpt-3.5-turbo, etc.)
            base_url: Optional custom endpoint
        """
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)
```

**How It Works:**

1. **Send Request:**
```python
response = await self.client.chat.completions.create(
    model="gpt-4-turbo-preview",
    messages=[
        {"role": "system", "content": "You are an AI agent..."},
        {"role": "user", "content": "Calculate 2+2"}
    ],
    tools=[
        {
            "type": "function",
            "function": {
                "name": "math_eval",
                "description": "Evaluate arithmetic",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "Math expression"
                        }
                    },
                    "required": ["expression"]
                }
            }
        }
    ],
    temperature=0.7
)
```

2. **Parse Response:**
```python
# If LLM wants to call a tool:
{
    "choices": [{
        "message": {
            "tool_calls": [{
                "id": "call_abc123",
                "type": "function",
                "function": {
                    "name": "math_eval",
                    "arguments": "{\"expression\": \"2+2\"}"
                }
            }]
        },
        "finish_reason": "tool_calls"
    }]
}

# If LLM provides final answer:
{
    "choices": [{
        "message": {
            "content": "The answer is 4",
            "tool_calls": None
        },
        "finish_reason": "stop"
    }]
}
```

3. **Return Standardized Format:**
```python
return {
    "content": message.content or "",
    "tool_calls": parsed_tool_calls,
    "finish_reason": finish_reason,
    "raw_response": message  # Keep original for debugging
}
```

**Key Methods:**
- `generate_response()` - Get single response
- `stream_response()` - Stream response chunk by chunk (for real-time UIs)

---

### **3. `src/tools/` - Actions the Agent Can Take**

Tools are the "hands" of the agent - they let it interact with the world.

#### **`base.py` - Base Tool Interface**

**Purpose:** Define standard interface that all tools must implement.

**Key Class:**
```python
class BaseTool(ABC):
    # Required properties
    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name (e.g., 'math_eval')"""

    @property
    @abstractmethod
    def description(self) -> str:
        """What the tool does (LLM reads this)"""

    @abstractmethod
    def _get_parameters(self) -> Dict[str, ToolParameter]:
        """Tool input schema"""

    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        """DO THE THING"""
```

**Tool Lifecycle:**

1. **Registration:**
```python
tool = MathTool()
agent.register_tool(tool)
```

2. **Schema Generation:**
```python
schema = tool.to_openai_function()
# Returns OpenAI function calling format
```

3. **Validation & Execution:**
```python
result = await tool.call(arguments)
# Validates inputs, executes, handles errors
```

**Key Methods:**

- `to_openai_function()` - Convert to OpenAI format
```python
{
    "type": "function",
    "function": {
        "name": "math_eval",
        "description": "Evaluate arithmetic expressions",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Math expression to evaluate"
                }
            },
            "required": ["expression"]
        }
    }
}
```

- `call()` - Execute with validation
```python
async def call(self, arguments):
    try:
        # Validate required parameters
        # Execute tool
        # Return success result
    except Exception as e:
        # Return error result
```

---

#### **`math.py` - MathTool Implementation**

**Purpose:** Safely evaluate arithmetic expressions without using dangerous `eval()`.

**How It Works:**

1. **Parse Expression with AST:**
```python
expression = "(10 + 5) * 2"
tree = ast.parse(expression, mode='eval')
# Creates Abstract Syntax Tree
```

2. **Validate Operations:**
```python
# Only allow safe operations
ALLOWED = {
    ast.Add: operator.add,      # +
    ast.Sub: operator.sub,      # -
    ast.Mult: operator.mul,     # *
    ast.Div: operator.truediv,  # /
    ast.Pow: operator.pow,      # **
}

# Reject anything dangerous
if node_type not in ALLOWED:
    raise ValueError("Unsupported operation")
```

3. **Evaluate Recursively:**
```python
def _eval_node(self, node):
    if isinstance(node, ast.Constant):
        return node.value  # Number like 5

    elif isinstance(node, ast.BinOp):
        left = self._eval_node(node.left)   # Evaluate left
        right = self._eval_node(node.right) # Evaluate right
        return OPERATORS[type(node.op)](left, right)
```

**Example Execution:**
```python
# Expression: "(10 + 5) * 2"

# Step 1: Parse to tree
BinOp(
    op=Mult,
    left=BinOp(op=Add, left=10, right=5),
    right=2
)

# Step 2: Evaluate recursively
left = eval(10 + 5) = 15
right = 2
result = 15 * 2 = 30
```

**Why Not `eval()`?**
```python
# DANGEROUS:
eval("__import__('os').system('rm -rf /')")  # 💀

# SAFE:
await math_tool.execute("10 + 5")  # ✅
await math_tool.execute("__import__")  # ❌ ValueError
```

**Supported:**
- Operations: `+, -, *, /, //, %, **`
- Functions: `abs(), round(), min(), max()`
- Parentheses and complex expressions

**Not Supported:**
- Variables
- Imports
- Function definitions
- Any non-math operations

---

#### **`web_search.py` - WebSearchTool**

**Purpose:** Search the web for information.

**Current Implementation:** Mock data (for demo)

**Structure:**
```python
class WebSearchTool(BaseTool):
    def __init__(self, use_mock=True):
        self.use_mock = use_mock

    async def execute(self, query: str, max_results: int = 5):
        if self.use_mock:
            return self._mock_search(query, max_results)
        else:
            return await self._real_search(query, max_results)
```

**Mock Results:**
```python
def _mock_search(self, query, max_results):
    return [
        {
            "title": f"Result for '{query}'",
            "snippet": f"Information about {query}...",
            "url": f"https://example.com/search?q={query}"
        },
        # ... more results
    ][:max_results]
```

**Production Implementation:**
```python
async def _real_search(self, query, max_results):
    # Option 1: Google Custom Search API
    response = await httpx.get(
        "https://www.googleapis.com/customsearch/v1",
        params={
            "key": GOOGLE_API_KEY,
            "cx": SEARCH_ENGINE_ID,
            "q": query,
            "num": max_results
        }
    )

    # Option 2: Bing Search API
    # Option 3: SerpAPI
    # Option 4: Brave Search API
```

---

#### **`governance.py` - GovernanceNoteTool**

**Purpose:** Add governance notes to proposals (for O Ecosystem).

**How It Works:**
```python
class GovernanceNoteTool(BaseTool):
    async def execute(self, proposal_id: str, note: str):
        # Add note to storage
        await governance_storage.add_note(proposal_id, note)

        # Get total count
        all_notes = await governance_storage.get_notes(proposal_id)

        return {
            "status": "success",
            "proposal_id": proposal_id,
            "note_added": note,
            "total_notes": len(all_notes)
        }
```

**Use Case:**
```python
# Proposal PROP-001 needs review notes
await tool.execute(
    proposal_id="PROP-001",
    note="Technical review completed. Approved by engineering team."
)

# Later, retrieve all notes
notes = await storage.get_notes("PROP-001")
# [
#   "Initial review: looks promising",
#   "Technical review completed. Approved by engineering team."
# ]
```

---

### **4. `src/storage/` - Data Persistence**

#### **`base.py` - Storage Interface**

**Purpose:** Abstract storage so you can swap implementations.

```python
class BaseStorage(ABC):
    @abstractmethod
    async def add_note(self, proposal_id: str, note: str) -> bool:
        """Add a note"""

    @abstractmethod
    async def get_notes(self, proposal_id: str) -> List[str]:
        """Get all notes for proposal"""

    @abstractmethod
    async def clear_notes(self, proposal_id: str) -> bool:
        """Clear all notes"""
```

#### **`in_memory.py` - Simple Implementation**

**Current Implementation:**
```python
class InMemoryStorage(BaseStorage):
    def __init__(self):
        self._storage: Dict[str, List[str]] = defaultdict(list)
        # {
        #   "PROP-001": ["note1", "note2"],
        #   "PROP-002": ["note3"]
        # }
```

**Production Alternatives:**

1. **Redis:**
```python
class RedisStorage(BaseStorage):
    async def add_note(self, proposal_id, note):
        await redis.rpush(f"proposal:{proposal_id}", note)
```

2. **PostgreSQL:**
```python
class PostgresStorage(BaseStorage):
    async def add_note(self, proposal_id, note):
        await db.execute(
            "INSERT INTO notes (proposal_id, note) VALUES ($1, $2)",
            proposal_id, note
        )
```

3. **IPFS (for O Ecosystem):**
```python
class IPFSStorage(BaseStorage):
    async def add_note(self, proposal_id, note):
        # Add to IPFS
        cid = await ipfs.add_json({
            "proposal_id": proposal_id,
            "note": note,
            "timestamp": datetime.now()
        })
        # Store CID in index
```

---

### **5. `src/api/` - HTTP Interface**

#### **`main.py` - FastAPI Application**

**Purpose:** Expose agent functionality via REST API.

**Initialization:**
```python
# Create FastAPI app
app = FastAPI(
    title="Agent Execution Core API",
    description="LLM Agent service for O Ecosystem",
    version="1.0.0"
)

# Add CORS (cross-origin requests)
app.add_middleware(CORSMiddleware, allow_origins=["*"])

# Initialize tools
web_search_tool = WebSearchTool(use_mock=True)
math_tool = MathTool()
governance_tool = GovernanceNoteTool()

# Create agent with all tools
agent = Agent(tools=[web_search_tool, math_tool, governance_tool])
```

**Endpoints:**

##### **1. POST /run-task - Execute Agent Task**

```python
@app.post("/run-task", response_model=RunTaskResponse)
async def run_task(request: RunTaskRequest):
    """
    Execute an agent task.

    Request:
        {
            "goal": "Calculate 2+2 and explain the result",
            "context": "User is learning math",
            "tools": ["math_eval"],  # Optional: limit tools
            "max_steps": 10          # Optional: override default
        }

    Response:
        {
            "result": {
                "status": "success",
                "output": "The answer is 4...",
                "trace": [...],
                "execution_time": 2.5
            }
        }
    """
    try:
        result = await agent.run(
            goal=request.goal,
            context=request.context,
            tool_names=request.tools
        )
        return RunTaskResponse(result=result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

##### **2. GET /governance-notes/{proposal_id} - Get Notes**

```python
@app.get("/governance-notes/{proposal_id}")
async def get_governance_notes(proposal_id: str):
    """
    Get all governance notes for a proposal.

    Example:
        GET /governance-notes/PROP-001

    Response:
        {
            "proposal_id": "PROP-001",
            "notes": [
                "Initial review completed",
                "Approved by technical team"
            ],
            "count": 2
        }
    """
    notes = await governance_storage.get_notes(proposal_id)
    return {
        "proposal_id": proposal_id,
        "notes": notes,
        "count": len(notes)
    }
```

##### **3. GET /governance-notes - List All Proposals**

```python
@app.get("/governance-notes")
async def list_all_proposals():
    """
    List all proposals that have notes.

    Response:
        {
            "proposals": ["PROP-001", "PROP-002"],
            "count": 2
        }
    """
    proposals = await governance_storage.get_all_proposals()
    return {"proposals": proposals, "count": len(proposals)}
```

##### **4. GET /health - Health Check**

```python
@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint for monitoring."""
    return {"status": "healthy", "version": "1.0.0"}
```

**Running the API:**
```bash
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

**API Documentation:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

#### **`models.py` - Pydantic Models**

**Purpose:** Define request/response schemas with validation.

```python
class GovernanceNotesResponse(BaseModel):
    """Response for GET /governance-notes/{id}"""
    proposal_id: str = Field(..., description="Proposal ID")
    notes: List[str] = Field(..., description="All notes")
    count: int = Field(..., description="Total count")

class HealthResponse(BaseModel):
    """Response for health check"""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
```

**Why Pydantic?**
- Automatic validation
- Type checking
- Auto-generated API docs
- Clear error messages

**Example Validation:**
```python
# This works:
response = GovernanceNotesResponse(
    proposal_id="PROP-001",
    notes=["note1", "note2"],
    count=2
)

# This fails:
response = GovernanceNotesResponse(
    proposal_id="PROP-001",
    notes="not a list",  # ❌ Must be List[str]
    count="two"          # ❌ Must be int
)
# ValidationError: notes must be a list
```

---

### **6. `src/schemas/` - Data Models**

Shared data structures used throughout the codebase.

#### **`agent_schemas.py` - Agent Data Models**

```python
class ExecutionStep(BaseModel):
    """Single step in agent execution"""
    step_number: int
    timestamp: datetime
    action: str  # "tool_call", "reasoning", "final_answer"
    tool_name: Optional[str] = None
    tool_arguments: Optional[Dict[str, Any]] = None
    tool_result: Optional[Any] = None
    reasoning: Optional[str] = None
    error: Optional[str] = None

class AgentResult(BaseModel):
    """Final result from agent execution"""
    status: str  # "success", "error", "partial"
    output: str  # Final answer
    trace: List[ExecutionStep]  # Complete execution history
    execution_time: float  # Seconds

class RunTaskRequest(BaseModel):
    """Request to run agent task"""
    goal: str
    context: Optional[str] = None
    tools: Optional[List[str]] = None
    max_steps: int = 10

class RunTaskResponse(BaseModel):
    """Response from running task"""
    result: AgentResult
```

#### **`tool_schemas.py` - Tool Data Models**

```python
class ToolParameter(BaseModel):
    """Single tool parameter definition"""
    type: str  # "string", "number", "boolean", etc.
    description: str
    required: bool = True
    enum: Optional[list] = None

class ToolSchema(BaseModel):
    """Complete tool schema"""
    name: str
    description: str
    parameters: Dict[str, ToolParameter]

class ToolCallResult(BaseModel):
    """Result from executing a tool"""
    tool_name: str
    success: bool
    result: Any = None
    error: Optional[str] = None
```

---

### **7. `src/config/` - Configuration Management**

#### **`settings.py` - Environment Configuration**

**Purpose:** Load configuration from environment variables.

```python
class Settings(BaseSettings):
    """Application settings"""

    # LLM Configuration
    openai_api_key: str
    openai_model: str = "gpt-4-turbo-preview"
    openai_base_url: Optional[str] = None

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Trigger.dev
    trigger_api_key: Optional[str] = None
    trigger_api_url: Optional[str] = "https://api.trigger.dev"

    # Agent Configuration
    max_agent_steps: int = 10
    agent_timeout: int = 300

    class Config:
        env_file = ".env"

# Global singleton
settings = Settings()
```

**Usage:**
```python
from src.config.settings import settings

# Use anywhere in code
client = OpenAI(api_key=settings.openai_api_key)
```

**Environment Variables (.env):**
```bash
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview
MAX_AGENT_STEPS=15
```

---

### **8. `src/trigger/` - Job Scheduling**

#### **`jobs.py` - Trigger.dev Job Definitions**

**Purpose:** Define scheduled and event-driven jobs.

```python
async def run_agent_task(goal, context, tool_names):
    """
    Generic agent task runner for Trigger.dev.

    Can be triggered by:
    - HTTP webhook
    - Cron schedule
    - Event (e.g., proposal created)
    - Manual trigger
    """
    tools = [WebSearchTool(), MathTool(), GovernanceNoteTool()]
    agent = Agent(tools=tools)
    result = await agent.run(goal, context, tool_names)
    return result.model_dump()

async def scheduled_governance_check():
    """
    Example: Run every hour to check proposals.
    """
    return await run_agent_task(
        goal="Review recent governance proposals",
        context="Focus on last 24 hours"
    )
```

#### **`trigger_config.py` - Trigger.dev Setup**

**Purpose:** Configure Trigger.dev jobs (template, requires account).

```python
# Example scheduled job
@trigger.schedule("0 * * * *")  # Every hour
async def hourly_governance_check():
    return await scheduled_governance_check()

# Example HTTP-triggered job
@trigger.http("agent-task")
async def http_agent_task(payload):
    return await run_agent_task(
        goal=payload["goal"],
        context=payload.get("context")
    )

# Example event-driven job
@trigger.on("proposal.created")
async def on_proposal_created(event):
    return await run_agent_task(
        goal=f"Analyze proposal {event['proposal_id']}"
    )
```

---

## 🔄 Complete Execution Flow Example

Let's trace: **"Search for AI frameworks and calculate how many results divided by 2"**

### **Step-by-Step Execution**

#### **1. User Makes Request**

```bash
curl -X POST http://localhost:8000/run-task \
  -H "Content-Type: application/json" \
  -d '{
    "goal": "Search for AI frameworks and calculate how many results divided by 2"
  }'
```

#### **2. FastAPI Receives Request** (`src/api/main.py`)

```python
@app.post("/run-task")
async def run_task(request: RunTaskRequest):
    # Parse request
    goal = "Search for AI frameworks and calculate results / 2"

    # Call agent
    result = await agent.run(goal=goal)
```

#### **3. Agent Initializes** (`src/agent/core.py`)

```python
async def run(self, goal):
    # Create state to track execution
    state = AgentState(goal=goal)

    # Get available tools
    tool_definitions = [
        {"type": "function", "function": {
            "name": "web_search",
            "description": "Search the web",
            "parameters": {...}
        }},
        {"type": "function", "function": {
            "name": "math_eval",
            "description": "Evaluate math",
            "parameters": {...}
        }}
    ]
```

#### **4. Agent Asks LLM (Round 1)** (`src/llm/vercel_client.py`)

```python
# Agent sends:
messages = [
    {"role": "system", "content": "You are an AI agent..."},
    {"role": "user", "content": "Goal: Search for AI frameworks..."}
]

# LLM responds:
{
    "tool_calls": [{
        "id": "call_1",
        "function": {
            "name": "web_search",
            "arguments": {
                "query": "AI frameworks",
                "max_results": 5
            }
        }
    }]
}
```

#### **5. Agent Executes Tool 1** (`src/tools/web_search.py`)

```python
# Agent calls:
result = await web_search_tool.execute(
    query="AI frameworks",
    max_results=5
)

# Tool returns:
[
    {"title": "TensorFlow", "url": "...", "snippet": "..."},
    {"title": "PyTorch", "url": "...", "snippet": "..."},
    {"title": "Keras", "url": "...", "snippet": "..."},
    {"title": "Scikit-learn", "url": "...", "snippet": "..."},
    {"title": "JAX", "url": "...", "snippet": "..."}
]
# 5 results total
```

#### **6. Agent Records Step** (`src/agent/state.py`)

```python
state.add_step(
    action="tool_call",
    tool_name="web_search",
    tool_arguments={"query": "AI frameworks", "max_results": 5},
    tool_result=[...5 results...]
)
```

#### **7. Agent Adds Tool Result to Conversation**

```python
# Update messages:
messages = [
    {"role": "system", "content": "..."},
    {"role": "user", "content": "Goal: ..."},
    {"role": "assistant", "tool_calls": [...]},
    {"role": "tool", "content": "[...5 results...]"}  # ← New
]
```

#### **8. Agent Asks LLM (Round 2)**

```python
# Agent sends updated messages to LLM

# LLM responds:
{
    "tool_calls": [{
        "id": "call_2",
        "function": {
            "name": "math_eval",
            "arguments": {
                "expression": "5 / 2"
            }
        }
    }]
}
```

#### **9. Agent Executes Tool 2** (`src/tools/math.py`)

```python
# Agent calls:
result = await math_tool.execute(expression="5 / 2")

# Tool returns:
2.5
```

#### **10. Agent Records Step 2**

```python
state.add_step(
    action="tool_call",
    tool_name="math_eval",
    tool_arguments={"expression": "5 / 2"},
    tool_result=2.5
)
```

#### **11. Agent Asks LLM (Round 3)**

```python
# Messages now include both tool results

# LLM responds (final answer):
{
    "content": "I found 5 AI frameworks and divided by 2 = 2.5",
    "tool_calls": None,
    "finish_reason": "stop"
}
```

#### **12. Agent Records Final Answer**

```python
state.add_step(
    action="final_answer",
    reasoning="I found 5 AI frameworks and divided by 2 = 2.5"
)
```

#### **13. Agent Returns Result**

```python
return AgentResult(
    status="success",
    output="I found 5 AI frameworks and divided by 2 = 2.5",
    trace=[
        ExecutionStep(step=0, action="tool_call", tool="web_search", result=[...]),
        ExecutionStep(step=1, action="tool_call", tool="math_eval", result=2.5),
        ExecutionStep(step=2, action="final_answer", reasoning="...")
    ],
    execution_time=5.2
)
```

#### **14. API Returns to User**

```json
{
  "result": {
    "status": "success",
    "output": "I found 5 AI frameworks and divided by 2 = 2.5",
    "trace": [...],
    "execution_time": 5.2
  }
}
```

---

## 🔑 Key Design Patterns

### **1. Strategy Pattern** (Tools)
```python
# Each tool is a strategy
class BaseTool(ABC):
    async def execute(self, **kwargs):
        pass

# Interchangeable implementations
tools = [MathTool(), WebSearchTool(), GovernanceNoteTool()]
```

### **2. Dependency Injection** (LLM Client)
```python
# Inject dependencies
agent = Agent(
    llm_client=VercelAIClient(),  # Can swap with ClaudeClient()
    tools=[MathTool()]
)
```

### **3. Factory Pattern** (Tool Schemas)
```python
# Tools self-describe
schema = tool.to_openai_function()
# Each tool creates its own schema
```

### **4. Observer Pattern** (State Tracking)
```python
# State observes all actions
state.add_step(...)  # Logs every action
state.add_message(...)  # Records conversation
```

### **5. Template Method** (Tool Execution)
```python
# BaseTool defines the algorithm
async def call(self, arguments):
    # 1. Validate (same for all)
    # 2. Execute (varies per tool)
    # 3. Handle errors (same for all)
```

### **6. Adapter Pattern** (LLM Client)
```python
# Adapt different LLM APIs to common interface
class VercelAIClient(BaseLLMClient):
    # Adapts OpenAI API to our interface
```

---

## 🧪 Testing Structure

### **Unit Tests**

#### **`tests/test_tools.py`**
```python
# Test individual tools in isolation
async def test_math_tool():
    tool = MathTool()
    result = await tool.execute(expression="2 + 2")
    assert result == 4

async def test_math_division_by_zero():
    tool = MathTool()
    with pytest.raises(ValueError):
        await tool.execute(expression="10 / 0")
```

#### **`tests/test_agent.py`**
```python
# Test agent with mocked LLM
async def test_agent_tool_call(mock_llm):
    # Mock LLM responses
    mock_llm.generate_response.side_effect = [
        {"tool_calls": [...]},  # First: call tool
        {"content": "Answer"}   # Second: final answer
    ]

    agent = Agent(llm_client=mock_llm)
    result = await agent.run(goal="Test")

    assert result.status == "success"
```

#### **`tests/test_api.py`**
```python
# Test HTTP endpoints
def test_run_task_endpoint(client):
    response = client.post("/run-task", json={
        "goal": "Calculate 2+2"
    })
    assert response.status_code == 200
    assert "result" in response.json()
```

---

## 📊 Data Flow Diagram

```
┌──────────────┐
│     User     │
└──────┬───────┘
       │ 1. Request
       ▼
┌──────────────────┐
│   FastAPI API    │
└──────┬───────────┘
       │ 2. Call agent.run()
       ▼
┌──────────────────────────────────────┐
│          Agent Core                  │
│  ┌────────────┐      ┌────────────┐ │
│  │   State    │◄────►│   Trace    │ │
│  └────────────┘      └────────────┘ │
└──────┬───────────────────────┬──────┘
       │ 3. Ask LLM            │ 5. Execute tool
       ▼                       ▼
┌──────────────┐      ┌──────────────────┐
│  LLM Client  │      │      Tools       │
└──────┬───────┘      └──────┬───────────┘
       │ 4. Response         │ 6. Result
       │                     │
       └──────┬──────────────┘
              │ 7. Final result
              ▼
       ┌──────────────┐
       │  AgentResult │
       │  + Trace     │
       └──────────────┘
```

---

## 🔧 Configuration Flow

```
.env file
   ↓
Loaded by pydantic-settings
   ↓
src/config/settings.py
   ↓
Settings object (singleton)
   ↓
Used by components:
   • LLM Client (API key, model)
   • API (host, port)
   • Agent (max_steps, timeout)
   • Trigger.dev (API key)
```

---

## 🚀 Extension Points

### **Adding a New Tool**

```python
# 1. Create tool class
class MyCustomTool(BaseTool):
    @property
    def name(self):
        return "my_custom_tool"

    @property
    def description(self):
        return "Does something custom"

    def _get_parameters(self):
        return {
            "param1": ToolParameter(
                type="string",
                description="First parameter"
            )
        }

    async def execute(self, param1: str):
        # Do the thing
        return {"result": "done"}

# 2. Register with agent
tool = MyCustomTool()
agent.register_tool(tool)

# 3. That's it! Agent can now use it
```

### **Adding a New LLM Provider**

```python
# 1. Implement BaseLLMClient
class ClaudeClient(BaseLLMClient):
    async def generate_response(self, messages, tools, ...):
        # Call Claude API
        response = await anthropic.messages.create(...)

        # Convert to standard format
        return {
            "content": response.content,
            "tool_calls": [],  # Convert format
            "finish_reason": "stop"
        }

# 2. Use with agent
agent = Agent(llm_client=ClaudeClient())
```

### **Adding a New Storage Backend**

```python
# 1. Implement BaseStorage
class PostgresStorage(BaseStorage):
    async def add_note(self, proposal_id, note):
        await db.execute(
            "INSERT INTO notes VALUES ($1, $2)",
            proposal_id, note
        )

    async def get_notes(self, proposal_id):
        return await db.fetch_all(
            "SELECT note FROM notes WHERE proposal_id = $1",
            proposal_id
        )

# 2. Replace global storage
governance_storage = PostgresStorage()
```

---

## 📈 Performance Considerations

### **Async/Await Throughout**
```python
# All I/O operations are async
async def run(...):
    result = await llm_client.generate_response(...)
    tool_result = await tool.execute(...)
```

**Why?** Non-blocking I/O = handle multiple requests concurrently

### **Tool Execution**
- Tools execute concurrently when possible
- Timeout protection via `settings.agent_timeout`
- Error isolation (one tool failure doesn't crash agent)

### **LLM Caching**
```python
# Can add caching layer
class CachedLLMClient(BaseLLMClient):
    async def generate_response(self, messages, ...):
        cache_key = hash(messages)
        if cache_key in cache:
            return cache[cache_key]

        result = await actual_llm.generate_response(...)
        cache[cache_key] = result
        return result
```

---

## 🔐 Security Features

### **1. Safe Math Evaluation**
- AST parsing instead of `eval()`
- Whitelist of allowed operations
- No code execution

### **2. Input Validation**
- Pydantic validates all inputs
- Type checking
- Required field enforcement

### **3. Error Handling**
- Try/catch around all external calls
- No error details leaked to user
- Structured error responses

### **4. Environment Variables**
- Secrets in .env (not committed)
- No hardcoded API keys
- Settings validation on startup

---

## 📝 Summary

This codebase implements a **production-ready LLM agent system** with:

✅ **Clean Architecture** - Separation of concerns, SOLID principles
✅ **Extensibility** - Easy to add tools, LLMs, storage backends
✅ **Type Safety** - Full type hints, Pydantic validation
✅ **Observability** - Complete execution traces
✅ **Testability** - Abstract interfaces, dependency injection
✅ **Production-Ready** - Error handling, async/await, Docker support
✅ **O Ecosystem Ready** - Governance tools, extensible for onchain/IPFS

The agent can:
- 🧠 Reason about tasks
- 🔧 Use multiple tools in sequence
- 📝 Track complete execution history
- 🌐 Expose REST API
- ⏰ Run on schedules (Trigger.dev)
- 🔄 Swap LLM providers easily

---

**Questions?** Check specific files or ask about any component!
