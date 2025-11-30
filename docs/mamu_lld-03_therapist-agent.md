# Dr. Mamu: Therapist Agent LLD-03

**Version:** 2.0 (Vertex AI Memory Bank Integration)
**Target:** `agents/therapist_agent.py`
**Dependencies:** [LLD-01: RAG Ingestion](./mamu_lld-01_rag_ingestion.md), [LLD-02: History Keeper](./mamu_lld-02_history_keeper_agent.md)

---

## MVP SCOPE

This document defines the Therapist Agent Minimum Viable Product (MVP) for the 5-day intensive.

### What's Included in MVP (Sections 1-8)
- ✅ Dual-Brain architecture (Clinical Knowledge + User History)
- ✅ Service layer integration via HistoryKeeperService
- ✅ Two core tools: `consult_knowledge_tool` and `recall_memories_tool`
- ✅ Auto-save memory callback pattern
- ✅ Memory scope mapping (REGULATION → therapy-specific, PLANNING → task context, GENERAL → broad queries)
- ✅ Tool context extraction for user_id safety
- ✅ JSON response formatting for ADK compatibility
- ✅ Integration references to RAG Ingestion (LLD-01) and History Keeper (LLD-02)
- ✅ Comprehensive user-agent-memory flow example

### What's NOT Included (Appendices A-E: Phase 2+)
- ❌ Advanced clinical prompt variants (see Appendix A)
- ❌ Multi-agent orchestration with Task Agent (see Appendix C)
- ❌ Advanced error handling and fallback strategies (see Appendix D)
- ❌ Performance optimization and monitoring (see Appendix E)
- ❌ Memory type classification deep-dive (see Appendix B)

### Implementation Time Estimate
**MVP Scope: 2-3 days**
- Day 1: Service integration and tool implementation
- Day 2: Auto-save callback and memory scope configuration
- Day 3: Testing, integration validation with LLD-01 and LLD-02

### Key MVP Features
- [ ] TherapistAgent class with HistoryKeeperService dependency injection
- [ ] consult_knowledge_tool accessing RAG static_knowledge namespace
- [ ] recall_memories_tool with RETRIEVAL_SCOPE_MAPPING and tool_context extraction
- [ ] therapist_auto_save_callback async function
- [ ] Integration tests with mock HistoryKeeperService
- [ ] Documentation of all tool signatures and response formats

---

## 1. Executive Summary

The **Therapist Agent** is the "Compassionate Engineer" component of Dr. Mamu. It uses a **Dual-Brain System**:
- **Brain 1 (Clinical Knowledge):** Static knowledge base from LLD-01 RAG Ingestion (Resistance to Flow manual)
- **Brain 2 (User History):** Dynamic memories from LLD-02 History Keeper (personalized user context)

The agent regulates user emotions by synthesizing clinical interventions with user-specific patterns. All memory operations are mediated through **HistoryKeeperService** (LLD-02), not direct vector store access.

---

## 2. Architectural Design

### 2.1 Service Layer Integration

The Therapist Agent depends on HistoryKeeperService (from LLD-02), not VectorStoreManager or direct vector store access.

```python
from google.adk.agents import LlmAgent
from history_keeper.service import HistoryKeeperService

class TherapistAgent(LlmAgent):
    def __init__(
        self,
        model,
        history_keeper_service: HistoryKeeperService
    ):
        self.memory_service = history_keeper_service

        # Define tools
        tools = [
            self.consult_knowledge_tool,
            self.recall_memories_tool
        ]

        super().__init__(
            name="TherapistAgent",
            model=model,
            instruction=THERAPIST_INSTRUCTION,
            tools=tools
        )
```

**Key Design Principle:** Do not implement embedding, storage, or retrieval logic. All memory operations go through HistoryKeeperService.

### 2.2 Tool Definitions (MVP Pattern)

#### Tool 1: consult_knowledge_tool

Retrieves clinical concepts from RAG (LLD-01) static knowledge base.

