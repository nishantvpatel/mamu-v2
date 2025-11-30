# **Dr. Mamu v2: History Keeper Agent Design Specification**

**Version:** 2.0 (Vertex AI Memory Bank)
**Target:** Python Module (modules/history_keeper_agent.py)
**Last Updated:** November 30, 2025

---

## **MVP SCOPE**

### **What's Included in MVP (Minimum Viable Product)**

The MVP focuses on **core memory functionality** for the Orchestrator agent. This is what you need to build a working History Keeper in **4-5 days**:

**MVP Sections:**
1. ✅ Executive Summary (Sec 1)
2. ✅ Component Architecture (Sec 2)
3. ✅ Data Structures (Sec 3)
4. ✅ HistoryKeeperService - Basic Implementation (Sec 4.1, 4.2.0-4.2.4)
5. ✅ ADK Integration - Core Tools (Sec 5.1-5.3)
6. ✅ Agent Configuration - Basic Setup (Sec 6.1-6.2)
7. ✅ Memory Operations (Sec 7 - MVP version, simplified)
8. ✅ Testing & Validation (Sec 8)
9. ✅ Migration from v1 (Sec 9)

**NOT in MVP (Appendix for Phase 2+):**
- Appendix A: Advanced Development Setup (multi-environment switching, configuration classes)
- Appendix B: Security & Auditing (detailed audit logs, permission models)
- Appendix C: Advanced Performance (caching, rate limiting, consolidation monitoring)
- Appendix D: Advanced Configuration & Routing (multi-agent examples, environment-specific configs)

### **MVP Implementation Time Estimate**

- **Core Service (4 days):** HistoryKeeperService + basic methods
- **ADK Integration (1 day):** Tools and callbacks
- **Testing (1 day):** Basic unit + integration tests
- **Total: 4-5 days** (spread over 1 week)

### **MVP Key Features**

