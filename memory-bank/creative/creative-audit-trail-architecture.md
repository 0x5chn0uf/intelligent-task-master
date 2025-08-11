# 🎨🎨🎨 ENTERING CREATIVE PHASE: ARCHITECTURE DESIGN 🎨🎨🎨

**Focus**: Audit Trail System Architecture
**Objective**: Design the database schema and logging patterns for comprehensive audit trail functionality
**Requirements**: Log all changes to wallets, transactions, and users with who/when/what data

---

## 1️⃣ PROBLEM
**Description**: Design an audit trail system architecture that can efficiently capture, store, and retrieve detailed change logs for all critical entities in the system.

**Requirements**:
- Capture all CRUD operations on wallets, transactions, and users
- Store who performed the action, when it happened, and what changed
- Support efficient querying with filters (entity type, user, date range)
- Ensure sensitive data is masked/omitted from logs
- Maintain performance under high transaction volume
- Support pagination and sorting for audit log retrieval

**Constraints**:
- Must integrate with existing FastAPI hexagonal architecture
- Must work with PostgreSQL database
- Must not significantly impact existing API performance
- Must support real-time logging (not batch processing)

---

## 2️⃣ OPTIONS

**Option A**: Single Audit Logs Table - One table for all audit entries with JSONB changes field
**Option B**: Separate Audit Tables - Dedicated audit tables for each entity type (wallet_audit_logs, transaction_audit_logs, user_audit_logs)
**Option C**: Event Sourcing Pattern - Store all changes as events with separate read models
**Option D**: Hybrid Approach - Single table with entity-specific JSONB schemas and dedicated indexes

---

## 3️⃣ ANALYSIS

| Criterion | Single Table | Separate Tables | Event Sourcing | Hybrid |
|-----------|--------------|-----------------|----------------|---------|
| **Performance** | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Complexity** | ⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Maintainability** | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ |
| **Query Efficiency** | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Storage Efficiency** | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ |
| **Integration Effort** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ |

**Key Insights**:
- Single table approach is simplest but may have query performance issues at scale
- Separate tables provide good query performance but increase complexity and storage overhead
- Event sourcing is most complex but provides complete audit trail and replay capabilities
- Hybrid approach balances performance, complexity, and flexibility best

---

## 4️⃣ DECISION

**Selected**: Option D: Hybrid Approach with Single Table + Entity-Specific JSONB Schemas

**Rationale**: 
- Provides excellent query performance through targeted indexing
- Maintains reasonable complexity while offering flexibility
- Allows for entity-specific audit schemas without table proliferation
- Scales well with PostgreSQL's JSONB capabilities
- Integrates cleanly with existing hexagonal architecture

---

## 5️⃣ IMPLEMENTATION NOTES

### Database Schema Design
```sql
CREATE TABLE audit_logs (
    id BIGSERIAL PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL,  -- 'wallet', 'transaction', 'user'
    entity_id UUID NOT NULL,
    operation VARCHAR(20) NOT NULL,     -- 'create', 'update', 'delete'
    user_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    changes JSONB NOT NULL,             -- Entity-specific change data
    metadata JSONB DEFAULT '{}'         -- Additional context (IP, user agent, etc.)
);

-- Indexes for efficient querying
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp);
CREATE INDEX idx_audit_logs_operation ON audit_logs(operation);
CREATE INDEX idx_audit_logs_changes_gin ON audit_logs USING GIN(changes);
```

### Component Architecture
```mermaid
graph TD
    subgraph "API Layer"
        API[FastAPI Endpoints]
        Middleware[Audit Middleware]
    end
    
    subgraph "Application Layer"
        Services[Business Services]
        AuditService[Audit Service]
    end
    
    subgraph "Infrastructure Layer"
        Repositories[Repositories]
        AuditRepo[Audit Repository]
        DB[(PostgreSQL)]
    end
    
    API --> Middleware
    Middleware --> Services
    Services --> AuditService
    AuditService --> AuditRepo
    AuditRepo --> DB
```

### Integration Points
- **Middleware Integration**: FastAPI middleware to capture request context and user identity
- **Service Layer Hooks**: Audit service called from existing CRUD operations
- **Repository Pattern**: Audit repository for data access with proper abstraction
- **Event-Driven**: Optional event emission for external systems (monitoring, analytics)

### Security Considerations
- **Data Masking**: Sensitive fields (passwords, private keys) masked before logging
- **Access Control**: Audit logs only accessible to authorized users with proper RBAC
- **Data Retention**: Configurable retention policies for audit log cleanup
- **Encryption**: Audit logs encrypted at rest for compliance requirements

---

## 🎨 CREATIVE CHECKPOINT: Architecture Design Complete

**Progress**: ✅ Architecture design finalized
**Decisions**: Hybrid single-table approach with JSONB schemas
**Next Steps**: Proceed to Algorithm Design phase for query optimization and pagination strategies

---

🎨🎨🎨 EXITING CREATIVE PHASE: ARCHITECTURE DESIGN 🎨🎨🎨 