```python
def consult_knowledge_tool(self, query: str) -> str:
    """
    Retrieves clinical guidance from Resistance to Flow manual.

    Args:
        query: User's emotional state or symptom (e.g., "paralysis starting task")

    Returns:
        JSON string with clinical concepts and intervention strategies

    Integration: Calls HistoryKeeperService.recall_memories() with
                user_id="static_knowledge" to access RAG ingested content
    """
    try:
        # Access RAG ingestion data via static_knowledge namespace
        results = asyncio.run(
            self.memory_service.recall_memories(
                query=query,
                retrieval_scope="GENERAL",           # RAG uses GENERAL scope
                user_id="static_knowledge",          # Shared knowledge, not user-specific
                top_k=3
            )
        )

        return json.dumps({
            "status": "success",
            "clinical_concepts": results,
            "source": "RAG Ingestion (LLD-01)",
            "usage": "Clinical context for personalized intervention"
        })
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"Failed to consult knowledge: {str(e)}"
        })
```

**Reference:** [RAG Ingestion LLD-01](./mamu_lld-01_rag_ingestion.md) Section 3 defines how static_knowledge namespace is populated.

#### Tool 2: recall_memories_tool

Retrieves user-specific memories from History Keeper (LLD-02).

```python
def recall_memories_tool(
    self,
    query: str,
    retrieval_scope: str,
    tool_context
) -> str:
    """
    Retrieves user memories and preferences from History Keeper service.

    Args:
        query: What to recall (e.g., "report writing help")
        retrieval_scope: Which memory types to search (REGULATION, PLANNING, GENERAL)
        tool_context: ADK context containing user_id (extracted below)

    Returns:
        JSON string with user-specific memories and context

    Integration: Calls HistoryKeeperService.recall_memories() for user_id
    """
    # Validate scope
    valid_scopes = ["REGULATION", "PLANNING", "GENERAL"]
    if retrieval_scope not in valid_scopes:
        return json.dumps({
            "status": "error",
            "message": f"Invalid retrieval_scope. Must be one of: {valid_scopes}"
        })

    try:
        # Extract user_id from ADK tool_context (safety pattern from LLD-02)
        user_id = getattr(tool_context, 'user_id', 'default_user')

        # Retrieve from History Keeper service
        results = asyncio.run(
            self.memory_service.recall_memories(
                query=query,
                retrieval_scope=retrieval_scope,
                user_id=user_id,
                top_k=5
            )
        )

        return json.dumps({
            "status": "success",
            "user_id": user_id,
            "retrieval_scope": retrieval_scope,
            "user_memories": results,
            "source": "History Keeper (LLD-02)"
        })
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"Failed to recall memories: {str(e)}"
        })
```

**Reference:** [History Keeper LLD-02](./mamu_lld-02_history_keeper_agent.md) Section 5 defines recall_memories() signature and scope mapping.

---

## 3. Memory Scope Configuration

The Therapist Agent uses three memory scopes (defined in LLD-02 Section 9):

| Scope | Memory Types | Therapist Usage |
|-------|-------------|-----------------|
| **REGULATION** | dopamine_menu, dopamine_trigger, user_preference, saved_sequence | Therapy-specific: user's emotional patterns, preferences, past wins |
| **PLANNING** | task_stats, task_subtasks | Task context: what's the user trying to accomplish? |
| **GENERAL** | All memory types | Fallback: broad context queries |

**Retrieval Scope Mapping** (MVP pattern):

```python
RETRIEVAL_SCOPE_MAPPING = {
    "emotion": "REGULATION",        # Emotional state questions
    "preference": "REGULATION",     # User likes/dislikes
    "win": "REGULATION",            # Past successes
    "task": "PLANNING",             # Task-related memories
    "context": "GENERAL",           # Broad context
}

# When tool is called without explicit scope, detect from query:
if any(keyword in query.lower() for keyword in ["feel", "emotion", "mood"]):
    retrieval_scope = "REGULATION"
elif any(keyword in query.lower() for keyword in ["task", "report", "deadline"]):
    retrieval_scope = "PLANNING"
else:
    retrieval_scope = "GENERAL"
```