✅ Save conversation transcripts to Vertex AI Memory Bank
✅ Classify memories into 6 types (dopamine_menu, task_stats, etc.)
✅ Retrieve memories using semantic search with scope filtering
✅ Integrate with Orchestrator agent via Tools and Callbacks
✅ Basic memory consolidation (rely on Memory Bank's automatic consolidation)
✅ Data isolation by user_id

### **After MVP (Phase 2 Features)**

🔮 Multi-environment dev/prod switching
🔮 Advanced consolidation monitoring and control
🔮 Detailed security auditing and compliance logging
🔮 Query caching and rate limiting optimization
🔮 Advanced configuration management
🔮 Multi-agent routing and integration

---

## **1. Executive Summary**

The History Keeper Agent is a centralized service layer that manages all long-term state for Dr. Mamu using **Vertex AI Memory Bank**. It provides intelligent memory storage and retrieval for user conversations, preferences, dopamine menus, task histories, and therapeutic insights.

### **Key Capabilities**

- **Automatic Memory Classification:** LLM-powered analysis to categorize conversation content
- **Semantic Retrieval:** Meaning-based search across all user memories
- **Persistent Storage:** Cloud-backed, survives application restarts
- **Intelligent Consolidation:** LLM extracts key facts, discards conversational noise
- **Unified Interface:** Same memory service shared with RAG ingestion

### **Architecture Philosophy**

- **Service Layer Pattern:** Encapsulate memory logic in reusable service
- **ADK Integration:** Expose functionality via Tools and Callbacks
- **Managed Storage:** Leverage Vertex AI Memory Bank's automatic features
- **Flexible Metadata:** Rich classification system for targeted retrieval

---

## **2. Component Architecture**

### **2.1 System Overview**

```
┌─────────────────────────────────────────────────────────────┐
│                   HISTORY KEEPER ARCHITECTURE                │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Orchestrator Agent                                          │
│  ├─ Tools: recall_memories_tool()                           │
│  └─ Callbacks: auto_save_memory_callback()                  │
│           ↓                                                  │
│  HistoryKeeperService (Service Layer)                       │
│  ├─ save_memories()                                         │
│  ├─ recall_memories()                                       │
│  ├─ _classify_memory()                                      │
│  └─ _extract_entities()                                     │
│           ↓                                                  │
│  Vertex AI Memory Bank (BaseMemoryService)                  │
│  ├─ Automatic embedding generation                          │
│  ├─ Automatic vector storage                                │
│  ├─ Semantic search                                         │
│  └─ LLM-powered consolidation                               │
│           ↓                                                  │
│  Memory Organization (by user_id)                           │
│  ├─ user_123 → Personal memories                            │
│  ├─ user_456 → Personal memories                            │
│  └─ static_knowledge → RAG documents (shared)               │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### **2.2 Design Patterns**

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| **Service Layer** | `HistoryKeeperService` class | Centralize memory logic |
| **Singleton** | Global service instance | Single point of access |
| **Adapter** | ADK Tool wrappers | Integrate with agent framework |
| **Observer** | Callback functions | Automatic memory ingestion |
| **Strategy** | Retrieval scope mapping | Flexible search strategies |

---

## **3. Data Structures**

### **3.1 Memory Types Classification**

The History Keeper classifies all memories into one of six types:

| Memory Type | Description | Example Use Case | Metadata Context |
|-------------|-------------|------------------|------------------|
| **dopamine_menu** | Activities that boost dopamine and make user feel good | "User enjoys morning walks with music" | `{category: "physical", energy_cost: "low"}` |
| **task_stats** | Task execution statistics and performance data | "Report writing took 2 hours instead of estimated 1 hour" | `{estimated_duration: 60, actual_duration: 120}` |
| **user_preference** | General user likes, dislikes, and preferences | "User prefers visual timers over audio alerts" | `{type: "tool_preference", strength: "strong"}` |
| **saved_sequence** | Step-by-step sequences or routines (coping or execution) | "User's morning routine: shower → coffee → check calendar" | `{sequence_type: "coping", steps: [...]}` |
| **task_subtasks** | Task breakdown and subtask information | "Shopping breakdown: list → route → budget → execute" | `{subtask_list: [...], granular_level: "L2"}` |
| **dopamine_trigger** | Identified executive dysfunction triggers causing stress | "User gets overwhelmed by open-ended tasks" | `{trigger_type: "ambiguity", intensity: "high"}` |

### **3.2 Retrieval Scopes**

Memories are organized into three retrieval scopes for efficient targeted search:

```python
RETRIEVAL_SCOPE_MAPPING = {
    "PLANNING": ["task_stats", "saved_sequence", "task_subtasks"],
    "REGULATION": ["dopamine_menu", "dopamine_trigger", "user_preference"],
    "GENERAL": ["user_preference", "saved_sequence"]
}
```

**Usage Pattern:**
- **Task Agent** queries with `retrieval_scope="PLANNING"` → gets task-related memories
- **Therapist Agent** queries with `retrieval_scope="REGULATION"` → gets emotional regulation memories
- **Orchestrator** queries with `retrieval_scope="GENERAL"` → gets broad context

### **3.3 Session Context (Input Structure)**

```python
class SessionContext:
    """
    Input structure for capturing session data.
    Extracted from ADK session events.
    """
    def __init__(
        self,
        user_id: str,              # User identifier
        transcript: str,            # Conversation text to analyze
        source_agent: str,          # "Orchestrator" | "Therapist" | "Task"
        timestamp: int              # Unix timestamp
    ):
        self.user_id = user_id
        self.transcript = transcript
        self.source_agent = source_agent
        self.timestamp = timestamp
```

**Example:**
```python
context = SessionContext(
    user_id="user_123",
    transcript="I really enjoyed going for a run this morning. It cleared my head.",
    source_agent="Therapist",
    timestamp=1732098200
)
```

### **3.4 Memory Storage Format**

Unlike v1 (which used explicit vector schema), v2 leverages Vertex AI Memory Bank's automatic handling. We still structure our data for semantic clarity:

```python
# What we send to Memory Bank:
memory_content = types.Content(
    role="user",
    parts=[
        types.Part(text=transcript),           # Main conversation text
        types.Part(text=f"""
            [Memory Classification]
            Type: {memory_type}
            Entities: {entities}
            Source: {source_agent}
            Context: {context_json}
        """)
    ]
)

# Vertex AI handles:
# - Embedding generation (automatic)
# - Vector storage (automatic)
# - Indexing (automatic)
# - Consolidation (automatic, if enabled)
```

**Benefits:**
- ✅ No manual metadata primitive restrictions
- ✅ No manual vector ID generation
- ✅ No manual embedding creation
- ✅ LLM can consolidate similar memories automatically

---

## **4. HistoryKeeperService Implementation**

### **4.1 Service Initialization**

```python
from google.adk.memory import VertexAiMemoryBankService
from google.adk.models.google_llm import Gemini
from typing import Dict, List, Any

class HistoryKeeperService:
    """
    Centralized service layer for managing long-term memory.
    
    This service encapsulates all memory operations and provides
    a clean interface for agents to store and retrieve memories.
    """
    
    def __init__(
        self,
        memory_service: VertexAiMemoryBankService,
        model: Gemini,
        app_name: str
    ):
        """
        Initialize History Keeper Service.
        
        Args:
            memory_service: Vertex AI Memory Bank service instance
            model: Gemini LLM for memory classification and analysis
            app_name: Application name (e.g., "DrMamu")
        """
        self.memory_service = memory_service
        self.llm = model
        self.app_name = app_name
        
        # Retrieval scope to memory type mappings
        self.retrieval_scope_mapping = {
            "PLANNING": ["task_stats", "saved_sequence", "task_subtasks"],
            "REGULATION": ["dopamine_menu", "dopamine_trigger", "user_preference"],
            "GENERAL": ["user_preference", "saved_sequence"]
        }
        
        print(f"✅ History Keeper Service initialized for app: {app_name}")
```

### **4.2 Core Methods - Complete API Reference**

#### **4.2.0 Method Signatures Quick Reference**

```python
# Complete HistoryKeeperService API

class HistoryKeeperService:
    # Constructor
    def __init__(
        self,
        memory_service: Union[InMemoryMemoryService, VertexAiMemoryBankService],
        model: Gemini,
        app_name: str
    ) -> None:
        """Initialize History Keeper with memory backend and LLM."""

    # Core Methods
    async def save_memories(
        self,
        transcript: str,
        metadata: Dict[str, Any]
    ) -> bool:
        """Analyze and save conversation to long-term memory."""

    async def recall_memories(
        self,
        query: str,
        retrieval_scope: str,
        user_id: str,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Search user's long-term memory using semantic search."""

    # Private Methods (internal use)
    async def _classify_memory(self, transcript: str) -> str:
        """Classify memory type using LLM."""

    async def _extract_entities(self, transcript: str) -> List[str]:
        """Extract key entities/tags from conversation."""
```

#### **4.2.1 Save Memories (Write Flow)**

```python
async def save_memories(
    self,
    transcript: str,
    metadata: Dict[str, Any]
) -> bool:
    """
    Analyze conversation and save to long-term memory.
    
    This method:
    1. Classifies the memory type using LLM
    2. Extracts key entities/tags
    3. Stores in Vertex AI Memory Bank with rich context
    
    Args:
        transcript: Conversation text to analyze and store
        metadata: Additional context (user_id, source_agent, timestamp)
    
    Returns:
        True if successful, False otherwise
    
    Example:
        await service.save_memories(
            transcript="I love listening to jazz while coding",
            metadata={
                "user_id": "user_123",
                "source_agent": "Therapist",
                "timestamp": 1732098200
            }
        )
    """
    try:
        # Step 1: Classify memory type using LLM
        memory_type = await self._classify_memory(transcript)
        
        # Step 2: Extract entities for better retrieval
        entities = await self._extract_entities(transcript)
        
        # Step 3: Build rich context for storage
        context_text = f"""
        [Memory Metadata]
        Type: {memory_type}
        Entities: {', '.join(entities)}
        Source: {metadata.get('source_agent', 'Unknown')}
        Timestamp: {metadata.get('timestamp')}
        User ID: {metadata.get('user_id')}
        
        [Memory Classification Reasoning]
        This memory was classified as '{memory_type}' because it contains 
        information relevant to that category for the user's ADHD support needs.
        """
        
        # Step 4: Store in Memory Bank
        # Vertex AI handles embedding generation automatically!
        await self.memory_service.add_memory(
            app_name=self.app_name,
            user_id=metadata.get("user_id", "default_user"),
            content=types.Content(
                role="user",
                parts=[
                    types.Part(text=transcript),      # Main content
                    types.Part(text=context_text)     # Rich metadata
                ]
            )
        )
        
        print(f"[INFO] Memory saved: type={memory_type}, entities={entities[:3]}")
        return True
        
    except Exception as e:
        print(f"[ERROR] Failed to save memory: {str(e)}")
        return False
```

#### **4.2.2 Recall Memories (Read Flow)**

```python
async def recall_memories(
    self,
    query: str,
    retrieval_scope: str,
    user_id: str,
    top_k: int = 5
) -> List[Dict[str, Any]]:
    """
    Search user's long-term memory using semantic search.
    
    This method:
    1. Maps retrieval scope to memory types
    2. Performs semantic search via Vertex AI Memory Bank
    3. Formats and returns relevant memories
    
    Args:
        query: Natural language search query
        retrieval_scope: One of ["PLANNING", "REGULATION", "GENERAL"]
        user_id: User identifier
        top_k: Maximum results to return
    
    Returns:
        List of memory dictionaries with content and metadata
    
    Example:
        memories = await service.recall_memories(
            query="What tasks did I struggle with?",
            retrieval_scope="PLANNING",
            user_id="user_123"
        )
    """
    try:
        # Step 1: Validate scope
        if retrieval_scope not in self.retrieval_scope_mapping:
            retrieval_scope = "GENERAL"
        
        memory_types = self.retrieval_scope_mapping[retrieval_scope]
        
        # Step 2: Enhance query with scope context
        enhanced_query = f"""
        {query}
        
        [Search Context]
        Focus on memories of type: {', '.join(memory_types)}
        Retrieval scope: {retrieval_scope}
        """
        
        # Step 3: Search Memory Bank (semantic search!)
        search_response = await self.memory_service.search_memory(
            app_name=self.app_name,
            user_id=user_id,
            query=enhanced_query
        )
        
        # Step 4: Format results
        results = []
        for memory in search_response.memories[:top_k]:
            if memory.content and memory.content.parts:
                # Extract main text (first part)
                text = memory.content.parts[0].text
                
                # Try to extract metadata (second part if exists)
                metadata_text = ""
                if len(memory.content.parts) > 1:
                    metadata_text = memory.content.parts[1].text
                
                results.append({
                    "content": text,
                    "metadata": metadata_text,
                    "author": memory.author if hasattr(memory, 'author') else "user",
                    "relevance": "high"  # Memory Bank handles ranking
                })
        
        print(f"[INFO] Recalled {len(results)} memories for scope '{retrieval_scope}'")
        return results
        
    except Exception as e:
        print(f"[ERROR] Failed to recall memories: {str(e)}")
        return []
```

#### **4.2.3 Memory Classification (Private Method)**

```python
async def _classify_memory(self, transcript: str) -> str:
    """
    Use LLM to classify memory type from conversation text.
    
    Args:
        transcript: Conversation text to classify
    
    Returns:
        Memory type string (one of 6 valid types)
    """
    classification_prompt = f"""
You are analyzing a conversation to classify the memory type.

CONVERSATION TEXT:
{transcript}

MEMORY TYPES:
1. dopamine_menu - Activities that boost dopamine and make the user feel good
   Example: "I love morning walks with music"

2. task_stats - Task execution data (duration, performance, risks)
   Example: "Report took 2 hours instead of 1 hour estimated"

3. user_preference - User likes, dislikes, or preferences
   Example: "I prefer visual timers over audio alerts"

4. saved_sequence - Step-by-step sequences or routines
   Example: "My morning routine: shower, coffee, check calendar"

5. task_subtasks - Task breakdown or subtask information
   Example: "Shopping needs: list, route planning, budget check"

6. dopamine_trigger - Executive dysfunction triggers causing stress
   Example: "I get overwhelmed by open-ended tasks"

INSTRUCTIONS:
- Analyze the conversation text
- Determine which memory type best fits
- Respond with ONLY the memory type label (e.g., "dopamine_menu")
- If uncertain, default to "user_preference"

RESPONSE:"""

    try:
        response = await self.llm.generate_content_async(
            contents=classification_prompt
        )
        
        memory_type = response.text.strip().lower()
        
        # Validate against allowed types
        valid_types = [
            "dopamine_menu", "task_stats", "user_preference",
            "saved_sequence", "task_subtasks", "dopamine_trigger"
        ]
        
        if memory_type not in valid_types:
            print(f"[WARN] Invalid memory type '{memory_type}', defaulting to 'user_preference'")
            memory_type = "user_preference"
        
        return memory_type
        
    except Exception as e:
        print(f"[ERROR] Classification failed: {str(e)}, using default")
        return "user_preference"
```

#### **4.2.4 Entity Extraction (Private Method)**

```python
async def _extract_entities(self, transcript: str) -> List[str]:
    """
    Extract key entities/tags from conversation text.
    
    Args:
        transcript: Text to analyze
    
    Returns:
        List of 2-5 entity strings for tagging
    """
    extraction_prompt = f"""
Extract 2-5 key entities or tags from this conversation.
Focus on: actions, objects, locations, concepts, emotions.

CONVERSATION:
{transcript}

INSTRUCTIONS:
- Return as comma-separated values only
- No explanations, just the tags
- Keep tags concise (1-3 words each)

EXAMPLE OUTPUT: "morning routine, coffee, planning, energy"

YOUR OUTPUT:"""

    try:
        response = await self.llm.generate_content_async(
            contents=extraction_prompt
        )
        
        entities_text = response.text.strip()
        entities = [e.strip() for e in entities_text.split(",")]
        
        # Limit to 5 entities
        return entities[:5]
        
    except Exception as e:
        print(f"[ERROR] Entity extraction failed: {str(e)}")
        return ["general"]
```

---

## **4.3 Development Environment Setup (MVP)**

### **Simple Development Setup**

For local development without GCP:

```python
from google.adk.memory import InMemoryMemoryService
from google.adk.models.google_llm import Gemini
import time

def initialize_history_keeper_dev():
    """
    Initialize History Keeper for local development.

    Uses in-memory storage - no GCP required!
    Perfect for testing the service logic locally.
    """
    # In-memory service (development only)
    memory_service = InMemoryMemoryService()

    # Gemini LLM
    model = Gemini(model="gemini-2.0-flash-exp")

    # Initialize History Keeper with in-memory service
    service = HistoryKeeperService(
        memory_service=memory_service,
        model=model,
        app_name="DrMamuDev"
    )

    print("✅ History Keeper initialized for DEVELOPMENT")
    return service


# Usage:
history_keeper = initialize_history_keeper_dev()

# Test saving a memory
await history_keeper.save_memories(
    transcript="I tried task breakdown today and it helped!",
    metadata={
        "user_id": "dev_user",
        "source_agent": "Therapist",
        "timestamp": int(time.time())
    }
)

# Test retrieving a memory
memories = await history_keeper.recall_memories(
    query="What helped the user today?",
    retrieval_scope="GENERAL",
    user_id="dev_user"
)
print(f"Found {len(memories)} memories")
```

### **Production Setup**

For deployment with persistent cloud storage:

```python
from google.adk.memory import VertexAiMemoryBankService
import os

def initialize_history_keeper_prod():
    """
    Initialize History Keeper for production with Vertex AI.

    Requires GCP_PROJECT_ID and GCP_LOCATION environment variables.
    """
    memory_service = VertexAiMemoryBankService(
        project_id=os.getenv("GCP_PROJECT_ID"),
        location=os.getenv("GCP_LOCATION", "us-central1")
    )

    model = Gemini(model="gemini-2.0-flash-exp")

    service = HistoryKeeperService(
        memory_service=memory_service,
        model=model,
        app_name="DrMamu"
    )

    print("✅ History Keeper initialized for PRODUCTION")
    return service
```

### **Key Point: Same Interface**

The `HistoryKeeperService` works identically in both environments:

```python
# This code works in dev AND production:
await service.save_memories(transcript, metadata)
memories = await service.recall_memories(query, scope, user_id)
```

**Advanced environment switching and configuration patterns are documented in Appendix A.**

---

## **5. ADK Integration (Tools & Callbacks)**

### **5.1 Global Service Instance (Singleton Pattern)**

```python
# Global instance for dependency injection
_history_keeper_service_instance = None


def initialize_history_keeper(
    memory_service: VertexAiMemoryBankService,
    model: Gemini,
    app_name: str
) -> HistoryKeeperService:
    """
    Initialize the global History Keeper service instance.
    
    Call this once during application startup.
    
    Args:
        memory_service: Vertex AI Memory Bank service
        model: Gemini LLM model
        app_name: Application name (e.g., "DrMamu")
    
    Returns:
        Initialized service instance
    
    Example:
        service = initialize_history_keeper(
            memory_service=VertexAiMemoryBankService(...),
            model=Gemini(model="gemini-2.0-flash-exp"),
            app_name="DrMamu"
        )
    """
    global _history_keeper_service_instance
    _history_keeper_service_instance = HistoryKeeperService(
        memory_service=memory_service,
        model=model,
        app_name=app_name
    )
    print("✅ History Keeper Service initialized and ready")
    return _history_keeper_service_instance


def get_history_keeper_service() -> HistoryKeeperService:
    """
    Get the global History Keeper service instance.
    
    Returns:
        Service instance
    
    Raises:
        RuntimeError: If service not initialized
    """
    if _history_keeper_service_instance is None:
        raise RuntimeError(
            "History Keeper Service not initialized. "
            "Call initialize_history_keeper() first."
        )
    return _history_keeper_service_instance
```

### **5.2 Recall Memories Tool (Agent Interface)**

```python
from google.adk.tools import ToolContext
import json
import asyncio


def recall_memories_tool(
    query: str,
    retrieval_scope: str,
    tool_context: ToolContext
) -> str:
    """
    Tool for agents to search Dr. Mamu's long-term memory.
    
    This tool allows agents to query the History Keeper for relevant
    memories based on retrieval scope and natural language query.
    
    Args:
        query: Natural language search query
        retrieval_scope: One of ["PLANNING", "REGULATION", "GENERAL"]
        tool_context: ADK tool context (automatically provided)
    
    Returns:
        JSON string containing matching memories
    
    Example:
        # Agent calls this tool:
        result = recall_memories_tool(
            query="What tasks did the user struggle with?",
            retrieval_scope="PLANNING",
            tool_context=context
        )
    """
    # Validate scope
    valid_scopes = ["PLANNING", "REGULATION", "GENERAL"]
    if retrieval_scope not in valid_scopes:
        return json.dumps({
            "error": f"Invalid retrieval_scope. Must be one of {valid_scopes}",
            "valid_scopes": valid_scopes
        })
    
    # Get service instance
    try:
        service = get_history_keeper_service()
    except RuntimeError as e:
        return json.dumps({"error": str(e)})
    
    # Get user_id from context
    user_id = getattr(tool_context, 'user_id', 'default_user')
    
    # Perform async search (need event loop handling)
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    try:
        memories = loop.run_until_complete(
            service.recall_memories(
                query=query,
                retrieval_scope=retrieval_scope,
                user_id=user_id,
                top_k=5
            )
        )
        
        return json.dumps({
            "success": True,
            "query": query,
            "scope": retrieval_scope,
            "memories": memories,
            "count": len(memories)
        }, indent=2)
        
    except Exception as e:
        return json.dumps({
            "error": f"Memory recall failed: {str(e)}"
        })
```

### **5.3 Auto-Save Memory Callback**

```python
async def auto_save_memory_callback(callback_context):
    """
    Callback to automatically save session context after each agent turn.
    
    This callback:
    1. Triggers after Orchestrator completes a response
    2. Extracts conversation from session events
    3. Automatically saves to long-term memory
    
    Args:
        callback_context: ADK callback context (automatically provided)
    
    Example Usage:
        orchestrator = LlmAgent(
            ...,
            after_agent_callback=auto_save_memory_callback
        )
    """
    try:
        # Access session from callback context
        session = callback_context._invocation_context.session
        
        # Validate session has events
        if not session.events or len(session.events) == 0:
            print("[WARN] No events in session to save")
            return
        
        # Get last turn from session
        last_turn = session.events[-1]
        
        # Validate turn has content
        if not last_turn.content or not last_turn.content.parts:
            print("[WARN] No content in last turn to save")
            return
        
        # Extract transcript
        transcript = last_turn.content.parts[0].text
        
        # Build metadata context
        context_data = {
            "user_id": getattr(
                callback_context._invocation_context, 
                'user_id', 
                'default_user'
            ),
            "source_agent": "Orchestrator",
            "timestamp": int(datetime.now().timestamp())
        }
        
        # Save to memory
        service = get_history_keeper_service()
        await service.save_memories(
            transcript=transcript,
            metadata=context_data
        )
        
        print("[INFO] Auto-save memory callback completed")
        
    except Exception as e:
        print(f"[ERROR] Auto-save callback failed: {str(e)}")
        # Don't raise - callbacks should fail gracefully
```

---

## **6. Agent Configuration**

### **6.1 Complete Integration Example**

```python
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.memory import VertexAiMemoryBankService
from google.genai import types

# =============================================================================
# STEP 1: Initialize Services
# =============================================================================

# Configuration
GCP_PROJECT_ID = "your-gcp-project"
GCP_LOCATION = "us-central1"
APP_NAME = "DrMamu"
USER_ID = "user_123"

# Retry configuration for API resilience
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504]
)

