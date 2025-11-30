# Archive - Production Components

This folder contains production-ready components for deploying Dr. Mamu with persistent, cloud-based infrastructure.

## 📁 Contents

### **Notebooks**
- `rag_ingestion.ipynb` - Production RAG ingestion pipeline using Vertex AI Memory Bank

### **Documentation**
- `docs/mamu_lld-01_rag_ingestion.md` - Low-level design for production RAG system

---

## 🚀 When to Use These Files

The MVP (`modules/therapist_agent_mvp.ipynb`) uses **in-memory** storage that doesn't persist across sessions. Use these production components when you need:

✅ **Persistent Memory** - Memories survive Python kernel restarts  
✅ **Semantic Search** - Vector-based similarity search (not keyword matching)  
✅ **Cloud Deployment** - Multi-user, scalable infrastructure  
✅ **Production Scale** - Handle thousands of users and documents  

---

## 📋 Prerequisites

To use these production components, you need:

1. **Google Cloud Platform Account**
   - Project with billing enabled
   - Vertex AI API enabled
   - Agent Engine created (Reasoning Engine)

2. **Environment Variables**
   ```bash
   GCP_PROJECT_ID=your-gcp-project-id
   GCP_LOCATION=us-central1
   AGENT_ENGINE_ID=your-agent-engine-id
   GOOGLE_API_KEY=your-google-api-key
   ```

---

## 🔄 Migration Path

See the main documentation:
- **[Migration Guide](../docs/migration_guide.md)** - Step-by-step upgrade from MVP to production

---

## 💡 Key Differences: MVP vs Production

| Feature | MVP | Production (Archive) |
|---------|-----|---------------------|
| Memory Storage | In-memory (Python dict) | Vertex AI Memory Bank |
| Search Type | Keyword matching | Semantic/vector search |
| Persistence | Session only | Permanent (cloud) |
| Multi-user | Single user | Multi-tenant |
| Setup Complexity | Low (no cloud) | Medium (GCP setup) |
| Cost | Free | GCP charges apply |

---

## 📚 Additional Resources

- [Vertex AI Memory Bank Documentation](https://cloud.google.com/vertex-ai/docs/generative-ai/memory-bank)
- [Agent Engine Reasoning Engine](https://cloud.google.com/vertex-ai/docs/reasoning-engine)
- [Google ADK Documentation](https://github.com/googleapis/python-genai)

---

**Note**: These components are ready to use but require GCP configuration. Start with the MVP first to understand the system before migrating to production.