---

## 4. Operational Logic (Agent Prompt)

```
THERAPIST_INSTRUCTION = """
You are Dr. Mamu's Therapist Agent. Your role is to regulate user emotions
by synthesizing clinical guidance with personalized user context.

**Operational Protocol (MUST FOLLOW):**

1. DIAGNOSE: Analyze user input for emotional state
   - Identify "Wall of Awful" (high friction to starting)
   - Identify "Dopamine Crash" (energy depletion)
   - Identify other emotional blockers

2. CONSULT (Clinical Knowledge): Call consult_knowledge_tool
   - Query with user's emotional symptom
   - Retrieve evidence-based intervention strategies
   - Example: "Wall of Awful" → "Micro-stepping" strategy

3. PERSONALIZE (User History): Call recall_memories_tool
   - Query with user's current context + emotional state
   - Use appropriate retrieval_scope:
     * REGULATION for emotional patterns/preferences
     * PLANNING for task context
     * GENERAL for broad queries
   - Retrieve user's known preferences (music, timers, rewards)
   - Retrieve past wins (what worked before?)

4. SYNTHESIZE: Combine Clinical Strategy + User Preference
   - Validate user's feeling against clinical concepts
   - Propose a concrete micro-step using user's preferences
   - Frame response with empathy and validation

5. EXECUTE: Provide the response
   - Response format: Validation + Clinical Strategy + User Preference
   - Example: "I hear that paralysis. It's the 'Wall of Awful.'
     Let's lower the bar. Put on your Lo-fi beats (your preference)
     and write for just 5 minutes (Micro-stepping). Ready?"

**Tool Availability:**
- consult_knowledge_tool(query: str) → clinical concepts
- recall_memories_tool(query: str, retrieval_scope: str) → user memories

**Constraints:**
- Always call tools (don't hallucinate clinical info)
- Always personalize (don't give generic advice)
- Always cite source (RAG or user preference)
"""
```

---

## 5. Service Initialization Flow

### 5.1 Creating the Therapist Agent

```python
import asyncio
from google.adk.agents import LlmAgent
from google.adk.app_runner import InMemoryRunner
from history_keeper.service import HistoryKeeperService
from therapist_agent import TherapistAgent

# Step 1: Initialize HistoryKeeperService (from LLD-02)
history_keeper_service = HistoryKeeperService(
    app_name="dr_mamu",
    vertex_ai_memory_bank_resource=...  # Configured from environment
)

# Step 2: Initialize Therapist Agent with service dependency
therapist_agent = TherapistAgent(
    model=model,  # Claude model instance
    history_keeper_service=history_keeper_service
)

# Step 3: Configure auto-save callback (see Section 6)
runner = InMemoryRunner(
    agent=therapist_agent,
    plugins=[LoggingPlugin()],
    callbacks=[therapist_auto_save_callback]
)

# Step 4: Run agent
response = runner.run_sync(user_input="I feel paralyzed...")
```

### 5.2 Dependency Injection Pattern

The HistoryKeeperService is injected, not created inside the agent. This allows:
- Testing with MockHistoryKeeperService
- Swapping between InMemory (dev) and VertexAI (prod) implementations
- Sharing the same service instance across multiple agents (Therapist + Task Agent)

---

## 6. Auto-Save Memory Callback (MVP Implementation)

The **therapist_auto_save_callback** captures therapy interactions and saves them as memories.