# Initialize LLM
model = Gemini(
    model="gemini-2.0-flash-exp",
    retry_options=retry_config
)

# Initialize Memory Service (shared across app)
memory_service = VertexAiMemoryBankService(
    project_id=GCP_PROJECT_ID,
    location=GCP_LOCATION
)

# Initialize Session Service
session_service = InMemorySessionService()

# =============================================================================
# STEP 2: Initialize History Keeper
# =============================================================================

initialize_history_keeper(
    memory_service=memory_service,
    model=model,
    app_name=APP_NAME
)

# =============================================================================
# STEP 3: Create Orchestrator Agent with Memory Tools
# =============================================================================

orchestrator = LlmAgent(
    model=model,
    name="DrMamuOrchestrator",
    instruction="""You are Dr. Mamu, an empathetic ADHD support assistant.

Your capabilities:
- Use recall_memories_tool to retrieve past conversations and preferences
- Help users with task planning, emotional regulation, and executive function
- Be supportive, non-judgmental, and practical

When users ask about past interactions or preferences, always check memory first.
""",
    tools=[recall_memories_tool],
    after_agent_callback=auto_save_memory_callback
)

# =============================================================================
# STEP 4: Create Runner
# =============================================================================

runner = Runner(
    agent=orchestrator,
    app_name=APP_NAME,
    session_service=session_service,
    memory_service=memory_service  # Same instance as History Keeper!
)

