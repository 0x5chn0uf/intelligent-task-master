# Portfolio Dashboard – Dynamic Wallet Preview PRD

## 1. Overview
Today the DeFi portfolio dashboard is a static mock available at `/defi`. This document defines the product requirements for turning the page into a dynamic, wallet-aware preview that encourages visitors to register.

## 2. Goals
1. Display wallet–specific portfolio data at `/portfolio/:address`.
2. Drive conversion from anonymous visitor → registered user.
3. Preserve the existing design language and UX consistency across the app.
4. Support deep-linking to any wallet address.

## 3. Out of Scope
- **Data migrations / database schema changes** (no backend env yet).
- **Premium feature implementation** beyond the preview experience.
- **Mobile native apps** – this PRD covers the responsive web only.
- **Marketing / SEO landing pages** other than automatic redirect from the legacy `/defi` route.

## 4. Requirements
### 4.1 Routing
- Replace `/defi` with `/portfolio/:address` (checksum or non-checksum).
- Redirect `/defi` → `/portfolio` root (addressless landing screen).
- Gracefully handle invalid addresses with an error state.

### 4.2 Homepage Flow
- Hero section wallet-address input with real-time validation.
- “View Portfolio” CTA navigates to `/portfolio/:address`.

### 4.3 Navigation & Layout
- Anonymous users see **Portfolio** only, plus a prominent **Sign Up** button.
- Registered users retain full nav.

### 4.4 Preview Strategy (Depth-Based)
Non-registered users view **Top 3 positions** and 24 h performance. Attempting to reveal additional positions or time ranges triggers a registration wall with blurred content and CTA overlays.

#### Preview Access
| Feature                             | Anonymous | Registered |
| ----------------------------------- | --------- | ---------- |
| Top 3 tokens, 24 h price & balance  | ✅         | ✅          |
| Full token list & historical data   | 🔒         | ✅          |
| Advanced analytics / exports        | 🔒         | ✅          |

#### Registration Triggers
- “X more tokens hidden” overlay.
- Hovering a blurred chart beyond 24 h.
- Clicking any locked feature.

## 5. User-Interface Specifications
(unchanged from previous version – layout, colors, typography, animations, accessibility.)

## 6. Data Architecture & Sources
| Data Element           | Source / API | Notes |
| ---------------------- | ------------ | ----- |
| Wallet balances        | Moralis API  | EVM chains (Ethereum, Arbitrum, Optimism) – cached 60 s, 100 req/min global quota.
| Token prices           | Coingecko    | 50 req/min free tier; fallback to internal cache on error.
| ENS name (optional)    | Ethereum NS  | Resolve once per page load.
| Historical price data  | CryptoCompare | 24 h window for preview, 1000 calls/day project-wide.

**Multi-chain support**
- Phase 1 chains: Ethereum Mainnet, Arbitrum One, Optimism.
- Balance & price queries must include `chainId` to keep requests deterministic.
- Future chain additions require quota review and contract-level cache warm-ups.

All responses are normalised by the backend gateway before reaching the frontend. A future caching layer (Redis) will store balance & price snapshots to stay within provider rate limits.

## 7. Security & Privacy
- **No private keys** – read-only on-chain data via public APIs.
- **Rate limiting** on preview endpoints (`/preview` <= 60 req/min/IP, `/overview` <= 30 req/min/IP).
  - 429 response with `Retry-After` header when exceeded.
  - Burst protection: ban IP for 5 min after 5 consecutive 429s (anti-scraper).
- **CSRF / XSS** protections leveraged via existing frontend security util.
- **PII**: wallet addresses are public data; nevertheless, we do not log raw addresses in analytics—use SHA-256 hashed identifiers.
- **CORS**: enforce allow-list for origins consuming preview API.

## 8. Technical Requirements (Frontend)
- Feature gating via existing auth context (`useAuth`).
- Route guards to restrict registered-only endpoints.
- Address validation helper supporting EVM checksum & lowercase.
- API layer additions:
  - `GET /portfolio/:address/preview`
  - `GET /portfolio/:address/overview`
- Fallback skeleton & error states (invalid address, API failure).

### 8.1 API Contracts

#### 8.1.1 `GET /portfolio/:address/preview`
**Success 200**
```json
{
  "address": "0x123…deadbeef",
  "ensName": "vitalik.eth",
  "totalValue": 15234.67,
  "totalValueChange24h": -124.55,
  "basicPositions": [
    {
      "symbol": "ETH",
      "balance": 2.5,
      "usdValue": 9000,
      "price": 1800,
      "priceChange24hPct": -1.2
    },
    {
      "symbol": "USDC",
      "balance": 3000,
      "usdValue": 3000,
      "price": 1,
      "priceChange24hPct": 0.0
    }
  ],
  "previewFeatures": [
    {
      "id": "full_history",
      "name": "Full History",
      "locked": true
    }
  ]
}
```

**Error Responses**
| Status | Condition                 | Body Example |
| ------ | ------------------------- | ------------ |
| 400    | Invalid wallet address    | `{ "error": "invalid_address" }` |
| 429    | Rate limit exceeded       | `{ "error": "rate_limited", "retryAfter": 60 }` |
| 500    | Upstream provider failure | `{ "error": "provider_unavailable" }` |

#### 8.1.2 `GET /portfolio/:address/overview` (Registered)
**Success 200** – superset of preview:
```json
{
  "address": "0x123…deadbeef",
  "totalValue": 15234.67,
  "historicalData": [
    { "timestamp": 1698326400, "value": 14000 },
    { "timestamp": 1698412800, "value": 14500 }
  ],
  "protocolBreakdown": [
    { "protocol": "Uniswap", "usdValue": 5000 },
    { "protocol": "Aave", "usdValue": 3000 }
  ],
  "detailedMetrics": {
    "diversificationScore": 0.72,
    "apyWeighted": 3.2
  }
}
```

**Error responses** mirror the preview endpoint.

## 9. Success Metrics
1. **Conversion**: preview → sign-up rate; CTA click-through.
2. **Engagement**: average time on preview page; interactions with locked widgets.
3. **Performance**: first contentful paint < 2 s; preview API ≤ 500 ms P95.
4. **Error budget**: < 1 % failed API requests.

## 10. Implementation Phases
1. **Core Preview** – routing, limited data, registration CTAs.
2. **Enhanced Preview** – richer blur overlays, ENS display, analytics events.
3. **Premium Rollout** – full data set & advanced analytics (future PRD).

## 11. Future Considerations
- A/B testing different preview limits.
- Dynamic gating based on behaviour.
- Referral incentives post-registration.
