# Build Spec — Market Data Provider Migration: Massive (Polygon.io) Primary, Twelve Data Fallback

**Status:** DRAFT — planning only. Not approved. Do not implement any part of this
spec until the operator explicitly approves it.
**BLOCKED (2026-08-07):** a gap analysis against Massive's official docs/ToS
(§17) found that the **$49/mo "Currencies Starter" plan this spec's cost model
was built on is licensed for personal, non-commercial use only** and explicitly
prohibits incorporating the data into a product served to the operator's own
users. Only the **"Currencies Business" plan ($999/month)** grants the
"Edge Users" redistribution right this product actually needs. **The operator
has not yet decided how to proceed** (accept $999/mo, drop Massive, or query
Massive sales for a cheaper redistribution-rights path) — do not assume an
answer. Nothing in this spec may be implemented until that decision is made
AND the remaining unconfirmed technical items in §17 are verified.
**Trigger:** Twelve Data's free-tier daily quota (800 req/day) is shared across
production and any other environment hitting the same account, and has been
exhausted repeatedly, causing stale/mismatched prices vs TradingView. Research
(2026-08-07) identified Massive (formerly Polygon.io) Currencies plan — $49/mo,
unlimited REST+WebSocket calls, real-time tier-1-bank-aggregated forex/metals
feed — as the strongest replacement for forex + gold (XAU/USD). Crypto is out of
scope (operator does not trade crypto).
**Executor:** builder / CLI session, once approved. Read this file in full, and
`docs/38_MARKET_DATA_ARCHITECTURE.md` + `docs/40_PROVIDER_INTEGRATION_GUIDE.md` +
`docs/41_SYMBOL_NORMALIZATION.md`, before writing any code.

---

## 0. Hard constraints

1. **Never read, write, or run anything outside `E:\VideCode\ClaudeTrading_ChatGPT`.**
2. **Read `CLAUDE.md` at the repo root first and obey it.**
3. **Do not implement, commit, push, or deploy anything from this spec until the
   operator says so explicitly, in a fresh message, after reading the final
   version of this document.**
4. **Do NOT read, print, or commit `backend/.env`.** Massive's API key is added
   there when the operator provisions it — never before, never by this session.
5. **This spec commits real money.** $49/month starts accruing from the moment
   an account is created and a key provisioned — that step is the operator's,
   not the builder's, and must not be automated.
6. **Verify Massive's current, official API documentation directly before
   writing the provider implementation.** Everything provider-specific in this
   spec (symbol format, auth scheme, exact rate limits, WebSocket protocol) came
   from secondary sources during planning (pricing blog posts, third-party
   summaries) — **not** Massive's own API reference. Treat every such detail
   below as "best guess, confirm before coding," not as verified fact. §9
   ("Risks") calls this out explicitly — do not skip that verification step.
7. **No real vendor call during backend tests.** Mirrors the existing
   `TwelveDataHttpClient` test convention (mock the HTTP client, never hit the
   real API in `pytest`) and the `conftest.py` guard already in place.
8. **Never expose the Massive API key** in logs, error messages, or committed
   files — same rule already followed for Twelve Data's key.

---

## 1. What already exists (read before designing anything new)

This migration is smaller than it looks, because `MarketDataService` was already
built (Phase 3A/3B) with a provider-agnostic failover design:

- `app/services/market_data/providers/base.py` — the `MarketDataProvider`
  Protocol (`get_candles`, `health_check`, `capabilities`). Every provider is
  interchangeable behind this interface.
