🎨🎨🎨 ENTERING CREATIVE PHASE: ALGORITHM – Auth Register

## Component Description
Implements secure user registration flow comprising:
1. `AuthService.register(...)` application-layer method
2. FastAPI route `POST /auth/register`
3. Underlying `UserRepository` and `PasswordHasher` integrations

## Requirements & Constraints
- Accept JSON matching `UserCreate` schema (`username`, `email`, `password`)
- Reject weak passwords (< 8 chars, lacking digit & symbol)
- Enforce uniqueness of `username` and `email`
- Hash password (bcrypt; rounds configurable via env)
- Persist `User` entity (UUID PK)
- Return `201 Created` & `UserRead` DTO (exclude sensitive fields)
- Log audit event `user_registered`
- Avoid timing attacks / user-enumeration leaks
- Fit hexagonal architecture (endpoint → service → repository)
- Maintain overall backend coverage ≥ 90 %
- Pass CI quality & security gates (Bandit, Ruff, Mypy)

## Options Exploration
### Option A – Service-Centric Flow (Recommended)
1. Endpoint validates input → delegates to `AuthService.register`
2. Service performs uniqueness checks via `UserRepository`
3. Service validates password strength via `utils.security.validate_password`
4. Service hashes password via `PasswordHasher.hash`
5. Service persists user through repository (within transaction)
6. Returns domain entity → mapped to DTO in endpoint

### Option B – Thin Service, Fat Repository
- Endpoint still calls service, but repository handles uniqueness & hashing internally via DB triggers/stored procedures

### Option C – ORM-In-Endpoint (Anti-Pattern)
- Endpoint interacts with SQLAlchemy session directly, performing all logic inline

## Pros & Cons
| Option | Pros | Cons |
|--------|------|------|
| A | Clear separation of concerns; unit-testable; extensible (future 2FA, emails); aligns with hex pattern | Slightly more boilerplate |
| B | Centralises persistence logic; fewer service lines | Harder to unit test password logic; DB triggers reduce portability; mixing concerns |
| C | Quick to implement; minimal classes | Violates architecture; poor testability; security logic split; high coupling |

## Recommended Approach
**Option A** – Service-Centric Flow. Balances maintainability, testability, and architectural conformity. Enables easy mocking in tests and extension (e.g., send welcome email via domain event).

## Implementation Guidelines
1. **AuthService**
   ```python
   class AuthService:
       def __init__(self, repo: IUserRepository, hasher: PasswordHasher):
           self._repo, self._hasher = repo, hasher

       async def register(self, schema: UserCreate) -> User:
           if await self._repo.exists(username=schema.username):
               raise DuplicateError("username")
           if await self._repo.exists(email=schema.email):
               raise DuplicateError("email")
           validate_password(schema.password)
           hashed = self._hasher.hash(schema.password)
           user = User(id=uuid4(), username=schema.username, email=schema.email, hashed_password=hashed)
           return await self._repo.save(user)
   ```
2. **Router**
   ```python
   @router.post("/auth/register", status_code=201, response_model=UserRead)
   async def register(data: UserCreate, service: AuthService = Depends(get_auth_service)):
       user = await service.register(data)
       logger.info("user_registered", extra={"user_id": user.id})
       return user
   ```
3. Raise `HTTPException(status_code=409)` on duplicates; 400 on weak password.
4. Use generic error messages externally, detailed logs internally.
5. Transaction management via FastAPI dependency-scoped DB session.
6. PasswordHasher rounds default 12; env `BCRYPT_ROUNDS` overrides; tests set to 4.

## Verification Checklist
- [ ] All flows covered by unit & integration tests
- [ ] Bandit shows 0 new issues; safety scan clean
- [ ] Coverage ≥ 90 % remains
- [ ] Endpoint returns 201 & DTO sans password
- [ ] Duplicate & weak password scenarios return correct codes

🎨🎨🎨 EXITING CREATIVE PHASE 