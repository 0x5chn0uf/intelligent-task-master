🎨🎨🎨 ENTERING CREATIVE PHASE: ARCHITECTURE DESIGN – Credential Verification (AuthService.authenticate)

## Component Description
`AuthService.authenticate` is the core business operation that validates user credentials and issues tokens. It must remain domain-centric (framework-agnostic) while orchestrating utilities (PasswordHasher, JWT helpers) and repositories (User, RefreshToken). The design should maximise security (constant-time checks), maintainability, and testability.

## Requirements & Constraints
1. Constant-time password verification to prevent timing attacks.
2. Generic error responses to avoid user-enumeration while preserving audit logs.
3. Support both username *or* email lookup (case-insensitive).
4. Support account inactivity / disabled flag.
5. Generate access + refresh JWTs and persist refresh token JTI atomically.
6. Decouple infrastructure concerns via repository/utility injection for unit tests.
7. Preserve ≥ 90 % coverage, property-based tests, and CI security gates.

## Architecture Options

### Option A – **Service-oriented procedural flow**
1. Fetch user via `UserRepository.get_by_identity(identity)`.
2. `PasswordHasher.verify_password` (constant-time) → bool.
3. Branch on `is_active`.
4. Use `jwt.create_access_token` & `jwt.create_refresh_token`.
5. Persist refresh token via `RefreshTokenRepository.create` in same transaction.
6. Return `TokenPair` DTO.

**Pros**
• Straightforward; low cognitive load.  
• Easy to test with mocks.  
• No extra abstractions.

**Cons**
• Single large function may grow with extra checks (MFA, lockout).  
• Harder to extend for alternative credential methods (OAuth, SSO).

### Option B – **Strategy pattern for credential verification**
1. Introduce `CredentialVerifier` interface with `verify(credentials) -> User`.
2. `PasswordVerifier` implements username/email + bcrypt flow.
3. `AuthService.authenticate` delegates to injected verifier; creates tokens.

**Pros**
• Extensible: add `OAuthVerifier`, `TOTPVerifier` without touching service.  
• Cleaner separation between verification and token logic.

**Cons**
• Extra indirection; YAGNI for current password-only scope.  
• Slightly more boilerplate, more classes to maintain.

### Option C – **Domain event-driven authentication**
1. Authentication attempt raises `AuthAttempt` event with context (success/fail).
2. Handlers generate tokens, persist refresh tokens, emit audit logs.

**Pros**
• Highly decoupled; observability through events.  
• Easy to plug analytics, lockout, or notifications.

**Cons**
• Over-engineered for simple password flow.  
• Requires event bus infrastructure and increases latency.

## Analysis & Recommendation
Given current scope (single password flow, minimal complexity), **Option A** provides sufficient clarity and fastest implementation while meeting all security requirements. **Option B** is attractive for future extensibility but premature. **Option C** is unnecessary overhead.

### Selected Approach: **Option A – Service-oriented procedural flow**

## Implementation Guidelines
1. **Repository look-up**: implement `UserRepository.get_by_identity(identity: str)` normalising to lowercase; return `None` if not found.
2. **Constant-time verification**: always call `PasswordHasher.verify_password` even when user not found to equalise timing.
3. **Error handling**: raise `InvalidCredentialsError` on mismatch / unknown user; raise `InactiveUserError` if `user.is_active is False`.
4. **Atomic token issuance**: open DB transaction – persist refresh token first; on success generate and return access token.
5. **Audit logging**: structured logger (`logger.info|warning`) with event name, user_id, ip, success flag; avoid logging passwords.
6. **Test injection**: accept `user_repo`, `refresh_repo`, `password_hasher`, `jwt_helper` as constructor deps for pure unit tests.
7. **Security headers**: none needed at service layer; API endpoint already enforces HTTPS & OAuth2.

## Verification Checklist
- [ ] Procedural flow implemented with constant-time verification.
- [ ] All error conditions raise domain exceptions.
- [ ] Audit log lines emitted in both success & failure paths.
- [ ] Unit + property tests covering happy & edge cases.
- [ ] Integration tests via `/auth/token` endpoint.
- [ ] Coverage ≥ 90 % on `auth_service.py`.

🎨🎨🎨 EXITING CREATIVE PHASE 