🎨🎨🎨 ENTERING CREATIVE PHASE: Architecture – JWKS Endpoint

## Component Description
A public, unauthenticated FastAPI endpoint (`/.well-known/jwks.json`) that exposes the active JWT public keys in RFC-compliant JWKS format so that external resource servers can validate tokens without manual key provisioning.

## Requirements & Constraints
1. Must conform to RFC 7517 & RFC 8037 (JWK / JWKSet).
2. Serve **only** public key material – no private key leakage.
3. High-throughput & low-latency (p99 < 20 ms under 500 rps).
4. Aggressive caching with explicit invalidation triggered by Task 112's key-rotation flow.
5. Must be horizontally scalable & stateless — no shared in-memory caches.
6. Traced, logged, and metered (Prometheus, audit events).
7. Covered by unit & integration tests; ≥ 90 % coverage for new code.
8. Fully documented in API & Auth guides.

## Architectural Options

### Option A – "DB-on-demand"
Each request queries the key-store (PostgreSQL) for active keys, converts them to JWKs, and returns the set.
- **Pros**: Simplest to implement; always up-to-date.
- **Cons**: DB RTT on every request; thundering-herd risk during traffic spikes; unnecessary load on DB; higher latency.

### Option B – "Redis-cached JWKS" (TTL + explicit bust)
On first request (or cache miss) server composes JWKS, stores JSON in Redis with 1-hour TTL. Subsequent requests serve cached blob. Task 112 publishes `jwks:invalidate` event post-rotation; a small subscriber or direct Redis `DEL` busts the cache immediately.
- **Pros**: Fast (Redis GET); minimal DB hits; instant invalidation; preserves statelessness.
- **Cons**: Requires Redis availability; slight complexity to wire invalidation.

### Option C – "Static file + CDN"
Rotation task serialises JWKS to a versioned file in S3 → CloudFront distributes. Endpoint simply redirects (302) to CDN URL.
- **Pros**: Ultra-scalable; leverages CDN caching; offloads traffic from API.
- **Cons**: Extra infrastructure; eventual-consistency delay (CDN invalidation); more DevOps overhead for small gain at current scale.

## Evaluation
| Criterion | A | B | C |
|-----------|---|---|---|
| Latency   | ⚠️ higher | ✅ low | ✅ very low |
| Complexity| ✅ simple | 🟡 moderate | ⚠️ high |
| Freshness | ✅ immediate | ✅ immediate | 🟡 CDN invalidation lag |
| Infra cost| ✅ none | 🟡 Redis already in stack | ⚠️ extra S3/CDN |
| Scalability| 🟡 DB-bound | ✅ Redis scales | ✅ CDN scales |

## Recommended Approach
**Option B – Redis-cached JWKS with explicit invalidation** offers the best balance of performance, freshness, and simplicity given Redis is already used for Celery & caching.

## Implementation Guidelines
1. **Schemas**: `backend/app/schemas/jwks.py`
   ```python
   class JWK(BaseModel):
       kty: Literal["RSA"]
       use: Literal["sig"]
       kid: str
       alg: Literal["RS256"]
       n: str  # base64url modulus
       e: str  # base64url exponent
   class JWKSet(BaseModel):
       keys: list[JWK]
   ```
2. **Key Formatting Utility**: `utils/jwt_keys.py -> public_keys_to_jwks()` converts SQLAlchemy `Key` rows → `JWKSet`.
3. **Endpoint**: `@router.get("/.well-known/jwks.json", response_model=JWKSet)`
   - Check Redis `JWKS_CACHE_KEY` → return if hit.
   - Else fetch keys, build JWKSet, cache JSON with TTL.
4. **Caching Layer**: Use `aioredis` wrapper in `core/redis.py` with `get_json/set_json` helpers.
5. **Invalidation**: In `tasks/jwt_rotation.py` after new key promoted → `redis.delete(JWKS_CACHE_KEY)` and emit audit `JWKS_CACHE_INVALIDATED`.
6. **Observability**: Add Prometheus `jwks_response_latency_seconds` & `jwks_requests_total`.
7. **Security Headers**: `Cache-Control: public, max-age=3600, must-revalidate`, `Content-Type: application/json`.
8. **Testing**:
   - Unit: key formatting edge-cases (multiple keys, missing parts).
   - Integration: `TestClient` hit endpoint → 200 JSON, proper keys; verify Redis set.
   - Cache bust test: mock invalidation → subsequent request fetches fresh.
9. **Docs**: Update `docs/api.md` + `docs/auth.md`; include curl example & cache semantics.

## Verification Checklist
- [ ] JWKS served with correct schema & headers
- [ ] Cache hit returns within <2 ms (local benchmark)
- [ ] Cache invalidated immediately after rotation task
- [ ] 100 % unit coverage for key formatting; ≥ 90 % overall new code
- [ ] Prometheus metrics exposed & scrape-tested
- [ ] Documentation merged & reviewed

🎨🎨🎨 EXITING CREATIVE PHASE 