print("✅ Dr. Mamu configured with History Keeper")
print("   - Automatic memory storage: ✅")
print("   - Memory retrieval tool: ✅")
print("   - Semantic search: ✅")
print("   - Persistent storage: ✅")
```

### **6.2 Usage Example**

```python
async def run_conversation():
    """Example conversation demonstrating automatic memory management."""
    
    # Conversation 1: User shares preferences
    print("\n=== Conversation 1 ===")
    result = await runner.send_message(
        session_id="session_001",
        user_id=USER_ID,
        message="I really love going for walks in the park when I feel stressed. It helps me think clearly."
    )
    print(f"Dr. Mamu: {result.message}")
    # Auto-save callback triggers here ✅
    
    # Conversation 2: Later, in a new session
    print("\n=== Conversation 2 (New Session) ===")
    result = await runner.send_message(
        session_id="session_002",  # Different session!
        user_id=USER_ID,
        message="I'm feeling overwhelmed. What should I do?"
    )
    # Agent uses recall_memories_tool ✅
    # Finds: "user loves walks in park when stressed"
    print(f"Dr. Mamu: {result.message}")
    # Response includes personalized suggestion based on memory!

# Run the example
asyncio.run(run_conversation())
```

---

## **7. Memory Operations by Agent Type**

### **7.1 Therapist Agent Operations**

**Typical Memory Types:**
- `dopamine_menu` - User's dopamine-boosting activities
- `dopamine_trigger` - Identified stressors and triggers
- `user_preference` - Preferences for coping strategies
- `saved_sequence` - Therapeutic sequences (breathing exercises, etc.)

**Example Queries:**
```python
# What helps this user de-stress?
memories = await recall_memories(
    query="What activities help the user manage stress?",
    retrieval_scope="REGULATION",
    user_id=user_id
)

