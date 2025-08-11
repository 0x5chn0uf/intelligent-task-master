# 🎨🎨🎨 ENTERING CREATIVE PHASE: ALGORITHM – PasswordHasher

## Component Description
`PasswordHasher` is a backend utility responsible for hashing plaintext passwords and verifying provided passwords against stored hashes. It must offer secure, configurable, and future-proof password protection while remaining fast enough for CI test suites.

## Requirements & Constraints
- **Security**: Use an industry-accepted, strong KDF (bcrypt or Argon2). Configurable work factor.
- **Configurability**: Rounds/cost factor pulled from environment settings with sane defaults (prod ≥ 12, test 4–6).
- **Upgrade Path**: Ability to migrate algorithm or cost factor without breaking existing hashes.
- **Ease of Use**: Two methods (`hash_password`, `verify_password`).
- **Performance in CI**: Hashing < 50 ms with lowered rounds.
- **Compliance**: ≥ 90 % test coverage. Bandit, Ruff, MyPy clean.

## Options Exploration
### Option 1 – Passlib + bcrypt (CryptContext)
Pros:
- Mature, battle-tested implementation.
- Handles salt generation & versioning automatically.
- Built-in `auto_update=True` to re-hash weak hashes.
- Simple API; supports Argon2, PBKDF2 if needed.
Cons:
- External dependency (`passlib[bcrypt]`).
- Pure-Python bcrypt fallback slower if C-ext missing (mitigated with wheel installs).

### Option 2 – Direct `bcrypt` library wrapper
Pros:
- Fewer abstraction layers.
- Slightly smaller dependency footprint.
Cons:
- Manual salt management & version upgrades.
- No transparent auto-update.
- Harder migration to Argon2.

### Option 3 – Argon2 via `argon2-cffi`
Pros:
- More modern algorithm; memory-hard.
- Passlib also supports Argon2.
Cons:
- Heavier CPU/RAM usage; slower.
- Browser ecosystem & some hosting providers still lack native modules.
- Overkill for initial release; bcrypt accepted & audited.

## Comparative Analysis
| Criterion | Option 1 – Passlib+bcrypt | Option 2 – raw bcrypt | Option 3 – Argon2 |
|-----------|--------------------------|-----------------------|--------------------|
| Security | ✅ Strong; OWASP approved | ✅ Strong; manual tune | 🟢 Strongest |
| Migration Ease | ✅ Auto-update & multi-alg | 🔴 Manual | 🟢 Built-in if starting Argon2 |
| Implementation Effort | ✅ Low | 🟠 Medium | 🟠 Medium |
| Performance (prod) | 🟠 Adequate | 🟢 Slightly faster | 🔴 Slower |
| Performance (tests) | ✅ Tunable rounds | 🟢 Tunable | 🔴 Still heavy |
| Library Footprint | 🟠 Extra dep | 🟢 Minimal | 🔴 Larger + C libs |

## Recommended Approach
**Select Option 1 – Passlib with bcrypt**.
Rationale:
- Balances security, configurability, and developer velocity.
- Provides automatic deprecated-hash detection (`needs_update`) enabling seamless cost-factor upgrades.
- Simple integration with hexagonal architecture; easy future migration to Argon2 via Passlib.

## Implementation Guidelines
1. **Settings**: Add `BCRYPT_ROUNDS` integer env var (default 12, min 4 for tests). Expose through `Settings.security.bcrypt_rounds`.
2. **Utility Class** (`PasswordHasher`):
   ```python
   from passlib.context import CryptContext

   _context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=settings.security.bcrypt_rounds)

   class PasswordHasher:
       """Thin wrapper around Passlib CryptContext for hashing and verifying passwords."""

       @staticmethod
       def hash_password(plain: str) -> str:
           return _context.hash(plain)

       @staticmethod
       def verify_password(plain: str, hashed: str) -> bool:
           valid, needs_update = _context.verify_and_update(plain, hashed)
           if needs_update:
               # re-hash & store via repository when verify is called in login flow
               UserRepository.update_password_hash(user_id, needs_update)
           return valid
   ```
3. **Dependency Injection**: Provide `get_password_hasher()` FastAPI dependency for use in services/tests.
4. **Testing**:
   - Unit tests with known vectors ("secret" → hash → verify True; wrong pwd → False).
   - Hypothesis fuzz testing for random printable passwords.
   - Benchmark test ensuring hashing time under threshold with test rounds.
5. **CI Adjustments**: Export `BCRYPT_ROUNDS=4` in test workflow; document in README.
6. **Migration**: On future cost increase, set `BCRYPT_ROUNDS` higher; existing hashes flagged by `needs_update` & re-hashed post-login.

## Verification Checkpoint
- [ ] Passlib & bcrypt wheel installs correctly on CI & prod.
- [ ] `PasswordHasher` methods behave as specified; test coverage ≥ 95 %.
- [ ] Login/register flows integrate utility without breaking existing tests.
- [ ] Performance guard passes (<50 ms per hash in CI).

## Exit Criteria
Once all guidelines implemented, tests pass, and verification items checked, exit creative phase and mark Subtask 4.6 as **COMPLETED** in Task Master.

# 🎨🎨🎨 EXITING CREATIVE PHASE 