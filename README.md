# Dr. Mamu MVP - AI Therapist Agent

**Version:** 2.0 MVP  
**Last Updated:** December 2025  
**Status:** ✅ Fully Functional

---

## 🎯 Overview

Dr. Mamu is an AI therapist agent built with Google's Agent Development Kit (ADK), designed to help users manage challenges related to executive function, emotional regulation, and task management. This MVP demonstrates a fully functional conversational agent with memory and knowledge capabilities.

### **What This MVP Includes**

✅ **Interactive Therapist Agent** - Empathetic, non-judgmental conversational AI  
✅ **Conversation Memory** - Remembers context across chat sessions  
✅ **Static Knowledge Base** - Pre-loaded ADHD/executive dysfunction resources  
✅ **Auto-Save Conversations** - Automatically stores conversation history  
✅ **Two Specialized Tools**:
- `search_knowledge_tool` - Searches static knowledge documents
- `recall_memories_tool` - Retrieves relevant conversation history

### **MVP Limitations**

⚠️ **In-Memory Storage**: Memories do not persist across Python kernel restarts  
⚠️ **Keyword Search**: Uses simple text matching (not semantic/vector search)  
⚠️ **Local Only**: No cloud storage or deployment infrastructure  

> 💡 **For Production**: See `archive/` folder and `docs/migration_guide.md` for Vertex AI Memory Bank integration with persistent, semantic search capabilities.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    DR. MAMU MVP ARCHITECTURE                │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Therapist Agent (LlmAgent)                                 │
│  ├─ Gemini 2.0 Flash Model                                  │
│  ├─ System Instructions (empathetic, non-diagnostic)        │
│  ├─ Tools: search_knowledge_tool, recall_memories_tool      │
│  └─ Callback: auto_save_conversation                        │
│           ↓                                                 │
│  Service Layer                                              │
│  ├─ HistoryKeeperService                                    │
│  │   ├─ Memory classification (LLM-powered)                 │
│  │   ├─ Entity extraction                                   │
│  │   └─ Structured storage                                  │
│  └─ Static Knowledge Loader                                 │
│      ├─ Markdown/PDF document parsing                       │
│      └─ Keyword-based search                                │
│           ↓                                                 │
│  Memory Management (MVP)                                    │
│  ├─ InMemoryMemoryService (ADK built-in)                    │
│  │   ├─ Session-based memory                                │
│  │   ├─ Keyword search                                      │
│  │   └─ No persistence across restarts                      │
│  └─ Static Knowledge Store (Python dict)                    │
│      └─ Pre-loaded documents from knowledge/ folder         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
mamu_v2/
├── README.md                               # This file
├── requirements.txt                         # Python dependencies
├── .env                                    # Environment config
│
├── docs/                                   # Documentation
│   ├── mamu_lld-02_history_keeper_agent.md    # History Keeper design
│   ├── mamu_lld-03_therapist-agent.md         # Therapist agent design
│   └── migration_guide.md                     # MVP → Production guide
│
├── knowledge/                              # Static knowledge documents
│   └── knowledge_base_exec_disfunction.md     # ADHD/executive dysfunction resource
│
├── modules/                                # Implementation notebooks
│   ├── setup_memory_and_knowledge_mvp.ipynb   # Step 1: Setup (run first)
│   ├── therapist_agent_mvp.ipynb              # Step 2: Main agent (interactive)
│   └── tests_mvp.ipynb                        # Comprehensive test suite
│
└── archive/                                # Production-ready files (future)
    ├── QUICKSTART.md                           # Archived quick start (redundant)
    ├── rag_ingestion.ipynb                     # Vertex AI Memory Bank ingestion
    └── docs/
        └── mamu_lld-01_rag_ingestion.md        # Production RAG design
```

---

## 🚀 Quick Start

### **Prerequisites**

- Python 3.10+ (tested with Python 3.13)
- Jupyter Notebook (VS Code or JupyterLab)
- Google API Key for Gemini (free tier available)

### **Setup Instructions**

#### **1. Clone and Navigate**
```bash
cd mamu_v2
```

#### **2. Create Virtual Environment**
```bash
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# macOS/Linux
python -m venv .venv
source .venv/bin/activate
```

#### **3. Install Dependencies**
```bash
pip install -r requirements.txt
```

#### **4. Configure Environment**
Create a `.env` file in the `mamu_v2/` directory:
```bash
# Required for Gemini API
GOOGLE_API_KEY=your_google_api_key_here

