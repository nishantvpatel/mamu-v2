# Dr. Mamu v2 - Architecture Overview

**Version:** 2.0  
**Last Updated:** November 30, 2025  
**Status:** Design Phase

---

## 🎯 What's New in v2?

Dr. Mamu v2 represents a complete architectural redesign built from the ground up with production readiness in mind.

### **Key Changes from v1**

| Component | v1 | v2 |
|-----------|----|----|
| **Vector Storage** | Pinecone (manual) | Vertex AI Memory Bank (managed) |
| **Static Knowledge** | Manual embeddings + upsert | Automatic ingestion |
| **User Memories** | InMemory (ephemeral) | Vertex AI (persistent) |
| **Search** | Keyword (InMemory) or Manual (Pinecone) | Semantic (Vertex AI) |
| **Code Complexity** | ~600 lines | ~250 lines (60% reduction) |
| **Dependencies** | 3 services (Pinecone, Gemini, ADK) | 2 services (Vertex AI, ADK) |
| **Infrastructure** | Self-managed | Fully managed |
| **Persistence** | Partial | Complete |
| **Production Ready** | No | Yes |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    DR. MAMU v2 ARCHITECTURE                  │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Application Layer                                           │
│  ├─ Orchestrator Agent                                      │
│  ├─ Therapist Agent (planned)                               │
│  └─ Task Agent (planned)                                    │
│           ↓                                                  │
│  Service Layer                                               │
│  ├─ HistoryKeeperService                                    │
│  │   ├─ Memory classification (LLM)                         │
│  │   ├─ Entity extraction (LLM)                             │
│  │   └─ Retrieval scope mapping                             │
│  └─ RAG Ingestion Pipeline                                  │
│      ├─ Document processing                                 │
│      └─ Chunking strategy                                   │
│           ↓                                                  │
│  Memory Management (Unified)                                │
│  └─ Vertex AI Memory Bank                                   │
│      ├─ Static Knowledge (user_id: "static_knowledge")      │
│      ├─ User Memories (user_id: "user_123", etc.)          │
│      ├─ Automatic embeddings                                │
│      ├─ Semantic search                                     │
│      └─ LLM consolidation                                   │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
mamu_v2/
├── README.md                           # This file
├── requirements.txt                     # Python dependencies
├── .env.example                        # Environment template
│
├── docs/                               # Design documentation
│   ├── mamu_lld-01_rag_ingestion.md        # RAG ingestion design
│   └── mamu_lld-02_history_keeper_agent.md # History Keeper design
│
├── knowledge/                          # Static documents (input)
│   ├── *.md                           # Markdown files
│   └── *.pdf                          # PDF documents
│
└── modules/                           # Implementation
    ├── rag_ingestion.ipynb            # RAG ingestion notebook
    └── history_keeper_agent.py        # History Keeper module
```

---

## 🚀 Getting Started

### **Prerequisites**

1. **Google Cloud Platform Account**
   - Project with billing enabled
   - Vertex AI API enabled
   - Authentication configured

2. **Python Environment**
   - Python 3.10 or higher
   - Jupyter Notebook support (for Kaggle)

### **Setup Instructions**

#### **1. Clone and Navigate**
```bash
cd mamu_v2
```

#### **2. Configure Environment**
```bash
# Copy environment template
cp .env.example .env

# Edit with your values
# Set: GCP_PROJECT_ID, GCP_LOCATION
```

#### **3. Install Dependencies**
```bash
pip install -r requirements.txt
```

#### **4. Authenticate with GCP**

**For Kaggle/Colab:**
```python
from google.colab import auth
auth.authenticate_user()
```

**For Local Development:**
```bash
# Set up service account
export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account-key.json"
```

#### **5. Run RAG Ingestion**
```bash
# Open and run the notebook
jupyter notebook modules/rag_ingestion.ipynb
```

#### **6. Initialize History Keeper**
```python
from modules.history_keeper_agent import initialize_history_keeper
from google.adk.memory import VertexAiMemoryBankService
from google.adk.models.google_llm import Gemini

memory_service = VertexAiMemoryBankService(
    project_id="your-project",
    location="us-central1"
)

model = Gemini(model="gemini-2.0-flash-exp")

