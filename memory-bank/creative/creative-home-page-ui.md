🎨🎨🎨 ENTERING CREATIVE PHASE: UI/UX DESIGN – HOME PAGE UI

## Component Description
Design and implement the landing (home) page for the trading-bot SMC web app. This page is the very first touch-point for both prospective and returning users. It must immediately convey the product value proposition, encourage wallet connection, and direct users to the main dashboard.

## Requirements & Constraints
1. Reflect **dark-professional fintech** theme (see `frontend/Design.json`).
2. Primary CTAs: **Connect Wallet** & **Launch App**.
3. Showcase dynamic featured stats (e.g. total volume, active bots) and recent on-chain activity.
4. Build trust: audit badges, testimonials, security highlights.
5. Mobile-first responsiveness and WCAG AA accessibility.
6. Lighthouse performance ≥ 90; first contentful paint < 2 s on 3G.
7. 75 %+ frontend test coverage; Cypress smoke flows in CI.

## Multiple Design Options
### Option A – **Hero-centric Split Layout**
• Full-view gradient hero on left 60 % (title, subtitle, CTAs).
• Right side animated SVG illustration of trading bot network.
• Stats bar fixed at bottom on scroll.
• Pros: High visual impact, distinct brand presence.
• Cons: Large hero may push content below fold on small laptops; heavier graphics.

### Option B – **Scrolling Narrative Sections**
• Stacked vertical sections: Hero → Stats → Activity → Trust → Footer.
• Parallax subtle background shapes for depth.
• Pros: Familiar pattern, easy to make responsive, progressive disclosure.
• Cons: CTAs only at top & bottom unless duplicated; parallax may impact perf.

### Option C – **Dashboard Teaser**
• Above-the-fold mini dashboard screenshot with live data overlay.
• CTAs hover over screenshot.
• Stats & activity appear as overlays updating in real-time.
• Pros: Immediately shows product in action; real-time wow-factor.
• Cons: Implementation complexity (live data), potential confusion before auth.

## Options Analysis
| Option | UX Clarity | Performance | Implementation Effort | Wow-Factor | Accessibility |
|--------|-----------|------------|----------------------|-----------|---------------|
| A | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐|
| B | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐ | ⭐⭐ | ⭐⭐⭐⭐|
| C | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐|

## Recommended Approach – **Option B**
Chosen for balance of clarity, performance, and effort. Familiar scrolling narrative ensures content adapts gracefully across breakpoints and keeps CTAs within reach. Parallax effects will be **optional progressive enhancement** disabled on prefers-reduced-motion.

## Implementation Guidelines
1. **Layout Skeleton**: use `<MainLayout>` from Task 71; add new `HomePage` route (`/`).
2. **Sections (as React components)**
   - `HeroSection`: gradient bg, headline (Design tokens), CTAs (`PrimaryButton`, `SecondaryButton`).
   - `FeaturedStats`: grid of `StatsCard` with count-up animation using `react-countup` (lazy-loaded).
   - `RecentActivity`: list with timeline icons; SWR hook polling `/api/activity/home` (mock for now).
   - `TrustBanner`: logos of security audits, testimonials carousel.
   - `Footer`: existing global footer.
3. **Design Tokens**: create interim tokens file (`frontend/src/theme/tokens.ts`) based on `Design.json`; export palette, typography scale.
4. **Accessibility**: semantic `<header>`, `<main>`, `<section>`, `<footer>`; ensure contrast via token palette; ARIA labels on CTAs.
5. **Performance**: lazy-import heavy components (`HeroIllustration`, `TestimonialsCarousel`); defer non-critical fonts; use `next/dynamic`-like pattern (`React.lazy`).
6. **Testing**
   - RTL unit tests for each section (snapshot + interaction).
   - Cypress spec `home.cy.ts` loads page, ensures hero visible, wallet connect mock, CTA to `/app` works.
   - Axe accessibility checks in RTL tests.
7. **Storybook**: stories for each section; use as visual regression baseline.
8. **Analytics & Audit**: emit structured `HOME_PAGE_VIEW` log with trace_id (reuse 4.11 infra).

## Verification Checkpoint
- [ ] Design tokens file committed and used by MUI theme.
- [ ] Figma hi-fi signed off by product & marketing.
- [ ] Lighthouse mobile score ≥ 90 in CI (`make lighthouse` target).
- [ ] All new code covered by tests; coverage diff ≥ +0.5 % overall.
- [ ] Accessibility audit passes (axe, colour contrast).

🎨🎨🎨 EXITING CREATIVE PHASE 