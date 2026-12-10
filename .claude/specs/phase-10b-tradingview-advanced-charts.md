# Build Spec — Swap Chart Rendering to TradingView Advanced Charts (Charting Library)

**Status:** DRAFT — planning only. Not approved. Do not implement any part of
this spec until the operator explicitly approves it.
**Trigger:** Operator asked whether "the real TradingView chart" can be used.
Two TradingView products exist: the free embeddable widget (TradingView's own
data, cannot connect custom data — ruled out, see §1) and **Advanced Charts**
(the actual charting engine that runs tradingview.com, self-hosted, free,
bring-your-own-data via a Datafeed API) — the operator chose this one
(2026-08-07).
**Executor:** builder / CLI session, once approved. Read this file in full
before writing any code. **Independent of, and not blocked by,**
`phase-10a-massive-provider-migration.md` — this spec only changes how charts
are *rendered* on the frontend; it consumes whatever candle data the backend
already serves (Twelve Data today, Massive/whatever later) through the
existing `/market/{symbol}/candles` REST endpoint, unchanged.

---

## 0. Hard constraints

1. **Never read, write, or run anything outside `E:\VideCode\ClaudeTrading_ChatGPT`.**
2. **Read `CLAUDE.md` at the repo root first and obey it.**
3. **Do not implement, commit, or deploy anything from this spec until the
   operator says so explicitly, in a fresh message, after reading the final
   version of this document.**
4. **Requesting access to the library is the operator's action, not the
   builder's.** Advanced Charts is distributed via a private GitHub repo,
   granted only after submitting an access-request form on TradingView's site
   and accepting their license agreement. The builder cannot do this — it
   requires the operator's own TradingView account/identity.