initialize_history_keeper(
    memory_service=memory_service,
    model=model,
    app_name="DrMamu"
)
```

---

## 📚 Documentation

### **Low-Level Design (LLD) Documents**

1. **[RAG Ingestion Engine](docs/mamu_lld-01_rag_ingestion.md)**
   - Document processing and chunking
   - Vertex AI Memory Bank integration
   - Static knowledge storage

2. **[History Keeper Agent](docs/mamu_lld-02_history_keeper_agent.md)**
   - Memory classification system
   - Retrieval scope mapping
   - Tool and callback integration

### **Key Concepts**

#### **Memory Types (6 Categories)**
- `dopamine_menu` - Activities that boost user mood
- `task_stats` - Task execution statistics
- `user_preference` - User likes/dislikes
- `saved_sequence` - Step-by-step routines
- `task_subtasks` - Task breakdown information
- `dopamine_trigger` - Executive dysfunction triggers

#### **Retrieval Scopes (3 Categories)**
- `PLANNING` - Task-related memories
- `REGULATION` - Emotional/coping memories
- `GENERAL` - Broad context

---

## 🔧 Configuration

### **Environment Variables**

```bash
# .env file
GCP_PROJECT_ID=your-gcp-project-id
GCP_LOCATION=us-central1
APP_NAME=DrMamu
```

### **GCP APIs Required**

Enable these in Google Cloud Console:
- Vertex AI API
- Cloud Storage API (if using GCS)
- Cloud Logging API (recommended)

---

## 💡 Design Philosophy

### **Principles**

1. **Simplicity First**
   - Leverage managed services
   - Minimize custom infrastructure
   - Reduce code complexity

2. **Production Ready**
   - Persistent storage
   - Semantic search
   - Automatic scaling
   - Error resilience

3. **Unified Memory**
   - Single memory service
   - Consistent API
   - Clear separation (via user_id)

4. **AI-Powered**
   - LLM memory classification
   - Semantic understanding
   - Automatic consolidation

### **Trade-offs**

**Advantages:**
- ✅ Less code to maintain
- ✅ Managed infrastructure
- ✅ Persistent memories
- ✅ Semantic search
- ✅ LLM consolidation

**Trade-offs:**
- ⚠️ GCP vendor lock-in
- ⚠️ Less fine-grained control
- ⚠️ Requires GCP account
- ⚠️ Cost (but simpler billing)

---

## 🧪 Testing

### **Unit Tests**
```bash
# Run tests (once implemented)
pytest tests/test_history_keeper.py
pytest tests/test_rag_ingestion.py
```

### **Integration Tests**
```bash
# Test complete workflow
python tests/integration/test_workflow.py
```

---

## 📊 Comparison: v1 vs v2

### **Code Complexity**

| Metric | v1 | v2 | Improvement |
|--------|----|----|-------------|
| Total Lines | ~600 | ~250 | 60% reduction |
| Vector Operations | Manual | Automatic | 100% simpler |
| Dependencies | 3 services | 2 services | 33% fewer |
| Configuration | Complex | Simple | Easier setup |

### **Feature Comparison**

| Feature | v1 | v2 |
|---------|----|----|
| Static Knowledge Persistence | ✅ | ✅ |
| User Memory Persistence | ❌ | ✅ |
| Semantic Search (Static) | ✅ | ✅ |
| Semantic Search (User) | ❌ | ✅ |
| Memory Consolidation | ❌ | ✅ |
| Auto Embeddings | ❌ | ✅ |
| Production Ready | ❌ | ✅ |

---

## 🎯 Implementation Status

### **Phase 1: Foundation (Current)**
- [x] Architecture design
- [x] LLD documentation
- [ ] RAG ingestion implementation
- [ ] History Keeper implementation
- [ ] Integration testing

### **Phase 2: Agent Integration**
- [ ] Therapist Agent design
- [ ] Task Agent design
- [ ] Multi-agent orchestration
- [ ] Shared memory patterns

### **Phase 3: Production**
- [ ] Error handling
- [ ] Monitoring and logging
- [ ] Performance optimization
- [ ] Deployment automation

---

## 🤝 Contributing

This is a personal learning project, but design feedback is welcome!

### **Design Review Checklist**
- [ ] Architecture aligns with ADK best practices
- [ ] Memory types cover ADHD support use cases
- [ ] Retrieval scopes are well-defined
- [ ] Error handling is comprehensive
- [ ] Testing strategy is sound

---

## 📝 Migration from v1

### **Breaking Changes**
- Complete rewrite, no direct upgrade path
- User memories from v1 (InMemory) cannot be migrated
- Static knowledge needs re-ingestion

### **Migration Steps**
1. Set up GCP and Vertex AI
2. Re-ingest static knowledge using new pipeline
3. Users rebuild memories through conversations
4. Update agent configurations

### **Mitigation**
- Onboarding flow to rebuild user context
- Prioritize high-value memories (dopamine menu)
- Gradual rollout with user communication

---

## 🔐 Security Considerations

### **Data Privacy**
- User memories stored in GCP (check compliance requirements)
- Regional data residency via `GCP_LOCATION` setting
- Consider encryption at rest and in transit

### **Access Control**
- Use service accounts with minimal permissions
- Separate dev/staging/prod projects
- Audit logging via Cloud Logging

---

## 💰 Cost Considerations

### **GCP Pricing**
- **Vertex AI API calls:** Pay per request
- **Memory Bank storage:** Pay per GB stored
- **Gemini API:** Pay per token (embeddings, classification)

### **Optimization Tips**
- Cache frequent queries
- Batch document ingestion
- Monitor usage via GCP console
- Set up budget alerts

---

## 📖 Additional Resources

### **Google ADK**
- [Official Documentation](https://google.github.io/adk-docs/)
- [Kaggle 5-Day AI Agents Course](https://www.kaggle.com/learn-guide/5-day-genai)

### **Vertex AI Memory Bank**
- [Memory Bank Guide](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/memory-bank)
- [Best Practices](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/memory-bank/best-practices)

### **ADHD & Executive Function**
- Research papers on executive dysfunction
- ADHD support methodologies
- Task management strategies

---

## 📞 Support

For questions or issues:
1. Review LLD documents in `docs/`
2. Check ADK documentation
3. Consult GCP Vertex AI docs
4. Reach out on Kaggle Discord

---

## 📄 License

MIT License - See LICENSE file for details

---

**Built with ❤️ for the ADHD community**  
**Powered by Google ADK and Vertex AI**