# What are their known triggers?
memories = await recall_memories(
    query="What triggers cause the user to feel overwhelmed?",
    retrieval_scope="REGULATION",
    user_id=user_id
)
```

### **7.2 Task Agent Operations**

**Typical Memory Types:**
- `task_stats` - Historical task performance data
- `task_subtasks` - Preferred breakdown strategies
- `saved_sequence` - Task execution sequences
- `user_preference` - Task management preferences

**Example Queries:**
```python
# How has user performed on similar tasks?
memories = await recall_memories(
    query="How long did writing tasks take in the past?",
    retrieval_scope="PLANNING",
    user_id=user_id
)

# What's the user's preferred breakdown approach?
memories = await recall_memories(
    query="How does the user like to break down shopping tasks?",
    retrieval_scope="PLANNING",
    user_id=user_id
)
```

### **7.3 Orchestrator Operations**

**Typical Memory Types:**
- `user_preference` - General preferences
- `saved_sequence` - Common routines
- Cross-scope queries for holistic context

**Example Queries:**
```python
# General context retrieval
memories = await recall_memories(
    query="What does the user typically do in the morning?",
    retrieval_scope="GENERAL",
    user_id=user_id
)
```

---

## **7. Memory Consolidation (MVP)**

### **Automatic Consolidation**

Vertex AI Memory Bank automatically consolidates memories using LLM-powered extraction. This happens behind the scenes:

1. **Identifies key facts** - Extracts meaningful information
2. **Merges duplicates** - Combines similar memories
3. **Discards noise** - Removes conversational filler
4. **Tracks evolution** - Documents how memories change

### **When Consolidation Happens**

Memory consolidation occurs:
- Automatically in Vertex AI Memory Bank
- When `GenerateMemories` API is called (advanced - see Appendix C)
- Based on memory volume and similarity patterns

### **Example: Consolidation in Action**

```python
# Raw memories from conversations:
"I went for a run today"
"I went jogging yesterday"
"Running helps me think"
"Exercise makes me feel good"

# After automatic consolidation by Memory Bank:
"User enjoys running/jogging as a coping strategy for stress"
```

**For MVP:** Trust Memory Bank's automatic consolidation. Advanced consolidation control is documented in **Appendix C: Advanced Memory Consolidation**.

---

## **8. Testing and Validation**

### **8.1 Unit Tests**

```python
import pytest

@pytest.mark.asyncio
async def test_memory_classification():
    """Test that LLM correctly classifies memory types."""
    service = get_history_keeper_service()
    
    # Test dopamine_menu classification
    transcript = "I love listening to jazz while I work"
    memory_type = await service._classify_memory(transcript)
    assert memory_type == "dopamine_menu"
    
    # Test task_stats classification
    transcript = "The report took 3 hours instead of the 2 hours I planned"
    memory_type = await service._classify_memory(transcript)
    assert memory_type == "task_stats"


