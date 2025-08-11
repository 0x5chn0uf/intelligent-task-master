🎨🎨🎨 ENTERING CREATIVE PHASE: ARCHITECTURE – OAuth2 Password Flow & JWT System

## Component Description
Design the authentication backbone for the trading-bot platform that issues, validates and refreshes JWT access tokens via FastAPI's OAuth2 Password flow. This component underpins secure user sessions and protects all future private endpoints.

## Requirements & Constraints
1. **Security** – Strong cryptographic signing (HS256 or RS256) with short-lived access tokens (15 min) and longer refresh tokens (7 days).
2. **Simplicity** – Minimal third-party dependencies; must integrate cleanly with existing hexagonal architecture.
3. **Scalability** – Stateless validation where possible to support horizontal scaling.
4. **Extensibility** – Ready for future features: token rotation, blacklist/whitelist, role claims, social login strategies.
5. **Compliance** – Follow OWASP, JWT best-practices, and project Security Guidelines (memory-bank/techContext.md).
6. **Testing** – ≥ 90 % coverage, property-based tests, CI security scans.

## Architecture Options
### Option A – **HS256 Symmetric Tokens (Stateless)**
• Single secret key in `.env` used to sign/verify tokens via `python-jose`.  
• Stateless validation in `get_current_user`.  
• Refresh tokens also HS256, stored in secure HttpOnly cookie.

### Option B – **RS256 Asymmetric Tokens (Public Key Verify)**
• Private key signs, public key verifies; allows key distribution without sharing secret.  
• Public key can be served at `/.well-known/jwks.json` for future micro-services.  
• Requires key-pair management & rotation process.

### Option C – **Opaque Session Tokens + Redis Store**
• Issue random UUID access tokens stored in Redis (value = user + expiry).  
• No JWT libraries; verification is DB/Redis lookup.  
• Simplifies revocation but adds network hop & stateful dependency.

## Pros & Cons Analysis
| Option | Pros | Cons |
|--------|------|------|
| HS256  | Simple, fast, one secret; stateless scaling; widely supported. | Secret sharing across services/CI; rotation requires downtime; leakage impact high. |
| RS256  | Public verify keeps secret limited; smooth key rotation (kid); micro-service ready. | Slightly slower; private key management complexity; larger token size. |
| Opaque | Easy revocation; no JWT attacks; small token size. | Requires Redis; stateful (hurts horizontal scaling); extra latency; implementation work. |

## Recommended Approach
🏆 **Option B – RS256 Asymmetric JWTs**

Justification:
- Future-proof for micro-services and external integrations (public key verification).  
- Secret (private key) confined to auth service; verification only needs public key, reducing blast radius.  
- Key rotation achievable via `kid` header without downtime.  
- Slight performance cost negligible versus security and scalability gains.

## Implementation Guidelines
1. **Configuration** – Store `JWT_PRIVATE_KEY_PATH`, `JWT_PUBLIC_KEY_PATH`, `JWT_ALGORITHM=RS256`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `REFRESH_TOKEN_EXPIRE_DAYS` in settings.
2. **Key Loading** – Load keys at startup; raise clear error if missing.
3. **Creation** – `create_access_token(data, expires_delta)` adds `sub`, `iat`, `exp`, `jti`, `kid`.
4. **Refresh** – Issue refresh tokens with separate `scope="refresh"` claim; validate in dedicated endpoint (Subtask 4.8).
5. **Dependency** – `oauth2_scheme` extracts bearer token; `get_current_user` decodes token, verifies claims, fetches user.
6. **Revocation Hook** – Emit event with `jti` claim; future blacklist service can subscribe.
7. **Error Handling** – Return RFC 6750 compliant 401/403 responses with `WWW-Authenticate` header.
8. **Tests** – Property-based round-trip tests, expirations, bad signature, wrong algorithm, etc.
9. **Docs** – Update OpenAPI security scheme & provide sample `curl` flows.

## Verification Checkpoint
- [ ] Keys load & tokens issue/verify in dev environment.
- [ ] Unit & integration tests pass (≥ 90 % coverage).  
- [ ] Bandit, Safety, detect-secrets scans clean.  
- [ ] `/users/me` protected endpoint returns 401/200 as expected.  
- [ ] Documentation reflects architecture & usage.

🎨🎨🎨 EXITING CREATIVE PHASE 