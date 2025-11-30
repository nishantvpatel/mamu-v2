# Dr. Mamu: Migration Guide from v1 to v2

**Document Version:** 1.0  
**Last Updated:** November 30, 2025

---

## 📋 Executive Summary

This document provides a comprehensive guide for understanding the differences between Dr. Mamu v1 and v2, and planning for implementation of the new architecture.

### **Why v2?**

Dr. Mamu v2 is a complete architectural redesign that addresses the fundamental limitations of v1:

| Issue in v1 | Solution in v2 |
|-------------|----------------|
| User memories lost on restart (InMemoryMemoryService) | Persistent storage via Vertex AI Memory Bank |
| Manual vector operations (Pinecone) | Automatic embedding generation |
| Fragmented memory systems (Pinecone + InMemory) | Unified memory service |
| Complex infrastructure management | Fully managed by Google Cloud |
| Keyword-only search for user memories | Semantic search everywhere |
| No memory consolidation | LLM-powered consolidation |

---

## 🏗️ Architectural Changes

### **v1 Architecture**

```
Static Knowledge (RAG)
└─→ Pinecone
    ├─ Manual embeddings (Gemini API)
    ├─ Manual vector upsert
    └─ Namespace: "static_knowledge"

User Memories (History Keeper)
└─→ InMemoryMemoryService
    ├─ ❌ NOT persistent
    ├─ ❌ Keyword-only search
    └─ ❌ No consolidation

Problems:
- Two separate systems
- User memories ephemeral
- Complex maintenance
```

### **v2 Architecture**

```
All Memories (Static + User)
└─→ Vertex AI Memory Bank
    ├─ Automatic embeddings
    ├─ Automatic storage
    ├─ Semantic search
    ├─ LLM consolidation
    └─ Persistent cloud storage

Benefits:
- Single unified system
- Everything persistent
- Simplified codebase
```

---

## 📊 Detailed Comparison

### **1. Technology Stack**

| Component | v1 | v2 |
|-----------|----|----|
| **Vector DB** | Pinecone | Vertex AI Memory Bank |
| **Embeddings** | Manual (Gemini API) | Automatic (Vertex AI) |
| **User Memory** | InMemoryMemoryService | VertexAiMemoryBankService |
| **Static Knowledge** | Pinecone | VertexAiMemoryBankService |
| **Search (User)** | Keyword matching | Semantic |
| **Search (Static)** | Semantic (Pinecone) | Semantic (Vertex AI) |
| **Consolidation** | None | LLM-powered |
| **Infrastructure** | Self-managed | Fully managed |

### **2. Code Complexity**

```python
# v1: RAG Ingestion (~200 lines)
def create_embeddings(knowledge_dir):
    # Read files
    # Chunk text
    # Generate embeddings manually
    # Format vectors
    # Batch upsert to Pinecone
    pass

# v2: RAG Ingestion (~50 lines)
def ingest_document_to_memory(file_path, memory_service):
    # Read file
    # Chunk text
    # memory_service.add_memory()  # Done!
    pass
```

**Result:** 75% code reduction

### **3. Memory Classification**

| Aspect | v1 | v2 |
|--------|----|----|
| **Memory Types** | 6 types (same) | 6 types (same) |
| **Classification** | LLM-based | LLM-based |
| **Storage Format** | JSON in metadata | Rich context in parts |
| **Retrieval Scopes** | 3 scopes (same) | 3 scopes (same) |

**Note:** Memory types and retrieval scopes are **identical** - only the backend changed.

### **4. API Changes**

#### **Initialization**

```python
# v1: Multiple services
from google.adk.memory import InMemoryMemoryService
from pinecone import Pinecone

pinecone_client = Pinecone(api_key=PINECONE_KEY)
memory_service = InMemoryMemoryService()  # Not persistent!

# v2: Single service
from google.adk.memory import VertexAiMemoryBankService

memory_service = VertexAiMemoryBankService(
    project_id=GCP_PROJECT,
    location=GCP_LOCATION
)  # Persistent, semantic, unified
```

#### **RAG Ingestion**

```python
# v1: Manual vector operations
embedding = genai.embed_content(...)
vector = {
    'id': chunk_id,
    'values': embedding['embedding'],
    'metadata': {...}
}
pinecone_index.upsert(vectors=[vector])

# v2: Simple memory addition
memory_service.add_memory(
    app_name="DrMamu",
    user_id="static_knowledge",
    content=types.Content(...)
)
```

#### **History Keeper**

```python
# v1: Same service layer, different backend
service = HistoryKeeperService(
    memory_service=InMemoryMemoryService(),  # Ephemeral
    model=model,
    app_name="DrMamu"
)

# v2: Same service layer, better backend
service = HistoryKeeperService(
    memory_service=VertexAiMemoryBankService(...),  # Persistent
    model=model,
    app_name="DrMamu"
)
```

**Key Insight:** The `HistoryKeeperService` interface is **identical**. Only the memory service changed.

---

## 🚀 Implementation Strategy

### **Recommended Approach: Fresh Start**