5. **Do not commit the library itself into a public location.** Per
   TradingView's terms, Advanced Charts must live in a **private** repository
   (this project's existing private repo is fine) and must never be
   redistributed or placed anywhere public.
6. **Keep TradingView attribution/branding visible.** The free tier requires
   it; do not strip, hide, or obscure it via CSS or config, even if it clashes
   with the design system.
7. **No backend changes.** This is a frontend-only rendering swap — the
   Datafeed adapter wraps the existing `/market/{symbol}/candles` and
   `/market/{symbol}/latest` REST endpoints (same ones `useCandles`/
   `useLatestCandle` already call). If implementation seems to require a new
   backend endpoint or a change to `MarketDataService`/candle persistence,
   stop and reconsider — that would mean this spec's scope has silently grown
   into `phase-10a`'s territory.
8. **Verify the actual current Advanced Charts API against the version
   granted** — the JS API shape (shapes, datafeed callback signatures, theme
   config) referenced below came from TradingView's public docs during
   planning, not from the specific version the operator will receive. Confirm
   against the real `charting_library.d.ts` type definitions once access is
   granted, before finalizing the Datafeed/overlay adapter code.

---

## 1. Why not the free widget

Ruled out during the same research pass that led here: the free Advanced
Chart *widget* embed is TradingView's own hosted iframe with TradingView's own
data — "you cannot connect your own data to the widgets." It cannot show this
project's candle data, and cannot render this project's signal/SMC overlays.
Not revisited further in this spec.

---

## 2. What already exists (read before designing anything new)

- `frontend/components/shared/price-chart.tsx` — the current chart, built on
  `lightweight-charts` (TradingView's separate, ungated, free OSS package —
  not Advanced Charts). Candlestick series, theme sync, Bangkok-timezone tick
  formatting, and three overlay prop types: `PriceLineOverlay` (single
  horizontal line + label — Support/Resistance, Entry/SL/TP, Liquidity),
  `ZoneOverlay` (paired top/bottom price lines — Order Blocks/FVG), and
  `ChartMarkerOverlay` (bar-relative event marker — BOS/CHoCH/Liquidity
  Sweeps), per ADR-105/ADR-107.
- `frontend/components/shared/price-chart-lazy.tsx` — `next/dynamic`,
  `ssr: false` wrapper, keeping the (sizable) charting package out of the
  initial bundle. **Follow the exact same pattern for Advanced Charts** — it
  is a larger dependency than `lightweight-charts`, so lazy-loading matters
  more here, not less.
- `frontend/lib/smc-overlays.ts::buildSmcOverlays()` — maps
  `SMCAnalysisResponse` to `{zones, markers, lines}` once, shared by every
  page. **This function's output shape must not change** — it is the
  contract between SMC data and whatever chart renders it. Only the
  *rendering* of that shape changes in this migration.
- Four call sites, all consuming the same `PriceChart` props shape:
  `app/(protected)/markets/[symbol]/page.tsx`,
  `features/markets/components/market-detail-panel.tsx`,
  `app/(protected)/signals/[id]/page.tsx`,
  `app/(protected)/ai-analysis/[id]/page.tsx`.
- `hooks/use-candles.ts` / `hooks/use-latest-candle.ts` — REST polling,
  15-second interval, **restricted to M1/M5 only** (ADR — "Chart Data Uses
  Interval Polling, Narrowing ADR-105's Live-Update Deferral"). No
  `/ws/prices` backend exists yet (still an unimplemented stub, tracked in
  BACKLOG.md since Phase 3) — this spec does not change that. If
  `phase-10a`'s WebSocket live-price work ever ships, wiring it into this
  chart's `subscribeBars` is a natural follow-up, **not part of this spec**.

**Consequence:** the cleanest design keeps every one of these contracts
(`PriceLineOverlay`/`ZoneOverlay`/`ChartMarkerOverlay` shapes,
`buildSmcOverlays()`, the REST polling hooks, all four call sites' prop
shapes) **exactly as-is**, and only swaps what's inside the chart component
itself — from `lightweight-charts` primitives to Advanced Charts primitives.
Every call site should need at most a one-line import change, not a rewrite.

---

## 3. Scope

**In scope:**
- **A.** Requesting/receiving Advanced Charts access (operator action) — §4.
- **B.** A new `frontend/components/shared/tradingview-chart.tsx`,
  API-compatible with the existing `PriceChart` props (`candles`, `overlays`,
  `zones`, `markers`, `timeframe`, `onTimeframeChange`, `isLoading`) — §5.
- **C.** A frontend-only Datafeed adapter wrapping existing REST hooks/API
  client calls — no new backend endpoint — §6.
- **D.** Porting the three overlay types to Advanced Charts' Shape API — §7.
- **E.** Staged rollout: build + wire **one** call site first (Markets detail
  page), verify, then port the remaining three in a follow-up pass — §8.
- **F.** Keep `PriceChart`/`lightweight-charts` in the tree as the rollback
  path, not deleted — §10.

**Out of scope (explicitly):**
- Any backend change, including anything from `phase-10a` (data provider) or
  its WebSocket live-price work. This spec is data-source-agnostic — it draws
  whatever `useCandles` already returns, regardless of which provider produced
  it.
- Drawing tools, fullscreen, or any interactivity beyond what `PriceChart`
  already offers — ADR-105 deferred these for the old chart; this migration
  does not resurrect them just because the new library supports them, unless
  the operator asks for that as a separate follow-up.
- Any change to `SMCAnalysisResponse`, `buildSmcOverlays()`'s output shape, or
  any backend signal/indicator/SMC/AI logic.
- Removing `lightweight-charts` or the old `PriceChart` component. It stays as
  the fallback (§10) until the operator is confident enough in the new one to
  decide otherwise — that removal decision is explicitly not part of this
  spec.

---

## 4. Part A — access request (operator action, not builder's)

1. Operator visits TradingView's Advanced Charts landing page and submits the
   access-request form (their own TradingView account/identity — the builder
   cannot do this on the operator's behalf).
2. TradingView reviews and, if approved, sends a private GitHub repository
   invitation.
3. Operator accepts the invite, then reads the **Free Advanced Charts
   Agreement** in full — specifically re-checking the attribution requirement
   and the "no redistribution, no public repo" restriction (§0.5/§0.6) — before
   telling the builder to proceed.
4. Only after that, the builder clones/installs the library into this
   project's **private** repo, following TradingView's own install
   instructions for the granted version (their docs mention an
   `npm run tv:install:ac -- [version]` helper, assuming SSH access to their
   repo — confirm the exact current mechanism once access exists, §0.8).

**The builder does not proceed past this point until the operator confirms
step 3 is done and access is real** (a repo invite accepted, not just a form
submitted).

---

## 5. Part B — `tradingview-chart.tsx`

New file, `frontend/components/shared/tradingview-chart.tsx`, mirroring
`price-chart.tsx`'s external prop contract exactly:
```ts
export function TradingViewChart({
  candles, overlays = [], zones = [], markers = [],
  timeframe, onTimeframeChange, isLoading,
}: {
  candles: LatestCandleResponse[];
  overlays?: PriceLineOverlay[];
  zones?: ZoneOverlay[];
  markers?: ChartMarkerOverlay[];
  timeframe: Timeframe;
  onTimeframeChange: (timeframe: Timeframe) => void;
  isLoading?: boolean;
}) { ... }
```
Internally: instantiate the Advanced Charts `widget` against a container ref
(same `useRef`/`useEffect` mount-once lifecycle `price-chart.tsx` already
uses), theme-synced to `next-themes`' `resolvedTheme` (Advanced Charts has its
own `theme: "Light" | "Dark"` + `overrides` config — map the existing color
constants, e.g. `#22C55E`/`#EF4444` up/down colors, `#9CA3AF`/`#64748B` text
colors, across 1:1), and timezone-configured to `Asia/Bangkok` via the
widget's `timezone` constructor option (native support — likely simpler than
`price-chart.tsx`'s manual `Intl.DateTimeFormat` tick/crosshair formatters).

New lazy wrapper, `frontend/components/shared/tradingview-chart-lazy.tsx`,
identical pattern to `price-chart-lazy.tsx` (`next/dynamic`, `ssr: false`) —
non-negotiable given this library's size.

**Do not touch `price-chart.tsx` itself in this part** — it must keep working
unmodified as the fallback (§10).

---

## 6. Part C — Datafeed adapter (frontend-only, no new backend endpoint)

New file, `frontend/lib/tradingview-datafeed.ts`, implementing Advanced
Charts' `IBasicDataFeed` (or the current interface name — confirm per §0.8)
by wrapping the **existing** API client calls, not a new endpoint:

- `onReady(callback)` — static config (supported resolutions mapped from this
  project's `Timeframe` enum: `m1→"1", m5→"5", m15→"15", m30→"30", h1→"60",
  h4→"240", d1→"1D", w1→"1W", mn→"1M"`).
- `resolveSymbol(symbolName, onResolve)` — minimal: this project already knows
  which symbol is active via its own routing/state (the chart is always
  rendered for one already-selected `Asset`), so this can return a fixed
  symbol-info object built from the already-fetched `Asset` data, not a real
  symbol search.
- `searchSymbols` — can be a no-op / empty-result stub; symbol selection
  happens via this app's existing screener/search, not the chart's own search
  box. State this explicitly in the ADR so a future reader doesn't go looking
  for a real implementation.
- `getBars(symbolInfo, resolution, periodParams, onResult)` — calls the same
  REST client function `useCandles` already uses (`GET
  /market/{symbol}/candles`) with the requested `from`/`to`/`countBack`,
  maps the response into Advanced Charts' `Bar[]` shape
  (`{time, open, high, low, close, volume}`, epoch-ms).
- `subscribeBars(symbolInfo, resolution, onTick, listenerGuid)` /
  `unsubscribeBars(listenerGuid)` — **reuse the exact existing polling
  convention**, not a new mechanism: poll `GET /market/{symbol}/latest` at the
  same 15-second interval, restricted to the same M1/M5-only scope the
  existing `live-polling.ts` constants already enforce. Do not silently widen
  live-update scope to every timeframe just because the new library makes
  `subscribeBars` easy to wire — that scope decision (ADR, "Chart Data Uses
  Interval Polling") stays as-is unless the operator asks to revisit it.

This keeps the Datafeed **entirely frontend-side**, consuming the exact same
backend surface `useCandles`/`useLatestCandle` already use — confirming §0.7's
"no backend changes" constraint by construction.

---

## 7. Part D — overlay porting

`buildSmcOverlays()` (§2) keeps returning `{zones, markers, lines}` in its
existing shape — `tradingview-chart.tsx` translates that shape into Advanced
Charts primitives internally:

- `PriceLineOverlay` (S/R, Entry/SL/TP, Liquidity) → Advanced Charts'
  horizontal line shape (`createShape({...}, {shape: "horizontal_line",
  text: overlay.title, overrides: {linecolor: overlay.color}})`) — confirm
  the exact current shape-creation API against §0.8's real type definitions;
  the shape name/options above are from public docs during planning, not
  verified against the granted version.
- `ZoneOverlay` (Order Blocks/FVG) → a `rectangle` shape spanning
  `{high, low}` across a reasonable time window (Advanced Charts supports true
  filled rectangles natively — this is a genuine visual upgrade over the old
  chart's "two dashed lines" workaround, which ADR-107 explicitly chose only
  because `lightweight-charts` had no shaded-rectangle primitive without a
  custom plugin; Advanced Charts removes that limitation for free).
- `ChartMarkerOverlay` (BOS/CHoCH/Liquidity Sweeps) → an icon/arrow shape
  anchored to `{time, position}`, matching the existing bar-relative
  (`aboveBar`/`belowBar`) placement convention exactly — do not switch to
  exact-price positioning; ADR-107 already rejected that for consistency and
  this migration is not the place to revisit it.

State clearly in the report-back which shape-creation calls were verified
against the real API vs. assumed from public docs.

---

## 8. Part E — staged rollout (one call site first)

Given this is a brand-new, previously-unused dependency in this codebase (see
§9's risk list), **do not swap all four call sites in one pass**:

1. Build `tradingview-chart.tsx` + `tradingview-datafeed.ts` fully, tested in
   isolation.
2. Wire it into **one** call site first —
   `app/(protected)/markets/[symbol]/page.tsx` (the primary, full-page
   experience, easiest to manually verify) — behind a simple prop/flag so the
   old `PriceChart` remains the default everywhere else in this same commit.
3. Manual verification (candles render correctly, overlays match the old
   chart's output for the same symbol/timeframe/SMC data, theme sync works,
   M1/M5 live polling still updates, attribution is visible).
4. **Only after that passes**, port the remaining three call sites
   (`market-detail-panel.tsx`, `signals/[id]/page.tsx`,
   `ai-analysis/[id]/page.tsx`) in a follow-up commit/session — can be the same
   build session if §8.3 goes cleanly, or deferred to a second approval if the
   operator wants to see the first page live before committing further.

---

## 9. Migration risks

| Risk | Impact | Mitigation |
|---|---|---|
| Access request may be delayed, denied, or the license terms may be less favorable than the "Free Advanced Charts Agreement" summary found during planning | This entire spec becomes unbuildable | §4 gates everything on operator confirming *real* access exists before any code is written; `PriceChart`/`lightweight-charts` stays as-is regardless (§10) |
| Advanced Charts' actual current JS API (Datafeed interface, shape-creation calls, theme config) may differ from what public docs described during planning | Adapter code (§6/§7) could be wrong on day one | §0.8's mandatory verification against the real `charting_library.d.ts` before finalizing; confirmed vs. assumed calls must be stated explicitly in the report-back |
| Library size/bundle impact | Slower initial load if not lazy-loaded correctly | Mirror `price-chart-lazy.tsx`'s exact `next/dynamic`/`ssr:false` pattern (§5) — non-negotiable |
| Private-repo dependency changes local dev onboarding (no longer a plain `npm install` from a public registry) | New friction for any future contributor/session setting up this repo fresh | Document the one-time setup step clearly (README/CLAUDE.md note) once the real install mechanism is confirmed (§4.4) |
| Widening `subscribeBars` to feel like "real-time" could tempt scope creep into polling every timeframe or wiring the still-unbuilt WebSocket work from `phase-10a` | Scope creep across two independent specs | §6 explicitly caps `subscribeBars` to the existing M1/M5, 15s-poll scope; WebSocket wiring stays a separate, later decision |
| Four call sites means four places that could regress if the prop contract drifts | Visual/functional regression on pages other than the one directly tested | §8's staged rollout (one call site, verified, before the rest) |

---

## 10. Rollback plan

- **Before any call site is switched:** nothing to roll back — `tradingview-chart.tsx` sits unused in the tree.
- **After Markets detail page is switched (§8 step 2):** revert that one
  import back to `PriceChart` from `price-chart-lazy.tsx` — a one-line change,
  since both components share the same prop contract by design (§5).
- **After all four call sites are switched:** same one-line revert per file;
  `lightweight-charts` and `price-chart.tsx` are never deleted by this spec
  specifically so this stays possible without restoring anything from git
  history.
- **If access is revoked or the library can't be legally kept** (e.g. a ToS
  concern surfaces later): delete `tradingview-chart.tsx`/
  `tradingview-datafeed.ts`, remove the private-repo dependency, all four call
  sites already default back to `PriceChart` per the above.

---

## 11. Testing plan

```
cd frontend && npm run typecheck && npm run lint && npm run build
```
Plus:
- Unit/component test for `tradingview-datafeed.ts`'s `getBars`/
  `subscribeBars` mapping (mock the REST client, assert correct `Bar[]`
  shape and correct resolution-string mapping for every `Timeframe` value).
- Visual/manual verification (no automated visual-diff tooling exists in this
  project) on the Markets detail page: candles match the old chart for the
  same symbol/timeframe, all three overlay kinds render correctly for a
  symbol with real SMC data, theme toggle (dark/light) updates the chart,
  TradingView attribution is visible, M1/M5 live polling still ticks.
- Confirm `PriceChart` (old component) still renders correctly, unmodified, on
  whichever call sites haven't been switched yet at each stage of §8.
- Playwright E2E (if the existing suite — Phase 9C — covers any of these four
  pages): re-run it after each stage of §8's rollout, not just at the end.

---

## 12. Estimated implementation effort

| Work item | Estimate |
|---|---|
| §4 access request round-trip (operator-driven, elapsed time not effort) | Unknown — outside builder's control |
| §0.8 API verification against real type definitions, once access exists | 0.25 day |
| `tradingview-chart.tsx` + lazy wrapper, theme/timezone config | 1 day |
| `tradingview-datafeed.ts` (getBars/subscribeBars/resolveSymbol) | 1 day |
| Overlay porting (§7) | 0.5–1 day |
| Stage 1 rollout + manual verification (Markets detail page) | 0.5 day |
| Tests | 0.5 day |
| Stage 2 rollout (remaining 3 call sites) | 0.5 day |
| ADR + docs | 0.25 day |
| **Total (excluding access-request wait time)** | **~4.5–5 days** |

---

## 13. ADR

Append to `docs/36_DECISION_RECORDS.md` once implemented. Cover:
- Why Advanced Charts over the free widget (data/overlay control, §1).
- That this reverses part of ADR-105's original library choice, but keeps
  ADR-105/107's *overlay data model* (`PriceLineOverlay`/`ZoneOverlay`/
  `ChartMarkerOverlay`, `buildSmcOverlays()`) completely unchanged — only the
  rendering primitive changed.
- Explicit statement that `lightweight-charts`/`PriceChart` is kept, not
  removed, as the rollback path, and under what conditions removing it would
  become a future decision.
- The staged, one-call-site-first rollout and why.
- Anything in this spec that turned out to be wrong once checked against the
  real Advanced Charts API (§0.8).

Update `docs/54` (if that's the chart-architecture doc referenced by ADR-105),
`BACKLOG.md`, `CHANGELOG.md`.

---

## 14. Done criteria

- Operator has confirmed real Advanced Charts access (repo invite accepted,
  license read) before any code was written.
- `tradingview-chart.tsx` is prop-compatible with `PriceChart`, verified on at
  least the Markets detail page, with all three overlay kinds rendering
  correctly against real SMC data.
- `lightweight-charts`/`PriceChart` remains in the tree, unmodified, as an
  instant one-line-per-file rollback path.
- No backend change anywhere. No widening of live-update scope beyond
  existing M1/M5, 15s polling.
- TradingView attribution visible. No API/shape assumption left unverified
  against the real granted library version.
- Frontend typecheck/lint/build clean.
- ADR + docs updated.
- **Nothing implemented, committed, or deployed without the operator's
  explicit, fresh approval after reading the final version of this
  document.**

---

## 15. Report back (once approved and built)

Confirm: that real access was granted and how (repo name/version); which
Datafeed/shape-creation calls were verified against the real API vs. assumed
from public docs during planning, and what (if anything) had to change as a
result; which call site(s) were actually switched at each stage; the manual
verification output/screenshots for the first switched page; confirmation
that `PriceChart` still works unmodified as fallback; and any judgment call
made that this spec didn't already decide.
