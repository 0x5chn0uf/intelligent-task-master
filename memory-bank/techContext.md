# Tech Context

_Last updated: 2025-07-23_

## 1. Tech Stack Overview

### Backend
- **Language & Framework:** Python 3.12 – FastAPI 0.115 (async, type-safe REST)
- **Architecture:** Hexagonal (Ports & Adapters). Domain layer is framework-agnostic; FastAPI lives in Adapter layer.
- **Task Queue:** Celery + Redis (snapshot aggregation, scheduled jobs)
- **Database:** PostgreSQL 15 (SQLAlchemy ORM & Alembic for migrations)
- **Blockchain Access:** Alchemy Web3 endpoint, optional Etherscan fallback

### Frontend
- **Language & Framework:** TypeScript – React **19**
- **State/Data:** **Redux Toolkit** (global UI state) + React Query (server-state)
- **Charting:** **Chart.js 4**, `react-chartjs-2` 5, D3.js 7 (time-series) – see Task 127
- **UI Kit:** Material-UI **v7** with token-driven theme system (Task 70.x)
- **E2E:** Cypress (desktop & mobile viewport matrices)

### DevOps & CI/CD
- GitHub Actions workflow: security ➜ quality ➜ tests ➜ deploy
- Dockerised services; Buildx multi-arch images
- Coverage gates: ≥ 90 % backend, ≥ 75 % frontend

## 2. Core Libraries & Utilities

| Area | Library | Purpose |
|------|---------|---------|
| Security | **passlib[bcrypt]** | Password hashing (configurable rounds; 12 prod / 4 CI) |
| Security | **python-jose[cryptography]** | JWT issuance & verification (OAuth2 Password flow) |
| Validation | **Pydantic v2** | Strict request/response schemas, Union types, discriminated unions |
| Async Utils | **AsyncExitStack** | Deterministic teardown in tests |
| Data | **TA-Lib** | Technical indicators (FVG, BOS, etc.) |
| API | **Ethers.js** (frontend) / **Web3.py** (backend) | Wallet & contract interactions |
| Market Data | **CoinGecko API** | Real-time token prices |

## 3. Recent Decisions & Changes (🆕)

| Date | Area | Decision / Change |
|------|------|-------------------|
| 2025-06-15 | Frontend | Adopted **Recharts** for all time-series charts (Performance Timeline) |
| 2025-06-16 | Backend | Introduced OAuth2 PasswordBearer with **JWT** authentication; `/auth/register`, `/auth/token`, `/users/me` endpoints |
| 2025-06-17 | Security | Centralised **PasswordHasher** utility wrapping bcrypt; rounds set via `BCRYPT_ROUNDS` env var |
| 2025-06-17 | Quality | Upgraded to **Pydantic v2** & replaced `Any` response models with strict **Union** types |
| 2025-06-17 | Testing | Added Hypothesis property-based tests; backend coverage 94 % |
| 2025-06-18 | Architecture | Snapshot aggregation logic extracted into `SnapshotAggregationService`; Celery task delegates to service |
| 2025-07-22 | Frontend | Upgraded to **React 19** and **Material-UI v7**; integrated token-driven theme |
| 2025-07-22 | Full-Stack | Implemented **User Profile Management** (Task 126) incl. secure file uploads |
| 2025-07-23 | Security | Completed **Profile Mgmt**; introduced multi-step account deletion, password strength validation |
| 2025-07-23 | Infrastructure | Added comprehensive logging & audit for profile flows; upgraded charting libs |

## 4. Integration Constraints
- **Wallets:** MetaMask, Coinbase Wallet, Ledger (via WalletConnect v2)
- **DeFi Protocols:** Aave, Uniswap, Compound, SushiSwap – adapter pattern ensures pluggability
- **API Rate-Limits:** Alchemy standard tier (30 RPS); internal caching layer mitigates
- **HTTP Security:** HTTPS enforced; HSTS, CSP, secure headers via FastAPI middleware

## 5. Security Posture
- **Password Hashing:** bcrypt, rounds configurable, auto-upgrade support
- **Tokens:** 15-minute access + 7-day refresh JWTs (stored HttpOnly cookies on web)
- **Secrets Management:** `.env` for local, GitHub Actions secrets for CI – never committed
- **Static Analysis:** Bandit, Safety, detect-secrets integrated in CI
- **Dependency Updates:** Dependabot enabled weekly; security gate blocks known CVEs

## 6. Testing & Quality
- **Backend:** Pytest, pytest-cov, Hypothesis; > 90 % coverage
- **Frontend:** Jest + React Testing Library, Storybook snapshots; coverage ≥ 75 %
- **Contract Tests:** OpenAPI client contract tests for `/defi/*` & auth endpoints
- **E2E:** Cypress smoke & regression suites (desktop + mobile viewports)

## 7. Analytics & Monitoring (Roadmap)
- **Logging:** Structured JSON logs via loguru, shipped to Grafana Loki
- **Metrics:** Prometheus exporter for FastAPI (latency, RPS, error rates)
- **Tracing:** OpenTelemetry optional integration