# Optional: App identification
APP_NAME=DrMamu
```

> 💡 Get your free Google API key at: https://aistudio.google.com/apikey

#### **5. Register Jupyter Kernel (VS Code)**
If using VS Code with Jupyter notebooks:
```bash
python -m ipykernel install --user --name=mamu_v2 --display-name="Python (mamu_v2)"
```

#### **6. Run the MVP**

**Step 1: Setup Memory and Knowledge**
- Open `modules/setup_memory_and_knowledge_mvp.ipynb`
- Select kernel: **Python (mamu_v2)**
- Run all cells to initialize memory service and load knowledge documents

**Step 2: Chat with Dr. Mamu**
- Open `modules/therapist_agent_mvp.ipynb`
- Select kernel: **Python (mamu_v2)**
- Run all cells to initialize the agent
- Use the interactive cell at the bottom to chat

**Optional: Run Tests**
- **Memory Tests:** `modules/test_therapist_memory.ipynb` - Validates memory recall across conversations
- **Full Test Suite:** `modules/tests_mvp.ipynb` - Comprehensive test examples and scenarios

---

## � Using the Agent

### **Interactive Chat Pattern**

The MVP uses an **edit-and-rerun** pattern for interactive chat:

```python
# In the last cell of therapist_agent_mvp.ipynb
user_input = "I'm struggling to start my work today"  # ← Edit this line
chat_with_therapist(user_input)                       # ← Rerun cell
```

**How to Use:**
1. Edit the `user_input` string with your message
2. Press `Shift+Enter` to run the cell
3. Read Dr. Mamu's response
4. Edit `user_input` again with your next message
5. Repeat

### **Default User Configuration**

Both notebooks use a configurable `DEFAULT_USER_ID` (set to `"user_01"` by default):

```python
# In both setup and therapist notebooks, first configuration cell
DEFAULT_USER_ID = "user_01"  # Change this for different users
```

This allows the agent to maintain separate memory spaces for different users.

### **Testing and Examples**

For testing and validation, see:

**`test_therapist_memory.ipynb`** - Memory system validation:
- Tests conversation storage and retrieval
- Validates cross-session memory recall
- Demonstrates Progressive Hypnosis preference scenario
- Uses isolated `test_user` profile

**`tests_mvp.ipynb`** - Full test suite:
- Memory classification tests
- Cross-corpus search examples  
- Multi-turn conversation demonstrations
- Tool functionality verification
- Memory inspection utilities

---

## 🧠 Memory System

### **Memory Types (6 Categories)**

Dr. Mamu automatically classifies and stores memories in 6 categories:

| Type | Description | Example |
|------|-------------|---------|
| `dopamine_menu` | Mood-boosting activities | "User enjoys painting when stressed" |
| `task_stats` | Task completion patterns | "User completes tasks better in morning" |
| `user_preference` | Likes/dislikes | "User dislikes video calls" |
| `saved_sequence` | Step-by-step routines | "User's morning routine: shower, coffee, walk" |
| `task_subtasks` | Task breakdowns | "Laundry = sort, wash, dry, fold" |
| `dopamine_trigger` | Executive dysfunction triggers | "Overwhelm triggers when >5 tasks listed" |

### **Retrieval Scopes**

Memories are tagged for retrieval context:

- **PLANNING** - Task-related memories (task_stats, task_subtasks)
- **REGULATION** - Emotional coping (dopamine_menu, dopamine_trigger)
- **GENERAL** - All other memories (preferences, sequences)

### **Memory Inspection**

The notebook includes helper functions to inspect stored memories:
```python
# View all memories by type
display_memories_by_type(memory_service, session.id)

