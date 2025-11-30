"""
Shared services for Dr. Mamu notebooks.

This module provides singleton instances of memory and session services
that can be imported across multiple notebooks, avoiding the need for
IPython's %store magic which fails with unpicklable objects.

Architecture:
    - Singleton pattern ensures services are initialized only once
    - Services persist across notebook cells within the same kernel
    - For cross-kernel persistence, use production Vertex AI Memory Bank

Requirements:
    - google-adk>=1.0.0
    - python-dotenv>=1.0.0

Usage:
    # In any notebook
    from shared_services import (
        initialize_services,
        get_services,
        search_static_knowledge,
        HistoryKeeperService,
        APP_NAME,
        DEFAULT_USER_ID,
        USER_ID_STATIC,
        USER_ID_HISTORY
    )
    
    # Initialize once (typically in setup notebook)
    memory_service, session_service, history_keeper = initialize_services()
    
    # Get services in other notebooks
    memory_service, session_service, history_keeper = get_services()
"""

import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from dotenv import load_dotenv
from google.adk.memory import InMemoryMemoryService
from google.adk.models.google_llm import Gemini
from google.adk.sessions import InMemorySessionService

# Load environment variables
load_dotenv()

# Import types from appropriate module
try:
    from google.genai import types
except ImportError:  # pragma: no cover
    try:
        from google.generativeai import types  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise ImportError(
            "The google.generativeai package is required for Content primitives."
        ) from exc


# =============================================================================
# CONFIGURATION CONSTANTS
# =============================================================================

APP_NAME: str = os.getenv("APP_NAME", "DrMamu")
DEFAULT_USER_ID: str = "user_01"
USER_ID_STATIC: str = "static_knowledge"
USER_ID_HISTORY: str = DEFAULT_USER_ID

KNOWLEDGE_DIR: Path = Path(__file__).parent.parent / "knowledge"

# =============================================================================
# SINGLETON SERVICE INSTANCES
# =============================================================================

_memory_service: Optional[InMemoryMemoryService] = None
_session_service: Optional[InMemorySessionService] = None
_history_keeper: Optional['HistoryKeeperService'] = None
_services_initialized: bool = False


def initialize_services() -> Tuple[
    InMemoryMemoryService,
    InMemorySessionService,
    'HistoryKeeperService'
]:
    """
    Initialize all shared services (singleton pattern).
    
    This function ensures services are created only once per kernel session.
    Subsequent calls return the existing instances.
    
    Returns:
        Tuple of (memory_service, session_service, history_keeper)
    
    Raises:
        ImportError: If required packages are not installed
    """
    global _memory_service, _session_service, _history_keeper, _services_initialized
    
    if _services_initialized:
        print("[INFO] Services already initialized, returning existing instances")
        return _memory_service, _session_service, _history_keeper
    
    # Initialize memory and session services
    _memory_service = InMemoryMemoryService()
    print("[INFO] ✓ Memory Service initialized (InMemoryMemoryService)")
    
    _session_service = InMemorySessionService()
    print("[INFO] ✓ Session Service initialized")
    
    # Initialize History Keeper
    model = Gemini(model="gemini-2.5-pro")
    
    _history_keeper = HistoryKeeperService(
        memory_service=_memory_service,
        session_service=_session_service,
        model=model,
        app_name=APP_NAME
    )
    print(f"[INFO] ✓ History Keeper initialized for app: {APP_NAME}")
    
    _services_initialized = True
    
    print("\n" + "="*60)
    print("✅ All services initialized successfully")
    print("="*60)
    print(f"Configuration:")
    print(f"  • App Name: {APP_NAME}")
    print(f"  • Default User ID: {DEFAULT_USER_ID}")
    print(f"  • Static Knowledge User: {USER_ID_STATIC}")
    print(f"  • History User: {USER_ID_HISTORY}")
    print("="*60 + "\n")
    
    return _memory_service, _session_service, _history_keeper


def get_services() -> Tuple[
    InMemoryMemoryService,
    InMemorySessionService,
    'HistoryKeeperService'
]:
    """
    Get initialized services.
    
    Returns:
        Tuple of (memory_service, session_service, history_keeper)
    
    Raises:
        RuntimeError: If services haven't been initialized yet
    """
    if not _services_initialized:
        raise RuntimeError(
            "Services not initialized. Call initialize_services() first."
        )
    
    return _memory_service, _session_service, _history_keeper


def reset_services() -> None:
    """
    Reset all services (useful for testing).
    
    Warning:
        This will destroy all in-memory data. Use with caution.
    """
    global _memory_service, _session_service, _history_keeper, _services_initialized
    
    _memory_service = None
    _session_service = None
    _history_keeper = None
    _services_initialized = False
    
    print("[INFO] All services reset")


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

async def search_static_knowledge(
    query: str,
    memory_service: InMemoryMemoryService,
    app_name: str,
    user_id: str = USER_ID_STATIC,
    top_k: int = 5
) -> List[Dict[str, Any]]:
    """
    Search static knowledge base using keyword matching.
    
    Args:
        query: Natural language search query
        memory_service: Memory service instance
        app_name: Application name
        user_id: User ID for filtering (default: static_knowledge)
        top_k: Maximum results to return (default: 5)
    
    Returns:
        List of relevant knowledge chunks with text and author
    """
    search_response = await memory_service.search_memory(
        app_name=app_name,
        user_id=user_id,
        query=query
    )
    
    results = []
    for memory in search_response.memories[:top_k]:
        if memory.content and memory.content.parts:
            results.append({
                "text": memory.content.parts[0].text,
                "author": getattr(memory, 'author', 'system')
            })
    
    return results