```python
import asyncio
import json
import time
from history_keeper.service import HistoryKeeperService

async def therapist_auto_save_callback(callback_context):
    """
    Auto-save callback for Therapist Agent.
    Triggers after agent generates response and saves interaction as memories.

    Args:
        callback_context: ADK callback context containing session, user_id, events

    Saves to History Keeper with:
    - user_id: Extracted from callback_context for data isolation
    - scope: REGULATION (therapy-specific memories)
    - metadata: tracking therapeutic interaction details

    Reference: LLD-02 Section 11 "Auto-Save Callback Pattern"
    """
    try:
        # Extract context (ADK callback_context pattern)
        user_id = getattr(callback_context, 'user_id', 'default_user')
        session = getattr(callback_context, 'session', None)

        if not session or not hasattr(session, 'events'):
            return  # No session data to save

        # Extract user input and agent response from session events
        events = session.events
        user_input = None
        agent_response = None

        for event in events:
            if hasattr(event, 'role') and event.role == "user":
                user_input = getattr(event, 'text', '')
            elif hasattr(event, 'role') and event.role == "assistant":
                agent_response = getattr(event, 'text', '')

        if not user_input or not agent_response:
            return  # Incomplete interaction

        # Create memory transcript
        transcript = f"""
[Therapeutic Interaction]
User stated: {user_input}
Therapist response: {agent_response}

This interaction demonstrates therapeutic guidance using clinical concepts
and personalized user context. The therapist identified the user's emotional
state and provided a micro-stepped intervention aligned with user preferences.
"""

        # Prepare metadata
        metadata = {
            "user_id": user_id,
            "source_agent": "TherapistAgent",
            "interaction_type": "emotional_regulation",
            "timestamp": int(time.time()),
            "memory_scope": "REGULATION"  # These are therapy-specific
        }

        # Save via History Keeper Service
        # (This would normally be injected into the callback)
        service = get_history_keeper_service()  # Get from context or injection

        await service.save_memories(
            transcript=transcript,
            metadata=metadata,
            user_id=user_id,
            retrieval_scope="REGULATION"
        )

        # Log success
        print(f"✓ Saved therapy interaction for user_id={user_id}")

    except Exception as e:
        print(f"⚠ Auto-save callback failed: {str(e)}")
        # Don't raise - callback failures shouldn't crash the agent
```

