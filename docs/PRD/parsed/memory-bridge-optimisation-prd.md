# 📝 PRD — Unified Memory-Bridge Optimisation  
**Document Owner:** Platform Eng  
**Prepared by:** AI Assistant  
**Date:** 2025-07-25  
**Version:** 1.2  
**Task-ID (suggested):** `core9-memory-bridge`

---

## 1️⃣ Purpose & Vision
Both Task Master and Serena currently store task archives as human-readable markdown files.  
Look-ups are slow, parsing is heavy, and knowledge reuse is largely manual.  
This PRD defines a **unified, indexed memory bridge** that turns these archives into an actively-queried knowledge base, enabling millisecond retrieval and semantic recommendations for future tasks.

---

## 2️⃣ Goals
1. O(1) metadata & content lookup for any archived task.  
2. Single-write embeddings → shared semantic search across Task Master **and** Serena.  
3. Zero disruption to existing human-readable markdown workflow.  
4. API helper layer so agents never touch the file-system directly.

---

## 3️⃣ Core Features

| # | Feature | Must / Should |
|---|---------|---------------|
| 1 | **Metadata Index** – SQLite file (`memory_index.db`) storing task_id, title, tags, status, completed_at, filepath, sha256, embedding_id | Must |
| 2 | **Embedding Store** – 384-dim vector stored in same SQLite (or external vector store) on write; shared by both agents | Must |
| 3 | **Deduplication Guard** – skip archive write if `sha256(clean_content)` already present | Should |
| 4 | **Python Helper Library** (`serena_helper.memory`) exposing:<br>• `get(task_id)`<br>• `search(query, k)`<br>• `latest(n)` | Must |
| 5 | **Write Hooks** – Task Master & Serena update index + embeddings automatically when archiving | Must |
| 6 | **CLI / MCP Tooling** – `memory-search`, `memory-stats` for manual inspection | Should |

---

## 4️⃣ Technical Requirements

### 4.1 Storage
- **SQLite 3** with FTS-5 for full-text fallback queries.
- Table `archives` (PK `task_id`), Table `embeddings` (`task_id`, `vector BLOB`).

### 4.2 Embeddings
- Model: `sentence-transformers/all-MiniLM-L6-v2` (384 dims, open-source).
- Stored as raw `FLOAT32[384]` blob; cosine similarity queries via SQLite extension or Chroma if available.

### 4.3 Helper API
```python
from serena_helper.memory import Memory

mem = Memory()          # auto-loads DB
mem.get("124")          # → dict w/ metadata + JSON content
mem.search("oauth flow optimisation", k=5)
mem.latest(10)
```
- Zero external dependencies beyond `sqlite3`, `numpy`, optional `chromadb`.

### 4.4 Write Flow
1. Archive markdown written.  
2. Generate clean content → SHA-256; if exists → abort write.  
3. Compute embedding.  
4. Upsert rows in `archives` & `embeddings`.

### 4.5 Back-Compat
- Existing markdown files remain untouched; a one-time **migration script** backfills index.

---

## 5️⃣ Testing & QA

| Layer | Test Type | Key Checks |
|-------|-----------|-----------|
| Index | Unit | CRUD ops, SHA-256 dedup |
| Helper API | Unit | `get`, `search`, `latest` responses |
| Migration | Integration | All existing archives indexed; count matches |
| Embeddings | Property | Cosine similarity 1.0 for identical docs |
| Perf | Bench | `search()` < 100 ms for 10 k archives |

Coverage target ≥ 90 %.

---

## 6️⃣ Success Metrics

1. 🔍 **Lookup Latency:** < 50 ms average `get()` on cold cache.  
2. 🧠 **Reuse Rate:** ≥ 30 % of new tasks automatically receive ≥ 1 relevant insight from memory helper.  
3. 📈 **Agent Token Reduction:** ≥ 20 % tokens saved in planning prompts (measured via CI job).  
4. 🛠 **Migration Reliability:** 100 % existing archives indexed with no data loss.

---

## 7️⃣ Timeline (T-shirt)

| Phase | Size | Owner |
|-------|------|-------|
| Schema design & helper lib | S (3 d) | Platform Eng |
| Write hooks (Task Master + Serena) | M (5 d) | Backend |
| Migration script & tests | S (2 d) | Dev Ops |
| CLI tooling | S (2 d) | Dev Tools |
| Documentation & rollout | S (1 d) | Tech Writer |

---

## 8️⃣ Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|-----------|
| SQLite locking in parallel writes | Medium | Use WAL mode, queue writes |
| Embedding model size on CI | Low | Cache model, allow env override |
| Backwards compatibility bugs | Medium | Keep markdown untouched, reversible migration |

---

## 9️⃣ Out of Scope
- Changing current markdown content structure.  
- Moving storage out of repo (object storage, S3, etc.).  
- Real-time sync between multiple repos.

---

## 🔚 Appendix
- Reference task archives: `archive-124.md` (OAuth example).  
- Prior analysis notes dated 2025-07-25.  
- Suggested helper-lib directory: `.serena/helpers/`. 

---

## 10️⃣ Additional Insights

### 10.1 Separation of Concerns
- Move all file-I/O into a dedicated helper (e.g., `serena_helper.memory`) to ensure the bridge only orchestrates calls to:
  - An index lookup (SQLite)
  - Semantic search APIs
  - "Get by ID" retrieval
- This approach makes the bridge thinner and easier to test, and prepares for future extensions (e.g., loading embeddings).

### 10.2 Leverage the New Index & Embeddings
- Instead of reading the entire markdown, have the bridge query the unified index (`archives` table) and fetch only the metadata.
- This reduces the overhead of parsing large markdown files and speeds up retrieval times.

### 10.3 API Helper Layer
- Ensure that both Taskmaster and Serena agents read & write through a single helper (`serena_helper.memory`) and never touch the file-system directly.
- This unified approach will streamline the integration and reduce the risk of inconsistencies between the two systems.

### 10.4 Direct SQLite Usage
- Implement the index lookup using SQLite from the start to ensure efficient and scalable data retrieval.
- This approach will leverage SQLite's capabilities for fast querying and data management, providing a robust foundation for the memory bridge. 