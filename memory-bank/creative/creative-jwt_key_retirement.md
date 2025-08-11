🎨🎨🎨 ENTERING CREATIVE PHASE: ARCHITECTURE DESIGN – JWT KEY RETIREMENT SCHEDULER

## 1. Component Description
Automated background service responsible for retiring expired JWT signing keys, promoting the next active key, and keeping the key-set in a healthy state without manual intervention. Lives in the infrastructure layer (Celery task) but touches security utilities, Redis locking, and metrics.

## 2. Requirements & Constraints
1. Trigger every 5 minutes (configurable CRON).
2. **Exactly-once** execution across N workers (distributed lock).
3. Safe key promotion: new key becomes *active* before old key deletion.
4. Old keys remain available **until** grace-period expiry (`retire_at`).
5. Emit structured audit logs & Prometheus counters.
6. Never expose private key material in memory longer than necessary.
7. Rollback on failure → keep previous key-set intact.
8. ≥ 95 % unit-test coverage, no drop in project coverage.
9. Compatible with future JWKS endpoint & SIEM dashboards.

## 3. Options Analysis
### Option A – "Celery-beat + Redis Mutex"  *(Baseline)*
Architecture:
• Celery Beat fires task every 5 min.  
• Worker acquires Redis mutex (`SETNX key ttl`).  
• Runs promotion/retirement logic in Python.  
• Updates in-memory key cache + persists to settings store.  
• Emits audit + metrics.

Pros:
• Straight-forward; reuses existing Redis lock helper.  
• Low latency (<50 ms) & few moving parts.  
• Easy to unit-test with Celery eager mode.  
• Aligns with backup scheduler pattern (Task 8) → shared ops knowledge.

Cons:
• Requires Redis availability; task becomes no-op if Redis down.  
• Celery Beat single-point-of-failure (but workers can act as beat in HA).

---
### Option B – "PostgreSQL Advisory Lock + Cronjob"
• Linux cron triggers a Python CLI every 5 min inside container.  
• Script acquires PG advisory lock to ensure exclusivity.  
• Executes rotation SQL in DB and updates config table.

Pros:
• No Redis dependency.  
• Locks survive worker restarts; DB is already replicated.

Cons:
• Introduces new management surface (cron).  
• Requires DB migrations for config table.  
• Containers may drift vs application clock, harder to trace.

---
### Option C – "Leader-Election via Celery Beat Redundancy"
• Multiple Celery Beats run; first one wins leadership using etcd.  
• Leader handles all rotations.

Pros:
• Removes single beat SPOF.

Cons:
• Adds etcd dependency; over-engineering for current scale.

## 4. Evaluation
Criteria: Simplicity, Reliability, Operational Overhead, Consistency with existing stack.
| Criterion | A (Redis Mutex) | B (PG Lock + Cron) | C (Leader-Election) |
|-----------|-----------------|--------------------|---------------------|
| Simplicity | **High** | Medium | Low |
| New Deps   | None | None | **etcd** |
| Consistency| **High** (mirrors Task 8) | Medium | Low |
| HA / SPOF  | Medium (Beat HA possible) | Medium | Medium |
| Testability| **High** | Medium | Low |
| Dev Effort | **Low** | Medium | High |

## 5. Recommended Approach → **Option A: Celery-Beat + Redis Mutex**
Rationale: Aligns with existing patterns, no new infra, quickest path to value, easy to evolve (can swap lock backend later).

## 6. Implementation Guidelines
1. **Settings**  
   ```python
   class SecuritySettings(BaseSettings):
       JWT_ROTATION_SCHEDULE_CRON: str = "*/5 * * * *"
       JWT_ROTATION_LOCK_TTL_SEC: int = 600  # 10 min
   ```
2. **Lock Acquisition** – reuse `acquire_redis_lock("jwt_key_rotation", ttl)`; return early if lock not acquired.
3. **Helper API** – `promote_and_retire_keys(now: datetime) -> dict` returns `{promoted: kid, retired: [kid1,…]}`.
4. **Atomic Promotion Sequence**  
   a. Load key-set (settings / cache).  
   b. Identify keys with `retire_at <= now`.  
   c. If `NEXT_JWT_KID` exists & `ACTIVE_JWT_KID` is retiring → promote by swapping fields **before** deletion.  
   d. Remove key objects & zeroise private bytes.  
   e. Update in-memory cache & emit audit.
5. **Audit Events**  
   * `JWT_KEY_PROMOTED` – fields: `old_kid`, `new_kid`, `trace_id`.  
   * `JWT_KEY_RETIRED`  – fields: `kid`, `retired_at`, `trace_id`.
6. **Metrics** – increment counters, gauge current key count.
7. **Error Handling** – wrap in `try/except`; on error:
   • emit `JWT_ROTATION_ERROR`;  
   • re-raise for Celery retry (back-off).
8. **Tests**  
   • Unit: property-based with Hypothesis times & key-sets.  
   • Integration: simulate two workers; assert exactly-once behaviour via Redis lock.
9. **Observability** – expose logs in Kibana dashboard; alert on consecutive failures.

## 7. Verification Check-List
☐ Audit log events fire with correct schema & no private key leakage.  
☐ Prometheus metrics reflect key counts & rotations.  
☐ Integration tests prove no double-rotation under concurrent workers.  
☐ STF shows constant-time behaviour preserved.  
☐ Coverage ≥ 95 % for new modules; project ≥ 90 %.

🎨🎨🎨 EXITING CREATIVE PHASE 