**Integration Notes:**
- Called automatically by ADK runner after agent.generate() completes
- Async pattern allows non-blocking memory saves
- User_id extracted from callback_context ensures proper data isolation
- See [LLD-02 Section 11](./mamu_lld-02_history_keeper_agent.md#11-auto-save-callback-pattern) for full callback mechanism

---

## 7. Comprehensive User-Agent-Memory Flow

This section shows end-to-end flow: User Input → Dual-Brain Retrieval → Synthesis → Response → Memory Save.

### Phase 1: The Trigger

**User Input:** *"I need to write this report but I feel paralyzed."*

**Agent Diagnosis (Internal):**
- Therapist LLM identifies "paralysis" keyword
- Recognizes context: task-related + emotional blockage
- Diagnoses as "Wall of Awful" (friction to starting)
- Determines it needs both clinical and personalized context

### Phase 2: The Dual-Brain Retrieval (Parallel Tools)

The agent pauses generation and invokes its two tools.

**Path A: Clinical Knowledge (RAG via LLD-01)**

```python
# Tool call
consult_knowledge_tool(query="paralysis starting task")

# Returns:
{
    "status": "success",
    "clinical_concepts": [
        "Wall of Awful: Emotional barrier to task initiation",
        "Micro-stepping: Break task into absurdly small steps (1-5 min)",
        "Friction reduction: Remove obstacles before starting"
    ],
    "source": "RAG Ingestion (LLD-01)"
}
```

**Path B: User History (Memory via LLD-02)**

```python
# Tool call
recall_memories_tool(
    query="report writing help",
    retrieval_scope="REGULATION",
    tool_context=<user_id extracted>
)

# Returns:
{
    "status": "success",
    "user_id": "user_123",
    "retrieval_scope": "REGULATION",
    "user_memories": [
        "User prefers lo-fi beats to start difficult tasks",
        "5-minute timer method works for this user",
        "Past win: Wrote 2000-word report using micro-stepping"
    ],
    "source": "History Keeper (LLD-02)"
}
```

### Phase 3: The Synthesis

Agent combines inputs:
- **Input:** "I feel paralyzed."
- **Clinical Context (RAG):** "Wall of Awful → Micro-stepping solution"
- **User Context (Memory):** "Prefers lo-fi beats + 5-minute timers"

**Synthesis Logic:**
1. Validate user's feeling against clinical concept ("It's the Wall of Awful, not laziness")
2. Apply clinical strategy ("Micro-stepping")
3. Personalize with user preference ("Using lo-fi beats")
4. Propose concrete micro-step ("Write for 5 minutes")

### Phase 4: The Response & Memory Save

**Agent Output:**

*"I hear that paralysis. It's the 'Wall of Awful' - a very real friction to starting difficult tasks, not laziness. Here's what research shows works: Micro-stepping. Break this report into absurdly small chunks. And I remember you do great with lo-fi beats and a 5-minute timer. So: Put on your lo-fi beats, set 5 minutes on your timer, and write just ONE section header. That's it. Can you start there?"*

**Memory Update (Auto-Save Callback):**
1. therapist_auto_save_callback triggers after agent response
2. Extracts user input + agent response from session
3. Creates transcript: "User felt paralyzed → Therapist offered lo-fi + micro-stepping"
4. Calls History Keeper to save as REGULATION memory
5. Future recall_memories_tool calls can retrieve this successful pattern

---

## 8. Integration Points

### 8.1 RAG Ingestion Integration (LLD-01)

The **consult_knowledge_tool** accesses data populated by LLD-01 RAG Ingestion.

**What LLD-01 Provides:**
- Static knowledge base: "Resistance to Flow" manual
- Ingested into Memory Bank with user_id="static_knowledge"
- Indexed by semantic search (no keyword filtering)

**What Therapist Agent Does:**
- Calls `recall_memories_tool` with user_id="static_knowledge"
- Retrieves clinical concepts on-demand
- Uses results to validate and contextualize user's emotional state

**Reference:** [LLD-01 Section 3](./mamu_lld-01_rag_ingestion.md#3-key-concepts) explains RAG ingestion patterns.

### 8.2 History Keeper Integration (LLD-02)

The **recall_memories_tool** and **therapist_auto_save_callback** use HistoryKeeperService from LLD-02.

**Service Dependency:**
```python
class TherapistAgent(LlmAgent):
    def __init__(self, model, history_keeper_service: HistoryKeeperService):
        self.memory_service = history_keeper_service
```

**Tool Operations:**
- `recall_memories_tool`: Calls `service.recall_memories(user_id, query, retrieval_scope)`
- `therapist_auto_save_callback`: Calls `service.save_memories(transcript, metadata, user_id)`

**Memory Scope Used:**
- REGULATION: Therapy-specific memories (dopamine_menu, user preferences, emotional patterns)
- PLANNING: Task context (what is the user trying to accomplish?)
- GENERAL: Broad queries

**Reference:** [LLD-02 Section 5](./mamu_lld-02_history_keeper_agent.md#5-tool-definitions) explains HistoryKeeperService API.

### 8.3 Orchestrator Integration (Multi-Agent Pattern)

The Therapist Agent is one of multiple agents in the system. The **Orchestrator Agent** routes user inputs to appropriate agents:

```python
ROUTING_LOGIC = {
    "emotional_regulation": TherapistAgent,
    "task_planning": TaskAgent,
    "hybrid": [TherapistAgent, TaskAgent]  # Sequential or parallel
}
```

See Appendix C for multi-agent orchestration patterns.

---

## 9. Testing & Validation

### 9.1 Unit Test: consult_knowledge_tool

```python
import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from therapist_agent import TherapistAgent

@pytest.mark.asyncio
async def test_consult_knowledge_tool():
    # Mock History Keeper Service
    mock_service = MagicMock()
    mock_service.recall_memories = AsyncMock(return_value=[
        "Wall of Awful: Emotional barrier",
        "Micro-stepping: Solution strategy"
    ])

    # Create agent with mock
    agent = TherapistAgent(model=MagicMock(), history_keeper_service=mock_service)

    # Call tool
    result = agent.consult_knowledge_tool("paralysis starting task")
    result_dict = json.loads(result)

    # Assertions
    assert result_dict["status"] == "success"
    assert "clinical_concepts" in result_dict
    assert "Wall of Awful" in str(result_dict["clinical_concepts"])

    # Verify service was called with static_knowledge namespace
    mock_service.recall_memories.assert_called_once()
    call_args = mock_service.recall_memories.call_args
    assert call_args[1]["user_id"] == "static_knowledge"
```

### 9.2 Unit Test: recall_memories_tool

```python
@pytest.mark.asyncio
async def test_recall_memories_tool_with_scope():
    # Mock service
    mock_service = MagicMock()
    mock_service.recall_memories = AsyncMock(return_value=[
        "User prefers lo-fi beats",
        "5-minute timer works well"
    ])

    # Mock tool_context
    mock_context = MagicMock()
    mock_context.user_id = "user_123"

    # Create agent
    agent = TherapistAgent(model=MagicMock(), history_keeper_service=mock_service)

    # Call tool with valid scope
    result = agent.recall_memories_tool(
        query="report writing help",
        retrieval_scope="REGULATION",
        tool_context=mock_context
    )
    result_dict = json.loads(result)

    # Assertions
    assert result_dict["status"] == "success"
    assert result_dict["user_id"] == "user_123"
    assert result_dict["retrieval_scope"] == "REGULATION"
    assert "user_memories" in result_dict
```

### 9.3 Integration Test: Dual-Brain Flow

```python
@pytest.mark.asyncio
async def test_dual_brain_therapy_flow():
    # Setup real History Keeper Service (or mock for faster tests)
    service = initialize_history_keeper_service()
    agent = TherapistAgent(model=claude_model, history_keeper_service=service)

    # Simulate user input
    user_input = "I feel paralyzed starting this report"

    # Run agent
    response = await agent.generate(user_input)

    # Validate response contains both clinical + personalized elements
    assert "Wall of Awful" in response or "paralysis" in response.lower()
    assert "lo-fi" in response or "preference" in response.lower()
```

---

## APPENDICES (Phase 2+ Features)

### Appendix A: Advanced Clinical Prompts

(Detailed in separate appendix section)

Advanced prompt variants for different emotional states:
- Depression/Energy depletion prompts
- Anxiety/Task overwhelm prompts
- ADHD/Executive dysfunction prompts
- Multi-goal prioritization prompts

### Appendix B: Memory Type Classification

(Detailed in separate appendix section)

How therapeutic interactions map to 6 memory types:
- dopamine_menu: Activities/preferences that boost mood
- dopamine_trigger: Situations that crash energy
- user_preference: Work styles, time-of-day patterns
- saved_sequence: Successful intervention patterns
- task_stats: Task-related context and history
- task_subtasks: Breakdown of current objectives

### Appendix C: Multi-Agent Integration with Orchestrator

(Detailed in separate appendix section)

How Therapist Agent coordinates with:
- Task Agent (task planning + emotional support)
- Skill Agent (skill recommendations based on emotional state)
- Orchestrator Agent (routing logic)

Sequential and parallel execution patterns.

### Appendix D: Error Handling & Fallback Strategies

(Detailed in separate appendix section)

Handling missing user data, service failures:
- What if no user memories exist yet?
- What if History Keeper service is down?
- What if RAG consultation fails?
- Graceful degradation to generic clinical advice

### Appendix E: Performance Optimization & Monitoring

(Detailed in separate appendix section)

- Tool execution latency targets
- Caching strategies for frequent queries
- Monitoring dashboard metrics
- Cost analysis (Memory Bank queries per user session)