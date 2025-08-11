🎨🎨🎨 ENTERING CREATIVE PHASE: ARCHITECTURE DESIGN

# Component: Global Error Handling & Structured Logging for Auth Failures

## Component Description
A centralised error-handling layer and structured logging system for authentication and security-related endpoints. It must convert all framework/validation/domain exceptions into consistent JSON error responses and emit security-grade, correlation-ID enriched audit logs.

## Requirements & Constraints
- MUST return generic, non-leaky error messages with machine-readable `code` field.
- MUST attach a request-scoped `trace_id` UUID to every response and log.
- MUST integrate with existing `AuthService` and FastAPI routers without large refactor.
- MUST support async context and propagate context across tasks.
- SHOULD use `structlog` JSON renderer (precedent from Task 2).
- SHOULD allow future SIEM ingestion (ELK/Splunk) and Metrics.
- SHOULD not degrade request latency by >1 ms in baseline load-test.
- MUST achieve ≥ 90 % unit-test coverage.

## Architecture Options

### Option A – FastAPI Exception Handlers + Structlog Middleware
1. Add correlation-ID middleware generating UUID4 and storing in `request.state`.
2. Register global `ValidationError`, `HTTPException`, and generic `Exception` handlers; map to `ErrorResponse` schema.
3. Configure `structlog` with contextvars processor; middleware injects `trace_id` and request metadata.
4. `AuthService` emits `audit.log(event="AUTH_FAILURE", …)` which reuses structlog.

### Option B – Starlette BaseHTTPMiddleware Wrapper
1. Single middleware catches all exceptions, builds JSON response, and logs.
2. Correlation ID generated in same middleware.
3. Structured log via `json.dumps` custom formatter (no external lib).

### Option C – External ASGI Toolkit (e.g., `sentry_sdk` integration)
1. Use Sentry's ASGI integration for error capture & correlation.
2. Custom FastAPI handlers translate Sentry event IDs into `trace_id`.
3. Logging left to Sentry; minimal structlog setup.

## Pros & Cons Analysis
| Criterion | Option A | Option B | Option C |
|-----------|----------|----------|----------|
| **Implementation Effort** | Moderate – uses idiomatic FastAPI patterns | Low-moderate | Low (integration), but customisation high |
| **Performance** | Very good (native handlers, minimal overhead) | Slight overhead – middleware processes every request twice | External network cost for Sentry, higher latency |
| **Flexibility** | High – easy to extend per-exception handlers | Medium – single blob harder to tweak | Tied to Sentry's pipeline |
| **Testability** | High – handlers unit-test friendly | High | Medium – external dependency |
| **Security / Data Residency** | Local logs stay on server | Local | External SaaS (may violate compliance) |
| **Dependency Footprint** | Adds `structlog` (already precedent) | None extra | Adds `sentry_sdk` |

## Recommended Approach
**Option A – FastAPI Exception Handlers with Structlog**
Chosen for its balance of performance, testability, and compliance. Keeps all log data on-prem while leveraging proven patterns and previous project experience with `structlog`.

## Implementation Guidelines
1. **Correlation-ID Middleware** (`core/middleware.py`)
   - Generate `uuid.uuid4()`; set `request.state.trace_id` & `structlog.contextvars.bind_contextvars(trace_id=…)`.
2. **Structured Logging Setup** (`core/logging.py`)
   - Configure `structlog.processors.JSONRenderer()`; include timestamp, level, trace_id, path, method.
3. **Global Exception Handlers** (`core/error_handling.py`)
   - `validation_exception_handler`, `http_exception_handler`, `generic_exception_handler`.
   - Return `ErrorResponse(detail, code, trace_id)`; map typical auth errors to `AUTH_FAILURE`, `INACTIVE_ACCOUNT`, `BAD_TOKEN` codes.
4. **Audit Log Helper** (`utils/logging.py`)
   - `audit(event, user_id=None, **meta)` binds event type then logs at INFO.
5. **Register Components** in `main.py`.
6. **Tests**
   - Unit: handler returns expected JSON; trace ID UUID regex; structlog captured.
   - Integration: failed `/auth/token` returns 401 JSON; log contains `AUTH_FAILURE` and matching trace_id.
7. **Docs & CI**
   - Update `docs/auth_api.md`; add CI grep ensuring no raw traceback in responses.

## Verification Checkpoint
- [ ] Middleware attaches trace_id to response header and body.
- [ ] All auth failure paths emit `AUTH_FAILURE` audit log.
- [ ] End-to-end test passes with 401 JSON & log correlation.
- [ ] No plaintext traceback found in regression suite.

🎨🎨🎨 EXITING CREATIVE PHASE 