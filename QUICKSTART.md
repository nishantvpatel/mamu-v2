# Dr. Mamu v2 - Quick Start Guide

**Last Updated:** November 30, 2025

---

## 🎯 What is Dr. Mamu v2?

A completely redesigned ADHD support assistant built with:
- **Vertex AI Memory Bank** - Persistent, semantic memory for all knowledge
- **Unified Architecture** - Single memory service for static docs + user memories
- **Production Ready** - Managed infrastructure, automatic scaling, persistent storage

---

## 🚀 5-Minute Setup

### **1. Prerequisites**
```bash
# Required
- Google Cloud Platform account
- Python 3.10+
- Jupyter Notebook support

# Enable in GCP Console
- Vertex AI API
- Cloud Logging API (recommended)
```

### **2. Install**
```bash
cd mamu_v2
pip install -r requirements.txt
```

### **3. Configure**
```bash
cp .env.example .env
# Edit .env with your GCP_PROJECT_ID and GCP_LOCATION
```

### **4. Authenticate**

**Kaggle/Colab:**
```python
from google.colab import auth
auth.authenticate_user()
```

**Local:**
```bash
gcloud auth application-default login
```

### **5. Run**

**Ingest Knowledge:**
```bash
jupyter notebook modules/rag_ingestion.ipynb
```

**Initialize History Keeper:**
```python
from modules.history_keeper_agent import initialize_history_keeper
from google.adk.memory import VertexAiMemoryBankService
from google.adk.models.google_llm import Gemini

memory_service = VertexAiMemoryBankService(
    project_id="your-project",
    location="us-central1"
)

initialize_history_keeper(
    memory_service=memory_service,
    model=Gemini(model="gemini-2.0-flash-exp"),
    app_name="DrMamu"
)
```

---

## 📁 Project Structure

```
mamu_v2/
├── README.md                    # Full documentation
├── requirements.txt             # Dependencies
├── .env.example                 # Config template
├── docs/
│   ├── mamu_lld-01_rag_ingestion.md      # RAG design
│   ├── mamu_lld-02_history_keeper_agent.md # Memory design
│   └── migration_guide.md                 # v1 → v2 guide
├── knowledge/                   # Put your .md and .pdf files here
└── modules/
    ├── rag_ingestion.ipynb      # Ingest documents
    └── history_keeper_agent.py  # Memory management
```

---

## 🎓 Key Concepts

### **Memory Types (6)**
1. **dopamine_menu** - Activities that boost mood
2. **task_stats** - Task execution data
3. **user_preference** - Likes/dislikes
4. **saved_sequence** - Step-by-step routines
5. **task_subtasks** - Task breakdowns
6. **dopamine_trigger** - Stress triggers

### **Retrieval Scopes (3)**
1. **PLANNING** - Task-related memories
2. **REGULATION** - Emotional/coping memories
3. **GENERAL** - Broad context

---

## 💡 Quick Examples

### **Add Static Knowledge**
```python
# Put files in knowledge/ folder, then run:
jupyter notebook modules/rag_ingestion.ipynb
# That's it! Embeddings and storage are automatic.
```

### **Query Knowledge**
```python
results = await memory_service.search_memory(
    app_name="DrMamu",
    user_id="static_knowledge",
    query="What are ADHD coping strategies?"
)
```

### **Save User Memory**
```python
await service.save_memories(
    transcript="I love morning walks to clear my head",
    metadata={
        "user_id": "user_123",
        "source_agent": "Therapist",
        "timestamp": int(datetime.now().timestamp())
    }
)
```

### **Recall User Memory**
```python
memories = await service.recall_memories(
    query="What helps the user de-stress?",
    retrieval_scope="REGULATION",
    user_id="user_123"
)
```

---

## 🆚 v1 vs v2 Quick Comparison

| Feature | v1 | v2 |
|---------|----|----|
| User Memory Persistence | ❌ Lost on restart | ✅ Persistent |
| Semantic Search (User) | ❌ Keyword only | ✅ Semantic |
| Memory Consolidation | ❌ No | ✅ LLM-powered |
| Code Complexity | ~600 lines | ~250 lines |
| Services to Manage | 2 (Pinecone + ADK) | 1 (Vertex AI) |
| Setup Complexity | High | Low |
| Production Ready | ❌ No | ✅ Yes |

---

## 📖 Documentation

| Document | Purpose |
|----------|---------|
| [README.md](README.md) | Complete overview and architecture |
| [RAG Ingestion LLD](docs/mamu_lld-01_rag_ingestion.md) | Document processing design |
| [History Keeper LLD](docs/mamu_lld-02_history_keeper_agent.md) | Memory management design |
| [Migration Guide](docs/migration_guide.md) | v1 → v2 migration details |

---

## 🔧 Common Tasks

### **Add New Documents**
1. Copy files to `knowledge/`
2. Run RAG ingestion notebook
3. Test retrieval

### **Test Memory Persistence**
1. Save a memory
2. Restart application
3. Query for the memory
4. Should still exist! ✅

### **Change GCP Region**
Edit `.env`:
```bash
GCP_LOCATION=europe-west1  # or your preferred region
```

### **Monitor Costs**
1. Go to GCP Console
2. Navigate to Billing
3. Set up budget alerts
4. Monitor Vertex AI usage

---

## 🚨 Troubleshooting

### **"Authentication Error"**
```bash
# Kaggle/Colab
from google.colab import auth
auth.authenticate_user()

# Local
gcloud auth application-default login
```

### **"API Not Enabled"**
```bash
# Enable Vertex AI API
gcloud services enable aiplatform.googleapis.com
```

### **"Module Not Found"**
```bash
pip install -r requirements.txt
```

### **"Memory Not Persisting"**
- Check you're using `VertexAiMemoryBankService`, not `InMemoryMemoryService`
- Verify GCP project and location are correct
- Ensure Vertex AI API is enabled

---

## 💰 Cost Estimate

**Typical Monthly Cost (Moderate Use):**
- Vertex AI API calls: $10-20
- Memory Bank storage: $5-10
- Gemini API: $10-20
- **Total:** ~$25-50/month

**Cost Optimization:**
- Cache frequent queries
- Batch document ingestion
- Monitor usage via GCP Console
- Set up budget alerts

---

## 🎯 Next Steps

1. ✅ Review this quick start
2. ⬜ Read full [README.md](README.md)
3. ⬜ Study [LLD documents](docs/)
4. ⬜ Set up GCP and environment
5. ⬜ Run RAG ingestion
6. ⬜ Implement History Keeper
7. ⬜ Test and validate
8. ⬜ Integrate agents

---

## 🤝 Need Help?

- 📖 Read [README.md](README.md) for detailed docs
- 🔍 Check [Migration Guide](docs/migration_guide.md)
- 💬 Ask on Kaggle Discord
- 📝 Review LLD documents in `docs/`

---

**Built with ❤️ for the ADHD community**  
**Powered by Google ADK and Vertex AI Memory Bank**
