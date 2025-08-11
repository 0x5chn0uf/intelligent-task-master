🎨🎨🎨 ENTERING CREATIVE PHASE: ARCHITECTURE DESIGN – AUTH TOKEN ENDPOINT

## Component Description
Implement the `/auth/token` endpoint responsible for authenticating users via the OAuth2 Password grant and issuing JWT access & refresh tokens. This component touches the API adapter layer (FastAPI route), the application service (`AuthService.authenticate`), persistence (refresh-token storage), and security utilities (`utils.jwt`).

## Requirements & Constraints
1. Support OAuth2 Password flow (`username`, `password` form fields).  
2. Issue short-lived access JWT (~15 min) + long-lived refresh JWT (~7 days).  
3. Tokens must include `jti`, `sub`, `iat`, `exp`; refresh contains `type='refresh'`.  
4. Access tokens are 100 % stateless. Refresh tokens must be revocable (DB‐persisted `jti`).  
5. Prevent user-enumeration & timing attacks (constant-time password compare, generic error).  
6. Rate-limit brute-force attempts (lockout or throttling).  
7. Must preserve ≥ 90 % backend coverage & pass Bandit/Safety scans.  
8. Fit hexagonal architecture: framework-agnostic services, adapters at edges.

## Options Exploration

### Option A – Stateless Refresh JWTs with Hashed `jti` in DB
• Access **and** refresh tokens are JWTs, both signed with same key.  
• Store only *hashed* refresh `jti` + metadata in DB for revocation.  
• Rotation on use (refresh endpoint later) – new pair on each refresh.

Pros:
- Simple: single JWT format; reuse `utils.jwt` for encode/decode.
- Self-contained payload (useful for distributed systems).
- Minimal DB storage (only hashed `jti`).

Cons:
- Larger refresh token size vs opaque string.
- Must ensure key rotation matches both token types.
- Slightly higher parsing cost when validating refresh tokens.

### Option B – Opaque Random Refresh Tokens (UUID) + JWT Access Token
• Access token is JWT; refresh token is random 128-bit string.  
• Store hashed refresh token in DB.  
• Refresh endpoint exchanges opaque token for new pair.

Pros:
- Shorter token length (good for cookies).  
- Standard practice in some frameworks; avoids parsing second JWT.

Cons:
- Two token formats increases complexity.  
- Requires extra cryptographic random generation util.  
- Less payload insight for debugging (no `sub` in token body).

### Option C – No Refresh Token (Access Token Only)
• Access token set to moderate life (2 hours).  
• User must re-login when expired.

Pros:
- Simplest implementation; no DB table or rotation logic.

Cons:
- Poor UX; users re-authenticate often.  
- Forces credential re-submission, increasing attack surface.  
- Hard to support stateless mobile apps.

## Comparative Analysis
| Criteria | Option A | Option B | Option C |
|----------|----------|----------|----------|
| UX (seamless sessions) | ✅ | ✅ | ❌ |
| Implementation effort | 🟡 | 🟡🟡 | 🟢 |
| Security (revocation, rotation) | ✅ | ✅ | 🟡 (shorter TTL) |
| Architectural simplicity | 🟡 | 🟡 | ✅ |
| Token size/transport | 🟡 | ✅ | ✅ |
| Future extensibility (SSO, mobile) | ✅ | 🟡 | ❌ |

*Legend: ✅ strong, 🟡 medium, ❌ weak*

## Recommended Approach
**Option A – Stateless Refresh JWTs stored via hashed `jti`**

Justification:
- Balances UX and security while keeping single-format tokens.  
- Plays well with future micro-services (self-describing tokens).  
- DB storage minimal yet enables revocation & rotation.  
- Existing `utils.jwt` can be extended without new crypto libs.

## Implementation Guidelines
1. **Schema** – Add `TokenResponse` with fields: `access_token`, `token_type`, `expires_in`, `refresh_token`.
2. **JWT Claims**  
   • Access: `type="access"`, `exp = now+15m`.  
   • Refresh: `type="refresh"`, `exp = now+7d`, `jti = uuid4()`.
3. **Database** – `refresh_tokens` table: `id (uuid pk)`, `user_id`, `jti_hash`, `expires_at`, `revoked`, `created_at` (indexed on `user_id`, `jti_hash`).
4. **Hashing** – Store `sha256(jti)`; never store raw token. Constant-time compare.
5. **Service Flow**  
   a. Fetch user by username/email.  
   b. Verify password (constant-time).  
   c. Create `access_token`, `refresh_token`.  
   d. Persist hashed `jti` & metadata.  
   e. Return `TokenResponse`.
6. **Error Handling** – Always return `400: "invalid credentials"` regardless of username/email mismatch.  
7. **Rate Limiting** – Use in-memory bucket (per IP + username) with threshold (e.g., 5 attempts / min).  
8. **Testing** – Property-based tests for claim correctness; integration test for full login flow.  
9. **Docs** – Update `auth_api.md` with sample request/response.
10. **Security Audits** – Bandit, Safety, detect-secrets; ensure `JWT_SECRET_KEY` present in CI.

## Verification Checkpoint (2025-06-18)
- [x] Endpoint returns valid `TokenResponse` with both tokens.  
- [x] Access token decodes & passes `get_current_user`.  
- [x] Refresh token `jti` exists (hashed) in DB.  
- [ ] All tests pass; **global** coverage is **~64 %** due to legacy modules (*auth* modules ≥ 90 %). Follow-up task opened to raise overall coverage or adjust threshold.  
- [x] Bandit & Safety scans clean.  
- [x] Rate-limit middleware triggers after N failures (integration test green).

🎨🎨🎨 EXITING CREATIVE PHASE 