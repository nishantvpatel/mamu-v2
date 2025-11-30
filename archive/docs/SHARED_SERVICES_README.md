# Dr. Mamu MVP - Shared Services Architecture

## Overview

The Dr. Mamu MVP now uses a **shared services module** to manage memory, session, and History Keeper services across multiple notebooks. This eliminates the pickling issues with IPython's `%store` magic and follows production-grade design patterns.

## Architecture

```
mamu_v2/modules/
├── shared_services.py              # 🆕 Shared service module (singleton pattern)
├── setup_memory_and_knowledge_mvp.ipynb  # Initialize services & load knowledge
├── therapist_agent_mvp.ipynb       # Main interactive agent
├── tests_mvp.ipynb                 # Test suite
└── test_shared_services.py         # 🆕 Validation script
```

## Key Components

### 1. `shared_services.py` - Core Module

**Purpose:** Centralized service management using singleton pattern

**Exports:**
- `initialize_services()` - Initialize all services (call once in setup notebook)
- `get_services()` - Get initialized services (call in other notebooks)
- `reset_services()` - Reset services (useful for testing)
- `search_static_knowledge()` - Search RAG knowledge base
- `HistoryKeeperService` - Memory classification and storage
- `SimpleEvent` - Event dataclass for ADK sessions
- Configuration constants: `APP_NAME`, `DEFAULT_USER_ID`, etc.

**Benefits:**
- ✅ **No pickling issues** - Services are module-level singletons
- ✅ **Type safety** - Full type hints throughout
- ✅ **Testable** - Can be imported and tested independently
- ✅ **Production-ready** - Follows PEP 8 and coding standards
- ✅ **DRY principle** - No code duplication across notebooks

### 2. Notebook Updates

#### `setup_memory_and_knowledge_mvp.ipynb`
**Changes:**
- Imports from `shared_services` instead of defining classes inline
- Calls `initialize_services()` to create singleton instances
- Removed `%store` magic commands
- Cleaner, more maintainable code

#### `therapist_agent_mvp.ipynb`
**Changes:**
- Imports from `shared_services`
- Calls `get_services()` to retrieve initialized services
- No longer relies on `%store -r` commands
- Better error handling if setup not run

#### `tests_mvp.ipynb`
**Changes:**
- Imports from `shared_services`
- Uses same service instances as other notebooks
- More reliable test execution

## Usage

### Step 1: Verify Imports (Optional)

The `test_shared_services.py` script is provided for validation, but it requires the `google-adk` package which is typically only available in Jupyter notebook environments.

**To test in notebooks:** Create a test cell in any notebook:
```python
from shared_services import (
    initialize_services,
    get_services,
    APP_NAME,
    DEFAULT_USER_ID
)
print("✓ All imports successful")
```

### Step 2: Run Notebooks in Order

**Important:** All notebooks must use the **same kernel session**!

1. **`setup_memory_and_knowledge_mvp.ipynb`**
   - Initializes services via `initialize_services()`
   - Loads knowledge documents into memory
   - Sets up History Keeper

2. **`therapist_agent_mvp.ipynb`**
   - Retrieves services via `get_services()`
   - Creates interactive therapist agent
   - Demonstrates conversation with memory

3. **`tests_mvp.ipynb`**
   - Retrieves services via `get_services()`
   - Runs comprehensive test suite
   - Validates memory, retrieval, and agent functionality

## How It Works

### Singleton Pattern

```python
# In shared_services.py
_memory_service = None  # Module-level variable
_services_initialized = False

def initialize_services():
    global _memory_service, _services_initialized
    
    if _services_initialized:
        print("Services already initialized")
        return _memory_service, ...
    
    _memory_service = InMemoryMemoryService()
    _services_initialized = True
    return _memory_service, ...

def get_services():
    if not _services_initialized:
        raise RuntimeError("Call initialize_services() first")
    return _memory_service, ...
```

### Workflow

```
Kernel Session Start
       ↓
[setup_memory_and_knowledge_mvp.ipynb]
  • import shared_services
  • initialize_services() → Creates singleton instances
  • Load knowledge documents
       ↓
[therapist_agent_mvp.ipynb]
  • import shared_services
  • get_services() → Returns same singleton instances ✓
  • Create agent using shared services
       ↓
[tests_mvp.ipynb]
  • import shared_services
  • get_services() → Returns same singleton instances ✓
  • Run tests
```

## Troubleshooting

### Error: "Services not initialized"

**Cause:** `get_services()` called before `initialize_services()`

**Solution:** Run `setup_memory_and_knowledge_mvp.ipynb` first

### Error: "Module 'shared_services' not found"

**Cause:** Python can't find the module

**Solution:**
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
```

### Notebooks Don't Share Services

**Cause:** Using different kernel sessions

**Solution:** Ensure all notebooks use the **same kernel**
- In VS Code: Select the same kernel for all notebooks
- Look for "Python 3.x.x" indicator in top-right of notebook

### Want to Reset Everything

**Solution:** Restart kernel and re-run setup notebook, or:
```python
from shared_services import reset_services
reset_services()
# Then call initialize_services() again
```

## Migration from %store Magic

### Old Approach (Had Issues)
```python
# setup_notebook.ipynb
memory_service = InMemoryMemoryService()
%store memory_service  # ❌ Pickle error with locks

# therapist_notebook.ipynb
%store -r memory_service  # ❌ Fails
```

### New Approach (Works!)
```python
# shared_services.py
def initialize_services():
    _memory_service = InMemoryMemoryService()
    return _memory_service

# setup_notebook.ipynb
from shared_services import initialize_services
memory_service, ... = initialize_services()

# therapist_notebook.ipynb
from shared_services import get_services
memory_service, ... = get_services()  # ✓ Works!
```

## Testing

### Unit Tests

Run the validation script:
```powershell
python test_shared_services.py
```

### Integration Tests

Run all cells in `tests_mvp.ipynb` after running setup notebook

### Manual Testing

1. Run `setup_memory_and_knowledge_mvp.ipynb`
2. Run `therapist_agent_mvp.ipynb`
3. Chat with the agent
4. Verify memory recall works

## Production Migration Path

This MVP uses `InMemoryMemoryService`. For production:

1. **Replace with Vertex AI Memory Bank**
   ```python
   from google.adk.memory import MemoryService
   
   memory_service = MemoryService(
       project_id=PROJECT_ID,
       location=LOCATION
   )
   ```

2. **Update `shared_services.py`**
   - Add configuration for GCP project
   - Switch to persistent storage
   - Enable semantic search

3. **Deploy as Service**
   - Convert notebooks to Python scripts
   - Use shared_services.py as-is
   - Add API endpoints

## Design Principles Applied

Following your coding standards (`codingStandards.XML.instructions.md`):

- ✅ **PEP 8 Compliance** - All code follows style guide
- ✅ **Type Hints** - Full type annotations throughout
- ✅ **Docstrings** - Google-style docstrings for all functions
- ✅ **DRY Principle** - No code duplication
- ✅ **Singleton Pattern** - Services initialized once
- ✅ **Error Handling** - Specific exceptions with clear messages
- ✅ **Modularity** - Clean separation of concerns
- ✅ **Security** - No hardcoded secrets (uses env vars)

## References

- [ADK Documentation](https://cloud.google.com/vertex-ai/generative-ai/docs/adk/overview)
- [Python Singleton Pattern](https://refactoring.guru/design-patterns/singleton/python/example)
- [PEP 8 Style Guide](https://peps.python.org/pep-0008/)

---

**Last Updated:** December 1, 2025
**Version:** 2.0 (Shared Services Architecture)