- `app/services/market_data_service.py::_fetch_with_failover` — **already**
  iterates `self._providers` **in order**, skips a provider whose
  `capabilities()` don't cover the requested timeframe/market type, retries
  transient errors (`_fetch_with_retry`), and falls through to the next
  provider in the list on any `MarketDataProviderError`. **Provider order in
  `settings.market_data_providers` IS the failover order.** There is no
  separate "failover logic" to build — reordering the list is the entire
  mechanism (Requirement 4/5 below are mostly already satisfied by existing
  code; this spec's job is to add a provider that slots into that list).
- `app/dependencies/market_data.py::get_market_data_providers` — the only place
  that knows concrete provider classes exist. Adding a provider means: a new
  factory function, a new `_PROVIDER_FACTORIES` entry, a new
  `settings.market_data_providers` value, and rate-limit settings entries.
  **Nothing else in this function changes.**
- `app/services/market_data/providers/rate_limited.py` — wraps every provider
  automatically (Redis-backed daily quota, ADR-025, fixed 2026-08-07; in-memory
  per-minute token bucket). Massive gets this wrapper for free, same as every
  other provider — no new code needed here unless Massive's real rate limit
  characteristics require a different enforcement shape (§9).
- `docs/40_PROVIDER_INTEGRATION_GUIDE.md` — the exact procedural checklist for
  adding a provider. Follow it. It explicitly states: none of these steps
  should require changing `MarketDataService`, the repositories, or the
  scheduler. If a step in this spec seems to require that, stop and reconsider.
- `app/services/ingestion_health.py` (Phase 9G, ADR-139) — the established
  pattern for Redis-backed, fail-open health tracking, already read by
  `GET /admin/system`. Provider health monitoring (§6) reuses this exact
  pattern, not a new one.

**Consequence:** the REST-layer part of this migration (§3-§6) is, in effect,
"add one more `MarketDataProvider` implementation and reorder a list" — the
existing architecture was already built for this. The genuinely new work is
the WebSocket live-price path (§7), which has no precedent in this codebase.

---

## 2. Scope

**In scope:**
- **A.** A new `MassiveProvider` (REST) implementing `MarketDataProvider`, used
  for historical/backfill and the existing Beat-scheduled candle collection —
  §3.
- **B.** Reordering the provider chain so Massive is primary, Twelve Data is
  the automatic fallback — §4.
- **C.** Per-provider health monitoring surfaced on `GET /admin/system` and the
  Admin System Health page — §5.
- **D.** A WebSocket-fed **live price** cache for Massive, additive and
  isolated from candle persistence — §6.
- **E.** ADR-140, doc updates, BACKLOG/CHANGELOG entries — §10.

**Out of scope (explicitly):**
- Crypto. Massive's Currencies plan bundles crypto, but the operator does not
  trade it — do not build crypto symbol mappings or wire crypto market types
  for Massive in this phase. `ProviderCapabilities.supported_market_types` for
  `MassiveProvider` must declare `{MarketType.FOREX, MarketType.METAL}` only.
- Removing Twelve Data. It becomes the fallback, not dead code. Its rate
  limiter fix (2026-08-07, ADR-025) stays as-is.
- Changing anything in `MarketDataService`, `market_data_tasks.py`'s Beat
  schedule, any repository, `CandleValidator`, or normalization. If any of
  those files need to change, that is a signal the design in this spec is
  wrong — flag it rather than proceeding.
- Any change to AI Orchestrator, SMC, indicators, Strategy Engine, Signal
  Engine, or Telegram. §8 exists specifically to make this an explicit,
  checkable non-goal.
- Actually provisioning the Massive account/API key, or spending the $49/mo.
  That is the operator's action, taken only after this spec is approved.

---

## 3. Part A — `MassiveProvider` (REST)

Follow `docs/40_PROVIDER_INTEGRATION_GUIDE.md` exactly, mirroring
`twelve_data.py` / `twelve_data_http.py` / `twelve_data_symbols.py`'s three-file
split:

- `app/services/market_data/providers/massive_http.py` — thin HTTP client
  (mirrors `TwelveDataHttpClient`): base URL, API key, timeout, a
  `MassiveTransportError` for network-level failures. **Confirmed from
  Massive's docs (2026-08-07):** the aggregates endpoint is
  `GET /v2/aggs/ticker/{forexTicker}/range/{multiplier}/{timespan}/{from}/{to}`
  — a **multiplier + timespan pair** (e.g. `1`/`minute`, `1`/`hour`,
  `1`/`day`), not a single interval string like Twelve Data's `"1min"`.
  Response envelope: `{"status","results":[{"o","h","l","c","v","vw","t","n"}],
  "resultsCount","ticker"}` — `t` is a **Unix millisecond timestamp**, not an
  ISO datetime string, so `_parse_datetime`-equivalent logic must convert from
  epoch-ms, not `strptime`. **Still unconfirmed:** exact auth mechanism (header
  vs. query param — Massive's quickstart page is client-rendered and did not
  yield this on fetch) and the full error-code/status-code catalog. Confirm
  both directly (their client-library source, or one manual sandbox call) before
  writing this file — do not guess.
- `app/services/market_data/providers/massive_symbols.py` — canonical symbol
  (`EURUSD`, `XAUUSD`) to/from Massive's ticker format. **Confirmed: the REST
  ticker format is `C:EURUSD`** (colon-prefixed, no slash) — e.g.
  `C:XAUUSD` for gold. **Important: this is NOT the same format the WebSocket
  channel uses** (§6 confirms WS subscribe uses `EUR-USD`, dash-separated) — do
  not build one shared mapping function for both; REST and WS each need their
  own translation, even though the canonical symbol they both start from is the
  same. Per docs/41 §3's explicit warning: **do not** use a purely mechanical
  shape-based rule (e.g. "split every 6-char symbol in half") — guard it with
  an allowlist of known currency codes, exactly like `twelve_data_symbols.py`
  already does, so an unrelated symbol can't be silently mis-translated.
- `app/services/market_data/providers/massive.py` — the provider class:
  - `name = "massive"`
  - `get_candles(...)` → translate symbol to `C:{SYMBOL}` form, split the
    canonical `Timeframe` into a `(multiplier, timespan)` pair (new mapping
    table — Twelve Data's `timeframe_to_interval` cannot be reused as-is since
    the shapes differ), call the aggregates endpoint, parse `results[]` into
    `RawCandle` (converting `t` from epoch-ms), sorted chronologically (match
    `TwelveDataProvider._parse_candles`'s convention).
  - Error classification per docs/40 §5: auth failure → a
    `MassiveAuthenticationError(PermanentProviderError)`; Massive-side rate
    limit response (if any — confirm whether "unlimited" plans still return a
    429 under burst, still unconfirmed) → `MassiveQuotaExceededError
    (TransientProviderError)`; unknown/unmapped symbol →
    `MassiveInvalidSymbolError(PermanentProviderError)`; 5xx/timeout →
    `TransientProviderError`. **The exact status codes Massive uses for each
    case are still unconfirmed** — do not assume Twelve Data's 401/403/429/5xx
    pattern transfers unchanged; verify against a real response before finalizing
    this mapping.
  - `health_check()` → cheap request, must not raise, returns `bool` only.
  - `capabilities()` → `supported_market_types=frozenset({MarketType.FOREX,
    MarketType.METAL})`, `supported_timeframes=` whatever Massive's aggregates
    endpoint actually supports (confirm — do not assume parity with Twelve
    Data's full `Timeframe` set).

Add to `app/dependencies/market_data.py`:
```python
def _build_massive_provider() -> MarketDataProvider:
    if not settings.massive_api_key:
        raise ProviderConfigurationError(
            "massive is configured in market_data_providers but "
            "MASSIVE_API_KEY is not set (docs/40 §8)"
        )
    return MassiveProvider(
        api_key=settings.massive_api_key,
        base_url=settings.massive_base_url,
        timeout=settings.massive_timeout_seconds,
    )

_PROVIDER_FACTORIES: dict[str, Callable[[], MarketDataProvider]] = {
    "mock": MockMarketDataProvider,
    "twelve_data": _build_twelve_data_provider,
    "massive": _build_massive_provider,
}
```

Add to `app/config/settings.py`:
```python
massive_api_key: str = ""
massive_base_url: str = "https://api.massive.com"  # confirm exact host before coding
massive_timeout_seconds: float = 10.0
```
Update `market_data_rate_limits_per_minute` / `..._per_day` with Massive's
**actual documented** limits once confirmed (§9) — do not leave Massive on the
`market_data_default_rate_limit_per_minute` default (60/min), which is almost
certainly wrong in either direction for an "unlimited" plan.

---

## 4. Part B — provider order (this IS the failover)

Change `settings.market_data_providers` default for forex/metal environments
to:
```python
market_data_providers: list[str] = ["massive", "twelve_data"]
```
No other change is needed for failover — `MarketDataService._fetch_with_failover`
already tries `massive` first on every single call, and falls through to
`twelve_data` automatically on any `MarketDataProviderError`, with no manual
"switch back" step: **the very next call tries Massive again from scratch.**
This is materially better than the old in-memory Twelve Data quota bug — there
is no persisted "currently failed over" state to get stuck in.

Document in the ADR (§10) that this is a deliberate reuse of existing
architecture, not new failover logic, so a future reader doesn't go looking for
code that isn't there.

---

## 5. Part C — provider health monitoring

New module `app/services/market_data_health.py`, structurally identical to
`app/services/ingestion_health.py` (Redis-backed, fail-open read and write, same
key-naming convention `market_data_health:{provider}:{field}`):

- `record_success(provider: str) -> None`
- `record_failure(provider: str, error: str) -> None`
- `get_health(provider: str) -> ProviderHealthStatus` (fields: `last_success_at`,
  `last_error`, `consecutive_failures`)
- Called from `MarketDataService._fetch_with_retry`'s existing success/failure
  logging points (`market_data.provider_call` outcome) — **add the health-record
  calls next to the existing `logger.info`/`logger.warning` calls in that
  method, do not restructure the method.**

Extend `GET /admin/system` (`AdminSystemService`, `AdminSystemStatusResponse` —
same endpoint ADR-139 extended, do not build a new one) with a `market_data`
section: configured provider order, per-provider last-success/last-error, and
**which provider actually served the most recent request** (so an operator can
see at a glance if traffic has silently fallen back to Twelve Data).

Surface it on the existing Admin → System Health page, reusing components, same
as ADR-139's `IngestionHealthCard` pattern — a new `MarketDataHealthCard`
alongside it, not a new page.

**Fail-open**, same rule as ADR-130/139: if the health lookup itself errors,
`/admin/system` still returns 200.

---

## 6. Part D — WebSocket live price (additive, isolated)

**Design decision (state this explicitly in the ADR): do not let the WebSocket
path touch candle persistence, indicators, SMC, signals, or Telegram in this
phase.** The existing REST-polled M1 candle (already collected every 60
seconds by the existing Beat schedule, unchanged by this spec) remains the
sole input to indicators/SMC/Strategy/Signal/Telegram. WebSocket ticks feed a
**separate, purely-for-display "live price" cache** — this is what actually
fixes the "displayed price doesn't match TradingView" symptom, since that
symptom is about *dashboard/chart display freshness*, not about signal
correctness.

Why this separation matters: it makes Requirement 9 (preserve all AI/SMC/
indicator/signal/Telegram workflows) true **by construction** — those
workflows' code paths are literally untouched — rather than something that has
to be carefully verified after the fact. It also means a WebSocket outage or
bug **cannot** affect signal generation or delivery; REST polling keeps working
regardless, exactly as it does today.

Implementation:
- New standalone process, `app/services/market_data/providers/massive_websocket.py`
  — an async client connecting to Massive's forex/metals WebSocket, subscribed
  only to the symbols in `AssetRepository.list_active()` with
  `market_type in {FOREX, METAL}`. **Confirmed (2026-08-07):** the forex quotes
  channel's subscribe symbol format is `{from}-{to}` (dash-separated, e.g.
  `EUR-USD`) — **distinct from the REST ticker format** (`C:EURUSD`, §3),
  confirming two separate symbol-mapping functions are needed, not one shared
  one. The quotes channel's message shape is confirmed:
  `{"ev":"C","p":"USD/CNH","x":"44","a":<ask>,"b":<bid>,"t":<unix_ms>}` — a
  bid/ask **quote** tick, not a ready-made OHLC bar. Separate
  `aggregates-per-minute`/`aggregates-per-second` channels exist for OHLC-shaped
  ticks, but their exact message schema was not yet confirmed during this gap
  analysis — fetch `massive.com/docs/websocket/forex/aggregates-per-minute.md`
  directly (raw `.md` docs render correctly via fetch, unlike the JS-rendered
  HTML pages) before deciding which channel(s) to subscribe to. **Still
  unconfirmed: the WebSocket base URL, the post-connect authentication
  handshake message, heartbeat/keepalive behavior, and reconnection guidance**
  — none of these were found in the docs pages reachable so far. Do not code
  this file until all of them are confirmed, either from Massive's own client
  library source or directly from their team.
- On each tick: write `live_price:{symbol}` → `{price, timestamp}` to Redis (new
  key namespace, mirrors `ingestion_health`'s existing use of Redis for
  ephemeral state — no new dependency). No DB write, no candle upsert, no
  validation pipeline involvement.
- Reconnect with backoff on disconnect; log at ERROR after N consecutive failed
  reconnect attempts (record via `market_data_health.py`, provider name
  `"massive_ws"`, distinct from `"massive"` REST health, so a WS outage doesn't
  get confused with a REST outage in §5's dashboard).
- Runs as its own **systemd service** (`claudetrading-marketfeed`, alongside
  the existing `backend`/`worker`/`beat`/`frontend` services), **not** a Celery
  task — this is a long-lived connection, not a periodic job, and must not
  compete with Beat's scheduling model or Celery's task-timeout assumptions.
- A small new read endpoint (or extend an existing price-read endpoint) for the
  frontend to poll/subscribe to `live_price:{symbol}` for chart display. If the
  key is missing or stale (no tick within e.g. 30s), **fall back to the last
  persisted M1 candle's close** — the frontend must never show a blank price
  because the WS pipe is down. This fallback must be built from the start, not
  added after an incident.

---

## 7. Verify before coding (mandatory pre-flight, not implementation)

Before writing any provider code, whoever builds this must confirm directly
against Massive's own current documentation (not this spec, not the planning
research):
1. Exact REST base URL, auth scheme, and the aggregates/bars endpoint's request/
   response shape for forex and metals.
2. Exact symbol/ticker format for `EURUSD`, `XAUUSD`, and a handful of other
   active assets in this system's asset table.
3. Whether "unlimited" on the $49/mo Currencies plan has any burst/concurrency
   limit in practice (concurrent connections, requests/second ceiling) despite
   no daily/monthly cap.
4. The WebSocket subscribe protocol and reconnect/heartbeat contract.
5. Which timeframes the aggregates endpoint natively supports vs. what must be
   derived by resampling (if any) — do not assume all of `M1..MN` are native.

**Do not proceed to implementation on any point above based on assumption.**

---

## 8. Explicit non-regression checklist (Requirement 9)

Confirm, and state in the report-back, that **none** of the following changed:
`app/services/market_data_service.py`, `app/workers/market_data_tasks.py`,
`app/services/indicators/*`, `app/services/smc/*`, `app/services/strategy/*`,
`app/services/signal/*`, `app/services/signal_monitoring_service.py`,
`app/workers/signal_tasks.py`, `app/workers/signal_monitoring_tasks.py`,
`app/services/ai_orchestrator/*`, `app/services/telegram/*`,
`app/services/telegram_service.py`, `app/workers/telegram_tasks.py`. If any of
these needed a change to make this migration work, stop and report why — that
means the "additive, isolated" design in §6 has a gap.

---

## 9. Migration risks

| Risk | Impact | Mitigation |
|---|---|---|
| **The $49/mo plan this spec's cost model assumed is licensed for personal/non-commercial use only (confirmed 2026-08-07, §17) — it cannot legally back a product serving the operator's own users** | Building on this plan would put the product on data the vendor's own ToS says can't be used this way; real minimum cost is $999/mo (Business tier) | **Blocking, unresolved.** Operator must decide: accept $999/mo, drop Massive, or query Massive sales for a lower-cost redistribution path (§0, §17). No implementation until decided. |
| Provider-specific facts in this spec (symbol format, endpoints, WS protocol, real rate limits) came from secondary sources, not Massive's own docs | Provider implementation could be wrong on day one | §7's mandatory pre-flight verification against Massive's actual docs before coding — **partially done, §17**; auth mechanism, error codes, WS base URL/handshake/heartbeat/reconnection still unconfirmed |
| Symbol mapping mistranslates a symbol across asset classes (docs/41 §3's known failure mode) | Silent wrong-symbol data served as if correct | Allowlist-guarded mapping (§3), per-symbol unit tests for every active asset, not just majors |
| "Unlimited" plan has an undocumented burst/concurrency ceiling | Reintroduces the exact quota-cliff bug just fixed, on a new vendor | Confirm real limits (§7.3); keep `RateLimitedProvider` wrapping Massive too, conservatively configured, even if the plan is nominally unlimited |
| Twelve Data (now fallback-only) still has its own 800/day free-tier cap | If Massive has an extended outage, fallback capacity is itself limited | Decide explicitly whether to keep Twelve Data on free tier (accept fallback-quota risk) or upgrade it to Grow ($29/mo) purely as fallback insurance — operator decision, not builder's |
| New $49/mo real spend, live from account creation | Ongoing cost commitment | Operator provisions the account/key personally, only after this spec is approved (§0.5) |
| Redistribution/commercial-use terms for Massive not fully read (only pricing-page-level licensing checked during research) | Same class of problem as the OANDA ToS finding | Read Massive's actual Terms of Service in full before provisioning the account — do not assume standard commercial terms apply without checking |
| WebSocket connection stability in production (reconnect storms, silent staleness) | Live price display could go stale without anyone noticing | `massive_ws` health tracking (§5/§6) distinct from REST health; frontend fallback to last REST candle (§6) built in from day one, not bolted on later |
| New systemd service (`claudetrading-marketfeed`) is a new operational surface | One more process that can crash/need restart/need monitoring | Treat it with the same rigor as `beat`/`worker` in the deploy runbook; add to whatever process-monitoring already exists |
| Massive being a very recently rebranded product (Polygon.io → Massive, 2026) | Docs/endpoints/pricing pages may still be mid-migration or inconsistent (already observed during research — old $29 forex figure vs new $49 figure) | Re-confirm pricing and endpoints at the moment of implementation, not just from this spec, since the rebrand was still visibly in flux during research |

---

## 10. Rollback plan

- **Part A/B/C (REST provider + ordering + health) rollback:** entirely
  config-driven. Set `market_data_providers = ["twelve_data", "mock"]` (or just
  remove `"massive"` from the list) and redeploy — `MassiveProvider` code stays
  in the tree, unused, no code revert needed. No migration exists to reverse
  (health monitoring uses Redis keys, same as ADR-139 — nothing to undo in the
  database). Candle data already persisted remains valid regardless of which
  provider wrote it — `PriceCandle` rows don't record provenance in a way that
  matters to downstream consumers.
- **Part D (WebSocket) rollback:** `systemctl stop claudetrading-marketfeed`
  (or don't deploy that service at all). The frontend's built-in fallback to
  the last REST-polled candle (§6) means turning this off produces a graceful
  degradation, not a broken display — confirm this fallback works *before*
  ever turning WS on in production, not just after.
- **Full rollback:** `git revert` the migration commit(s), redeploy the prior
  backend build, stop the new systemd service if it was started. No database
  migration is introduced by this spec (confirm this stays true during
  implementation — if it stops being true, that's a design deviation worth
  flagging before proceeding).

---

## 11. Testing plan

Standard project gate, same as every recent phase:
```
cd backend && .venv/Scripts/python.exe -m ruff check .
cd backend && .venv/Scripts/python.exe -m mypy app
cd backend && .venv/Scripts/python.exe -m pytest -q --cov=app --cov-report=term --cov-fail-under=90
cd backend && .venv/Scripts/python.exe -m alembic check   # expect: no new migration
```
Plus, specific to this migration:
- `massive_symbols.py`: one test per currently-active asset symbol in the
  system (not just EURUSD/XAUUSD) confirming correct mapping, plus a negative
  test for an unrelated symbol shape that must NOT match the mapping rule
  (mirrors docs/41 §3's `NAS100` cautionary example).
- `massive.py`/`massive_http.py`: mocked-transport tests for every error
  classification branch (auth failure, quota/rate-limit response, invalid
  symbol, 5xx, malformed response) — same shape as existing
  `test_twelve_data_provider.py`. **No real HTTP call in any test.**
- Failover integration test: primary (`massive`, mocked to fail) → confirm
  `twelve_data` (mocked to succeed) serves the request, and that this is logged
  distinguishably (reuses `MarketDataService`'s existing
  `market_data.provider_failed` / `market_data.all_providers_failed` logging —
  add a targeted test if one doesn't already cover a 2-provider chain).
- `market_data_health.py`: mirrors `test_ingestion_health.py`'s test shape —
  fail-open on Redis error, correct read-after-write, `/admin/system` still
  returns 200 when the health lookup itself fails.
- WebSocket component: unit-test the tick-handling/reconnect/backoff logic
  against a fake/mocked socket — **no real Massive WebSocket connection in
  automated tests.** A real-connection smoke test is manual-only (see below),
  exactly once, disclosed.
- Manual verification (once Massive credentials exist): **one** real REST call
  and **one** real WebSocket connection, run manually by the builder against a
  provisioned Massive key, output captured and pasted into the report — same
  "exactly one real call, disclosed" discipline already established for
  ingestion diagnostics (Phase 9G §6) and the rate-limiter fix's verification.
- **Staging-first if this project has any staging environment** distinct from
  production; if not, deploy Part A/B/C first, observe for a defined window
  (operator's call how long) before deploying Part D — do not ship the
  REST-swap and the WebSocket service in the same deploy.

---

## 12. Estimated implementation effort

Rough, single-builder-session pace, assuming §7's pre-flight verification
surfaces no major surprises:

| Work item | Estimate |
|---|---|
| §7 pre-flight doc verification (Massive's real API reference) | 0.5 day |
| `MassiveProvider` (REST): http client, symbol mapping, error classification, capabilities, health_check | 1–1.5 days |
| Settings/dependencies wiring, provider reordering | 0.25 day |
| `market_data_health.py` + `/admin/system` extension + frontend card | 1 day |
| Backend tests (provider, symbol mapping, failover, health) | 1 day |
| **Part A/B/C subtotal** | **~3.5–4 days** |
| WebSocket client (`massive_websocket.py`): connection, reconnect/backoff, tick handling | 1–1.5 days |
| Live-price Redis cache + frontend read path + fallback-to-last-candle | 1 day |
| New systemd service + deploy runbook update | 0.5 day |
| WebSocket component tests | 0.5–1 day |
| **Part D subtotal** | **~3–4 days** |
| ADR-140, docs (38/40/41), BACKLOG/CHANGELOG | 0.5 day |
| **Total** | **~7–8.5 days**, recommended as two separate build specs/deploys (Part A/B/C, then Part D), not one |

---

## 13. Architecture diagram

**Before (current):**
```
Celery Beat (per-timeframe interval)
        |
        v
collect_market_data_task
        |
        v
MarketDataService.collect()
        |
        v
_fetch_with_failover([TwelveDataProvider])   <- single provider, no fallback
        |
        v
PriceCandleRepository.upsert()
        |
        v
   price_candles table
        |
        +--> Indicators / SMC / Strategy / Signal Engine / Telegram (unchanged)
        +--> Frontend chart display (reads persisted candles - can be stale
             by up to one poll interval, or fully blocked if the single
             provider's quota is exhausted - the bug just fixed)
```

**After (this migration):**
```
Celery Beat (per-timeframe interval, UNCHANGED)
        |
        v
collect_market_data_task (UNCHANGED)
        |
        v
MarketDataService.collect() (UNCHANGED)
        |
        v
_fetch_with_failover([MassiveProvider, TwelveDataProvider])  <- order = failover
        |                                    |
        v (tries first)                      v (falls through on failure)
  MassiveProvider (REST)              TwelveDataProvider (REST, unchanged)
        |                                    |
        +------------------+-----------------+
                           v
                PriceCandleRepository.upsert()
                           v
                   price_candles table
                           |
                           +--> Indicators / SMC / Strategy / Signal Engine /
                                Telegram - IDENTICAL code path, untouched,
                                unaware anything changed (Requirement 9)

Separate, additive, isolated live-price path (Part D):

claudetrading-marketfeed (new systemd service, NOT Celery)
        |
        v
massive_websocket.py  --tick-->  Redis: live_price:{symbol}
        |                                    |
        v (health)                           v (read)
market_data_health.py               Frontend chart's live price
("massive_ws" provider)              (falls back to last persisted
                                      M1 candle if the key is stale/missing)

Provider health (both REST providers + the WS feed):
MassiveProvider / TwelveDataProvider / massive_websocket
        |
        v
market_data_health.py (Redis, fail-open - mirrors ingestion_health.py)
        |
        v
GET /admin/system  -->  Admin -> System Health page (MarketDataHealthCard)
```

---

## 14. ADR-140

Append to `docs/36_DECISION_RECORDS.md` once implemented. Cover:
- Why Massive replaces Twelve Data as primary (quota-cliff history, ADR-025,
  the cross-environment quota gap discovered 2026-08-07), and why Twelve Data
  is kept rather than removed (fallback insurance, near-zero marginal cost to
  retain).
- That failover is a reuse of existing `MarketDataService` behavior (provider
  list order), not new logic — explicitly, so a future reader doesn't search
  for failover code that doesn't exist as a separate module.
- The deliberate separation between REST-persisted candles (used by every
  downstream consumer, unchanged) and the WebSocket-fed live-price cache
  (display-only, isolated, additive) — and why that separation is what makes
  Requirement 9 true by construction.
- Crypto explicitly excluded from Massive's wiring despite being bundled in the
  plan.
- The real, confirmed (post-§7) API facts vs. what was assumed during planning
  — flag anything in this spec that turned out to be wrong.

Update `docs/38_MARKET_DATA_ARCHITECTURE.md`, `docs/40_PROVIDER_INTEGRATION_GUIDE.md`
(Massive as a second worked example alongside Twelve Data), `docs/41_SYMBOL_NORMALIZATION.md`
(Massive's symbol mapping table), `BACKLOG.md`, `CHANGELOG.md`.

---

## 15. Done criteria (for whichever part is actually approved and built)

- `MassiveProvider` passes docs/40's checklist, fully tested, zero real network
  calls in automated tests.
- `market_data_providers` order makes Massive primary, Twelve Data automatic
  fallback, verified by a failover integration test.
- Provider health (both REST providers, plus `massive_ws` if Part D is built)
  visible on `GET /admin/system` and the Admin System Health page, fail-open.
- If Part D is built: WebSocket live-price path is fully isolated from candle
  persistence/indicators/SMC/signals/Telegram (§8's checklist passes), has a
  working stale-data fallback, and runs as its own supervised systemd service.
- No migration introduced. Ruff/mypy clean. Coverage ≥ 90%. Rollback plan (§10)
  verified to actually work (config-only revert tested, not just described).
- ADR-140 + docs updated.
- **Nothing in this spec is implemented, committed, or deployed without the
  operator's explicit, fresh approval after reading the final version of this
  document.**

---

## 17. Gap analysis: spec vs. Massive's official documentation (2026-08-07)

Performed before any code was written, per operator instruction. Read
Massive's actual REST docs, WebSocket docs, and both Terms-of-Service
documents (Individuals, Businesses) — not secondary/blog sources. Findings:

| Item | Spec assumed | Confirmed from official docs | Resolved? |
|---|---|---|---|
| Licensing | $49/mo plan usable as primary provider for this product | $49/mo "Currencies Starter" = Individuals ToS, personal/non-commercial only, explicitly forbids incorporating data into a product serving others. Only "Currencies Business" ($999/mo) grants the "Edge Users" redistribution right this product needs. | **No — blocking, operator decision pending** |
| REST endpoint | Generic "aggregates/bars endpoint" | `GET /v2/aggs/ticker/{forexTicker}/range/{multiplier}/{timespan}/{from}/{to}`, multiplier+timespan pair, response `t` field is epoch-ms | Yes — spec updated (§3) |
| REST symbol format | Unconfirmed | `C:EURUSD` (colon-prefixed) | Yes — spec updated (§3) |
| WS symbol format | Assumed same as REST | `EUR-USD` (dash-separated) — **different from REST format** | Yes — spec updated (§3, §6) |
| WS message shape (quotes channel) | Unconfirmed | `{"ev":"C","p":"USD/CNH","x":"44","a":ask,"b":bid,"t":unix_ms}` — a quote, not an OHLC bar | Yes for quotes channel — spec updated (§6). Aggregates-channel schema still unconfirmed. |
| REST/WS authentication mechanism | Assumed header-based | Not found — quickstart pages are client-rendered, didn't yield content via fetch | **No — still open, must confirm before coding** |
| WS base URL, auth handshake, heartbeat, reconnection | Flagged "confirm before coding" | Not found in reachable docs | **No — still open, must confirm before coding** |
| Rate limits on "unlimited" plans | Flagged as unverified | Still no published burst/concurrency number found | **No — still open** |
| Error code catalog | Assumed Twelve-Data-like 401/403/429/5xx pattern | Not documented on the pages reached | **No — still open, do not assume parity with Twelve Data** |
| Historical depth | "confirm before coding" | Plan-gated: 2 years up to "10+ years" on Business | Yes, sufficiently — matters for backfill design only |
| Live-price/candle separation (Part D design) | Cautious design choice, not required by any known constraint | Turns out to be necessary, not just cautious — the WS quotes channel delivers bid/ask ticks, not ready-made bars, so treating WS as a display-only cache rather than a candle source is the correct architecture | Confirms existing design, no change needed |

**Net effect:** the technical (REST/WS shape) gaps have been folded into §3/§6
above. The licensing gap is not a documentation-wording issue to quietly fix —
it changes the cost basis this entire spec was estimated against, so it is
called out at the top of this document (status banner) and in §9's risk table
as a blocking, unresolved item. **§7's pre-flight verification is not yet
complete** — auth mechanism, error codes, and the WebSocket connection contract
(base URL, handshake, heartbeat, reconnection) remain unconfirmed and must be
resolved, in addition to the licensing decision, before any implementation
begins.

---

## 18. Report back (once approved and built)

Confirm: exact Massive API facts found in §7 vs. what this spec assumed (and
what had to change as a result); both commit SHAs (or per-part SHAs, if split);
ruff/mypy/pytest/coverage output; the failover test's actual output; what the
manual one-real-call verification showed (§11); confirmation that §8's
non-regression checklist holds; confirmation that no real Massive vendor call
was made anywhere except the single disclosed manual verification; and any
judgment call made that this spec didn't already decide.