**Why not migrate?**
1. v1 user memories are in RAM only (nothing to migrate)
2. Static knowledge needs re-ingestion anyway (different format)
3. v2 is simpler to implement from scratch than to migrate

### **Implementation Phases**

#### **Phase 1: Foundation (Week 1)**
- [ ] Set up GCP project and Vertex AI
- [ ] Implement RAG ingestion (v2)
- [ ] Test static knowledge storage and retrieval
- [ ] Validate semantic search quality

**Deliverables:**
- Working RAG ingestion notebook
- Knowledge base ingested
- Search quality validation report

#### **Phase 2: History Keeper (Week 2)**
- [ ] Implement `history_keeper_agent.py`
- [ ] Create unit tests
- [ ] Integration test with Orchestrator
- [ ] Validate memory persistence across restarts

**Deliverables:**
- Functional History Keeper module
- Test suite passing
- Integration demo

#### **Phase 3: Agent Integration (Week 3)**
- [ ] Integrate Therapist Agent
- [ ] Integrate Task Agent
- [ ] Multi-agent orchestration
- [ ] End-to-end testing

**Deliverables:**
- Complete agent system
- Integration tests
- User acceptance testing

#### **Phase 4: Production Readiness (Week 4)**
- [ ] Error handling and resilience
- [ ] Monitoring and logging
- [ ] Performance optimization
- [ ] Documentation finalization

**Deliverables:**
- Production-ready deployment
- Monitoring dashboards
- Operational runbooks

---

## 📝 Migration Checklist

### **Prerequisites**

- [ ] Google Cloud Platform account with billing enabled
- [ ] Vertex AI API enabled
- [ ] GCP authentication configured
- [ ] Python 3.10+ environment ready
- [ ] Access to knowledge base documents

### **Setup Steps**

1. **GCP Configuration**
   - [ ] Create GCP project
   - [ ] Enable required APIs (Vertex AI, Cloud Logging)
   - [ ] Create service account (or use default)
   - [ ] Set up authentication
   - [ ] Configure billing alerts

2. **Environment Setup**
   - [ ] Clone/create mamu_v2 directory
   - [ ] Install dependencies (`pip install -r requirements.txt`)
   - [ ] Copy `.env.example` to `.env`
   - [ ] Configure environment variables

3. **Knowledge Base Migration**
   - [ ] Copy knowledge documents to `mamu_v2/knowledge/`
   - [ ] Run RAG ingestion notebook
   - [ ] Validate document ingestion
   - [ ] Test retrieval quality

4. **History Keeper Setup**
   - [ ] Implement History Keeper module
   - [ ] Initialize with Vertex AI Memory Bank
   - [ ] Configure agents with tools and callbacks
   - [ ] Test memory persistence

5. **Testing and Validation**
   - [ ] Run unit tests
   - [ ] Execute integration tests
   - [ ] Perform end-to-end workflow tests
   - [ ] User acceptance testing

---

## 🔄 Data Migration

### **Static Knowledge (RAG Documents)**

**Status:** ✅ **Migration Required**

**Process:**
1. Export documents from v1 knowledge directory
2. Copy to v2 knowledge directory
3. Run v2 RAG ingestion pipeline
4. Validate: Compare search results v1 vs v2

**Script:**
```bash
# Copy knowledge documents
cp -r mamu_v1/knowledge/* mamu_v2/knowledge/

# Run ingestion
jupyter notebook mamu_v2/modules/rag_ingestion.ipynb
```

### **User Memories**

**Status:** ❌ **Cannot Migrate**

**Reason:** v1 uses `InMemoryMemoryService` which doesn't persist data. All user memories exist only in RAM and are lost on restart.

**Solution:** Users rebuild memories naturally through conversations.

**Mitigation Strategies:**

1. **Onboarding Flow**
   ```
   Dr. Mamu: "Hi! I've been upgraded with improved memory. 
              To personalize your experience, tell me:
              - What activities help you de-stress?
              - How do you prefer to break down tasks?
              - Any specific triggers I should know about?"
   ```

2. **Prioritized Memory Collection**
   - Dopamine menu (top priority)
   - Key preferences
   - Known triggers
   - Task management style

3. **User Communication**
   ```
   Subject: Dr. Mamu Upgrade - Enhanced Memory!
   
   We've upgraded Dr. Mamu with:
   ✅ Persistent memory (never forgets!)
   ✅ Better understanding (semantic search)
   ✅ Smarter responses (AI consolidation)
   
   To personalize your experience, please take 2 minutes
   to share your preferences during your next session.
   ```

---

## 🧪 Testing Strategy

### **Validation Tests**

#### **1. Static Knowledge Quality**

```python
# Test semantic search quality
test_queries = [
    "What are executive dysfunction symptoms?",
    "How to manage ADHD triggers?",
    "Task breakdown techniques"
]

for query in test_queries:
    v1_results = search_pinecone(query)
    v2_results = search_vertex_ai(query)
    
    # Compare relevance, coverage, accuracy
    assert quality_score(v2_results) >= quality_score(v1_results)
```

#### **2. Memory Persistence**