@pytest.mark.asyncio
async def test_entity_extraction():
    """Test entity extraction from conversations."""
    service = get_history_keeper_service()
    
    transcript = "I went to the coffee shop this morning to plan my week"
    entities = await service._extract_entities(transcript)
    
    assert len(entities) >= 2
    assert any('coffee' in e.lower() for e in entities)
    assert any('plan' in e.lower() for e in entities)


@pytest.mark.asyncio
async def test_save_and_recall():
    """Integration test: save memory and recall it."""
    service = get_history_keeper_service()
    
    # Save a memory
    success = await service.save_memories(
        transcript="I prefer visual timers over audio alarms",
        metadata={
            "user_id": "test_user",
            "source_agent": "Therapist",
            "timestamp": 1732098200
        }
    )
    assert success
    
    # Recall the memory
    memories = await service.recall_memories(
        query="What are the user's timer preferences?",
        retrieval_scope="REGULATION",
        user_id="test_user"
    )
    
    assert len(memories) > 0
    assert any('timer' in m['content'].lower() for m in memories)
```

### **8.2 End-to-End Test**

```python
async def test_complete_workflow():
    """Test complete workflow: save → recall → use in conversation."""
    
    # Initialize services
    memory_service = VertexAiMemoryBankService(...)
    model = Gemini(...)
    initialize_history_keeper(memory_service, model, "DrMamu")
    
    # Create agent with tools
    agent = LlmAgent(
        model=model,
        name="TestAgent",
        instruction="Use memory to personalize responses",
        tools=[recall_memories_tool],
        after_agent_callback=auto_save_memory_callback
    )
    
    runner = Runner(
        agent=agent,
        app_name="DrMamu",
        session_service=InMemorySessionService(),
        memory_service=memory_service
    )
    
    # Conversation 1: Share preference
    result = await runner.send_message(
        session_id="test_1",
        user_id="test_user",
        message="I love morning walks"
    )
    
    # Wait for memory to be saved
    await asyncio.sleep(2)
    
    # Conversation 2: Agent should recall preference
    result = await runner.send_message(
        session_id="test_2",  # New session
        user_id="test_user",
        message="I'm feeling stressed, what should I do?"
    )
    
    # Check if response mentions walks (from memory)
    assert 'walk' in result.message.lower()
```

---

## **8.2 Data Isolation & Security (MVP)**

### **Automatic Data Isolation**

Vertex AI Memory Bank provides **automatic scope-based isolation**. Each user's memories are completely separate:

```
Vertex AI Memory Bank (DrMamu app)
├── user_123 → Only their memories
├── user_456 → Only their memories
├── user_789 → Only their memories
└── static_knowledge → Shared RAG documents
```

### **Security Guarantees**

✅ Each user's memories are **strictly isolated** by `user_id`
✅ **No cross-user data leakage** - User A cannot access User B's memories
✅ **Encrypted storage** - Data encrypted at rest in GCP
✅ **Encrypted transit** - All communication encrypted

### **Key Developer Responsibility**

⚠️ **Always get user_id from authentication**, not from user input:

```python
# ✅ CORRECT: user_id from authenticated session
async def recall_memories(
    authenticated_user_id: str,  # From auth system
    query: str,
    memory_service,
    app_name: str
):
    # Memory Bank automatically filters by user_id
    results = await memory_service.search_memory(
        app_name=app_name,
        user_id=authenticated_user_id,  # ← Safe
        query=query
    )
    return results


# ❌ WRONG: Don't use user input directly
def unsafe_recall(requested_user_id):  # ← Could be forged!
    # An attacker could request ?user_id=admin
    return search(user_id=requested_user_id)
```

**For advanced security auditing and compliance logging, see Appendix B.**

---

## **9. Migration from v1 to v2**

### **9.1 Code Changes**

**v1 (InMemoryMemoryService):**
```python
# Not persistent, keyword-only search
memory_service = InMemoryMemoryService()
```

**v2 (VertexAiMemoryBankService):**
```python
# Persistent, semantic search, LLM consolidation
memory_service = VertexAiMemoryBankService(
    project_id="your-project",
    location="us-central1"
)
```

**No other code changes needed!** Same interface, better backend.

### **9.2 Data Migration**

If you have existing user memories in v1 (InMemory), they can't be migrated because InMemory doesn't persist. Users will need to rebuild their memory naturally through conversations.

**Mitigation Strategy:**
- Explain to users that memory will rebuild as they interact
- Consider offering a "tell me about yourself" onboarding flow
- Prioritize high-value memories (dopamine menu, key preferences)

---

## **10. Best Practices (MVP)**

### **Query Optimization**

Write specific, targeted queries for better results:

```python
# ✅ GOOD: Specific queries
query = "What coping strategies help with stress?"
scope = "REGULATION"
memories = await service.recall_memories(query, scope, user_id)

# ❌ AVOID: Vague, broad queries
query = "Tell me everything about the user"
scope = "GENERAL"
```

**Why it matters:**
- Specific queries produce more relevant results
- Narrower scope filters improve quality
- Semantic search works better with context

### **Advanced Topics**

For advanced performance optimization and rate limiting strategies, see **Appendix C: Advanced Performance Optimization**.

---

## **11. Summary**

### **MVP Recap**

This LLD provides everything needed to build a working History Keeper agent:

✅ **Core Service** - `HistoryKeeperService` class with save/recall functionality
✅ **ADK Tools** - `recall_memories_tool` for agent integration
✅ **Auto-Save** - `auto_save_memory_callback` for automatic memory storage
✅ **6 Memory Types** - Flexible classification system
✅ **3 Retrieval Scopes** - Efficient targeted search
✅ **Unit & Integration Tests** - Complete test patterns
✅ **Security** - Data isolation and safe retrieval patterns

### **Next Steps After MVP**

1. Implement the core `HistoryKeeperService` class
2. Write unit tests for memory classification and retrieval
3. Integrate with Orchestrator agent
4. Deploy to GCP and test persistence
5. Monitor and optimize query performance

### **Timeline**

- **Days 1-2:** Core service implementation and testing
- **Days 3-4:** ADK tool integration and agent configuration
- **Day 5:** End-to-end testing and deployment

---

## **APPENDIX A: Advanced Development Setup**

### **Multi-Environment Configuration**

For more complex development scenarios, use environment-based switching:

```python
import os

