---
title: "Test Fixture Factorization (Sync/Async)"
task_id: "fixture-factorisation"
date: "2023-06-08"
type: "reflection"
status: "completed"
tags: ["testing", "pytest", "fixtures", "refactoring", "optimization"]
---

# Reflection — Test Fixture Factorization (Sync/Async)

## 📋 Task Overview
Eliminate all duplication of the `db_session` fixture in model unit tests while maintaining async factorization for integration/usecase tests.

## ✅ Key Successes
- Eliminated all duplication of sync session logic in model tests
- All tests passing (models, usecases, stores, integration, API)
- Clear structure established:
  - `tests/conftest.py` = async (integration, usecases...)
  - `tests/unit/model/conftest.py` = sync (pure models)
- Improved readability and maintainability: single point of modification for sync session management

## 🔍 Implementation Approach
1. Created a factorized sync fixture in `tests/unit/model/conftest.py`
2. Removed all local `db_session` fixtures in each model test file
3. Verified that all model tests properly inherit from the factorized fixture
4. Maintained the factorized async fixture in `tests/conftest.py` for all async tests

## ⚠️ Challenges & Solutions
| Challenge | Solution |
|-----------|----------|
| Pytest doesn't mix sync/async fixtures by scope | Carefully separated the usage contexts |
| Some tests still marked with `@pytest.mark.asyncio` or using `await` | Converted them to proper sync tests |
| Overlooked local fixture in `test_token_price_model.py` | Fixed at the end of the refactoring |

## 🎓 Lessons Learned
- Always factorize fixtures in a `conftest.py` at the most relevant scope (folder or root)
- Never duplicate fixtures across multiple test files - creates conflicts and unexpected behaviors
- Clearly distinguish sync/async needs in SQLAlchemy/FastAPI tests
- Verify import structure and presence of `__init__.py` to ensure fixture visibility

## 🚀 Future Improvements
- Document the fixture structure in the README for new contributors
- Add automated lint test to detect any local redefinition of already factorized fixtures
- Create test templates for each type (model, usecase, API) to avoid pattern errors

## 🔗 Related Files
- `tests/conftest.py`
- `tests/unit/model/conftest.py`
- Various model test files 