```python
# Save a memory
await save_memories("I love morning walks", user_id="test_user")

# Restart application
restart_application()

# Recall memory (should still exist)
memories = await recall_memories("stress relief activities", user_id="test_user")
assert any("walk" in m['content'].lower() for m in memories)
```

#### **3. Semantic Search**

```python
# Test semantic understanding
await save_memories("I prefer visual timers", user_id="test_user")

# Query with different wording
memories = await recall_memories("What kind of time tracking does the user like?", user_id="test_user")
assert any("visual" in m['content'].lower() for m in memories)
```

---

## 💰 Cost Considerations

### **v1 Costs**
- Pinecone subscription: ~$70/month (starter plan)
- Gemini API (embeddings): ~$X per 1M tokens
- **Total:** ~$70-100/month

### **v2 Costs**
- Vertex AI API calls: Pay per request
- Memory Bank storage: Pay per GB
- Gemini API: Pay per token
- **Total:** Variable, typically $20-50/month for moderate use

**Cost Optimization Tips:**
1. Set up GCP budget alerts
2. Monitor usage via GCP console
3. Cache frequent queries
4. Batch document ingestion
5. Use regional endpoints for lower latency

---

## 🔐 Security & Compliance

### **Data Residency**

**v1:**
- Pinecone: US-based (fixed)
- InMemory: Local RAM only

**v2:**
- Vertex AI: Configurable by region (GCP_LOCATION)
- Can choose EU, Asia, US regions for compliance

### **Data Retention**

**v1:**
- Static knowledge: Persistent (Pinecone)
- User memories: Session-only (lost on restart)

**v2:**
- Static knowledge: Persistent (Vertex AI)
- User memories: Persistent (Vertex AI)
- **Action Required:** Implement data retention policy

### **Access Control**

Both versions:
- Use service accounts with minimal permissions
- Separate dev/staging/prod environments
- Enable audit logging

---

## 📚 Training & Documentation

### **For Developers**

1. **Read LLD Documents**
   - RAG Ingestion design
   - History Keeper design

2. **Review Code Examples**
   - Notebook examples in LLDs
   - Integration patterns

3. **Hands-on Labs**
   - Set up local dev environment
   - Run RAG ingestion
   - Test memory persistence

### **For Users**

1. **Onboarding Guide**
   - How to rebuild personal context
   - What to share with Dr. Mamu
   - Privacy and data handling

2. **Feature Documentation**
   - New persistent memory capability
   - Better semantic understanding
   - Improved personalization

---

## 🚨 Rollback Plan

### **If Issues Arise**

1. **Keep v1 Running** during v2 testing
2. **Gradual Rollout:** Beta users → Full rollout
3. **Monitoring:** Track error rates, user satisfaction
4. **Quick Rollback:** v1 still available if needed

### **Rollback Triggers**

- Error rate > 5%
- Memory persistence failures
- Cost exceeds budget by 50%
- User dissatisfaction > 20%

---

## 🎯 Success Criteria

### **Technical Metrics**

- [ ] Static knowledge search quality ≥ v1
- [ ] Memory persistence: 100% across restarts
- [ ] Search latency < 2 seconds (p95)
- [ ] Error rate < 1%
- [ ] Code complexity: 60% reduction achieved

### **User Metrics**

- [ ] User satisfaction ≥ 80%
- [ ] Memory recall accuracy ≥ 90%
- [ ] Personalization improvement: measurable
- [ ] User retention: maintained or improved

### **Operational Metrics**

- [ ] Deployment time < 2 hours
- [ ] Recovery time objective (RTO) < 15 minutes
- [ ] Monitoring and alerting: operational
- [ ] Documentation: complete and accessible

---

## 📅 Timeline

### **Aggressive Schedule (4 weeks)**
- Week 1: Foundation + RAG
- Week 2: History Keeper
- Week 3: Agent Integration
- Week 4: Production Readiness

### **Conservative Schedule (8 weeks)**
- Weeks 1-2: Foundation + RAG
- Weeks 3-4: History Keeper
- Weeks 5-6: Agent Integration
- Weeks 7-8: Testing + Production Readiness

---

## 🤝 Support & Resources

### **Documentation**
- v2 README.md
- LLD documents
- Code comments

### **External Resources**
- [Google ADK Documentation](https://google.github.io/adk-docs/)
- [Vertex AI Memory Bank Guide](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/memory-bank)
- [Kaggle 5-Day AI Course](https://www.kaggle.com/learn-guide/5-day-genai)

### **Getting Help**
- Kaggle Discord community
- GCP support (if subscribed)
- Internal team knowledge sharing

---

## ✅ Final Checklist

Before declaring migration complete:

- [ ] All knowledge documents ingested
- [ ] Search quality validated
- [ ] Memory persistence tested
- [ ] All agents integrated
- [ ] Error handling robust
- [ ] Monitoring operational
- [ ] Documentation complete
- [ ] User onboarding ready
- [ ] Rollback plan tested
- [ ] Team trained
- [ ] Users communicated
- [ ] Go-live approved

---

**Migration Status:** 📋 Planning Phase  
**Estimated Completion:** 4-8 weeks from start  
**Risk Level:** Low (fresh implementation)  
**Recommendation:** Proceed with v2 implementation ✅