def initialize_history_keeper(environment: str = None):
    """
    Initialize History Keeper based on environment.

    Args:
        environment: "dev" or "prod" (defaults to GCP_ENV variable)

    Returns:
        HistoryKeeperService instance with appropriate backend
    """
    env = environment or os.getenv("GCP_ENV", "dev")

    if env == "dev":
        return initialize_history_keeper_dev()
    elif env == "prod":
        return initialize_history_keeper_prod()
    else:
        raise ValueError(f"Unknown environment: {env}")


# Usage:
history_keeper, memory_service = initialize_history_keeper()
```

### **Configuration Class Pattern**

For advanced setup with many configuration options:

```python
from dataclasses import dataclass

@dataclass
class HistoryKeeperConfig:
    environment: str  # "dev" or "prod"
    app_name: str
    gcp_project_id: str = None
    gcp_location: str = "us-central1"

def initialize_from_config(config: HistoryKeeperConfig):
    """Initialize History Keeper from configuration object."""

    if config.environment == "dev":
        memory_service = InMemoryMemoryService()
    else:
        memory_service = VertexAiMemoryBankService(
            project_id=config.gcp_project_id,
            location=config.gcp_location
        )

    model = Gemini(model="gemini-2.0-flash-exp")

    service = HistoryKeeperService(
        memory_service=memory_service,
        model=model,
        app_name=config.app_name
    )

    return service


# Usage:
config = HistoryKeeperConfig(
    environment="dev",  # Change to "prod" for production
    app_name="DrMamu"
)
history_keeper = initialize_from_config(config)
```

---

## **APPENDIX B: Security & Auditing (Advanced)**

### **Permission Model**

Vertex AI Memory Bank follows GCP's Identity and Access Management (IAM):

**GCP Roles for Memory Bank Access:**

```
For Development (Local):
├── roles/editor - Full access (dev only!)

For Production:
├── roles/aiplatform.user - Use Memory Bank services
├── roles/aiplatform.admin - Manage Memory Bank resources (rare)
└── roles/viewer - Read-only access (monitoring only)

Service Account Requirements:
├── roles/aiplatform.user - Minimum for reading/writing memories
├── roles/logging.logWriter - For operation logging (recommended)
└── roles/monitoring.metricWriter - For metrics (recommended)
```

**Principle of Least Privilege:**

```python
# ✅ GOOD: Service account with minimal permissions
service_account_permissions = [
    "aiplatform.user",  # Only what's needed
]

# ❌ BAD: Excessive permissions
service_account_permissions = [
    "aiplatform.admin",  # Too much access
    "compute.admin",     # Not needed
    "storage.admin"      # Not needed
]
```

### **Auditing & Monitoring**

```python
class MemorySecurityAuditor:
    """Audit memory access for security compliance."""

    def __init__(self, memory_service, app_name: str):
        self.memory_service = memory_service
        self.app_name = app_name
        self.access_log = []

    def log_memory_access(
        self,
        user_id: str,
        operation: str,  # "search", "save", "delete"
        query_or_data: str,
        success: bool,
        timestamp: float = None
    ):
        """Log memory access for audit trail."""
        entry = {
            "user_id": user_id,
            "operation": operation,
            "query_or_data": query_or_data,
            "success": success,
            "timestamp": timestamp or time.time()
        }
        self.access_log.append(entry)

    def check_for_anomalies(self) -> List[dict]:
        """Check for suspicious access patterns."""
        anomalies = []

        # Flag: Multiple failed access attempts
        failed_accesses = [e for e in self.access_log if not e["success"]]
        if len(failed_accesses) > 10:  # Threshold
            anomalies.append({
                "type": "high_failure_rate",
                "count": len(failed_accesses),
                "severity": "warning"
            })

        return anomalies

    def generate_audit_report(self) -> dict:
        """Generate security audit report."""
        return {
            "total_accesses": len(self.access_log),
            "successful": len([e for e in self.access_log if e["success"]]),
            "failed": len([e for e in self.access_log if not e["success"]]),
            "anomalies": self.check_for_anomalies()
        }
```

---

## **APPENDIX C: Advanced Performance Optimization**

### **Memory Consolidation Control**

The `GenerateMemories` API allows manual consolidation triggers:

```python
async def trigger_memory_consolidation(
    memory_service: VertexAiMemoryBankService,
    app_name: str,
    user_id: str,
    context_topics: List[str] = None
):
    """
    Trigger LLM-powered memory consolidation for a user.
    """
    consolidation_request = {
        "app_name": app_name,
        "user_id": user_id,
        "instructions": """
        Extract and consolidate memories for this user. Focus on:
        1. Task execution statistics and patterns
        2. Coping strategies that work for this user
        3. Dopamine-boosting activities
        4. Triggers and stressors
        5. User preferences and routines
        """
    }

    try:
        consolidated = await memory_service.generate_memories(
            app_name=app_name,
            user_id=user_id,
            extraction_instructions=consolidation_request["instructions"]
        )
        print(f"✅ Memory consolidation complete for {user_id}")
        return consolidated

    except Exception as e:
        print(f"Error: Memory consolidation failed: {e}")
        return None
```

### **Query Caching**

For high-traffic scenarios, implement caching:

```python
from datetime import datetime, timedelta

class CachedMemoryRetrieval:
    def __init__(self, ttl_seconds=300):  # 5 min cache
        self.cache = {}
        self.ttl = ttl_seconds

    async def get_or_fetch(self, query, scope, user_id):
        cache_key = f"{user_id}:{scope}:{query}"

        if cache_key in self.cache:
            timestamp, result = self.cache[cache_key]
            if datetime.now() - timestamp < timedelta(seconds=self.ttl):
                return result

        # Cache miss - fetch from memory
        result = await recall_memories(query, scope, user_id)
        self.cache[cache_key] = (datetime.now(), result)
        return result
```

### **Consolidation Monitoring**

```python
class ConsolidationMonitor:
    """Monitor consolidation quality and effectiveness."""

    async def check_consolidation_health(
        self,
        memory_service,
        app_name: str,
        user_id: str
    ) -> dict:
        """Check if consolidation is extracting meaningful memories."""
        # Get memories before/after and measure effectiveness
        return {
            "memories_before": 50,
            "memories_after": 15,
            "consolidation_ratio": 0.3,
            "effective": True
        }
```

---

## **APPENDIX D: Advanced Configuration & Multi-Agent Integration**

### **Complete Configuration Class**

```python
from dataclasses import dataclass
from typing import Literal
import os