# =============================================================================
# SIMPLE EVENT DATACLASS
# =============================================================================

@dataclass
class SimpleEvent:
    """
    Simple event structure for ADK sessions.
    
    Attributes:
        content: Content object with role and parts
        author: Event author (default: "user")
        timestamp: Unix timestamp as float
        actions: Optional actions associated with event
    """
    content: types.Content
    author: str = "user"
    timestamp: float = field(default_factory=time.time)
    actions: Optional[Any] = None


# =============================================================================
# HISTORY KEEPER SERVICE
# =============================================================================

class HistoryKeeperService:
    """
    Simplified History Keeper Service for MVP using InMemoryMemoryService.
    
    Manages conversational memory with classification and entity extraction.
    This is a stateless service that uses shared memory and session services.
    
    Attributes:
        memory_service: Shared memory service instance
        session_service: Shared session service instance
        llm: Gemini model for classification (future use)
        app_name: Application identifier
        memory_types: List of supported memory classifications
    """
    
    def __init__(
        self,
        memory_service: InMemoryMemoryService,
        session_service: InMemorySessionService,
        model: Gemini,
        app_name: str
    ):
        """
        Initialize History Keeper Service.
        
        Args:
            memory_service: Memory service instance (shared with RAG)
            session_service: Session service instance
            model: Gemini LLM for memory classification
            app_name: Application name
        """
        self.memory_service = memory_service
        self.session_service = session_service
        self.llm = model
        self.app_name = app_name
        
        self.memory_types = [
            "dopamine_menu",      # Preferred activities/rewards
            "dopamine_trigger",   # What motivates the user
            "user_preference",    # General preferences
            "task_stats",         # Task completion patterns
            "saved_sequence",     # Workflows and routines
            "task_subtasks"       # Task breakdowns
        ]
    
    async def save_conversation(
        self,
        transcript: str,
        user_id: str,
        source_agent: str = "HistoryKeeper"
    ) -> bool:
        """
        Save conversation to memory with automatic classification.
        
        Args:
            transcript: Conversation text to save
            user_id: User identifier
            source_agent: Name of the agent that generated this
        
        Returns:
            True if successful, False otherwise
        
        Raises:
            Exception: Re-raises exceptions after logging
        """
        try:
            # Classify memory type (simplified - no LLM for MVP)
            memory_type = self._simple_classify(transcript)
            
            # Extract simple entities (keywords)
            entities = self._extract_keywords(transcript)
            
            # Create session with metadata-rich content
            session_id = f"history_{user_id}_{hash(transcript) % 10000:04d}"
            
            metadata_header = f"""[Memory Metadata]
Type: {memory_type}
Entities: {', '.join(entities[:5])}
Source: {source_agent}
User: {user_id}

"""
            
            full_content = metadata_header + transcript
            
            # Create or get session
            try:
                session = await self.session_service.create_session(
                    app_name=self.app_name,
                    user_id=user_id,
                    session_id=session_id
                )
            except Exception:
                session = await self.session_service.get_session(
                    app_name=self.app_name,
                    user_id=user_id,
                    session_id=session_id
                )
            
            # Create event
            event = SimpleEvent(
                content=types.Content(
                    role="user",
                    parts=[types.Part(text=full_content)]
                )
            )
            
            session.events.append(event)
            await self.memory_service.add_session_to_memory(session)
            
            print(f"[INFO] Conversation saved: type={memory_type}, "
                  f"entities={entities[:3]}")
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to save conversation: {str(e)}")
            return False
    
    def _simple_classify(self, text: str) -> str:
        """
        Simple keyword-based classification for MVP.
        
        Args:
            text: Text to classify
        
        Returns:
            Memory type string
        """
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['dopamine', 'reward', 'enjoy',
                                                 'fun', 'love doing']):
            return 'dopamine_menu'
        elif any(word in text_lower for word in ['motivate', 'excited',
                                                   'energize']):
            return 'dopamine_trigger'
        elif any(word in text_lower for word in ['task', 'completed',
                                                   'finished', 'done']):
            return 'task_stats'
        elif any(word in text_lower for word in ['routine', 'workflow',
                                                   'sequence', 'process']):
            return 'saved_sequence'
        elif any(word in text_lower for word in ['subtask', 'steps',
                                                   'breakdown']):
            return 'task_subtasks'
        else:
            return 'user_preference'
    
    def _extract_keywords(self, text: str) -> List[str]:
        """
        Simple keyword extraction for MVP.
        
        Args:
            text: Text to extract keywords from
        
        Returns:
            List of extracted keywords (max 10)
        """
        words = text.split()
        keywords = []
        
        adhd_terms = [
            'task', 'dopamine', 'focus', 'reward', 'break', 'routine',
            'workflow', 'timer', 'motivation', 'energy', 'distraction',
            'procrastination', 'executive', 'function', 'hyperfocus'
        ]
        
        for word in words:
            clean_word = word.strip('.,!?:;"()').lower()
            if clean_word in adhd_terms and clean_word not in keywords:
                keywords.append(clean_word)
        
        return keywords[:10]


# =============================================================================
# MODULE INITIALIZATION MESSAGE
# =============================================================================

if __name__ != "__main__":
    print("[INFO] shared_services module loaded")
    print(f"[INFO] Default configuration: APP_NAME={APP_NAME}, "
          f"USER_ID={DEFAULT_USER_ID}")