# View memories by retrieval scope
display_memories_by_scope(memory_service, session.id)
```

---

## 🔧 Configuration

### **Environment Variables**

```bash
# .env file (required)
GOOGLE_API_KEY=your_google_api_key_here
APP_NAME=DrMamu
```

### **Customization**

**Change the AI Model:**
```python
# In therapist_agent_mvp.ipynb, Cell 7
model = Gemini(model="gemini-2.0-flash-exp")  # or "gemini-1.5-pro"
```

**Modify Agent Instructions:**
```python
# In therapist_agent_mvp.ipynb, Cell 7
THERAPIST_INSTRUCTIONS = """
Your custom instructions here...
"""
```

**Add More Knowledge Documents:**
1. Place `.md` or `.pdf` files in `knowledge/` folder
2. Rerun `setup_memory_and_knowledge_mvp.ipynb`

---

## 📚 Documentation

### **Design Documents**

- **[History Keeper Agent](docs/mamu_lld-02_history_keeper_agent.md)** - Memory classification and storage system
- **[Therapist Agent](docs/mamu_lld-03_therapist-agent.md)** - Conversational agent design
- **[Migration Guide](docs/migration_guide.md)** - Upgrading to production (Vertex AI)

### **Archived Production Files**

- **[Production RAG Ingestion](archive/)** - Vertex AI Memory Bank integration for semantic search and persistent storage

---

## 💡 Design Principles

### **MVP Philosophy**

1. **Simplicity First** - Use ADK built-in services, minimal dependencies
2. **Functional Over Perfect** - Working demo over production infrastructure
3. **Easy to Run** - No cloud accounts, no deployment, just Python + Jupyter
4. **Clear Migration Path** - Archive folder contains production-ready components

### **What Makes This Agent Work**

1. **Non-Diagnostic Language** - Focuses on behaviors/challenges, not clinical labels
2. **Memory Classification** - LLM automatically categorizes conversation insights
3. **Contextual Retrieval** - Recalls relevant memories based on conversation flow
4. **Auto-Save** - Every conversation turn is processed for memory storage
5. **Static Knowledge** - Pre-loaded expert resources for reference

---

## 🔄 Migration to Production

Ready to deploy? See **[Migration Guide](docs/migration_guide.md)** for:

✅ Vertex AI Memory Bank integration (persistent storage)  
✅ Semantic/vector search (vs. keyword search)  
✅ Cloud deployment options  
✅ Multi-user session management  
✅ Production RAG ingestion pipeline  

Production files are available in the `archive/` folder.

---

## 🚀 Future Work

### **Phase 1: Persistent Memory (High Priority)**

**Current Limitation:** The MVP uses `InMemoryMemoryService`, which means all memories are lost when the Python kernel restarts.

**Enhancement:**
- ✨ **Vertex AI Memory Bank Integration** - Replace in-memory storage with cloud-based persistent memory
- ✨ **Semantic Search** - Upgrade from keyword matching to vector-based similarity search
- ✨ **Multi-Session Persistence** - Memories survive across restarts and can be accessed from multiple devices
- ✨ **LLM Memory Consolidation** - Automatic summarization and deduplication of memories

**Implementation:** See `archive/rag_ingestion.ipynb` and `docs/migration_guide.md`

### **Phase 2: User Interface**

**Current Limitation:** Interactive chat uses edit-and-rerun pattern in Jupyter notebooks.

**Enhancement:**
- 🎨 **Web UI** - Build a React/Next.js or Streamlit interface for easier interaction
- 🎨 **Chat History View** - Display conversation history with timestamps
- 🎨 **Memory Visualization** - Show stored memories by category in a dashboard
- 🎨 **Mobile-Friendly Design** - Responsive UI for on-the-go access
- 🎨 **Voice Input/Output** - Speech-to-text and text-to-speech capabilities

**Tech Stack Options:**
- Streamlit (quickest prototype)
- React + FastAPI backend
- Next.js + tRPC (full-stack TypeScript)

### **Phase 3: Task Agent Integration**

**Current Limitation:** Only therapist agent exists; no task management capabilities.

**Enhancement:**
- 📋 **Task Agent** - Independent agent for task creation, tracking, and management
- 📋 **Task Database** - Persistent storage for tasks (SQLite/PostgreSQL/Firestore)
- 📋 **Task Breakdown** - Automatic task decomposition into subtasks
- 📋 **Smart Scheduling** - Suggest optimal times based on user patterns
- 📋 **Progress Tracking** - Monitor task completion rates and patterns
- 📋 **Dopamine Menu Integration** - Suggest mood-boosting activities between tasks

**Agent Architecture:**
```
Orchestrator Agent
├─ Therapist Agent (emotional support, coping strategies)
├─ Task Agent (task management, scheduling)
└─ Shared Memory (memories, preferences, task history)
```

### **Phase 4: Advanced Features**

**Enhancement Ideas:**
- 🔔 **Reminders & Notifications** - Proactive task reminders and check-ins
- 📊 **Analytics Dashboard** - Visualize productivity patterns, mood trends, task completion
- 🤝 **Multi-User Support** - Separate memory spaces per user with authentication
- 🔗 **Calendar Integration** - Sync with Google Calendar, Outlook
- 🧩 **Custom Dopamine Menus** - User-defined activity categories
- 🎯 **Goal Tracking** - Long-term goals with milestone tracking
- 🌐 **Multi-Language Support** - Internationalization for broader accessibility
- 🔒 **Enhanced Security** - End-to-end encryption for sensitive memories

### **Phase 5: Production Deployment**

**Enhancement:**
- ☁️ **Cloud Deployment** - Deploy on GCP Cloud Run, AWS ECS, or Azure Container Apps
- 🔄 **CI/CD Pipeline** - Automated testing and deployment
- 📈 **Monitoring & Logging** - Application observability (Datadog, New Relic)
- 🛡️ **Rate Limiting** - API request throttling
- 💾 **Database Backups** - Automated backup strategies
- 🚦 **Load Balancing** - Handle multiple concurrent users

### **Contribution Areas**

Interested in contributing? Here are areas where help is welcome:
1. 🧪 **Testing** - Unit tests, integration tests, end-to-end tests
2. 📝 **Documentation** - Tutorials, API docs, video guides
3. 🎨 **UI/UX Design** - Mockups, user flow improvements
4. 🌍 **Localization** - Translations and cultural adaptations
5. 🔬 **Research** - ADHD strategies, prompt engineering, memory techniques

---

## 🤝 Contributing

This is an educational project built during Kaggle's 5-Day AI Agent Intensive. Feel free to:
- Report issues or suggestions
- Fork and extend the agent
- Build your own agents using this as a template

---

## 📄 License

See `LICENSE` file for details.

---

## 🙏 Acknowledgments

- **Kaggle & Google** - 5-Day AI Agent Intensive course
- **Google ADK Team** - Agent Development Kit and documentation
- **CHADD/ADDitude** - Executive dysfunction and ADHD resources

---

**Built with ❤️ for the ADHD community**  
**Powered by Google ADK**