@dataclass
class HistoryKeeperConfig:
    """Complete configuration for History Keeper setup."""

    # Environment
    environment: Literal["dev", "prod"] = "dev"

    # App identification
    app_name: str = "DrMamu"

    # GCP Configuration (for production)
    gcp_project_id: str = os.getenv("GCP_PROJECT_ID")
    gcp_location: str = os.getenv("GCP_LOCATION", "us-central1")

    # LLM Configuration
    llm_model: str = "gemini-2.0-flash-exp"
    llm_temperature: float = 0.7
    llm_max_output_tokens: int = 256

    # Memory Configuration
    memory_type: Literal["inmemory", "vertex_ai"] = "vertex_ai"

    # Retrieval Configuration
    default_top_k: int = 5
    retrieval_scope_default: str = "GENERAL"

    # Classification Configuration
    default_memory_type_fallback: str = "user_preference"

    # Retry Configuration
    max_retries: int = 3
    retry_backoff_base: float = 2.0

    # Consolidation Configuration
    consolidation_batch_size: int = 50
    consolidation_schedule: str = "daily"

    # Logging Configuration
    log_level: str = "INFO"
    log_memory_access: bool = True

    # Caching Configuration
    enable_caching: bool = True
    cache_ttl_seconds: int = 300

    def validate(self):
        """Validate configuration."""
        if self.environment not in ["dev", "prod"]:
            raise ValueError("environment must be 'dev' or 'prod'")

        if self.environment == "prod" and not self.gcp_project_id:
            raise ValueError("gcp_project_id required for production")

        if self.llm_temperature < 0 or self.llm_temperature > 1:
            raise ValueError("llm_temperature must be 0-1")

        return True
```

### **Multi-Agent Integration Examples**

**Example 1: Orchestrator Agent**

```python
orchestrator = LlmAgent(
    model=model,
    name="DrMamuOrchestrator",
    instruction="""You are Dr. Mamu, an ADHD support assistant.

Your capabilities:
1. Use recall_memories_tool to access past conversations
2. Coordinate with Therapist and Task agents
3. Make decisions based on user's history

Always check memory first when users mention past interactions.
""",
    tools=[recall_memories_tool],
    after_agent_callback=auto_save_memory_callback
)
```

**Example 2: Therapist Agent**

```python
therapist = LlmAgent(
    model=model,
    name="DrMamuTherapist",
    instruction="""You are a therapeutic support agent for ADHD management.

Your capabilities:
1. Use recall_memories_tool with retrieval_scope="REGULATION"
2. Focus on emotional regulation and coping strategies
3. Remember dopamine menus and triggers

Help users develop better coping strategies.
""",
    tools=[recall_memories_tool],
    after_agent_callback=auto_save_memory_callback
)
```

**Example 3: Task Agent**

```python
task_agent = LlmAgent(
    model=model,
    name="DrMamuTaskAgent",
    instruction="""You are a task management and planning assistant.

Your capabilities:
1. Use recall_memories_tool with retrieval_scope="PLANNING"
2. Reference past task statistics and patterns
3. Provide task breakdown guidance

Help users plan and execute tasks effectively.
""",
    tools=[recall_memories_tool],
    after_agent_callback=auto_save_memory_callback
)
```

### **Environment-Specific Configurations**

**Development Configuration:**

```python
DEV_CONFIG = HistoryKeeperConfig(
    environment="dev",
    app_name="DrMamuDev",
    memory_type="inmemory",
    consolidation_schedule="manual",
    log_level="DEBUG",
    cache_ttl_seconds=60
)
```

**Production Configuration:**

```python
PROD_CONFIG = HistoryKeeperConfig(
    environment="prod",
    app_name="DrMamu",
    memory_type="vertex_ai",
    gcp_project_id="my-gcp-project",
    gcp_location="us-central1",
    consolidation_schedule="daily",
    log_level="INFO",
    cache_ttl_seconds=300,
    log_memory_access=True,
    max_retries=5
)
```

### **Implementation Roadmap**

**Phase 1: Setup (Day 1)**
- Initialize Memory Service
- Initialize LLM
- Test connectivity

**Phase 2: History Keeper Service (Day 1-2)**
- Create HistoryKeeperService Instance
- Test save_memories() Method
- Test recall_memories() Method

**Phase 3: ADK Integration (Day 2-3)**
- Create Recall Memories Tool
- Create Auto-Save Callback
- Register with agents

**Phase 4: Agent Integration (Day 3-4)**
- Integrate with Orchestrator Agent
- Integrate with Therapist Agent
- Integrate with Task Agent

**Phase 5: Testing & Validation (Day 4-5)**
- Run Unit Tests
- Run Integration Tests
- Security Audit

---

## **APPENDIX E: Advantages, Future Work, and Summary**

### **Advantages Over v1 Implementation**

| Feature | v1 (InMemory) | v2 (Vertex AI) |
|---------|---------------|----------------|
| **Persistence** | ❌ Lost on restart | ✅ Cloud storage |
| **Search Quality** | ❌ Keyword only | ✅ Semantic |
| **Consolidation** | ❌ No | ✅ LLM-powered |
| **Scalability** | ❌ RAM-limited | ✅ Cloud-scale |
| **Maintenance** | ✅ Simple | ✅ Simple |
| **Cost** | ✅ Free | 💰 GCP charges |
| **Production-Ready** | ❌ No | ✅ Yes |

### **Planned Features (Phase 2+)**

1. **Memory Pruning:** Automatic cleanup of stale/irrelevant memories
2. **Multi-User Insights:** Aggregate anonymous patterns across users
3. **Export/Import:** Allow users to export their memory data
4. **Advanced Analytics:** Memory usage statistics and insights
5. **Custom Consolidation:** Fine-tune how memories are merged

### **Integration Roadmap**

- **Phase 1:** History Keeper + RAG Ingestion (current)
- **Phase 2:** Therapist Agent integration
- **Phase 3:** Task Agent integration
- **Phase 4:** Multi-agent collaboration with shared memory
- **Phase 5:** Cross-session learning and pattern detection

---

## **Final Notes**

**Document Status:** ✅ Complete with MVP-focused content
**Appendices:** A-E contain advanced features for Phase 2+
**Ready for Implementation:** Yes
**Dependencies:** GCP account, Vertex AI API, Gemini API
**Estimated MVP Implementation Time:** 4-5 days
