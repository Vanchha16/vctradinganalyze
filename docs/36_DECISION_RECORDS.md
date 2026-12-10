# Architecture Decision Records (ADR)

Version: 1.0

---

# Objective

This document records significant architectural and technical decisions made throughout the project.

Each decision must include:

- Context
- Decision
- Reasoning
- Trade-offs
- Consequences
- Status

Architecture decisions should never rely solely on memory.

---

# ADR Template

## ADR-XXX

Title

Date

Status

Accepted

Context

Describe the problem.

Decision

Describe the chosen solution.

Reason

Explain why.

Alternatives Considered

Option A

Option B

Option C

Trade-offs

Pros

Cons

Consequences

Positive

Negative

Future Review

When should this decision be revisited?

---

# ADR-001

Title

Use FastAPI as Backend Framework

Status

Accepted

Context

The backend requires:

- High performance
- Async support
- OpenAPI generation
- Excellent typing
- Modern architecture

Decision

Use FastAPI.

Reason

Excellent async support.

Automatic API documentation.

Strong typing.

Large ecosystem.

Trade-offs

Pros

Fast

Clean

Scalable

Cons

Smaller ecosystem than Django.

Future Review

Review every major FastAPI release.

---

# ADR-002

Title

Use Next.js for Frontend

Status

Accepted

Reason

SSR

Excellent React ecosystem

TypeScript

SEO support

App Router

Future Review

Evaluate major Next.js releases.

---

# ADR-003

Title

Use PostgreSQL

Status

Accepted

Reason

Reliable

Powerful indexing

JSON support

Scalable

Excellent tooling

---

# ADR-004

Title

Use Redis

Status

Accepted

Reason

Caching

Queues

Rate Limiting

WebSocket Support

Fast lookups

---

# ADR-005

Title

Separate AI from Business Logic

Status

Accepted

Decision

AI performs reasoning only.

Business rules remain deterministic.

Reason

Prevent hallucinations.

Improve testing.

Increase explainability.

Trade-offs

Pros

Reliable

Predictable

Auditable

Cons

More engineering effort.

---

# ADR-006

Title

Use Deterministic Technical Engines

Status

Accepted

Decision

Indicators are calculated in code.

Never by AI.

Reason

Accuracy

Repeatability

Testing

Auditability

---

# ADR-007

Title

AI Never Invents Market Data

Status

Accepted

Decision

AI receives structured evidence only.

Reason

Prevent hallucinations.

Increase trust.

Improve consistency.

---

# ADR-008

Title

Evidence-Based Architecture

Status

Accepted

Decision

Every engine publishes evidence.

Signal Engine consumes evidence.

Reason

Loose coupling.

Independent testing.

Better explainability.

---

# ADR-009

Title

Modular Engine Design

Status

Accepted

Decision

Each domain has its own engine.

Examples

Technical

SMC

Risk

News

Economic

Confidence

Reason

Independent development.

Scalable architecture.

Easy maintenance.

---

# ADR-010

Title

Signal Generation Requires Confluence

Status

Accepted

Decision

Signals are never generated from a single indicator.

Reason

Reduce false positives.

Increase signal quality.

Encourage institutional-style analysis.

---

# ADR-011

Title

WAIT is a Valid Recommendation

Status

Accepted

Decision

The platform may recommend WAIT.

Reason

No trade is often better than a poor trade.

Trade-offs

Pros

Protects users.

Builds trust.

Cons

Fewer signals.

---

# ADR-012

Title

Market Regime Before Strategy Selection

Status

Accepted

Decision

Determine market regime before selecting a strategy.

Reason

Different strategies perform better under different conditions.

---

# ADR-013

Title

Confidence Must Be Explainable

Status

Accepted

Decision

Every confidence score must include strengths and penalties.

Reason

Transparency.

User trust.

Debugging.

---

# ADR-014

Title

Risk Engine Can Reject Signals

Status

Accepted

Decision

The Risk Engine has veto authority.

Reason

Protect users during high-risk conditions.

Examples

Major economic events

Extreme volatility

Low liquidity

---

# ADR-015

Title

Admin Replay Capability

Status

Accepted

Decision

Every AI decision must be replayable.

Reason

Debugging.

Compliance.

Continuous improvement.

---

# ADR-016

Title

API-First Architecture

Status

Accepted

Decision

Every feature is exposed through the API before UI implementation.

Reason

Supports web, mobile, Telegram, and future integrations.

---

# ADR-017

Title

Configuration Over Hardcoding

Status

Accepted

Decision

Strategies, providers, thresholds, and feature behavior should be configurable whenever practical.

Reason

Simplifies maintenance.

Supports future expansion.

Reduces code changes.

---

# ADR-018

Title

Version Everything

Status

Accepted

Decision

Version prompts, AI models, APIs, database schema, engines, and configuration.

Reason

Rollback capability.

Reproducibility.

Historical analysis.

---

# ADR-019

Title

Observability by Default

Status

Accepted

Decision

Every critical service must expose metrics, logs, and health checks.

Reason

Simplifies troubleshooting.

Improves reliability.

Supports proactive monitoring.

---

# ADR-020

Title

Security by Design

Status

Accepted

Decision

Security requirements are integrated into architecture from the beginning rather than added later.

Reason

Reduce vulnerabilities.

Simplify compliance.

Protect user trust.

---

# Future ADRs

Every major architectural change requires a new ADR.

Existing ADRs should never be overwritten.

If a decision changes:

Old ADR

↓

Superseded

↓

New ADR

This preserves historical context.

---

# ADR Lifecycle

Proposed

↓

Under Review

↓

Accepted

↓

Implemented

↓

Deprecated (Optional)

↓

Superseded (Optional)

---

# ADR-021

Title

Use uv as Python Dependency Manager

Status

Accepted

Context

The backend needs a fast, reproducible, single-source-of-truth dependency management workflow for Python packages and virtual environments.

Decision

Use uv for all backend dependency management (installing, locking, running scripts). `pyproject.toml` is the single source of dependency declarations; `uv.lock` is committed for reproducible installs. `requirements.txt` is no longer used.

Reason

Significantly faster installs and locking than pip.

Single tool for virtualenv creation, dependency resolution, and locking.

Reproducible builds via a committed lockfile.

Growing ecosystem adoption.

Trade-offs

Pros

Fast

Reproducible

Simple developer workflow

Cons

Newer tool than pip, smaller long-term track record.

Future Review

Review if uv adoption stalls or a superior tool emerges.

---

# ADR-022

Title

Enforce Uniqueness on OAuthAccount (provider, provider_user_id)

Status

Accepted

Context

docs/03_DATABASE_DESIGN.md §3 defines the `oauth_accounts` table but does not specify a uniqueness constraint on the combination of `provider` and `provider_user_id`.

Decision

Add a unique constraint on `(provider, provider_user_id)` in the `oauth_accounts` table.

Reason

Without this constraint, the same external OAuth identity (e.g. the same Google account) could be linked to a ClaudeTrading account more than once, or linked inconsistently across concurrent requests, producing duplicate or ambiguous account-linking records.

This is an inferred correctness requirement, not an explicit item in docs/03 - recorded here per CLAUDE.md's "never invent architecture" rule so schema decisions beyond the literal documentation stay traceable.

Trade-offs

Pros

Prevents duplicate/ambiguous OAuth identity links.

Matches standard practice for OAuth account-linking tables.

Cons

None identified; a unique constraint on this pair has no legitimate case for duplication.

Future Review

Revisit if a provider requires multiple linked identities per (provider, provider_user_id) pair (not currently anticipated).

---

# ADR-023

Title

Hash Refresh Tokens with SHA-256, Distinct from Argon2id Password Hashing

Status

Accepted

Context

docs/23_AUTHENTICATION_AND_RBAC.md §6 requires sessions to be tracked and revocable, and `UserSessionRepository.get_by_refresh_token_hash` looks up a session by an exact hash match on the presented refresh token. docs/23 does not specify a hashing algorithm for this. Argon2id (used for passwords per docs/23 §7) is salted per-hash and designed to be verified against a known plaintext, not looked up by equality - it cannot support this access pattern.

Decision

Hash refresh tokens with SHA-256 (`app.core.security.hash_token`) for storage in `UserSession.refresh_token_hash` and for lookup. Continue using Argon2id exclusively for password hashing.

Reason

Refresh tokens are high-entropy, randomly generated JWTs (not low-entropy user secrets), so a fast deterministic hash is appropriate and enables the required exact-match session lookup. Argon2id remains reserved for passwords, where slow, salted hashing defends against offline brute-force of user-chosen secrets.

Alternatives Considered

Option A: Store refresh tokens in plaintext - rejected, a database read would leak valid session tokens.

Option B: Use Argon2id for refresh tokens too - rejected, salted hashes cannot be looked up by equality without also storing the plaintext or salt separately, defeating the purpose.

Option C: SHA-256 (chosen) - deterministic, fast, appropriate for high-entropy tokens.

Trade-offs

Pros

Enables O(1) session lookup by hash.

Keeps password hashing (Argon2id) and token hashing (SHA-256) each suited to their own threat model.

Cons

SHA-256 alone would be unsuitable for low-entropy secrets; must not be reused for passwords.

Consequences

Positive

Session/refresh-token lookups remain a simple indexed equality query.

Negative

None identified; this is inferred beyond the literal text of docs/23, recorded here per CLAUDE.md's "never invent architecture" rule (same practice as ADR-022).

Future Review

Revisit if refresh tokens are ever generated with lower entropy, or if a token-revocation-by-`jti` scheme (see BACKLOG.md) replaces hash-based session lookup.

---

# ADR-024

Title

Enforce Uniqueness on PriceCandle (asset_id, timeframe, timestamp)

Status

Accepted

Context

docs/03_DATABASE_DESIGN.md §5 specifies an index on `price_candles(asset_id, timeframe, timestamp)` but does not state that the combination must be unique. docs/34_DATA_PROVIDER_SPECIFICATION.md's "Validation" section explicitly requires "Duplicate Detection" for market data, and a candle for a given asset/timeframe/timestamp is logically singular - two rows for the same instant would be ambiguous, not a legitimate case of multiple valid candles.

Decision

Add a unique constraint on `(asset_id, timeframe, timestamp)` in the `price_candles` table. Ingestion (`PriceCandleRepository.upsert`) treats a write to an existing key as a correction (overwrite the OHLCV values), not a rejected duplicate - this handles providers that revise a still-forming candle, and makes re-running a collection job safe to retry.

Reason

Without this constraint, a retried or overlapping collection window could insert duplicate rows for the same candle, corrupting downstream indicator calculations and historical queries.

This is an inferred correctness requirement, not an explicit item in docs/03 - recorded here per CLAUDE.md's "never invent architecture" rule, following the ADR-022/ADR-023 precedent for schema decisions beyond the literal documentation.

Alternatives Considered

Option A: No uniqueness constraint, dedupe only in application logic before insert - rejected, this can't prevent duplicates from concurrent/overlapping collection runs at the database level.

Option B: Unique constraint with hard rejection (reject the whole write on conflict) - rejected, providers legitimately revise still-forming candles, so an overwrite-on-conflict (upsert) is more useful than an error.

Option C (chosen): Unique constraint + upsert-on-conflict in the repository.

Trade-offs

Pros

Prevents duplicate/ambiguous candle rows.

Makes ingestion idempotent and safe to retry.

Cons

None identified; a unique constraint on this triple has no legitimate case for duplication.

Future Review

Revisit if a future provider needs to store multiple revisions of the same candle rather than overwriting (not currently anticipated).

---

# ADR-025

Title

Provider-Agnostic Daily Request-Quota Enforcement in RateLimitedProvider

Status

Accepted

Context

Phase 3.5's `RateLimitedProvider` (docs/40) only enforced a requests-per-minute token bucket. Twelve Data's free tier (the first real provider, Phase 3B) is capped at both 8 requests/minute *and* 800 requests/day - the per-minute bucket alone does not prevent exceeding the daily cap, since even a single actively-scheduled asset/timeframe combination running every minute would reach 1,440 requests/day, well over the daily limit, while staying comfortably under the per-minute cap the whole time.

Decision

Extend `RateLimitedProvider` with an optional `requests_per_day` parameter, tracked against a UTC calendar-day boundary (reset at UTC midnight). Once exhausted, raise `DailyQuotaExceededError` (a `TransientProviderError` subclass, carrying `provider`/`used`/`limit`/`reset_at` for observability) rather than sleeping until the next day - `MarketDataService`'s existing retry/failover logic already handles a `TransientProviderError` sensibly (moves on to the next configured provider, or simply yields no new candles for that collection cycle) without needing new orchestration logic. The daily cap remains entirely inside the decorator - `MarketDataService` and every provider implementation stay unaware of it, consistent with Phase 3.5's original decision to keep rate limiting out of the orchestration layer.

Reason

Sleeping until a daily quota resets could stall a Celery task for hours, which is far worse than failing fast and letting the existing failover/retry path decide what to do next. Raising also makes the daily-exhaustion event observable (structured log via `MarketDataService`'s existing per-call logging) rather than a silent multi-hour pause.

Alternatives Considered

Option A: Sleep until the next UTC day, mirroring the per-minute token bucket's blocking behavior - rejected, an hours-long block inside a Celery task is operationally unacceptable and defeats the purpose of a scheduled, bounded collection cycle.

Option B: Track the daily budget inside each provider implementation instead of the shared decorator - rejected, this would require every provider to reimplement the same bookkeeping, exactly the duplication `RateLimitedProvider` exists to avoid.

Option C (chosen): Daily budget tracked in `RateLimitedProvider`, raising `DailyQuotaExceededError` once exhausted.

Trade-offs

Pros

Prevents exceeding a provider's daily quota regardless of how many assets/timeframes are scheduled against it.

Fails fast and observably instead of blocking silently for hours.

No provider implementation needs to know about daily limits.

Cons

Assumes a UTC-midnight reset boundary - if a provider's actual reset time differs (e.g. a rolling 24h window, or a non-UTC reset), this could under- or over-estimate remaining quota near the boundary. Not currently known to be an issue for Twelve Data specifically; revisit if it is.

Future Review

Revisit if a provider's actual quota-reset behavior is confirmed to differ from a UTC calendar day, or if quota metadata returned by a provider's own API (e.g. a `X-RateLimit-Remaining`-style header) becomes available and should take precedence over locally-tracked counting.

---

# ADR-026

Title

Isolate Raw HTTP Transport Behind a Dedicated Client Per Provider

Status

Accepted

Context

`TwelveDataProvider` (Phase 3B, docs/40/docs/41) needs to make real HTTP requests. Two concerns are tangled together in "call a market-data provider over HTTP": (1) the mechanics of sending a request and getting a response back - base URL, auth header, timeout, network-level failure handling, JSON parsing - and (2) interpreting *that specific provider's* response shape and error codes into the shared `MarketDataProviderError` hierarchy. Neither docs/38 nor docs/40 (both written before any real HTTP-calling provider existed) specified how to split these.

Decision

Every provider that talks to a real HTTP API gets its own dedicated, thin transport class (e.g. `TwelveDataHttpClient`) that does *only* concern (1): perform the request, return `(status_code, json_body)`, and raise a single provider-specific transport exception (e.g. `TwelveDataTransportError`) for network-level failures (timeouts, connection errors, malformed response bodies). It never inspects the provider's own success/error envelope. The provider class itself (`TwelveDataProvider`) owns concern (2) entirely - classifying `(status_code, json_body)` into `TwelveDataAuthenticationError`/`TwelveDataQuotaExceededError`/`TwelveDataInvalidSymbolError`/etc., all subclassing the shared `TransientProviderError`/`PermanentProviderError` categories (docs/40 §5). The transport class accepts an injectable `httpx.BaseTransport`, so tests can substitute `httpx.MockTransport` and never make a real network call (docs/40 §10) - this was the specific requirement that made the split worth doing explicitly rather than leaving it implicit.

Reason

Keeping HTTP mechanics and response-schema interpretation in the same class makes both harder to test and harder to reason about - a test exercising "does this provider correctly classify a 429 as retryable" shouldn't also need to deal with real socket-level mocking, and a test exercising "does the client handle a connection timeout" shouldn't need to know anything about Twelve Data's JSON error shape. Splitting them mirrors the same instinct already applied elsewhere in this codebase - `CandleValidator` isolated from `MarketDataService`'s orchestration (Phase 3.5), `RateLimitedProvider` isolated from provider logic (Phase 3.5) - of keeping a single, narrow, testable responsibility per component rather than one class doing several things adequately.

Alternatives Considered

Option A: One class per provider handling both transport and classification - rejected, this is what Phase 3B avoided; harder to unit-test the classification logic in isolation from real HTTP mechanics.

Option B: A single, fully generic shared HTTP client for all providers - rejected, different providers have different auth schemes, base URLs, and response envelopes; a "generic" client would either leak provider-specific branching back into shared code, or become a thin wrapper providing no real value over just using `httpx.Client` directly per provider (which is what this ADR chooses, just made explicit and named).

Option C (chosen): One dedicated, thin transport class per provider, injectable for testing, with all classification logic left to the provider class itself.

Trade-offs

Pros

Classification logic (the part most likely to need careful testing and to evolve as new error cases are discovered) is testable without any real network dependency.

Each provider's transport class stays trivial - there's very little to get wrong in "send a request, return status+body, wrap network errors."

Consistent, easy-to-follow pattern for whichever provider comes after Twelve Data.

Cons

One extra small class per HTTP-calling provider - a minor amount of additional structure for what could, for a single provider, be inlined. Judged worth it given docs/40 explicitly anticipates more providers being added later.

Future Review

Revisit if enough providers accumulate near-identical transport classes that a genuinely shared base (e.g. a small `HttpProviderTransport` base class handling the common `httpx.Client` construction pattern) becomes worth extracting - not done now, to avoid a premature abstraction over a single example.

---

# ADR-027

Title

Technical Analysis Engine Is Stateless (No Persisted Snapshot Table)

Status

Accepted

Context

Phase 4A's Technical Analysis Engine (docs/08, docs/42) synthesizes trend/strength/technical-score/support-resistance from candles and indicators. docs/03 has no table for this computed output (only `indicator_results` for raw values, built in Phase 3A). Two options existed: persist each computed analysis as a new table/migration, or compute it fresh on every request.

Decision

`TechnicalAnalysisEngine` is fully stateless. `analyze()` and `analyze_multi_timeframe()` recompute trend/score/support-resistance from live `price_candles` and freshly-calculated indicators (via the existing `app/indicators` registry, not persisted `indicator_results` rows) on every call. No new table, no migration.

Reason

Avoids a second source of truth (a stored snapshot could disagree with what fresh computation would produce, with no clear rule for which is authoritative) and avoids staleness (a persisted snapshot would only be as fresh as its last computation, whereas an on-demand request should reflect the current market state). The existing indicator functions are already fast (proven in Phase 3A), so recomputation cost is low. The future AI Orchestrator (Phase 6, per docs/07) is expected to call this engine directly rather than read a stored result.

Alternatives Considered

Option A: Persist every computed analysis in a new `technical_analysis_snapshots` table - rejected, adds a migration and a second source of truth for no clear benefit at this phase, and nothing downstream needs historical technical-analysis snapshots yet.

Option B (chosen): Fully stateless, computed fresh per request.

Trade-offs

Pros

No schema/migration needed.

Guaranteed freshness - no staleness window between a scheduled computation and a request.

Single source of truth (candles + indicators), not two.

Cons

Every request recomputes rather than reading a cached row - acceptable given docs/08 §13's performance target and the existing indicator functions' proven speed.

No historical audit trail of past technical-analysis snapshots.

Future Review

Revisit if the AI Orchestrator (Phase 6) or a future audit/replay requirement (ADR-015's "Admin Replay Capability" is about AI decisions specifically, not this deterministic engine, but the same instinct could extend here) needs historical technical-analysis snapshots, not just the current one.

---

# ADR-028

Title

Definitive Technical Scoring Formula (100-Point Breakdown)

Status

Accepted

Context

docs/08 §9 gives an illustrative scoring example (EMA Alignment +20, MACD Bullish +15, ADX Strong +15, RSI Healthy +10, VWAP Above Price +10, ATR Stable +5) that sums to 75, not the same section's stated "Maximum Technical Score: 100" - an internal inconsistency, not just an incomplete example. A complete, definitive formula was needed.

Decision

A 100-point breakdown across seven components, implemented in `app/services/technical_analysis/scoring_engine.py`:

- Trend alignment: up to 25 (moving-average alignment score, docs/42 §7)
- Trend strength: up to 15 (ADX-derived, docs/42 §9)
- Momentum: up to 15 (MACD direction agreement with trend)
- Oscillator: up to 15 (RSI/Stochastic RSI/CCI health)
- Volume: up to 15 (VWAP position agreement with trend)
- Volatility: up to 10 (Bollinger Band state)
- Support/Resistance: up to 5 (proximity context available)

Each detected conflict (`ConflictAnalyzer`) subtracts a fixed 10 points, floored at 0 overall (never negative). `ScoreBreakdown` reports every component separately, not just the total (Phase 4A refinement - explainability for future AI reasoning).

Reason

docs/08 §9's example could not be implemented as-is (it doesn't reach its own stated maximum), so a complete formula had to be designed rather than merely filled in. Distributing points by "which factor family" (trend/momentum/oscillator/volume/volatility/support-resistance) rather than by individual indicator keeps the breakdown meaningful and stable even as individual indicator interpretations are refined later.

Alternatives Considered

Option A: Keep docs/08 §9's exact weights and simply accept a max of 75 - rejected, contradicts the doc's own stated maximum and under-uses momentum/oscillator/volume signal.

Option B (chosen): A complete, documented 100-point breakdown per factor family, with per-conflict penalties.

Trade-offs

Pros

Actually reaches the documented maximum of 100.

Explainable per-factor breakdown, not just a single opaque number.

Cons

The exact point allocations (25/15/15/15/15/10/5) are a considered but ultimately somewhat arbitrary judgment call, like docs/08's own example was - not derived from a backtest or statistical model.

Future Review

Revisit the weight allocation once real trading outcomes (via the future Signal Engine, Phase 6) can be correlated against these scores - this is a starting point, not a tuned model.

---

# ADR-029

Title

Magnitude-Aware Rounding Heuristic for Round Numbers / Psychological Levels

Status

Accepted

Context

docs/08 §6 names "Round Numbers" and "Psychological Levels" as support/resistance categories but doesn't define how to compute them. A hardcoded per-symbol table (e.g. "EURUSD rounds to 0.0050, XAUUSD rounds to 5.0") wouldn't generalize to new assets without ongoing maintenance.

Decision

`support_resistance_analyzer._round_number_levels` computes a step size proportional to the current price's order of magnitude (`10^floor(log10(price)) / 20`), rounding to the nearest such step above and below the current price - e.g. ~0.005 for a ~1.10 forex pair, ~100 for a ~2400 gold/index price - rather than a per-symbol lookup table.

Reason

A magnitude-based heuristic generalizes automatically to any asset's price scale without needing a maintained table entry per symbol, consistent with docs/38/40/41's preference for adapter logic over persisted/hardcoded per-asset mapping tables where a general rule suffices.

Alternatives Considered

Option A: Hardcoded per-symbol step table - rejected, doesn't scale to new assets without maintenance, the exact failure mode this project has repeatedly avoided elsewhere (docs/38 §3, docs/41 §3).

Option B (chosen): Magnitude-aware proportional step size.

Trade-offs

Pros

Generalizes to any asset/price scale automatically.

No maintenance burden as new assets are added.

Cons

The specific divisor (÷20) is a considered but somewhat arbitrary constant, not derived from market-microstructure research per asset class.

Future Review

Revisit if a specific asset class's real-world round-number conventions (e.g. crypto's preference for round numbers at different scales than forex) are found to diverge meaningfully from this generic heuristic.

---

# ADR-030

Title

Multi-Timeframe Weighted-Combination Algorithm

Status

Accepted

Context

docs/08 §8 gives one narrative example (Daily Bullish, H4 Bullish, H1 Pullback, M15 Bullish → "Bullish Continuation") establishing that higher timeframes carry more weight, but not a general algorithm for combining four timeframes' trend directions into one verdict.

Decision

Weighted combination scoped to exactly the four timeframes docs/08 §8 names - D1 (weight 40), H4 (30), H1 (20), M15 (10), summing to 100, mirroring the scoring engine's pattern. Each timeframe's trend contributes +weight (bullish), -weight (bearish), or 0 (sideways) to a net total; the ratio of net-to-max-possible determines the verdict: ≥0.5 → `bullish_alignment`, ≤-0.5 → `bearish_alignment`, otherwise → `mixed`. Implemented in `app/services/technical_analysis/multi_timeframe_analyzer.py`.

Reason

A ±0.5 threshold requires a genuine majority (not just any positive lean) before declaring full alignment, which matches the intent of docs/08 §8's example (all four timeframes agreeing, or a clear majority with only a "pullback" dissenting) rather than letting a single dissenting higher-timeframe vote be overridden by a bare plurality of lower-timeframe votes.

Alternatives Considered

Option A: Simple majority vote (3 of 4 agree) ignoring weight - rejected, contradicts docs/08 §8's explicit statement that "Higher timeframe always has greater weight."

Option B (chosen): Weighted net score against a 0.5 alignment threshold.

Trade-offs

Pros

Directly reflects the documented "higher timeframe = more weight" rule.

A single dissenting timeframe (like docs/08's own "H1 Pullback" example) doesn't prevent an otherwise-clear alignment.

Cons

The exact weights (40/30/20/10) and the 0.5 threshold are considered judgment calls, not derived from a formal model.

Future Review

Revisit the weights/threshold alongside ADR-028's scoring weights, once real outcomes can inform tuning (Phase 6+).

---

# ADR-031

Title

Technical Analysis Produces Evidence, Not Trading Signals

Status

Accepted

Context

The Technical Analysis Engine (Phase 4A) computes trend direction, strength, a technical score, and support/resistance levels - output that could superficially resemble a trading recommendation. ADR-005 ("Separate AI from Business Logic") and ADR-006 ("Use Deterministic Technical Engines") already establish that indicators are calculated in code, never by AI, but neither explicitly states what this specific engine's output *is* and *is not* for.

Decision

The Technical Analysis Engine produces **structured evidence only** - `TechnicalAnalysisResult`/`MultiTimeframeResult` (trend, strength, score breakdown, support/resistance, warnings). It never produces a BUY/SELL/WAIT recommendation, an entry/stop-loss/take-profit level, or any other trading decision. It is fully deterministic - no AI, no LLM, no probabilistic reasoning anywhere in `app/services/technical_analysis/`. Generating trading decisions from this (and other engines') evidence is explicitly the future Signal Engine's responsibility (docs/30 Phase 6), not this engine's.

Reason

Making this explicit (rather than relying on it being implied by ADR-005/006) matters specifically for this engine because its output - a 0-100 "technical_score" and a directional "trend" - is the closest thing in the codebase so far to something that *looks* like a recommendation. Future contributors (or a future AI Orchestrator integration) must not conflate "high technical_score, bullish trend" with "a signal to buy" - that inference, if made, belongs to the Signal Engine, which will combine this evidence with SMC/News/Economic/Risk evidence from other engines (docs/07 §3's pipeline) before any recommendation is generated.

Alternatives Considered

Option A: Leave this implicit, relying on ADR-005/006 and docs/08 §1's "DOES NOT generate BUY or SELL signals" - rejected, given how easily a "technical_score" could be mistaken for a readiness-to-trade signal by a future integrator skimming the code rather than the docs.

Option B (chosen): An explicit ADR stating the boundary plainly, alongside docs/08 §1's existing statement.

Trade-offs

Pros

Removes ambiguity for whoever builds the Signal Engine (Phase 6) or AI Orchestrator integration (also Phase 6) about what this engine's output means and doesn't mean.

Cons

None identified - this is a clarifying, not a functional, decision.

Future Review

Revisit only if the project's phase boundaries themselves change (e.g. if a future decision merges signal generation into this engine, which would require superseding this ADR explicitly, not just quietly building around it).

---

# ADR-032

Title

SMC Engine Persists Detected Structures (Contrast with ADR-027)

Status

Accepted

Context

The Technical Analysis Engine (Phase 4A, ADR-027) is deliberately stateless - no documented table existed for it, and its output is a point-in-time indicator snapshot with no lifecycle. The SMC Engine (Phase 4B) faces a different situation: docs/03 §7 already specifies an `smc_events` table, and SMC concepts (order blocks, FVGs, liquidity zones) have genuine lifecycle state - fresh, then touched, then mitigated or invalidated - that a stateless recompute-every-time design would discard.

Decision

`SMCEngine` persists detected/updated structures to `smc_events` on every `analyze()` call, de-duplicated against existing rows by natural key (`asset_id`, `timeframe`, `event_type`, `detected_at`) so repeated calls update in place rather than insert duplicates. Each call is bounded to the most recent 500 candles (`_DEFAULT_LOOKBACK`), keeping cost from growing with total asset history even without a full delta-only incremental scan.

Reason

Reversing ADR-027's stateless precedent for this specific engine is justified by two independent facts, not a general preference for persistence: the table is already documented, and the domain concepts are inherently stateful in a way Technical Analysis's indicators are not.

Alternatives Considered

Option A: Stay fully stateless, like Technical Analysis - rejected, would require re-deriving a zone's touch/mitigation history from scratch on every request, discarding information docs/03 §7 already expects to be stored.

Option B (chosen): Persist to `smc_events`, bounded-window analysis, natural-key de-duplication.

Trade-offs

Pros

Zone lifecycle (fresh/touched/mitigated/invalidated/archived) survives across requests, matching what `smc_events` was designed to store.

Bounded-window analysis keeps repeated calls fast without the complexity of a full delta-only scan.

Cons

Not a true incremental scan - each call still re-examines the full bounded window, not just genuinely new candles (see ADR-032's companion note in docs/43 §15).

Future Review

Revisit once real-world history sizes/request volumes justify the added complexity of a true delta-only incremental scan.

---

# ADR-033

Title

`smc_events` Zone Rows Are Mutable, Not Append-Only

Status

Accepted

Context

Every other table with a temporal dimension in this project (`price_candles`, `indicator_results`, `audit_logs`) is append-only/immutable once written (`CreatedAtMixin`, single timestamp). Zone-type SMC concepts (order blocks, FVGs, liquidity zones) don't fit that shape - the same detected zone's state (touched, mitigated, broken) genuinely changes over time as later candles interact with it.

Decision

`SMCEvent` rows for zone-type `event_type`s are mutable: the same row's `status` and `context` (JSON) update in place via `SMCEventRepository.update_status`/direct mutation, looked up by a natural key rather than re-inserted per lifecycle transition. A `status` column (`SMCEventStatus`: ACTIVE/MITIGATED/INVALIDATED/ARCHIVED, ADR-037) was added beyond docs/03 §7's literal field list specifically to make "give me all ACTIVE order blocks" a plain indexed filter rather than a JSON-operator query. Rows are never deleted - even ARCHIVED zones remain queryable.

Reason

Modeling a zone as a sequence of append-only "transition" rows (matching the rest of the project's convention) would require inventing a correlation key linking multiple rows to "the same zone," adding complexity with no benefit over simply updating one row - since a zone is a single entity with evolving state, not a sequence of independent discrete facts like a price candle or an audit log entry.

Alternatives Considered

Option A: Append-only transition rows (matching every other table) - rejected, requires an artificial zone-correlation key and produces no benefit for a genuinely single, evolving entity.

Option B (chosen): Mutable rows, looked up by natural key, status column added beyond docs/03's literal spec.

Trade-offs

Pros

Simple 1:1 mapping between a detected zone and a database row.

Efficient filtering by lifecycle state via a plain column, not JSON-operator queries.

Cons

A deliberate, documented inconsistency with every other table's append-only convention - must not be copied elsewhere without the same justification.

Future Review

None expected - this is scoped specifically to zone-type SMC concepts.

---

# ADR-034

Title

Order Block Candle-Pattern Definition

Status

Accepted

Context

docs/09 §8 lists what an Order Block *stores* (zone high/low, mitigated/touched/broken, strength/freshness scores, volume confirmation) but never defines which candle *is* the order block - a genuine ambiguity flagged during Phase 4B planning.

Decision

An order block is the **last opposite-colored candle before the displacement move that produces a BOS** - for a bullish BOS, the last bearish (`close < open`) candle within a 10-candle lookback preceding the break; for a bearish BOS, the last bullish candle. The zone is that candle's high/low. Breaker Blocks (docs/09 §13) are modeled as a lifecycle flag (`is_breaker`/`breaker_confirmed`/`retest_count`) on the same order-block row, not a separate event type - a broken order block and a confirmed breaker are the same zone at different lifecycle stages, not two different structures.

Reason

This is the standard ICT (Inner Circle Trader) definition for an order block and is the only definition consistent with docs/09 §14's confluence example ("Bullish BOS + Bullish Order Block"), which implies the order block causally precedes/produces the BOS rather than being an independent, separately-detected structure.

Alternatives Considered

Option A: Treat Order Blocks and Breaker Blocks as fully independent detectors, each scanning raw candles - rejected, duplicates work and risks producing two rows for what is conceptually one zone across its lifecycle.

Option B (chosen): One candle-pattern definition tied to BOS detection; Breaker Block as a lifecycle flag on the same row.

Trade-offs

Pros

No duplicate zone rows for the same institutional level across its Order Block / Breaker Block lifecycle.

Matches the ICT convention practitioners and docs/09's confluence example both assume.

Cons

The 10-candle lookback limit is a considered but not empirically-derived constant.

Future Review

Revisit the lookback constant if real market data shows meaningful order blocks forming further back from their BOS than 10 candles.

---

# ADR-035

Title

Equal Highs/Lows Magnitude-Aware Tolerance

Status

Accepted

Context

docs/09 §10 requires detecting "Equal Highs" and "Equal Lows" for liquidity-zone purposes but gives no tolerance for what counts as "equal" - two swing highs are essentially never bit-for-bit identical in real price data.

Decision

Two or more swing highs (or lows) within 5 basis points (0.05%) of each other - proportional to price, not a fixed absolute value - are grouped into one equal-highs/equal-lows liquidity zone. Implemented in `app/services/smc/liquidity_analyzer.py`.

Reason

A proportional tolerance generalizes across a ~1.10 forex pair, a ~2400 gold price, and a ~60000 crypto price without a maintained per-asset-class table, mirroring ADR-029's magnitude-aware rounding heuristic for round-number levels - the same category of decision, applied to a different concept.

Alternatives Considered

Option A: Fixed absolute tolerance (e.g. 0.0005 price units) - rejected, meaningless across wildly different price scales (a forex pair vs. a stock index vs. a crypto asset).

Option B (chosen): 5 basis points of price, proportional.

Trade-offs

Pros

Generalizes to any asset's price scale automatically, consistent with ADR-029's precedent.

Cons

5 basis points is a considered but somewhat arbitrary constant, not derived from market-microstructure research per asset class.

Future Review

Revisit alongside ADR-029 if a specific asset class's real liquidity clustering is found to diverge meaningfully from this generic heuristic.

---

# ADR-036

Title

SMC Multi-Timeframe Weights and `smc_score` Are Distinct From Technical Analysis's

Status

Accepted

Context

docs/09 §15 names five priority timeframes (Weekly, Daily, H4, H1, M15) - one more than Technical Analysis's four (D1, H4, H1, M15, ADR-030). docs/09 §14 and §17 also create ambiguity between a "Confluence Score" (§14, max 100) and an "smc_score" (§17) - unclear whether these are the same number, competing scores, or something else.

Decision

SMC's multi-timeframe combination uses its own weight set - W1=35, D1=30, H4=20, H1=10, M15=5 (sum 100) - not a reuse of ADR-030's four-timeframe weights, since the timeframe set itself differs. Confluence (docs/09 §14) is implemented as **one component** feeding a single `smc_score` (via `SMCScoreBreakdown`, mirroring ADR-028's explainable-breakdown pattern), not a second, competing score. `smc_score` and `technical_score` are never combined by either engine - `smc_score` measures institutional-structure evidence strength (zone freshness, structural alignment, confluence), `technical_score` measures indicator agreement (moving averages, oscillators, volume). Combining them, if ever done, is the future Signal Engine's responsibility (docs/30 Phase 6), extending ADR-031's evidence-not-signals boundary to SMC.

Reason

Reusing ADR-030's weights verbatim would silently under-weight or omit the Weekly timeframe docs/09 explicitly names. Treating confluence as a second score (rather than a scoring component) would create two numbers answering overlapping questions with no defined relationship between them - explainability requires exactly one score with a documented breakdown, matching the project's existing ADR-028 precedent.

Alternatives Considered

Option A: Reuse ADR-030's four-timeframe weights unchanged, dropping Weekly - rejected, contradicts docs/09 §15's explicit five-timeframe priority list.

Option B: Confluence Score and SMC Score as two independent, separately-returned numbers - rejected, no documented relationship between them would leave API consumers to guess which one matters.

Option C (chosen): New five-timeframe weight set; confluence as one `SMCScoreBreakdown` component.

Trade-offs

Pros

Matches docs/09 §15's five-timeframe list exactly.

One explainable score, consistent with ADR-028's established breakdown pattern.

Clear, documented boundary preventing `smc_score`/`technical_score` conflation.

Cons

The specific weight allocation (35/30/20/10/5) is a considered judgment call, not derived from a formal model.

Future Review

Revisit the weights alongside ADR-028/ADR-030 once real outcomes can inform tuning (Phase 6+).

---

# ADR-037

Title

SMC Event Lifecycle

Status

Accepted

Context

Phase 4B's persistence decision (ADR-032) requires a defined set of lifecycle states for mutable zone-type `smc_events` rows (ADR-033), and explicit rules for how a zone moves between them, so historical SMC events are never deleted even once resolved.

Decision

Four lifecycle states, stored in `SMCEvent.status` (`SMCEventStatus`):

```
ACTIVE ──▶ MITIGATED ──▶ ARCHIVED
   └────▶ INVALIDATED ──▶ ARCHIVED
```

- ACTIVE: untouched since detection.
- MITIGATED: price closed within the zone (order blocks/FVGs) or the level was swept (liquidity).
- INVALIDATED: price closed cleanly through the zone's far side (order blocks only).
- ARCHIVED: resolved (MITIGATED/INVALIDATED) for more than 30 days (`_ARCHIVE_AFTER` in `smc_engine.py`) - a housekeeping transition applied on each `analyze()` call, never a deletion.

BOS, CHOCH, and swing-point classification events have no MITIGATED/INVALIDATED transition (they are point-in-time facts) - they remain ACTIVE until archived by age alone.

Reason

An explicit, small, closed set of states and transitions (rather than an open-ended free-text status) makes "is this zone still relevant" a simple, indexed filter for API consumers and future engines, while the never-delete/archive-only rule preserves historical SMC events for audit, backtesting, and future ML validation (docs/09 §22) without unbounded row growth going unacknowledged (ARCHIVED rows are excluded from the default `list_for_asset_timeframe` view, though never removed).

Alternatives Considered

Option A: Two states only (active/resolved) - rejected, loses the meaningful distinction between "worked as expected" (mitigated) and "proven wrong" (invalidated), which future engines (Signal Engine, ML validation) will likely want to distinguish.

Option B: Delete resolved zones after some period - rejected outright per explicit instruction to never delete historical SMC events.

Option C (chosen): Four states, archive-not-delete, as described above.

Trade-offs

Pros

Small, closed, indexed state set - simple filtering, no free-text status drift.

Full historical record preserved for future backtesting/ML work (docs/09 §22).

Cons

The 30-day archive threshold is a considered but not empirically-derived constant, and is time-based rather than candle-count-based (so it behaves differently across timeframes in terms of "how many candles" it represents).

Future Review

Revisit the archive threshold once real usage patterns (or the future Signal Engine's needs) clarify how long a resolved zone remains analytically relevant.

---

# ADR-038

Title

Market Regime Engine is Stateless

Status

Accepted

Context

Phase 4C needed a persistence decision, as SMC (ADR-032) and Technical Analysis (ADR-027) each did. docs/03 has no `market_regime`/`regime_events` table - unlike SMC's situation, matching Technical Analysis's instead.

Decision

`MarketRegimeEngine` persists nothing. Every call to `analyze()`/`analyze_multi_timeframe()` fetches recent candles, calls `TechnicalAnalysisEngine.analyze()` and `SMCEngine.analyze()` (each exactly once), runs the regime analyzers, and returns a plain in-memory result. No new database table exists for this phase.

Reason

A regime classification is a fresh synthesis of evidence two other engines have already computed and (in SMC's case) already persisted - it has no genuine per-zone lifecycle of its own, unlike an Order Block or FVG. Recomputing it is cheap precisely because the expensive detection work lives upstream.

Alternatives Considered

Option A: Persist regime classifications, mirroring SMC's ADR-032 - rejected, no documented table exists, and a regime classification has no lifecycle state to track (it doesn't get "mitigated" or "touched" the way a zone does).

Option B (chosen): Stateless, matching ADR-027's precedent.

Trade-offs

Pros

No new table/migration/repository for something with no genuine lifecycle.

Consistent with the "no table documented -> stateless" pattern already established.

Cons

No persisted regime history for future backtesting without re-running the engine over historical candles.

Future Review

Revisit if a future phase (backtesting, Confidence Engine) needs queryable regime history rather than point-in-time recomputation.

---

# ADR-039

Title

Regime Classification Precedence Order

Status

Accepted

Context

docs/16 §3 lists eleven possible regime values but never states a rule for choosing among them when multiple conditions hold simultaneously (e.g. a strong bullish trend during high volatility near a breakout) - a genuine missing deterministic rule.

Decision

Per Phase 4C's approved refinement: every candidate regime's confidence is evaluated first (`RegimeClassifier.build_candidates`), independent of precedence. Candidates below `MIN_CONFIDENCE_TO_QUALIFY` (60.0, matching docs/16 §14's confidence-band boundary) are discarded. Only among the qualifying survivors is this precedence order applied: Reversal > Breakout > Distribution/Accumulation > Trending Bullish/Bearish > Pullback > Ranging > High/Low Volatility > Uncertain (fallback).

Reason

Evaluating confidence before applying precedence (rather than a naive "first matching condition wins" scan) reduces false positives - a weak, barely-qualifying Reversal signal should not automatically outrank a strong, clearly-qualifying Trending Bullish signal just because Reversal is earlier in the list; both must clear the confidence bar first, and only then does precedence break ties among genuine candidates.

Alternatives Considered

Option A: First-match-wins scan through the precedence order, no confidence-qualification step - rejected per Phase 4C's explicit refinement request, since it would let a barely-detected condition outrank robust evidence lower in the list.

Option B (chosen): Confidence-qualify first, precedence second.

Trade-offs

Pros

Reduces false positives from weak evidence in a high-precedence category.

Precedence order remains simple and fully documented, not a black-box weighted vote.

Cons

The precedence order itself, and the 60.0 qualification threshold, are considered starting points, not derived from a formal model.

Future Review

Revisit the precedence order and threshold once real classification outcomes can inform tuning.

---

# ADR-040

Title

Accumulation/Distribution Deterministic Definition

Status

Accepted

Context

docs/16 §9/§10 give characteristics ("Institutional Buying/Selling Evidence," "Increasing Volume," "Sideways Movement") but no algorithm for computing an Accumulation Score/Distribution Score.

Decision

Accumulation score sums: range confirmation (40 pts) + increasing volume trend (30 pts, recent-half vs. baseline-half candle volume average) + "institutional buying evidence" (30 pts) - defined as an ACTIVE bullish SMC Order Block, or a **sell-side** liquidity sweep. Distribution score mirrors this with bearish Order Blocks / **buy-side** sweeps. Implemented in `app/services/market_regime/accumulation_distribution_analyzer.py`.

Reason

A liquidity sweep's directionality has a standard, well-known interpretation in Smart Money Concepts practice: a sell-side sweep (price wicks below an old low then reverses up) represents smart money buying from retail stop-losses - an accumulation signal - and a buy-side sweep is the mirror (distribution). Reusing SMC's already-persisted Order Block/sweep evidence avoids re-scanning candles for institutional footprints SMC has already detected.

Alternatives Considered

Option A: Re-scan raw candles for volume/price-action patterns independent of SMC's evidence - rejected, duplicates detection work SMC already performs and persists.

Option B (chosen): Reuse SMC's Order Block/liquidity-sweep evidence with the standard ICT sweep-directionality interpretation.

Trade-offs

Pros

No duplicated institutional-footprint detection logic.

Reuses evidence practitioners already understand semantically.

Cons

The specific point weights (40/30/30) and the 1.1x volume-increase threshold are considered starting points, not derived from a formal model.

Future Review

Revisit the weights/threshold once real outcomes can inform tuning, alongside ADR-028/ADR-036.

---

# ADR-041

Title

Pullback Depth Classification (Distinct from SMC's Multi-Timeframe Pullback)

Status

Accepted

Context

docs/16 §11 requires classifying pullback depth (Healthy/Deep/Potential Reversal) but gives no measurement algorithm. SMC already has its own "Pullback" concept (docs/09 §16, ADR-036) - a **multi-timeframe** classification for when a lower timeframe disagrees with a higher timeframe's structure. These are easily conflated but answer different questions.

Decision

Market Regime's Pullback Depth is a **single-timeframe** retracement-depth measurement: using the most recently classified SMC swing high/low (from `MarketStructureEvidence.classifications`, not re-detected), measure how far current price has retraced against the dominant trend as a fraction of that swing's range. Fibonacci-style bands: ≤0.382 Healthy, ≤0.618 Deep, beyond that Potential Reversal. Implemented in `app/services/market_regime/pullback_reversal_analyzer.py`.

Reason

The two "Pullback" concepts are legitimately different (one about timeframe agreement, one about retracement magnitude within one timeframe) and both are useful - renaming either to avoid the name collision would obscure their docs/09/docs/16 origins. Explicit documentation of the distinction (here and in docs/44 §9) prevents future confusion.

Alternatives Considered

Option A: Reuse SMC's multi-timeframe Pullback flag directly as Market Regime's Pullback evidence - rejected, answers a different question (timeframe agreement, not retracement depth) and docs/16 §11 explicitly wants a depth classification.

Option B (chosen): A new, single-timeframe retracement-depth measurement, explicitly distinguished from SMC's concept in documentation.

Trade-offs

Pros

Answers docs/16 §11's actual question (how deep is this pullback) rather than repurposing an unrelated multi-timeframe signal.

Reuses SMC's already-classified swing points rather than re-detecting them.

Cons

The Fibonacci-style band boundaries (0.382/0.618) are a considered but not empirically-derived convention, and docs/16 never mentions Fibonacci levels itself.

Future Review

Revisit the band boundaries once real outcomes can inform tuning.

---

# ADR-042

Title

Regime Confidence is Distinct from `technical_score`/`smc_score`; "Uncertain" Fallback Semantics

Status

Accepted

Context

docs/16 §14 gives a confidence-banding table (95-100 Extremely Reliable ... below 60 Uncertain) but doesn't clarify whether this is a third scoring system alongside `technical_score`/`smc_score`, or something conceptually different. Separately, docs/16 §3 lists "Uncertain" as one of eleven regimes, while §14 implies it's simply what any regime is called below 60 confidence - these readings conflict unless resolved.

Decision

The Market Regime Engine produces `RegimeConfidenceBreakdown` (deliberately not named "*Score*" per Phase 4C refinement) - `confidence` measures **how reliable this specific classification is** (trend clarity + volatility clarity + structural confirmation, minus stability/conflict penalties), never combined with `technical_score` (indicator agreement strength) or `smc_score` (institutional structure evidence strength). "Uncertain" is exclusively the fallback value returned when no candidate regime clears `MIN_CONFIDENCE_TO_QUALIFY` (ADR-039) - it is never a positively-detected condition in its own right.

Reason

Three engines now each produce a distinct measure (`technical_score`, `smc_score`, regime `confidence`) answering three different questions. Conflating any of them - or leaving "Uncertain" ambiguous between "a real market state" and "we're not sure" - would undermine the explainability every prior scoring ADR (ADR-028, ADR-036) has established as this project's convention.

Alternatives Considered

Option A: Treat "Uncertain" as a positively-detected regime with its own criteria - rejected, docs/16 never defines what would make a market genuinely "Uncertain" as opposed to simply low-confidence in every other category.

Option B (chosen): "Uncertain" as pure fallback; `confidence` as a distinct, non-competing classification-reliability measure.

Trade-offs

Pros

Removes the docs/16 §3-vs-§14 ambiguity cleanly.

Consistent three-engine separation of concerns (structure evidence vs. indicator evidence vs. classification reliability).

Cons

None identified - this is a clarifying, not a functional, decision.

Future Review

None expected.

---

# ADR-043

Title

Strategy Compatibility and AI Integration Are Documentation Guidance, Not Engine Output

Status

Accepted

Context

docs/16 §16 ("Strategy Compatibility": e.g. "Ranging -> Recommended: Mean Reversion") and §17 ("AI Integration," a narrative example combining regime with reasoning) both describe strategy-selection guidance - arguably a recommendation, which the Core Principle for this phase explicitly forbids ("No BUY/SELL recommendations. The engine classifies market conditions only.").

Decision

Confirmed on Phase 4C approval: §16 and §17 are excluded from `MarketRegimeEngine`'s output entirely. `MarketRegimeResult`/`MarketRegimeResponse` have no `compatible_strategies`, `recommendation`, or narrative field. They remain documentation notes in docs/16 for whichever future engine (Signal Engine, AI Orchestrator - Phase 6) decides what to do with a given regime classification.

Reason

Even an "evidence-only, non-binding" strategy list would still encode an opinion about what should be *done* with a regime, which is squarely the Signal Engine's/AI Orchestrator's job (ADR-005, ADR-008, ADR-031), not this classifier's. Keeping the boundary sharp here mirrors the same boundary already drawn for Technical Analysis (ADR-031) and SMC (implicitly, via evidence-only output).

Alternatives Considered

Option A: Include a non-binding `compatible_strategies` list, framed as descriptive metadata - considered, but rejected as still encoding a recommendation in substance if not in name.

Option B (chosen): Exclude both sections from engine output; retain them purely as documentation guidance.

Trade-offs

Pros

Unambiguous compliance with the "classification only, no recommendations" principle.

Cons

A future Signal Engine will need to independently re-derive strategy compatibility from docs/16 §16's guidance rather than reading it off this engine's response.

Future Review

Revisit only when the Signal Engine (Phase 6) is built and needs this mapping - implemented there, referencing docs/16 §16, not retrofitted onto this engine.

---

# ADR-044

Title

Market Regime Classification Stability

Status

Accepted

Context

Phase 4C's approval requested explicit documentation of hysteresis, minimum confidence before switching regimes, anti-oscillation behavior, and fallback handling - standard concerns for any classifier whose output could otherwise flicker between nearly-tied categories on small input changes. This sits in tension with ADR-038's statelessness decision, since true hysteresis conventionally requires remembering the previous classification.

Decision

Given the engine is stateless (ADR-038), true cross-request hysteresis (comparing to a persisted prior classification) is **not** implemented this phase. Instead, a same-request, fully deterministic anti-oscillation safeguard is implemented in `RegimeClassifier.classify()`:

- **Minimum confidence before switching**: only candidates at or above `MIN_CONFIDENCE_TO_QUALIFY` (60.0) are eligible to win at all (ADR-039).
- **Anti-oscillation margin**: the winning candidate is compared to the next-best *other* qualifying candidate (`runner_up`). If the margin is below `MIN_MARGIN` (10.0), the classification is still reported (no forced downgrade), but `RegimeConfidenceBreakdown.stability_penalty` is reduced proportionally and a `warnings` entry names both candidates near the boundary.
- **Fallback handling**: when no candidate qualifies, `regime` is `Uncertain` (ADR-039/ADR-042) with `confidence` reflecting the absence of any confirmed structural evidence.

Reason

Genuine hysteresis - resisting a *change* from the previously reported regime - needs memory of that previous call, which contradicts ADR-038's stateless decision. Rather than silently ignoring the stability requirement, or quietly reversing the persistence decision to support it, this ADR implements the strongest anti-oscillation safeguard available without persistence: requiring a clear margin of victory within the current evidence window, which still meaningfully dampens flicker on genuinely marginal/tied evidence (the case most likely to flip between adjacent, similarly-priced requests), while being honest that it does not reproduce true request-to-request memory.

Alternatives Considered

Option A: Add a minimal persisted "last regime" cache (not full event history) specifically to support true hysteresis - considered, but rejected for this phase since it would partially reverse ADR-038 for a benefit not yet demonstrated to be needed; revisitable if real request patterns show flip-flopping.

Option B (chosen): Same-request margin-based anti-oscillation, explicitly documented as distinct from true cross-request hysteresis.

Trade-offs

Pros

Fully deterministic and reproducible - the same candle window always produces the same stability outcome.

No persistence added for a benefit not yet observed as necessary.

Cons

Does not prevent flicker across genuinely different candle windows over time (e.g. as new candles roll into the lookback window) the way true hysteresis would.

Future Review

Revisit if real-world usage shows request-to-request regime flicker; the natural next step would be a minimal last-regime cache (per asset/timeframe) specifically for a hysteresis check, without adopting SMC-style full event persistence.

---

# ADR-045

Title

Confidence Engine Is Stateless (No Persisted Snapshot Table)

Status

Accepted

Context

Phase 4D's Confidence Engine (docs/15, docs/45) synthesizes a confidence result from Technical Analysis's, SMC's, and Market Regime's already-computed evidence. As with Technical Analysis (ADR-027) and Market Regime (ADR-038), a choice existed between persisting each computed confidence result or recomputing fresh on every request.

Decision

`AnalysisConfidenceEngine.analyze()`/`analyze_multi_timeframe()` are fully stateless - no new table, no migration. Every call recomputes from fresh Technical Analysis, SMC, and Market Regime results.

Reason

There is no "genuinely evolving single entity" here to justify persistence, the criterion this project has used consistently since SMC's persistence decision (ADR-032, BACKLOG.md §13) - a confidence result is a derived snapshot of three other engines' current state, not an entity with its own lifecycle. Persisting it would create a second source of truth with no clear rule for which is authoritative, the same reasoning ADR-027 already established for Technical Analysis.

Alternatives Considered

Option A: Persist every computed confidence result in a new `confidence_results` table - rejected, same reasoning as ADR-027: no clear benefit at this phase, and nothing downstream needs historical confidence snapshots yet.

Option B (chosen): Fully stateless, computed fresh per request.

Trade-offs

Pros

No schema/migration needed.

Guaranteed freshness - consistent with Technical Analysis's and Market Regime's statelessness.

Single source of truth (the three upstream engines' current output), not two.

Cons

Every request recomputes rather than reading a cached row - acceptable given the upstream engines are already fast enough for Technical Analysis's and Market Regime's own stateless designs.

No historical audit trail of past confidence results.

Future Review

Revisit only if a future phase (e.g. a Signal Engine wanting historical confidence trends) needs persisted confidence history - would need its own ADR, not a quiet addition.

---

# ADR-046

Title

Confidence Scoring Algorithm - Modular Weighted Components

Status

Accepted

Context

docs/15 v1.0's original scoring design assumed six weighted inputs (Technical Analysis, SMC, Economic Calendar, News Sentiment, Risk Management, Market Regime), three of which don't exist yet (Phase 5/6). A concrete, implementable formula was needed for the three engines that do exist, without hard-coding an assumption that no more will ever be added.

Decision

Seven weighted components, implemented in `app/services/analysis_confidence/confidence_aggregator.py`:

- Technical Analysis alignment: 25 (`technical_score / 100 * 25`)
- SMC alignment: 25 (`smc_score / 100 * 25`)
- Market Regime confirmation: 20 (`confidence / 100 * 20`)
- Cross-engine agreement: 20 (`agreement_ratio * 20`)
- Data completeness: 5
- Freshness: 5
- Conflict penalty: floored at -15

`combine()` accepts a list of named `WeightedComponent(name, score)` values rather than positional arguments, so Phase 5/6 (News Sentiment, Economic Calendar, Risk Management) can add new named components by extending the component list and `ConfidenceBreakdown`'s fields, without restructuring how components are summed/floored/capped.

Market Regime is weighted at 20, not equal to Technical Analysis's/SMC's 25, because `MarketRegimeEngine.analyze()` already consumes Technical Analysis's and SMC's evidence internally - equal weighting would double-count the same underlying evidence through two paths. For the same reason, volatility is not scored as an independent confidence factor here; it flows in only via Market Regime's own `confidence_breakdown.volatility_clarity` (folded into `regime_confirmation`), preventing a second, independent volatility penalty from double-counting the same market condition.

Reason

docs/15 v1.0's weighting table could not be implemented as-is (half its inputs don't exist). A complete formula for the three real inputs was required, designed to be extensible rather than requiring a rewrite when Phase 5/6's inputs arrive.

Alternatives Considered

Option A: Hardcode exactly three positional weight arguments (technical, smc, regime) - rejected, would require restructuring `combine()`'s signature (and every call site) the moment a fourth input is added.

Option B (chosen): Generic named-component list, extensible by construction.

Trade-offs

Pros

Phase 5/6 additions are additive (new components, new `ConfidenceBreakdown` fields), not a rewrite of the aggregation function.

Explainable per-component breakdown, matching the pattern established by ADR-028/036/042.

Cons

The exact point allocations (25/25/20/20/5/5/-15) are a considered but ultimately somewhat arbitrary judgment call, like every prior scoring ADR's weights - not derived from a backtest or statistical model.

Future Review

Revisit the weight allocation once real usage data exists to inform tuning, and when Phase 5/6 adds News Sentiment/Economic Calendar/Risk Management as new weighted components.

---

# ADR-047

Title

Confidence Engine Scope Limited to Technical Analysis, SMC, and Market Regime for Phase 4D

Status

Accepted

Context

docs/15 v1.0 listed Technical Analysis, SMC, News Sentiment, Economic Calendar, Risk Management, and Market Regime as inputs, and included BUY/SELL-oriented "Agreement Score" examples and penalty rules referencing data that doesn't exist (spread, upcoming economic events). This directly conflicted with the explicit Core Principle for this phase: the Confidence Engine evaluates evidence quality, it does not predict trade outcomes or issue recommendations.

Decision

Phase 4D's Confidence Engine consumes only Technical Analysis, SMC, and Market Regime - the three engines that exist. News Sentiment, Economic Calendar, and Risk Management are documented as future inputs (docs/15 §3), not implemented, not weighted, and not referenced as available. Every BUY/SELL-oriented example and formula in docs/15 v1.0 is removed and replaced with evidence-quality language consistent with ADR-031/ADR-043.

Reason

Implementing docs/15 v1.0 as written would have required either inventing data sources that don't exist (spread, economic events) or silently reintroducing BUY/SELL-style reasoning this project has deliberately kept out of every deterministic engine so far (ADR-031, ADR-043). Restricting scope to what's actually buildable, and stating the future inputs explicitly rather than silently, keeps the boundary clear for whoever builds Phase 5/6.

Alternatives Considered

Option A: Implement placeholder/stub scoring for News/Economic/Risk (e.g. always-neutral contributions) so the six-input structure could be "completed" now - rejected, adds complexity for inputs that don't exist and risks the stubs being mistaken for real evidence.

Option B (chosen): Three real inputs only; explicitly documented future inputs.

Trade-offs

Pros

Every input has real, implemented evidence behind it - no placeholder/stub scoring to be mistaken for real signal.

Matches this project's "never invent architecture" principle - Phase 5/6's actual News/Economic/Risk engines will define their own real evidence shape when built.

Cons

The weighting table will need revision when Phase 5/6 inputs arrive (mitigated by ADR-046's modular aggregation design).

Future Review

Revisit when News Sentiment, Economic Calendar, and/or Risk Management engines are built (Phase 5/6) - add their evidence as new weighted components per ADR-046, with a new ADR for the specific weight rebalancing.

---

# ADR-048

Title

`AnalysisConfidenceEngine` Naming Distinguishes It From `RegimeConfidenceEngine`

Status

Accepted

Context

`app/services/market_regime/confidence_engine.py`'s `RegimeConfidenceEngine` (Phase 4C) already exists and computes regime-classification confidence only (ADR-042). BACKLOG.md §14 explicitly flagged this naming collision risk when Phase 4C was approved: a bare `ConfidenceEngine` class for Phase 4D would be easily confused with it in imports, log messages, and conversation.

Decision

Phase 4D's top-level orchestrator is named `AnalysisConfidenceEngine` (`app/services/analysis_confidence_engine.py`), not `ConfidenceEngine`. The HTTP-facing route path (`/analysis/confidence/{symbol}`) is unaffected - user-facing naming and internal class naming aren't required to match 1:1 elsewhere in this codebase either (e.g. `MarketRegimeEngine` backs `/analysis/market-regime/{symbol}`, not `/analysis/market-regime-engine/{symbol}`).

Reason

`RegimeConfidenceEngine` answers "how reliable is this specific regime classification?" `AnalysisConfidenceEngine` answers "how trustworthy is the overall analysis across all three engines?" These are different questions with different callers, and a naming collision between them would be a recurring source of confusion for every future contributor and for AI-assisted development sessions re-deriving context.

Alternatives Considered

Option A: Rename `RegimeConfidenceEngine` instead, freeing up `ConfidenceEngine` for Phase 4D - rejected, would be a gratuitous breaking rename of already-shipped Phase 4C code for a naming preference, not a functional need.

Option B (chosen): New engine gets the disambiguating name; existing Phase 4C code is untouched.

Trade-offs

Pros

Zero risk of import/log confusion between the two engines.

No changes to already-shipped Phase 4C code.

Cons

Slightly longer class name than the original docs/15 sketch's bare `ConfidenceEngine`.

Future Review

None expected - revisit only if a future rename of either engine is independently justified.

---

# ADR-049

Title

`MarketRegimeEngine.analyze()` Accepts Optional Pre-Computed Technical Analysis/SMC Results

Status

Accepted

Context

`MarketRegimeEngine.analyze()` (Phase 4C) always calls `TechnicalAnalysisEngine.analyze()` and `SMCEngine.analyze()` internally. Phase 4D's `AnalysisConfidenceEngine` also needs both results directly (to reframe their scores into confidence terms) and additionally calls `MarketRegimeEngine.analyze()` for the third input - a naive implementation would compute Technical Analysis and SMC twice per confidence request.

Decision

`MarketRegimeEngine.analyze()` gains two new keyword-only parameters, both defaulting to `None`:

```python
def analyze(self, asset, timeframe, *, technical_analysis=None, smc=None) -> MarketRegimeResult:
    technical_analysis = technical_analysis or self._technical_analysis_engine.analyze(asset, timeframe)
    smc = smc or self._smc_engine.analyze(asset, timeframe)
    ...
```

`AnalysisConfidenceEngine` computes Technical Analysis and SMC once each and passes them in; every existing caller (the `/analysis/market-regime/*` routes, `analyze_multi_timeframe`) is unaffected since both parameters default to `None`, preserving the original always-recompute behavior exactly.

Reason

This is a small, additive, backward-compatible extension to already-shipped Phase 4C code, chosen over the alternative of accepting duplicate computation. Market Regime's own docstring already establishes the precedent of caching upstream results within one execution ("Both upstream engines are called exactly once per (asset, timeframe) within a single `analyze()` execution") - this ADR extends that same principle one level up, to cross-engine calls from Confidence.

Alternatives Considered

Option A: Accept the duplicate computation (Confidence Engine calls Technical Analysis/SMC/Market Regime independently, Market Regime recomputes Technical Analysis/SMC itself) - rejected, wastes work on every confidence request for no benefit, and both engines are non-trivial (Technical Analysis runs nine analyzers, SMC persists to `smc_events`).

Option B (chosen): Extend `MarketRegimeEngine.analyze()` with optional pre-computed parameters.

Trade-offs

Pros

Technical Analysis and SMC are each computed exactly once per confidence request (regression-tested in both `test_market_regime_engine.py` and `test_analysis_confidence_engine.py`).

Zero behavior change for any existing caller.

Cons

`MarketRegimeEngine.analyze()`'s signature is slightly more complex (two optional keyword-only parameters) for a need specific to one caller (Confidence Engine).

Future Review

None expected - revisit only if a future third caller needs a different pre-computation pattern.

---

# ADR-050

Title

News Provider Abstraction With Mock-First Implementation for Phase 5A

Status

Accepted

Context

docs/10_NEWS_SENTIMENT_ENGINE.md §3 lists 11+ candidate sources across three tiers (Reuters, Bloomberg, Associated Press, Forex Factory, Trading Economics, CoinDesk, and others), but no vendor, API, or cost has ever been confirmed anywhere in the documentation. docs/34_DATA_PROVIDER_SPECIFICATION.md's News section is a flat, unordered list of four names with no primary/fallback designation - unlike its own Economic Calendar section, which does distinguish Primary/Fallback. Phase 3A/3B already established a working precedent for exactly this situation: ship the engine against a deterministic mock provider first, then add a real vendor once one is chosen and provisioned.

Decision

Phase 5A defines a `NewsProvider` `Protocol` (`app/services/news/providers/base.py`), mirroring `MarketDataProvider`'s shape, with a single implementation shipped in Phase 5A: `MockNewsProvider` (`app/services/news/providers/mock.py`), a deterministic seeded generator that never fails. Real vendor integration (e.g. NewsAPI, Benzinga, Alpha Vantage News, GDELT) is explicitly deferred to a follow-up sub-phase, chosen with the user once a vendor is selected and an API key provisioned.

Reason

Building against an undecided, unconfirmed, and potentially enterprise-only-paid vendor (Reuters/Bloomberg) would either block Phase 5A indefinitely or force an uninformed vendor choice. Mirroring the Phase 3A (`MockMarketDataProvider`)/3B (`TwelveDataProvider`) split lets the engine, persistence model, and API contract be built and tested now, with the provider swapped in later behind the same Protocol - consistent with "never invent architecture" (no vendor is silently assumed) and with the project's own prior precedent for this exact situation.

Alternatives Considered

Option A: Pick a vendor now (e.g. NewsAPI's free tier) and integrate it directly in Phase 5A - rejected for this pass; the user was asked and chose to defer, keeping Phase 5A's scope focused on the engine/persistence/API design rather than also carrying a new external dependency's rate limits, auth, and normalization quirks in the same phase.

Option B (chosen): Mock-only for Phase 5A; real vendor is separate, explicitly scoped follow-up work.

Trade-offs

Pros

Phase 5A's engine, persistence, and API surface can be fully built and tested without waiting on vendor selection or key provisioning.

Directly reuses the Phase 3A/3B pattern and the `Protocol`-based provider abstraction already proven in `app/services/market_data/providers/`.

Cons

docs/10 §15's real-world SLA targets (breaking news <30s, normal <2min) cannot be validated against a mock provider - see ADR-051's Future Review and the architecture doc's explicit deferral of SLA validation.

Future Review

Revisit when a real news vendor is chosen and provisioned - add a real `NewsProvider` implementation (e.g. `app/services/news/providers/newsapi.py`) following `TwelveDataProvider`'s pattern (dedicated HTTP client module, provider-specific exception subclasses, `RateLimitedProvider` wrapping), and validate docs/10 §15's performance targets against it for the first time.

---

# ADR-051

Title

Deterministic Lexicon-Based Sentiment Scoring; AI Reserved Solely for the Narrative Summary

Status

Accepted

Context

docs/10_NEWS_SENTIMENT_ENGINE.md §7 defines a 5-value sentiment enum (Very Bullish/Bullish/Neutral/Bearish/Very Bearish) with confidence and reason, but never specifies a scoring method for it - §18 lists FinBERT only under "Future Enhancements." Every deterministic analyzer built so far (Technical Analysis, SMC, Market Regime, Confidence Engine) is fully deterministic; `app/services/analysis_confidence/summary_builder.py` additionally established a "template-only, no AI-generated text" precedent for narrative output. docs/10 §9 separately requires a maximum-150-word AI Summary (Summary/Market Impact/Affected Assets/Risk/Confidence) for each article, which is not naturally satisfiable by a template given it must synthesize free-form article content.

Decision

The 5-value sentiment label and its confidence score are computed by a deterministic keyword/lexicon-based scorer (`app/services/news_sentiment/sentiment_scorer.py`) - a hand-built financial polarity table with category-aware weighting - consistent with every other analyzer in the codebase. The required AI Summary (docs/10 §9) is generated by a single, isolated module (`app/services/news_sentiment/ai_summary_generator.py`) that calls OpenAI (`OPENAI_API_KEY`, already configured project-wide) only for that narrative text, under strict guardrails (never invent facts/quotes/numbers, must reference the source article, 150-word cap enforced), and degrades gracefully to `None` on any failure rather than blocking ingestion. The AI call never influences the sentiment label, confidence, category, importance, or affected-assets fields - those remain fully deterministic and unit-testable without live API calls.

Reason

This was presented to the user as an open decision (deterministic sentiment vs. AI-driven sentiment vs. no AI summary at all) precisely because it introduces the project's first non-deterministic, cost-per-call, harder-to-test code path, in direct tension with `summary_builder.py`'s established precedent. The user selected this option: keep sentiment scoring itself deterministic (preserving testability and the project's established analyzer pattern), and confine AI usage to the one requirement (docs/10 §9) that cannot reasonably be satisfied by a template, isolating the non-determinism to a single, narrowly-scoped, independently-mockable module.

Alternatives Considered

Option A: Deterministic lexicon scoring, no AI summary at all (defer docs/10 §9 entirely to Phase 6's AI Orchestrator) - considered and presented to the user; not chosen, since docs/10 §9 is an explicit Phase 5A requirement and Phase 6 does not yet exist to pick it up.

Option B: AI-driven sentiment scoring (OpenAI classifies sentiment directly, not just the summary) - considered and presented to the user; not chosen, since it would make every other engine's determinism inconsistent with this one and complicate testing (non-deterministic assertions, per-article API cost, harder CI reliability).

Option C (chosen): Deterministic lexicon scoring for sentiment; isolated AI call solely for the narrative summary.

Trade-offs

Pros

Sentiment/confidence/category/importance/affected-assets remain fully deterministic, unit-testable, and consistent with every other analyzer in the codebase.

The one AI-touching module is isolated, independently mockable in tests (`test_news_ai_summary_generator.py` never calls the real OpenAI API), and fails gracefully without blocking ingestion.

Cons

Introduces the project's first per-article LLM call and its associated cost, latency, and non-determinism, scoped narrowly to summary text only.

Future Review

Revisit if a future phase (e.g. Phase 6 AI Orchestrator) wants to consolidate all AI-generated narrative text (News summaries, future AI Reasoning Engine output) behind a single shared prompt/guardrail module rather than duplicating guardrail logic per engine.

---

# ADR-052

Title

News Persistence Model: Persisted Entities, One `news_sentiment` Row Per `news_article`

Status

Accepted

Context

Unlike Technical Analysis, SMC's stateless-analyzer-only aspects, Market Regime, and the Confidence Engine (all stateless per ADR-027/ADR-038/ADR-045), docs/03_DATABASE_DESIGN.md already reserves dedicated `news_sources`/`news_articles`/`news_sentiment` tables - raw articles and their sentiment results are real entities that must be queried after ingestion (`GET /news`, `GET /news/{id}`, `GET /analysis/news/{symbol}`), not recomputed per request. This makes News architecturally closer to SMC's persisted-`smc_events` pattern (ADR-032/033) than to the three stateless engines. Separately, docs/10 §7/§12 treats `affected_assets` as a list per article, raising a design question: one `news_sentiment` row per article (with `affected_assets` as a list column), or one row per (article, asset) pair.

Decision

News Sentiment follows SMC's persisted-entity pattern: `NewsSource`, `NewsArticle`, `NewsSentiment` are real SQLAlchemy models with dedicated repositories (`app/repositories/news_source_repository.py`, `news_article_repository.py`, `news_sentiment_repository.py`), not stateless recomputation. `news_sentiment` stores exactly one row per `news_article` (`article_id` is a unique foreign key), with `affected_assets` stored as a JSON list column - mirroring `SMCEvent.context`'s JSON-column pattern (mapped to a `metadata` DB column) rather than introducing a new normalized join table.

Reason

A per-article-per-asset table would be the "more normalized" choice, but nothing in docs/10 demonstrates a need for per-asset-divergent sentiment/confidence/reason within a single article (the vision doc's own worked example gives one sentiment for the whole article, with a list of affected assets) - introducing that complexity now would be speculative. The one-row-per-article design is simpler, matches the existing (if field-incomplete) docs/03 schema shape most closely, and is a strictly additive migration if per-asset divergence is needed later.

Alternatives Considered

Option A: One `news_sentiment` row per (article, asset) pair, via a normalized child table or composite key - rejected for Phase 5A as unsupported by any concrete requirement in docs/10; would add a table and query complexity for a need that hasn't been demonstrated.

Option B (chosen): One row per article; `affected_assets` as a JSON list column.

Trade-offs

Pros

Matches docs/03's existing table shape and SMC's proven JSON-metadata-column precedent.

Simpler queries (`GET /analysis/news/{symbol}` becomes a JSON-list-containment filter on one table, not a join).

Cons

If a future requirement needs per-asset-divergent sentiment from the same article (e.g. "Bullish USD, Bearish EUR" from one CPI release), this design would need a follow-up migration to a normalized child table.

Future Review

Revisit if per-asset sentiment divergence within a single article becomes a real, demonstrated product need.

---

# ADR-053

Title

Mixin Choice Per News Table

Status

Accepted

Context

BACKLOG.md §1 already tracks a project-wide documentation contradiction: docs/03 §1 requires every table to have both `created_at` and `updated_at`, but multiple per-table field lists (including, until this ADR, `news_sources`/`news_articles`/`news_sentiment`) show incomplete or no timestamp fields, resolved case-by-case via `CreatedAtMixin` (append-only/immutable rows) vs. `TimestampMixin` (mutable rows), per `app/database/mixins.py`.

Decision

- `news_sources` uses `TimestampMixin` - it is a small, admin-managed list where `priority`/`is_active`/`tier` can change after creation.
- `news_articles` uses `CreatedAtMixin` plus an explicit `published_at` column - once ingested, an article's own content and the source's publish timestamp are immutable historical facts; `created_at` (from the mixin) separately tracks our own ingestion time, `published_at` tracks the source's original publish time.
- `news_sentiment` uses `TimestampMixin` - a sentiment row can be recomputed in place (e.g. if scoring logic changes and historical articles are re-scored), so `updated_at` is meaningful here in a way it is not for `news_articles`.

Reason

This applies the same append-only-vs-mutable test already used for `SMCEvent` (ADR-033/037, mutable via status transitions) and the project's other `CreatedAtMixin` tables (audit logs, immutable-once-written), extended to the three News tables for the first time.

Alternatives Considered

Option A: `TimestampMixin` on all three tables uniformly, for consistency - rejected; `news_articles` genuinely has no legitimate "updated" state once ingested, and adding an unused `updated_at` would misrepresent the table's actual semantics, the same reasoning that justified `CreatedAtMixin`'s introduction for audit logs.

Option B (chosen): Mixin choice per table, based on each table's actual mutability.

Trade-offs

Pros

Resolves the news tables' entry in the project-wide timestamp-mixin contradiction (BACKLOG.md §1) rather than leaving a fourth undocumented instance of it.

Each table's mixin accurately reflects its real mutability.

Cons

None identified - this is a documentation/schema clarification consistent with existing precedent, not a new pattern.

Future Review

None expected - revisit only if `news_articles` gains a legitimate post-ingestion mutation path (e.g. manual admin correction), at which point it would need to move to `TimestampMixin`.

---

# ADR-054

Title

Deterministic Duplicate Detection: Normalized URL Match or Title-Similarity-Within-Time-Window

Status

Accepted

Context

docs/10_NEWS_SENTIMENT_ENGINE.md §10 specifies duplicate detection as "Same URL, Same Headline, Same Event, Same AI Hash" but never defines what an "AI Hash" is, what algorithm computes it, or what "Same Event" means distinct from URL/headline matching.

Decision

Duplicate detection (`app/services/news_sentiment/dedup_detector.py`) uses two concrete, deterministic checks, either of which marks a candidate article as a duplicate of an existing one: (1) exact match on a normalized URL (scheme-insensitive, tracking parameters stripped, trailing slash removed); or (2) normalized-title similarity above a fixed threshold AND `published_at` within a fixed time window of an existing article. No "AI Hash" or ML/LLM-based similarity is used.

Reason

The undefined "AI Hash" concept would either require inventing an undocumented algorithm or introducing a non-deterministic ML dependency for a task (near-duplicate detection) that is well-served by deterministic string similarity - consistent with every other analyzer in this codebase being deterministic (ADR-051).

Alternatives Considered

Option A: Implement some form of ML/embedding-based semantic similarity to catch "Same Event" duplicates that don't share a similar title - rejected for Phase 5A as unnecessary complexity without a demonstrated need; URL and title-similarity matching covers the dominant real-world duplicate case (the same wire story republished by multiple outlets with a near-identical headline).

Option B (chosen): Normalized URL exact match OR title-similarity-within-time-window.

Trade-offs

Pros

Fully deterministic and unit-testable with fixed input/output pairs.

Covers the dominant duplicate case (same story, multiple outlets) without any external dependency.

Cons

Will not catch genuine "same event, differently-worded headline" duplicates - accepted as an explicit limitation for Phase 5A.

Future Review

Revisit if false-negative duplicates (same event, dissimilar headlines) prove to be a real, measured problem once a real news provider is integrated (see ADR-050).

---

# ADR-055

Title

Category and Importance Classification via Deterministic Rule Tables

Status

Accepted

Context

docs/10_NEWS_SENTIMENT_ENGINE.md §5 defines 12 news categories and §8 defines a 5-value importance scale (Critical/High/Medium/Low/Ignore) with only worked examples (e.g. "FOMC → Critical"), not a formula.

Decision

Both classifications are computed deterministically: `category_classifier.py` assigns one of the 12 categories via keyword/pattern matching against title and content; `importance_scorer.py` derives importance from a rule table combining source tier (ADR-050/§3 of docs/10, now `NewsSource.tier`), category, and keyword-triggered escalation (e.g. any Tier-1-sourced Central Bank or War article floors at High regardless of other factors) - the concrete rule table is specified in docs/46_NEWS_SENTIMENT_ARCHITECTURE.md §5.

Reason

Consistent with ADR-051's deterministic-sentiment and ADR-054's deterministic-dedup decisions, and with every other analyzer in the codebase - this also makes docs/10 §8's worked examples testable as concrete unit test cases rather than left as prose illustrations.

Alternatives Considered

Option A: ML-based classification (e.g. a trained category/importance classifier) - rejected for Phase 5A as unnecessary complexity without training data or a demonstrated deterministic-rules shortfall.

Option B (chosen): Deterministic rule tables (source tier + category + keyword escalation).

Trade-offs

Pros

Fully deterministic, testable against docs/10 §8's own worked examples directly.

No training data or ML dependency required.

Cons

Rule tables are hand-tuned starting points, not empirically calibrated - consistent with every prior scoring ADR's caveat (028/030/035/036/037/042/046).

Future Review

Revisit once real usage data exists to inform rule-table tuning, consistent with every prior scoring engine's Future Review note.

---

# ADR-056

Title

Economic Calendar Provider Abstraction Uses `fetch_events(start, end)`, Not News's `fetch_latest(since)`

Status

Accepted

Context

`NewsProvider.fetch_latest(since)` (ADR-050) fetches articles already published - news only exists once it happens. Economic events are fundamentally different: a provider publishes a *schedule* of known future release times (with `forecast`/`previous` populated and `actual` still `None`) well before the event occurs, and the same event's `actual`/`status` change in place once released (and occasionally again on revision). A `fetch_latest(since)`-shaped provider interface cannot express "give me both the events already released in the recent past and the events scheduled in the near future" in one call.

Decision

`EconomicCalendarProvider` (`app/services/economic_calendar/providers/base.py`) is a `typing.Protocol` with `fetch_events(start: datetime, end: datetime) -> list[RawEconomicEvent]`, `health_check()`, and `capabilities()` - mirroring `MarketDataProvider`'s/`NewsProvider`'s shape everywhere except this one method's window-based signature. `MockEconomicCalendarProvider` is the only implementation shipped in Phase 5B (mirrors ADR-050's mock-first pattern); a real vendor (TradingEconomics, per the user's earlier stated preference) is explicitly deferred to a follow-up sub-phase.

Reason

Reusing `fetch_latest(since)` verbatim would either miss upcoming scheduled events entirely (if `since` is interpreted as "articles published after this time," there's no way to also ask for events scheduled ahead) or require a second, differently-shaped method bolted on - both worse than naming the actual contract this domain needs from the start. The rest of the provider abstraction (exception hierarchy, capabilities dataclass, mock-first-then-real-vendor pattern, skipping `RateLimitedProvider` for the mock) is reused unchanged from News (ADR-050) - only this one method's signature diverges, and only because the domain genuinely requires it.

Alternatives Considered

Option A: Reuse `fetch_latest(since)` and let the provider internally decide how far ahead to look - rejected, hides a meaningful behavioral parameter (the lookahead window) inside the provider instead of the caller, making the ingestion pipeline's window-tuning (ADR-058) impossible to control from one place.

Option B (chosen): `fetch_events(start, end)`, an explicit window.

Trade-offs

Pros

The ingestion pipeline (not the provider) controls the lookback/lookahead window, matching where `settings.economic_calendar_lookback_days`/`..._lookahead_days` actually live (ADR-058).

Every other part of the provider abstraction (exceptions, capabilities, mock-first) is reused unchanged from News, minimizing new surface area.

Cons

`EconomicCalendarProvider` is not a drop-in duck-type-compatible replacement for `NewsProvider` - a hypothetical shared `Provider` protocol across domains isn't possible without further abstraction, which isn't attempted here since it isn't needed.

Future Review

Revisit if a third data-source domain needs yet another window/latest shape - only generalize into a shared base Protocol once three real domains exist to compare, not speculatively from two.

---

# ADR-057

Title

`economic_events` Is a Single Mutable Table, No Separate `economic_sources` Table

Status

Accepted

Context

News Sentiment (ADR-052) has a normalized `news_sources` table because different outlets have genuinely different credibility tiers (Reuters vs. an unverified blog) that matter for scoring (ADR-055's importance rule table uses source tier as an axis). Economic data has no equivalent: a country's CPI release has exactly one canonical actual/forecast/previous value regardless of which provider reports it - there's no competing-outlet credibility question to model.

Decision

`EconomicEvent` (`app/models/economic_event.py`) is the only new table - `UUIDMixin` + `TimestampMixin`, with a plain `source: str` column (the ingesting provider's name, e.g. `"mock"`, later `"trading_economics"`) instead of a normalized sources table. `TimestampMixin` (not `CreatedAtMixin`, unlike News's `news_articles`) because `actual`/`surprise`/`status` are updated in place as an event moves through its lifecycle (ADR-058) - the closest persistence analog is `SMCEvent`'s mutable pattern (ADR-032/033), not News's append-only articles.

Reason

Per the project's "don't invent unnecessary tables" principle: a `economic_sources` table would exist only to hold a name and would add a join to every calendar query for no behavioral benefit, since importance/category classification here doesn't have a source-tier axis (ADR-059) the way News's does.

Alternatives Considered

Option A: Normalized `economic_sources` table, mirroring `news_sources` exactly for consistency - rejected; consistency-for-its-own-sake isn't a reason to model a distinction (source credibility tiers) that doesn't exist in this domain.

Option B (chosen): Single `economic_events` table with a plain `source: str` column.

Trade-offs

Pros

One fewer table and join for every query in this engine.

`TimestampMixin`'s mutability matches the domain directly - no contradiction between the mixin and the table's actual update pattern (the same "does this table's real mutability match its mixin" test already applied in ADR-053).

Cons

If a genuine multi-vendor-with-diverging-values scenario arises later (e.g. two providers reporting different `actual` values for the same release), this schema has no place to record provenance beyond the single `source` string - would need a follow-up migration.

Future Review

Revisit only if a second real provider is integrated and reports materially different values for the same event - until then, one canonical row per event is sufficient.

---

# ADR-058

Title

Ingestion Is Upsert-by-Natural-Key, Not News's Skip-on-Duplicate

Status

Accepted

Context

News's ingestion pipeline (ADR-054) skips a candidate article if it's a duplicate of an already-stored one - articles are immutable once published, so "already have it" means "nothing to do." Economic events are the opposite: the *same* event (identified by `(country, currency, event_name, release_time)`) is expected to be re-fetched repeatedly as it moves `SCHEDULED -> RELEASED` (actual value populates) and occasionally `-> REVISED` (a later re-fetch reports a changed `actual`) - re-fetching and skipping would mean forecast/actual/status data is silently never captured after the initial scheduling fetch.

Decision

`EconomicCalendarIngestionPipeline` fetches a window `[now - lookback_days, now + lookahead_days]` on every scheduled run (defaults: 7 days back, 30 days forward - `settings.economic_calendar_lookback_days`/`..._lookahead_days`) and **upserts** each returned event by its natural key via `EconomicEventRepository.get_by_natural_key` + update-in-place-or-create, rather than skip-if-exists. Only columns that actually changed are written (avoiding a no-op `updated_at` bump on every re-fetch of an unchanged scheduled event). A `status` transition to `REVISED` is set when `actual` changes on a row that already had a non-null `actual`.

Reason

This is the single most important behavioral divergence from News's ingestion pattern, and it exists because the domain's write semantics are genuinely different (mutable lifecycle vs. immutable published fact) - not a stylistic choice. The bounded window keeps the upsert payload small regardless of how much historical data eventually accumulates (docs/47 §14 performance note).

Alternatives Considered

Option A: Skip-if-exists, matching News exactly - rejected; would mean `actual`/`surprise`/`status` are never populated after an event's first (schedule-only) fetch, defeating the entire purpose of the engine.

Option B (chosen): Upsert-by-natural-key on every scheduled run.

Trade-offs

Pros

Correctly captures the full lifecycle (scheduled → released → occasionally revised) of every event with one simple, idempotent operation.

Bounded window keeps each run's payload small and predictable regardless of how far back historical data grows.

Cons

Every scheduled run re-writes/re-compares every event in the window, more DB work per run than News's insert-only-new-articles pattern - acceptable given the low event volume (dozens per day, not thousands) and the 15-minute default interval (ADR §6).

Future Review

Revisit the window sizes once real usage data shows how far in advance providers reliably schedule events and how often revisions occur.

---

# ADR-059

Title

Category and Importance Classification via Event-Name/Category Rule Tables, No Source-Tier Axis

Status

Accepted

Context

docs/14_ECONOMIC_CALENDAR_ENGINE.md §3 defines 7 category buckets (Inflation, Employment, Growth, Central Banks, Consumer, Housing, Other) and §4 defines 4 importance levels with worked examples only (e.g. "FOMC -> Critical", "PMI -> High"), not a formula - the same class of gap ADR-055 resolved for News, but without News's source-tier dimension (ADR-057: economic data has one canonical value per event, not competing outlets).

Decision

`category_classifier.classify(event_name) -> EconomicEventCategory` matches standardized event names/keywords (`"CPI"`, `"Non-Farm Payroll"`, `"FOMC"`, etc.) against the 7 buckets - closer to an exact/keyword lookup than News's scored classifier, since provider-supplied event names are standardized, not free-text headlines. `importance_scorer.score(category, event_name) -> EconomicEventImportance` derives importance from a rule table with event-name-specific overrides checked first (FOMC/Rate Decision/NFP/CPI/GDP always `CRITICAL` even though their bare categories alone wouldn't guarantee it), falling back to category-level defaults otherwise - the concrete rule table is specified in docs/47_ECONOMIC_CALENDAR_ARCHITECTURE.md §5.

Reason

Consistent with ADR-055's deterministic-classification precedent and every other analyzer in this codebase - and it directly encodes docs/14 §4's worked examples as testable rule-table entries instead of prose illustrations, the same benefit ADR-055 established for News.

Alternatives Considered

Option A: Reuse `NewsImportance`/a shared importance enum across News and Economic Calendar - rejected; ADR-048 already established that similarly-purposed types get disambiguated names to prevent conflation across engines with genuinely different scoring inputs (News: source tier + category; Economic Calendar: event-name overrides + category, no tier). `EconomicEventImportance` is a distinct enum.

Option B (chosen): Deterministic event-name/category rule tables, dedicated enum.

Trade-offs

Pros

Testable directly against docs/14 §4's own worked examples.

No source-tier axis to maintain, since it doesn't apply to this domain (ADR-057).

Cons

Rule tables are hand-tuned starting points, not empirically calibrated - consistent with every prior scoring ADR's caveat (028/030/035/036/037/042/046/055).

Future Review

Revisit once real usage data exists to inform rule-table tuning, consistent with every prior scoring engine's Future Review note.

---

# ADR-060

Title

Market Bias Is a Deterministic `(category, surprise_direction)` Rule Table, "Potentially" Language Only

Status

Accepted

Context

docs/14_ECONOMIC_CALENDAR_ENGINE.md §7 ("Market Bias") gives only two worked examples (lower CPI -> potentially weaker USD/stronger Gold/stronger Equities; higher CPI -> the inverse) and explicitly states "the engine stores the potential impact rather than guaranteeing market direction" - but no general algorithm exists for categories beyond Inflation, and no formal schema exists for the bias output beyond the §9 output example's ad hoc `{"USD": "Potentially Bearish", ...}` shape.

Decision

`bias_analyzer.analyze(category, surprise_direction) -> dict[str, MarketBias]` is a deterministic table keyed by `(category, surprise_direction)` generalizing docs/14 §7's CPI example across all 7 categories, returning a currency/asset-class-keyed bias map using only `POTENTIALLY_BULLISH`/`POTENTIALLY_BEARISH`/`NEUTRAL` values (never a bare `BULLISH`/`BEARISH`, preserving docs/14 §7's own "potential impact, not guaranteed direction" language) - the concrete table is specified in docs/47_ECONOMIC_CALENDAR_ARCHITECTURE.md §5. This is evidence output only - never a BUY/SELL/WAIT recommendation, consistent with ADR-031/ADR-043's project-wide precedent, and explicitly reserved from Confidence Engine/Risk Engine integration in this phase (ADR-047's boundary, docs/14 §11's "Risk Rules" belong to a future Risk Engine, not this one).

Reason

Without this table, docs/14 §7's concept would remain an unbuildable two-example illustration - the same situation ADR-051/ADR-055 resolved for News's sentiment/category/importance scoring. Generalizing the CPI example to all 7 categories, rather than only implementing Inflation and leaving the rest unhandled, keeps the engine's behavior uniform across every event category it classifies.

Alternatives Considered

Option A: Only implement bias for Inflation (the one category docs/14 §7 actually gives an example for), leave other categories without a bias output - rejected, would make the API's bias field unpredictably present/absent depending on category, worse than a uniform (if hand-tuned) table.

Option B (chosen): Generalize docs/14 §7's example into a full `(category, surprise_direction)` table covering all 7 categories.

Trade-offs

Pros

Uniform behavior across every event category the engine classifies.

Stays strictly in "potentially" language, preserving docs/14 §7's own stated boundary and this project's no-recommendation principle.

Cons

Bias mappings beyond the one documented CPI example are this project's own hand-tuned extrapolation, not sourced from docs/14 - flagged here explicitly as a starting point, not an authoritative macro-finance claim.

Future Review

Revisit once real usage/feedback exists to refine the bias table, and explicitly when a future Confidence Engine/Risk Engine integration ADR (per ADR-047) needs this evidence reframed into a weighted component.

---

# ADR-061

Title

Risk Window Is Computed at Read Time, Never Persisted

Status

Accepted

Context

docs/14_ECONOMIC_CALENDAR_ENGINE.md §8 defines a pre-event "risk window" (Critical: ±30min around release, High: -60min before) and §9's output example shows `"risk_window": true` as if it were a stored field. But whether "now" falls inside an event's risk window is a function of `(current time, release_time, importance)` that changes continuously as real time passes - a boolean column would be correct only at the instant it was last computed and stale immediately after, with no write ever triggered to keep it current (nothing "happens" at the moment a risk window opens or closes that would prompt an update).

Decision

`risk_window.is_in_risk_window(now: datetime, release_time: datetime, importance: EconomicEventImportance) -> bool` is a pure function with no persistence - computed fresh in the read path (`EconomicCalendarEngine`/the API response) every time an event is returned, never written to the `economic_events` table or cached.

Reason

Storing a time-relative boolean would be a correctness bug waiting to happen (return a stale `true` long after the window closed, or a stale `false` moments before it opens) for a value that costs nothing to compute on every read. This mirrors the general principle already applied to `MarketRegimeResult`/`ConfidenceResult`'s `calculated_at`-relative freshness reasoning (docs/45 §10) - anything that changes with wall-clock time and doesn't need to survive between requests shouldn't be a DB column.

Alternatives Considered

Option A: Store `risk_window: bool`, updated by a periodic job re-evaluating every row - rejected, adds a redundant background job and staleness window for a value that's already trivially cheap to compute per-read.

Option B (chosen): Pure read-time function.

Trade-offs

Pros

Always correct at the instant it's read - no staleness window, no extra background job.

Trivially unit-testable with fixed `now`/`release_time` inputs (`test_economic_risk_window.py`).

Cons

None identified - this is strictly simpler than the persisted alternative.

Future Review

None expected - revisit only if risk-window evaluation becomes expensive enough to need caching, which a boolean-from-two-timestamps comparison never will.

---

# ADR-062

Title

Risk Management Engine Evaluates a Caller-Supplied Candidate Trade Setup, Not a Persisted Signal

Status

Accepted

Context

docs/12_RISK_MANAGEMENT_ENGINE.md §1 frames the engine as evaluating "a potential trading signal" - but `signals` (docs/03 §11) is a Phase 6/7 table that doesn't exist yet, and no Signal Engine exists to produce one. This is the same category of gap ADR-047 resolved for the Confidence Engine: docs/15 v1.0 assumed inputs (News Sentiment, Economic Calendar, Risk Management) that didn't exist yet when Phase 4D was scoped.

Decision

`RiskManagementEngine.evaluate()` (`app/services/risk_management_engine.py`) takes a caller-supplied candidate trade setup directly as parameters - `asset`, `timeframe`, `direction`, `entry_price`, `stop_loss`, `take_profit`, and an optional `spread` - passed in the `POST /risk/evaluate` request body (docs/48 §4). No `Signal` object, persisted or otherwise, is read or required.

Reason

Restricting scope to what's actually buildable, and stating the assumption explicitly rather than silently, keeps the boundary clear for whoever builds the Signal Engine (Phase 6/7) later - the same reasoning ADR-047 used. A caller (a future Signal Engine, or a human testing a hypothesis) supplies the specific price levels it wants evaluated; this engine's job is exactly what docs/12 §1 says - judging whether *that* setup is safe, not inventing one.

Alternatives Considered

Option A: Wait until the Signal Engine exists and consume its output - rejected, blocks Phase 5C indefinitely on a phase (6/7) with no defined timeline, and the Risk Engine's own filters (volatility/spread/liquidity/correlation/RR/stop-loss) don't actually require a persisted Signal to evaluate - they only need specific price levels, which any caller can supply directly.

Option B (chosen): Accept the candidate setup as direct request parameters.

Trade-offs

Pros

Phase 5C is buildable and testable now, independent of the Signal Engine's timeline.

When the Signal Engine is eventually built, it becomes just another caller of this same `evaluate()` method - no redesign needed, it already accepts exactly the parameters a signal would carry (direction, entry, stop, target).

Cons

Until a Signal Engine exists, this endpoint's only callers are human/manual testing or a future Phase 6+ integration - no automated production caller yet.

Future Review

Revisit only if the eventual Signal Engine's candidate-setup shape diverges from `evaluate()`'s current parameters in a way that needs a wrapper or adapter.

---

# ADR-063

Title

Risk Management Engine Is Stateless - No New Table

Status

Accepted

Context

Unlike News (Phase 5A) and Economic Calendar (Phase 5B), which persist real entities, docs/03_DATABASE_DESIGN.md reserves no table for Risk Management at all - `risk_level`/`risk_reward` exist only as fields on `ai_analysis` (§10) and `signals` (§11), both Phase 6/7 tables. docs/12 §18 requires "Logging" (Trade Quality, Risk Level, Warnings, Rejected Reason, Execution Time) for every evaluation.

Decision

`RiskManagementEngine` is fully stateless (mirrors ADR-045's Confidence Engine precedent) - no new model, no migration, no repository. Every `evaluate()` call recomputes fresh from `AnalysisConfidenceEngine`, `NewsSentimentEngine`, `EconomicCalendarEngine`, and current candle data. docs/12 §18's logging requirement is satisfied by structured `structlog` logging of every evaluation (asset, setup, trade_quality, risk_level, warnings, rejected_reasons, execution time) - not a new database table.

Reason

docs/03 already tells us where this evidence eventually lives (`ai_analysis`/`signals`, Phase 6/7) - inventing an interim `risk_evaluations` table now would mean either migrating that data later or maintaining two homes for the same evidence. Consistent with "don't invent unnecessary tables" (ADR-057's precedent).

Alternatives Considered

Option A: A new `risk_evaluations` audit table, mirroring News/Economic's persisted pattern - rejected; docs/03 gives no indication this engine owns persisted state, and a query need for historical evaluations hasn't been demonstrated.

Option B (chosen): Stateless, structured logging only.

Trade-offs

Pros

No schema to maintain, no migration, no risk of stale/orphaned evaluation rows.

Matches the eventual home for this evidence (`ai_analysis`/`signals`) rather than creating a table that would need retiring later.

Cons

No queryable history of past evaluations until Phase 6/7 builds `ai_analysis`/`signals` and starts writing to them.

Future Review

Revisit when Phase 6/7 builds `ai_analysis`/`signals` - Risk Management's evidence becomes an input to what gets written there, not a table of its own even then.

---

# ADR-064

Title

Risk Management Engine Is Reuse-First: `AnalysisConfidenceEngine` Is the Primary Dependency

Status

Accepted

Context

docs/12 §3 lists Technical Score, SMC Score, Volatility, and Confidence Score as inputs. A code audit found every one of these already computed: `TechnicalAnalysisResult.technical_score`/`.strength` (`TrendStrengthLevel`), `SMCAnalysisResult.smc_score`/`.order_blocks`/`.liquidity_zones`, and - critically - `MarketRegimeResult.volatility.state` (`VolatilityRegimeState`: VERY_LOW/LOW/NORMAL/HIGH/EXTREME), which is an *exact* match for docs/12 §6's Volatility Filter scale, already built in Phase 4C. `AnalysisConfidenceEngine.analyze()` already computes all three (TA, SMC, Market Regime) in one call via ADR-049's pre-computation chaining, plus `overall_confidence`.

Decision

`RiskManagementEngine`'s primary dependency is `AnalysisConfidenceEngine`, not `TechnicalAnalysisEngine`/`SMCEngine`/`MarketRegimeEngine` individually. One `AnalysisConfidenceEngine.analyze(asset, timeframe)` call yields Technical Score, Trend Quality (`TrendStrengthLevel`), SMC Score, Order Blocks/Liquidity Zones, Volatility (`VolatilityRegimeState`), and Confidence Score in a single call. Docs/12 §6's Volatility Filter reuses `VolatilityRegimeState` directly - no new volatility classification is invented. Docs/12 §11's Trend Quality reuses `TrendStrengthLevel` (WEAK/MODERATE/STRONG/VERY_STRONG - four levels) rather than inventing docs/12's illustrative fifth "Very Weak" tier, which no upstream engine produces.

Reason

Mirrors docs/44 §5's "Market Regime is almost entirely derived from Technical Analysis's and SMC's already-computed evidence" reuse-first philosophy, and ADR-049's precedent of accepting pre-computed upstream results rather than re-deriving them. Inventing a second volatility or trend-strength classification scale that happens to look similar to an existing one would be a maintenance liability (two sources of truth for the same concept) for no benefit.

Alternatives Considered

Option A: Call `TechnicalAnalysisEngine`/`SMCEngine`/`MarketRegimeEngine` independently and re-derive a Risk-Engine-specific volatility/trend scale - rejected, duplicates already-solved classification work and risks the two scales silently drifting apart over time.

Option B (chosen): Depend on `AnalysisConfidenceEngine`, reuse its evidence and enums directly.

Trade-offs

Pros

Zero duplicate computation - `AnalysisConfidenceEngine` already computes TA/SMC/Regime exactly once each per call (ADR-049).

`VolatilityRegimeState`'s five values map onto docs/12 §6 with no translation layer needed.

Cons

`RiskManagementEngine` inherits `AnalysisConfidenceEngine`'s graceful-degradation behavior (missing upstream data becomes `None`, not a 404) - filters that need TA/SMC/Regime evidence must handle `None` gracefully too, propagating the same pattern one level further.

Docs/12 §11's five-level Trend Quality illustration is simplified to the four levels `TrendStrengthLevel` actually has - a deliberate simplification, not a literal implementation of the vision doc's example scale.

Future Review

None expected - revisit only if a Risk-Engine-specific need for volatility/trend granularity beyond `VolatilityRegimeState`/`TrendStrengthLevel` is demonstrated.

---

# ADR-065

Title

Spread Is an Optional Caller-Supplied Request Field, Never Internally Sourced

Status

Accepted

Context

docs/12 §7's Spread Filter requires a spread value, but no `spread` field exists anywhere in this project's data model - `app/schemas/market_data.py`'s `CandleResponse` docstring already documents this explicitly ("No `spread` field - it isn't part of the data model... so it's omitted rather than fabricated"). Spread is a live bid/ask-quote concept this platform has never sourced from any provider.

Decision

`spread` is an optional field on the `POST /risk/evaluate` request body (`app/schemas/risk_management.py`) - the caller supplies a live quote if it has one. `spread_filter.py` classifies it via price-relative percentage bands (Excellent/Acceptable/High/Extreme, docs/48 §5) when provided. When omitted, the Spread Filter is skipped entirely (neutral contribution to the Risk component, a `warnings` entry noting it was skipped) - never fabricated or defaulted to an assumed value.

Reason

Directly extends this project's existing "never invent data" precedent (the same reasoning that already kept `spread` out of `CandleResponse`) to the Risk Engine specifically. Classifying by price-relative percentage (not absolute pips) keeps the bands asset-class-agnostic without needing a per-symbol threshold table this project has no sourced data to calibrate.

Alternatives Considered

Option A: Silently default spread to zero or omit the filter's existence from the response - rejected; zero would misrepresent an unknown value as "excellent," and silently omitting the filter without a `warnings` note would hide that a real input was unavailable.

Option B (chosen): Optional request field, skipped-with-warning when absent.

Trade-offs

Pros

Consistent with `CandleResponse`'s existing "never fabricate spread" precedent.

Callers with a real live quote (e.g. a future broker-integrated caller) get full spread-aware evaluation; callers without one still get a complete evaluation of everything else.

Cons

Without a real market-data provider that reports spread, most callers in this phase will omit it and never exercise the Spread Filter's reject/reduce paths outside of tests.

Future Review

Revisit if/when a market-data provider integration (Phase 3B follow-up or beyond) starts reporting live spread - `PriceCandle`/quote data could then supply it automatically instead of requiring the caller to.

---

# ADR-066

Title

Liquidity Filter Uses a Relative-Volume-Ratio Proxy; True Liquidity and Holiday-Calendar Data Are Out of Scope

Status

Accepted

Context

docs/12 §10's Liquidity Filter needs Low/Normal/High/Excellent liquidity classification and rejects trading during "Holiday Sessions, Market Close, Abnormal Conditions" - but no order-book, market-depth, or holiday-calendar data source exists anywhere in this project. `PriceCandle.volume` is the closest available proxy, and it is itself optional/`None` for some providers (Technical Analysis already established a `VolumeState.UNAVAILABLE` precedent for exactly this situation).

Decision

`liquidity_filter.py` classifies liquidity via a relative-volume ratio (the latest candle's volume vs. its own recent rolling average) into Low/Normal/High/Excellent bands (docs/48 §5) when volume data is available; when `PriceCandle.volume` is `None`, the result is `UNKNOWN` (neutral contribution, not fabricated - mirrors `VolumeState.UNAVAILABLE`). "Market Close" is approximated via `session_classifier.py`'s `CLOSED` state (outside every named session) and triggers a hard reject, honoring ADR-014's veto authority. True holiday-calendar detection ("Holiday Sessions") is explicitly out of scope - no such data source exists to build it from.

Reason

A relative-volume ratio is fully deterministic and reuses data this project already stores, rather than fabricating a liquidity score with no underlying data. Approximating "Market Close" via session boundaries is a reasonable, buildable stand-in for a concept docs/12 never fully specifies how to detect.

Alternatives Considered

Option A: Skip the Liquidity Filter entirely until real order-book data exists - rejected; the volume-ratio proxy is a legitimate, deterministic, already-available signal, and skipping it entirely would leave docs/12 §10 completely unaddressed rather than partially and honestly addressed.

Option B (chosen): Volume-ratio proxy + session-based Market-Close approximation; true liquidity/holiday-calendar out of scope.

Trade-offs

Pros

Fully deterministic, uses only data this project already stores.

Consistent with the existing `VolumeState.UNAVAILABLE` precedent rather than inventing a different "missing data" convention for this engine.

Cons

A volume-ratio proxy is a coarser signal than genuine market depth/liquidity - flagged explicitly as a starting point, not a real liquidity model.

Future Review

Revisit if a market-data provider ever supplies genuine liquidity/depth data, or if a holiday-calendar data source is integrated.

---

# ADR-067

Title

Correlation Filter Computes Real Pearson Correlation for a Fixed Curated Pair List, Advisory-Only

Status

Accepted

Context

docs/12 §9's Correlation Filter needs to "avoid multiple highly correlated signals" (examples: EURUSD+GBPUSD, XAUUSD+Silver, BTC+ETH; reduce quality score if correlation > 0.85) - but this project has no portfolio or open-position tracking, so it cannot know whether the caller actually holds a correlated position elsewhere. No correlation data or model exists yet.

Decision

`correlation_analyzer.py` computes real Pearson correlation from stored `PriceCandle.close`-price return series (not raw closes, to avoid trivial correlation from shared scale/trend) over a fixed lookback window, for a fixed curated pair list matching docs/12 §9's own named examples (EURUSD↔GBPUSD, XAUUSD↔XAGUSD, BTCUSD↔ETHUSD). A pair is skipped if its counterpart asset isn't seeded in this deployment. Correlation above 0.85 contributes a `warnings` entry and a minor Risk-component score reduction - **never a hard reject**, since there is no position data to justify blocking a trade outright over a mathematical correlation alone.

Reason

Computing real correlation from real stored data (rather than a static hand-entered coefficient table) keeps this fully deterministic and grounded in this project's "never invent data" principle. Advisory-only (not a hard reject) directly matches docs/12 §9's own wording ("reduce quality score," not "reject") and is honest about what this project can and cannot know (correlation between two assets' price history, yes; whether the caller is actually exposed to both, no).

Alternatives Considered

Option A: A general market-wide correlation matrix computed across every asset pair - rejected as unnecessary complexity and computational cost for a filter that's advisory-only; docs/12 §9 itself only names three illustrative pairs, not a general model.

Option B (chosen): Fixed curated pair list, real Pearson correlation, advisory-only.

Trade-offs

Pros

Fully deterministic, real data, matches docs/12 §9's own illustrative scope exactly.

Bounded, predictable cost (three pair checks, not a market-wide scan) - docs/48 §14's performance note.

Cons

Only catches correlation within the three named pairs - a genuinely correlated pair outside this list (e.g. two minor forex crosses) isn't checked. Accepted as an explicit Phase 5C limitation.

Future Review

Revisit the pair list, or generalize to a broader/dynamic correlation model, once real usage demonstrates a need beyond the three docs/12 §9 examples - and revisit advisory-vs-reject once/if portfolio or open-position tracking exists to justify a harder rule.

---

# ADR-068

Title

Hard-Reject Rules Precede the Trade Quality Score Decision Matrix

Status

Accepted

Context

docs/12 defines both independent hard-reject conditions (§6 Extreme volatility, §7 Extreme spread, §8 Critical event <30min, §12 R:R below minimum, plus §10's Market Close via ADR-066) and a separate score-tier Decision Matrix (§16: 90+ Excellent ... below 60 Reject). ADR-014 already establishes "The Risk Engine has veto authority." Docs/12 doesn't specify how these two mechanisms combine, or whether multiple simultaneous hard-reject reasons should all be reported or just the first found.

Decision

`decision.py` evaluates every hard-reject rule first, independent of and prior to computing the Trade Quality Score's tier: extreme volatility (`VolatilityRegimeState.EXTREME`), extreme spread (only if `spread` was supplied), a critical economic event inside its risk window (`EconomicEventImportance.CRITICAL` + `risk_window=True`), risk/reward below the 1:2 minimum, an unrealistically tight stop-loss (< 0.5x ATR), and session `CLOSED`. **All** triggered hard-reject reasons are collected into `rejected_reasons` (not just the first match), and `approved=False` if the list is non-empty, regardless of the computed Trade Quality Score. Only when no hard-reject rule triggers does the score-tier Decision Matrix (§16) determine the tier (Excellent/Very Good/Good/Average) or a score-based Reject (<60). `trade_quality_aggregator.py` computes the 100-point score (Trend Quality 20 / Technical 20 / SMC 20 / Risk 20 / News 10 / Economic 10, docs/12 §15) independently of the hard-reject outcome, so the response always includes an explainable breakdown even when a setup is hard-rejected (mirrors ADR-041's "Confidence Must Be Explainable" principle extended to this engine).

Reason

Collecting all triggered reasons (not first-match) gives the caller a complete picture of why a setup was rejected in one response, rather than requiring them to fix one issue and resubmit only to discover another. Computing the score even on a hard-rejected setup preserves explainability (ADR-041's precedent) - a rejected setup's breakdown still shows *how close* it was, which is useful diagnostic information.

Alternatives Considered

Option A: First-match-wins hard-reject (stop at the first triggered rule) - rejected, less useful to the caller and inconsistent with how this project's other engines (e.g. `conflict_analyzer.py`) already collect every triggered condition rather than stopping at the first.

Option B: Skip score computation entirely once a hard-reject triggers (short-circuit) - rejected, loses explainability for rejected setups, which is exactly when a caller most wants to understand *why*.

Option C (chosen): Evaluate all hard-reject rules, collect every triggered reason, always compute the full score breakdown.

Trade-offs

Pros

Complete diagnostic information in every response, whether approved or rejected.

Consistent with this project's existing "collect all triggered conditions" pattern (`conflict_analyzer.py`) rather than introducing a new first-match convention.

Cons

Slightly more computation per rejected setup (the full score is still computed even though the setup is already rejected) - negligible given this engine's bounded, single-call cost profile (docs/48 §14).

Future Review

None expected - revisit only if a specific hard-reject rule's precedence or threshold needs adjustment based on real usage.

---

# ADR-069

Title

Strategy Engine (Phase 5D) Is the Consumer ADR-043 Anticipated - `MarketRegimeEngine` Remains Unchanged

Status

Accepted

Context

ADR-043 (Phase 4C) excluded `compatible_strategies`/`recommendation` fields from `MarketRegimeEngine`'s own output, and its Future Review note said this mapping should be "implemented [when] the Signal Engine (Phase 6) is built... not retrofitted onto this engine." But `docs/30_DEVELOPMENT_ROADMAP.md` lists the Strategy Engine as its own Phase 5D sub-phase, distinct from and prior to Phase 6's Signal Engine - and docs/17 §1 itself frames Strategy Engine as providing "structured recommendations *to* the Signal Engine," i.e. upstream of it, not identical to it. ADR-043's loose "Signal Engine (Phase 6)" phrasing didn't anticipate this intermediate phase.

Decision

The Strategy Engine (Phase 5D) is the consumer ADR-043's Future Review note anticipated - strategy-methodology classification (which of docs/17 §4's strategies fits current market evidence) is implemented here, as this engine's sole purpose. `MarketRegimeEngine` itself is **unchanged** - ADR-043 stands exactly as written; `MarketRegimeResult`/`MarketRegimeResponse` still have no `compatible_strategies` or recommendation field. Strategy Engine's own output is strategy-*methodology* classification only (e.g. "Trend Following fits current conditions with score 94") - never a BUY/SELL/WAIT or trade-level recommendation (ADR-031/ADR-043's principle extended here, not relaxed).

Reason

This is a documentation clarification, not an architectural reversal - it resolves an ambiguity in ADR-043's own wording (which conflated "a future engine" with "Phase 6" specifically) using information that didn't exist when ADR-043 was written (Phase 5D's scope wasn't yet defined). The underlying principle ADR-043 protects - deterministic engines don't issue recommendations - is preserved and extended, not weakened: Strategy Engine still stops short of BUY/SELL.

Alternatives Considered

Option A: Retrofit `compatible_strategies` onto `MarketRegimeEngine` directly, treating ADR-043 as overturned - rejected; `MarketRegimeEngine` already shipped (Phase 4C) with a specific evidence-only contract, and adding strategy-selection logic to a regime *classifier* would blur the same boundary ADR-043 was written to protect.

Option B (chosen): Build the classification in a new, dedicated Strategy Engine; leave `MarketRegimeEngine` untouched; clarify ADR-043's intent via this ADR.

Trade-offs

Pros

No breaking change to `MarketRegimeEngine`'s already-shipped, already-tested contract.

Resolves the documentation ambiguity explicitly, for future readers who might otherwise assume ADR-043 blocks Phase 5D entirely.

Cons

None identified - this is a clarification of intent, not a new constraint.

Future Review

None expected - revisit only if a future phase needs `MarketRegimeEngine` itself to expose strategy compatibility, which would require its own new ADR overturning ADR-043 directly.

---

# ADR-070

Title

Strategy Engine Is Stateless - No New Table

Status

Accepted

Context

Like Risk Management (ADR-063), docs/03_DATABASE_DESIGN.md reserves no table for the Strategy Engine - its output is evidence for a future Signal Engine/AI Orchestrator (Phase 6) to consume, not a domain entity this project persists itself. docs/17 §19 requires "Logging" (Selected Strategy, Rejected Strategies, Score, Execution Time, Version).

Decision

`StrategyEngine` is fully stateless (mirrors ADR-045/063) - no new model, no migration, no repository. Every `evaluate()` call recomputes fresh from `AnalysisConfidenceEngine`, `EconomicCalendarEngine`, and current candle data. docs/17 §19's logging requirement is satisfied by structured `structlog` logging of every evaluation, not a new database table.

Reason

Same reasoning as ADR-063: inventing an interim table now would either need migrating later (once Phase 6 defines where this evidence actually lands) or maintain two homes for the same evidence. Consistent with "don't invent unnecessary tables."

Alternatives Considered

Option A: A new `strategy_evaluations` audit table - rejected; no query need for historical evaluations has been demonstrated, and docs/03 gives no indication this engine owns persisted state.

Option B (chosen): Stateless, structured logging only.

Trade-offs

Pros

No schema to maintain, no migration.

Consistent with Risk Management's identical precedent (ADR-063), keeping Phase 5's stateless-engine pattern uniform.

Cons

No queryable history of past evaluations until a future phase defines where this evidence should live.

Future Review

Revisit when Phase 6 (Signal Engine/AI Orchestrator) is built and needs a persisted record of strategy evaluations feeding a signal.

---

# ADR-071

Title

Strategy Engine Reuses Risk Management's Sub-Modules Directly, Not `RiskManagementEngine.evaluate()`

Status

Accepted

Context

docs/17 §3 lists "Risk Management Engine" as an input, but `RiskManagementEngine.evaluate()` (ADR-062) requires a caller-supplied candidate trade setup (direction, entry price, stop-loss, take-profit) - data the Strategy Engine does not have and should not fabricate, since it evaluates *which methodology fits current conditions*, not a specific trade. Fabricating placeholder price levels purely to satisfy `evaluate()`'s signature would violate this project's "never invent data" principle (the same principle that kept `spread` optional rather than defaulted, ADR-065).

Decision

`StrategyEngine` imports and calls `app.services.risk_management`'s deterministic sub-modules directly - `session_classifier.classify()`, `liquidity_filter.classify()`, `economic_filter.analyze()` - none of which require a candidate trade setup, only asset/timeframe-level market evidence already available. `MarketRegimeResult.volatility.state` (already returned by `AnalysisConfidenceEngine.analyze()`) supplies the remaining risk-relevant evidence docs/17 needs. `RiskManagementEngine.evaluate()` itself is never called.

Reason

This satisfies docs/17 §3's "Risk Management Engine" input as "the risk-relevant evidence Risk Management is built from," which is what the vision doc's spirit actually needs (session/liquidity/economic-event/volatility context, not a specific trade's R:R or stop-loss validity) - without inventing data to force-fit a method signature designed for a different purpose (ADR-062's caller-supplied-setup scope).

Alternatives Considered

Option A: Call `RiskManagementEngine.evaluate()` with synthetic/placeholder entry-stop-target values derived from ATR - rejected; any such placeholder would be fabricated data flowing into hard-reject rules (R:R validation, stop-loss-too-tight) that were designed to evaluate a real trade, not a synthetic stand-in - directly against this project's "never invent data" principle.

Option B (chosen): Import and reuse `risk_management`'s asset/timeframe-scoped sub-modules directly; skip `RiskManagementEngine.evaluate()` entirely.

Trade-offs

Pros

No fabricated data anywhere in the evaluation path.

Reuses already-tested, already-shipped deterministic modules (`session_classifier`, `liquidity_filter`, `economic_filter`) with zero duplication.

Cons

Strategy Engine does not get Risk Management's trade-level checks (R:R validation, stop-loss-too-tight, spread) - by design, since those require a specific trade this engine doesn't evaluate.

Future Review

Revisit only if a future Signal Engine (Phase 6) needs Strategy Engine's output combined with a real `RiskManagementEngine.evaluate()` call once it has an actual candidate setup - that composition belongs in the Signal Engine, not retrofitted here.

---

# ADR-072

Title

Buildable Strategy Set: Merge Range Trading/Mean Reversion, Defer Momentum Trading, Resolve "Institutional Trend"

Status

Accepted

Context

docs/17_STRATEGY_ENGINE.md §4 lists 9 strategy names (Trend Following, SMC, Breakout, Pullback, Range Trading, Mean Reversion, Scalping, Swing Trading, Momentum Trading) but only 7 have a requirements section (§7-§13). "Range Trading" and "Mean Reversion" are never separately defined - §11's "Mean Reversion" section (Range Market, Strong/Weak Support-Resistance, Low Trend Strength) is clearly describing one strategy under two names. "Momentum Trading" has zero requirements defined anywhere. §8's SMC strategy names its best market as "Institutional Trend" - no such value exists in `MarketRegimeState`'s eleven values (docs/16 §3).

Decision

Seven strategies are implemented, one enum value each: `TREND_FOLLOWING`, `SMC`, `BREAKOUT`, `PULLBACK`, `MEAN_REVERSION` (merging "Range Trading"/"Mean Reversion" into one, since docs/17 never defines them separately), `SCALPING`, `SWING_TRADING`. `MOMENTUM_TRADING` is explicitly **not implemented** - no requirements exist anywhere in docs/17 to build it from, and inventing thresholds from scratch would violate "never invent architecture." §8's "Institutional Trend" is resolved to the regime set `{TRENDING_BULLISH, TRENDING_BEARISH, ACCUMULATION, DISTRIBUTION}` for the SMC strategy's Market Match gate (docs/49 §4) - the four `MarketRegimeState` values most consistent with SMC's own vocabulary (structural trend and accumulation/distribution phases, ADR-040's existing definition), not an invented fifth regime value.

Reason

Building only what docs/17 actually specifies (rather than inventing Momentum Trading's requirements or guessing which single regime value "Institutional Trend" meant) keeps this phase's deterministic rules traceable to the source document, consistent with every prior phase's practice of flagging vision-doc gaps rather than silently filling them with invented specifics.

Alternatives Considered

Option A: Invent requirements for Momentum Trading (e.g. RSI/MACD momentum thresholds) - rejected; nothing in docs/17 specifies what "Momentum Trading" requires beyond its name, and inventing a full requirements checklist from nothing would be architecture invention, not implementation.

Option B: Treat "Institutional Trend" as literally matching zero regime values (SMC strategy always gets 0 Market Match) - rejected; unhelpful, and inconsistent with docs/17 §8's clear intent that SMC strategy is meant to be viable under real market conditions.

Option C (chosen): Seven strategies with docs/17-sourced requirements; Momentum Trading deferred; "Institutional Trend" mapped to the four most SMC-consistent regime values.

Trade-offs

Pros

Every implemented strategy's requirements trace directly to docs/17's text - no invented thresholds.

Momentum Trading being absent is an honest gap, not a silently-wrong guess.

Cons

Users expecting all 9 named strategies (docs/17 §4) will find "Range Trading" and "Momentum Trading" unavailable as distinct results - documented explicitly in docs/17's own update (docs/49 §3) and the API's out-of-scope note.

Future Review

Revisit Momentum Trading once docs/17 is updated with real, specific requirements (not this project's own invention) - likely alongside a broader Strategy Engine v2 pass.

---

# ADR-073

Title

Market Match Scoring: Regime-Compatibility Gate With Timeframe Partial Credit

Status

Accepted

Context

docs/17 §14 allocates 30 of 100 points to "Market Match" but never specifies how it's computed - only §15's worked example implies a mismatched strategy still scores nonzero overall (Mean Reversion scores 42 in what's presumably a trending market, not 0), meaning Market Match itself, or the overall score, isn't a hard binary gate to zero.

Decision

`market_match.py` scores each strategy 0-30 via: 30 points if the current `MarketRegimeState` (from `AnalysisConfidenceEngine`'s `.market_regime`) is in the strategy's compatible-regime set (docs/49 §4's table) AND the requested timeframe is in the strategy's preferred-timeframes list (docs/17 §7/§8/§12/§13); 20 points if regime-compatible but the timeframe isn't preferred; 0 points if the regime itself is incompatible. A strategy scoring 0 on Market Match is not automatically rejected outright (ADR-076 handles rejection via the *total* score and Market Match specifically) - its Evidence Quality/Confidence/Risk/Historical Performance components still contribute, matching docs/17 §15's own worked example.

Reason

A hard "Market Match=0 means total=0" rule would make docs/17 §15's Mean Reversion=42 example impossible to reproduce - the components must be independently additive, with Market Match as one weighted contribution among several, not a multiplicative gate.

Alternatives Considered

Option A: Market Match=0 forces total score to 0 (multiplicative gate) - rejected, contradicts docs/17 §15's own worked example directly.

Option B (chosen): Market Match is one additive component (0/20/30); rejection (ADR-076) is a separate downstream decision based on the total score and/or Market Match specifically being 0.

Trade-offs

Pros

Reproduces docs/17 §15's own worked example's shape (a regime-mismatched strategy still scores meaningfully above zero).

Timeframe partial credit (20 vs 30) rewards regime-correct-but-suboptimal-timeframe strategies more than a binary pass/fail would.

Cons

The 20-point partial-credit threshold is a starting point, not calibrated against real trading outcomes - same caveat as every prior scoring table.

Future Review

Revisit the partial-credit split (20/30) once real usage data exists to inform tuning, consistent with every prior scoring ADR's caveat.

---

# ADR-074

Title

Evidence Quality Scoring: Deterministic Per-Strategy Checklists From Already-Computed Evidence

Status

Accepted

Context

docs/17 §7-§13 give each strategy a bullet-point "Requirements" list (e.g. Trend Following: EMA Alignment, Strong ADX, Healthy Volume, High Confidence) but no scoring formula. A code audit (docs/49 §2) found every requirement maps onto an already-computed field from Technical Analysis, SMC, or Market Regime - none require new computation.

Decision

Each of the seven strategies (ADR-072) gets a dedicated requirements-checklist module (`app/services/strategy/requirements/<strategy>.py`) that checks its docs/17-specified requirements against the shared `AnalysisConfidenceEngine` evidence bundle, returning `(met_count, total_count)` for Evidence Quality's 25-point component (`25 * met_count / total_count`). Requirements docs/17 mentions but this project has no data source for (Spread for Scalping, Risk/Reward for Swing Trading) are **excluded from the denominator entirely** - never defaulted to met or unmet, since fabricating either would misrepresent unavailable data as evidence (mirrors ADR-065's "never fabricate spread" precedent).

Reason

Consistent with every deterministic-rule-table ADR in this project (051/055/059/060/064) - build from what's genuinely computable, exclude what isn't, never fabricate. Excluding ungateable requirements from the denominator (rather than counting them as automatically failed) avoids unfairly penalizing every strategy for a project-wide data gap that has nothing to do with that specific evaluation.

Alternatives Considered

Option A: Count Spread/RR as automatically "not met" since no data exists - rejected; this would systematically and artificially lower Scalping's and Swing Trading's Evidence Quality scores for a project-wide data gap unrelated to actual market conditions, not a genuine strategy mismatch.

Option B (chosen): Exclude ungateable requirements from the denominator; score is `met / (total - ungateable)`.

Trade-offs

Pros

No strategy is unfairly penalized for a project-wide data gap (no spread/RR source) that isn't specific to its own requirements quality.

Every requirement actually checked traces directly to docs/17's own bullet list for that strategy.

Cons

Scalping's and Swing Trading's Evidence Quality is measured against a smaller checklist than docs/17 literally lists - documented explicitly here and in docs/49, not silently narrowed.

Future Review

Revisit once a market-data provider reports live spread (ADR-065's follow-up) - Scalping's Spread requirement could then rejoin the denominator.

---

# ADR-075

Title

Historical Performance Defaults to a Uniform Neutral Score - No Data Source Exists

Status

Accepted

Context

docs/17 §14 allocates 10 of 100 points to "Historical Performance," but this project has no persisted trade outcomes, signals, or backtest data anywhere (confirmed: no `signals`/`trades` table exists, Phase 6/7 territory) - there is nothing to compute a real historical performance score from for any strategy.

Decision

`historical_performance.py` returns a uniform neutral score (5 of 10 points) for every strategy, regardless of which strategy is being evaluated - not tuned per-strategy, since there's no data to differentiate them by.

Reason

Mirrors the Confidence Engine's docs/15 v1.0 §10 deferred-historical-calibration precedent exactly: "requires a persisted trade-outcomes dataset that doesn't exist... needs its own design pass (and likely a Signal Engine, Phase 6) before it's buildable" (BACKLOG.md §15). A uniform neutral placeholder is honest about the absence of real data, unlike a fabricated per-strategy score that would look like real historical evidence but isn't.

Alternatives Considered

Option A: Omit the Historical Performance component entirely, rescaling the other four to sum to 100 - rejected; docs/17 §14 explicitly allocates 10 points to it, and silently redistributing weights would diverge from the documented formula without an ADR specifically justifying that redistribution.

Option B (chosen): Keep the 10-point component in the formula; populate it with a uniform neutral placeholder (5/10) until real data exists.

Trade-offs

Pros

Preserves docs/17 §14's documented 100-point formula shape exactly (30/25/20/15/10), so a future real implementation is a drop-in replacement, not a formula redesign.

Explicit and honest about the placeholder nature - never presented as if it were real historical data.

Cons

Every strategy's total score is currently capped at 95 (100 - 5 points of "used but uninformative" placeholder), a minor but real ceiling until real data exists.

Future Review

Revisit once a trade-outcomes/backtest dataset exists (likely alongside a future Signal Engine, Phase 6/7) - implement real historical performance scoring then, replacing this placeholder.

---

# ADR-076

Title

Strategy Rejection and Ranking Rules

Status

Accepted

Context

docs/17 §15/§16 show worked examples of ranking (Trend Following 94, SMC 91, Pullback 82, Breakout 78, Mean Reversion 42) and a primary/alternative/rejected split, but never specifies the actual rejection threshold or ranking tie-break rule.

Decision

`ranking.py` rejects a strategy if either its Market Match component (ADR-073) is 0 (regime-incompatible - a strategy fundamentally wrong for current conditions, regardless of its other components) or its total score falls below 50 (a strategy that's regime-compatible but weak on every other dimension). Every rejected strategy carries an explicit reason string (e.g. "Market regime (ranging) is incompatible with Trend Following" or "Total score 38 is below the minimum threshold of 50"). Among non-rejected strategies, the primary strategy is the highest-scoring one; all other non-rejected strategies become `alternative_strategies`, ranked by score descending. Ties are broken by enum declaration order (deterministic, no randomness).

Reason

A dual rejection rule (regime-incompatible OR too-weak-overall) matches docs/17 §16's own worked example, where Mean Reversion (score 42, presumably regime-mismatched) is explicitly listed as "Rejected" while Breakout (score 78) is not - a single fixed score threshold alone wouldn't distinguish "wrong methodology for this market" from "right methodology, mediocre setup," but this project's evidence-quality/confidence/risk components could theoretically produce a low total for a regime-compatible strategy too, which the 50-point floor catches independently.

Alternatives Considered

Option A: Reject only below a fixed score threshold (e.g. 60, matching docs/12's Trade Quality Reject tier) - rejected; doesn't independently catch a Market-Match=0 strategy that happens to score above the threshold from its other components alone, which would misleadingly present a regime-incompatible strategy as viable.

Option B (chosen): Reject on Market Match=0 OR total score below 50; rank remaining by score descending.

Trade-offs

Pros

Catches both failure modes (wrong methodology for the regime; right methodology but weak setup) independently.

Deterministic tie-breaking (enum order) avoids nondeterministic output for equal scores.

Cons

The 50-point floor is a starting point, not empirically calibrated - same caveat as every prior scoring/threshold ADR.

Future Review

Revisit the 50-point floor once real usage data exists to inform tuning, consistent with every prior scoring engine's Future Review note.

---

# ADR-077

Title

Single `AIOrchestratorEngine` Class Resolves the "AI Orchestrator" vs "AI Reasoning Engine" Naming Ambiguity

Status

Accepted

Context

docs/07_AI_ORCHESTRATOR.md §3's pipeline lists "AI Reasoning Engine" as a distinct step, while §7's priority list separately names "AI Explanation." docs/13_AI_REASONING_ENGINE.md is titled and scoped as its own component ("transforms structured evidence into a professional market analysis"). Read together, the two vision docs describe two conceptually distinct responsibilities - collecting/combining engine outputs (docs/07) and narrating them (docs/13) - but never state whether these are two deployable components or one.

Decision

Phase 6A implements **one** engine class, `AIOrchestratorEngine` (`app/services/ai_orchestrator_engine.py`), combining both responsibilities. "Orchestration" (docs/07: collect context, compute the deterministic recommendation) and "reasoning" (docs/13: narrate that recommendation in prose) are sequential steps inside a single `generate(asset, timeframe)` call, not two separate services calling each other. docs/07's "AI Reasoning Engine" pipeline step and "AI Explanation" priority-list entry, and docs/13's entire scope, all refer to the same component in this implementation.

Reason

Splitting these into two classes would add a service boundary (and likely a second HTTP hop or in-process call) with no corresponding architectural benefit - both steps share the same input (`AnalysisContext`), run in the same request, and have no independent failure mode worth isolating behind a separate interface (unlike, say, the provider abstraction, which genuinely benefits from being swappable). One class keeps the "context in, `AIAnalysisResult` out" contract simple and mirrors every prior phase's single-top-level-engine convention (`RiskManagementEngine`, `StrategyEngine`, etc.).

Alternatives Considered

Option A: Two classes, `AIOrchestrator` (context/decision) and `AIReasoningEngine` (LLM narration), with the orchestrator calling the reasoning engine - rejected; adds an internal service boundary with no corresponding testing or reuse benefit, since nothing else in this codebase calls "reasoning" independently of "orchestration."

Option B (chosen): One `AIOrchestratorEngine` class internally composed of the deterministic modules (§ADR-078 onward) plus the provider call.

Trade-offs

Pros

Simpler dependency graph, one top-level engine to inject and test, consistent with every prior phase's convention.

Resolves the docs/07-vs-docs/13 naming ambiguity explicitly rather than leaving it open to reinterpretation each time this code is touched.

Cons

The class has more internal collaborators (context builder, recommendation decision, candidate setup builder, invalidation builder, evidence extractor, prompt builder, provider, response parser, repository) than any prior single engine - mitigated by each collaborator being its own small, independently-tested module (ADR-078 onward), with the engine class itself only sequencing calls.

Future Review

Revisit only if a genuine need arises to call "reasoning" independently of "orchestration" (e.g. a future batch endpoint that pre-computes context separately) - not anticipated in 6A.

---

# ADR-078

Title

Recommendation (BUY/SELL/WAIT) Is Computed by a Deterministic Decision Module, Never the LLM

Status

Accepted

Context

docs/13_AI_REASONING_ENGINE.md §6 gives BUY/SELL/WAIT conditions only in prose ("Bullish evidence dominates," "Risk acceptable," "No critical conflicts") with no algorithm. This session's explicit constraint states the AI "must NOT... invent strategies" and must "consume deterministic outputs only," and ADR-005/006/007 already establish that business rules remain deterministic and AI receives structured evidence only. Phase 6 is nonetheless the first phase authorized to actually produce a recommendation (BACKLOG.md §19) - the question is whether that recommendation is computed by the LLM (reasoning over evidence) or by code (evaluating evidence against fixed rules), with the LLM only narrating the result.

Decision

A new deterministic module, `recommendation_decision.py` (`app/services/ai_orchestrator/recommendation_decision.py`), computes BUY/SELL/WAIT from the already-built `AnalysisContext` via a fixed decision tree (docs/50 §5): no viable candidate setup → WAIT; `RiskEvaluation.approved is False` → WAIT (honoring ADR-014's pre-existing Risk Engine veto authority); `ConfidenceLevel` in {VERY_LOW, LOW} → WAIT; `conflict_severity is HIGH` → WAIT (directly implementing docs/13 §9's worked conflict example); otherwise BUY or SELL matching the candidate direction. The LLM is never asked to decide the recommendation - it receives the already-decided value and narrates why, mirroring exactly how `ai_summary_generator.py` (ADR-051) never influences News Sentiment's already-computed label.

Reason

This is the single most important boundary decision in Phase 6: it lets the project cross into recommendation-generation (a genuinely new capability) without violating "AI performs reasoning only" (ADR-005) even once. A deterministic decision tree is also testable with fixed inputs/outputs the same way every prior phase's scoring/decision modules have been (`risk_management/decision.py`, `strategy/ranking.py`) - an LLM-generated recommendation would not be.

Alternatives Considered

Option A: Let the LLM generate the recommendation directly from the serialized context, with a prompt instructing it to follow docs/13 §6's rules - rejected; even a well-instructed LLM call is not deterministic or reliably testable, and would be the first place in this entire project where a business decision (not just narrative text) depends on a non-deterministic call, directly contradicting ADR-005/006.

Option B (chosen): Deterministic decision tree computes the recommendation; the LLM narrates it.

Trade-offs

Pros

Recommendation generation is fully deterministic, testable, and auditable - the same value is produced for the same inputs regardless of LLM availability or variance.

The system can still return a complete, correct recommendation even if the LLM call fails entirely (ADR-081's graceful degradation) - only the narrative prose is affected.

Cons

The decision tree's specific thresholds (confidence bands, conflict severity gate) are starting points, not empirically calibrated - same caveat as every prior scoring/threshold ADR in this project.

Future Review

Revisit the decision tree's thresholds once real usage data exists to inform tuning, consistent with every prior scoring engine's Future Review note.

---

# ADR-079

Title

Confidence, Risk Level, and Execution Guidance Are Reused Verbatim, Never Recomputed or AI-Narrated Into a Number

Status

Accepted

Context

docs/07_AI_ORCHESTRATOR.md §11 says "Confidence is calculated from evidence" without specifying by whom or how - this session's explicit constraint states the AI must not "compute confidence" or "compute risk." `AnalysisConfidenceEngine` (Phase 4D) and `RiskManagementEngine` (Phase 5C) already compute these values deterministically and are already fully tested.

Decision

`AIOrchestratorEngine` never recomputes confidence, risk level, or position/execution guidance. `confidence_score`/`confidence_level` come directly from `AnalysisConfidenceEngine.analyze().overall_confidence`/`.confidence_level`; `risk_level` and `execution_guidance` come directly from `RiskManagementEngine.evaluate().risk_level`/`.position_guidance` (only when a candidate setup exists, ADR-080). The LLM's involvement with these values is limited to writing a prose sentence *about* an already-fixed number (e.g. "confidence is 78%, driven by strong technical/SMC alignment") - it never outputs a confidence value of its own, and the response parser (ADR-081) does not accept one even if the model tries.

Reason

Directly satisfies this session's explicit constraint and extends ADR-005/006/007's established boundary (AI never computes what a deterministic engine already computes) to the two fields most likely to be conflated with "AI judgment" in a recommendation system. Reusing Phase 4D/5C's already-shipped, already-tested engines is also simply less work and more reliable than reimplementing equivalent logic inside the orchestrator.

Alternatives Considered

Option A: Let the LLM produce its own confidence estimate to "double-check" or blend with the engine's score - rejected; introduces a second, non-deterministic confidence signal that could disagree with the deterministic one, undermining trust in either, and violates this session's explicit constraint outright.

Option B (chosen): Single source of truth per field, always the deterministic engine, never the LLM.

Trade-offs

Pros

Zero risk of the LLM producing a confidence/risk value that disagrees with, or is more/less conservative than, the deterministic engines' already-validated output.

Cons

None identified - this is a direct extension of an already-established project-wide principle.

Future Review

None expected - revisit only if a future phase deliberately wants an LLM-blended confidence score, which would need its own ADR explicitly overturning this one.

---

# ADR-080

Title

`candidate_setup_builder.py` Deterministically Resolves the Risk-Management-Needs-a-Setup Chicken-and-Egg Problem

Status

Accepted

Context

`RiskManagementEngine.evaluate()` (ADR-062) requires a caller-supplied candidate trade setup (direction, entry price, stop-loss, take-profit) to evaluate - but nothing upstream of the AI Orchestrator produces one. Strategy Engine (Phase 5D) faced the same shape of problem and resolved it by not calling `RiskManagementEngine.evaluate()` at all (ADR-071, reusing only its sub-modules). The AI Orchestrator's job is different: it must actually reach a BUY/SELL/WAIT recommendation, which - if not WAIT - genuinely requires real entry/stop/target prices to be useful at all (docs/07 §5's documented output includes them).

Decision

A new deterministic module, `candidate_setup_builder.py` (`app/services/ai_orchestrator/candidate_setup_builder.py`), builds a candidate trade setup **only if** `StrategyEvaluation.primary_strategy` is non-null and its implied direction (derived from `MarketRegimeResult.trend_regime.direction`) is unambiguous. `entry_price` = latest close; `stop_loss` = beyond the nearest support/resistance level or 1.5x ATR, whichever is more conservative (reuses `TechnicalAnalysisResult.support`/`.resistance`/`.volatility.atr`, invents no new data); `take_profit` = entry ± the greater of a 2:1 risk/reward multiple or the nearest opposing SMC structure. If Strategy Engine rejected every strategy, or direction is ambiguous, no candidate is built and `RiskManagementEngine.evaluate()` is never called - the recommendation is WAIT (ADR-078).

Reason

This is genuinely new deterministic logic this project didn't need before Phase 6, because no prior engine needed to propose a *specific* trade - only evaluate one already given to it (Risk Management, ADR-062) or judge methodology fit in the abstract (Strategy Engine, ADR-071). Building the candidate from already-computed Technical Analysis/SMC evidence (never inventing a price) keeps it consistent with every prior "never invent data" precedent in this project.

Alternatives Considered

Option A: Skip Risk Management entirely in the AI Orchestrator, the same way Strategy Engine does (ADR-071) - rejected; unlike Strategy Engine (which only judges methodology fit), the AI Orchestrator's whole purpose is to reach an actionable recommendation, and docs/07 §7/docs/13 §8 both rank Risk Engine as the highest-priority evidence source - skipping its actual `evaluate()` call (not just its sub-modules) would mean the recommendation never receives a genuine hard-reject check against a real, specific trade.

Option B (chosen): Build a genuine candidate setup deterministically, then call the real `RiskManagementEngine.evaluate()` against it.

Trade-offs

Pros

The recommendation's entry/stop/target prices, when present, have actually passed Risk Management's real hard-reject rules (extreme volatility, extreme spread-if-supplied, critical economic events, R:R below minimum, unrealistic stop distance) - not just Strategy Engine's softer methodology-fit checks.

Cons

The candidate-setup construction rules (stop distance, target multiple) are this project's own reasonable starting point, not sourced from any docs/12/17 formula written for this exact purpose - flagged explicitly, same caveat class as every prior hand-tuned rule table.

Future Review

Revisit the specific stop/target construction rules once real usage data exists to inform tuning.

---

# ADR-081

Title

`AIProvider` Protocol Abstraction; OpenAI Structured Output Enforced; One Retry Then Graceful Template Fallback

Status

Accepted

Context

docs/35_AI_PROMPT_ARCHITECTURE.md names a "Model Routing" concept with categories (Reasoning, Summarization, Educational, Conversation, Future Multi-Agent) but no routing logic, and never names a concrete provider. This session's review explicitly asks for a provider abstraction supporting future providers (Anthropic, Gemini, local) without changing orchestration logic. `app/services/news_sentiment/ai_summary_generator.py` (ADR-051) is this project's only existing LLM-call precedent: an isolated httpx-based OpenAI client with an injectable `transport` for testing, graceful `None` on any failure, never blocking its caller.

Decision

`AIProvider` (`app/services/ai_orchestrator/providers/base.py`) is a `typing.Protocol` (`name`, `generate(request) -> AIGenerationResponse`, `health_check()`), mirroring `NewsProvider`/`EconomicCalendarProvider`'s exact shape. `OpenAIProvider` (`providers/openai_provider.py`) is the sole real implementation for 6A, reusing `ai_summary_generator.py`'s httpx-Client-with-injectable-`transport` pattern, extended to request OpenAI's structured-output mode (`response_format: {"type": "json_schema", ...}`, supported by the already-configured `gpt-4o-mini`) so the model is constrained to the `reasoning` JSON schema at generation time. `MockAIProvider` (`providers/mock.py`) exists purely for test injection, mirroring `httpx.MockTransport`'s role in `test_news_ai_summary_generator.py` - not a production fallback. On a transient failure (timeout, 5xx), the provider is retried once (`ai_retry_max_attempts`/`ai_retry_backoff_seconds` settings, mirroring `market_data_retry_max_attempts`/`..._backoff_seconds`'s naming); on any further failure, or on a still-malformed response after one "return valid JSON" follow-up, the orchestrator falls back to a deterministic template `reasoning` (`summary_fallback.py`, mirrors `analysis_confidence/summary_builder.py`'s no-AI-text precedent) and sets `ai_available=False` - the request never fails outright.

Reason

The Protocol shape directly reuses a pattern already proven twice in this codebase (News, Economic Calendar); a future Anthropic/Gemini/local provider is a pure addition to `_PROVIDER_FACTORIES`, zero change to `AIOrchestratorEngine`. Structured output at the API level is strictly better than prompt-only JSON instructions for reducing malformed-response risk at the source, not just catching it after the fact. Graceful degradation (never a hard failure) is the direct, load-bearing consequence of "AI must never replace deterministic engines" (this session's core principle) - every field except `reasoning` is already fully computed before the provider is even called.

Alternatives Considered

Option A: No retry, fail the whole request if the LLM call fails - rejected; would make the entire recommendation (which is otherwise fully computed and correct) unavailable due to a transient LLM outage, directly contradicting the principle that deterministic engines remain authoritative regardless of AI availability.

Option B: Unlimited retries until success - rejected; unbounded latency/cost for a non-critical-path field (narrative prose only), with no benefit over one retry plus a safe fallback.

Option C (chosen): One retry, then graceful template fallback, never a hard failure.

Trade-offs

Pros

The response is always complete and correct on every field except `reasoning`, regardless of LLM/provider health.

Future providers require zero orchestration-logic changes, mirroring this project's two prior provider-abstraction precedents exactly.

Cons

`OpenAIProvider` is the only real (non-mock) implementation shipped in 6A - Anthropic/Gemini/local remain unimplemented until a real need and API key exist, the same "mock/real-provider split, real one deferred until needed" shape as ADR-050/056, except here the first real provider (OpenAI) already exists from Phase 5A rather than being deferred.

Future Review

Revisit when a second real provider is actually needed (cost, redundancy, or a specific model capability) - add it to `_PROVIDER_FACTORIES` following `OpenAIProvider`'s shape, no orchestration change required.

---

# ADR-082

Title

`ai_analysis` Is Persisted With `CreatedAtMixin` - the First Engine Output This Project Persists for Genuine Non-Reproducibility

Status

Accepted

Context

Every Phase 4/5 engine is stateless (or, for SMC/News/Economic Calendar, persists only genuinely new upstream facts) because re-running the same deterministic code against the same candle/event data reproduces the exact same result - there was never a reason to persist an *engine's own computed output* purely for later retrieval. An LLM call is different: even at low temperature, the exact narrative text is not perfectly reproducible on replay, and ADR-015 already requires "every AI decision must be replayable." `docs/03_DATABASE_DESIGN.md` §1 requires every table to have both `created_at` and `updated_at`, but §10's `ai_analysis` field list shows only `created_at` - the same class of contradiction already resolved case-by-case for `news_articles` (ADR-053), `smc_events`, and others.

Decision

`ai_analysis` (`app/models/ai_analysis.py`) is a new, genuinely persisted table using `UUIDMixin` + `CreatedAtMixin` (not `TimestampMixin`) - once generated, an analysis row represents "what was recommended at time X," never rewritten in place, the same append-only reasoning already applied to `news_articles`. Fields: `id`, `asset_id`, `timeframe`, `recommendation`, `confidence_score`, `confidence_level`, `risk_level`, `entry_price`/`stop_loss`/`take_profit` (nullable - null for WAIT), `reasoning` (JSON, the seven-section structure), `supporting_evidence`/`conflicting_evidence`/`risks`/`invalidation_conditions` (JSON lists), `execution_guidance`, `model_name`, `prompt_version`, `ai_available` (bool), `latency_ms`, `warnings` (JSON list), `created_at`. `signals` (docs/03 §11) is explicitly out of scope for 6A (ADR-084) - a future Signal Engine's own table.

Reason

This is the first engine output in the project where persistence is justified by genuine non-reproducibility, not mere convenience - resolves docs/03 §1's contradiction for this specific table using the same append-only reasoning already established, rather than leaving it open or defaulting to `TimestampMixin` without justification.

Alternatives Considered

Option A: Stay stateless like every prior engine, recompute on every request - rejected; the LLM-narrated portion is not reproducible, so "recompute on demand" would silently change historical analyses' wording on every re-fetch, directly undermining ADR-015's replayability requirement.

Option B (chosen): Persist with `CreatedAtMixin`, append-only.

Trade-offs

Pros

Satisfies ADR-015/ADR-018's replayability/versioning requirements directly (`prompt_version`/`model_name` recorded per row).

Consistent with the project's existing append-only-vs-mutable mixin decision framework (ADR-053/058), not a new convention.

Cons

First new migration since Phase 5B's `economic_events` - a real schema change, unlike every Phase 5C/5D engine (no new table).

Future Review

Revisit if a future need arises to mutate a stored analysis in place (e.g. marking it as acted-upon) - would need `TimestampMixin` or a separate mutable status table at that point, not retrofitted onto this append-only design speculatively now.

---

# ADR-083

Title

`POST /analysis/ai/{symbol}` Requires Authentication - the First Analysis-Family Route to Do So

Status

Accepted

Context

Every analysis-family route built so far (Technical Analysis, SMC, Market Regime, Confidence, News, Economic Calendar, Risk Management, Strategy) is public with no authentication. Phase 6A's endpoint is the first to invoke a real, paid LLM call on every request and the first to persist a new database row per request - both first-of-their-kind cost/abuse surfaces in this project.

Decision

`POST /analysis/ai/{symbol}` and `GET /analysis/ai/{id}` require an authenticated user, reusing the existing `get_current_user` dependency (`app/dependencies/auth.py`, Phase 2C) - no new authentication mechanism is built. `GET /analysis/history` is likewise authenticated and scoped to the requesting user.

Reason

Ties LLM cost to an identifiable account, a reasonable first checkpoint before any dedicated rate-limiting/quota infrastructure exists (BACKLOG.md already tracks that as unimplemented project-wide). Reuses the project's existing, already-tested authentication dependency rather than inventing a new authorization mechanism specific to this one route.

Alternatives Considered

Option A: Keep it public, consistent with every prior analysis route - rejected; unlike every prior route, this one has a real, non-negligible marginal cost per call and writes a new row per call, both of which are reasonable justifications for a different security posture than the free deterministic engines.

Option B (chosen): Require authentication via the existing `get_current_user` dependency.

Trade-offs

Pros

Ties cost to an identifiable account without inventing new rate-limiting infrastructure.

Reuses an already-shipped, already-tested dependency - zero new authentication code.

Cons

Breaks this project's prior "every analysis route is public" pattern - a deliberate, explicitly-flagged first exception, not an oversight.

Future Review

Revisit once real rate-limiting/quota infrastructure exists (tracked in BACKLOG) - authentication may then be paired with a per-user quota rather than being the sole cost-control mechanism.

---

# ADR-084

Title

Phase 6A Scope Boundary: AI Orchestrator and AI Reasoning Only; Signal Engine and AI Chat Assistant Deferred

Status

Accepted

Context

`docs/30_DEVELOPMENT_ROADMAP.md`'s Phase 6 lists four items - AI Orchestrator, AI Reasoning, Signal Engine, AI Chat - as one undifferentiated block, unlike every prior phase (1 through 5), which had explicit sub-phase decomposition (e.g. 5A-5D). The user's request for this session explicitly scoped work to "AI Orchestrator / AI Reasoning Engine."

Decision

Phase 6 is decomposed into sub-phases for the first time, mirroring the 4A-4D/5A-5D convention: **6A** (AI Orchestrator + AI Reasoning Engine, this session, one combined engine per ADR-077), **6B** (Signal Engine, not started), **6C** (AI Chat Assistant, not started), with a **6D** placeholder reserved if a further split proves necessary. `signals` (docs/03 §11), any batch analysis endpoint, and any chat/conversational interface are explicitly out of scope for 6A.

Reason

Every prior multi-part phase in this project was decomposed into sub-phases with their own documentation-first review before implementation (Phase 4: TA/SMC/Regime/Confidence; Phase 5: News/Economic/Risk/Strategy) - applying the same discipline to Phase 6 keeps scope bounded and each sub-phase's ADRs/architecture doc focused on one coherent unit of work, consistent with how this project has operated throughout.

Alternatives Considered

Option A: Build all four Phase 6 items in one undifferentiated pass - rejected; Signal Engine's and AI Chat Assistant's own architecture (persistence model, API surface, guardrails) haven't been documented or reviewed yet, and building them without that review would violate this project's consistent documentation-first practice.

Option B (chosen): Sub-phase decomposition (6A/6B/6C), each with its own documentation-first review.

Trade-offs

Pros

Keeps each sub-phase's scope, ADRs, and architecture doc focused and reviewable, consistent with every prior phase.

Cons

None identified - this is process discipline, not a technical trade-off.

Future Review

None expected - 6B (Signal Engine) and 6C (AI Chat Assistant) each begin with their own documentation review and implementation plan when scheduled, following this same process.

---

# ADR-085

Title

Signal Engine Is a Thin Wrapper Over AI Orchestrator, Not an Independent Evidence-Weighting Pipeline

Status

Accepted

Context

`docs/11_SIGNAL_ENGINE.md` (written before Phase 4-6 existed) describes the Signal Engine as an independent pipeline that collects raw evidence from every engine, applies its own weight distribution (Technical 35% / SMC 30% / Economic 15% / News 10% / Risk 10%), computes its own confidence score, resolves conflicts, and generates entry/stop/target from scratch (docs/11 §2-§13). Phase 6A's `AIOrchestratorEngine` (docs/50) already does almost all of this: `AnalysisConfidenceEngine` (ADR-046) owns cross-engine confidence weighting (a different, already-implemented scheme - Technical 25/SMC 25/Regime 20/Cross-Engine Agreement 20/Completeness 5/Freshness 5), `recommendation_decision.py` (ADR-078) owns the deterministic BUY/SELL/WAIT decision tree, and `candidate_setup_builder.py` (ADR-080) owns entry/stop/target construction. Building docs/11's pipeline as literally described would duplicate all of this.

Decision

`SignalEngine` (`app/services/signal_engine.py`) calls `AIOrchestratorEngine.generate()` exactly once and persists its result as a `Signal` row (docs/03 §11) - it introduces no new evidence weighting, confidence computation, or recommendation logic of its own. docs/11 §5's weight-distribution table and §16's flat output format are documented (docs/51 §1) as superseded by the already-implemented Confidence Engine + AI Orchestrator decision tree, the same treatment as docs/08 §9, docs/12's Signal-premise conflict, and docs/17's strategy-list corrections in prior phases.

Reason

This project's strongest precedent - reuse-first design - was already established by Strategy Engine (ADR-071, zero new external data sources) and AI Orchestrator itself (docs/50 §4, "no bespoke re-derivation of anything Phase 4A-5D already computes"). Signal Engine sits at the very top of the evidence pipeline (docs/02 §7's "Signal Generation" is the pipeline's last step), so by the time it runs, every input it could possibly want has already been computed by an upstream engine - there is nothing left for it to independently derive.

Alternatives Considered

Option A: Implement docs/11's independent weighted-evidence pipeline as literally written - rejected, this directly duplicates Phase 6A's already-built and already-tested decision logic, and would produce two different, potentially conflicting BUY/SELL/WAIT verdicts for the same market conditions (one from `AIOrchestratorEngine`, one from `SignalEngine`) with no principled way to reconcile them.

Option B (chosen): Thin wrapper over `AIOrchestratorEngine`, persisting its already-decided output.

Trade-offs

Pros

Zero duplicated decision logic; a signal's recommendation is always identical to its underlying `ai_analysis` row's recommendation, by construction.

Consequences

Positive

The strongest reuse ratio of any engine in this project - Phase 6B adds no new evidence source at all (docs/51 §7).

Negative

docs/11's independently-designed weight distribution and confidence formula are never implemented as written - acceptable since they were superseded by a more thoroughly reviewed, already-shipped design (ADR-046/078), not abandoned without replacement.

Future Review

None expected unless a future requirement genuinely needs a second, independent recommendation source to cross-validate against AI Orchestrator's - not currently anticipated.

---

# ADR-086

Title

A Signal Is a Persisted BUY/SELL Trade Call Only; WAIT Recommendations Produce No Signal Row

Status

Accepted

Context

`AIOrchestratorEngine.generate()` can return `Recommendation.WAIT` (ADR-011 - WAIT is a valid recommendation), with `entry_price`/`stop_loss`/`take_profit` all null (docs/03 §10). `docs/03 §11`'s `signals` table has no field capable of representing "no trade" - `signal_type`, `entry`, `stop_loss`, `take_profit` all presume an actionable direction.

Decision

`SignalEngine.generate()` persists a `Signal` row only when the wrapped `AIOrchestratorEngine.generate()` result is `BUY` or `SELL`. A `WAIT` result returns a `SignalGenerationResult` with `signal=None` - no row is written.

Reason

A "signal" is definitionally an actionable trade call (docs/11 §1: "generating the final trading recommendation" in the context of §9-§12's entry/stop/target generation) - a WAIT outcome is the *absence* of one, not a degenerate signal with null fields. The full reasoning for *why* a WAIT was reached remains fully available via the `analysis_id` (every `AIOrchestratorEngine.generate()` call persists an `ai_analysis` row regardless of recommendation, ADR-082) - nothing is lost by not also creating a `signals` row for it.

Alternatives Considered

Option A: Persist a `Signal` row for every recommendation including WAIT, with `signal_type=WAIT` and null entry/stop/target - rejected, `docs/03 §11`'s field list has no precedent for a directionless signal, and every downstream consumer of `GET /signals` (dashboard "latest signals," Telegram notification, bookmarking) expects an actionable trade, not a null one.

Option B (chosen): No row for WAIT; caller inspects `SignalGenerationResult.recommendation` directly.

Trade-offs

Pros

`signals` table stays exactly what its schema implies - actionable calls only. No nullable-signal_type special-casing needed anywhere downstream.

Cons

A caller polling `POST /signals/generate/{symbol}` on every WAIT outcome accumulates no persisted history of "we checked and it was WAIT" - only the underlying `ai_analysis` row (via `GET /analysis/history`) has that trail.

Future Review

Revisit only if a future requirement needs a queryable history of WAIT outcomes specifically through the `/signals` surface rather than `/analysis/history`.

---

# ADR-087

Title

Single Take-Profit Reused from AI Orchestrator; TP1/TP2/TP3 Splitting Deferred

Status

Accepted

Context

`docs/11_SIGNAL_ENGINE.md` §11 lists TP1/TP2/TP3 as the Take Profit output shape, but defines no formula for splitting a single target into three - no document anywhere in this project specifies one. `AIOrchestratorEngine`'s `candidate_setup_builder.py` (ADR-080) produces exactly one `take_profit` value (`entry -+ max(2x risk distance, nearest opposing SMC structure)`).

Decision

`Signal.take_profit` stores the single value reused verbatim from `AIAnalysisResult.take_profit`. TP1/TP2/TP3 splitting is not implemented.

Reason

Inventing a three-way split (e.g. 1x/2x/3x risk distance, or partial-close percentages) with no sourced formula would violate this project's "never invent architecture" rule - the same reasoning already applied to Strategy Engine's deferred Momentum Trading (ADR-072, zero defined requirements) and Risk Management's excluded Spread/RR requirements (ADR-074).

Alternatives Considered

Option A: Invent a TP1/TP2/TP3 formula now (e.g. 1x/2x/3x risk distance) - rejected, not sourced from any doc; would need to be recorded as an arbitrary starting point with no basis, unlike every prior scoring/threshold constant in this project (ADR-028/030/035 etc.), which at least extrapolated from a stated example or partial specification.

Option B (chosen): Single TP, matching AI Orchestrator exactly, deferred multi-target splitting.

Trade-offs

Pros

No arbitrary, undocumented formula introduced. `Signal.take_profit` is guaranteed consistent with the underlying `ai_analysis` row it derives from.

Cons

Does not fulfill docs/11 §11's literal three-level output - a real, acknowledged gap versus the original vision document.

Future Review

Revisit once a real requirement (e.g. a specific partial-close/scale-out strategy) defines a concrete TP1/TP2/TP3 formula to implement against.

---

# ADR-088

Title

Signal Status: ACTIVE (Written) and EXPIRED (Read-Time-Computed) Only; Remaining docs/11 §18 States Deferred

Status

Accepted

Context

`docs/11_SIGNAL_ENGINE.md` §18 defines eight signal statuses (Draft, Active, Triggered, Expired, Cancelled, Closed, Successful, Stopped Out). Reaching Triggered/Closed/Successful/Stopped Out requires live price-monitoring infrastructure that doesn't exist anywhere in this project (no scheduled task compares stored entry/stop/target against incoming candles), and their exact trigger semantics are undefined - `candidate_setup_builder.py` (ADR-080) always uses "latest close" as `entry_price`, so there is no meaningful distinction between a signal being "placed" and being "triggered" the way a genuine limit/stop order would have. Cancelled requires an admin/user action endpoint `docs/04` never specifies for signals.

Decision

`Signal.status` is written as `ACTIVE` at creation - the only value 6B's code ever writes. `EXPIRED` is computed at read time only (`app/services/signal/status_resolver.py`), comparing `created_at` against `settings.signal_ttl_hours` (default 24) - never persisted back to the row. The remaining six `SignalStatus` enum values are reserved (defined on the enum, reachable by a future phase without a migration) but unreachable through any 6B code path.

Reason

This mirrors Economic Calendar's `risk_window`/`market_bias` precedent exactly (ADR-060/061): a value that is a function of continuously-advancing wall-clock time is correct only at the instant it's computed and stale immediately after, so it must never be stored. Building genuine trigger/close/outcome detection now would mean inventing trigger semantics (touch vs. close, tolerance) with no specification to build against - the same category of gap already deferred for Risk Management's position tracking (ADR-067) and Strategy Engine's historical performance (ADR-075).

Alternatives Considered

Option A: Build full live-price auto-monitoring now (a new Celery task polling candles per open signal, transitioning status automatically) - rejected, requires inventing undefined trigger semantics, and is closer to Phase 7 (notifications/dashboard) territory than Phase 6B's scope.

Option B (chosen): ACTIVE (written) + EXPIRED (read-time-computed) only, remaining states reserved.

Trade-offs

Pros

No invented trigger semantics. Enum values reserved now mean a future phase can start writing them without a schema migration.

Cons

`GET /signals?status=successful` (or similar) returns nothing until a future phase implements outcome tracking - `signals` table's `triggered_at`/`closed_at`/`profit_loss` columns stay null indefinitely under 6B.

Future Review

Revisit once a live price-monitoring design (touch-vs-close trigger rule, tolerance, timeframe to monitor against) is specified - this needs its own design pass, not a quiet addition.

---

# ADR-089

Title

On-Demand Signal Generation via New Endpoint `POST /signals/generate/{symbol}`

Status

Accepted

Context

`docs/04_API_SPECIFICATION.md`'s original Signals section (added during Phase 6A's drafting, deferred per ADR-084) lists only `GET /signals`, `GET /signals/{id}`, `POST /signals/bookmark`, `DELETE /signals/bookmark/{id}` - all presuming signals already exist, implying a scheduled/proactive background generation model (matching docs/11 §17's lifecycle ending in "Notify Dashboard" / "Send Telegram", and News/Economic Calendar's Celery Beat ingestion-pipeline precedent). But no asset/timeframe "watchlist" or scheduling configuration exists anywhere in this project to drive an unattended generation job, and every prior LLM-cost-incurring action in this project (`POST /analysis/ai/{symbol}`, ADR-083) is a synchronous, caller-initiated, authenticated request - never a background job spending API budget with no request behind it.

Decision

Add `POST /signals/generate/{symbol}?timeframe=` (authenticated, mirrors `POST /analysis/ai/{symbol}`'s pattern exactly) as the mechanism that produces signals. `docs/04` is updated to add this endpoint's contract. A scheduled/proactive Celery Beat generation job is explicitly rejected for 6B.

Reason

An unattended job calling a real, metered LLM provider on a fixed schedule for a configured set of assets has real, ongoing cost implications and needs its own capacity/budget decision - not something to introduce as a side effect of building the persistence layer around an already-decided synchronous pattern. The on-demand model also keeps Signal Engine consistent with every other 6A endpoint a caller has already been using.

Alternatives Considered

Option A: Celery Beat scheduled generation, matching docs/04's literal (GET-only) endpoint list - rejected for 6B; would require a new "which assets/timeframes to auto-generate for" configuration surface that doesn't exist, and commits to an ongoing LLM spend schedule without an explicit budget decision from the user.

Option B (chosen): On-demand `POST /signals/generate/{symbol}`, added to docs/04 as a new endpoint beyond its original draft.

Trade-offs

Pros

Consistent with the already-shipped `POST /analysis/ai/{symbol}` pattern callers already understand. No new unattended-spend surface introduced without an explicit decision.

Cons

Diverges from docs/04's original (pre-implementation) Signals section, which assumed signals would already exist by the time `GET /signals` is called - `docs/04` is corrected accordingly (see docs/51 §6), the same "update docs to match the reviewed, implemented reality" practice as BACKLOG.md §7's prior examples.

Future Review

Revisit if a real requirement for proactive, unattended signal generation emerges (e.g. a dashboard "watchlist auto-scan" feature) - that would need its own budget/scheduling design, layered on top of this same `SignalEngine.generate()` method rather than replacing it.

---

# ADR-090

Title

`signal_bookmarks` Is an Inferred Join Table, Not Specified in docs/03

Status

Accepted

Context

`docs/04_API_SPECIFICATION.md` lists `POST /signals/bookmark` / `DELETE /signals/bookmark/{id}` (drafted during Phase 6A, deferred per ADR-084), but `docs/03_DATABASE_DESIGN.md` reserves no table for per-user signal bookmarks - `signals` itself has no `user_id` column (it is asset-scoped like every other analysis-engine output, not user-scoped).

Decision

Add `signal_bookmarks` (`app/models/signal_bookmark.py`): `id`, `user_id` (FK `users.id`, cascade), `signal_id` (FK `signals.id`, cascade), `created_at`, with a unique constraint on `(user_id, signal_id)`.

Reason

Follows `OAuthAccount`'s `(provider, provider_user_id)` uniqueness precedent (ADR-022) exactly - the same "inferred correctness requirement, not literally specified, recorded here per CLAUDE.md's 'never invent architecture' rule so the schema decision stays traceable" pattern.

Alternatives Considered

Option A: A `bookmarked_signal_ids` JSON array column on `User` - rejected, doesn't scale to indexed lookups ("is this signal bookmarked by this user," "list this user's bookmarks") the way a proper join table with a unique constraint does, and has no precedent anywhere else in this schema (every other many-to-many-shaped relationship in this project uses a real table, e.g. `watchlist_items`).

Option B (chosen): Dedicated `signal_bookmarks` join table with a uniqueness constraint.

Trade-offs

Pros

Standard, indexable many-to-many shape; prevents duplicate bookmarks at the database level, not just in application logic.

Cons

None identified; a unique constraint on this pair has no legitimate case for duplication, same reasoning as ADR-022.

Future Review

None expected unless bookmarks need their own metadata (e.g. a user note) beyond simple presence/absence.

---

# ADR-091

Title

`signals` Uses `CreatedAtMixin`; `created_at` Is an Inferred Addition Beyond docs/03 §11's Field List

Status

Accepted

Context

`docs/03_DATABASE_DESIGN.md` §11's `signals` field list (`id`, `analysis_id`, `asset_id`, `signal_type`, `entry`, `stop_loss`, `take_profit`, `risk_reward`, `confidence`, `status`, `triggered_at`, `closed_at`, `profit_loss`) includes no timestamp at all - the same class of gap BACKLOG.md §1 already tracks for several other tables against docs/03 §1's stated "every table needs created_at" default.

Decision

`Signal` (`app/models/signal.py`) uses `UUIDMixin` + `CreatedAtMixin`. `created_at` is written at generation time.

Reason

Needed for two concrete, load-bearing purposes, not just to satisfy docs/03 §1's general default: ordering `GET /signals`' "latest signals" response, and computing TTL-based `EXPIRED` status (ADR-088) - `status_resolver.py` has no other timestamp to compare against. A signal row is "what was generated at time X," never rewritten in place by 6B (ADR-086/088 - `triggered_at`/`closed_at` are separate, distinct timestamps for a future phase's outcome tracking, not an `updated_at`), the same append-only reasoning as `ai_analysis` (ADR-082) and `news_articles` (ADR-053).

Alternatives Considered

Option A: No timestamp column at all, matching docs/03 §11's literal (incomplete) field list - rejected, `EXPIRED` status computation and `GET /signals`' implicit recency ordering both have a genuine, immediate need for one; this is not a speculative addition.

Option B: `TimestampMixin` (created_at + updated_at) - rejected, a signal row's `status` is intentionally never rewritten by 6B's own code (ADR-088's `EXPIRED` is read-time-computed, never stored), and `triggered_at`/`closed_at` already serve as the future phase's mutation timestamps once outcome tracking is built - a generic `updated_at` would add no additional information.

Option C (chosen): `CreatedAtMixin` only.

Trade-offs

Pros

Matches the append-only precedent already established for `ai_analysis`/`news_articles`. Sufficient for both of 6B's actual needs (ordering, TTL expiry).

Cons

None identified.

Future Review

Revisit if a future phase's outcome-tracking work (ADR-088's deferred states) finds it needs a genuine `updated_at` beyond `triggered_at`/`closed_at` - not currently anticipated.

---

# ADR-092

Title

AI Chat Extends the Existing `AIProvider` Protocol with `generate_chat_reply()`, Not a New OpenAI Client

Status

Accepted

Context

`AIProvider.generate()` (Phase 6A, ADR-081) always forces OpenAI's structured-output JSON-schema mode and always sends exactly a fixed system+user message pair - built specifically for the seven-section `reasoning` document. AI Chat needs free-text, multi-turn replies (system prompt + prior conversation turns + a new question) - a genuinely different request shape, not a variant that could reuse `AIGenerationRequest`/`generate()` unmodified. The user's explicit instruction for this phase: reuse the existing OpenAI integration, do not build a second client, do not duplicate prompt-building logic.

Decision

Add one new method to the same `AIProvider` Protocol and the same `OpenAIProvider` class: `generate_chat_reply(request: AIChatRequest) -> AIChatResponse`, where `AIChatRequest` carries a `messages: list[ChatTurn]` (role + content) and `max_tokens`, with no `json_schema` field. `OpenAIProvider.generate_chat_reply()` shares the exact same `httpx.Client` construction (base URL, auth header, timeout, injectable transport) and the exact same status-code-to-exception classification as `generate()`, factored into a shared private helper - the two methods differ only in the request body sent to `/chat/completions` (a full message list, no `response_format`). `MockAIProvider` gains a matching method for test injection, mirroring its existing `generate()` mock.

Reason

`generate()` and `generate_chat_reply()` are two capabilities of the same integration (same API key, same base URL, same timeout, same error taxonomy), not two integrations - splitting them into a separate `ChatOpenAIProvider` class would duplicate every line of connection/error-handling logic that already exists and is already tested (`test_ai_openai_provider.py`). Extending the Protocol additively (a new method, `generate()` untouched) mirrors this project's established pattern for growing an interface without breaking existing callers (`MarketRegimeEngine.analyze()`'s optional keyword-only parameters, ADR-049).

Alternatives Considered

Option A: Force chat replies through `generate()`'s existing structured-output shape (e.g. a trivial one-field JSON schema wrapping the reply text) - rejected, forces every chat call through response_format machinery that exists specifically to constrain the seven-section reasoning document, and awkwardly encodes a free-text multi-turn conversation as a single user_prompt string, losing genuine multi-turn structure.

Option B: A new, separate `ChatAIProvider`/`ChatOpenAIProvider` class with its own `httpx.Client` construction - rejected, explicitly against this phase's brief ("do not create another OpenAI client"); would duplicate `OpenAIProvider`'s connection/auth/timeout/error-classification code for no benefit.

Option C (chosen): One new Protocol method, one shared client, one shared error-classification helper.

Trade-offs

Pros

Zero duplicated HTTP/auth/error-handling code. `AIProvider` remains the single interface every AI-dependent engine (`AIOrchestratorEngine`, now `AIChatEngine`) depends on, never a concrete provider class.

Cons

`AIProvider` now has two methods instead of one - a caller implementing the Protocol (e.g. a future Anthropic/Gemini provider, docs/50 §8) must implement both, even if a given use case only needs one. Judged acceptable since both existing use cases (Phase 6A, Phase 6C) are core to this project, not optional extensions.

Consequences

Positive

`AIOrchestratorEngine`'s existing `generate()` call path and every Phase 6A test are completely unaffected - purely additive.

Negative

None identified beyond the Protocol-surface growth noted above.

Future Review

Revisit if a third, materially different AI capability (e.g. embeddings, image analysis) is ever needed - at that point, consider whether `AIProvider` should split into narrower, capability-specific Protocols rather than continuing to grow one interface.

---

# ADR-093

Title

AI Chat Reuses `ContextBuilder` for All Engine Grounding - No New Evidence-Gathering Code

Status

Accepted

Context

This phase's brief requires AI Chat to be able to explain Technical Analysis, SMC, Market Regime, Analysis Confidence, News Sentiment, Economic Calendar, Risk Management, and Strategy Engine output - eight engines. `app.services.ai_orchestrator.context_builder.ContextBuilder.build(asset, timeframe)` (Phase 6A, docs/50 §3) already composes exactly this set (via `AnalysisConfidenceEngine`, which itself composes Technical Analysis/SMC/Market Regime; plus `NewsSentimentEngine`, `EconomicCalendarEngine`, `StrategyEngine`, and conditionally `RiskManagementEngine`) into one `AnalysisContext`, calling each engine at most once.

Decision

`AIChatEngine` calls `ContextBuilder.build(asset, timeframe)` directly - the identical call `AIOrchestratorEngine` itself makes - whenever a message resolves to a symbol/timeframe. No new evidence-gathering module, no bespoke per-engine calls, no re-derivation of any evidence field.

Reason

`ContextBuilder` already solves "give me everything Technical/SMC/Regime/Confidence/News/Economic/Strategy/Risk currently know about this asset/timeframe" - the exact question Chat needs answered before it can ground a reply. Writing a second context-assembly module would duplicate `ContextBuilder`'s composition logic (which engine to call, in what order, with what lookback windows) for no functional difference, directly contradicting this phase's explicit reuse-first instruction.

Alternatives Considered

Option A: Have `AIChatEngine` call each of the eight engines individually, selecting only what a given question seems to need - rejected, requires inventing a "which engines does this question need" classifier (no such taxonomy exists anywhere in this project, and building one is explicitly deferred per docs/22 §14's "Question Type" logging, ADR-098) and would still duplicate `ContextBuilder`'s existing composition.

Option B (chosen): Always call the same `ContextBuilder.build()` AI Orchestrator already calls, when a symbol/timeframe is resolved.

Trade-offs

Pros

Zero new evidence-gathering code. Grounding data is guaranteed to be exactly as fresh/consistent as what `AIOrchestratorEngine` itself would compute right now, since it's the literal same call.

Cons

Every symbol-scoped chat message pays the same computation cost as a full `AIOrchestratorEngine` context build (Technical/SMC/Regime/Confidence/News/Economic/Strategy, plus Risk if a candidate exists) even for a narrow question - judged acceptable given docs/50 §10's precedent that this cost is already fast enough not to need caching, and consistent scope beats a speculative "only fetch what's needed" optimization with no specified selection rule.

Future Review

Revisit if real usage shows most chat questions only need a small subset of `AnalysisContext` and the full build's cost becomes measurable - at that point, a documented question-classification rule (not an invented one) would be needed first.

---

# ADR-094

Title

AI Chat Explains Persisted `ai_analysis`/`signals` Rows - It Never Computes a New Recommendation

Status

Accepted

Context

"Why is this a BUY?" and "Explain this signal" both require an already-decided recommendation to explain. `AIOrchestratorEngine`/`SignalEngine` already own recommendation computation (ADR-078/085) - `AnalysisConfidenceEngine`'s confidence and `ContextBuilder`'s `AnalysisContext` (reused per ADR-093) do not by themselves include a BUY/SELL/WAIT verdict, since that verdict is `recommendation_decision.py`'s deterministic output, computed only inside `AIOrchestratorEngine.generate()`.

Decision

When a question is about a recommendation or a signal, `AIChatEngine` looks up the most recent persisted `ai_analysis`/`signals` row for the resolved asset/timeframe (via `AIAnalysisRepository`/`SignalRepository`, both read-only lookups) and gives that row's already-decided fields to the model as fixed facts to narrate - it never calls `AIOrchestratorEngine.generate()` or `SignalEngine.generate()` itself, and never re-derives a recommendation from `AnalysisContext`. If no persisted row exists yet, the assistant states that explicitly (docs/22 §13) rather than computing one on the fly.

Reason

Calling `AIOrchestratorEngine.generate()`/`SignalEngine.generate()` from inside a chat turn would mean every "why is this a BUY" question silently spends real LLM budget on a second, redundant reasoning generation (Phase 6A's own narration) just to answer a question about an *existing* decision, and could in principle produce an `ai_analysis` row with different reasoning prose than the one the user is actually asking about (a live market re-evaluation could disagree with the analysis from five minutes ago). Reading the already-persisted row, unmodified, is the only way to guarantee Chat's explanation matches what was actually decided.

Alternatives Considered

Option A: Trigger a fresh `AIOrchestratorEngine.generate()`/`SignalEngine.generate()` call whenever a question needs a recommendation, so the answer is always "current" - rejected, doubles LLM cost per relevant question, and risks the explained recommendation drifting from whatever the user is actually looking at on a dashboard (which would show the most recent persisted row, not a chat-triggered fresh one).

Option B (chosen): Read the most recent persisted row only; explicitly state unavailability if none exists.

Trade-offs

Pros

No duplicate recommendation-computation entry point. Guaranteed consistency between what Chat explains and what `GET /analysis/ai/{id}`/`GET /signals/{id}` would themselves return for the same row.

Cons

If no `ai_analysis`/`signals` row has ever been generated for an asset/timeframe, Chat cannot answer "why is this a BUY" - it can only state that no analysis exists yet and suggest generating one via the existing endpoints. Judged acceptable and honest (docs/22 §13's explicit unavailability-over-guessing rule) rather than silently triggering a hidden generation.

Future Review

Revisit only if a future UX requirement wants Chat to be able to trigger `POST /analysis/ai/{symbol}`/`POST /signals/generate/{symbol}` on the user's behalf mid-conversation - that would be a new, explicit action-taking capability requiring its own design and cost/authorization review, not a quiet default.

---

# ADR-095

Title

Two-Level Symbol/Timeframe Scoping - Conversation-Level "Current" (Mutable) + Message-Level "Referenced" (Immutable); Client-Supplied, Never NLP-Parsed

Status

Accepted

Context

docs/22 §10 expects the assistant to remember a "current asset"/"current timeframe" across a session (multi-turn continuity, e.g. "Compare with GBPUSD" after discussing EURUSD). This phase's brief (§6) separately requires each message to store its own "referenced symbol/timeframe." Neither document specifies how a symbol is identified from a user's free-text question (e.g. resolving "Gold" to `XAUUSD`, or extracting "EURUSD" from a full sentence) - no entity-recognition/symbol-resolution component exists anywhere in this project.

Decision

Two distinct fields, at two levels: `conversations.current_symbol`/`current_timeframe` (mutable - the conversation's current focus, updated whenever a message explicitly supplies a symbol/timeframe) and `messages.symbol`/`timeframe` (immutable once written - an audit-trail record of what actually grounded that specific exchange). The API accepts `symbol`/`timeframe` as **explicit, optional request fields** on `POST /chat/conversations/{id}/messages` - never parsed out of the free-text `content` string. If omitted, a message inherits the conversation's current values; if neither is ever set, the question is treated as general/educational, with no market grounding.

Reason

Building free-text symbol extraction (fuzzy-matching "Gold" to `XAUUSD`, disambiguating a bare "EURUSD" substring from surrounding prose) is a real NLP component this project has no precedent for and no specification of - inventing one now, un-reviewed, would violate "never invent architecture." Requiring the caller (the frontend, which already has a symbol picker for every other analysis endpoint) to supply the symbol explicitly is both simpler and matches every other endpoint in this project, none of which parse a symbol out of natural language.

Alternatives Considered

Option A: NLP-based symbol extraction from message text - rejected, no specification, no precedent, real risk of silent mis-resolution (extracting the wrong asset) feeding into a response the user trusts as grounded fact.

Option B: Single symbol/timeframe field on `conversations` only, no per-message record - rejected, doesn't satisfy this phase's explicit requirement (§6) that each message store its own referenced symbol/timeframe, and would make conversation history ambiguous once `current_symbol` changes mid-conversation (a past message's grounding would become unrecoverable).

Option C (chosen): Two-level fields, client-supplied only.

Trade-offs

Pros

No invented NLP component. Conversation history stays an accurate, non-retroactively-ambiguous record even as the "current" focus changes turn by turn.

Cons

The calling client is responsible for supplying `symbol`/`timeframe` explicitly (e.g. via UI selection) rather than the assistant "figuring it out" from a free-text question the way a more sophisticated system might - a real UX limitation versus docs/22's more conversational examples ("Analyze EURUSD" implicitly extracting "EURUSD").

Multi-asset comparison ("Compare Gold and Silver," docs/22 §5) is out of scope for the same reason - grounding is single-symbol-per-message.

Future Review

Revisit if a real symbol-resolution/entity-recognition component is designed and reviewed for this project (would likely also benefit search/watchlist features, not just Chat) - at that point free-text symbol inference could be layered on top of this same explicit-field mechanism as a convenience, not a replacement for it.

---

# ADR-096

Title

`conversations` and `messages` Are Inferred Tables, Not Specified in docs/03

Status

Accepted

Context

`docs/03_DATABASE_DESIGN.md` has no entry for a chat/conversation table anywhere, unlike `ai_analysis`/`signals`, which docs/03 v1.0 at least stubbed out before their respective phases built them. This phase's brief (§6) specifies what must be stored (conversation, messages, prompts/responses, timestamps, referenced symbol/timeframe, optional linked `ai_analysis`, optional linked `signal`) without a schema.

Decision

Add `conversations` (`UUIDMixin` + `TimestampMixin` - `title`/`current_symbol`/`current_timeframe`/`status` all mutate after creation, unlike every append-only table in this project) and `messages` (`UUIDMixin` + `CreatedAtMixin` - a sent message is never edited). `messages.ai_analysis_id`/`signal_id` are nullable FKs with `ON DELETE SET NULL` (not `CASCADE`) - see docs/52 §6 for the full field list and the reasoning for `SET NULL` specifically.

Reason

Follows this project's established practice (ADR-022/024/032/090/091) of building inferred schema explicitly, documented via ADR, when a phase's brief requires persistence docs/03 never specified - never invented silently.

Alternatives Considered

Option A: Single `messages` table with no separate `conversations` parent (each message a standalone row with a `session_id` string) - rejected, this phase's brief explicitly asks for `create conversation`/`list conversations`/`get conversation`/`delete conversation` API operations (§7), which need a first-class `conversations` entity with its own lifecycle (title, status, current focus), not just a grouping key on `messages`.

Option B (chosen): `conversations` parent + `messages` child, standard one-to-many.

Trade-offs

Pros

Matches every other parent/child persistence shape in this project (`ai_analysis` has no children, but `smc_events`/`price_candles` are asset-scoped the same way `messages` are conversation-scoped). Conversation-level mutable state (`current_symbol`, `title`, `status`) has an obvious home.

Cons

None identified.

Future Review

None expected unless a future requirement needs conversation-level metadata beyond what's listed here (e.g. shared/collaborative conversations) - not currently anticipated.

---

# ADR-097

Title

Conversation Deletion Supports Both Hard Delete and Archive

Status

Accepted

Context

This phase's brief (§7) asks for a "delete/archive conversation" endpoint without specifying which, or both. Every prior soft-deletable entity in this project (`SMCEvent`, `EconomicEvent`) uses status-transition-only, never a real SQL delete, because that data is market evidence this project's own architecture never lets a user destroy. Conversations are different: they are private, per-user data (like a user's own account, docs/23's `DELETE /users/account`, listed in docs/04 though not yet built) - a user has a legitimate interest in genuinely removing their own conversation history, not merely hiding it.

Decision

Both are implemented: `POST /chat/conversations/{id}/archive` (soft - `status=ARCHIVED`, excluded from the default `GET /chat/conversations` listing, still retrievable by id) and `DELETE /chat/conversations/{id}` (hard - a real delete, cascading to every `messages` row via `ON DELETE CASCADE`).

Reason

"Archive" and "delete" answer different real needs (declutter a conversation list vs. genuinely remove private data) and this project already has a clean precedent for each shape (`SMCEvent`'s status lifecycle for archive; standard cascade-delete FKs, e.g. `AIAnalysis`→`Signal`, for hard delete) - implementing only one would leave the other need unmet without a documented reason to exclude it.

Alternatives Considered

Option A: Archive only, no hard delete - rejected, conversations are private user data, not shared market evidence; a user should be able to actually remove their own chat history, consistent with `docs/04`'s already-listed (if not yet built) `DELETE /users/account`.

Option B: Hard delete only, no archive - rejected, doesn't give a lightweight "get this out of my active list without losing it" option, which docs/22 §10's session-continuity framing implies users may want (returning to an old conversation later).

Option C (chosen): Both, as two distinct endpoints.

Trade-offs

Pros

Covers both real use cases without conflating them into one ambiguous "delete" action.

Cons

Two endpoints to build/test instead of one - judged worth it given the two behaviors are genuinely different (reversible vs. not).

Future Review

None expected.

---

# ADR-098

Title

Feedback Rating, Question-Type Classification, and Engines-Used Logging Deferred (docs/22 §14/§15)

Status

Accepted

Context

docs/22 §14 ("Logging") asks for "Question Type," "Engines Used," and "Feedback Score" to be stored alongside every conversation turn; §15 ("User Feedback") asks for a Helpful/Not Helpful/Report Issue rating users can attach to a response, intended to "improve future prompts and explanations." Neither this phase's brief (which lists a concrete, narrower persistence/API scope in §6/§7) nor any other document in this project specifies a question-type taxonomy, a rule for which engines were "used" for a given free-text question, or what mechanism would actually consume feedback scores to improve prompts.

Decision

None of the three are implemented in Phase 6C. `messages` stores `model_name` (satisfying the one concrete, buildable piece of §14 - "Model Version") and relies on this project's existing structured-logging convention (ADR-019) for execution-time observability at the request-handling layer. Question-type classification, engines-used tracking, and feedback rating are explicitly deferred.

Reason

Each of the three would require inventing something this project has no basis for: a question-type taxonomy (what are the categories, and how is a free-text question classified into one - the same "no NLP component exists" gap as ADR-095), an "engines used" rule (§2's `ContextBuilder` reuse means every symbol-scoped question always touches the same eight engines - there's no per-question variation to log meaningfully yet), and a feedback-consumption pipeline (§15 says feedback "may improve future prompts" without saying how - storing a rating with no defined consumer would be dead data). This mirrors this project's consistent practice of deferring components a phase's brief doesn't concretely specify (Strategy Engine's Momentum Trading, ADR-072; Risk Management's position tracking, ADR-067) rather than building a speculative placeholder.

Alternatives Considered

Option A: Add a `feedback_score` column to `messages` now, with no consuming logic, for future use - rejected, dead data with no defined meaning is worse than no column; matches this project's general aversion to speculative schema (BACKLOG.md's repeated "don't add placeholder scoring speculatively" notes, e.g. §15/§16 on Confidence/News Engine).

Option B (chosen): Defer all three, document the gap explicitly.

Trade-offs

Pros

No speculative, unconsumed schema. Every column added in this phase has a concrete, currently-exercised purpose.

Cons

docs/22 §14/§15 remain unimplemented - a real, acknowledged gap versus the original vision document, same category as Signal Engine's TP1/TP2/TP3 deferral (ADR-087).

Future Review

Revisit once a concrete question-type taxonomy and a real feedback-consumption mechanism (e.g. feeding low-rated exchanges into prompt refinement) are specified - this needs its own design pass.

---

# ADR-099

Title

Frontend Auth Token Storage: Client-Side (In-Memory Access Token + localStorage Refresh Token), No Backend Cookie Changes

Status

Accepted

Context

Phase 7A needs session persistence, protected routing, and automatic redirect for the Next.js App Router frontend. The backend (Phase 2C, docs/37 §10) issues tokens only via `Authorization: Bearer` and a JSON response body - no `Set-Cookie` header exists anywhere, "no cookies, per approved Phase 2C scope." Next.js's most robust route-protection mechanism (`middleware.ts`, edge runtime) can only read cookies, not `localStorage` - a genuine mismatch between how the backend issues credentials and how the framework's strongest protection mechanism consumes them.

Decision

Store the access token in memory only (not persisted - lost on full page reload, re-derived via refresh) and the refresh token in `localStorage`. A client-side `AuthProvider`/`useAuth()` hook restores the session on mount (calls `POST /auth/refresh` using the stored refresh token, then `GET /auth/me`), and gates rendering of protected routes behind a resolved-auth-state check, redirecting unauthenticated users via `useRouter`. No changes to the backend's token-issuance mechanism.

Reason

The backend's Bearer-only design was itself an approved, documented decision (docs/37 §10) - changing it (e.g. adding cookie support) is out of scope for a frontend phase and would mean inventing new backend behavior mid-flight, contradicting "do not invent new endpoints." A pure client-side approach requires zero backend changes and ships this phase's actual requirement (session persistence, protected routing, redirect) without a new architectural layer.

Alternatives Considered

Option A: A Next.js Route Handler proxy (BFF) that calls FastAPI's auth endpoints and sets httpOnly cookies, with `middleware.ts` gating routes server-side - rejected for 7A. True SSR-level protection and better XSS resistance (refresh token never touches client JS), but introduces a new proxy layer between browser and backend that every other endpoint would need to either duplicate or bypass, and commits the project to a second auth transport (cookies via Next.js) alongside the backend's existing Bearer design - a bigger architectural change than this foundation phase's brief calls for.

Option B (chosen): Client-side storage, client-guarded routes, unmodified backend.

Trade-offs

Pros

Zero backend changes. Directly reuses the already-approved Bearer-token design. Simple mental model: one token transport, one place tokens live.

Cons

No true SSR-level route protection - a protected page's shell can begin rendering before the client-side auth check resolves, mitigated with an explicit loading gate (render nothing/a skeleton until `AuthProvider` has resolved session state) rather than a flash of real protected content. `localStorage`-held refresh tokens carry standard SPA XSS exposure - accepted as the same trade-off implicit in the backend's own Bearer-only design, not a new risk introduced here.

Consequences

Positive

Ships this phase's full scope (persistence, protected routing, redirect, refresh) without any backend involvement.

Negative

If a future phase decides httpOnly-cookie-based auth is worth the added complexity (e.g. once XSS-hardening becomes a priority), this is a real migration - the storage mechanism is not free to change later without touching every consumer of `useAuth()`.

Future Review

Revisit if a real XSS-hardening requirement emerges, or if server-side rendering of authenticated data (not just gating) becomes a real product need - at that point a BFF/cookie approach should be reconsidered as its own design pass.

---

# ADR-100

Title

Forgot Password Is an Informational Stub; Reset Password Is Entirely Deferred

Status

Accepted

Context

`POST /auth/forgot-password` and `POST /auth/reset-password` do not exist on the backend - deliberately excluded from Phase 2C, blocked on SMTP/Celery email infrastructure that doesn't exist anywhere in this project (docs/04, BACKLOG.md). Phase 7A's brief lists "Forgot Password" and "Reset Password" pages while also instructing "do not invent new endpoints" - a direct conflict, since neither page can have a real, working submission path today.

Decision

Build a `/forgot-password` page reachable from `/login` (matching conventional auth UX - users expect the link to exist) that displays an informational message ("password reset isn't available yet") rather than calling any endpoint - no form submission, no fabricated success/error states. Do not build `/reset-password` at all - it fundamentally requires a working forgot-password email flow to be reachable (a real user cannot land on it without a valid token from an email that will never be sent), so there is nothing meaningful to stub.

Reason

Omitting the "Forgot Password" link entirely would look broken to a user familiar with any conventional login page; showing it and being honest about unavailability (docs/22's project-wide "state what is missing, don't guess" principle, previously applied to the AI Chat Assistant, ADR-094) is more honest than a fake form that silently does nothing or a full page removed from the project's mental map of "this exists, just not usable yet." `/reset-password` has no equivalent reachability problem to solve for - it needs a real, working upstream flow before there is any UX to design.

Alternatives Considered

Option A: Skip both pages entirely - rejected, `/reset-password` genuinely has nothing to show without a token-issuing flow, but `/forgot-password` is reachable today (a user can always click "forgot password" from login) and leaving that link absent is worse UX than a clear "not yet" message.

Option B (chosen): Stub `/forgot-password` only, honestly labeled; omit `/reset-password`.

Trade-offs

Pros

Matches conventional login-page UX without inventing backend behavior. Honest about the current limitation rather than silently broken or fully absent.

Cons

`/forgot-password` ships now but does nothing functional - a real (if small) piece of dead-end UX until the backend adds email infrastructure.

Future Review

Revisit both pages together once `POST /auth/forgot-password`/`POST /auth/reset-password` are actually built (tracked in BACKLOG.md §4/§6) - `/forgot-password` gets a real form, `/reset-password` gets built for the first time.

---

# ADR-101

Title

The Existing Dev Dashboard Shell Evolves Into the Authenticated Product Shell

Status

Accepted

Context

The current `frontend/app/dashboard/*` tree is an unauthenticated developer/API-testing dashboard (commit "add developer dashboard frontend for analysis engines") - its `Sidebar` is labeled "ClaudeTrading Dev" with dev-tool-flavored nav (Technical Analysis, SMC, Market Regime, API Explorer), not the product navigation docs/05 §7 specifies (Dashboard, Markets, Signals, News, Economic Calendar, AI Analysis, Watchlists, Profile, Settings, Admin). Phase 7A needs a real authenticated product shell (Sidebar, Top Navigation, User Menu, per this phase's brief §3).

Decision

Replace the existing dashboard shell's navigation with the real product navigation (docs/05 §7), reusing already-established layout primitives (`PageContainer`, the `Sidebar` component's structure/responsive behavior, `QueryProvider`) rather than building a second, parallel shell. The existing Technical Analysis/SMC/Market Regime pages remain reachable - docs/05 §7 already names "API Explorer"-equivalent tooling as a legitimate nav destination, so these become sub-pages of the real product shell rather than a separate unauthenticated area. The whole shell moves behind the new protected-route gate (ADR-099).

Reason

This project's explicit reuse-first instruction ("reuse existing frontend architecture," "do not duplicate components," "create reusable layouts") applies here exactly as it has to every backend engine so far - a second, parallel shell would duplicate the layout/responsive/navigation logic Phase 7A is meant to establish once, for the whole product, not per-area.

Alternatives Considered

Option A: Build a fully separate authenticated shell under a new route group, leave `/dashboard/*` untouched and still public - rejected, produces two parallel shells (dev and product) with duplicated layout logic, directly contradicting this phase's "do not duplicate components" instruction; the existing dev pages have real, working functionality worth keeping reachable, not worth abandoning behind a second unmaintained shell.

Option B (chosen): Evolve the existing shell in place.

Trade-offs

Pros

One shell, one set of layout/responsive/navigation primitives, matching this project's consistent reuse-first practice. Existing working Technical Analysis/SMC/Market Regime pages aren't orphaned.

Cons

Directly modifies existing, working prototype code rather than leaving it untouched - a real (if low) risk versus building purely additively. Mitigated by the existing dashboard having no users yet (an internal dev tool, not a shipped product surface) and full test/typecheck/lint verification before considering the change complete.

Future Review

None expected - this is the shell every future page (Markets, Signals, News, Watchlists, etc.) will build on, per this phase's stated objective.

---

# ADR-102

Title

Adopt the Full docs/05 §2 Frontend Stack (zustand, next-themes, react-hook-form, zod, framer-motion, sonner) in Phase 7A

Status

Accepted

Context

`docs/05_FRONTEND_GUIDELINES.md` §2 names zustand, next-themes, react-hook-form, zod, and Framer Motion as this project's intended frontend stack, alongside TanStack Query (already installed, Phase 6's dev dashboard). None of the others are installed yet - Phase 7A is the first phase whose scope (auth forms, theme system, protected-route state, layout animation) actually needs them.

Decision

Install zustand (auth/UI state), next-themes (dark/light/system theme, wired to the already-configured `darkMode: ["class"]` Tailwind setting), react-hook-form + zod + @hookform/resolvers (auth forms), framer-motion (layout/dialog/dropdown transitions, per docs/05 §19's stated animation scope), and sonner (toast notifications, this phase's brief §4). Add the shadcn/Radix primitives this phase's scope requires: dialog, dropdown-menu, avatar, label, input, form, separator, sheet (mobile nav drawer).

Reason

These are not new technology decisions - they were already specified in docs/05 §2 before this phase began. Installing them now fulfills an existing, reviewed specification rather than inventing one; deferring them further would mean building auth forms/theming/toasts with ad hoc alternatives (manual validation, custom Context-based theme toggling, a hand-rolled toast system) that would need replacing later anyway once a phase needing the "real" stack arrives - and that phase is this one.

Alternatives Considered

Option A: Minimize new dependencies (native Context instead of zustand, manual form validation instead of react-hook-form/zod, CSS transitions instead of Framer Motion) - rejected, diverges from the already-documented stack for no durability benefit, and this phase's own scope (multiple auth forms, a theme system, protected-route state) is exactly the kind of complexity these libraries exist to manage well.

Option B (chosen): Install the full documented stack now.

Trade-offs

Pros

Matches docs/05 §2 exactly - no new undocumented technology choices. Every future phase building forms/state/theme/motion reuses the same, already-proven libraries rather than rediscovering the question.

Cons

A larger one-time dependency-footprint increase than a minimal approach - judged acceptable since these are one-time, well-established, actively-maintained libraries already anticipated by this project's own guidelines, not speculative additions.

Future Review

None expected - this is the stack every future frontend phase builds on.

---

# ADR-103

Title

Watchlists Ships as a Coming-Soon Placeholder - No Backend Exists

Status

Accepted

Context

Phase 7B's brief lists Watchlists among the ten pages to build. `docs/04_API_SPECIFICATION.md`'s Watchlists section (`GET/POST/PUT/DELETE /watchlists`, `POST/DELETE /watchlists/{id}/assets`) is a bare stub - unlike every implemented section, it has zero request/response shape documented. No model, table, repository, service, or route exists anywhere in the backend (confirmed against `app/api/v1/router.py` and `docs/03_DATABASE_DESIGN.md`) - this was never built in any prior phase, unlike `signals`/`ai_analysis`/`conversations`, which were each built in their own dedicated backend phase before a frontend page consumed them.

Decision

Add a real `/watchlists` nav item and route, but the page renders `EmptyState` ("Watchlists coming soon") with no functional CRUD - no fake data, no calls to a nonexistent endpoint, no client-side-only fake persistence.

Reason

Mirrors this project's `/forgot-password` stub precedent (ADR-100) and its project-wide "state what is missing, don't guess" principle (first established for AI Chat, ADR-094): omitting the nav item entirely would make the product feel incomplete in a way that contradicts "professional, production-quality" framing, but building fake functionality (e.g. persisting a watchlist to `localStorage` as a stand-in) would misrepresent a feature as real when no backend exists to make it durable, shareable across devices, or survive the pattern every other persisted entity in this project follows.

Alternatives Considered

Option A: Omit Watchlists from navigation entirely until a real backend exists - considered and available, but not chosen for 7B (see the architecture doc for the specific scope decision made).

Option B (chosen): Coming-soon placeholder with a real nav item and route.

Option C: Build a minimal `localStorage`-only "watchlist" as a client-side-only feature - rejected, creates a feature that looks identical to every other page but silently doesn't survive a cleared cache, a new device, or a new browser; indistinguishable from a real feature to the user until it unexpectedly fails, which is worse than an honest "coming soon."

Trade-offs

Pros

Honest about the current limitation. Nav/IA stays complete per docs/05 §7 without inventing backend behavior.

Cons

A real page ships with zero functionality this phase - a genuine, acknowledged gap.

Future Review

Revisit once a dedicated Watchlists backend phase (model, table, repository, service, routes) is built - this needs its own documentation-first session, per every prior phase's practice, not a quiet frontend-only addition.

---

# ADR-104

Title

Profile Is Read-Only; Settings Repurposes Only Already-Existing Client-Side Capabilities

Status

Accepted

Context

`docs/04`'s Users section (`GET/PUT /users/profile`, `POST /users/avatar`, `DELETE /users/account`) is the same kind of bare, unimplemented stub as Watchlists (ADR-103) - only `GET /auth/me` (Phase 2C) actually exists and works, returning read-only account data already consumed by `useAuth()`. No user-level "settings" concept (notification preferences, trading preferences, etc.) exists anywhere in the backend - only `system_settings`, which is admin/system-level configuration, not per-user preferences.

Decision

`/profile` shows read-only account information (email, username, full name, role, verification status, member-since date) sourced from `GET /auth/me` - no edit form, no avatar upload. `/settings` contains only what already genuinely exists and works: an Appearance section (the dark/light/system theme picker already built in Phase 7A, relocated into a dedicated page in addition to its `UserMenu` entry), a read-only Account summary (reusing the same data as `/profile`), and a Logout action (reusing `useAuth().logout()`).

Reason

Same reasoning as ADR-103 - building edit forms whose submit button would either do nothing or silently fail against a nonexistent endpoint misrepresents working functionality, violating this project's "never invent, state what's missing" principle. Settings specifically avoids becoming an empty placeholder (unlike Watchlists) because genuine, already-built functionality (theming) has a natural home there that doesn't currently have a dedicated page - `UserMenu`'s theme toggle is a quick-access convenience, not this feature's canonical home.

Alternatives Considered

Option A: Build Profile with an edit form UI, disabled or with a "coming soon" toast on submit - rejected, indistinguishable at a glance from a working form, actively misleading rather than honestly absent (worse than Watchlists' EmptyState, which is unambiguous).

Option B: Skip both pages entirely - considered and available; not chosen because Settings has genuine content to show (Appearance) even without new backend work, and Profile's read-only view is a real, low-cost, honest use of already-existing data (`GET /auth/me`).

Option C (chosen): Profile read-only; Settings repurposes only what's already real.

Trade-offs

Pros

Zero fabricated functionality. Settings gets genuine content (Appearance) without inventing backend work.

Cons

Neither page offers the editing capability a "Profile"/"Settings" page conventionally implies - a real, acknowledged gap versus a full account-management experience.

Future Review

Revisit both together once `PUT /users/profile`/`POST /users/avatar`/`DELETE /users/account` (or a genuine user-preferences backend) are built - that phase would add real edit forms to both pages, not replace them.

---

# ADR-105

Title

Trading Chart Scope: `lightweight-charts` Candlesticks + Support/Resistance + Order Block Overlays; Drawing Tools, Live Updates, and Fullscreen Deferred

Status

Accepted

Context

`docs/05_FRONTEND_GUIDELINES.md` §10 specifies a Trading Chart supporting Multi-Timeframe, Indicators, Drawing Tools, Fullscreen, Theme Sync, Live Updates, Signal Overlay, and SMC Overlay. Phase 7B's brief specifies using TradingView's `lightweight-charts` (the free, open-source library - distinct from `docs/05` §2's separately-listed "TradingView Advanced Charts," a licensed embed product requiring its own approval/hosting agreement, never installed or discussed as approved for use). `lightweight-charts` has no built-in drawing-tools UI. No live-price data source exists anywhere in this project - `docs/04`'s `/ws/prices` WebSocket endpoint is an unimplemented stub (tracked in BACKLOG.md §3 since Phase 3), so "Live Updates" would require inventing new backend streaming infrastructure, out of scope for a frontend phase.

Decision

`components/shared/price-chart.tsx` renders a `lightweight-charts` candlestick series from `GET /market/{symbol}/candles`, with a timeframe switcher and theme-sync (light/dark series colors matching `next-themes`' resolved theme). It additionally draws price-line overlays for Technical Analysis's support/resistance levels (`GET /analysis/technical/{symbol}`) and SMC's order block zones (`GET /analysis/smc/{symbol}`) - both already-available from existing endpoints, requiring no new backend work. Drawing tools, a fullscreen toggle, and live tick updates are not built this phase.

Reason

Support/resistance and order-block overlays are genuinely free - the data is already returned by endpoints this project has had since Phase 4A/4B, and rendering them as horizontal price lines is a `lightweight-charts` primitive with no new dependency or backend work. Drawing tools and live updates are not achievable without either a different (licensed) charting product or new backend streaming infrastructure - neither is something a "Dashboard & Core Pages" frontend phase should silently take on.

Alternatives Considered

Option A: Minimal candlestick chart only, no overlays - considered and available (would have been chosen had overlay data required new backend work); not chosen because the overlay data already exists and adds real value for a small, well-scoped addition.

Option B (chosen): Candlesticks + timeframe switcher + S/R + Order Block overlays, explicitly deferring drawing tools/live updates/fullscreen.

Option C: Attempt full `docs/05` §10 compliance now (drawing tools via a custom canvas layer, live updates via short-interval polling as a live-update substitute) - rejected; a hand-rolled drawing-tools UI is a substantial, undocumented feature investment beyond this phase's "core pages" framing, and polling every few seconds to fake "live" updates would need its own rate-limit/cost analysis against the market-data provider (`docs/40`'s quota-tracking concerns) not undertaken here.

Trade-offs

Pros

Real, functioning chart with genuine SMC/Technical Analysis context, using only already-existing endpoints and one new, well-established open-source dependency.

Cons

`docs/05` §10's Drawing Tools/Fullscreen/Live Updates remain unimplemented - acknowledged gaps, not silently dropped.

Future Review

Revisit Live Updates once a real price-streaming backend exists (would need its own documentation-first session, mirroring every prior new-capability phase). Revisit Drawing Tools/Fullscreen as pure frontend polish once the base chart is proven in real use - no backend dependency blocks either, unlike Live Updates.

---

# ADR-106

Title

Dashboard Is Composed Client-Side from Existing Per-Domain Endpoints - `GET /dashboard` Stub Not Implemented

Status

Accepted

Context

`docs/04`'s Dashboard section (`GET /dashboard` returning Portfolio Summary/Latest Signals/Market Overview/Economic Calendar/Watchlist/News) is, like Watchlists and Users, a bare stub with no backend implementation and no route in `app/api/v1/router.py`. Every one of its constituent pieces, however, already has a real, working endpoint of its own: `GET /signals` (latest signals), `GET /calendar/upcoming` (economic events), `GET /news` (breaking news), `GET /assets` (market overview). Portfolio Summary and Watchlist depend on features that don't exist yet (no portfolio/position tracking anywhere in this project; Watchlists itself is a placeholder per ADR-103).

Decision

The Dashboard page fetches from each already-existing per-domain endpoint in parallel (mirrors the existing Phase 6 dev-dashboard's `Promise`-parallel pattern for Technical/SMC/Regime, and `ContextBuilder`'s "call each dependency once" backend precedent), composing the results into `docs/05` §9's widget layout (Market Overview, Latest Signals, Economic Events, Breaking News; AI Insights shows the most recent `GET /analysis/history` entries). Portfolio Summary and Watchlist widgets are omitted - not stubbed - since the former has no underlying feature anywhere in this project and the latter would just re-embed the Watchlists placeholder redundantly.

Reason

Building a real `POST/GET /dashboard` composite backend endpoint now would mean inventing new backend surface area for a frontend phase explicitly scoped to avoid backend changes - and would just re-fetch/re-combine data every one of its constituent endpoints already serves independently, duplicating logic for no benefit (the same reasoning this project has applied to every prior "should this be one composite call or several already-existing ones" decision, e.g. AI Chat's `ContextBuilder` reuse, ADR-093).

Alternatives Considered

Option A: Build a real backend `GET /dashboard` aggregator - rejected, out of scope for a frontend-only phase, and duplicates logic already exposed by existing endpoints.

Option B (chosen): Client-side composition from existing per-domain endpoints, mirroring the existing dev-dashboard's parallel-fetch pattern.

Trade-offs

Pros

Zero new backend surface area. Each widget's data is exactly as fresh as calling that domain's own page would show - no second, possibly-stale aggregation layer.

Cons

The Dashboard page makes several parallel requests instead of one - acceptable given every one of this project's existing multi-engine consumers (Confidence Engine, AI Orchestrator, AI Chat) already accepts this cost, and no caching precedent exists anywhere in this project to optimize it further speculatively.

Future Review

Revisit if Portfolio/Watchlist tracking is ever built (would need its own phase) - the Dashboard's widget composition pattern established here would extend to include them, not be redesigned.

---

# ADR-107

Title

Extend `PriceChart` Overlay Model With Zones + Time Markers for SMC Concepts

Status

Accepted

Context

Phase 7B's `PriceChart` (docs/54 §4, ADR-105) only supports a single overlay shape - `PriceLineOverlay` (`{price, color, title}`), a horizontal line spanning the full chart width, used for Support/Resistance and the top-3 Order Blocks (as a single line at `zone_high`). Phase 7C needs to draw the rest of the SMC concepts already returned by `GET /analysis/smc/{symbol}` (docs/04 §Smart Money Concepts): Order Blocks and Fair Value Gaps are price *ranges* (`zone_high`/`zone_low`, `gap_high`/`gap_low`), and BOS/CHoCH/Liquidity Sweeps are point-in-time *events* (a specific break/confirmation time, not a price at all in CHoCH's case - it only carries `previous_trend`/`new_trend`/`confidence`/`confirmation_time`). Neither shape fits a chart-wide horizontal line.

Decision

Two new optional `PriceChart` props, both built on `lightweight-charts` features already present in the dependency (no new package):

- `zones?: ZoneOverlay[]` (`{high, low, color, label}`) - rendered as a *paired* top/bottom `series.createPriceLine()` call (the same primitive `PriceLineOverlay` already uses, just two lines sharing a color/label instead of one). Used for Order Blocks and Fair Value Gaps.
- `markers?: ChartMarkerOverlay[]` (`{time, position: "aboveBar" | "belowBar", color, shape, text}`) - rendered via the native `createSeriesMarkers(series, markers)` plugin API (`lightweight-charts` v5). Positioned relative to the bar (`aboveBar`/`belowBar`), not an exact price - CHoCH events have no price field to place an exact marker at, only a confirmation time and trend change, so bar-relative positioning (derived from the event's bullish/bearish direction) is used uniformly for BOS/CHoCH rather than mixing an exact-price marker type for BOS and a bar-relative one for CHoCH.

A shared `lib/smc-overlays.ts` (`buildSmcOverlays(smc, enabledKinds)`) maps a `SMCAnalysisResponse` to `{zones, markers, lines}` once, reused by every page that draws SMC overlays (Markets detail, Signal detail, AI Analysis detail) - each page also gets a `SmcOverlayToggles` checkbox-group component so charts don't dump every overlay at once, capping each kind at the top-3 by strength/freshness/touch-count (same convention Phase 7B's Order Block overlay already established).

Reason

Reusing `createPriceLine` for zones keeps the implementation inside the same mental model and API surface Phase 7B already shipped and battle-tested (including its `ResizeObserver`-race fix), rather than reaching for a custom canvas/primitive plugin to draw actual shaded rectangles - which `lightweight-charts` has no first-party support for. `createSeriesMarkers` is a first-party, built-in API (not a drawing tool a user interacts with), so it doesn't touch ADR-105's "no drawing tools" boundary.

Alternatives Considered

Option A: Custom `ISeriesPrimitive` canvas plugin for true shaded rectangles - rejected, meaningfully more implementation and maintenance surface for a purely cosmetic upgrade over two dashed lines, and no such plugin precedent exists anywhere in this codebase to build on.

Option B (chosen): Paired price lines for zones + native `createSeriesMarkers` for events.

Option C: Exact-price markers (`atPriceTop`/`atPriceMiddle`/`atPriceBottom`) for BOS (which does have a `break_price`) and a fallback for CHoCH - rejected for consistency; mixing marker-positioning strategies within the same overlay kind (events) would complicate `buildSmcOverlays` and the toggle UI for a marginal visual difference bar-relative positioning already conveys (bullish above/below the candle).

Trade-offs

Pros

No new dependency. Reuses the exact primitive and lifecycle-cleanup pattern (`useEffect` return function removing what it added) Phase 7B already proved correct. Toggle UI prevents overlay clutter and keeps chart render cost bounded regardless of how many SMC events a symbol has.

Cons

Zones are visually two dashed lines, not a filled rectangle - a materially different (if directionally similar) rendering than a "real" trading platform's shaded order-block box. Deferred deliberately (see Alternatives, Option A) rather than accepted as a permanent ceiling.

Future Review

Revisit if a custom primitives plugin is ever justified by a broader charting overhaul (e.g. live ticks, drawing tools - both still deferred per ADR-105) - the zone data shape (`ZoneOverlay`) would carry over unchanged, only the rendering call would change from two price lines to a filled rectangle primitive.

---

# ADR-108

Title

Adopt `react-markdown` + `remark-gfm` for AI-Generated Text Rendering

Status

Accepted

Context

AI Analysis reasoning (`AIAnalysisResponse.reasoning.{summary,technical,smc,economic,news,risk,conclusion}`, the one AI-generated field on that response per ADR-079) and AI Chat message content (`MessageResponse.content`) are LLM-generated free text. Through Phase 7B they were rendered as raw strings via `whitespace-pre-wrap`, with any markdown-style formatting the LLM produced (lists, emphasis, headings) showing up as literal asterisks/hashes. Neither `docs/05` nor `package.json` specified a markdown library.

Decision

Add `react-markdown` + `remark-gfm` (GitHub-flavored markdown: tables, strikethrough, task lists). A single shared `components/shared/markdown.tsx` wraps `ReactMarkdown` with manual Tailwind-class `components` overrides (no `@tailwindcss/typography` plugin - not installed, and adding it wasn't necessary for the handful of element types LLM output actually produces: paragraphs, lists, emphasis, headings, inline code, links). Both AI Analysis reasoning (`ReasoningSections`) and AI Chat assistant messages (`MessageThread`) render through this one component rather than duplicating styling. Loaded via `next/dynamic` (`components/shared/markdown-lazy.tsx`) to keep it out of the initial JS bundle, since most pages never render markdown at all.

Deliberately **not** adding `rehype-raw` - no raw HTML rendering. Content originates from an LLM (AI Analysis reasoning) or from either the LLM or the authenticated user themselves (AI Chat), never from an untrusted third party with a different trust boundary, but this still keeps zero HTML-injection surface without needing a sanitizer, since `react-markdown` already refuses to render raw HTML tags as anything but literal text by default.

Reason

The alternative - fixing this by asking the LLM to stop producing markdown syntax - isn't reliably enforceable through prompting alone and would fight the model's natural output style; rendering what it already produces is simpler and more robust than suppressing it.

Alternatives Considered

Option A: Strip markdown syntax server-side or via a prompt-engineering-only fix - rejected, unreliable and out of scope for a frontend-only phase (would require a backend/prompt change).

Option B (chosen): `react-markdown` + `remark-gfm`, no raw HTML.

Trade-offs

Pros

Correctly renders whatever formatting the LLM already produces. Small, well-established, actively maintained library. Zero HTML-injection surface (no `rehype-raw`).

Cons

Two new dependencies. Manual `components` overrides (not a `prose` class) means new markdown element types the LLM starts producing (e.g. blockquotes, tables it doesn't currently emit) render with browser-default styling until explicitly styled.

Future Review

Add `@tailwindcss/typography` and switch to a `prose` class if LLM output style becomes visibly richer (tables, blockquotes) than the current manual overrides cover.

---

# ADR-109

Title

AI Chat "Streaming-Ready" via Optimistic Pending-Message Placeholder, Not Real Token Streaming

Status

Accepted

Context

Phase 6C's AI Chat backend (docs/52, ADR-092 through ADR-098) is request/response only - `POST /chat/conversations/{id}/messages` returns the full `assistant_message` in one response, with no SSE or WebSocket endpoint anywhere in the backend. Phase 7C's requirements ask for a "streaming-ready architecture... without requiring backend streaming yet" - i.e. the frontend should be structured so a future streaming backend could be adopted without a component-contract rewrite, while today's UX shouldn't fake something it can't yet do.

Decision

`MessageThread` accepts two optional trailing-item props: `pendingUserContent` (the just-submitted user message, shown immediately, before the round trip resolves) and `showTypingIndicator` (an animated three-dot indicator standing in for the assistant's still-in-flight reply). The chat thread page sets `pendingUserContent` the instant `handleSend` is called and clears it in the mutation's `finally` block, once the real, persisted `user_message`/`assistant_message` pair has replaced it via the `conversation` query invalidation `useSendMessage` already triggers.

No polling, and no fake token-by-token animation of the final text once it arrives (typing out the already-complete response character-by-character would misrepresent actual latency rather than reflect it).

Reason

A future SSE backend would only need to swap the static typing indicator for progressively-appended text in a `pendingAssistantContent`-shaped prop - `MessageThread`'s contract (a message list plus one optional trailing pending pair) does not need to change, which is what "streaming-ready" means operationally here: the seam is already in the right place, not that streaming is simulated today.

Alternatives Considered

Option A: Client-side polling of the conversation endpoint at a short interval to simulate "live" updates - rejected, adds request volume for no actual new information (the backend has nothing partial to return between the request and its single response).

Option B: Fake token-by-token reveal of the completed response text - rejected, misrepresents latency the user already experienced waiting for the request to resolve, and is a worse UX than an honest "typing" indicator for the actual wait.

Option C (chosen): Optimistic pending-message placeholder (user bubble + typing indicator), real content swapped in via existing query invalidation once the response resolves.

Trade-offs

Pros

Zero backend changes. Matches the actual request/response latency honestly rather than performing a synthetic streaming illusion. The component seam is already where a real streaming implementation would need it.

Cons

Still a single request/response round trip under the hood - a user cannot see partial reasoning as the model produces it, only a generic "typing" signal, until the backend gains real streaming.

Future Review

Revisit when/if the backend adds SSE or WebSocket streaming support to `POST /chat/conversations/{id}/messages` (or a dedicated streaming variant) - `MessageThread`'s pending-item contract is designed to absorb that without a rewrite.

---

# ADR-110

Title

Telegram Automation Scoped to Signal Delivery Only, Not Full docs/19/20

Status

Accepted

Context

`docs/19_TELEGRAM_BOT.md` and `docs/20_NOTIFICATION_SYSTEM.md` are Phase-0 vision documents describing a full multi-channel notification system (email, in-app, Telegram, quiet hours, ten-plus bot commands, dedup/retry queue, admin escalation). Building all of it in one pass is a much larger surface than "connect Signal Generation to Telegram," which is the actual requested pipeline stage.

Decision

Build exactly one slice: account linking + delivering the existing `Signal` model to a linked Telegram chat, using the docs/19 §5 message format. Every other docs/19/20 feature is named explicitly in docs/57 §8 as deferred, not silently dropped.

Reason

Matches this project's established reuse-first, narrow-scope-per-phase precedent (Signal Engine narrowing docs/11's original vision, ADR-085; Risk Management reusing rather than rebuilding, ADR-064). Shipping a smaller, fully-working slice is lower-risk than a partially-working full system.

Alternatives Considered

Option A: Build the full docs/19/20 system now - rejected, multiplies scope (email provider, quiet-hours scheduler, preference UI, ten commands) well beyond what was asked.

Option B (chosen): Signal delivery only, explicit deferral list.

Trade-offs

Pros

Small, reviewable, working end-to-end slice. Every deferred feature has a clear landing spot (docs/57 §8) for a future phase.

Cons

Users cannot yet mute Telegram delivery, control quiet hours, or receive non-signal alerts (news/economic/regime-change) via this channel.

Future Review

Revisit once Signal delivery has been used in production; expand toward docs/20's full preference/channel model incrementally.

---

# ADR-111

Title

Telegram Account Linking via Short-Lived Lookup Code, Not a New Auth Mechanism

Status

Accepted

Context

docs/19 §3 specifies a "Generate Secure Link Code -> Open Telegram Bot -> Verify Account" flow. This project already has two precedents for linking an external identity to a platform account: `oauth_account.py` (OAuth linking) and `user_session.py`'s refresh tokens (opaque, stored, looked-up tokens - not self-verifying JWTs).

Decision

`telegram_accounts.link_code` is a `secrets.token_urlsafe` random string, stored server-side with a 10-minute expiry, looked up (not decoded/verified like a JWT) when `/start <code>` arrives. One row per user, upserted on each `POST /telegram/link` call (issuing a fresh code invalidates any prior unused one).

Reason

Nothing about this flow needs a self-verifying token (no third party needs to validate it independently) - a stored, looked-up code is simpler and matches the existing refresh-token precedent (ADR-022) rather than inventing a JWT-based linking mechanism with no consumer that needs JWT's properties.

Alternatives Considered

Option A: Signed JWT containing user_id, verified on `/start` - rejected, adds complexity (signing, expiry-in-payload, revocation-before-expiry problem) with no benefit over a stored lookup code for a single first-party consumer (this bot).

Option B (chosen): Random opaque code, server-side lookup + expiry check.

Trade-offs

Pros

Simple, revocable (just delete/overwrite the row), consistent with existing session-token precedent.

Cons

Requires a DB round-trip to validate (negligible at this volume - link events are rare, one-time-per-user).

Future Review

None expected - this is a low-stakes, low-volume flow.

---

# ADR-112

Title

Telegram Provider via Long-Polling `getUpdates`, Not a Public Webhook

Status

Accepted

Context

Telegram's Bot API supports either a webhook (Telegram pushes updates to a public HTTPS URL) or `getUpdates` long-polling (the bot pulls updates on an interval). This project's `docker-compose.yml` exposes the backend on `localhost` only in development, with no public HTTPS endpoint configured anywhere.

Decision

`app/services/telegram/providers/bot_api.py` uses `getUpdates` polling via a new Celery Beat task, not a webhook route. Same three-file provider shape (`base.py` Protocol + `mock.py` + `bot_api.py`) as every other integration (market data, news, economic calendar).

Reason

A webhook requires a publicly reachable HTTPS URL with a valid certificate - infrastructure that doesn't exist in this project's current deployment (docs/27) and is out of scope to stand up just for this feature. Polling is simpler to run identically in dev and prod, at the cost of a small latency window (bounded by the poll interval) on `/start` command processing - acceptable since linking is a one-time, non-time-critical action.

Alternatives Considered

Option A: Public webhook - rejected, requires new public-ingress infrastructure not otherwise needed by this project yet.

Option B (chosen): `getUpdates` long-polling via Celery Beat.

Trade-offs

Pros

No new infrastructure, works identically in every environment, matches the existing provider-abstraction shape.

Cons

Small polling latency (not real-time push); a continuously-running poll task consumes a small, constant amount of API quota even when idle.

Future Review

Revisit if this project stands up a public ingress for other reasons (e.g. real payment webhooks, docs/24) - webhook delivery could then be adopted for lower latency.

---

# ADR-113

Title

Telegram Delivery Broadcasts to All Linked Accounts, No Per-User Filtering Yet

Status

Accepted

Context

docs/20 §6 specifies per-user notification preferences (which types, which channels). No preference model exists yet, and none is being built in this phase (ADR-110's scope narrowing).

Decision

`send_signal_telegram_task` sends every generated Signal to every account with `linked_at is not null` - no asset/timeframe/preference filtering.

Reason

Building a preference model is real, separate scope (docs/20 §6) larger than "deliver a Signal to Telegram." Broadcasting to all linked accounts is the simplest behavior that is still honest (a linked user gets every signal, not a silent subset) rather than half-building a filtering system with no UI to configure it.

Alternatives Considered

Option A: Build a minimal preference flag now - rejected, "minimal" preference UI/API is still new surface beyond this phase's scope, and a single boolean would need to be revisited anyway once docs/20's real preference model is built.

Option B (chosen): Broadcast to all linked accounts.

Trade-offs

Pros

Zero new preference infrastructure; every linked user's experience is simple and predictable ("I linked, I get signals").

Cons

No opt-out short of unlinking; not viable once user count grows past a handful without docs/20's real preference system.

Future Review

Required before any production rollout beyond internal testing - revisit alongside docs/20's full notification-preferences phase.

---

# ADR-114

Title

Watchlists Scoped to docs/03's Minimal Schema, docs/21's Richer Features Deferred

Status

Accepted

Context

docs/21_WATCHLIST_SYSTEM.md describes custom alerts, tags, pinning, an AI
watchlist summary, and performance history. `docs/03_DATABASE_DESIGN.md` §12
only ever reserved two minimal tables (`watchlists`: id/user_id/name/created_at;
`watchlist_items`: id/watchlist_id/asset_id/created_at) - none of docs/21's
richer fields were ever specified in the schema.

Decision

Phase 7D-A/7D-B build exactly docs/03 §12's two tables and docs/04's six
literal endpoints - a named list plus asset membership. Nothing else.

Reason

Building alerts/tags/pinning/AI summary now would mean inventing new schema
from a vision document that was never reconciled with docs/03, violating
"never invent architecture." Each of those is a real, separable feature
(alerts need a rule-evaluation + delivery mechanism; AI summary needs its own
LLM-cost decision like ADR-051/ADR-082) deserving its own documentation-first
pass, not a quiet addition to a CRUD phase.

Alternatives Considered

Option A: Build alerts/tags now since they're "just a few columns" - rejected,
alerts specifically require a background evaluation job and a delivery
channel decision (Notifications? Telegram? both?) that doesn't exist yet.

Option B (chosen): Ship the minimal schema; treat richer features as a
future phase requiring their own docs/03 amendment and ADR.

Trade-offs

Pros

Matches documented schema exactly; no architecture invented; fast to ship
and verify.

Cons

The shipped Watchlists feature is noticeably thinner than docs/21's vision -
users get list management only, no alerting/AI insight.

Future Review

Revisit once Notifications (docs/20) exists as a real delivery channel -
alerts need somewhere to deliver to before they're worth building.

---

# ADR-115

Title

Admin RBAC Uses the Existing Simple `UserRole` Enum, Not a Permission-Table Model

Status

Accepted

Context

docs/23_AUTHENTICATION_AND_RBAC.md §12-14 describes a granular permission
model (roles *have* permissions, e.g. `signals.publish`, `admin.dashboard`).
This was explicitly deferred at Phase 2A (BACKLOG.md §2) in favor of a simple
`UserRole` enum column on `users` - no `roles`/`permissions`/
`role_permissions` tables exist anywhere in the schema, unchanged since.

Decision

The first RBAC-enforcement dependency this project ever builds
(`require_role`, `app/dependencies/rbac.py`) checks `current_user.role`
against a fixed set of `UserRole` values per route - no granular permission
strings, no permission table, no permission-checking indirection.

Reason

Phase 2A's deferral was never revisited because nothing needed enforcement
until now. Admin (7D-C) is the first phase that actually needs a
role-checking dependency; building the full permission-table model now,
years of scope after the enum was chosen, would be a bigger architectural
change than this phase's actual need (7 endpoints, 2 required roles) justifies.

Alternatives Considered

Option A: Build the full `roles`/`permissions`/`role_permissions` schema
now, migrate `UserRole` off - rejected, no requirement in this phase needs
per-permission granularity (every one of the 7 admin endpoints is
Admin-or-SuperAdmin-only, not split by finer permission).

Option B (chosen): Simple `require_role(*roles)` dependency over the
existing enum.

Trade-offs

Pros

Minimal new surface area; reuses a column that has existed since Phase 2A
unchanged; matches every admin route's actual (coarse) authorization need.

Cons

Doesn't unblock docs/23 §13's Moderator/Support tiers (their listed
permissions - "Manage Reports," "Assist Users" - have no matching endpoint
in docs/04 yet regardless of enforcement model). A future phase that
genuinely needs per-permission granularity still has to do the full
migration this ADR declined to do now.

Future Review

Revisit if/when a route genuinely needs finer-than-role granularity (e.g. a
Moderator who can view but not suspend users) - that's the trigger for the
full permission-table migration, not this phase.

---

# ADR-116

Title

Admin Backend Limited to docs/04's 7 Documented Endpoints, docs/25's Monitoring/Feature-Flag Vision Deferred

Status

Accepted

Context

docs/25_ADMIN_PANEL.md describes live CPU/memory/disk/Redis/queue metrics,
feature flags, maintenance actions ("restart workers," "clear cache,"
"rebuild indicators"), and A/B prompt testing. `docs/04_API_SPECIFICATION.md`
§Admin only ever committed to 7 endpoints: `GET /admin/{users,signals,
system,logs,analytics}`, `POST /admin/{news,maintenance}`. No metrics
collection, feature-flag table, or worker-management infrastructure exists
anywhere in this codebase.

Decision

Phase 7D-C builds only the 7 documented endpoints. `GET /admin/system`
reuses the existing `/health`/`/health/ready` liveness checks (Phase 1) plus
simple `COUNT` queries for "today's" figures - it does not report live
CPU/memory/disk/Redis-memory/queue-depth telemetry.

Reason

docs/25 is a Phase-0 vision document never reconciled against docs/04, the
same category of gap already resolved for News/Economic/Signal/Chat in
earlier phases (BACKLOG.md §1, §7) - docs/04 is the concrete contract,
docs/25 is aspirational. Building real system telemetry requires new
infrastructure (a metrics library, Celery `inspect()` wiring, Redis `INFO`
parsing) that is real, separate scope - tracked already as the `GET /metrics`
gap in BACKLOG.md §3.

Alternatives Considered

Option A: Build basic `psutil`-based CPU/memory reporting now since it's
"just a library call" - rejected, still new infrastructure with its own
deployment/permission implications (reading host-level system stats from
inside a container), out of proportion to this phase's actual scope.

Option B (chosen): Ship the 7 documented endpoints only; `/admin/system`
reports liveness + counts, not telemetry.

Trade-offs

Pros

Matches the concrete API contract exactly; zero new infrastructure
dependencies; ships fast.

Cons

`GET /admin/system` is noticeably thinner than docs/25 §3/§12's vision - an
operator still can't see real CPU/queue-depth from this UI, only up/down +
today's counts.

Future Review

Revisit once BACKLOG.md §3's `GET /metrics` (Prometheus) work is picked
up - real system telemetry should be built once, then surfaced here, not
built twice (once ad hoc for Admin, once properly for Prometheus).

---

# ADR-117

Title

`POST /admin/maintenance` Limited to Actions With an Existing Concrete Implementation

Status

Accepted

Context

docs/25 §17 lists seven maintenance actions: Clear Cache, Restart Workers,
Rebuild Indicators, Recalculate Confidence, Refresh News, Refresh Calendar,
Health Check. Only two have any existing code to call - `NewsIngestionPipeline`
(Phase 5A) and the Economic Calendar ingestion pipeline (Phase 5B) already
exist and are already triggered on a Celery Beat schedule; "refresh" here
just means admin-invoked instead of schedule-invoked.

Decision

`POST /admin/maintenance` accepts `{"action": "refresh_news" |
"refresh_calendar"}` only, each calling the existing ingestion pipeline
directly. Every other docs/25 §17 action is rejected (`400`, not silently
ignored) until it has a real implementation to call.

Reason

"Restart Workers" has no process-management access from inside a FastAPI
request handler in this deployment. "Clear Cache" has nothing to clear - no
Redis-backed response caching exists anywhere (BACKLOG.md §11's explicit
prior decision). "Rebuild Indicators"/"Recalculate Confidence" are
meaningless for this project's stateless engines (ADR-027, ADR-046) - there
is nothing persisted to "rebuild," every request already recomputes fresh.
"Health Check" already exists as `GET /health/ready`, not a `POST` action.

Alternatives Considered

Option A: Accept all seven actions and return "not implemented" for five of
them - rejected, `POST /admin/maintenance` would present a control that does
nothing, worse than not offering it.

Option B (chosen): Only accept actions with a real, callable implementation.

Trade-offs

Pros

No fake/no-op admin controls; every accepted action does exactly what it
says.

Cons

The Admin UI's maintenance panel is far narrower than docs/25 §17's vision.

Future Review

Revisit each rejected action individually as its underlying capability gets
built (e.g. once response caching exists, "Clear Cache" becomes buildable).

---

# ADR-118

Title

Admin Nav Item Is Role-Gated Client-Side Only, No Server-Rendered Gating

Status

Accepted

Context

Phase 7A (ADR-101) considered and dropped a role-gated Admin nav item since
no `/admin` destination existed yet. This project's auth model is entirely
client-side (ADR-099, no BFF/httpOnly cookies) - every route-protection
decision so far (`AuthGuard`/`GuestGuard`) has been a client-side check
against the in-memory/localStorage session, not server-rendered.

Decision

`Sidebar`'s Admin nav item is rendered conditionally on
`useAuth().user.role` being `admin`/`super_admin`, the same pattern as every
other conditional UI element in this project. The `/admin/*` routes
themselves are additionally protected by the real `require_role` backend
dependency (ADR-115) - the nav item's visibility is a UX convenience, not
the security boundary.

Reason

Consistent with ADR-099's already-accepted trade-off: this project has never
had server-rendered route gating, and introducing one just for Admin would
be a bigger architectural change (a real BFF or edge middleware layer) than
this phase's scope justifies. The actual security boundary is, as with every
other protected route, the backend's authorization check - a non-admin user
manually navigating to `/admin/users` gets a real `403` from the API, not
just a hidden nav link.

Alternatives Considered

Option A: Add `middleware.ts`-based edge gating for `/admin/*` specifically -
rejected, introduces a second, inconsistent gating mechanism alongside every
other route's client-side `AuthGuard`, for a marginal benefit (hiding a URL
that still 403s on request).

Option B (chosen): Client-side conditional nav rendering + real backend
enforcement, same layering as every other protected feature.

Trade-offs

Pros

Consistent with every existing route-protection pattern; zero new
infrastructure.

Cons

A non-admin user who knows/guesses the `/admin` URL sees the page shell
before its data fetches 403 (a brief flash), rather than never reaching it -
same class of trade-off already accepted project-wide since ADR-099.

Future Review

Revisit alongside ADR-099 itself if a real XSS-hardening or SSR-gating
requirement ever emerges - this is not an Admin-specific decision, it
inherits the whole project's existing auth-architecture trade-off.

---

# ADR-119

Title

Admin-Only Account Provisioning Supersedes Public Self-Registration

Status

Accepted

Context

Every prior auth phase (2A/2B/2C/7A) was built assuming public
self-registration (`POST /auth/register`, docs/23 §3). Phase 8 changes the
product requirement: only administrators may create accounts.

Decision

`POST /auth/register` is gated behind `settings.allow_public_registration`
(default `False`). When disabled it raises a new `RegistrationDisabledException`
(`403`, explicit message). `UserService.register_user` is not deleted or
duplicated - `AdminUserService.create_user` calls the same underlying
method, so validation never drifts between the two entry points. `/register`
becomes an informational stub (same precedent as `/forgot-password`,
ADR-100) rather than a removed route.

Reason

A config flag (not a route deletion) keeps the change reversible and keeps
exactly one implementation of registration validation. A `403` with an
explicit message is consistent with this project's typed-exception
convention - every other boundary in this app fails with a clear typed
error, never silent `404`.

Alternatives Considered

Option A: Delete the register route/page entirely - rejected, an
unexpectedly-vanished route is a worse failure mode than an explicit,
informative error, and forecloses reversibility without a code change.

Option B (chosen): Config-gated `403` + informational frontend stub.

Trade-offs

Pros

Reversible via config; single source of registration-validation logic;
consistent, honest error behavior.

Cons

The `POST /auth/register` endpoint remains reachable (returning `403`)
rather than genuinely absent - a deliberate, documented trade-off, not an
oversight.

Future Review

Revisit if a genuine "invite a new tenant with self-service registration
re-enabled" requirement ever emerges (e.g. multi-tenant SaaS pivot).

---

# ADR-120

Title

`User` Gains `deleted_at`/`must_change_password`/`created_by_admin_id`; Soft Delete Only

Status

Accepted

Context

Admin user management needs to delete accounts, track who created them, and
force a password change after an admin sets one on a user's behalf. `User`
is a `CASCADE` FK target for `watchlists`, `telegram_accounts`,
`conversations`, and `ai_analysis`.

Decision

Three new nullable `User` columns (`deleted_at`, `must_change_password`,
`created_by_admin_id`). Deletion is soft (`deleted_at` set, no cascade)
only - hard delete is not offered.

Reason

A hard delete would silently destroy a user's entire history (chat
conversations, linked Telegram account, watchlists) via cascade, with no
undo - unacceptable for an admin-panel action a single click away. Soft
delete preserves everything for audit/compliance while still excluding the
account from listings and blocking login.

Alternatives Considered

Option A: Hard delete with an "are you sure" confirmation only - rejected,
a confirmation dialog doesn't mitigate the actual risk (accidental clicks,
or a genuinely-intended delete that didn't anticipate the cascade).

Option B (chosen): Soft delete via `deleted_at`, no hard-delete option in
this phase.

Trade-offs

Pros

No accidental, irreversible data loss; deleted users remain available for
audit/dispute resolution.

Cons

No true "erase my data" capability yet - deferred as its own future design
pass (needs a real decision on what must be erased vs. anonymized vs.
retained for legal reasons, e.g. GDPR).

Future Review

Revisit if a genuine data-erasure (not just account-deactivation)
requirement emerges.

---

# ADR-121

Title

RBAC Enforcement Extended with a Vertical-Access Check: Target Role, Not Just Actor Role

Status

Accepted

Context

`require_admin`/`require_super_admin` (ADR-115's extension) check the
*actor's* role. Without an additional check, any `admin` could edit,
disable, or delete any other `admin` or `super_admin` account - a
privilege/peer-tampering gap route-level role checks alone don't close.

Decision

`AdminUserService` checks the *target* user's role on every mutation, not
just the actor's. An `admin` actor may only act on `guest`/`registered`/
`premium`/`moderator`/`support` targets. Only a `super_admin` may act on
`admin`/`super_admin` targets. Role-grant/role-change is further isolated
to its own `require_super_admin`-only endpoint (`PATCH /admin/users/{id}/role`).

Reason

Route-level `require_admin` alone answers "can this caller reach any
`/admin/users` endpoint," not "can this caller act on *this specific*
target" - the two are different questions, and only the service layer has
the target loaded to answer the second one.

Alternatives Considered

Option A: Rely on route-level role checks only - rejected, leaves the
admin-tampering-admin gap open entirely.

Option B (chosen): Service-layer target-role check on every mutating method.

Trade-offs

Pros

Closes a real vertical-access gap; single, auditable enforcement point per
mutation type.

Cons

One more check every mutating method must remember to include - mitigated
by putting it in `AdminUserService`'s shared base logic rather than
duplicating it per method.

Future Review

None anticipated - this is a permanent, not provisional, control.

---

# ADR-122

Title

`Permission`/`ROLE_PERMISSIONS` In-Code Seam Added Alongside `require_role`

Status

Accepted

Context

Phase 8's authorization requirement explicitly asked for "future
extensibility" beyond simple role checks (e.g. a Moderator who can view but
not suspend users, docs/23 §13, still with no matching endpoint). ADR-115
already deferred the full `roles`/`permissions`/`role_permissions` DB schema.

Decision

A `Permission` `StrEnum` + `ROLE_PERMISSIONS: dict[UserRole, frozenset[Permission]]`
in-code mapping ships in Phase 8B alongside `require_role`. `require_permission(...)`
reads from this dict. No new database table.

Reason

The extensibility ask is real, but Phase 8's actual routes only need
role-level granularity - a ~15-line in-code dict satisfies "extensible
later" without the larger migration ADR-115 already declined to do
prematurely. If real permission-table requirements appear later,
`ROLE_PERMISSIONS` is the one place that changes from a hardcoded dict to a
DB-backed lookup; every `Depends(require_permission(...))` call site is
unaffected.

Alternatives Considered

Option A: Build the full permission-table schema now since "future
extensibility" was requested - rejected, no route in this phase needs
finer-than-role granularity; this would be building ahead of demonstrated
need, reversing ADR-115's already-accepted reasoning without new
justification.

Option B (chosen): In-code `Permission` enum/dict seam, no schema change.

Trade-offs

Pros

Cheap, real extensibility seam; zero new infrastructure; doesn't reverse
ADR-115.

Cons

Not dynamically configurable (a `ROLE_PERMISSIONS` change requires a code
deploy, not an admin-panel edit) - acceptable since no requirement asks for
runtime-configurable permissions.

Future Review

Revisit if/when a route genuinely needs a permission not cleanly aligned to
the existing role tiers - same trigger condition ADR-115 already named.

---

# ADR-123

Title

First Super-Admin Bootstrapped via Operator-Run CLI Script, Not Auto-Bootstrap

Status

Accepted

Context

Phase 8 removes public registration, but this project has zero admin
accounts. Something must create the first `super_admin` before the
registration gate closes, or login becomes permanently unreachable without
direct database access.

Decision

`backend/scripts/create_admin.py`, a one-off, operator-run CLI script
(mirrors the existing `backend/scripts/seed_dev_data.py` precedent) - not
automatic startup-time bootstrap from environment variables.

Reason

Auto-bootstrap (`BOOTSTRAP_ADMIN_EMAIL`/`PASSWORD` env vars, checked on
every app start) is standing logic with a permanent (if narrow) attack
surface for what is fundamentally a one-time operational need. An
operator-run script is explicit and auditable - someone had to deliberately
run it - and adds zero always-on code paths.

Alternatives Considered

Option A: Env-var auto-bootstrap on startup - rejected per the reasoning
above.

Option B (chosen): Operator-run CLI script.

Trade-offs

Pros

No standing bootstrap code path; explicit, auditable, one-time action.

Cons

Requires direct server/container access to run once per environment
(acceptable - deployment automation can still invoke the script as part of
a provisioning step, it just isn't baked into the app's own startup).

Future Review

None anticipated.

---

# ADR-124

Title

Admin "API Usage" Page Ships as a Labeled AI-Analysis/Signal-Count Proxy, Not Deferred

Status

Accepted

Context

docs/25's Admin vision includes an API Usage view, but no request-metrics
collection infrastructure exists anywhere in this project (`GET /metrics`
remains an open BACKLOG.md §3 item, same gap already noted for `/admin/system`
in ADR-116).

Decision

The page ships in Phase 8D showing real per-day `ai_analysis`/`signals` row
counts, explicitly labeled as a usage proxy, not true per-endpoint API
request metrics.

Reason

Real, already-persisted data (`ai_analysis`/`signals` creation timestamps)
gives a genuinely useful signal (how much AI-orchestrator/signal-generation
activity is happening) without fabricating numbers or requiring new
metrics infrastructure - closer to the spirit of the request than an empty
placeholder, as long as the label is honest about what it is and isn't.

Alternatives Considered

Option A: Defer the page entirely with an empty state - considered
reasonable, but rejected since real (if narrower) data already exists and
costs nothing new to surface.

Option B (chosen): Labeled proxy view.

Trade-offs

Pros

Ships something real and useful now; zero new infrastructure.

Cons

Not true API-request-level metrics (rate, latency, per-endpoint
breakdowns) - still gated on the pre-existing `GET /metrics` gap.

Future Review

Revisit once BACKLOG.md §3's Prometheus `/metrics` work is picked up - real
telemetry should replace this proxy, not sit alongside it indefinitely.

---

# ADR-125

Title

Hourly Watchlist Signal Generation Skips Assets With an Open Call

Status

Accepted - partly superseded by ADR-168 (an unfilled ACTIVE signal no longer
blocks while M15 confirmation is on)

Context

`signals.generate_for_watchlist` (`app/workers/signal_tasks.py`, ADR-089/
docs/51 §6, docs/57 §1) re-runs the full AI orchestration for every
active/seeded asset every hour regardless of whether that asset already
has an unresolved BUY/SELL call outstanding. Because H1 candles rarely
move enough between runs to flip the AI's recommendation, this produced
the same asset+direction signal being generated and broadcast to Telegram
again on the very next run, often several times before the original call
ever resolved (docs/57 §8 already flagged "deduplication" as a deferred
gap).

Decision

Before calling `SignalEngine.generate()` for an asset, the task checks
`_has_open_signal()`: does that asset already have a `Signal` on
`Timeframe.H1` whose `effective_status` (`status_resolver.py`, ADR-088) is
still `ACTIVE` right now? If so, skip the asset for this run entirely -
no AI call, no new `Signal` row, no Telegram send. Generation resumes for
that asset once the open call closes (TP/SL hit, via
`signal_monitoring_tasks.py`) or expires (`signal_ttl_hours` TTL).

Reason

The confirmation gate is scoped to asset+timeframe, not asset+direction:
an asset with an open BUY call shouldn't also get a contradicting SELL
call broadcast an hour later either. Reusing `effective_status` (rather
than trusting the stored `status` column) means a stored-ACTIVE-but-
TTL-expired row can't wedge an asset out of generation forever - it's the
exact same read-time check `signal_monitoring_tasks.py` already applies.
This is a generation-time gate, not a new per-user notification
preference, so the broadcast-to-all-linked-accounts delivery model (docs/57
§5) is unchanged.

Alternatives Considered

Option A: Confidence threshold (only send if `confidence_score` above some
cutoff) - rejected for this pass; doesn't address the core issue (an
unchanged setup re-alerting every hour) and requires picking an arbitrary
number with no product input.

Option B: Require N consecutive hourly runs to agree before sending -
rejected for this pass; adds cross-run state tracking for a benefit
(filtering one-off noise) distinct from the reported problem (repeat
alerts for the same already-open call).

Option C (chosen): Skip generation entirely while an open call exists for
that asset/timeframe.

Trade-offs

Pros

Directly fixes the reported spam; saves AI-orchestration/API cost on
assets that would just re-confirm the same call; minimal, localized
change (`app/workers/signal_tasks.py` only).

Cons

An asset can still only ever have one open call at a time on H1 - by
design, but means a genuinely new, stronger setup on the same asset won't
generate a second signal until the first resolves or expires.

Future Review

If users want faster reaction to a strengthening/reversing setup while a
call is still open, revisit with either Option A or B above as an
addition, not a replacement.

---

# ADR-126

Title

Chart Data Uses Interval Polling, Narrowing ADR-105's Live-Update
Deferral

Status

Accepted

Context

ADR-105 (Phase 7B, docs/54) deferred "live/streaming updates" alongside
drawing tools and fullscreen, on the grounds that no live-price WebSocket
backend exists - `docs/04`'s `/ws/prices` endpoint is still an
unimplemented stub, tracked in BACKLOG.md §3 since Phase 3. That
deferral remains true: this project still has no streaming price
infrastructure.

Decision

`use-candles.ts` and `use-latest-candle.ts` poll `GET
/market/{symbol}/candles` and `GET /market/{symbol}/latest` on a 15s
`refetchInterval`, restricted to the M1 and M5 timeframes only, with
`refetchIntervalInBackground: false`. The two hooks' shared
`LIVE_TIMEFRAMES`/`LIVE_POLL_INTERVAL_MS` constants live in one module,
`frontend/hooks/live-polling.ts`.

Reason

This is polling, not streaming - it does not implement or presuppose
`/ws/prices`, so ADR-105's WebSocket deferral stands unchanged. M1/M5
are the only timeframes Celery Beat's `collect_market_data_task`
refreshes often enough (every 60s/300s respectively, see
`app/workers/market_data_tasks.py`) for polling to surface genuinely new
rows - anything H1 and above would just re-fetch identical data, so
polling is scoped out for those timeframes. This is also a plain DB read
against our own API, not an external provider call, so it costs nothing
against the Twelve Data daily/per-minute quota (docs/40, ADR-025).
Drawing tools and fullscreen from ADR-105 remain deferred and untouched
by this change.

Alternatives Considered

Option A: Leave chart data static until the user manually refreshes -
rejected; M1/M5 candles go stale within a minute, and the underlying
data already refreshes on that cadence server-side, so not surfacing it
client-side is needless staleness for free.

Option B: Poll all timeframes uniformly - rejected; H1 and above only
get new rows on a much longer cadence, so polling them every 15s would
just re-fetch identical data for no benefit.

Option C (chosen): Poll M1/M5 only, at 15s, via a shared
`live-polling.ts` constants module used by both chart hooks.

Trade-offs

Pros

Chart data on the two shortest timeframes stays close to current without
any new backend work, streaming infrastructure, or provider cost; the
polling constants live in one place instead of being duplicated across
hooks.

Cons

Still not true live/streaming updates - a genuinely live tick feed still
requires the deferred `/ws/prices` work from ADR-105. M15 and above see
no improvement.

Future Review

The 15s interval is a starting point, not empirically calibrated - same
caveat as every prior scoring/threshold ADR in this project. Revisit
ADR-105's Live Updates deferral itself (true streaming) once a
`/ws/prices` backend exists.

---

# ADR-127

Title

Per-User Fixed-Window Quota on the Two LLM-Token-Spending Endpoints

Status

Accepted

Context

`POST /analysis/ai/{symbol}` and `POST /chat/conversations/{id}/messages`
are the only two routes in this project that spend real OpenAI tokens per
call, and until now both were gated by authentication only - `get_current_
user` (Phase 2C) has only ever authenticated, never throttled. With
production about to run with a live OpenAI API key, an authenticated user
could call either endpoint an unbounded number of times and run up
unbounded spend. This is the first *inbound* throttle this project has
ever built. All prior "rate limit" code (`RateLimitedProvider`, ADR-025)
governs *outbound* calls to market-data/news providers to stay under
their quota - a completely different concern from protecting our own
spend against our own users. BACKLOG.md §20 and §22 flagged this exact
gap for the AI Signal Engine and AI Chat Assistant respectively; §3
separately tracks general-purpose API rate limiting (e.g. for the public,
unauthenticated market-data routes) as still deferred - that is a much
larger design question this change does not attempt to answer.

Decision

`app/dependencies/quota.py` adds `require_quota(bucket, limit,
window_seconds)`, a dependency factory mirroring `app/dependencies/
rbac.py`'s shape: it composes `get_current_user` via `Depends()` and does
not modify it. It maintains a per-user fixed-window counter in Redis
keyed on `quota:{bucket}:{user_id}`, using the module-level Redis client
already established by `app/api/v1/routes/health.py` (but created once,
not per-request, since this sits on a hot path rather than a healthcheck).
The counter's TTL is set to the window length so keys expire on their own.
Two independent buckets are wired up via `app/config/settings.py`:
`ai_analysis_quota_limit`/`ai_analysis_quota_window_seconds` on `POST
/analysis/ai/{symbol}`, and `ai_chat_quota_limit`/`ai_chat_quota_window_
seconds` on `POST /chat/conversations/{id}/messages`. Exceeding the limit
raises the new `QuotaExceededException` (`app/exceptions/quota.py`),
mapped to HTTP 429 through the project's standard `{"error", "message"}`
envelope the same way `InsufficientRoleException` already is. If Redis is
unreachable or raises any exception, the dependency logs a warning and
allows the request through (fail open). No role, including Super Admin,
is exempt.

Reason

Fail-open beats fail-closed here because this is a soft cost guard on a
core product feature, not a security control - a Redis outage taking down
AI analysis or chat for every user would be a strictly worse outcome than
occasionally letting a burst of requests through uncounted. This mirrors
the degrade-rather-than-block precedent already set by `app/services/
news_sentiment/ai_summary_generator.py` (ADR-051), which returns `None`
on any OpenAI failure rather than blocking news ingestion. No admin
exemption was a deliberate choice: an Admin or Super Admin account is not
inherently less likely to be compromised or scripted against, and the
quota is protecting the project's OpenAI bill, not gating a privileged
capability, so role has no bearing on it. This is intentionally not a
general rate limiter - it does not touch the public, unauthenticated
market-data routes (still tracked in BACKLOG.md §3), does not use a
sliding window or token-bucket algorithm, and exposes no reusable
middleware; it is two narrowly-scoped `Depends()` calls on the two routes
that actually cost money per call. Separately, the hourly Celery task
`signals.generate_for_watchlist` (ADR-125) calls `SignalEngine.generate()`
in-process, not over HTTP, so it never passes through `get_current_user`
or this dependency at all - ADR-125's `_has_open_signal()` gate remains
its only cost control. The two are complementary, not redundant: ADR-125
bounds AI-orchestration spend from scheduled, system-initiated generation,
while this ADR bounds it from user-initiated, per-call requests.

Alternatives Considered

Option A: Sliding-window or token-bucket rate limiting - rejected for
this pass; a fixed window is simpler to reason about and implement
correctly with two Redis calls, and the goal here is a hard per-window
cost ceiling, not smoothing burst traffic.

Option B: A general-purpose rate-limiting middleware applied project-wide
- rejected; the two AI endpoints are the only ones with a real per-call
cost, and applying throttling to routes that don't need it (including the
public market-data routes) is a separate, larger design question
(BACKLOG.md §3) that shouldn't be bundled into a narrow production-safety
fix.

Option C: Exempt Admin/Super Admin from the quota - rejected; an explicit
user decision that the quota is a cost guard, not a privilege gate, so it
applies uniformly.

Option D (chosen): Per-user fixed-window Redis counters, fail-open, no
role exemption, applied to exactly the two per-call-costed routes.

Trade-offs

Pros

Directly bounds unbounded per-user spend on the only two token-costed
endpoints before live OpenAI keys go into production; minimal, localized
change (`app/dependencies/quota.py`, `app/exceptions/quota.py`, two route
files, settings); reuses the existing Redis connection and exception-
envelope patterns rather than inventing new ones.

Cons

Fixed windows allow a burst at the window boundary (e.g. a user could
send `limit` requests at the end of one window and another `limit` just
after it rolls over). Fail-open means a sustained Redis outage
temporarily removes the cost guard entirely, trading spend protection for
availability. The chosen limits are not derived from any observed usage
data.

Future Review

The default limits (`ai_analysis_quota_limit`, `ai_chat_quota_limit`, and
their window lengths) are hand-picked starting points, not empirically
calibrated - the same caveat as every prior threshold ADR in this
project. Revisit once real production usage data exists. If burst-at-
boundary behavior proves to be a real problem, revisit with a sliding-
window or token-bucket algorithm (Option A) as a replacement. If the
public market-data routes ever need protection, that is BACKLOG.md §3's
separate, larger scope - not an extension of this dependency.

---

# ADR-128

Title

Watchlists Backend (7D-A): `GET /watchlists/{id}`, Item Uniqueness, and
`CreatedAtMixin` Choice

Status

Accepted

Context

Phase 7D-A builds exactly `docs/03` §12's two tables
(`watchlists`/`watchlist_items`) and `docs/58` §2's contract, per ADR-114's
scope decision. Three schema/API details in this build are inferred
beyond the literal text of `docs/03`/`docs/04` and need recording here per
CLAUDE.md's "never invent architecture" rule, the same practice already
applied to `signals.created_at` (ADR-091) and `signal_bookmarks`'
uniqueness (ADR-090).

Decision

1. `GET /watchlists/{id}` is added as a new endpoint returning a single
   watchlist with its member assets resolved to full `AssetResponse` rows
   - `docs/04`'s literal Watchlists section only lists `GET /watchlists`,
   `POST /watchlists`, `PUT /watchlists/{id}`, `DELETE /watchlists/{id}`,
   and the two `.../assets` routes. `docs/58` §2.3 already anticipated
   this addition for the 7D-B detail view; this ADR is what makes it
   official per the "inferred addition" pattern ADR-091 established.
2. `watchlist_items` gets a unique constraint on `(watchlist_id,
   asset_id)` (`uq_watchlist_items_watchlist_asset`) - an asset cannot be
   added to the same watchlist twice. Follows `OAuthAccount`'s
   `(provider, provider_user_id)` precedent (ADR-022) and
   `signal_bookmarks`' `(user_id, signal_id)` precedent (ADR-090)
   directly; `docs/03` §12 lists the columns but never states a
   uniqueness rule.
3. Both `watchlists` and `watchlist_items` use `CreatedAtMixin`, not
   `TimestampMixin` - `watchlists.name` is the only column either table
   ever mutates after creation (renaming), and `watchlist_items` rows are
   never updated in place at all (an item is either present or absent,
   the same append-only reasoning as `signal_bookmarks`, ADR-090). Neither
   table needs `updated_at`.

Reason

All three are the same class of decision this project has made
repeatedly: `docs/03`/`docs/04` specify the columns/routes a table or
endpoint set needs at the level of "what data, what shape," not every
uniqueness constraint or supporting read endpoint a working
implementation requires. Rather than silently adding these or, worse,
leaving `GET /watchlists/{id}` unbuilt and blocking 7D-B's detail view,
each is recorded here so the schema/API stays traceable back to an
explicit decision instead of an implementation detail no one chose on
purpose.

Alternatives Considered

Option A (`GET /watchlists/{id}`): Have the frontend compose a detail
view purely from `GET /watchlists` (list, already has item counts) plus
per-asset `GET /assets/{symbol}` calls - rejected; this means N+1 calls
for every watchlist detail view for no benefit over one endpoint that
already has the watchlist and its items in hand.

Option B (item uniqueness): Allow duplicate `(watchlist_id, asset_id)`
rows and de-duplicate for display - rejected; a duplicate row has no
legitimate meaning (the asset either is or isn't on the list), same
reasoning ADR-090 already gave for `signal_bookmarks`.

Option C (mixin choice): Use `TimestampMixin` on both tables for
consistency with `docs/03` §1's stated default - rejected; §1's default
is already overridden case-by-case throughout this project
(`ai_analysis`, `signals`, `signal_bookmarks`, `news_articles`) wherever a
table is genuinely append-only or has no second mutable column, and
`BACKLOG.md` §1 already flags §1's blanket rule as unreconciled with
per-table reality.

Trade-offs

Pros

Keeps the schema/API exactly as narrow as ADR-114 intends while still
supporting the one read shape 7D-B genuinely needs; the uniqueness
constraint prevents a meaningless duplicate state from ever existing;
consistent with every prior inferred-schema ADR in this project.

Cons

`GET /watchlists/{id}` is one more endpoint than `docs/04`'s literal text
lists, so a reader relying on `docs/04` alone without also checking this
ADR could be surprised by it - mitigated by updating `docs/04` §Watchlists
in the same phase (§2.7 of the build spec).

Future Review

None of ADR-114's excluded features (alerts, tags, pinning, AI summary,
performance history) are touched or made easier/harder to build later by
this ADR - they remain deferred exactly as ADR-114 left them, pending
their own documentation-first pass.

---

# ADR-129

Title

Audit Logs (8F) Is a Read-Only API Over an Already-Written Table, With an
Inferred `GET /admin/logs` Contract

Status

Accepted

Context

`BACKLOG.md`'s 8F entry describes "reuses the existing `AuditLog` table
for every admin mutation," which reads like a wiring task. It is not:
`AuthenticationService` (Phase 2B - `login_success`, `login_failed`,
`logout`, `session_revoked`) and `AdminUserService` (Phase 8C -
`admin_user_created`, `admin_user_updated`, `admin_user_disabled`,
`admin_user_activated`, `admin_role_changed`, `admin_password_reset`,
`admin_user_deleted`) already write every audit row this project
produces today. What was actually missing was the read side:
`AuditLogRepository` had only `list_for_user` (no admin-wide listing,
filtering, or count), no `GET /admin/logs` route existed, and
`docs/04` lists the bare path with no query params or response shape -
the contract is therefore inferred, the same category of gap ADR-091
(`signals.created_at`) and ADR-128 (`GET /watchlists/{id}`) already
covered for other phases.

Decision

1. `AuditLogRepository` gains `list_admin`/`count_admin`, filterable by
   `user_id`, `action`, `resource`, and a `created_at` `from`/`to` range,
   always ordered newest-first. `UserRepository` gains `list_by_ids` (a
   batch lookup) so `AdminAuditLogService.list_logs` can resolve every
   distinct actor on a page in one query instead of one per row.
2. `GET /admin/logs` (`app/api/v1/routes/admin_logs.py`) is the endpoint
   `docs/04` names but never specified - `user_id`/`action`/`resource`/
   `from`/`to`/`page`/`limit` query params, the same
   `{"items", "page", "limit", "total"}` envelope `GET /admin/users`
   already uses, gated by the existing `require_admin` (ADR-115/ADR-122,
   Phase 8B) with no new role-check logic.
3. The API is read-only by construction, not just by convention:
   `AdminAuditLogService` has no create/update/delete method, and no
   route exists that could mutate or remove a row. An audit trail that
   its own viewing API could tamper with would defeat the reason it
   exists.
4. This phase adds zero new audit-write call sites. `docs/25` §14 names
   seven record types - User Action, Admin Action, AI Decision,
   Configuration Change, Login, Logout, Security Events - and only
   Admin Action, Login, and Logout are actually written anywhere in this
   codebase today. "AI Decision" and "Configuration Change" have no
   write call site at all. That gap is recorded here as explicitly
   deferred, not built speculatively now, per "never invent
   architecture" - a real AI Decision/Configuration Change audit trail
   needs its own scoping pass (which mutations count, what the context
   shape is) rather than a guess bundled into a read-side phase.

Reason

Every part of this decision follows an existing precedent rather than
inventing a new one: the inferred-endpoint-needs-an-ADR pattern
(ADR-091/ADR-128), the list/count/pagination shape `AdminUserService`/
`GET /admin/users` already established, and the batch-lookup-over-N+1
reasoning any admin list view with a foreign-key-to-display problem
would need. The read-only constraint is the one genuinely load-bearing
choice: `AuditLog` rows are the evidence trail for every other admin
decision in this system, so the read API is deliberately incapable of
being the thing that erases or edits that evidence.

Alternatives Considered

Option A: Add a `DELETE /admin/logs/{id}` for retention/cleanup purposes
- rejected; no retention policy has been specified anywhere (`docs/03`
§18's general data-retention gap, `BACKLOG.md` §5), and building
deletion before a retention decision exists risks becoming the
mechanism an admin uses to cover their own tracks, which is the exact
failure mode an audit log exists to prevent.

Option B: Build write call sites for "AI Decision"/"Configuration
Change" now, since the table already supports it - rejected; docs/25
§14 names the categories but specifies neither which mutations qualify
nor what `context` shape they'd carry. Guessing both violates "never
invent architecture" for a table that already has real, correctly-
scoped writers; this is real follow-up work needing its own pass, not a
free addition to a read-side phase.

Option C (chosen): Read-only `GET /admin/logs`, filtered/paginated/
newest-first, zero new write call sites, the docs/25 §14 gap recorded
as deferred rather than filled.

Trade-offs

Pros

Closes the actual gap (nobody could browse audit history through the
API before this) without touching the parts of the system that were
already correct; batch actor-resolution keeps the list view from
becoming an N+1 liability; the read-only constraint needs no new
authorization nuance - `require_admin` is sufficient since there is
nothing more dangerous than reading available to gate.

Cons

Four of docs/25 §14's seven record types remain unwritten
(`Configuration Change`, `AI Decision` - two are simply *categories*
`Admin Action` already covers under different phrasing, e.g. `User
Action` overlaps `Admin Action`'s existing rows). An admin cannot yet
see AI recommendation history or configuration changes in this view,
because nothing generates those rows yet.

Future Review

Revisit `Configuration Change`/`AI Decision` write coverage as its own
scoped phase once a concrete need names which mutations qualify and what
`context` they should carry - not by guessing here. Revisit deletion/
retention only alongside a real `docs/03` §18 data-retention policy
decision, never as a bare admin-triggered delete.

---

# ADR-130

Title

Admin Backend (7D-C, Rescoped): Five Inferred Contracts, One Shared
Ingestion Implementation, and a Signal Scoping Correction

Status

Accepted

Context

`docs/58` §3.2 lists seven `/admin/*` endpoints; `GET /admin/users`
(Phase 8C) and `GET /admin/logs` (Phase 8F, ADR-129) already exist. This
phase builds the remaining five - `GET /admin/{signals,system,analytics}`,
`POST /admin/{news,maintenance}` - and resolves three things found while
scoping it that this ADR records rather than re-litigates later:

1. `docs/04` lists all five paths with no query params or response
   shape - the same inferred-contract category ADR-091/ADR-128/ADR-129
   already established.
2. `BACKLOG.md` §16 stated `POST /admin/news` was "explicitly decided
   against," citing `docs/04:567`. That citation actually reads
   "deferred - not built," and `docs/58` §3.2 (later, approved,
   ADR-backed) puts it back in scope. The Phase 5A reasoning BACKLOG
   recorded - "would be the first auth-gated route in an otherwise
   fully-public analysis surface" - is moot now that every `/admin/*`
   route and the quota'd AI endpoints are already auth-gated.
   `BACKLOG.md` §16 is corrected to say "deferred, then brought into
   scope by docs/58," not "decided against."
3. `docs/58` independently specifies both `POST /admin/news` and
   `POST /admin/maintenance {"action": "refresh_news"}`, which do the
   same thing. Docs are the source of truth, so both are built - but
   backed by one shared implementation, not two copies of the ingestion
   trigger.

Decision

1. New `app/api/v1/routes/admin_system.py` and `AdminSystemService`
   (mirrors `AdminUserService`/`AdminAuditLogService`'s shape) cover all
   five endpoints, every route gated by the existing `require_admin`
   (Phase 8B) with no new role-check logic.
2. `GET /admin/signals` reuses `SignalRepository.find_paginated`/
   `count_filtered` verbatim, same `{"items","page","limit","total"}`
   envelope and `symbol`/`status`/`page`/`limit` params `GET /signals`
   already uses. **Signal scoping finding:** `docs/58`'s "admin view (all
   users, not just caller's)" phrasing implies `GET /signals` is
   per-user today. It is not - `app/models/signal.py` has no `user_id`
   column at all (only `signal_bookmarks` is per-user, ADR-090), and the
   existing `GET /signals` route never filters by `current_user`. This
   admin endpoint is therefore scope-identical to the public one; it
   exists to give `/admin/*` a consistent dashboard entry point, not to
   unlock previously-hidden rows. Recorded as a misframing in docs/58,
   not a requirement this phase needs to build against.
3. `GET /admin/system` reuses `/health/ready`'s exact checks (`SELECT 1`,
   Redis `ping()`) plus `SignalRepository.count_since`/`AIAnalysisRepository.
   count_since` for today's activity (ADR-116 reaffirmed: liveness +
   counts, not telemetry). Unlike `/health/ready`, each check is caught
   independently - a dependency failure renders `"down"` in a 200
   response; this endpoint must never 500 the way a bare liveness probe
   is allowed to.
4. `GET /admin/analytics` implements exactly `docs/58`'s two named
   figures: daily active users (`UserSessionRepository.
   count_distinct_users_since`, today's distinct `user_id`) and a
   distribution grouped on `signals`. **Second docs/58 imprecision
   found:** it says "GROUP BY on `signals.recommendation`," but `signals`
   has no `recommendation` column - that field lives on `ai_analysis`.
   `Signal.signal_type` (BUY/SELL) is the only field on `signals` a
   distribution "on signals" can mean, and every `Signal` row is already
   BUY-or-SELL-only by construction (ADR-086 - WAIT produces no row), so
   this reading loses no information the literal wording would have
   captured. `docs/25` §15's longer wishlist (most-viewed assets,
   confidence distribution, average AI response time) is explicitly
   deferred - no view-tracking or latency-recording infrastructure
   exists to source those from.
5. `POST /admin/news` and `POST /admin/maintenance {"action":
   "refresh_news"}` both call `AdminSystemService.refresh_news`; `POST
   /admin/maintenance {"action": "refresh_calendar"}` calls `.
   refresh_calendar`. Each method builds the identical pipeline
   (`NewsIngestionPipeline`/`EconomicCalendarIngestionPipeline`) the
   `news_sentiment.ingest`/`economic_calendar.ingest` Celery tasks
   already use, runs it inline, and writes exactly one `AuditLog` row
   (`admin_news_refreshed`/`admin_calendar_refreshed`) recording the
   acting admin and the outcome counts - following `AdminUserService.
   _audit`'s established pattern, not new architecture.
   `MaintenanceActionRequest.action` is a `Literal["refresh_news",
   "refresh_calendar"]`, so an unknown action is rejected by schema
   validation (422) before the handler runs - no "restart workers"/
   "clear cache"/"rebuild indicators" (ADR-117 reaffirmed: none has a
   concrete implementation to call, and this project's engines are
   stateless).
6. **Known, accepted tradeoff:** `docs/58` specifies calling the
   pipeline directly, which makes both ingestion routes blocking HTTP
   requests running a full ingestion inline - potentially several
   seconds, a candidate for a gateway timeout under load. Dispatching
   the existing Celery task instead (`.delay()`, returning `202`) would
   avoid this, but deviates from the approved spec. This phase follows
   docs/58 and calls directly; if inline latency becomes a real problem,
   the fix is switching to Celery dispatch, not reworking the pipelines
   themselves.

Reason

Every piece follows a precedent already established in this project
rather than inventing one: the inferred-contract-needs-an-ADR pattern,
`AdminUserService`'s constructor-injected/one-method-per-use-case shape,
and `_audit`'s established mutation-logging pattern. The two docs/58
imprecisions (signal scoping, `signals.recommendation`) are resolved by
reading what actually exists in the schema rather than inventing a
`user_id` column or a `recommendation` field neither `docs/03` nor any
migration ever specified - consistent with "never invent architecture."
Building both `POST /admin/news` and `/admin/maintenance` (rather than
dropping the "redundant" one) respects "documentation is the source of
truth" over an engineering judgment that one of them is unnecessary.

Alternatives Considered

Option A (signal scoping): Add a `user_id` column to `signals` to make
docs/58's "all users" phrasing literally true - rejected; no such column
exists in `docs/03`, no phase has ever proposed one, and inventing it
here to match a two-word doc phrase is exactly the "invent architecture"
failure mode this project avoids.

Option B (`signals.recommendation`): Query `ai_analysis.recommendation`
instead, since that field actually has that name - rejected; docs/58
explicitly says "GROUP BY on signals.recommendation" (the table, not
`ai_analysis`), and `ai_analysis` includes WAIT rows that never became a
`Signal`, which would silently change what "signal distribution" means
beyond what a `signals`-scoped query implies.

Option C (ingestion latency): Dispatch via Celery (`.delay()`, `202
Accepted`) instead of calling the pipeline inline - rejected for this
pass; deviates from docs/58's literal spec without a demonstrated need,
and an admin-invoked manual refresh is inherently low-frequency, unlike
the scheduled Beat job this would otherwise resemble.

Option D (chosen): Build all five endpoints exactly as docs/58
specifies, correct the two documentation imprecisions found by reading
the actual schema rather than working around them silently, and record
the synchronous-ingestion tradeoff for future reconsideration rather
than fixing it now.

Trade-offs

Pros

Closes docs/58's remaining scope with zero new schema and zero
duplicated ingestion logic; both documentation inaccuracies (BACKLOG §16,
the `signals.recommendation` field name) are corrected in place rather
than silently worked around, so a future reader doesn't rediscover
either; `GET /admin/system` degrading instead of erroring makes it
usable as an actual liveness dashboard.

Cons

`POST /admin/news`/`/admin/maintenance` remain blocking, multi-second
requests under real provider load (Option C's deferred tradeoff);
`GET /admin/analytics` covers only 2 of docs/25 §15's much longer
wishlist, same gap ADR-129 already recorded for audit-log coverage.

Future Review

Revisit synchronous ingestion (Option C) if a real gateway-timeout
incident occurs. Revisit `docs/25` §15's remaining analytics figures once
view-tracking/latency-recording infrastructure exists to source them
from - not by approximating with data that doesn't measure the same
thing. If a future phase ever needs true per-user signal filtering
(e.g. "signals for assets in my watchlist"), that is a new join against
`watchlist_items` (Phase 7D-A), not a `user_id` column on `signals`.

---

# ADR-131

Title

Admin Frontend (7D-D): No Chart Library, Confirmation-Gated Maintenance
Actions

Status

Accepted

Context

`docs/58` §3.3 describes the Admin frontend as introducing "the first
chart dependency" for Signal Statistics, assuming `docs/25` §15's richer
analytics set (most-viewed assets, confidence distribution, average AI
response time). ADR-130 already deferred all of that for lack of
view-tracking/latency infrastructure - what `GET /admin/analytics`
actually returns is two figures (`daily_active_users: int`,
`signal_type_distribution: dict[str, int]`, roughly two keys), and
`GET /admin/system` returns four scalars. `docs/58` §3.3's chart-library
premise was written against data that was never built and, per ADR-130,
isn't being built now either.

Separately, `POST /admin/news`/`POST /admin/maintenance` (ADR-130) are
real, consequence-bearing actions from this phase's frontend for the
first time: they call a live vendor synchronously and can consume real
production API quota. This project has already had two real-vendor-call
incidents from insufficiently-isolated tooling (Twelve Data quota
exhaustion, a live NewsAPI call during 7D-C manual verification - both
recorded in `BACKLOG.md` §11/§16, mitigated for local dev by commit
`9ccd471`). A frontend button is a third, user-facing way to trigger the
same class of consequence, in production, deliberately - it needs its
own explicit safeguard, not just a "hope the operator reads the docs"
assumption.

Decision

1. **No charting library is added.** `admin/system-health` and
   `admin/signal-statistics` (docs/58 §3.3) render their data as stat
   tiles (`StatCard`, extracted from the existing `admin/page.tsx` for
   reuse rather than duplicated) and a plain CSS proportion bar
   (`SignalTypeDistributionBar`) built from `components/shared/premium`'s
   `Panel`/`PanelHeader` and existing `Badge`/`lib/badge-variants`
   mappings (a new `systemStatusVariant` added there for `"ok"`/`"down"`).
   `lightweight-charts` (already a dependency, Phase 7B) is a financial
   candlestick charting library and is not pressed into service for a
   two-segment bar.
2. `admin/signals`'s stale docstring claim - "the existing `GET /signals`
   is scoped to the caller's own signals" - is corrected. ADR-130 already
   established `Signal` has no `user_id` column at all; `GET /admin/signals`
   is scope-identical to the public `GET /signals`, not a newly-unlocked
   admin-only view.
3. Exactly two maintenance-action buttons exist - Refresh News, Refresh
   Calendar - placed on System Health (the operational liveness page,
   which already shows today's activity counts these actions affect), not
   Settings. Both are gated by the existing `ConfirmActionDialog` (no new
   confirmation component), with copy that states the real consequence
   ("calls the configured \[news/economic calendar\] provider... may
   consume real vendor API quota... runs synchronously and can take
   several seconds") rather than a generic "Are you sure?". Each
   triggering button is disabled for the full in-flight duration (`useMutation`'s
   `isPending`, not just while the dialog is open), and each mutation
   (`use-admin-maintenance-actions.ts`) wraps its `apiPost` call in a
   60-second client-side `AbortController` timeout, so a hung request
   (dropped connection, an unresponsive vendor) surfaces as a toast error
   and re-enables the button instead of leaving it disabled forever. On
   success, the returned counts (`articles_ingested`, or
   `events_created`/`events_updated`) are shown via the existing toast
   pattern and the system-status query is invalidated so
   `signals_today`/`ai_analyses_today` reflect the run without a manual
   reload.
4. `admin/api-usage` remains the Phase 8D placeholder - no request-metrics
   infrastructure exists (`GET /metrics`, `BACKLOG.md` §3), and this phase
   does not fabricate numbers to fill the gap.

Reason

Adding a chart dependency for four scalars and a two-key dictionary would
be exactly the kind of premature-abstraction-for-hypothetical-future-data
this project's own working style avoids - `docs/58` §3.3 scoped the chart
for analytics that were deliberately deferred, not analytics that exist.
Removing a chart dependency once added is real work (component rewrites,
bundle-size regression, a second design pass); not adding one until the
data justifies it costs nothing now. The maintenance-action safeguards
are load-bearing, not decorative, precisely because this codebase has
already demonstrated (twice) that "remember to be careful" is not a
sufficient control for a real-vendor-call trigger - confirmation copy
that states the actual consequence, an enforced disabled-while-in-flight
state, and a bounded timeout are the three concrete failure modes (fired
by accident, fired twice, stuck forever) a button like this can produce.

Alternatives Considered

Option A: Add `recharts` (or equivalent) anyway, per `docs/58` §3.3's
literal text, and render simple bar/line components against the current
two-figure payload - rejected; a chart library for two data points
provides no more information than the tiles/bar it would replace, at the
cost of a new dependency, bundle size, and a second design pass for
almost no analytics currently in scope to chart against.

Option B: Put the maintenance-action buttons on Admin Settings instead of
System Health - considered; System Health was chosen because it already
displays the exact counts (`signals_today`/`ai_analyses_today`... not
directly the ingestion counts, but the operationally-adjacent liveness
view) these actions affect, and is the more natural "trigger an
operational action" destination than a general settings page. Settings
remains untouched and out of scope for this phase either way.

Option C: Skip the client-side timeout, relying on the backend's own
(currently unbounded) synchronous request duration - rejected; ADR-130
already accepted synchronous ingestion as a known tradeoff server-side,
but the frontend has no visibility into whether a hung connection will
ever resolve, and "the button stays disabled forever" is a worse failure
mode than a timeout that might fire slightly early on a genuinely slow
but still-succeeding request.

Option D (chosen): No chart library; confirmation-gated, timeout-bounded,
in-flight-disabled maintenance buttons on System Health.

Trade-offs

Pros

Zero new frontend dependencies or bundle-size cost; the proportion bar
and stat tiles are exactly as informative as the current payload
supports; the maintenance-action safeguards directly address this
project's own documented incident history rather than a hypothetical one.

Cons

If richer analytics ever ship (per `docs/25` §15, still deferred), the
proportion-bar/stat-tile approach will need to be revisited - this is an
explicitly deferred cost, not an oversight. The 60-second timeout is a
hand-picked starting point, not empirically calibrated against real
vendor latency.

Future Review

Revisit the no-chart-library decision the moment `docs/25` §15's richer
analytics figures are actually built (real view-tracking, real latency
recording) - that is the point ADR-130's Future Review already names as
when a charting choice would be justified by real data. Revisit the
60-second maintenance-action timeout if real vendor calls are observed
routinely taking longer (or timing out spuriously sooner) once a real
`TELEGRAM_BOT_TOKEN`/`NEWS_API_KEY`/`ECONOMIC_API_KEY` is in production use.

---

# ADR-132

Title

Phase 9A: Trusted-Proxy Client-IP Resolution, Per-IP Rate Limiting, CORS
Scoping, and Baseline Security Headers

Status

Accepted

Context

Ten route modules (`technical_analysis`, `smc`, `market_regime`,
`analysis_confidence`, `strategy`, `risk_management`, `market_data`,
`news`, `economic_calendar`, `health`) are unauthenticated by design
(docs/60 §2, preserving the Phase 3C "public read-only API" decision),
and six of them run a full engine pass over ~500 candles per request.
None had any rate limit - ADR-127's quota only ever covered the two
LLM-token-spending endpoints. Production runs on a 911MB RAM / 2 vCPU box
already ~330MB into swap (BACKLOG.md §10); an unthrottled loop against
any one of the six engine routes can exhaust it.

Building a per-IP limit exposed a pre-existing bug first: `request.
client.host`, read directly by `admin_system.py`'s and `admin_users.py`'s
identically-named `_client_ip` helpers and an inline expression in
`auth.py`'s login route, resolves to Nginx's own loopback address in
production (docs/27 puts Nginx in front of the app), not the real
client. This meant every audit-trail `ip_address` was almost certainly
wrong in production (BACKLOG.md §4), and - more urgently for this phase -
a per-IP rate limit built directly on top of it would have keyed every
request to the same "client," either tripping instantly for the whole
site or requiring a limit so high it would protect nothing.

Separately, `app/main.py`'s CORS configuration
(`allow_methods=["*"]`, `allow_headers=["*"]`, `allow_credentials=True`)
had been flagged as broader than necessary since before Phase 1.1
(BACKLOG.md §4), and the app set no baseline security response headers
at all.

Decision

1. **Client IP resolution goes through uvicorn's own
   `ProxyHeadersMiddleware`**, enabled explicitly via `--proxy-headers
   --forwarded-allow-ips <Settings.trusted_proxy_ips>` (default
   `"127.0.0.1"`) rather than relied on as uvicorn's own default (which
   already happens to match, but depending on an upstream default that
   could change, or that a different ASGI runner might not share, was
   judged not worth the risk). This rewrites `request.client` from
   `X-Forwarded-For` only when the immediate TCP peer matches the
   configured trusted address - an untrusted peer's forged header is
   never applied, so application code never parses that header itself.
   `backend/scripts/run_dev.py` passes both flags for local `api` mode;
   production must add them to the uvicorn `ExecStart` line (operator
   action, not deployed by this change - see the build report).
2. **One shared helper, `app/core/client_ip.py::get_client_ip`**,
   replaces the two duplicate `_client_ip` functions and the inline
   expression in `auth.py`. It is intentionally as simple as the code it
   replaced (`request.client.host if request.client else None`) - all of
   the actual security property comes from (1), not from any logic in
   this function.
3. **Per-IP rate limiting extends `app/dependencies/quota.py`'s existing
   Redis fixed-window pattern** (`app/dependencies/rate_limit.py`) rather
   than adding a library (`slowapi` or otherwise). Keyed by client IP
   instead of user id; applied at router-include time
   (`app/api/v1/router.py`'s `include_router(..., dependencies=[...])`)
   rather than per-handler, since the nine affected modules have roughly
   30 handlers between them; fails open on any Redis exception, same
   rationale as ADR-127. `/health*` is excluded outright. Two tiers -
   `public_engine` (limit 20/60s) for the six expensive modules,
   `public_data` (limit 100/60s) for the three cheap-read modules - sized
   against measured real frontend traffic (docs/60 §4.2), not guessed.
4. **CORS scoped to actual usage**: `allow_methods=["GET", "POST", "PUT",
   "PATCH", "DELETE"]`, `allow_headers=["Content-Type", "Authorization"]`,
   matching `frontend/services/api-client.ts`'s only caller.
   `allow_credentials` changed to `False` - nothing ever set `credentials:
   "include"` on a `fetch()` call, so it was dead configuration, not a
   real requirement.
5. **A new `SecurityHeadersMiddleware`** sets `X-Content-Type-Options:
   nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy:
   strict-origin-when-cross-origin` on every response. A full
   `Content-Security-Policy` is explicitly out of scope for this decision
   - see Trade-offs.

Reason

The client-IP fix has to come before the rate limiter, not alongside it,
because a rate limiter built on the old helper would have been actively
dangerous in production (see Context) rather than merely ineffective.
Reusing `quota.py`'s Redis pattern instead of adding a rate-limiting
library keeps the dependency surface unchanged and reuses an
already-tested fail-open code path; the only genuinely new idea is
keying by IP and attaching at the router level instead of the handler
level, both small, targeted deltas. Two rate-limit tiers (not one) were
chosen because the engine and data route groups have measurably
different real costs and call volumes (docs/60 §4.2) - one shared budget
would have meant either starving legitimate engine-route usage to
protect against abuse of cheap reads, or setting the limit so high on the
expensive routes that it stopped protecting the box at all. CORS and the
security headers were both small, low-risk, already-flagged gaps that
naturally belonged in the same "harden the public-facing surface" pass
as the rate limiter, rather than opening three separate phases for
closely related fixes.

Alternatives Considered

Option A: Trust `X-Forwarded-For` directly in application code (e.g. in
`get_client_ip` itself), with an allowlist check against the immediate
peer implemented by hand - rejected; this duplicates exactly what
uvicorn's `ProxyHeadersMiddleware` already does, correctly, as a
maintained library feature, for no benefit. Reimplementing trusted-proxy
header parsing in application code is the kind of thing that's easy to
get subtly wrong (e.g. trusting the wrong header on a comma-separated
chain, or checking the wrong request attribute after a header is
present) in a way that wouldn't be caught until an actual spoofing
attempt.

Option B: Add a dedicated rate-limiting library (`slowapi`, `fastapi-
limiter`) - rejected per the build spec's explicit instruction and this
project's own precedent: Redis and a working fixed-window implementation
already exist (`quota.py`), and a second, different rate-limiting
mechanism living alongside the first would be two things to reason about
where one already sufficed.

Option C: One rate-limit tier for all public routes instead of two -
considered, and would have been simpler; rejected because the "engine"
and "data" route groups' real costs and call volumes differ enough
(docs/60 §4.2 table) that a single limit would have been wrong for one
group or the other, not a compromise that worked for both.

Option D: Silently ignore `--port`-style irrelevant flags rather than
document CORS/headers as part of this same ADR, splitting them into
their own decision records - rejected; both are small enough, and
directly enough related to "harden the previously-open public surface,"
that a separate ADR each would have fragmented one coherent decision
into three for no reader benefit.

Option E (chosen): Trusted-proxy resolution via uvicorn's built-in
middleware; per-IP rate limiting via `quota.py`'s existing pattern, two
tiers; CORS scoped to real usage; baseline security headers; full CSP
explicitly deferred.

Trade-offs

Pros

Closes a real, demonstrable production vulnerability (unlimited public
engine-route requests against a resource-constrained box) and a real,
demonstrable production bug (wrong audit-trail IPs) with no new runtime
dependency. CORS and header changes are strictly more restrictive than
before with no observed frontend regression (see the build report's
manual verification).

Cons

The rate limits (20/60s engine, 100/60s data) are hand-picked starting
points sized against measured traffic, not calibrated against real
production abuse patterns - the same caveat every prior threshold
decision in this project carries (ADR-127, ADR-130's timeout). A shared
public IP (NAT, a corporate proxy, a future CDN) will share one budget
across all of its real users; this is an inherent limitation of any
per-IP scheme, not specific to this implementation, and is not addressed
here. No `Content-Security-Policy` is added - the app remains vulnerable
to whatever a CSP would have mitigated (e.g. certain injected-script
scenarios) until that dedicated work happens. Production is not actually
protected until the operator applies the two uvicorn flags this ADR
depends on (docs/60 §4.1) - the code change alone is not sufficient.

Future Review

Revisit the two rate-limit tiers' exact numbers once real production
traffic (or a real abuse attempt) provides actual data instead of the
measured-but-synthetic frontend page-load counts this decision was sized
against. Revisit trusting only `127.0.0.1` as the proxy if the Nginx/app
topology ever moves off a single host. Build the deferred
`Content-Security-Policy` as its own dedicated piece of work, not folded
into a future unrelated phase. Revisit per-IP keying generally if a CDN
or corporate-NAT false-positive rate becomes a real, observed problem.

---

# ADR-133

Title

Phase 9B: Disabled/Deleted-User Cutoff at Request Time, Failed-Login
Lockout, and the `jti` Denylist Deferral

Status

Accepted

Context

Phase 8C gave admins the ability to disable (`is_active=False`) or
soft-delete (`deleted_at` set) a `User`, and `AuthenticationService.login`
already rejected both at login. But `get_current_user`
(`app/dependencies/auth.py`) - deliberately minimal since Phase 2C,
per its own docstring and docs/37 §10 - decoded the bearer token, verified
its type, and loaded the `User` without checking either flag. An
already-issued access token kept working for its full remaining lifetime
(up to `jwt_access_expire_minutes`, 15 minutes) regardless of what an
admin did to the account afterward, leaving an admin responding to a
compromised or malicious account with no way to actually cut it off
before natural token expiry.

Separately, docs/23 §17 ("Failed Login Protection") has specified a
failed-login lockout requirement since early in the project, but only as
four bare bullet points - Temporary Lock, CAPTCHA (Future), Notify User,
Log Event - with no threshold, duration, or reset rule, and BACKLOG.md §4
had tracked it as blocked on "Redis-backed attempt tracking/backoff
logic" that this phase's build spec did not end up requiring. Meanwhile
`AuthenticationService.login`'s credential check
(`user is None or not verify_password(password, user.password_hash)`)
never calls `verify_password` when the email doesn't match any user -
since Argon2id verification is deliberately slow, this made a nonexistent
address respond measurably faster than a real one, a timing oracle for
user enumeration that matters more now that registration is closed
(ADR-119) and every account is admin-provisioned.

Decision

1. **`get_current_user` now rejects a user whose `is_active` is `False`
   or whose `deleted_at` is set**, raising the same
   `InactiveAccountException` `AuthenticationService.login` already
   raises for the identical condition. This costs nothing beyond a field
   check - the `User` row is already loaded on every authenticated
   request regardless. This is a deliberate narrowing of
   `get_current_user`'s prior "authenticate only, never authorize"
   contract; both its docstring and docs/37 §10 are corrected to say so.
2. **Failed-login lockout is schema-only, no Redis.** Two new columns on
   `users` - `failed_login_attempts` (int, default 0) and `locked_until`
   (nullable, timezone-aware) - added via `op.batch_alter_table` (the
   established pattern for altering an existing table in this project,
   BACKLOG.md §26, `f3a9c1d2e5b7`). `AuthenticationService.login` rejects
   with the lock in place (without verifying the password), increments
   the counter on each wrong-password attempt, sets `locked_until` on
   crossing the threshold, and resets both on a successful login. This
   supersedes BACKLOG.md §4's older framing of the feature as needing
   Redis-backed tracking - a DB column pair was sufficient once actually
   scoped.
3. **Threshold (`login_lockout_threshold` = 5) and duration
   (`login_lockout_duration_minutes` = 15) are new settings**, hand-picked
   starting points, not calibrated - the same caveat every prior
   threshold decision in this project carries (ADR-127's quotas,
   ADR-132's rate limits, ADR-130's timeout).
4. **The lock auto-expires; there is no admin-unlock endpoint.** The
   first login attempt observed after `locked_until` has passed resets
   both it and the counter before continuing. A fresh deployment has
   exactly one admin account, and `backend/scripts/create_admin.py`
   refuses a second run - a lock with no self-expiry would be
   unrecoverable without direct DB surgery. Auto-expiry is deliberately
   the entire recovery mechanism.
5. **A locked account is rejected via the same `InvalidCredentialsException`
   a wrong password raises**, not a distinct exception or message - an
   unauthenticated caller must not be able to tell "wrong password" apart
   from "this account is currently locked," which would otherwise confirm
   the address exists and is presently under attack.
6. **"Notify User" (docs/23 §17) is dropped, not deferred.** It requires
   email delivery, and the Phase 9 planning pass (docs/60 §2, 2026-08-06)
   already dropped the email subsystem entirely, for reasons unrelated to
   this ADR. There is no remaining path that would ever send this
   notification.
7. **"Log Event" is satisfied with three distinguishable audit actions**:
   `login_failed` (wrong password, unchanged), `login_failed_locked` (an
   attempt against an already-locked account), and `account_locked` (the
   specific attempt that crosses the threshold and sets `locked_until`).
8. **The user-enumeration timing oracle in `login()` is fixed, not
   deferred to BACKLOG.** When `user is None`, `verify_password` now runs
   against a fixed dummy Argon2id hash (`app/core/security.
   DUMMY_PASSWORD_HASH`, generated once offline, not derived from any
   real account) instead of being skipped - both paths now do equal
   Argon2id work. Chosen over recording-and-deferring because the fix is
   small, self-contained, and directly adjacent to the lockout work
   already touching this method.
9. **The `jti` access-token denylist (BACKLOG.md §4, tracked since Phase
   2A) stays deferred**, not built. Item 1 above closes the practical
   risk a denylist would have addressed - a disabled or deleted account
   is now cut off on its very next request. A denylist would add a Redis
   read to every authenticated request to close a narrower remaining
   window (e.g. a role *downgrade*, which doesn't fail the active/deleted
   check, mid-session) that is judged not worth that per-request cost
   today. BACKLOG.md §4's entry is updated to reflect this reduced
   framing rather than the original one.
10. **`_as_aware_utc` (the SQLite-naive-vs-aware-datetime normalization
    helper, BACKLOG.md §9) is promoted from a per-module copy to one
    shared function, `app/utils/time.py::as_aware_utc`.** It had already
    been independently copy-pasted into five modules
    (`authentication_service`, `news_sentiment.dedup_detector`,
    `analysis_confidence.freshness_analyzer`, `economic_calendar.
    risk_window`, `signal.status_resolver`) before this phase - more than
    the build spec assumed going in (it named two). Adding a sixth
    (`locked_until` vs. `datetime.now(UTC)`) was the point past which
    continuing to copy it was no longer defensible; all six call sites
    now import the one function.

Reason

Item 1 is the higher-value fix of the two build items and is not what
docs/23 §17 or BACKLOG.md §4 lead with - lockout only slows down
*guessing* a password, while the disabled/deleted check closes a window
where a *known-correct* credential (or a still-live token from before an
account was compromised or fired) keeps working regardless of admin
action. Both are real gaps Phase 8C's admin-lifecycle work exposed once
it existed; neither was addressable before that phase, since there was no
account lifecycle to invalidate against.

Schema-only lockout (no Redis) was chosen over BACKLOG.md §4's original
framing because nothing about "count consecutive failures, expire after a
duration" requires a separate fast-expiring store - two columns already
co-located with the row being protected, one already-open DB transaction
per login attempt, is simpler than adding a Redis round-trip to the one
path (`login`) that cannot already assume Redis is reachable without
changing its failure semantics (unlike ADR-127/ADR-132's rate limiters,
which fail open on a Redis outage by design - a lockout fail-open would
defeat the feature).

Auto-expiry instead of an admin-unlock endpoint is forced by this
project's own bootstrap constraint, not a general security preference:
`create_admin.py` intentionally refuses to create a second super-admin,
so there is exactly one account capable of unlocking anyone on a fresh
deployment - if lockout ever caught it, only direct DB access could
recover, which is worse than a self-expiring lock ever being slightly
too permissive.

The `jti` deferral is a threat-model judgment call, not a capability
gap: building the denylist was and remains straightforward, but every
authenticated request would pay a Redis read to protect against a
narrower window than existed before Item 1, for a threat (mid-session
privilege change) this project has no evidence is more likely than the
already-closed one.

Alternatives Considered

Option A (lockout storage): Redis-backed attempt tracking, per BACKLOG.
md §4's original framing - rejected; adds a hard Redis dependency to the
one auth path that previously had none, in exchange for no behavior this
phase actually needed that two columns don't already provide.

Option B (§3.4 fix): record the timing-oracle weakness in BACKLOG.md
instead of fixing it now - rejected in favor of fixing it, since the fix
is a few lines directly inside the method already being changed for
lockout, and leaving a known, named, easily-fixed enumeration vector
recorded-but-open serves no one.

Option C (`jti`): build the Redis denylist now, closing the narrower
role-downgrade window Item 9 describes - rejected; that window is real
but wasn't the risk that motivated 9B (the disabled/deleted-account gap,
now closed by Item 1), and paying a Redis read on every authenticated
request is a cost this phase's scope does not justify taking on
speculatively.

Option D (`_as_aware_utc`): leave the fifth-then-sixth copy as-is,
matching the existing (if unintentional) pattern - rejected once a sixth
call site made "not worth consolidating" no longer true; five independent
copies of an identical, non-trivial-to-rederive gotcha is exactly the
kind of institutional-knowledge drift BACKLOG.md §9 exists to prevent
rediscovering.

Trade-offs

Pros

Closes a real, demonstrable gap (a disabled/deleted account's live token
outliving admin action) with no added latency. Lockout stops online
password-guessing against admin-provisioned accounts without any new
runtime dependency. The enumeration timing oracle is closed rather than
merely documented. One `as_aware_utc` implementation instead of six
removes a live risk of the next copy silently drifting from the
original's behavior.

Cons

The lockout threshold/duration (5 attempts / 15 minutes) are, like every
prior threshold in this project, hand-picked rather than calibrated. Lock
auto-expiry means a determined attacker with unlimited time still gets
another five guesses every fifteen minutes indefinitely - this is the
accepted cost of not building an admin-unlock endpoint (see Reason). The
`jti` deferral leaves the role-downgrade-mid-session window open, by
deliberate choice, until a Redis read on every request is judged worth
it. `DUMMY_PASSWORD_HASH` is a module-level constant, not currently
rotated - not a weakness in itself (it is never meant to be guessed, only
to cost the same as a real hash to verify against), but worth naming as a
new small piece of fixed state.

Future Review

Revisit the lockout threshold/duration once real login-failure patterns
exist to calibrate against, same as every other hand-picked number in
this project. Revisit the `jti` deferral if role changes for
currently-logged-in users become a real, observed problem, or if Redis
becomes an unconditional dependency for some other reason that removes
the "adds a new hard dependency to `login`" objection. Build the
Content-Security-Policy and other deferred 9A items per ADR-132's own
Future Review, independently of this ADR.

---

# ADR-134

Title

Phase 9C: Dedicated E2E Database and Seed Script, Rather Than `dev.db`

Status

Accepted

Context

Building a real Playwright E2E suite requires the tests to log in as a
known account. Two paths that would normally provide one are both
closed: public registration returns `403` (`allow_public_registration=
False`, ADR-119), and `backend/scripts/create_admin.py` refuses to run a
second time once any `super_admin` row exists (ADR-123's bootstrap
guard) - `dev.db` already has one from earlier phases. `dev.db` itself
has also been mutated repeatedly by manual verification across this
session (the dev super-admin's password was overwritten during 7D-C; a
throwaway `lockout-9b-verify@example.com` account was added in 9B) - an
E2E suite built against it would be non-deterministic and
order-dependent, asserting against whatever state happened to survive
the last person's manual testing.

Decision

1. **A dedicated SQLite file, `backend/e2e.db`, never `dev.db`.** A new
   shared constant module, `backend/scripts/e2e_db.py`
   (`E2E_DATABASE_URL`), is imported by both `run_dev.py --e2e-db`
   (points a manually-started backend's `DATABASE_URL` at it) and
   `seed_e2e_data.py` (seeds it) - one definition, the same pattern
   `local_env.py` already established for the mock-provider overrides.
2. **`seed_e2e_data.py` resets to a known state by dropping and
   recreating every table on each run**, not by upserting - idempotency
   here means "always ends up identical," not "safe to run twice
   without erroring." This is deliberately more aggressive than
   `seed_dev_data.py` (which only adds what's missing, since `dev.db` is
   meant to *accumulate* manual-verification state across phases) - the
   two scripts now have genuinely different idempotency contracts for a
   genuinely different reason, not an accidental inconsistency.
3. **A safety refusal, `e2e_db.assert_safe_e2e_target`, gates the whole
   script**: it must reject anything that isn't `sqlite:///` (Postgres,
   including production, is rejected by dialect alone) and additionally
   requires the resolved filename to be exactly `e2e.db` - so a
   misconfigured `DATABASE_URL` pointing at `dev.db`, or anything else,
   is refused too, not just non-SQLite targets. Tested directly
   (`tests/test_seed_e2e_data_safety.py`), not just exercised
   incidentally by running the script.
4. **Test credentials are `*.invalid` (RFC 2606) and a fixed, obviously
   fake password**, never derived from or read out of `backend/.env`.
   One seeded `super_admin` and one seeded `registered` account cover
   every flow the build spec's six flows need (§4.3's Admin-tier UI,
   §4.5's role gating) without needing a third role tier.
5. **Schema via `Base.metadata.create_all`, not `alembic upgrade
   head`**, mirroring the existing pytest-session pattern
   (`tests/conftest.py`'s ephemeral SQLite fixtures) rather than
   introducing a second schema-provisioning path. `e2e.db` is a
   throwaway file recreated every seed run, not a database whose
   migration history needs to mean anything.

Reason

The safety refusal is not decorative: a seed script that creates a
known-password admin account is a genuine hazard if it can ever run
against a real database, and the build spec called this out explicitly.
Rejecting by dialect alone (any Postgres URL) would already catch the
most likely real accident (a stray `DATABASE_URL` env var from a real
`.env`), but the additional filename check catches the second most
likely one - a misconfigured pointer at `dev.db` itself, which is also
SQLite and would otherwise pass a dialect-only check. Two independent
checks for two independent, plausible misconfigurations.

Drop-and-recreate instead of upsert was chosen because the E2E suite's
own tests mutate state (watchlist create/rename/delete, admin dialogs)
and the whole point of a dedicated database is that a test run's outcome
must not depend on what a previous run - or a differently-ordered one -
left behind. An upsert-based seed would still need to reconcile
leftover watchlists/assets from prior runs; dropping everything sidesteps
that reconciliation entirely rather than building it.

Alternatives Considered

Option A: Seed `dev.db` directly with known test accounts alongside the
real manual-verification data - rejected; this is exactly the
non-determinism the build spec identified. A test asserting "the user
list shows N accounts" would break every time a future phase's manual
verification adds or removes one.

Option B: A fixture-per-test approach (create a user via direct DB
access at the start of each spec file, delete it at the end) instead of
one upfront seed script - rejected for this first pass; it would
multiply the number of places that need the same safety-refusal logic,
and the six flows in scope share enough fixture data (the same admin,
the same non-admin, the same assets) that one seed script is simpler
than six ad-hoc ones. Revisit if the suite grows enough those flows
diverge.

Option C: Reuse `create_admin.py`'s interactive prompt flow against
`e2e.db` instead of a new non-interactive script - rejected; E2E runs
need to be scriptable/idempotent, and `create_admin.py`'s `getpass`
prompts and one-shot bootstrap guard are both wrong shapes for that.

Trade-offs

Pros

The suite is fully deterministic - any developer, any order, any number
of runs, same starting state. The safety refusal makes the "seed script
points at production" failure mode structurally hard to hit rather than
relying on developer discipline. Sharing `e2e_db.py` between `run_dev.py`
and `seed_e2e_data.py` means the database target can't drift between the
two the way it could if each hardcoded its own URL string.

Cons

A second local SQLite file to know about, alongside `dev.db` - a
developer running the E2E suite for the first time needs to read
README.md's setup steps rather than it being self-evident. `Base.
metadata.create_all` (not `alembic upgrade head`) means `e2e.db`'s
schema could in principle drift from what a real migration chain would
produce if a future migration does something `create_all` can't express
(a data migration, a non-model-derivable constraint) - low risk given
this project's migrations have so far been straightforward column
adds, but worth naming. Drop-and-recreate means the seed script must run
before every E2E session, not just once ever - a minor extra step the
alternative (upsert) would have avoided.

Future Review

Revisit Option B (per-spec-file fixtures) if the E2E suite grows enough
that the six flows' shared fixture data stops being a good fit for one
upfront seed. Revisit `create_all` vs. `alembic upgrade head` if a
future migration ever does something the former can't reproduce
faithfully. Move E2E into CI once the infrastructure work docs/60 §7.3
defers is taken on as its own phase - the database/seeding strategy
here does not need to change for that, `e2e_db.py` and
`seed_e2e_data.py` were both written to run identically in an automated
runner.

---

# ADR-135

Title

Phase 9C-B: E2E Is a Required, Blocking CI Check, Not Advisory

Status

Accepted

Context

Phase 9C built the Playwright suite (ADR-134) but deliberately left it
local-only (docs/60 §7.3) - wiring it into CI was called out explicitly
as the next step. Phase 9C-B does that wiring (`.github/workflows/
ci.yml`'s new `e2e` job). The open question the build spec posed was
whether that job should be allowed to fail a run (a required check, like
`backend`/`frontend` already are) or be advisory (`continue-on-error`,
visible but non-blocking).

Decision

The `e2e` job is a normal job in the same workflow, with no
`continue-on-error`. A failing E2E run fails the check the same way a
failing `backend` or `frontend` job does.

Reason

The suite passed twice locally with zero waits before this phase (docs/
60 §7.1) and a third time here against the CI-equivalent production
build (§7 of this phase's build report) - there is no accumulated
evidence of flakiness to justify treating it as advisory from day one.
An advisory check that nobody is required to look at tends to be
ignored exactly when it matters most (a real regression), which defeats
the purpose of building it. If flakiness is observed in practice on
GitHub's actual runners - genuinely different environment from every
local run so far - the corrective action is fixing the suite (removing
whatever nondeterminism was introduced), not quietly downgrading the
check to advisory. Recorded here so a future maintainer under deadline
pressure doesn't make that downgrade without knowing it reverses a
deliberate decision.

Trade-offs

Pros

A blocking check is the only kind that reliably gets attention - an
advisory one rots the same way local-only E2E was already rotting
(docs/60 §7.3's stated reason for prioritizing this phase). Consistent
with how `backend`/`frontend` already behave, no special-casing to
remember.

Cons

The suite has never run on GitHub's actual runners (Ubuntu, real
network/filesystem timing, cold Chromium install) - if Ubuntu-specific
flakiness exists that none of the Windows-local runs surfaced, the first
few real CI runs could block unrelated merges until it's found and
fixed. Judged an acceptable, temporary cost against the alternative of
building a check nobody has to heed.

Future Review

If the first real CI runs show flakiness that isn't a straightforward
test bug (e.g. genuine timing sensitivity tied to GitHub's runner
environment specifically), revisit - but the default corrective action
remains fixing the suite, not flipping this to advisory.

---

# ADR-136

Title

Phase 9D: `GET /metrics` - Route-Template Cardinality, Fail-Closed
Access Control, Worker Metrics Excluded

Status

Accepted

Context

`docs/04` said, in full, "GET /metrics — Internal monitoring." `docs/06`
§25 listed four bare bullets (Metrics Endpoint, Prometheus Ready,
Structured Logs, Error Tracking, Background Task Monitoring). There was
no contract anywhere - everything concrete in this phase is inferred.
`GET /admin/system` (ADR-116) was explicitly limited to liveness plus
today's counts because "genuine telemetry is gated on the pre-existing
`GET /metrics` gap" - this phase removes that gate. There is no
Prometheus or Grafana deployed, so the near-term consumer is not a
scraper: it is `GET /admin/system` and manual `curl` inspection of a
live box.

Decision

1. **`prometheus_client`**, the standard library for this, not a
   hand-rolled exporter or a FastAPI-specific wrapper - well-maintained,
   does the OpenMetrics text-format encoding correctly, and ships
   default process/GC collectors for free.
2. **Labels are the matched route *template*, never the raw request
   path.** `MetricsMiddleware` (`app/middleware/metrics.py`) reads
   `request.scope["route"].path`, set by Starlette once routing
   resolves. Raw-path labeling would create one time series per symbol
   per timeframe per status - unbounded, held in memory forever, a real
   availability risk on the 911MB production box already ~330MB into
   swap (BACKLOG.md §10), not a theoretical tidiness concern. Verified
   directly (not just argued): two requests to the same route template
   with different path params produce exactly one series with the
   count summed (Phase 9D build report §8 has the pasted proof). Paths
   matching no route at all collapse into a single `"unmatched"`
   bucket, same reasoning.
3. **Fail-closed 404, not `require_admin`.** `settings.
   metrics_auth_token` defaults to `""`; an unconfigured deployment
   gets 404 (not 403, not an empty 200), so the endpoint does not
   advertise its own existence. A static bearer token rather than a
   session/role check because scrapers cannot hold a user session, and
   because this must keep responding when the database is unhealthy -
   exactly when metrics matter most, and exactly when `require_admin`
   (which needs a DB round-trip via `get_current_user`) would be least
   reliable. The real production access boundary is Nginx denying
   external access to `/metrics`; the token is defence in depth, not a
   substitute for it.
4. **Excluded from 9A's per-IP rate limiting and from its own request
   metrics.** Not attached to `_engine_rate_limit`/`_data_rate_limit`
   in `app/api/v1/router.py`, the same mechanism that already excludes
   `/health*` - a scraper polling every 15s must never be throttled.
   `MetricsMiddleware` explicitly skips instrumenting `/metrics`
   itself, so a scrape never inflates the numbers it reports.
5. **Celery worker/beat metrics are explicitly out of scope**, not
   deferred silently. Those are separate processes; exporting their
   metrics needs a multi-process registry or a pushgateway, which is
   its own design pass - and the worker cannot run on this Windows
   sandbox at all (BACKLOG.md §9), so it could not have been verified
   here regardless. `docs/06` §25's "Background Task Monitoring" stays
   open.
6. **CPU/memory/queue-length gauges are not hand-rolled.** Process-level
   resource metrics already come from `prometheus_client`'s default
   collectors (decision 1); queue length needs Celery introspection,
   tied to decision 5's exclusion.

Reason

A monitoring endpoint that becomes the outage cause is a strictly worse
outcome than no endpoint at all - the cardinality decision is the one
that actually matters here, everything else is comparatively
low-stakes. Fail-closed-by-default was chosen over fail-open (e.g.
defaulting to some placeholder token, or serving without auth if none
is configured) because `/metrics` leaks operational internals (route
names, error rates, traffic volumes, latency) that must not be
world-readable on a public site by accident - an operator has to
deliberately opt in, not deliberately opt out.

Trade-offs

Pros

Route-template labeling gives useful, bounded-cardinality dimensions
(is `/analysis/technical/{symbol}` slow in aggregate?) without the
unbounded blow-up per-symbol labeling would cause. The fail-closed
default means this phase cannot itself introduce a new public
information-disclosure surface on the live box, even if the operator
never gets around to configuring a token. Reusing `prometheus_client`'s
default collectors instead of hand-rolling `psutil` sampling avoids a
second, likely-worse implementation of something already solved.

Cons

Per-symbol/per-timeframe breakdowns are not observable in these
metrics (only per-route-template aggregates are) - if that granularity
is ever needed, it requires either a bounded low-cardinality label
(e.g. market type, not raw symbol) or a different mechanism entirely,
not simply un-collapsing this one. A static token is weaker than a
per-caller-scoped credential (any holder of the token can scrape
everything) - judged acceptable for a single internal scraper/operator
use case, revisit if that assumption changes. Worker/queue metrics
remaining unbuilt means Celery-side behavior (task backlog, retry
rates) is still only visible via logs, not metrics.

Future Review

Revisit worker/queue metrics once a real need for them is observed (not
preemptively) and once there's an environment where the worker can
actually run to verify them (BACKLOG.md §9's Windows/`billiard`
limitation, or production). Revisit surfacing these metrics in `GET
/admin/system`/the Admin UI as its own follow-up (BACKLOG.md §3) -
deliberately not bundled into this phase. Revisit the static-token
model if a second consumer with different trust requirements ever needs
scrape access.

---

# ADR-137

Title

Phase 9E: Signal Entry Confirmation (`TRIGGERED`), Per-Market Price
Precision, and Generation Cadence as a Setting

Status

Accepted

Context

A live production defect: `signal_monitoring_service.evaluate_signal_outcome`
evaluated Stop Loss/Take Profit the instant a `Signal` row existed,
never checking that price had actually reached `entry_price` first.
Signals are created at a structural level (order block/support) that is
frequently not the current market price - if the live candle's range
was already beyond the stop loss, the signal closed as a loss without
the trade ever being entered. A real 2026-08-07 XAU/USD example: entry
4275.00, SL 4243.62, live candle range 4231.37-4252.50 (never within 22
points of entry) - stopped out one minute after generation, reported
P&L exactly matching the SL distance. Every production outcome so far
was -1.0R for this reason; the analysis engines had never once been
evaluated against a real result. ADR-088 anticipated exactly this gap
with a `TRIGGERED` state and `Signal.triggered_at` column, both left
unused by the Phase 6B monitoring task that shipped in `9b57a68`.

Separately: `message_sections.py` hardcoded 2-decimal display rounding
for every asset. Stored prices carry full `Numeric(20, 8)` precision,
but a forex pair (e.g. EURUSD close `1.15241000`) rendered as `"1.15"`,
making a signal whose SL sits fractions of a pip from entry look
identical to entry (`P&L -0.00`).

Decision

1. **A `TRIGGERED` state sits between `ACTIVE` (pending order) and a
   terminal outcome.** SL/TP are now evaluated only for `TRIGGERED`
   signals; `ACTIVE` signals are only ever checked for whether price has
   reached `entry_price`. The trigger rule is **touch-based** -
   `candle.low <= entry_price <= candle.high` - inferred, since no
   document specifies a trigger rule (BACKLOG.md §21 already flagged this
   gap). Chosen because it mirrors how a real limit order fills and is
   symmetric with the pre-existing touch-based SL/TP check.
2. **Same-candle ambiguity (entry and SL both touched by one candle):
   treated as triggered-then-stopped-out**, not left dangling as
   `TRIGGERED`. Consistent with the pre-existing "Stop Loss takes
   precedence" convention in `evaluate_signal_outcome` - never
   overstate a win.
3. **A separate `signal_triggered_ttl_hours` setting (default 168h/7
   days) governs how long a `TRIGGERED` signal can stay open before it is
   considered closed with no result.** Reusing `signal_ttl_hours` (the
   pending-order TTL, default 24h) was rejected - a live trade and a
   still-pending order are different things with different natural
   lifetimes, and collapsing them would either expire live trades too
   aggressively or leave pending orders open too long. A signal past this
   TTL resolves to `CLOSED` **read-time-only**, via
   `status_resolver.effective_status` - exactly the same treatment
   ADR-088 already established for pending-`ACTIVE`-past-`signal_ttl_hours`
   → `EXPIRED`: a function of continuously-advancing wall-clock time,
   correct only at the instant computed, so never persisted.
   `profit_loss` is left `null` in this case (not recorded against a
   last-known price) - there is no real close event to attribute a P&L
   to, and inventing one from an arbitrary "last candle" would overstate
   precision that doesn't exist.
4. **`_has_open_signal` (the hourly generation job's dedup gate, ADR-125)
   now also treats `TRIGGERED` as open**, not just `ACTIVE` - a live
   trade is strictly more "open" than a pending order. Missing this would
   have been a new bug introduced by this very state: the moment a
   pending signal filled, the dedup gate would have silently reopened and
   let the hourly job spam a second call for the same asset mid-trade.
5. **No Telegram message is sent on a bare `TRIGGERED` transition.** The
   entry notification already told the subscriber the level; a second
   message would roughly double volume for the entry event alone with
   limited benefit. The outcome message (already existing) still closes
   the loop on `SUCCESSFUL`/`STOPPED_OUT`.

   **Reversed (2026-08-07, explicit operator request).** Subscribers
   could not tell "a call was made" apart from "the trade is actually
   live" without watching the app - the entry message alone reads
   identically whether price ever reached the level or not. A bare
   `TRIGGERED` transition now sends its own message
   (`compose_signal_triggered_message`,
   `telegram.send_signal_triggered_task`), following the same
   per-provider-outcome delivery pattern as the entry/outcome messages.
   The same-candle-resolved case (§3.3 above) is unaffected - it still
   sends only the outcome message, never both, since that message
   alone already tells the full "triggered then closed" story. This
   does increase message volume for signals that trigger without
   resolving in the same tick, which is the explicit trade-off accepted
   here in exchange for subscribers actually knowing when a call has
   gone live.
6. **Price precision is now derived per-asset, display-only**: FOREX 5
   decimal places, except JPY-quoted pairs at 3 (standard FX convention,
   read off `Asset.quote_currency`); METAL/CRYPTO/INDEX unchanged at 2.
   The stored `Decimal` is never touched - only `_format_price`'s
   quantization target changes. Frontend (`lib/format.ts`'s `formatPrice`)
   was checked and found to already use a 2-5 fraction-digit range via
   `toLocaleString`, not a hardcoded 2dp - no frontend fix was needed.
7. **`_SIGNAL_GENERATION_INTERVAL_SECONDS` moved from a `workers/
   signal_tasks.py` module constant into `settings.
   signal_generation_interval_seconds`** (default unchanged, 3600s) so
   the operator can retune cadence via `.env` + restart without a
   code change/deploy, per the operator's request once entry confirmation
   is expected to sharply reduce false-instant-stop-out volume on its
   own. The interval itself is not changed in this phase.
8. **A new idempotent operator script,
   `backend/scripts/cancel_stale_active_signals.py`**, marks every
   pre-deploy `ACTIVE` signal `CANCELLED` (an enum value that already
   existed, unused). Dry-run by default, requires `--confirm` to write.
   Necessary because pre-deploy `ACTIVE` rows were never entry-confirmed
   under the old semantics and would otherwise be treated as pending
   orders at levels the market may have long since passed.

Reason

The core defect was that a signal's presence in the database was
conflated with a trade actually being live. `TRIGGERED` (already
designed for in ADR-088, never wired up) is the correct fix: it makes
"has price reached the level we called" a first-class, explicit state
instead of an implicit assumption. Every downstream decision in this
ADR (the same-candle rule, the separate TTL, the dedup-gate fix, the
no-extra-message choice) exists because introducing a real intermediate
state has real knock-on effects on every place that previously only
ever saw `ACTIVE`/terminal - deliberately working through each one here
rather than discovering them later as further production incidents.

Trade-offs

Pros

Fixes a defect that was producing 100% guaranteed-loss signals in
production - every signal generated on stale entry logic would test the
analysis engines against real results for the first time. The touch-
based trigger and same-candle SL-precedence rules are inferences, not
inventions - both are explicitly named as such here and in code
comments, satisfying "never invent architecture silently." The read-
time-only `CLOSED`-by-TTL treatment reuses an already-established,
already-tested pattern (ADR-088) rather than adding a new persistence
mechanism.

Cons

`signal_triggered_ttl_hours` (168h) and the touch-based trigger rule are
both hand-picked, not empirically calibrated - same caveat as every
other threshold constant in this project (ADR-028/030/035/036/037/042/
046/055/059/060/064/075, `signal_ttl_hours` itself). A `CLOSED`-by-TTL
signal has no persisted P&L or `closed_at`, so it is indistinguishable
in stored data from "still being polled" without recomputing
`effective_status` - acceptable since every existing read path already
goes through that function, but worth remembering if a new direct-query
consumer is ever added. No tolerance band on the touch rule means a
signal that trades exactly to the pip and reverses still counts as
triggered - deliberate (symmetric with the existing SL/TP touch check),
but a source of possible near-miss disagreement with a human trader's
looser mental model of "did this fill."

Future Review

Revisit `signal_triggered_ttl_hours` once a week of real post-fix
production data exists (tracked in BACKLOG.md §21) - both its own value
and whether "notify only on state change" is warranted if delivery
volume is still high after this fix's expected drop. Revisit the
touch-based trigger rule if real fill behavior (once a broker/exchange
integration exists, if ever) suggests a tolerance band is needed.
Revisit whether `TRIGGERED` should get its own Telegram message if user
feedback indicates the entry notification alone is insufficient signal
that a trade has gone live.

---

# ADR-138

Title

Phase 9F: Admin Symbol (Asset) Management - Immutable Symbol, No Hard
Delete, Deactivation as the Removal Path

Status

Accepted

Context

`Asset.is_active` already gates three production pipelines end to end:
`workers/market_data_tasks.py` (provider requests - Twelve Data's free
tier is 800/day, and the current schedule requests roughly 1,855 per
asset per day, so asset count is the primary quota lever),
`workers/signal_tasks.py` (hourly AI signal generation - real OpenAI
spend per asset per hour), and `services/news_ingestion_pipeline.py`
(news asset matching). Until this phase, the only way to add or retire a
symbol was direct database access - no admin endpoint or UI existed,
despite `Asset.is_active`, `AssetRepository.get_by_id`/`get_by_symbol`/
`list_active`/`list_filtered`/`count_filtered`/`create`, and `Asset.
symbol`'s `unique=True` constraint already being in place since Phase
4A. What was missing was only write endpoints and a UI - no migration
was needed.

Decision

1. **Symbol is immutable after creation.** `Asset.symbol` is the natural
   key every `price_candle`, `indicator_result`, and `smc_event` row is
   tied to via `asset_id`, and provider symbol mapping keys off it
   (docs/41). Renaming it would silently orphan the meaning of all
   existing history. `AdminAssetUpdateRequest` accepts an optional
   `symbol` field specifically so an attempt to change it reaches
   `AdminAssetService.update_asset` and is rejected with a clear 422
   error (`ValidationException`), rather than being silently dropped by
   an allow-list schema the way `AdminUserUpdateRequest` excludes
   `role`/`is_active`/`password`.
2. **No hard delete.** `Asset` has cascading relationships to `candles`,
   `indicator_results`, and `smc_events` (`cascade="all, delete-orphan"`).
   Deleting an asset would destroy the price history every past analysis
   was built on. Deactivation (`is_active=False`) is the supported
   "remove it" action - `AdminAssetService` exposes no delete method at
   all, mirroring `AdminUserService`'s soft-delete precedent but going
   one step further (no delete path whatsoever, not even soft) since
   there is no equivalent "the row itself should stop existing" need an
   asset ever has.
3. **`is_active` is the single control point for three pipelines,
   making this the operational cost/blast-radius lever for the whole
   automated system.** Deactivating an asset stops market data
   collection, AI signal generation, and news matching for it
   immediately, with no code change and no deploy. Once this ships,
   deactivating all but one symbol is the supported way to run a
   low-cost single-symbol test, proportionally reducing Twelve Data
   quota consumption and OpenAI spend.
4. **Existing `ACTIVE`/`TRIGGERED` signals are left to resolve
   naturally on deactivation** (§3.4 of the build spec) - not silently
   cancelled. A live call should not vanish because someone tidied the
   symbol list; `signal_monitoring_tasks.py` (ADR-137) keeps evaluating
   it exactly as it would for any other open signal, unaffected by the
   asset's `is_active` flag (only the *generation* path,
   `workers/signal_tasks.py`, checks it).
5. **Every mutation is audited**, following `AdminUserService._audit`'s
   exact pattern - `admin_asset_created`/`admin_asset_updated`/
   `admin_asset_activated`/`admin_asset_deactivated` rows, `resource=
   "asset"`, surfaced immediately on the existing Phase 8F Audit Logs
   page with no changes needed there.
6. **Routes and pagination convention copied verbatim from `GET
   /admin/users`** (param names, response envelope) - `GET/POST
   /admin/assets`, `PATCH /admin/assets/{id}`, `POST /admin/assets/{id}/
   activate`, `POST /admin/assets/{id}/deactivate`. Activate/deactivate
   are separate `POST` actions rather than a single `PATCH .../status`
   (Users' shape) so each is a one-line, self-describing action in an
   audit/API log without a request body to inspect. `AssetRepository.
   list_filtered`/`count_filtered` gained a `search` parameter
   (symbol/name `ILIKE`, same shape as `UserRepository.
   list_paginated`'s) rather than a second, parallel filtering
   implementation - additive, every existing caller (the public `GET
   /assets`) is unaffected.
7. **Every admin asset contract in this ADR is inferred** - `docs/04`
   had no admin asset endpoints of any kind before this phase; `docs/04`
   is updated alongside this ADR per the project's "update docs before/
   alongside implementation" practice.

Reason

The three-pipeline blast radius (§1 above) makes this feature a cost
control, not just an admin convenience - correctness here is
production-critical in the same way ADR-127/132/133's rate limits and
lockouts are. Reusing `AdminUserService`'s exact shape (constructor-
injected repositories, one method per use case, private `_audit`/
`_commit` helpers) rather than inventing a new admin-service pattern
keeps the two admin domains reviewable the same way; reusing `list_
filtered`/`count_filtered` rather than a parallel query path keeps the
public `GET /assets` and admin `GET /admin/assets` endpoints guaranteed
to agree on what "active" and "matching a filter" mean.

Trade-offs

Pros

Deactivation is instant, reversible, and requires no deploy - the
cheapest possible operational lever for both cost control (stop OpenAI/
Twelve Data spend on a symbol) and incident response (stop a
misbehaving symbol's pipeline immediately). No hard delete removes an
entire class of "did that also happen to cascade-delete price history
anyone depended on" incident. Reusing the exact `AdminUserService`/
`admin_users.py` shape means this feature required no new architectural
pattern, only new instances of an already-reviewed one.

Cons

An admin who genuinely wants a symbol gone (not just paused) has no way
to get there through this API - only direct database access, same gap
`AdminUserService`'s soft-delete-only design already accepts for users.
`AdminAssetUpdateRequest` intentionally deviates from `AdminUserUpdateRequest`'s
allow-list-only pattern by accepting `symbol` just to reject it - a
reader comparing the two schemas side by side needs this ADR's reasoning
to understand why, rather than the shape being self-evident. Leaving
open signals unresolved after deactivation means a deactivated asset can
still generate Telegram outcome messages for calls made before
deactivation - correct per §3.4's reasoning, but worth remembering if a
future admin expects deactivation to mean "totally silent, immediately."

Future Review

Revisit whether a genuine hard-delete path is ever needed (e.g. a
symbol created by mistake, seconds after creation, with no history yet)
- deliberately not built speculatively here. Revisit whether deactivation
should offer an *optional* "also cancel open signals" action once real
operator usage shows the natural-resolution default is the wrong
default in practice.

---

# ADR-139

Title

Phase 9G: Ingestion Health - Distinguishing Provider Failure From
Nothing To Ingest, and Making Mock Usage Explicit

Status

Accepted

Context

Production has zero news articles while the economic calendar is
silently serving mock data. Both pipelines report success. The root
cause: `NewsIngestionPipeline.run`/`EconomicCalendarIngestionPipeline.
run` caught a provider failure, logged it at `warning`, and continued -
returning whatever count had accumulated so far, which for a fully
broken provider is `0`. A `0`-article run and a "nothing published
today" run were therefore indistinguishable, both to the log stream and
to the Celery task's return value, which reports a clean SUCCESS either
way. Both pipelines are evidence inputs to the AI Orchestrator's signal
context - every signal generated so far has been built on empty news
and (for the calendar) possibly-synthetic mock events, with nothing
surfacing that fact anywhere.

The most likely concrete cause is not fixed here, by design: NewsAPI's
free Developer plan commonly restricts requests to development/
localhost and rejects a deployed server, which fits the symptom (a
builder's local machine succeeded during 7D-C; production returns
nothing) - but this is stated as the leading hypothesis, not confirmed,
and confirming it requires an operator to run this phase's diagnostic
(§6 below) against the real production box, which this repo cannot do
on its own. Choosing a news vendor remains explicitly out of scope
(ADR-050); so does activating Finnhub for the calendar (code already
exists, `providers/economic_calendar/finnhub.py`/`finnhub_http.py`,
Phase 7E-B - activation is configuration plus a key, not code).

Decision

1. **Both pipelines' `run()` now return a small result object
   (`NewsIngestionResult`/`CalendarIngestionResult`) carrying a
   `list[ProviderOutcome]`** (provider name, success, count, error) -
   the three cases (provider succeeded with N, succeeded with 0,
   failed) are now structurally distinguishable, not inferred from a
   bare count. A provider failure now logs at **ERROR**, mirroring
   `market_data_service.py`'s already-established `provider_call`/
   `all_providers_failed` structured-logging shape rather than
   inventing a new one.
2. **If every configured provider fails, `run()` raises** -
   `AllNewsProvidersFailedError`/`AllEconomicCalendarProvidersFailedError`,
   both of which already existed in this codebase's exception
   hierarchies, unused, since before this phase. Chosen over silently
   returning a "failed" flag in the result object because both the
   scheduled Celery task and the admin-triggered manual refresh action
   need to *visibly* fail when this happens - a caller cannot forget to
   check a flag it never has to see if the exception already forces
   the issue. The scheduled task lets it propagate (Celery marks the
   run FAILED, not a clean success with a `0` count); the admin route
   (`AdminSystemService.refresh_news`/`refresh_calendar`) catches it
   and re-raises as `BusinessException` (a clean `400`, not a `200`
   with a fake zero-count body, and not an unhandled `500`). Partial
   failure (one of several providers) is unaffected - per-provider
   resilience is unchanged, one failing never stops the others.
3. **Ingestion health (per-pipeline last-success timestamp and last
   error) is stored in Redis**, not a new database table -
   `app/services/ingestion_health.py`, following the exact
   `record`/`get` shape `app/dependencies/rate_limit.py`/`quota.py`
   already established for small counters, not a new pattern. No
   migration needed. Both write paths (the Celery task and the
   admin-triggered refresh for each pipeline) call the same `record_
   success`/`record_failure` functions, so either path updates the same
   health record read by `GET /admin/system`. The read side
   (`get_health`) is fail-open by design and by test - a Redis outage
   renders as `None` timestamp/error fields, never a `500`, the same
   rule ADR-130 already set for that endpoint's DB/Redis liveness
   checks.
4. **`GET /admin/system` gains `news`/`economic_calendar` fields**
   (`IngestionHealthResponse`: `providers`, `uses_mock`,
   `last_success_at`, `last_error`) - extending the existing endpoint
   (ADR-116/130), not a new one. `provider_names`/`uses_mock` are
   computed fresh from each pipeline's live provider list at request
   time (a new `provider_names`/`uses_mock` property on each pipeline
   class), never cached in Redis - only the last-run outcome needs
   persisting across requests.
5. **No automatic fallback to mock when a real provider fails, and
   none existed already** - verified by reading `app/dependencies/
   news.py`/`economic_calendar.py`: each provider factory either builds
   exactly what is configured or raises a configuration error; neither
   module has ever had a fallback path. This phase adds explicit
   **startup logging** instead (`ingestion_health.log_active_providers`,
   called from both FastAPI's `lifespan` and the Celery worker's
   `worker_ready` signal) - which provider(s) are active and whether
   either is a mock, printed once at boot rather than discovered later
   by an operator staring at empty production data.
6. **Operator diagnostic script**, `backend/scripts/
   diagnose_ingestion.py` - read-only, reports configured providers,
   whether each required API key is *present* (boolean only, never the
   value), the result of exactly one real fetch attempt per provider
   (with the full error on failure), and current stored counts/newest
   timestamp. Prints an explicit warning before contacting any
   non-mock provider. Manual-only: never scheduled, never imported by a
   test, following `seed_e2e_data.py`'s safety-first script
   conventions without needing that script's `assert_safe_e2e_target`
   equivalent (this script never writes anything).

Reason

The core defect was a missing distinction, not a missing feature: the
pipelines always had the *information* to tell "no news today" apart
from "the provider is broken" (an exception versus an empty list), it
was simply discarded at the `except` block. Every decision above exists
to preserve that distinction all the way to where an operator would
actually look (`GET /admin/system`, worker logs, Celery's own run
status) rather than re-deriving it. Reusing the Redis pattern already
established by `rate_limit.py`/`quota.py`, and the exception hierarchy
already present but unused, kept this phase additive rather than
introducing a second way to do either thing.

Trade-offs

Pros

A provider failure is now impossible to miss from three independent
angles (ERROR log, Celery run status, `GET /admin/system`) without
adding any new infrastructure dependency - Redis was already required.
Per-provider resilience and the pipelines' core ingestion logic
(dedup, upsert-by-natural-key, classification) are completely
unchanged - this phase only changes what happens around a failure, not
how a success is processed. The diagnostic script gives the operator a
safe, single-call-per-provider way to test production's actual network/
auth path without guessing.

Cons

Ingestion health is only as durable as Redis's own persistence policy -
a Redis flush loses "last success"/"last error" history (not the
underlying data, which lives in Postgres/SQLite as before). Two
call sites per pipeline (Celery task and admin refresh) each call `record_
success`/`record_failure` rather than one single enforced choke point -
a future third caller of `pipeline.run()` must remember to do the same,
or its outcome won't be reflected in `GET /admin/system`. The root
cause of production's actual empty news pipeline is still unconfirmed -
this phase gives the operator the tool to find out, it does not itself
diagnose or fix the vendor-side problem.

Future Review

Revisit once the operator has run `diagnose_ingestion.py` against
production and confirmed (or ruled out) the NewsAPI free-tier
deployed-server restriction - that result determines whether ADR-050's
vendor decision needs revisiting at all, or whether the fix is as simple
as a paid tier/allow-listing the production IP. Revisit Finnhub
activation for the calendar once a real `ECONOMIC_API_KEY` decision is
made (code is ready; §6 above states this is config-only). Revisit
whether ingestion health durability across a Redis flush ever matters
enough to warrant a lightweight persisted fallback - not needed today.

---

# ADR-140

Title

Phase 9H: Floor the Market Data Collection Interval - the Beat Schedule
Was Silently Exhausting the Daily Quota Every Day

Status

Accepted

Context

Production market data went dark roughly four hours into every day: the
newest M1 candle was observed at 03:04 UTC against a 06:12 UTC server
clock. `workers/market_data_tasks.py`'s `BEAT_SCHEDULE_SECONDS` set the
Celery Beat interval for each timeframe to that timeframe's own
duration, so M1 collected every 60 seconds - 1,440 runs/day, one
provider request per active asset per run. Twelve Data's free tier caps
at 800 requests/day; `RateLimitedProvider` enforces that cap correctly
(ADR-025, fixed the same day this phase started) with a UTC-midnight
reset, so collection resumed at 00:00, exhausted the quota within
roughly four hours, and went dark for the remaining ~20 hours. Because
`signal_monitoring_tasks.py` reads the latest **M1** candle
(`_PRICE_TIMEFRAME`) for both entry confirmation and TP/SL detection,
this silently disabled ADR-137's entry-confirmation fix and all outcome
tracking for most of every day - no valid outcomes could accumulate, so
no calibration data existed either.

This is the same class of mistake as the news-ingestion cadence bug
fixed the same day (`5ca5985`): a schedule set by cadence intuition
("collect M1 every minute, that's what M1 means") rather than checked
against the provider's documented daily cap. Twice now.

Decision

1. **The Beat interval per timeframe is now `max(timeframe_duration,
   floor)`**, not the raw timeframe duration - a new setting,
   `market_data_min_collection_interval_seconds`, default **300**
   (5 minutes). Implemented as `build_beat_schedule_seconds(floor) ->
   dict[Timeframe, float]`, a real function rather than a bare module-
   level dict comprehension, so the floor's effect is directly testable
   without reimporting the module for a different setting value.
   `BEAT_SCHEDULE_SECONDS` (the module-level constant Celery Beat is
   actually built from) calls it once with the configured default at
   import time.
2. **This is lossless, not merely lower-frequency**: `TwelveDataProvider`
   requests `outputsize=5000` per call (thousands of candles, not just
   the newest), and `PriceCandleRepository.upsert` keys on
   `(asset_id, timeframe, timestamp)` (ADR-024) - so a less-frequent
   fetch backfills everything since the previous one, with overlap
   absorbed by the upsert. Verified this holds for both registered
   providers: `MockMarketDataProvider.get_candles` loops from `start` to
   `end` (a batch), and `TwelveDataProvider` likewise. The only real
   cost is **latency** - the newest candle can be up to one interval
   old rather than up to 60 seconds old. Monitoring detection latency
   moves from <=60s to <=5min; immaterial for H1+ signals, and this is
   the entire cause of the outage being fixed, so it is not preserved.
3. **At the floored default, one active asset uses ~751.18 requests/day
   against the 800/day cap** (`projected_daily_requests_per_asset()`,
   summed across all nine `Timeframe` values: M1/M5 floored to 300s =
   288 runs/day each, M15 = 96, M30 = 48, H1 = 24, H4 = 6, D1 = 1, W1 ~=
   0.143, MN ~= 0.033). **Two active assets do not fit** (~=1,502.35/day).
   This is a **one-active-symbol configuration** on the current Twelve
   Data tier - stated plainly here because it is an operating
   constraint, not an implementation detail: the operator must keep at
   most one symbol active via Admin -> Assets until the plan or provider
   changes (see the market-data provider migration spec for the
   in-progress replacement work, separately gated on its own licensing
   question).
4. **Startup quota-projection logging, not a budget-aware scheduler.**
   `market_data_tasks.log_quota_projection()` computes the projected
   daily request count (per-asset projection x current active-asset
   count) and logs it once per provider that declares a
   `market_data_rate_limits_per_day` entry - at `WARNING` if the
   projection exceeds that provider's cap, `INFO` otherwise. Wired via a
   second `@worker_ready.connect` handler in `celery_app.py`, alongside
   Phase 9G's existing ingestion-provider-logging handler, same
   lifecycle point, same reasoning: this class of error must be visible
   at boot, not discovered hours into a live outage. A genuinely
   budget-aware scheduler (throttling collection dynamically against
   remaining quota) was explicitly out of scope - a materially larger
   design question, not needed to fix this outage.

Reason

The collection interval being "the timeframe's own duration" was never a
deliberate rate-limiting decision - it was the default that fell out of
"poll each timeframe as often as a new candle can form," which is correct
reasoning for candle freshness and wrong reasoning for a rate-limited
external dependency. The floor makes the two considerations independent:
freshness is still timeframe-driven, but never overrides the provider's
real budget. Recomputing the report-back arithmetic against the actual
`TIMEFRAME_DURATIONS` (nine entries: M1, M5, M15, M30, H1, H4, D1, W1,
MN) rather than the six the originating build spec's own illustrative
table enumerated changed the concrete numbers (~=751.18/asset/day at the
floor, not the spec's illustrative ~=703) but not the conclusion - one
active symbol fits with headroom, two do not.

Alternatives Considered

Option A: A budget-aware scheduler that dynamically adjusts collection
frequency against remaining daily quota - rejected for this phase as
materially larger in scope than fixing a silent outage requires; revisit
if the fixed floor ever proves insufficient once a higher-capacity
provider is in place.

Option B (chosen): A fixed, configurable floor applied uniformly across
timeframes, plus visible startup arithmetic so the next capacity change
(new provider, more symbols) is checked deliberately rather than
rediscovered via another outage.

Option C: Leave M1 at 60s but reduce Beat's polled asset set instead
(e.g. a subset flag) - rejected; conflates "which symbols are tracked at
all" with "how often we poll," two independent operator decisions that
should stay independent (asset activation already exists via Admin ->
Assets, per Phase 9F).

Trade-offs

Pros

Fixes a live outage with a small, easily reasoned-about change - one
`max()`, one setting, no new dependency, no migration. The startup
projection makes the exact failure mode of this bug (and the earlier
news-ingestion one) structurally visible going forward rather than
requiring an operator to notice stale data hours after the fact.

Cons

The floor is a hand-picked starting point (300s), not empirically
calibrated - same caveat every threshold decision in this project
carries. The one-active-symbol operating constraint is a real
limitation of the current Twelve Data free tier, not something this
phase resolves - it makes the constraint visible and enforced by
arithmetic rather than fixing the underlying capacity problem, which is
the market-data provider migration's job, not this one's.

Future Review

Revisit the 300s floor once real usage patterns exist. Revisit the
one-active-symbol constraint once a higher-capacity provider is live
(separately gated, currently blocked on a licensing question - see the
market-data provider migration spec). Consider surfacing the same
projection on `GET /admin/system` alongside Phase 9G's ingestion health
if an operator-facing view becomes valuable beyond the startup log -
explicitly deferred this phase to keep the change minimal.

---

# ADR-141

Title

Scan a Candle Range, Not a Single Latest Candle - Signal Outcomes Were
Detected Hours Late or Missed Entirely

Status

Accepted

Context

Reported from production (2026-09-08): XAUUSD H1 signal cards visibly
showed price having already reached Take Profit or Stop Loss on the
chart, while the card itself stayed `triggered`, only flipping to
`successful`/`stopped out` a day later. Signals also arrived less often
than the hourly cadence implied.

`workers/signal_monitoring_tasks.py` evaluated
`PriceCandleRepository.get_latest(asset_id, M1)` - exactly one candle -
on each 60-second tick, for both `entry_touched` (ACTIVE) and
`evaluate_signal_outcome` (TRIGGERED). But M1 candles are ingested only
every `market_data_min_collection_interval_seconds` (300s, ADR-140).
Each collection backfills five minutes of candles via `outputsize=5000`
+ upsert, so the database held every M1 candle - the monitor simply
looked at the newest one and discarded the other four.

Consequences, all observed:

1. Roughly 80% of ingested price action was never examined for
   entry/SL/TP.
2. A wick that touched a level and retraced within the unexamined
   window was missed **permanently** - the monitor never looked
   backward. Resolution then waited until some future *latest* candle
   happened to sit beyond the level, routinely hours or a day.
3. `triggered_at`/`closed_at` recorded `datetime.now(UTC)` - the tick
   that noticed - so every stored timestamp was wrong by the full
   detection lag, and `signal_triggered_ttl_hours` was mis-anchored.
4. Four of every five ticks re-evaluated an identical candle.
5. Signal *generation* slowed as a side effect: `signal_tasks.py`'s
   `_has_open_signal` dedup gate (ADR-125/137) skips an asset while a
   signal is unresolved, so late resolution suppressed new signals.

This also silently starved the trade-outcome dataset that docs/15's
historical calibration has been deferred on since Phase 4D - outcomes
were not merely late, a subset was simply never recorded.

Decision

Scan the range of unexamined M1 candles, oldest-first, instead of one
latest candle.

- `signal_monitoring_service` gains two pure functions alongside the
  existing single-candle ones (which `execution/reconciliation_service`
  still uses): `scan_for_trigger` returns the first candle to touch
  entry plus any same-candle outcome; `scan_for_outcome` returns the
  first candle to breach SL/TP. Oldest-first ordering is load-bearing -
  the *first* touch is the fill, as a limit order would behave.
- `signals.last_monitored_at` (new nullable column, migration
  `b2c7e4a91f3d`, `batch_alter_table` per BACKLOG §26) is the watermark
  bounding each scan. `NULL` means "never scanned" and falls back to
  `triggered_at`/`created_at`, so the first post-deploy run
  retroactively resolves the backlog of missed signals at their true
  prices and true timestamps.
- `triggered_at`/`closed_at` are now the resolving **candle's**
  timestamp, not `now`.
- A fill and its resolution occurring on different candles inside one
  scan are both applied in that tick, and both Telegram messages are
  sent - both events genuinely happened and per-tick monitoring would
  have reported both. ADR-137 §3.3's "outcome message only" rule is
  specific to the same-candle gap/spike case and is preserved.
- The scan is deliberately unbounded (no `list_range` `limit`):
  `limit` keeps the most *recent* candles in a range, which would skip
  exactly the oldest candles a first-ever scan needs. The range is
  self-limiting after one tick once the watermark advances.

Separately, `market_data_collection_interval_overrides` (empty by
default) allows a per-timeframe interval, overriding both the
timeframe's own duration and ADR-140's floor.

Consequences

Detection becomes correct rather than probabilistic; latency is now
bounded by ingest cadence (currently ≤5 minutes) instead of unbounded.
Stored timestamps become accurate, which is a precondition for any
future calibration work. The generation gate unblocks at the right
time, restoring the intended hourly cadence.

Rejected: lowering ADR-140's 300s floor globally, which was the
operator's initial request. At Twelve Data's 800/day cap, with all
other timeframes on the floor, M1 cannot go below ~256s - a 240s floor
projects 823 requests/day/asset and reintroduces the exact 2026-08-07
outage ADR-140 exists to prevent. A 15% latency gain is not worth
sitting on the cap, and the range scan fixes accuracy regardless of
cadence.

Recommended (not defaulted) override:
`{"M1": 150, "M5": 1800, "M15": 1800, "M30": 1800}` - projects 751.18
requests/day/asset, **identical to today's usage**, while halving M1
staleness. The daily budget was being spent largely on M5/M15 polling
that the price-monitoring path does not use. Left as opt-in config
rather than a new default because slowing M5/M15 degrades
multi-timeframe analysis (ADR-030), which is an operator trade-off, not
an engineering one. `log_quota_projection` (ADR-140) still warns at
startup if an override exceeds a provider cap, and a test pins the
recommended combination under 800/day.

Future Review

The ≤5-minute floor on detection latency is a provider-capacity
consequence, not a design choice - revisit when the market-data
provider migration lands. Tick-level or broker-streamed prices would
remove candle granularity from outcome detection entirely, but that is
a new data path needing its own ADR. Now that outcomes accumulate
correctly, revisit ADR-137's touch rule, `signal_ttl_hours`, and
`signal_triggered_ttl_hours` against real data - they remain
hand-picked.

---

# ADR-142

Title

Remove the Signal Statistics and Broker Orders Admin Pages - Frontend
Only, Backend Endpoints Retained

Status

Accepted

Context

Phase 7D-D (ADR-131) shipped `/admin/signal-statistics`, and the EA Bot
spec §3F shipped `/admin/orders`. Both were operator-requested for
removal (2026-09-08) as sidebar clutter.

`/admin/signal-statistics` is largely redundant: `GET /admin/signals`
returns the same rows the existing `/signals` page already renders, and
`GET /admin/analytics` contributed only a daily-active-users tile and a
plain-CSS BUY/SELL proportion bar.

`/admin/orders` was not redundant - it was the only UI over
`GET /admin/orders`, i.e. the only view of real broker fills, tickets
and positions. This was raised with the operator explicitly, twice, and
removal was reaffirmed.

Decision

Delete the frontend surface only:

- `app/(protected)/admin/{orders,signal-statistics}/page.tsx`
- `features/admin/components/{admin-order-table,admin-signal-table,
  signal-type-distribution-bar}.tsx`
- `hooks/use-admin-{orders,signals,analytics}.ts`
- `listAdminSignals`/`listAdminOrders`/`getAdminAnalytics` and their
  param types in `services/admin.ts`
- the two `NAV_GROUPS` entries and their now-unused lucide icons

`StatCard` is explicitly **kept** - it is shared with the Admin
Dashboard and System Health pages and is not part of this removal.

`GET /admin/signals`, `GET /admin/analytics` and `GET /admin/orders`
are **retained** on the backend, with their tests. Removing a
documented, tested API surface is a larger decision than deleting a
page, and the data behind `/admin/orders` in particular stays
operationally relevant the moment `execution_enabled` is turned on.

Consequences

Three backend endpoints now have no frontend caller. They remain
covered by backend tests and present in the OpenAPI schema, so they are
callable directly (curl, the API Explorer page) if an operator needs
the data.

**There is no UI view of EA Bot trade execution any more.** With
`execution_enabled=true`, broker orders would be observable only via
the API or direct SQL. This is the accepted cost of the removal, not an
oversight - if live execution becomes routine, rebuilding a view over
`GET /admin/orders` is the obvious first ask, and `admin-order-table.tsx`
is recoverable from this commit's parent.

ADR-131 (`SignalTypeDistributionBar`, "no chart library added") is
superseded in effect: the component it describes no longer exists. Its
underlying reasoning - do not add a charting dependency for one bar -
still stands should the page ever return.

Future Review

Revisit if live trade execution is enabled for real, or if an operator
needs signal-wide statistics that the per-user `/signals` page cannot
express.

---

# ADR-143

Title

Remove the AI Chat Assistant Entirely - Frontend, Backend and
Persistence (supersedes Phase 6C / ADR-092 through ADR-098)

Status

Accepted

Context

Phase 6C (docs/52) shipped the AI Chat Assistant: `AIChatEngine`, the
`conversations`/`messages` tables, `POST/GET/DELETE /chat/*`, and a
two-page frontend.

Production usage after roughly four weeks live: **4 conversations, 18
messages, across 6 users, last touched 2026-08-12** - 27 days before
this decision. Effectively abandoned.

It is also the only removable surface that costs money per use: every
message is a metered OpenAI call, which is why ADR-127's per-user quota
(`ai_chat_quota_limit`, 30/hour) exists at all.

Critically, it feeds nothing. ADR-093/094 established that `AIChatEngine`
introduces zero evidence/weighting/recommendation logic and never calls
`AIOrchestratorEngine.generate()`/`SignalEngine.generate()` - it only
reads already-persisted rows. Removing it therefore cannot affect signal
quality, unlike News/Economic Calendar (live `ContextBuilder` inputs) or
SMC/Market Regime (30% weight and confidence inputs respectively).

Decision

Remove the feature in full, including persistence - the operator chose
this over a frontend-only removal (which would have orphaned an entire
backend) and over keeping the tables.

Backend: `ai_chat_engine.py`, `services/ai_chat/`, `routes/ai_chat.py`,
`dependencies/ai_chat.py`, `schemas/ai_chat.py`, `Conversation`/`Message`
models, `ConversationStatus`/`MessageRole` enums, both repositories,
their router registration, model/enum re-exports, `ai_chat_quota_limit`/
`ai_chat_quota_window_seconds`, and four test modules.

`AIProvider` Protocol: `generate_chat_reply()`, `AIChatRequest`,
`AIChatResponse` and `ChatTurn` are removed from `providers/base.py` and
from the mock and OpenAI implementations - with the only caller gone,
keeping a conversational method on the interface would misrepresent what
the provider abstraction is for. ADR-092's extension of that Protocol is
thereby reverted. `OpenAIProvider._post_chat_completion` stays: that is
OpenAI's HTTP endpoint name, used by `generate()` too, not this feature.

Persistence: migration `c8f31d7b40a2` drops `messages` then
`conversations`, and explicitly drops the `message_role` and
`conversation_status` Postgres enum types - `sa.Enum` inside
`create_table` auto-creates a type that `drop_table` does not remove,
which migration 72e726c08dd8's own downgrade overlooked.

Frontend: both pages, `features/ai-chat/`, five hooks,
`services/ai-chat.ts`, the AI Chat type block, and the nav entry.

Consequences

**Irreversible for data.** The 4 conversations and 18 messages are
destroyed. They were exported first, in both custom and plain-SQL form,
to `~/deploy_backups/ai_chat_tables_<timestamp>.{dump,sql}` and copied
off the server before the migration ran. `downgrade()` recreates the
empty schema only - it cannot restore rows.

Backend test count drops 1142 -> 1104. No remaining module imports
anything removed here; `ruff`, `mypy` and the frontend build/typecheck/
lint are clean.

Telegram is unaffected despite name overlap:
`services/telegram/conversation_state.py` is Redis-backed throwaway UI
state for the "Show Chart" button, and `message_sections.py` formats
outbound bot messages. Neither touches the dropped tables - verified
before dropping.

docs/52 is retained as the historical record of what was built, marked
superseded rather than deleted.

Future Review

If conversational analysis is ever wanted again, this ADR plus docs/52
describe the whole prior design. Rebuild deliberately, with a view on
LLM cost per message - low usage against a metered per-message cost was
the reason for removal, not any defect in the implementation.

---

# ADR-144

Title

Admin API Usage Page: Fold the Existing Prometheus Counters into JSON -
a Snapshot, Explicitly Not a Time Series

Status

Accepted

Context

`/admin/api-usage` had been an `AdminComingSoon` placeholder since Phase
8D, whose copy read: *"No request-metrics infrastructure exists in this
project yet (BACKLOG.md §3). ADR-124 proposes a labeled AI-analysis/
signal-count proxy as a future step."*

That stopped being true in Phase 9D. ADR-136 built exactly this
infrastructure - `prometheus_client`, `middleware/metrics.py`,
`GET /metrics` - and BACKLOG §3 recorded "surfacing these metrics in the
Admin UI" as an explicit, deliberate follow-up. The follow-up was never
scheduled, and the page went on telling operators the data did not exist
for roughly a month while it was being collected.

ADR-124's count-proxy suggestion is also moot: it was a workaround
*because* no telemetry existed.

Decision

Build the page over the metrics already collected.

`app/services/api_usage_service.py` reads the in-process
`prometheus_client` registry directly and folds it into a snapshot -
totals, per-status-class counts, and per-`(method, route template)` rows
with request count, error count/rate, mean latency and an approximate
p95. `GET /admin/api-usage` (`require_admin`) returns it as JSON.

Reading the registry rather than scraping `GET /metrics` over HTTP and
parsing the text exposition: same process, same numbers, no self-call,
and no need to hand the API its own `METRICS_AUTH_TOKEN`. `/metrics`
remains the machine surface for a real scraper (gated by
`require_metrics_token`); this is the human one (gated by the normal
admin session). Both read one registry, so they cannot disagree.

Errors are 4xx **and** 5xx: a 401 storm and a 500 storm are both things
an operator wants to see. p95 reports the upper bound of the containing
histogram bucket without intra-bucket interpolation - a conservative
over-estimate rather than false precision - and is `None` when the
percentile falls in the `+Inf` bucket. Mean and p95 are independently
nullable: a just-restarted process has counts but no observations.

The `"unmatched"` bucket (ADR-136's cardinality guard for unrouted
paths) is surfaced as its own row rather than filtered out - a growing
count there means something is probing the API.

No chart library, per ADR-131. The status-class breakdown is a
plain-CSS proportion bar (`StatusClassBar`), re-treading the ground of
the `SignalTypeDistributionBar` deleted in ADR-142 - that component was
hardcoded to BUY/SELL and not reusable, but its reasoning holds.

Consequences

**This is a snapshot, not a dashboard.** Prometheus counters are
cumulative since process start; the time series lives in the scraping
*server*, and this project runs none. So there are no trend lines, no
rate-per-minute, and no day-over-day comparison, and every value resets
on restart or deploy. The page states this in body copy rather than
letting a reader assume otherwise, and the API docstrings say it twice
more. Real history means Prometheus + Grafana - a poor fit for the
911MB production box (BACKLOG §10) and its own decision.

Production runs `uvicorn --workers 1`, so there is a single registry and
the numbers are internally consistent. **If the worker count is ever
raised, this page silently becomes wrong** - each worker would hold its
own registry and a request would hit one at random. That is the standard
multi-process Prometheus problem, and it would need a shared registry or
a pushgateway (the same blocker ADR-136 already recorded for Celery
metrics).

Future Review

Revisit if `--workers` is raised above 1, or if trend data becomes
genuinely necessary - at which point the answer is a scraper, not a
richer version of this page.

---

# ADR-145

Title

Candidate Setup Entry Is the Real Traded Price, Not a Support/Resistance
Midpoint (corrects ADR-080)

Status

Accepted

Context

Reported from production (2026-09-09): a SELL signal on XAUUSD showed
`active` while price had already passed its take-profit level, and no
outcome alert was sent. The alerting was correct - the order never
filled, so there was no fill to report - but investigating why it never
filled exposed a defect in every signal this project has produced.

`candidate_setup_builder.build` (ADR-080) derived its entry from a
helper named `_latest_close`, whose docstring claimed the
support/resistance midpoint "approximates" the latest close:

    return (support.price + resistance.price) / 2

It does not approximate it. The midpoint of a range equals the price
only when price happens to sit mid-range.

The failure is systematic, not random, and the mechanism is the reason
it went unnoticed: a candidate is built **only** when Market Regime
reports an unambiguous trend (`_direction_for` returns `None` for
SIDEWAYS). In a trend, price sits near a range *extreme*. So the very
precondition for generating a signal guarantees the midpoint is far from
price - and in a downtrend the midpoint sits *above* price, producing a
SELL entry above market that fills only on a rally.

Measured against production, 14 days:

- **10 of 14 entries were on the unfillable side of the market**, gaps
  from 0.91 to 45.65 points.
- **4 of 14 never filled at all**, and those four had the largest gaps
  (+45.65, +27.45, -40.40, +15.32).
- The reported case: market 4369.30, entry 4384.62 - 15.32 points above.
  Price fell to the take-profit without ever touching entry.

Every other level derives from `entry_price`, so a wrong entry also
moved the stop, the target, and the *real* (as opposed to nominal)
risk/reward of every signal. The nominal 1:2 was always honest relative
to the entry; the entry was not honest relative to the market.

Each unfilled signal also consumed an OpenAI call and then held
`signal_tasks._has_open_signal`'s dedup gate for a full
`signal_ttl_hours` (24h), suppressing new generation for that
asset/timeframe - four dead days of signal generation in two weeks.

Decision

`build()` takes `latest_close: Decimal | None` from its caller and uses
it verbatim as `entry_price`. `_latest_close` is deleted.

`ContextBuilder` gains `price_candle_repository` and reads
`get_latest(asset.id, timeframe).close` - the **signal's own
timeframe**, not M1: the setup is a call on that timeframe's structure,
so its entry is that timeframe's most recent close. (Signal *monitoring*
uses M1 as a live-price proxy, ADR-137/141 - a different job with
different requirements.) Every other candle consumer in this graph
(`StrategyEngine`, `RiskManagementEngine`) already receives the same
repository, so this is composition, not a new data path.

No price means **no candidate**, hence WAIT (ADR-011) - deliberately not
falling back to the old midpoint. A silent fallback to a known-wrong
entry is worse than declining to recommend. Near-unreachable in
practice: `confidence.technical` only exists if the candles this price
comes from were present.

Stop-loss and take-profit logic is untouched. Note that the stop stays
pinned to structural support/resistance whenever that sits further from
entry than the ATR stop (`_more_conservative_*_stop` picks the further
of the two) - so the stop does not move with entry, but the risk
*distance* does, and the target with it.

Consequences

Entries now sit at the market, so signals fill essentially immediately
rather than waiting on a retrace that may never come. This should raise
the fill rate well above the observed 10/14 and largely stop unfillable
signals squatting on the dedup gate.

**This changes what every future signal recommends** - entry, stop,
target and effective risk/reward all shift. Historical signals were
generated under the old logic and are not comparable; combined with
ADR-141's finding that pre-2026-09-08 outcomes are unreliable, the
usable calibration dataset now starts from this deploy.

An entry at the latest close is effectively a market order. This
supersedes ADR-080's implicit intent that entry be a *derived* level,
but it restores the intent its own naming and docstring stated. Whether
the project instead wants a deliberate limit entry - a level better than
market, accepting that some signals never fill in exchange for a better
average price - is a genuine trading-strategy decision that was never
actually made, only backed into by a buggy helper. It is explicitly left
open here rather than silently settled.

Future Review

Revisit if fill rate is now ~100% but average entry quality is visibly
worse than a limit strategy would give - at which point the limit-entry
question above needs deciding on its own terms, with real outcome data
from after this deploy.

---

# ADR-146

Title

Inbound TradingView Webhook: Record and Notify, Never Trade - a Separate
Table, Not a Signal

Status

**Superseded by ADR-154 (2026-09-10)** - the feature is removed. It was
never enabled: `TRADINGVIEW_WEBHOOK_SECRET` was never set in production,
so the route fail-closed to 404 for its entire life and the table ended
with zero rows. The reasoning below still stands should an inbound
webhook ever be reintroduced.

Context

`pinescript/` ships two Pine v6 indicators whose `alertcondition()`s emit
a JSON webhook payload, but nothing in `backend/app/api` has ever
accepted one - the scripts' own README says so. The operator asked for
the receiving end.

Two facts shaped the design more than anything else:

1. **The payload has no stop and no target.** It carries
   `symbol, exchange, timeframe, direction, score, entry, time, source`.
2. **A `Signal` cannot represent it.** `signals.analysis_id` is NOT NULL
   with an FK to `ai_analysis`, and `stop_loss`/`take_profit` are
   required. Storing an alert there would mean fabricating an
   `ai_analysis` row - inventing AI provenance for something produced by
   an external indicator.

The Pine README is also explicit that these scripts are a technical-only
heuristic whose output will *not* agree with `AIOrchestratorEngine`. So
this is a second, weaker signal source arriving in the same Telegram
chat as the first.

Decision

**A separate `tradingview_alerts` table** (migration `d5a2f61c983b`),
not a `Signal`. Columns stay deliberately loose - plain strings, nullable
numerics, TradingView's own interval string kept verbatim rather than
mapped onto `Timeframe` - because every value is attacker-influenced and
a third party editing their alert template must never be able to fail an
enum lookup and wedge the ingest path. The full body is retained in
`raw_payload` as the forensic record. No unique constraint: TradingView
re-fires alerts, and the fact that a duplicate arrived is itself
information.

**`POST /webhooks/tradingview/{token}`**, authenticated by a shared
secret in the **URL path**. TradingView's alert UI allows a URL and a
JSON body but *not* request headers, so `Authorization`/`X-Signature` -
what every other authenticated surface here uses - are unavailable. The
URL is the lesser evil; a body-embedded secret would be duplicated into
every alert template and displayed next to the data it protects. The
token is compared with `hmac.compare_digest`.

**Fail-closed, mirroring `require_metrics_token` (ADR-136).** An unset
`tradingview_webhook_secret` (the default) means the webhook was never
deliberately enabled: the route returns 404, not 403 and not an empty
200. A wrong token returns the identical 404. Nothing distinguishes "not
configured" from "wrong secret" from "no such route".

**Recorded and notified, never executed.** An accepted alert is stored
and forwarded to Telegram. It does not create a `Signal`, never reaches
`OrderExecutionService`, and cannot place a broker order. There is
deliberately no endpoint to replay an alert into the signal pipeline -
that route would quietly join two sources this ADR keeps apart. The
operator chose "store + send to Telegram" over the execution-capable
option after the trade-off was put to them.

The Telegram message is headed TRADINGVIEW ALERT, not BUY/SELL, and
states in words that it is an external indicator with no stop or target
and that nothing was traded. That labelling is load-bearing: the same
chat now carries two sources of differing provenance and reliability.

Store first, then enqueue delivery. If the enqueue came first and the
commit then failed, TradingView would be told the alert was accepted
while nothing was kept. Delivery failure never fails the response -
TradingView retries on a non-2xx and would duplicate an alert already
held. `delivered_at` is stamped only when at least one chat actually
received the message; zero linked accounts means nothing was delivered,
and a timestamp there would misrepresent it.

Per-IP rate limited like the other public routers (ADR-132's Phase 9A
work), and `GET /admin/tradingview-alerts` (`require_admin`) is the
read side, with a frontend page that says on screen what these are not.

Consequences

This is the **only unauthenticated-by-session surface in the project
that writes to the database**. A URL token is bearer authentication:
anyone who obtains the URL can post alerts. It lives in TradingView's
stored alert config and may appear in reverse-proxy access logs.
Rotation means changing config and re-pointing every alert; there is no
revocation list and no second factor. Accepted as the standard
TradingView pattern with its limits stated rather than assumed away -
and bounded by the fact that the worst an attacker with the URL achieves
is a false Telegram notification and a junk row, never a trade.

Telegram now carries two signal sources. The labelling is what keeps
them distinguishable; anyone changing that message format should treat
the "external indicator / no stop / nothing traded" line as part of the
contract, not decoration.

Future Review

Revisit if the Pine heuristic is ever validated well enough to justify
creating real signals - which would need `analysis_id` nullable or a
synthetic analysis row, both of which change what a "signal" means here
and would affect the monitoring, dedup and statistics paths. Revisit the
auth mechanism if TradingView ever supports custom headers, which would
allow a proper HMAC signature over the body.

---

# ADR-147

Title

Record and Display Which Strategy Produced Each Signal

Status

Accepted

Context

Operator request: a delivered signal should say which strategy was used
to analyse it. The immediate motivation is BBMA (docs/61) - once a
seventh strategy exists, a reader needs to know whether a given call
came from it or from one of the six that already exist.

`StrategyEngine` (Phase 5D, ADR-069..076) has ranked a `primary_strategy`
for every analysis since it was built - one of `trend_following`, `smc`,
`breakout`, `pullback`, `mean_reversion`, `scalping`. `ContextBuilder`
computes it, `AIOrchestratorEngine` reads the surrounding context, and
then the value is **discarded**: it is not on `AIAnalysisResult`, not on
`signals`, not in the API, not in the UI, and not in Telegram. The
information a signal needs in order to explain itself was already being
produced and thrown away.

Decision

Carry `primary_strategy` through to the signal and surface it.

- `AIAnalysisResult.strategy: StrategyName | None` - populated from
  `context.strategy.primary_strategy`, which the engine already holds.
- `signals.strategy` (migration `e91b47c26fa8`), a nullable
  **`String(32)`, deliberately not a native enum**: BBMA is planned as a
  seventh strategy and adding one must not require an enum migration.
  This diverges from the `SignalType`/`SignalStatus` precedent on the
  same table, and does so on purpose.
- Surfaced in `SignalResponse`, on the signal card as an outline badge,
  on the signal detail panel, and in the Telegram message as
  `🧭 Strategy`.

`None` is preserved end to end rather than defaulted. An analysis where
every strategy was rejected genuinely has none, and every signal created
before this migration has none. Telegram renders "Not Available",
matching how Recommended Position and Max Drawdown Risk already report
absence; the card omits the badge entirely (a badge reading "Unknown" on
every historical signal is noise, not information); the detail panel says
"Not recorded".

Consequences

A signal now states its own provenance. When BBMA lands as a seventh
`StrategyName`, the note reads "Bbma" with no further work in the
delivery path.

Scope is deliberately the **signal**, not the analysis: the operator
asked about delivered signals. `ai_analysis` still does not store the
strategy, so the AI Analysis page cannot show it - a reasonable
follow-up, not done here.

`test_render_risk_management_handles_missing_values` asserted a bare
count of "Not Available" occurrences and broke when a third degradable
field appeared. Rewritten to assert *which* fields degrade - the count
form silently accepted the wrong field going missing, so this was a weak
test independent of this change.

Future Review

Revisit if `ai_analysis` should carry the strategy too, and if the
`String` vs native-enum split on `signals` becomes confusing once the
strategy set stops changing.

---

# ADR-148

Title

BBMA as an Eighth Strategy, With Four Invented Constants the Source
Material Does Not Define

Status

Accepted

Context

The operator supplied four BBMA documents (recorded in docs/61) and asked
for the strategy to be added to the project. BBMA is deterministic -
every term is defined by where price and moving averages sit relative to
Bollinger Bands - which makes it the kind of reproducible logic
`AIOrchestratorEngine` cannot provide, and the kind ADR-085 explicitly
left the door open for.

Three decisions were put to the operator and answered:

1. **Role** - BBMA becomes another `StrategyName` inside `StrategyEngine`
   rather than a parallel engine or a replacement for the AI. The AI
   still makes the final BUY/SELL call; BBMA competes for
   `primary_strategy`, which ADR-147 now records on every signal.
2. **Thresholds** - the operator asked for proposed values to approve
   rather than supplying their own.
3. **Timeframes** - the Intraday set (H4/H1/M15, docs/61 §5).

Decision

`app/services/bbma/` - pure detection over an `OHLCVSeries`, no IO,
mirroring `technical_analysis/`'s analyzer shape:

- `indicators.py` - **series-valued** Bollinger/EMA and the linear
  weighted MA. The existing `app/indicators/` functions return only the
  latest value, which is useless for BBMA: it must look back to find an
  Extreme, then its reverse candle, then its retest. `bollinger_series`
  deliberately reuses the same `sma`/`population_stdev` as
  `volatility.bollinger_bands` so the two can never disagree about where
  a band sits, and a test pins that equality.
- `detector.py` - a single forward pass that enforces BBMA's ordering law
  (docs/61 §4) rather than three independent scans.

`StrategyName.BBMA` is declared **last**. Declaration order is the
ranking tie-break (ADR-076), so inserting it anywhere earlier would have
silently changed which strategy already wins an exact tie - it was
initially placed before `SWING_TRADING` and moved.

`StrategyEvidenceBundle` gains `bbma`, and `StrategyEngine` runs
detection over 200 recent candles (Bollinger warm-up plus room for a full
Extreme -> reverse -> retest sequence). `None` on no candles, matching how
`technical`/`smc`/`market_regime` already degrade.

**The four invented constants**, all approved by the operator:

| Constant | Value | Reason |
|---|---|---|
| `REVERSE_SEARCH_BARS` | 5 | The manual has the reverse follow the Extreme closely |
| `REVERSE_MIN_BODY_RATIO` | 0.30 | Below roughly a third, the candle is indecision, not rejection |
| `RETEST_SEARCH_BARS` | 10 | Price may wander before returning to test the level |
| `RETEST_TOLERANCE_ATR_MULTIPLE` | 0.10 | Exact touches are rare; a fixed pip value cannot serve XAUUSD and EURUSD alike |

Plus `BB_EXPANSION_MIN_RATIO` (0.05) for the expanding-vs-flat
distinction, and `_MAX_SETUP_AGE_BARS` (3) for setup staleness - also
invented, also undefined in the source.

These exist **only because the source material defines "CS Reverse" and
"CS Retest" in prose** ("a candle that stops the move", "price returns to
test the highest volume") with no ratio, tolerance or window anywhere
across four documents (docs/61 §7.3). They stand exactly as
ADR-028/030/035's constants do: uncalibrated starting points, not
validated parameters.

Everything else is taken from the source and invented nothing: the
reverse must close **back inside** the band; the marked level is the
reverse candle's **body**, not its wick ("mark the highest body"); a
retest must close back on the setup's side, since a close *through* the
level is the setup failing; entry sits at the MA5/10 band, never at the
marked level; MHV is only valid after an Extreme.

Two further source ambiguities were resolved in the English manual's
favour, as docs/61 §7.1/§7.4 recommended: **MA10L applies to Low** (both
Khmer decks say "High" beside a line named "Low"), and **Extreme = MA5
leaves the BB** rather than the deck's "3 candles break", which is not
reproducible as written.

Consequences

BBMA is detected, scored and can win `primary_strategy` - at which point
ADR-147 makes every signal and Telegram message say so. Adding it did not
change any existing strategy's behaviour: the enum position is last, and
`StrategyEvidenceBundle.bbma` defaults to `None` in the shared test
helper, so BBMA simply scores 0/4 without evidence.

**BBMA is not validated.** The source material contains no win rate,
sample size or drawdown; this project has no backtesting; and the six
constants above are guesses. BBMA winning `primary_strategy` means it
scored highest under `StrategyEngine`'s existing weighting - not that it
is correct.

Only the **Extreme** setup is detected. MHV and Re-entry exist in
`BBMASetupKind` and in the requirements checklist, but the detector does
not yet produce them - `detect` finds Extreme sequences only. Multi-
timeframe (TF1/TF2/TF3) is not implemented either: BBMA currently reads
one timeframe, the one being evaluated.

Future Review

Revisit every constant once real BBMA outcomes exist. Implement MHV and
Re-entry detection, then the three-timeframe combination, before
treating BBMA as a complete implementation of docs/61.

# ADR-149

Title

Record the Provider's Reported Token Usage on Every AI Analysis

Status

Accepted

Context

The operator asked which AI API to analyse signals with - Claude or
ChatGPT. That question cannot be answered here, because **nothing in
this project has ever measured what an analysis costs.** `ai_analysis`
stored `latency_ms` and nothing else about the call; the provider's
`usage` block was parsed away and discarded. Cost per signal, cost per
day, and the price of switching models were all unknowable, so any
model comparison would have been argued from list prices and guessed
token counts rather than from this system's own traffic.

Decision

`AIGenerationResponse` carries nullable `input_tokens`/`output_tokens`,
`OpenAIProvider` fills them from `body["usage"]`, and
`AIOrchestratorEngine` persists them on the `ai_analysis` row
(migration `f3d81a05c74e`).

**The numbers are the provider's own, or they are absent.** `None` means
"not reported" and is never replaced by an estimate - not by a
tokeniser, not by a character-count heuristic, not by zero. A guessed
number in the same column as a billed one makes every total built on
that column untrustworthy, and cost visibility that cannot be trusted is
worse than none. `_as_int` in `openai_provider` enforces this: anything
that is not an `int` on the wire becomes `None`, and a malformed `usage`
block never costs us the narration itself.

The deterministic fallback path records no usage either, because no LLM
call succeeded - `ai_available=False` with two nulls is the honest
record of an analysis that was narrated locally.

`_narrate` returns a private `_Narration` dataclass instead of the
four-tuple it had. Six positional values at one call site is where a
tuple stops being readable.

Consequences

Cost is now answerable from the database: spend per analysis, per day,
per model, and per timeframe are all `SELECT`s over `ai_analysis`. That
is the precondition for the operator's actual question - once a few
days of usage have accumulated, a Claude-vs-GPT comparison can be made
against this system's real prompt sizes rather than against list prices.

The column is **nullable and not back-filled**. Every analysis before
this deploy has no usage, and inventing one would defeat the purpose.
Cost queries must therefore be scoped to rows where the counts are not
null, and a total over all history will understate spend.

Nothing surfaces this in the UI yet. `MockAIProvider` gained the same
two optional fields so tests can state what a provider "reported"
without a real call.

Future Review

If a second provider is added, its `usage` shape must be mapped in its
own adapter - the engine sees only the two integers and must stay
provider-agnostic (ADR-081). Surfacing cost on the Admin API Usage page
(ADR-144) is the obvious next step once real data exists.

# ADR-150

Title

Replace Finnhub With ForexFactory as the Economic Calendar Source, and
Teach the Classifiers Its Naming

Status

Accepted

Context

`economic_events` has **zero rows and always has.** Finnhub returns
`403 You don't have access to this resource` on
`/api/v1/calendar/economic` - the economic calendar is not on its free
tier - and `economic_calendar.ingest` had been fetching, failing, and
raising `AllEconomicCalendarProvidersFailedError` every 15 minutes since
deploy. `ECONOMIC_CALENDAR_PROVIDERS=finnhub` alone, so there was no
fallback.

The consequence is worse than a missing page: economic evidence carries
weight in every signal, and `economic_filter` - the thing that is
supposed to refuse a trade in the window around an FOMC or CPI release -
has never had an event to see. Finnhub's paid tier is ~$3,500/month,
which this project will not pay.

Decision

`ForexFactoryProvider` reads ForexFactory's public weekly JSON feed
(`nfs.faireconomy.media/ff_calendar_thisweek.json`). No API key, no
signup. Verified live before writing: 200, 80 events, including the ECB
Main Refinancing Rate and US CPI. Selected by the operator over paying
for a vendor.

`EconomicCalendarProvider` is a Protocol, so this is one new file plus a
factory entry - no engine, pipeline or model change.

**Two limits are real and are declared rather than papered over.** Only
the current-week file exists (`nextweek`/`lastweek`/`thismonth` all
404), so coverage is a rolling ~7 days and `capabilities()` says 7, not
Finnhub's 30 - the pipeline still requests 7 back / 30 forward and
simply gets the intersection. And the feed carries no `actual` values at
all, so `surprise_calculator` has nothing to work with for these rows.
The risk filter reads only importance and release time, so gating is
unaffected; surprise-based evidence is not available from this source.

The feed's own `impact` field is **discarded**. Importance is this
project's decision, derived from the event name by `importance_scorer`
(ADR-059); letting a third party set it would put them in charge of when
we refuse to trade.

**The classifiers had to be extended, and this is the load-bearing half
of the change.** The keyword lists were written against Finnhub's
naming. ForexFactory names the same releases differently: the Fed
decision is "Federal Funds Rate", the ECB's is "Main Refinancing Rate",
NFP is "Non-Farm Employment Change", jobless claims are "Unemployment
Claims". Scored against a real week of the live feed, every one of those
fell through to `OTHER` and therefore to `LOW`. A calendar full of
LOW-scored rate decisions is worse than an empty one: it looks like the
filter is working. After the change, every event ForexFactory marks High
scores HIGH or CRITICAL, checked against that same real week.

`"non-farm employment change"` is deliberately the full phrase. The
bare `"employment change"` was tried first and **reverted within an hour
of deploy**: it matched "ADP Weekly Employment Change", a weekly series
the feed itself marks Low, and CRITICAL inside a risk window is a *hard
reject* - so a minor weekly release would have blocked every USD signal
for 30 minutes, every week. The full phrase still catches "ADP Non-Farm
Employment Change", the monthly NFP forecast, and that one is kept on
purpose: it costs one window a month, against trading into the real NFP.

This is the general hazard of deriving importance from names, and it
only became visible once real rows existed.

Consequences

The calendar fills, and `economic_filter` starts blocking around real
releases for the first time. That is a **behaviour change in signal
generation**: trades that would previously have been issued in the hour
around CPI will now be filtered. This is the intended behaviour and the
reason the 15% economic weight exists, but it is not a no-op.

The dependency is a free, unversioned, unofficial endpoint with no
stability guarantee. A shape change surfaces as zero parsed events
rather than an error, since malformed rows are skipped individually so
one bad row cannot cost a whole run. `economic_events` staying at zero
after this deploy is the signal that the feed changed.

Finnhub remains registered and configurable; nothing about it was
removed. If a calendar plan is ever bought, switching back is a config
value.

Future Review

Watch the row count for a week after deploy - the honest test of a
scraped feed is whether it keeps working. Revisit if a paid provider is
ever justified: actuals and a longer horizon would restore surprise
analysis, which this source cannot support.

# ADR-151

Title

Server-Side Sorting and a Currency Filter for the Economic Calendar

Status

Accepted

Context

With the calendar finally holding real rows (ADR-150), the page became
usable enough to show what it was missing. The operator asked for
sorting and richer filtering, comparing it to ForexFactory's own
calendar.

Three concrete gaps:

1. **No sorting at all.** `find_paginated` hardcoded
   `release_time.asc()`, so the page always opened on the oldest event
   of the range and what already happened was buried behind everything
   upcoming.
2. **No currency filter in the UI** - though `GET /calendar` has
   accepted `currency` since Phase 5B. The filter existed; nothing
   exposed it.
3. **Unreadable figures.** `forecast`/`previous`/`actual` are
   `Numeric(20, 8)`, and the raw JSON reached the table verbatim: "0.8%"
   rendered as `0.80000000`, and a zero rendered as `0E-8` - Python's
   `Decimal` scientific notation, shown to the operator as-is.

Decision

**Sorting is server-side, not client-side.** `GET /calendar` takes
`sort=time_asc|time_desc`, threaded to `ORDER BY` in the same statement
as `LIMIT`/`OFFSET`. Sorting in the browser would reorder only the 25
rows already fetched, so page 1 of a "newest first" sort would show the
*oldest* 25 events rearranged among themselves - confidently wrong in a
way that looks right. A test pins exactly this.

**Only `release_time` is sortable.** It is the one column a calendar is
ordered by, and the only indexed one. An unrecognised `sort` value is a
422 rather than a silent fall back to ascending, which would show the
operator the opposite of what they asked for.

`time_asc` remains the default, so every existing caller is unaffected,
and the frontend keeps the default *out of the URL* so a plain
`/economic-calendar` link stays clean.

**The currency filter is hardcoded to the nine covered currencies**
rather than derived from the rows currently on screen - options that
change as you filter are a worse experience than a fixed list, and the
provider set is known and stable.

**`formatEconomicValue` trims trailing zeros and appends the unit**, so
the table shows `0.8%`, `205K`, `768B` - the figure as the release
prints it. The `unit` column was already populated and simply never
displayed.

Consequences

The calendar can be read both ways: soonest-first to see what is coming,
newest-first to review what just landed. Filtering by USD alone now
matches what actually drives XAUUSD, which is the only active asset.

The sort parameter is additive - no migration, no change to any existing
response shape, and `descending=False` keeps every internal caller
(`ContextBuilder`, the upcoming-events endpoint) on the old behaviour.

Sorting by importance or by currency is deliberately not offered.
Neither is indexed, and neither is a natural ordering for a calendar;
filtering covers the same need.

Future Review

If the events table grows past a few thousand rows per week, revisit
whether `release_time` needs a composite index with the filter columns.
At one week of data (~80 rows) it does not.

# ADR-152

Title

The Calendar's Analysis Button Names the Release It Was Clicked On

Status

Accepted

Context

The economic calendar's "Should I buy or sell XAUUSD?" button sent only
`symbol=XAUUSD` and `timeframe=h1`. The row it sat on was never passed.

`ContextBuilder` then assembles economic context from a fixed window -
2 hours back, 24 hours ahead - so a release further out than a day was
not in the model's context at all. Demonstrated on production: clicking
Thursday's CPI (two days away) returned an `economic` section reading
*"Upcoming economic events, including the ADP Weekly Employment Change
and the 10-year Bond Auction..."* - it never mentioned CPI, because CPI
was outside the window.

The button therefore answered a different question from the one its
label promises, and clicking it on four different CPI rows produced four
near-identical analyses.

Decision

`POST /analysis/ai/{symbol}` accepts an optional `event_id`, threaded
through `AIOrchestratorEngine.generate()` to
`ContextBuilder.build(..., focus_event_id)`, which resolves it via the
already-existing `EconomicCalendarEngine.get_by_id`.

**The focus event is deliberately kept OUT of `economic.events`.** That
list feeds the deterministic risk and confidence scoring, and injecting
a clicked row into it would let the calendar row you happen to click
move the risk score - a `MEDIUM` event present drops the economic score
from 10.0 to 7.0. Clicking a row must change *what the narration talks
about*, never *what was decided* (ADR-079). `AnalysisContext.focus_event`
is a separate field read only by `prompt_builder`, and a test asserts
the recommendation and confidence are identical with and without it.

The prompt line carries the full release - name, currency, importance,
how far away it is in plain words ("in 2 days"), and forecast against
previous - because the gap between forecast and previous is the entire
reason a release matters; a bare name gives the model nothing to reason
from. It closes by restating that the recommendation must not change.

An unknown `event_id` is ignored rather than raising a 404: a stale
calendar tab should still return an analysis.

Consequences

The button now does what its label says. The narration addresses the
release the reader asked about, including whether it lands near enough
to matter for the setup on that timeframe.

Every other caller is unaffected - `focus_event_id` defaults to `None`,
and the hourly signal worker passes nothing, so its prompt is
byte-identical to before. A test pins that.

Clicking still costs one real LLM call per click (~$0.0002, ADR-149) and
writes a new `ai_analysis` row. Clicks on different rows now produce
genuinely different narration rather than near-duplicates, which is the
point, but the deterministic half is identical across them.

**The chosen event is not persisted.** `ai_analysis` has no
`focus_event_id` column, so reopening an old analysis will not show
which release prompted it beyond what the reasoning text happens to say.
Adding a column was judged not worth a migration yet.

Future Review

If the button is ever extended past XAUUSD/H1, the symbol should come
from the event's own currency rather than staying hardcoded. Persisting
the focus event becomes worthwhile at the same time.

# ADR-153

Title

The Calendar's Analysis Answer Opens In Place, Not On Another Page

Status

Accepted

Context

"Should I buy or sell XAUUSD?" generated an analysis and then navigated
to `/ai-analysis/{id}`. With ADR-152 making the answer genuinely about
the clicked release, the navigation became the bottleneck: the reader is
scanning a week of releases, and being thrown onto a full analysis page
to read one paragraph - then having to navigate back to compare the next
one - made the shortcut slower than the thing it shortcuts.

Decision

The answer opens in a dialog on the calendar. `AnalyzeXauusdDialog`
shows the recommendation, confidence, risk, the entry/stop/target
levels, and the reasoning - leading with the `economic` section, because
that is the one addressing the release the reader clicked (ADR-152).

**The dialog is a summary, not a second copy of the analysis page.** It
carries the four things that answer the question asked and links out for
the chart, evidence lists and full reasoning. Rebuilding the page inside
a modal would mean two places to keep in step, and the reader who wants
that depth is one click away.

**It opens before the request resolves**, showing a skeleton for the
~4 seconds the LLM call takes. The alternative - leaving the reader on
an "Analyzing…" button with nothing else happening - reads as a hang. On
failure the dialog closes and the existing toast carries the reason: an
empty dialog explains nothing.

Consequences

Comparing several releases in one sitting is now open-read-close rather
than navigate-read-back, which is the actual workflow on a calendar
page.

Every field shown is deterministic and reused verbatim from the response
(ADR-078/079); the only model-written text is `reasoning`. When the LLM
failed, the recommendation still stands - it was never the model's - but
the prose is a deterministic template, so the dialog carries the
existing "Narration unavailable" badge rather than presenting a template
as analysis (ADR-081).

Each click still costs one real LLM call and writes an `ai_analysis`
row. The dialog does not change that, and deliberately does not cache:
"what does the system think right now" has a short shelf life, and a
silently stale answer would be worse than a slow fresh one.

Future Review

If the button is extended beyond XAUUSD/H1, the dialog needs a symbol in
its header - it currently states the pair as a constant.

# ADR-154

Title

Remove Two Admin Pages That Lead Nowhere: Admin Settings, and the
Never-Enabled TradingView Webhook

Status

Accepted

Context

`/admin/settings` had been a placeholder since Phase 8D, showing "Admin
settings not yet available - the underlying SystemSetting table already
exists, but no admin-facing CRUD endpoint has been built on top of it."

Investigating what it would take to finish it showed the premise was
wrong. `system_settings` is a real table with a repository, but in
production it holds **exactly one row**, and that row is not a setting:

    key: telegram_last_update_id    value: 90754547

That is the Telegram bot's polling cursor - internal bookkeeping written
by the beat task so it does not re-read the same messages. It is the
only thing that has ever used the table. Outside its own definition,
`SystemSettingRepository` appears in exactly one file in the whole
backend: `workers/telegram_tasks.py`.

**Every real setting in this project lives in `.env`** and is read
through `app/config/settings.py` at process start - calendar providers,
the OpenAI model, polling intervals, quota limits, CORS, risk
thresholds.

Decision

Delete the page, the nav entry, and `AdminComingSoon` (the placeholder
component, whose only remaining consumer was this page).

**Keep the table, the model, the repository and the migration.** The
Telegram cursor depends on them; deleting them would break message
polling. The table is not unused, it is simply not a settings store.

CRUD over that table was rejected: it would write rows no code path
consults, producing a page full of controls that look functional and
change nothing. That is worse than an honest empty state, because it
invites the operator to believe a change took effect.

For it to be real, each setting would need its consumer changed to read
DB-first with `.env` as fallback, and the Celery workers cache config at
import, so they would need a refresh path or a restart before any change
applied. That work was not justified at one active symbol with a
one-command redeploy, and it introduces a second source of truth for
configuration - a genuinely nasty class of bug when the database and
`.env` disagree.

Consequences

The admin nav is down to seven pages that all do something. Follows the
same reasoning as ADR-142 (Signal Statistics, Broker Orders) and ADR-143
(AI Chat): a placeholder for a feature with no consumer is a dead end,
not a roadmap.

Telegram polling is unaffected - verified that its cursor row and code
path are untouched.

If runtime-editable configuration is ever wanted, the single setting
worth arguing for first is the **AI model**, since that is the one an
operator would flip back and forth while comparing narration quality
(ADR-149). It would still need the DB-first consumer change described
above.

---

## Part 2: the TradingView webhook

Same page, same day, same conclusion by a different route.

`/admin/tradingview-alerts` was empty for a concrete reason:
`TRADINGVIEW_WEBHOOK_SECRET` was never set in production. The route
fail-closes to 404 without it (ADR-146), so no alert could ever arrive.
The feature was fully built - webhook route, model, table, repository,
admin read endpoint, Telegram delivery task, page - and shipped switched
off. It ended its life with **zero rows**.

Unlike Admin Settings, this one worked; it only needed configuration. The
operator was given the choice to enable it and chose removal, on two
grounds worth recording:

1. **TradingView webhooks require a paid TradingView plan.** On the free
   plan an alert can pop on screen and email, but cannot POST to a URL.
   Enabling the endpoint would not have filled the page by itself.
2. **The alerts were weak evidence.** By ADR-146's own design they carry
   no stop loss or take profit, create no `Signal`, and never reach trade
   execution - recorded and forwarded to Telegram only. A second opinion
   sitting beside the AI signals rather than feeding them.

Removed: the webhook route, `webhook_auth` dependency,
`GET /admin/tradingview-alerts`, the model, repository, schemas, the
Telegram message composer and delivery task, the settings key, the page,
its table component and hook, the nav entry, and the tests. The table is
dropped by migration `a7c4e2b91d38`, whose `downgrade` copies
`d5a2f61c983b`'s definition verbatim rather than reconstructing it.

**Kept:** the Pine scripts in `pinescript/`. They are ordinary TradingView
indicators that still work on a chart - only the backend that could
receive their alerts is gone, and the README now says so. Also kept: every
`TradingView` mention in `chart_renderer.py` and `price-chart.tsx`, which
refer to TradingView's *visual style*, not this feature.

ADR-146 is marked superseded rather than deleted: its trust-boundary
reasoning stands if an inbound webhook is ever reintroduced, and that
would need its own ADR.

Future Review

Revisit if the deployment story changes - a fleet, or multiple operators
who cannot redeploy, would justify runtime config in a way one symbol on
one box does not.

Reintroducing an inbound webhook is a new trust boundary, not a revert.

# ADR-155

Title

Fix the Shared Dialog's Off-Centre Entrance, and Give the Calendar's
Answer a Reveal

Status

Accepted

Context

The operator asked for a better entrance on the calendar's analysis
dialog (ADR-153), describing what they saw as the panel "rotating in from
the left", and later sent a screen recording.

Extracting the recording frame by frame showed a real defect, not a taste
problem: the panel appeared **small and offset down-right**, then slid
up-left into place as it grew.

The cause was in the **shared** `components/ui/dialog.tsx`, and it
affected every dialog in the app. `DialogContent` is centred with
`-translate-x-1/2 -translate-y-1/2` and animated with `zoom-in-95`.
`tailwindcss-animate` compiles that zoom into

    transform: translate3d(var(--tw-enter-translate-x, 0), ...) scale3d(...)

which **replaces** the element's own centering transform for the duration
of the animation. With the translate variables unset they default to 0,
so the panel is not centred while animating - it sits offset by half its
size and snaps into place when the animation ends.

shadcn ships four compensation classes for exactly this; this project's
copy of the component was missing them.

Decision

Add `slide-in-from-left-1/2` / `slide-in-from-top-[48%]` (and their
`slide-out-*` counterparts) to `DialogContent`. Despite the names these
are **not a slide effect** - they set the enter/exit translate variables
so the keyframe's transform re-applies the centering. A comment in the
file says so, because the names invite exactly the wrong edit later.

**Every motion for this dialog runs on a wrapper INSIDE `DialogContent`,
never on `DialogContent` itself.** A competing transform on the centred
element is the bug above. An earlier attempt at a rise used
`slide-in-from-bottom-3` directly on it and made the problem worse before
the root cause was understood.

On top of the fix, the operator asked for a "surprise" reveal:

- The panel bursts in from 72% scale, tilted, overshooting to ~104%
  before settling (spring, low damping).
- The verdict badge (BUY/SELL) explodes from `scale: 0` on a very loose
  spring - the one element allowed to look excited, because it is the
  answer to the question that was asked.
- Levels and paragraphs cascade behind it, ~80ms apart.
- A `SurpriseBurst` fires across the viewport: 28 confetti particles plus
  an expanding ring and radial glow.

`SurpriseBurst` is portalled to `document.body`. Rendered inside the
panel it would be positioned against the panel (transformed ancestor =
containing block for `position: fixed`) and then clipped by
`overflow-y-auto` - a small effect inside a box, not across the screen.
Particle travel is a fraction of the viewport's half-diagonal, not a
fixed pixel count, so it reads the same on a laptop and a wide monitor.
Colours are theme tokens, so it follows light/dark.

Consequences

Every dialog in the app now enters centred - admin user dialogs,
watchlist dialogs, confirm dialogs, not just this one. Verified by
sampling the panel's bounding box each frame through the entrance:
**0px horizontal drift**, against a visible off-centre swing before.

The burst fires on **open**, so it plays while the analysis is still
loading - it celebrates the question, not the answer, and looks the same
whether the verdict is BUY, WAIT, or high risk. Firing it on arrival
instead would make it a reveal; that was offered and not taken up, and
remains a one-line change.

`prefers-reduced-motion` collapses all of it - panel spring, stagger and
burst - to a plain fade, matching the guard already in `globals.css`.

Future Review

Tunables are `stiffness` (speed) and `damping` (bounce) per variant, and
`PARTICLE_COUNT`. If the effect ever feels excessive on a losing trade,
the honest fix is to fire it on arrival and vary it by recommendation,
not to remove it.

# ADR-156

Title

API Keys Editable From the Admin UI: Encrypted at Rest, Write-Only,
Super-Admin Only

Status

Accepted

Context

Rotating an API key meant SSHing to the box and editing `.env`. The
operator asked to do it from the website.

ADR-154 had just rejected exactly this shape for Admin Settings, on the
grounds that DB-backed configuration creates a second source of truth and
that Celery caches config at import. Re-checking the call sites showed
the second objection was **wrong**: every key is read at call or
construction time, not into a module-level constant.
`dependencies/market_data.py`, `news.py` and `telegram.py` build their
providers per request and per Celery task; `openai_provider` reads on
each request. So a DB-backed lookup propagates without restarting
anything.

The first objection stands and is answered by scope: this is not a
key/value store for arbitrary settings, it is a fixed list of four
integrations.

Decision

`api_credentials`, one row per managed key, with a resolver that reads
**database first, environment second**.

**A separate table from `system_settings`**, deliberately. That table
holds plain operational bookkeeping (the Telegram polling cursor) and is
read without ceremony. These are credentials. Sharing a table would
invite a future `get_by_key()` that hands a secret to a caller that only
wanted a setting.

**Encrypted at rest** with Fernet, master key in `CREDENTIAL_ENCRYPTION_KEY`.
The honest boundary: this defends against a leaked database dump -
`~/deploy_backups` accumulates one per deploy - and against read access
to Postgres. It does **not** defend against someone who already has the
server, since they hold the master key too. Operator chose this over
plaintext.

**Write-only.** No route returns a stored key; there is no reveal
endpoint anywhere. The UI shows whether a key is set, its source, and the
last four characters. Four characters of a forty-character key is the
difference between "which key is this?" and guesswork, not a disclosure.
The audit log records the same hint and never the value - otherwise every
rotated key would live permanently in a table the admin UI can read.

**Super-admin only**, matching the precedent that role changes are
(ADR-122). A web form that writes credentials raises the blast radius of
a compromised admin account, and that is the guard the operator chose.

**`source` is reported explicitly** - `database`, `environment` or
`unset`. Without it, a key working fine from `.env` would look identical
to a stored one and Clear would appear to do nothing. DELETE means "stop
overriding `.env`", which is the only way back once a key is stored, and
is deliberately not the same as saving an empty string (rejected with a
422).

Consequences

Keys can be rotated from the browser, taking effect within the resolver's
30-second cache window, with no deploy and no restart. Nothing changes
for an existing deployment: with no rows present every caller gets the
`.env` value it always got, which is also the fallback if the database is
unreachable - the resolver fails open rather than taking market data down.

New runtime dependency: `cryptography`. `CREDENTIAL_ENCRYPTION_KEY` must
be generated per environment; without it the feature reports itself
disabled in the UI rather than failing on submit, and everything
continues to run off `.env`.

A rotated master key makes stored values undecryptable. `decrypt` raises
rather than returning a fallback, because a silently-wrong key would be
sent to a vendor and produce a confusing 401 far from the real cause.
Recovery is to clear the affected rows and re-enter them.

**A migration hazard worth recording.** `alembic revision --autogenerate`
for this table also emitted `drop_constraint` for
`uq_telegram_accounts_link_code` and `uq_telegram_accounts_user_id`. Both
were stripped before shipping.

Verified against production afterwards rather than assumed: uniqueness
there is enforced by unique **indexes** (`ix_telegram_accounts_link_code`,
`ix_telegram_accounts_user_id`) - what SQLAlchemy renders for
`unique=True, index=True`. No constraint by either `uq_` name exists.
Those names live only in the local SQLite dev database, where an earlier
`batch_alter_table` rebuild materialised the same uniqueness as named
constraints; autogenerate diffed that against the model.

The failure mode was therefore a `DROP CONSTRAINT` on something that does
not exist - an error aborting the migration mid-deploy - rather than a
silent loss of uniqueness. Production integrity was never at risk. The
lesson is unchanged and now twice-proven: **never ship an autogenerated
migration from this repo without reading it**, because the local SQLite
database and production Postgres do not agree about `telegram_accounts`.

Future Review

If a fifth integration is added, `credential_resolver.FALLBACK_SETTING`
is the single place that changes. If multiple operators ever need to
rotate keys, revisit the super-admin restriction.

# ADR-157

Title

Give the Narration Model the Evidence, Not Just the Conclusions

Status

Accepted

Context

Asked which model the project runs, the answer was `gpt-4o-mini` -
confirmed by 123 production analyses. The follow-up question was whether
a better model would help. Measured against the actual prompt, the answer
was no: the limit was not the model, it was what the model could see.

The prompt sent each engine's **verdict** and almost none of its
**evidence**:

- Technical: `trend`, `strength`, `score`. All fifteen computed
  indicators discarded, along with the support and resistance *prices*.
- SMC: `structure` and `score`. Every order block, fair value gap,
  liquidity zone and the premium/discount position discarded.
- Economic events: name and currency only - not importance, not timing,
  not forecast against previous.
- News: headlines only - not the sentiment or importance the scorer had
  already assigned.
- Strategy: the winner's name, without its score or the runner-up.

A model given `trend=bullish, score=78` can only restate it. Every field
above was already computed for the deterministic scoring and thrown away
one function before the prompt.

Decision

Pass the evidence. Prices, indicator values, event details, sentiment
labels, strategy scores.

**SMC zones are ranked by distance from the candidate entry**, not by the
engine's own order. XAUUSD routinely carries 40+ order blocks; the first
three were ~300 points from price - true, and useless to a reader
deciding on a setup here and now. The count is stated alongside ("41
total") so "nearest" is not mistaken for "all".

**A curated indicator subset, not the whole dict.** RSI, CCI and ATR
frame overbought/oversold and how much room a stop has; OBV and stddev
say little to a reader and would spend tokens saying it.

Nothing about the decision path changed. The recommendation, confidence,
prices and risk verdict are still computed before the model is called
(ADR-078/079); this only widens what the narration may draw on, and the
system prompt's "never reference facts not given to you" rule is what
makes more context safe rather than riskier.

Consequences

The narration can cite levels and values instead of paraphrasing labels -
"resistance at 4423 with RSI 63" rather than "the trend is bullish".

Prompt size roughly doubles. At ~20 cents a month for all analyses
(ADR-149) the cost is immaterial, and `input_tokens` now records the real
figure, so the change is measurable rather than assumed - the token
recording built two days earlier is what makes this checkable.

**A caching defect was found and fixed on the way.**
`credential_resolver` (ADR-156) cached the *resolved value*, which pinned
the `.env` fallback as well as the stored key - so an environment change
could be served stale for up to 30 seconds, and monkeypatched settings
leaked between tests. It now caches the **database lookup** (the stored
value, or `None` for "no row") and reads the environment live on every
call. Thirteen tests failed on the full suite while passing individually,
which is what surfaced it.

**BBMA is still not described to the model.** `StrategyEvaluation`
carries the winning strategy's name and score but not the BBMA setup
itself - its Extreme, marked level, or retest. So the model can say
"strategy fit: bbma (91/100)" and nothing about why. Fixing that means
plumbing `BBMAResult` through `StrategyEvaluation`, which is a wider
change than this one.

Future Review

Compare `input_tokens` and narration quality against the pre-change
baseline once a few days have accumulated. If the answer is still thin,
BBMA detail is the next gap - not a bigger model.

# ADR-158

Title

Carry the BBMA Result Through StrategyEvaluation So the Narration Can
Explain It

Status

Accepted

Context

ADR-157 widened the prompt so the model could see each engine's
evidence. One gap was left open and named there: BBMA.

`StrategyEngine.evaluate()` already ran BBMA detection and put the result
in its evidence bundle, but `StrategyEvaluation` - the only thing that
leaves the engine - carried the winning strategy's *name* and *score* and
nothing else. So the prompt said:

    Strategy fit: bbma (score 91/100)

and the model could write "the strategy is bbma", which tells a reader
nothing they cannot see on the card. Meanwhile BBMA was frequently the
*winning* strategy, so the one thing actually driving the signal was the
one thing the narration could not describe.

Decision

`StrategyEvaluation` gains `bbma: BBMAResult | None`, populated from the
value the engine already computed. Nothing new is calculated; a result
that was being discarded now survives one more hop.

The prompt renders the completed setup - kind, direction, entry, stop,
target, marked level - plus the detector's own notes and the supporting
conditions.

**BBMA's vocabulary is kept verbatim**: "Extreme", "marked level", "CS
Reverse", "CS Retest", "trend major", "CSK", "ZZL". An operator reading
BBMA expects those words, and translating them into generic language
would make the narration harder to check against a chart, not easier.

**Included whether or not BBMA won.** A detected Extreme is context for
the `technical` section even when another strategy scored higher, and
suppressing it would make the narration inconsistent between runs for no
reason a reader could see.

`None` (no candles) renders no BBMA section at all, rather than an empty
heading - "BBMA:" with nothing under it implies the detector ran and
found nothing, which is a different claim from having no data.

Consequences

The model can now explain a BBMA signal: which setup fired, where the
level sits, whether the reverse and retest were confirmed, and whether
the trend major agrees. Against live data the section renders as

    BBMA:
      extreme buy setup - entry 4333.75 (MA5/10 band), stop 4323.45,
      target 4339.28; marked level 4326.96
      Extreme buy at bar 146
      CS Reverse at bar 146 (body level 4326.95620)
      CS Retest at bar 154
      Trend major buy; Bollinger Bands expanding; CSK, ZZL present

This is additive and changes no decision: `bbma` defaults to `None`, and
ranking, scoring and the recommendation are untouched. ADR-070 still
holds - nothing here is persisted.

The prompt grows by roughly 60-80 tokens when a setup exists. At the
measured spend (ADR-149) that is immaterial.

**BBMA remains uncalibrated** (ADR-148): six invented constants, no
backtesting, no win rate. Explaining a setup clearly is not evidence the
setup is correct, and a fluent BBMA paragraph should not be read as
validation.

Future Review

Multi-timeframe BBMA (TF1/TF2/TF3) and the MHV and Re-entry setups are
still undetected, so the narration can only ever describe an Extreme.

# ADR-159

Title

Require Authentication on the Market Data and Analysis Routers

Status

Accepted

Context

Nine routers answered anyone with the URL. Demonstrated against
production from outside the server, with no account and no token:

    GET /api/v1/analysis/technical/XAUUSD?timeframe=h1  ->  200
    GET /api/v1/analysis/smc/XAUUSD?timeframe=h1        ->  200
    GET /api/v1/calendar                                ->  200
    GET /api/v1/market/XAUUSD/latest                    ->  200

Signals, AI analyses, watchlists, Telegram and admin were already
protected (401), so this was never a route to anything the operator owns
- but the analysis those signals are built from was readable by anyone
who knew the domain and the URL shape, it consumed the Twelve Data daily
budget (~750 of 800, ADR-140), and it spent CPU on a 909MB box.

Decision

Apply `Depends(get_current_user)` at router-include time to
`market_data`, `technical_analysis`, `smc`, `market_regime`,
`analysis_confidence`, `news`, `economic_calendar`, `risk_management`
and `strategy`.

**At include time, not per handler**, for the same reason the per-IP
rate limits already live there (ADR-132): one line per router beats
editing ~30 handlers, and a handler added later is covered automatically
rather than being public until someone notices.

**Deliberately still open:** `health` (uptime probes must not need
credentials), `auth` (login itself), `metrics` (its own token guard,
ADR-136) and `ws` - which was never actually public; it authenticates on
a token query parameter because browsers cannot set WebSocket headers.

**The per-IP rate limits are kept.** They are no longer "public route"
protection, but they bound damage from a single leaked or shared session
in a way a per-user quota does not.

Checked before changing anything, because the frontend consumes these:
`api-client.ts` attaches `Authorization: Bearer` whenever a session
exists, and no page outside `(protected)` fetches API data - the auth
pages only call `/auth/*`. So no logged-out screen depended on them.

Consequences

The analysis is no longer free to read, and outside traffic can no longer
consume the Twelve Data budget.

**77 tests failed on the first run** - every route test called these
endpoints anonymously. That was the correct signal, not a defect. They
now use a shared `override_authenticated_user` helper rather than nine
copies of a stub user.

**Eight tests asserted the opposite of this decision** - names like
`test_get_technical_analysis_requires_no_authentication`, asserting 200
without an Authorization header. Left alone they would have passed
against an authenticated fixture while claiming the routes were public.
Each was inverted to assert 401, so the suite now defends this decision
instead of the one it replaced.

Verified end to end against a real browser: the locked routes return 401
with no token, and a logged-in session still renders 25 calendar rows and
loads every page.

Future Review

If a public marketing page or a third-party integration ever needs read
access, the seam is one line per router - but prefer a scoped token over
reopening a router wholesale.

# ADR-160

Title

Send `max_completion_tokens` and Omit `temperature` so Any Current
OpenAI Model Works

Status

Accepted

Context

The operator chose `gpt-6-astra` after a head-to-head comparison against
the real production prompt - it was the only candidate that used the
BBMA evidence (ADR-158) and the only one that flagged a contradiction in
the project's own regime classification.

Setting `OPENAI_MODEL=gpt-6-astra` produced a 400 on every analysis:

    Unsupported parameter: 'max_tokens' is not supported with this
    model. Use 'max_completion_tokens' instead.

and, once that was found, a second one:

    Unsupported value: 'temperature' does not support 0.2 with this
    model. Only the default (1) value is supported.

`OpenAIProvider` had sent `max_tokens` and a hardcoded `temperature:
0.2` since it was written. Both are fine on `gpt-4o-mini` and rejected by
the newer families.

**No test caught this**, because every provider test asserted the
*response* handling and none asserted the *request payload*. The
comparison script that picked the model happened to use
`max_completion_tokens` and so never hit it - the bug was reachable only
through the application path.

Decision

Send `max_completion_tokens` always. Verified against `gpt-4o-mini`,
`gpt-5.4-mini` and `gpt-6-astra` - all three accept it, so no per-model
branching is needed and none is added.

`temperature` becomes `openai_temperature: float | None = None` and is
**omitted from the request when None**, which is now the default.
Omitting it is the only setting every current model accepts. A float can
still be configured for a model that allows pinning one.

Dropping the hardcoded 0.2 makes narration slightly more varied on
`gpt-4o-mini`. That is acceptable: the recommendation, confidence and
prices are deterministic regardless (ADR-078/079), the JSON schema
constrains the shape, and the system prompt constrains the content -
temperature only affected phrasing.

Three tests now assert the payload shape itself, which is the gap that
let this reach production.

Consequences

Any model on the account can be selected by changing one `.env` value.

**The failure was survivable, which is worth recording.** While the
provider was 400ing, `ai_available` went false and analyses fell back to
the deterministic template with a warning - signals still generated,
with identical entries and stops. ADR-081 behaved exactly as designed
under a real provider outage rather than a simulated one.

Future Review

Any future provider parameter should be added with a payload-shape test
in the same commit. Response-shape tests do not catch a request the API
rejects.

# ADR-161

Title

Execute Signals Through an MT5 Expert Advisor on the Operator's Own
Terminal

Status

Accepted

Context

docs/00 and docs/01 both state "the platform does NOT execute trades".
**That was already untrue in the code.** Commit `f05dcd9` (2026-08-13,
"EA Bot", Phase 11) added a server-side executor that places real limit
orders on an Exness MT5 account through MetaApi.cloud. It shipped with no
ADR, its spec (`.claude/specs/phase-11-ea-bot-exness-mt5-execution.md`) is
not in the repository, and it has never been switched on
(`EXECUTION_ENABLED=false`). Reviewing it on 2026-09-11 found:

- **No way to cancel an order.** `OrderExecutionProvider` can place but
  not cancel, so an unfilled limit order outlives its signal's 24h TTL
  and can fill days later on a dead setup.
- **No UI and no switch** - `/admin/orders` was removed (ADR-142); turning
  it on means editing `.env` on the server.
- **3% of balance risked per trade**, on signals with no track record.
- **The broker login lives at MetaApi**, a paid third party.

The operator asked for a bot that trades the signals on their own account
and chose (2026-09-11):

- an **Expert Advisor running in their own MetaTrader 5** terminal (PC or
  VPS), not the MetaApi executor;
- **dry-run first**;
- **follow the signal's entry, stop and target** with a **fixed lot size
  the operator sets** in the EA, not percentage-risk sizing.

Decision

**1. Scope.** The platform publishes signals. Executing them is optional
and happens only inside the operator's own MT5 terminal, through an EA
that reads a signal feed. The server never holds broker credentials and
has no code path from this feature that places, modifies or cancels an
order. docs/00 and docs/01 are amended to say exactly that, replacing an
absolute statement the code had already broken.

**2. EA tokens** (`ea_tokens`). A session JWT cannot serve an EA: it
expires in 15 minutes, and one long-lived enough to survive weeks
unattended would also be a full session able to reach every route.
Instead:

- Created from Settings, shown **once**, stored as SHA-256
  (`hash_token`, exact-match lookup, same reasoning as ADR-023), with a
  four-character hint.
- Prefixed `vcea_` so a leaked one is recognisable and a stray JWT is
  rejected without a lookup.
- **Super admin only**, and the role is re-checked on **every** request,
  so demoting or deactivating a user disables their EAs immediately.
- At most 5 per user. Creation and revocation are audit-logged without
  the token.
- Revocation deletes the row; the next poll is a 401.

**3. The feed** - `GET /ea/signals?symbol=XAUUSD`, header `X-EA-Token`.

- A dedicated header, not `Authorization: Bearer`, so an EA token and a
  session token can never be accepted in each other's place. Both
  directions are tested.
- Returns signals whose **read-time** status (ADR-088/137) is `active` or
  `triggered`, newest first, each with `expires_at` = `created_at` +
  `SIGNAL_TTL_HOURS`.
- Timestamps are **Unix epoch seconds**: an MQL5 `datetime` is epoch
  seconds, and MQL5's `StringToTime` misreads ISO-8601 instead of failing.
- Per-IP rate limit (`EA_FEED_RATE_LIMIT`, 30/min), resolved **before**
  the token check so token guessing is limited too.
- Every authentication failure is the same 401 `invalid_ea_token`.

**4. The contract the EA must honour** (Phase B builds it):

- Open an order only for an `active` signal, and at most once per signal
  id - surviving a terminal restart.
- Cancel its unfilled order when the signal leaves the feed or
  `expires_at` passes. Also set the broker-side expiry to `expires_at`, so
  the order dies even if the EA is not running.
- **Never cancel because a request failed.** Only a successful response
  that omits a signal means "gone".
- Never modify or close a filled position: the broker-side stop and
  target manage it, exactly as the signal specified.
- Dry-run by default: log the exact order, validated with `OrderCheck`,
  without sending it.

**5. The MetaApi executor stays dormant, not removed.** It must never be
enabled against the same account an EA trades - both would act on every
signal and double the position. Removing it is a separate decision.

Alternatives Considered

- **Finish the MetaApi executor.** About 70% built and runs without the
  operator's PC. Rejected by the operator: paid, holds the broker login,
  and still needed cancellation, a UI and a switch.
- **Reuse session JWTs for the EA.** Rejected - see 2.
- **Accept EA tokens as `Authorization: Bearer`.** Rejected: one header
  meaning two credential types invites a future dependency accepting the
  wrong one.
- **ISO-8601 timestamps.** Rejected - see 3.

Consequences

A leaked EA token exposes the XAUUSD signal list, which any logged-in
user can already read. It cannot place a trade, read an account, or reach
any other route.

**Execution depends on the operator's terminal** being online with
AutoTrading enabled. A PC that sleeps misses signals; that is the price of
keeping broker access off the server. A VPS removes it.

**Signal prices and broker prices differ.** Signals are built from
Twelve Data candles; the order fills at the broker's bid/ask (XAUUSDc
spread observed at 0.26). A limit may fill slightly differently, or not
at all, while the platform marks the signal `triggered` from its own
candles. Statuses on the website describe the signal, not the account.

**The platform cannot see what the EA did.** Until an EA report-back
exists (Phase C), orders and fills are visible only in MT5 itself.

Future Review

- When the EA report-back (Phase C) is built.
- Before letting any role other than super admin hold a token. That is a
  user-account execution feature and needs its own decision against
  docs/01's "does not manage user brokerage accounts".
- If the MetaApi executor is ever wanted again, or removed.

# ADR-162

Title

Report Expert Advisor Activity Back to the Website

Status

Accepted - decision 2 superseded by ADR-172 for live fills and closes

Context

After ADR-161 Phases A and B, the EA traded in the operator's terminal and
the platform could not see any of it. Orders, fills and closes were only
visible in MT5's own tabs, and a dry-run check - the thing the operator
reviews before going live - lived only in the Experts log.

The operator chose (2026-09-11) to see it on the website in two places:
an **EA Activity** page, and a timeline on each **signal's page**. Website
only - no Telegram messages for now.

Decision

**1. A separate table, `ea_execution_events` - not `broker_orders`.**
`broker_orders` belongs to the dormant MetaApi executor, and
`signal_monitoring_tasks` treats the mere existence of a row there as the
switch into MetaApi reconciliation for that signal. EA rows written there
would route monitoring through a provider that is not configured.

**2. Events never change a signal.** *(Superseded by ADR-172: a live fill
or close now moves the signal it traded.)* The signal records what the analysis
called and how price moved against it (Twelve Data candles); an event
records what one account did. They legitimately disagree - a limit that
never filled on a signal the website marks `successful`, for instance - and
reconciling one into the other would falsify whichever was overwritten. A
test pins that a `position_closed` report leaves the signal's status, close
time and P&L untouched.

**3. Append-only events with an idempotency key.** Seven types:
`dry_run_checked`, `order_placed`, `order_skipped`, `order_rejected`,
`order_cancelled`, `position_opened`, `position_closed`. The EA derives
`event_key` from what happened - `closed:<position id>`,
`cancelled:<order ticket>` - prefixed with the account login and mode.
`(user_id, event_key)` is unique, so a batch re-sent after a lost response
stores nothing new.

**4. `POST /ea/events` (EA token) accepts partially.** Up to 50 events per
request. A shape error is a 422 for the batch. An event that is well-formed
but unstorable - an unknown `signal_id` - is listed in `rejected` while the
rest are stored. The EA drops a batch on either 200 or 422, so failing a
whole batch for one bad event would lose the good ones, and keeping a
malformed batch would block its queue forever. An over-long `message` is
truncated for the same reason.

**5. `GET /ea/events` (session) reads.** Super admin only, matching who
holds a token; only the caller's own events; filterable by signal, dry run
and type. An EA token can report but cannot read back.

**6. On the EA (version 1.10):**
- Reports queue in `MQL5\Files\VCTrading\reports_<login>_<magic>_<mode>.txt`,
  capped at 500 (oldest dropped), and are sent one batch per poll **only
  after a successful feed check** - if the feed is unreachable, so is the
  report endpoint, and trying doubles the failing requests.
- **Fills and closes come from the terminal's trade history, not
  `OnTradeTransaction`.** A transaction event is missed if MT5 was closed
  when the broker filled or closed the position; history is not. Each poll
  checks sent orders that are no longer pending (`HistoryOrderSelect` →
  filled / cancelled / expired) and filled positions no longer open
  (`HistorySelectByPosition` → close price, reason, net profit).
- Profit is net of commission, swap and fees across every deal of the
  position, in the account currency (USC on a cent account). Close reason
  maps `DEAL_REASON` to `tp` / `sl` / `stop_out` / `manual` / `expert` /
  `other`.
- Deal times are broker server time and are converted to the website clock
  before reporting.

**7. History survives revocation.** `token_id` is SET NULL when a token is
revoked, and `token_name` is stored on every event.

Alternatives Considered

- **Reuse `broker_orders`.** Rejected - see 1.
- **`OnTradeTransaction` for fills and closes.** Simpler, but loses exactly
  the events that matter most when the PC was off.
- **Update the signal's status from EA fills.** Rejected - see 2.
- **Telegram messages on live fills and closes.** Deferred by the operator;
  the event table already holds everything a notifier would need.

Consequences

Dry-run checks are now reviewable on the website, which is where the
operator decides whether to go live.

`occurred_at` is when it happened, `created_at` when it arrived - they can
be hours apart for a terminal that was offline, and the listing orders by
`occurred_at`.

A terminal offline long enough to queue more than 500 reports loses the
oldest. At one signal an hour that is weeks of downtime, and every trade is
still in MT5's own history.

Future Review

- If Telegram notification of live fills and closes is wanted.
- If a P&L summary across events is wanted - it should read
  `position_closed` events, not signal P&L, for the reason in 2.

# ADR-163

Title

Control Expert Advisor Settings From the Website, Within Limits Set on
the Terminal

Status

Accepted

Context

Changing the EA's lot size or mode meant a Remote Desktop session to the
Windows server, opening MT5, and editing the EA's inputs. The operator
asked to do it from the website instead (2026-09-11) and chose:

- the website may switch between dry run and **live**, but **only if the
  EA on the server allows it**;
- a **hard lot limit of 0.10** set in the EA, which the website can never
  exceed;
- website control of **pause/resume, lot size, max open trades and max
  slippage**.

The tension: every setting moved to the website is one a stolen website
session can change. A dry-run bot with a small lot is harmless; a live
bot with a large lot on a real account is not.

Decision

**1. Settings are per terminal, stored on `ea_tokens`.** One token is one
terminal (a PC and a VPS can differ). Defaults equal the EA's own input
defaults - dry run, 0.01 lot, 1 trade, 50 points, not paused - so a token
never configured changes nothing. Every change bumps `settings_version`
and writes an `ea_settings_updated` audit row listing each changed field,
with `live_requested` called out so "who turned on real trading, and when"
is one filter away. Re-saving identical values is a no-op.

**2. The feed delivers them.** `GET /ea/signals` carries a `settings`
object. No new request, and a change takes effect within one poll (about
10 seconds).

**3. The limits live on the terminal, not the website.** Two EA inputs
the website can never override:
- `MaxLotSize` (default 0.10) - the EA caps any lot at it.
- `AllowWebsiteLive` (default **false**) - a website request for live is
  ignored unless it is true. Requests towards dry run are always honoured.

So turning real trading on, or raising the lot ceiling, still needs
access to the terminal - a separate login on a separate machine. A
compromised website session can pause the bot, lower its lot or switch
it to dry run; it cannot make it riskier than the terminal allows.

**4. The EA reports itself** in `X-EA-*` headers on each feed poll:
version, `MaxLotSize`, `AllowWebsiteLive`, the settings version it applied,
and what it is actually doing (dry run/paused). They are parsed
leniently - a missing or garbled header is ignored and never fails the
poll the EA trades from - and an absent header never clears an earlier
report (event posts and EA 1.10 send none). With this the website can:
- refuse a lot above the reported limit with a 422 that says why, instead
  of the EA quietly clamping it;
- show "Settings applied" versus "Waiting for EA";
- say "Live not allowed on the server" when live is saved but not honoured.

**5. Pause** means no new orders, and the EA cancels its own unfilled
orders. Filled positions are untouched - their broker-side stop and target
still close them. A signal not acted on while paused is still considered
after resuming, if it is still active; an order cancelled by the pause is
not re-placed.

**6. Settings flow one way.** Only a super admin session can write them.
An EA token cannot (tested) - a terminal that could write its own
settings could lift the website-side view of its limits.

**7. What stays in MT5 only:** token, API URL, magic number, symbols, the
two safety limits, `UseWebsiteSettings`, `ReportActivity` and poll
interval. Those identify the terminal and its orders, or bound what the
website may do.

**8. EA 1.20.** Keeps the last website settings on disk, so a restart
while the website is down does not revert to the inputs. Mode can now
change while running, so the history is one file with a mode per record -
a live position keeps being tracked after switching to dry run. The 1.10
per-mode files are merged into it on first start.

Alternatives Considered

- **Limits enforced only on the website.** Simpler, but a website
  compromise would then be a trading compromise - rejected.
- **A separate settings endpoint the EA polls.** An extra request per
  poll for data that fits in the one the EA already makes.
- **One settings row per user.** Two terminals could not differ, and there
  is no clean answer to which terminal applied which version.

Consequences

- Lot, pause, max trades and slippage change from the website within
  about 10 seconds.
- Going live, or raising the lot ceiling, still needs a visit to the
  terminal. That friction is the point of 3.
- Revoking a token deletes its settings; a new token starts from the
  defaults, i.e. dry run.
- The website's view of the terminal is only as fresh as its last poll. A
  terminal that is offline shows its last report, with `last_used_at` to
  judge how old it is.

Future Review

- When a second symbol is traded: settings may need to become
  per-symbol.
- If pausing from Telegram is wanted - it would write the same `paused`
  field through the same service method.

# ADR-164

Title

Summarize Only News That Affects an Active Asset, With Its Own Model

Status

Accepted

Context

The operator's OpenAI dashboard showed 11,928 requests and 2.68M tokens in
seven days (2026-09-11). Signal analyses accounted for almost none of it:
production made 2-30 analyses a day. The rest was `AISummaryGenerator`
(ADR-051), called once for **every** ingested news article - 1,100 to 2,500
a day. Only about 2% of the corpus affects XAUUSD (BACKLOG §31), so nearly
all of those requests summarized articles no signal ever reads.

**It was also broken.** The generator read `OPENAI_MODEL` and still sent
`temperature: 0.2`. When ADR-160 moved `OPENAI_MODEL` to `gpt-6-astra`,
which rejects any explicit temperature, every summary request started
failing with a 400:
- 09-10: 536 of 2,500 articles summarized;
- 09-11: 0;
- about 150 failing requests an hour since.

ADR-160 fixed only `OpenAIProvider` and missed this second caller. Its own
Future Review asked for a payload-shape test with any provider parameter;
this call had none, which is why nothing caught it.

Decision

The operator chose (2026-09-11) to fix the call and summarize gold news
only:

1. **Only articles with a non-empty `affected_assets` are summarized.**
   Asset detection runs against *active* assets only, so today that means
   XAUUSD articles. The check comes before the API-key check, so an
   irrelevant article costs no request.
2. **`NEWS_SUMMARY_MODEL`, separate from `OPENAI_MODEL`.** Its default is
   `gpt-6-astra` - the operator chose the same model as signal narration
   over the cheaper `gpt-4o-mini`, since the gate in 1 already cuts the
   request count to tens a day. It stays a separate setting anyway: sharing
   one setting is exactly how changing the narration model broke this call.
3. **ADR-160's request shape:** `max_completion_tokens` (400 - headroom so
   the existing 150-word cap, not a token cut, trims long answers), and
   `temperature` only when `OPENAI_TEMPERATURE` is set. Payload-shape tests
   added.

Signals are unaffected. Sentiment, confidence, category, importance and
affected assets stay deterministic; `ai_summary` is display text only.

Alternatives Considered

- **Turn news summaries off.** Cheapest; the operator preferred keeping
  them where they matter.
- **Fix the 400 only.** Back to ~2,000 requests a day, now on the more
  expensive narration model.

Consequences

- Expect requests in the tens per day, not thousands. That is an estimate
  from the ~2% relevance rate, to be confirmed on the OpenAI dashboard
  after deploy.
- Articles that affect no active asset show no AI summary on the News
  page. Their deterministic sentiment and category are unchanged.
- Activating another symbol raises the summary count in proportion to its
  news volume.
- Existing summaries are untouched; nothing is backfilled.

Future Review

- When a second asset is activated.
- If gold articles are being missed: the limit here is `asset_detector`'s
  keyword matching (BACKLOG §31's classification-quality note), not this
  gate.
- Any other OpenAI caller added later needs a payload-shape test and a
  deliberate model choice - this is the second time a shared setting broke
  one.

# ADR-165

Title

Give the Narration Higher-Timeframe Context (H1 Analyses See H4 and D1)

Status

Accepted

Context

The operator asked for the AI budget to go where it makes the system
stronger, not just longer (2026-09-11), and chose three upgrades, built in
this order:

1. multi-timeframe context (this ADR);
2. an AI risk review with veto power, in shadow mode first;
3. an AI news reader for gold, in shadow mode first.

An H1 analysis looked only at H1. A SELL on H1 inside a strong daily
uptrend read exactly like one that trades with it - the narration had no
way to tell the difference, and the planned risk review would inherit the
same blindness. Production already collects H4 (every 4 hours) and D1
(daily) candles for XAUUSD, so the data existed; it was never analysed for
a signal.

Decision

**1. `ContextBuilder` runs the existing `AnalysisConfidenceEngine` on the
timeframes above the one analysed** - `HIGHER_TIMEFRAMES`: H1 -> H4, D1;
M15 -> H1, H4; H4 -> D1, W1; and so on, two levels at most. No new engine,
no new data path, no extra market-data requests.

**2. Thin history degrades, it does not fail.** Missing candles already
come back as a result with `missing_data`; anything else a short history
trips (D1 has only weeks of data) is logged and that timeframe left out.
Context for the narration must never cost the analysis it decorates.

**3. The prompt shows one line per higher timeframe** - trend, strength and
score, ADX, RSI, SMC structure, premium/discount position, regime and
confidence - ending in whether that trend **agrees with**, **OPPOSES** or is
**neutral to** the setup's direction. That comparison is a plain
fact-against-fact check, stated so the model cannot skip it; with no setup
(WAIT) no verdict is given. The system prompt asks the model to say plainly
whether higher timeframes support or contradict the setup. `PROMPT_VERSION`
1.1.0.

**4. The recommendation is untouched.** `recommendation_decision` never
reads `higher_timeframes` - tested with a LONG setup against two bearish
higher timeframes. ADR-078/079 stand; acting on this context is the
subject of the risk review's own ADR.

**Superseded by ADR-166 (same day):** the operator chose to act on this
context directly - a higher timeframe trending against the setup now holds
it back as WAIT, as a deterministic rule rather than an AI one.

Consequences

- Every analysis runs the confidence engine up to three times instead of
  once. At one generation an hour this is modest CPU on the 909MB server,
  but it is the first cost to check if analyses slow down.
- More input tokens per analysis (a few hundred), and narration that can
  call out a setup fighting the bigger trend.
- Until D1 has enough history, its line may show partial or no data. That
  is reported, not hidden.

Future Review

- When the risk review (upgrade 2) consumes this context.
- If D1's thin history keeps it unavailable, a one-off backfill of daily
  candles is the fix - it would cost one market-data request, not a
  schedule change.

# ADR-166

Title

Publish a Signal Only Once Its Higher Timeframes Allow It and M15 Confirms It

Status

Accepted

Context

Every BUY/SELL the hourly job produced was published at once - website,
Telegram, EA feed - on an interval of 3600 seconds whose phase depended on
when the worker last restarted, not on the H1 candle closing. The operator
asked (2026-09-11) that signals go out only when confirmed, using other
timeframes, and chose:

- **higher timeframes must not oppose the setup** (H4 and D1, from
  ADR-165);
- **an M15 entry trigger** before publishing;
- **checks at each H1 candle close**;
- a **4-hour** confirmation window;
- **keep the H1 entry** and let the EA wait for a retest, rather than
  moving entry to the confirmation price.

An M15 trigger cannot be caught by a check that runs only at H1 closes, so
confirmation runs on its own M15 cadence, as a second, rules-only stage.

Decision

**1. Higher-timeframe rule, in the deterministic decision tree.** After the
existing gates, a setup is WAIT if any higher timeframe's technical trend is
the *opposite* of its direction; the reason names the timeframe. Sideways
does not block, and neither does a timeframe with no data - otherwise D1's
thin history would silence every signal. Supersedes ADR-165 §4. The AI
still decides nothing.

**2. A passing BUY/SELL is saved as a DRAFT** - a status docs/51 §4
reserved and nothing wrote until now. A draft:
- is not published - no Telegram, no live "created" event;
- is not in the EA feed, and not watched by the price monitor;
- is not counted as an open trade;
- does block new generation for the asset while inside its window, so
  consecutive H1 closes cannot stack drafts for one move.

Both generation paths create drafts: the hourly job and the website's
Generate Signal button. `SIGNAL_CONFIRMATION_ENABLED=false` restores
immediate publication.

**3. `signals.confirm_pending` runs at minutes 3, 18, 33 and 48** - rules
only, no AI call, one M15 Smart Money analysis per asset per run. For each
draft, in order:
- **cancelled** if an M1 candle reached the stop loss or take profit
  *before* the confirming break - the setup played out with nobody in it;
- **confirmed** on the first *confirmed* M15 break of structure in the
  signal's direction, after the draft was created and inside the window;
- **cancelled** once `SIGNAL_CONFIRMATION_WINDOW_HOURS` (4) has passed.

On confirmation the signal becomes ACTIVE and gets `confirmed_at` and a
`status_reason`, and only then are Telegram and the live event sent. Its
`last_monitored_at` is set to the confirmation time, so the monitor looks
for the entry fill from then on - a touch while it was still a draft was not
a fill anyone could have had. Entry, stop loss and take profit are the H1
setup's, unchanged.

**4. Read-time too.** `effective_status` turns a DRAFT past its window into
CANCELLED, and the API serves the same reason the task would have written,
so a stalled worker cannot leave a dead draft looking live.

**5. On the clock.**
- Generation runs at `SIGNAL_GENERATION_MINUTE` (3) past each hour,
  replacing `SIGNAL_GENERATION_INTERVAL_SECONDS` (a leftover `.env` value
  is ignored).
- Market data collects H1 at minute 1 and M15 at minutes 1, 16, 31 and 46.
- Runs per day are unchanged, so the Twelve Data quota projection
  (ADR-140) still holds.
- An operator override, or a floor raised above the candle length, keeps
  its interval.

Consequences

- **Fewer signals, and later ones.** A signal can appear up to 4 hours after
  its H1 setup, and some setups are cancelled without ever being sent.
- **Some confirmed signals will expire unfilled.** After a break in the
  signal's direction, price is usually already past the H1 entry. The EA's
  limit fills only on a retest, and some confirmed signals will never get
  one - the cost of the retest choice.
- **Less pending life for late confirmations.** The 24-hour pending TTL
  still counts from creation.
- **The website shows drafts and cancellations with their reasons**; the
  EA sees neither.
- **The dormant MetaApi executor is not wired to confirmation.** If it is
  revived, it belongs where a draft becomes ACTIVE.

Future Review

- After two weeks: compare how many drafts confirmed or were cancelled, and
  the confirmed signals' win rate against the earlier signals', before
  tuning the window or the entry choice.
- The pending "allow any new signal while one is open" decision must
  account for drafts, which now block too. (Decided the same day: keep one
  open signal per asset.)

# ADR-167

Title

An AI Risk Review on Every BUY/SELL, in Shadow Mode Before It May Act

Status

Accepted

Context

Upgrade 2 of the three the operator chose for the AI budget (BACKLOG §43).
Everything that decides a trade is deterministic (ADR-078/079), and the AI
only explains it. That keeps trades testable, but it means nothing reads the
whole picture the way a careful trader does before taking a position - a
setup can pass every individual gate while the combination (a release in two
hours, a stop sitting inside opposing structure, a thin higher-timeframe
read) is one a trader would skip.

The operator asked for an AI check that can say no. The risk is obvious: an
AI allowed to block trades is untested judgement on real money. Hence shadow
mode first.

Decision

**1. A second provider call on every BUY/SELL** - never on WAIT, so there is
nothing to spend when there is nothing to veto. It runs **before** the
narration, on the **same evidence** the narration receives (the narration
prompt itself, higher timeframes included), with its own system prompt: a
skeptical risk manager who may only answer **approve** or **veto**. It must
give 1-4 reasons tied to the evidence and name the single biggest risk
whatever its verdict. It is told not to veto merely because risk exists.

**2. Its authority is capped by construction.** The strict JSON schema, and
the parser behind it, accept only `verdict`, `reasons` and `key_risk` - no
direction, price or confidence. It can downgrade a trade to WAIT; nothing in
the code path can turn WAIT into a trade.

**3. `AI_RISK_REVIEW_MODE`:**
- `shadow` (default) - the verdict is stored and shown, and **nothing
  changes**;
- `enforce` - a veto turns the analysis into WAIT, with the reason "AI risk
  review vetoed the setup: <key risk>", and the narration then explains that
  WAIT;
- `off` - no call. An unrecognised value is treated as `off`.

**4. A failed or malformed review blocks nothing, in any mode.** It records
no verdict and adds a warning, the same rule that keeps a narration failure
from blocking an analysis (ADR-081). One attempt, no retry - a missing
shadow verdict costs only that verdict.

**5. Stored on `ai_analysis`:** verdict, mode, reasons, key risk, model and
the review's own token counts, separate from the narration's, so its cost is
visible on its own (ADR-149). A signal shows its analysis's review; so does
the AI Analysis page, labelled "Shadow mode · not blocking" or "Enforced".

**Relation to ADR-078.** In `shadow` and `off`, ADR-078 holds unchanged. In
`enforce`, the AI gains a veto: the first place a non-deterministic call can
change a trade decision. It is limited to the downgrade direction, and
switching it on is an operator decision taken only after the shadow record
supports it.

Consequences

- About one extra gpt-6-astra call per BUY/SELL analysis. With confirmation
  (ADR-166) that is a handful a day.
- With M15 confirmation, reviews are attached to drafts at creation. A draft
  that is later cancelled keeps its review, which is still a data point.
- Shadow vetoes can now be compared against how the signal actually ended.
  That comparison is not built - it is a query over `ai_analysis` joined to
  `signals`.

Future Review

- After enough closed signals (two weeks at least): compare stopped-out vs
  successful rates for approved and vetoed signals. Enable `enforce` only if
  vetoed signals clearly did worse.
- If vetoes are frequent and uninformative, the system prompt's bar for a
  veto is what to tune, not the mode.

# ADR-168

Title

A Newer Confirmed Signal Replaces One That Has Not Filled

Status

Accepted

Context

ADR-125 skipped hourly analysis for an asset while any signal was open, and
the operator kept that rule on 2026-09-11 ("keep one open signal at a time").
The first day of production data showed its cost. A SELL created at 14:03 UTC
with entry 4396 was confirmed at 18:18, and gold then fell to 4348 without
ever retesting the entry. For the rest of its 24-hour pending life the system
ran no analysis for gold at all, although the unfilled order was very
unlikely to fill.

With M15 confirmation (ADR-166), most confirmed signals wait for a retest
that may not come, so this happens often. On 2026-09-12 the operator said
confirmed setups were being lost this way, and chose to let a newer confirmed
signal replace one that has not filled, while a live trade still blocks.

Decision

**1. The hourly gate.** While `SIGNAL_CONFIRMATION_ENABLED` is on,
`_has_open_signal` blocks generation only for a TRIGGERED signal (a live
trade) or a DRAFT inside its window. An unfilled ACTIVE signal no longer
blocks. With confirmation off there is no replacement step, so ACTIVE blocks
as before. Supersedes that part of ADR-125.

**2. Repeats of the open setup are cancelled at once.** Each confirmation run
first compares a draft with the unfilled ACTIVE signals for its asset and
timeframe. A draft with the same direction whose entry is closer than
`SIGNAL_SAME_SETUP_ENTRY_RATIO` (0.5) of the open signal's risk (its
entry-to-stop distance) is the same setup found again. It is cancelled with
"Same setup as the signal already open.", without waiting for M15, so the
hourly job can look again next hour. An opposite-direction draft is always a
new setup.

**3. When M15 confirms a draft:**
- if an earlier signal for the asset and timeframe is TRIGGERED, the draft is
  cancelled ("Confirmed, but an earlier signal's trade is already live.") - a
  live trade is never replaced;
- otherwise every unfilled ACTIVE signal for the asset and timeframe becomes
  CANCELLED with "Replaced by a newer confirmed signal before it filled.", in
  the same commit that makes the draft ACTIVE.

Read-time status decides what is open: a signal past its TTL is already over
and is not touched.

**4. Who is told.**
- The website gets a status-changed event for the replaced signal.
- Telegram subscribers, who were sent the replaced signal, get a short notice
  that it is cancelled and replaced, alongside the new signal's own message.
  The two are separate Celery tasks, so their order is not guaranteed.
- The EA needs no change. The replaced signal leaves `GET /ea/signals`, and
  the EA already deletes a pending order whose signal is no longer listed,
  before it handles new signals in the same poll - so its max-open-trades
  slot is free for the new signal at once.

Consequences

- **More AI use while a signal waits.** The hourly analysis, with its risk
  review, runs each hour an unfilled signal is out instead of stopping.
- **A replaced order can fill at the broker first.** Between the replacement
  and the EA's next poll (seconds), the old limit order can fill. The EA
  keeps that position with its own stop and target, and reports the fill,
  but the website shows the signal as cancelled. Rare; not handled.
- **Still one signal per asset.** Two signals are never out at once for the
  same asset and timeframe, and a draft never goes out beside a live trade.
- **The same-setup ratio is a starting point**, not calibrated - like the
  other thresholds in this project.

Future Review

- After two weeks: count replacements, same-setup cancellations, and how
  replacement signals ended compared with the ones they replaced.
- If replacements churn (a signal replaced before the EA could ever fill
  it), raise the ratio or require a minimum age before a signal can be
  replaced.

# ADR-169

Title

The Super Admin Can Cancel a Signal That Has Not Filled

Status

Accepted

Context

On 2026-09-12 the operator asked for a button to cancel a signal themselves,
alongside ADR-168's automatic replacement. Until now nothing but the
confirmation task wrote CANCELLED, and docs/04 listed "a Cancelled status (no
admin/user action endpoint specified)" as out of scope.

A signal is broadcast to every Telegram subscriber and read by the EA, so
cancelling one is an operator action with effects outside the website.

Decision

**1. `POST /signals/{id}/cancel`, super admin only** - the same role that
holds EA tokens and controls the EA (ADR-161/163). No request body; the
reason is fixed: "Cancelled from the website before it filled."

**2. Only a signal that has not filled**, by read-time status:
- `draft` - cancelled quietly, it was never sent;
- `active` - cancelled, and subscribers are told;
- `triggered` - refused with 409. It is a live trade: cancelling the signal
  would not close it in MetaTrader 5, and the website would then disagree
  with the account. The message says to close the trade in MT5;
- anything already over (expired, closed, successful, stopped out,
  cancelled) - refused with 409.

**3. What follows a cancellation:**
- an audit log entry (`signal.cancel`, with the previous status), in the
  same commit;
- the website's live status-changed event;
- for an `active` signal, a Telegram "SIGNAL CANCELLED" message - the same
  message ADR-168's replacement sends, now showing the signal's reason;
- the signal leaves `GET /ea/signals`, and the EA deletes its pending order
  on its next poll, as for a replacement. No EA change.

**4. The button** is on the signal detail page, shown to the super admin for
a draft or an active signal, behind a confirmation dialog that says what
will happen.

Consequences

- **The same setup can come back.** A cancelled signal no longer blocks the
  hourly job, which may find and draft the same setup again next hour. This
  is deliberate - a cancel says "not this order", not "stop analysing".
- **A fill can win the race.** As with a replacement, if the broker fills
  the pending order in the seconds before the EA's next poll, the EA keeps
  that position while the website shows the signal cancelled.

Future Review

- If the operator cancels a setup and then sees it redrafted, add a way to
  block the same setup for a while, rather than making cancel stop analysis.

---

# ADR-170

Title

Telegram Tells the Operator What the EA Is Doing, and the EA Stops for the Day at a Loss Limit

Status

Accepted

Context

On 2026-09-14 the operator switched the EA to live trading: 0.40 lot on an
Exness cent account, where one stop loss costs about 6-7% of the balance. Three
gaps showed up:

- **Nothing notices a terminal going quiet.** If MT5 closes or the Windows
  server restarts, signals are silently not traded. The website shows "last
  used", but only to someone looking.
- **Telegram describes the signals, not the account.** Orders placed, fills,
  closes with profit and broker rejections are stored as EA events (ADR-162),
  but they are visible only on the EA Activity page.
- **No limit stops a losing day.** Three losses in a row cost about 20% of the
  account, and nothing in the EA or on the website would stop a fourth.

Decision

**1. Offline and back-online alerts.** A Celery Beat task (`ea.watch_terminals`,
every `EA_WATCH_INTERVAL_SECONDS`, default 60) checks every token that has ever
polled:
- no poll for `EA_OFFLINE_ALERT_MINUTES` (default 5) **while the market is
  open** (`session_classifier`: closed Friday 22:00 - Sunday 22:00 UTC) sends
  "EA OFFLINE" once;
- the next poll after that sends "EA BACK ONLINE".
`ea_tokens.offline_alerted_at` records that the alert was sent, so it is sent
once per outage. It is only written once the message has gone out, so a failed
send is retried on the next run. A terminal still offline when the weekend
starts stays silent until the market reopens.

**2. Live EA events go to Telegram.** When `POST /ea/events` stores a live
(`dry_run: false`) `order_placed`, `order_skipped`, `order_rejected`,
`order_cancelled`, `position_opened` or `position_closed`, a message is queued
for it. The message is timestamped with when the event happened. Nothing is sent
for:
- dry-run events, which would repeat every signal message;
- a duplicate report;
- an event that happened more than `EA_EVENT_ALERT_MAX_AGE_HOURS` (default 6)
  before it arrived. A terminal catching up after an outage must not flood the
  chat.

**3. Who receives them.** EA alerts describe one operator's broker account, so
they are **not** broadcast to every linked Telegram like signals are (ADR-113).
They go to the linked Telegram of every active super admin - the only role that
may hold an EA token (ADR-161).

**4. Daily loss limit, on the terminal (EA 1.30).** A new input,
`MaxDailyLoss`, joins the safety limits the website can never override
(ADR-163). It is set in the account currency, and 0 turns it off.
- **What counts:** the EA adds up the closed net result (profit, commission,
  swap, fees) of its own trades since the start of the broker's trading day.
  Its own trades are its magic number, or a position it opened.
- **When it triggers:** once that loss reaches the limit, the EA opens nothing
  new and cancels its unfilled orders until the next broker day. Open positions
  keep their stop loss and take profit.
- **Latched:** the block holds for the rest of the day, so a later win cannot
  reopen trading.
- **Closed trades only:** floating losses are not counted, so a trade in
  temporary drawdown does not cancel the other orders.
- **Reporting:** the EA reports `X-EA-Currency`, `X-EA-Daily-Loss-Limit`,
  `X-EA-Daily-Loss` and `X-EA-Loss-Blocked` on its feed polls. The website shows
  them on the token.
- **Telegram:** the watch task sends "DAILY LOSS LIMIT" once when the block
  starts (`ea_tokens.loss_limit_alerted_at`), and silently re-arms when a new day
  clears it.

Consequences

- **An unused token alerts once.** A token that polled once and was then left
  unrevoked sends one "EA OFFLINE". That is the prompt to revoke it.
- **Alerts lag by up to a minute or so.** `last_used_at` is written at most once
  a minute, and the watch task runs every minute, so "offline" means 5-7 minutes
  without a poll.
- **The loss limit resets at the broker's midnight,** not the operator's local
  midnight. Exness server time is UTC.
- **Older EAs report nothing new.** An EA before 1.30 sends none of the new
  headers, so the website shows no loss figures for it. Alerts 1-3 still work,
  because they rely only on polls and event reports.

Future Review

- If the operator wants the limit as a percentage of balance, add it as a second
  input rather than changing what `MaxDailyLoss` means.
- If more than one operator ever holds EA tokens, send each terminal's alerts to
  its owner only.

---

# ADR-171

Title

A Candle Collection Run Fetches Back Over Several Runs, Not Just Five Candles

Status

Accepted

Context

On 2026-09-14 production was missing about 40% of XAUUSD M1 candles (861 of
~1,440 in a day). Every five minutes, the minutes ending in 1 and 2 (or 6 and
7) were missing.

**Why:** since ADR-140's 300-second floor, M1 is collected every five minutes,
but each run still fetched only `_LOOKBACK_INTERVALS` (5) candles back - five
minutes. At each run Twelve Data had not yet published the newest two minutes,
so a run returned 3 candles. The next run's window started after the two it
missed, so they were never fetched. The logs showed every M1 run as "fetched
3, persisted 3, rejected 0". ADR-140's note that the floor is "lossless" was
wrong for M1.

**What depended on them:** M1 candles drive M15 confirmation's stop-loss and
take-profit check (ADR-166), signal outcome tracking and the Telegram "hit"
messages - on a live account since the same day.

Decision

- Each run fetches back the larger of `_LOOKBACK_INTERVALS` candles and **three
  of that timeframe's own run intervals** (`market_data_tasks.lookback_for`). M1
  on the 300s floor now fetches 15 minutes, so every minute falls inside about
  three runs.
- **Timeframes that run once per candle are unchanged** (M15: 75 minutes, H1: 5
  hours).
- **No quota cost.** It is still one request per run, and upserts make the
  overlap harmless.
- **Test:** a test fails if any timeframe's window is shorter than three of its
  runs.
- **Backfill:** the minutes already missing are refetched once, from the few
  days a single Twelve Data request covers.

Consequences

- Each M1 run returns about 15 candles instead of 3, with slightly more upsert
  work per run. That is negligible.
- A candle that arrives later than three runs (15 minutes) would still be lost.
  None has been seen.

---

# ADR-172

Title

A Live EA Fill or Close Moves the Signal It Traded

Status

Accepted - supersedes decision 2 of ADR-162 for live fills and closes

Context

The website decides that a signal filled, and how it ended, from Twelve Data
M1 candles (ADR-137, ADR-141). The EA trades on the broker's own prices, which
can differ by a few tenths.

On 2026-09-14 the EA's sell limit at 4311.26 (signal `7f13793b`) filled on
Exness at 09:09 UTC. Twelve Data's high in that window was 4310.90, so the
website kept the signal unfilled. The operator closed the trade by hand at
09:26 for +1,199 USC. At 13:03 a newer draft was confirmed, and ADR-168
cancelled `7f13793b` as "replaced before it filled". Subscribers were told a
trade was cancelled after it had filled and closed.

ADR-162 decision 2 kept events from ever changing a signal: the signal is the
analysis's record, and one account's result can legitimately differ. A real
fill is still stronger evidence that price reached the entry than a candle
that missed it by 0.36. The operator chose (2026-09-14) to let the EA's fill
report mark the signal filled.

Decision

- **Fill.** A newly stored live `position_opened` makes a stored `ACTIVE`
  signal `TRIGGERED`, with `triggered_at` and `last_monitored_at` set to the
  fill time. The candle monitor keeps checking stop loss and take profit from
  there.
- **Close.** A newly stored live `position_closed` finishes a `TRIGGERED`
  signal, or an `ACTIVE` one whose fill was never reported, at the close time:
  - `tp` → `SUCCESSFUL` and `sl` → `STOPPED_OUT`, with `profit_loss` at the
    signal's own level, as the candle monitor records it;
  - any other reason (`manual`, `stop_out`, `expert`, `other`) → `CLOSED`,
    with a `status_reason`, and `profit_loss` at the reported close price.

  Closes are handled as well as fills because a `TRIGGERED` signal blocks newer
  signals (ADR-125, ADR-168). Left filled, the hand-closed trade above would
  have cancelled that evening's confirmed 4285.83 signal.
- **Nothing else moves.** Dry-run events, order events, and a signal that is
  already filled, finished or cancelled are left alone. Nothing un-fills a
  signal: one filled on Twelve Data whose order never filled on the broker
  stays as it is.
- **Order and repeats.** A batch is applied oldest first, a fill before a
  close in the same second. Events and signal changes are stored in one
  commit, so a re-sent batch, which stores nothing new, moves nothing twice.
- **Who is told.**
  - The website gets a status-changed event.
  - Telegram subscribers get the triggered, take-profit or stop-loss message
    the candle monitor sends.
  - Other closes send subscribers nothing: that message only knows those two
    exits, and the operator already has the EA alert (ADR-170).
  - Events older than `EA_EVENT_ALERT_MAX_AGE_HOURS` move the signal but
    send nothing.

Consequences

- A signal the EA traded now follows the broker account's fill and exit.
  Otherwise Twelve Data candles still decide.
- The candle monitor and an EA report can race on the same signal. The first
  write wins, and the other then finds the signal no longer open.
- With more than one terminal on a signal, the first report wins. ADR-161
  allows only one terminal per account.
- Signals changed before this ADR are not rewritten: `7f13793b` stays
  cancelled.

Alternatives Considered

- **Fills only.** Rejected: a trade closed by hand would stay filled for up to
  `SIGNAL_TRIGGERED_TTL_HOURS` and block every newer signal.
- **Guard only the replacement** (ADR-168 checks EA fills before replacing).
  Rejected: the signal page, monitoring and Telegram messages would still be
  wrong.
- **A tolerance on the candle entry check.** Rejected: any fixed tolerance is a
  guess, and would mark fills that never happened.

# ADR-173

Title

Nightly Production Database Backup, On-Box Plus Off-AWS Object Storage

Status

Accepted

Context

Production data existed in exactly one place until 2026-09-15: the EBS volume
attached to `i-0f42ea4746f0a9f54`. `docs/27` sections 8 and 9 have been empty
headings since Phase 1. The only dumps were the manual `pg_dump` the deploy
procedure takes before a migration, written to `~/deploy_backups/` on that same
volume.

On 2026-09-15 the AWS account was suspended for an unpaid $27.85 and the site
was unreachable for 8h40m. Nothing was lost - AWS cut network access and left
the instance running - but the outage made the exposure plain. A terminated
instance would have destroyed the database and every backup of it in the same
moment, and the operator had no copy anywhere else. `signals`, `ai_analysis`
and `ea_execution_events` cannot be regenerated: they only accumulate by
running live.

The constraint is memory, not disk. The box is a `t3.micro` with 909MB RAM and
~180MB available, against 38GB free disk. A dump is ~41MB.

Decision

- **A dump every 24h**, at 03:00 UTC, by a systemd timer
  (`claudetrading-backup.timer`) rather than cron, matching how every other
  unit on this box is run. `Persistent=true`, so a dump missed while the box
  was down is taken on the next boot.
- **`pg_dump -Fc`** to `~/deploy_backups/auto_<ts>.dump`, the same format and
  directory the manual pre-migration dumps already use.
- **Keep the last 7 automatic dumps**, delete older. Pruning matches only the
  `auto_` prefix, so a manual `pre_<change>` or `rescue_` dump is never
  deleted by the timer.
- **Then upload to Cloudflare R2**, so a copy survives losing the instance
  *or the AWS account*. On-box dumps sit on the volume they protect against,
  and S3 sits in the account that gets suspended - neither is reachable in the
  failure that actually happened. R2 is a different company with separate
  billing, so an AWS suspension does not lock it. The upload is written
  against the S3 API, so the destination is a URL change, not a rewrite.
- **A failed upload does not fail the backup.** The local dump is taken first
  and kept whatever the remote does. The unit exits non-zero only if `pg_dump` itself
  fails, so a broken bucket is visible in the journal without destroying the
  local copy.
- **The upload is optional at runtime.** With no bucket configured, or no `aws` binary,
  the script logs that it is skipping the upload and still dumps locally. This
  keeps the local half working before the bucket and IAM role exist, and keeps
  the script usable on any box that has no AWS identity.
- **Credentials live in `/etc/claudetrading-backup.env`**, root-owned and
  `chmod 600`, read by the unit through `EnvironmentFile=-`. R2 has no
  equivalent of an EC2 instance role, so a stored token is unavoidable. It is
  kept out of `backend/.env` deliberately: that file is the project's only
  other secret store and has leaked once already, and the R2 token is scoped
  to this one bucket, so a repeat cannot reach anything else.

Consequences

- Losing the instance now costs at most 24h of data, not everything.
- `~/deploy_backups/` stops growing without bound. It held 725MB of 18 manual
  dumps when this was written; the automatic half is capped at ~290MB.
- The operator must create the bucket and token by hand. Until then the timer
  still runs and the local dump is still taken.
- 7x41MB and ~30 uploads a month sit inside R2's free tier, so the off-site
  copy costs nothing and adds nothing to the AWS bill whose non-payment caused
  the outage.
- **A stored token is a real cost of leaving AWS.** An instance role would have
  needed no secret at all. This is accepted because a backup that cannot be
  reached during a suspension does not do the job.
- `pg_dump` competes for memory with the worker. At 03:00 UTC with one active
  asset this is the quietest hour, but a future second asset would need this
  revisited.
- Restores are not automated and not tested by the timer. The procedure is
  written in `docs/27` section 9; it is a manual `pg_restore`.

Alternatives Considered

- **On-box only.** Rejected: it fails the exact scenario this ADR exists for.
  It would have survived 2026-09-15, which was a suspension, but not a
  termination.
- **AWS S3.** Rejected, and this ADR was revised to say so before it was built.
  S3 covers a lost instance or a failed volume, but it lives in the same
  account: a suspension locks the backups at the same moment it takes the site
  down, which is precisely what happened on 2026-09-15. The operator raised
  this; it is the reason the destination is outside AWS.
- **Pull nightly to the operator's PC.** Rejected as the primary: it is only as
  current as the last time the machine was on and the script was run. Kept as
  the manual `.backup/` habit for a dump the operator wants in hand.
- **EBS snapshots instead of `pg_dump`.** Rejected: a snapshot is a
  crash-consistent block copy, restorable only as a whole volume, and gives no
  way to read one table or move the data to another host. A logical dump does.
- **Cron.** Rejected: systemd timers match the rest of this box, and give
  `Persistent=true` plus journal output for free.
- **Keeping 14 or adding weeklies.** Rejected for now: 7 covers the questions
  actually asked, and disk is not the constraint worth optimising against.

# ADR-174

Title

Signal Performance Metrics, Computed at Read Time

Status

Accepted

Context

This project has run live since 2026-08 and cannot report whether it makes
money. `AdminSystemService.get_analytics` returns daily active users and a
BUY/SELL count; there is no win rate, expectancy, profit factor or realised
P&L anywhere in the backend. Every performance question so far has been
answered by hand-querying Postgres over SSH.

Two measurements this backlog already committed to were never built:

- ADR-167's risk review has run in `shadow` on every BUY/SELL since
  2026-09-11, costing a second `gpt-6-astra` call each time and changing
  nothing. Promoting it to `enforce` was gated on "compare outcomes for
  approved vs vetoed" - a query that does not exist, so the decision cannot
  be made and the spend continues.
- ADR-168's replacement behaviour was to be reviewed after two weeks by
  comparing how replacements ended against the signals they replaced. Also
  not built.

A hand-query on 2026-09-16 showed why this matters. Across 28 filled trades
since ADR-137, win rate falls as confidence rises: 80% in the 46-50 band, 20%
in the 72-80 band. If that survives more data, the confidence score is
inverted, and it already ranks and gates signals. Nobody could have seen this
from the product.

The same query showed the trap any implementation must avoid. Raw all-time
figures suggest BUY fills at 14%; the true post-fix rate is 56%. 55 BUY
signals created 2026-08-05 to 2026-08-07 predate ADR-137's TRIGGERED gate,
when stop loss and take profit were evaluated before price ever reached
entry. 34 of them are stored `SUCCESSFUL`/`STOPPED_OUT` with
`triggered_at IS NULL` - a state current code cannot produce. Included
silently, they corrupt every rate they touch.

Decision

- **Computed on every request from `signals`, never stored.** No metrics
  table, no migration, no scheduled rollup. This follows the precedent set
  for Technical Analysis (ADR-027) and Market Regime (ADR-038): derive from
  the rows that already exist rather than persisting a second copy that can
  drift. Volume makes this cheap - 106 signals today, and one asset
  generates roughly 20 a week.
- **No caching**, consistent with every other engine here. A stale win rate
  is worse than a slow one.
- **A metrics epoch excludes the pre-ADR-137 rows.** `SIGNAL_METRICS_EPOCH`
  (default `2026-08-08T00:00:00Z`) filters on `created_at`. A setting rather
  than a constant because the next correctness fix will need its own cutoff,
  and hunting a hardcoded date in a query is how the wrong number gets
  shipped. Every response states the epoch it used, so a caller can never
  read a rate without knowing what it excludes.
- **Win and loss counts come from `triggered_at IS NOT NULL` plus the stored
  terminal status.** `SUCCESSFUL` and `STOPPED_OUT` are terminal and pass
  through `effective_status` unchanged, so reading them directly is safe.
  Open/expired counts are NOT safe that way and must call
  `effective_status` (ADR-088): `ACTIVE` past its TTL is `EXPIRED`, and a
  `TRIGGERED` trade past its TTL is `CLOSED` with null `profit_loss`. This
  is the exact bug already recorded against the status filter, where an
  unfilled signal past its TTL showed as active.
- **P&L is in price points, not money.** `profit_loss` is
  `closed_price - entry_price` (inverted for a SELL), so summing it assumes
  every trade carried the same size and every instrument the same tick
  value. True today - one asset, one fixed EA lot - and false the moment a
  second symbol or variable sizing arrives. The field is named
  `total_points` rather than `total_pnl` so the assumption is visible at the
  call site, and the response carries a note saying so.
- **Metrics returned:** trades, wins, losses, win rate, total points,
  average win, average loss, expectancy per trade, profit factor, and fill
  rate (filled / created). Each is also broken down by `strategy`,
  `timeframe`, `signal_type` and confidence band.
- **Every figure ships with its denominator.** A win rate over 3 trades and
  one over 300 render identically otherwise, and this project has already
  drawn a wrong conclusion from a small sample. The UI labels any breakdown
  under 30 trades as not yet meaningful rather than hiding it.
- **Two purpose-built comparisons**, because they are the decisions actually
  waiting: outcomes for risk-review `approve` versus `veto` (ADR-167), and
  outcomes for replacement signals versus the signals they replaced
  (ADR-168).
- **`GET /admin/performance`**, admin-gated, its own route module and
  service alongside the existing admin routes rather than growing
  `get_analytics`, which is about users and counts and shares nothing with
  this. Surfaced on a new admin page.

Consequences

- The risk review can be judged and either enforced or switched off, instead
  of running indefinitely at cost.
- The confidence inversion becomes observable from the product, and testable
  as more trades close.
- Nothing is written, so this is reversible by deleting the route, and it
  cannot corrupt signal data.
- Cost is a handful of aggregate queries per request against a table of
  hundreds of rows. Revisit only if a second data provider lifts the symbol
  limit enough to change the order of magnitude.
- The metrics answer "did the stored signals work", not "would a different
  strategy have worked". No backtest is implied or provided.
- The epoch must be advanced by hand after any future fix that invalidates
  earlier outcomes. Forgetting silently reintroduces the 14%-versus-56%
  class of error.

Alternatives Considered

- **A nightly rollup table.** Rejected: a second copy of a number already
  derivable, a migration, and a staleness window, for a volume that does not
  need it. Reconsider only when a query is measurably slow.
- **Extending `GET /admin/analytics`.** Rejected: that endpoint answers
  "who is using this", this one answers "does it work". Merging them would
  couple a user-activity response to trade outcomes.
- **Recomputing outcomes from `price_candles` instead of trusting
  `profit_loss`.** Rejected: it would silently re-decide trades the monitor
  and ADR-172's EA reports already settled, and produce a second, conflicting
  history. Metrics report what happened; they do not re-adjudicate it.
- **Currency P&L.** Rejected for now: it needs position size and tick value,
  neither of which the signal carries. Points are honest with one symbol and
  one lot size, and the naming makes the limit explicit.
- **Waiting for more data first.** Rejected as backwards - the measurement is
  what turns waiting into evidence. 28 trades is too few to conclude
  anything, which is precisely the argument for building the thing that
  tells you when it stops being too few.

---

# ADR-176

Title

Fixed-Distance ("Tight") Setups, at Two Timeframes

Status

Accepted

Context

The operator asked for a strategy with small, fixed price distances -
the example given verbatim was `entry 4255, SL 4250, TP 4265-4270` on
XAUUSD, a 5-point stop against a 10-15 point target (BACKLOG §44). The
request was parked because the entry rule was never supplied and because
it needed a decision record before code.

`ai_orchestrator/candidate_setup_builder.py` cannot produce this. It
derives the stop from `_STOP_ATR_MULTIPLE = 1.5` × ATR or the nearest
structural level, whichever is *more conservative*, and the target from
`_MIN_RISK_REWARD_MULTIPLE = 2` or structure, whichever is further. On
XAUUSD H1 that yields roughly 20-22 point stops. The requested 5 points
is about four times tighter than anything that path can emit, so this is
a second route into candidate construction, not a parameter tweak.

**Measured on production, 2026-09-17**, using the project's own candles
and indicator code:

| Timeframe | ATR(14) | Median candle range |
|---|---|---|
| H1 | 20.14 | 13.82 |
| M15 | 8.37 | 8.38 |
| M5 | 5.45 | 4.15 |
| M1 | 2.23 | 1.98 |

Two conclusions follow, and they are why this ADR splits the request in
two rather than implementing it as asked:

1. **A 5-point stop on an H1 signal is incoherent.** It is a quarter of
   one H1 candle's true range and smaller than one average M5 candle. An
   H1 signal's edge is an H1 thesis that needs hours to resolve; a
   5-point stop gives it minutes, so it would be closed by ordinary
   noise before being right or wrong. The risk distance must match the
   timeframe of the analysis that produced it.
2. **Tightening does not improve the edge, and it raises costs.** 5/10
   and 33/67 are both 1:2 and both need better than a 33% win rate. What
   changes is friction: spread is 0.26, which is 0.8% of a 33-point stop
   and 5.2% of a 5-point one. `swap_long` on `XAUUSDc` is -547.6, so
   tight longs held overnight bleed further.

The operator, shown the above, chose to build both: a tightened H1
variant sized to H1, and a genuinely tight variant relocated to M5.

The M5 variant raises a cost question. Generation currently runs hourly
on H1 only, explicitly "to keep OpenAI/market-data usage predictable"
(`signal_tasks._TIMEFRAME`). Production ran 97 analyses in 7 days for
91,380 input and 41,502 output tokens. A 5-minute cadence is 12× the
clock rate, and tight trades resolve quickly so the "already open" skip
clears sooner - realistically about 12× the AI spend.

Decision

**1. A fixed-distance mode in `candidate_setup_builder.build()`,
additive.** The existing ATR/structure path remains the default and is
untouched. When a fixed-distance profile is supplied, the builder takes
entry from `latest_close` exactly as now, and sets stop and target at
configured distances from it. Direction still comes from
`_direction_for`, i.e. Market Regime's unambiguous trend - the entry
*trigger* is unchanged from today's, which is what the operator chose
when asked what condition should produce a tight entry.

**2. Two applications of that mode, each switchable off on its own, and
they are deliberately not the same shape.**

| Name | Timeframe | Stop | Target | Shape | Sizing rationale |
|---|---|---|---|---|---|
| H1 tight mode | H1 | 10 | 20 | **Mode switch on the existing H1 signal** | 0.5 × H1 ATR - a third of today's distance, still outside M15 noise |
| `tight_m5` | M5 | 5 | 10 | **New parallel strategy** | ≈1 × M5 ATR - the requested 5 points, on the timeframe where it is proportionate |

Both are 1:2 and satisfy `_MIN_RISK_REWARD_MULTIPLE`. The distances are
settings, not constants, so they can be retuned without a deploy - the
numbers above are a starting point measured on one morning's volatility,
not a calibration.

**BACKLOG §44 recorded the operator as explicit that this must be
additive and leave existing strategies unchanged. For H1 that is
superseded here, at the operator's decision**, because the two
constraints turned out to be incompatible. An additive H1 variant fires
on exactly the same trigger as the normal H1 signal, and §5 below keeps
them sharing one ADR-125 slot - so whichever ran first would take the
slot every time and the tight variant would effectively never fire.
Given the choice between reversing the slot decision (two correlated
positions on one asset) and making H1 a mode, the operator chose the
mode. The M5 strategy remains additive in the original sense.

**3. The M5 strategy carries `strategy="tight"`. The H1 mode changes no
tag**, because it is not a different strategy - the same setup is
recorded, with different distances. The two H1 populations are still
separable after the fact: risk distance is `abs(entry_price -
stop_loss)`, stored on every row, and a tight-mode H1 signal has exactly
10 where an ATR-derived one has 20-33. That is enough to compare them
without a migration, so none is added.

**4. The M5 variant takes no LLM call.** It reuses the deterministic path
that already exists: per ADR-077/078/079/080 every field on
`AIAnalysisResult` except `reasoning` is already deterministic, and
ADR-081's provider-failure fallback already writes a complete analysis
row with `summary_fallback`, `ai_available=False` and
`model_name="none"` - a path production has exercised. The M5 variant
takes that branch deliberately rather than on failure. This is not new
architecture; it is an existing branch selected on purpose, which is why
AI spend stays flat instead of rising 12×.

**5. ADR-125's one-open-signal gate is unchanged, and needs no change.**
`_has_open_signal` already filters by timeframe, so `tight_m5` is
independent of the H1 signal for free. The H1 mode raises no collision
question at all, because it does not add a second H1 signal - it changes
the distances of the one that already exists. The operator explicitly
rejected giving a tight H1 variant its own slot, which would have
allowed two correlated positions on one asset with the EA acting on
both.

**6. ADR-166's M15 confirmation does not apply to `tight_m5`.** A 4-hour
confirmation window on a trade with a 5-point stop is incoherent - the
trade would be long dead before the window closed. `tight_m5` publishes
on creation. H1 keeps confirmation exactly as it is; the mode changes
distances, nothing about the lifecycle.

**7. M5 candle collection needs no change.**
`market_data_min_collection_interval_seconds` is 300 with no overrides in
production, so M5 candles already arrive every five minutes.

Consequences

- The operator gets the tight strategy asked for, on the timeframe where
  its stop distance is defensible, plus a tightened H1 variant that can
  be compared directly against the existing one.
- Both are additive and independently switchable. If either proves bad it
  goes off with nothing else affected, which was the operator's explicit
  condition.
- `tight_m5` signals carry a deterministic summary, not an AI narration.
  They will read as thinner than H1 signals in the UI and on Telegram.
  That is the cost of not paying 12× for prose.
- **The H1 mode changes every live H1 signal the moment it is switched
  on.** That is the point of it, and it is the largest blast radius in
  this ADR: the distances on the signals the EA actually trades change.
  It is reversible by one setting, and the previous behaviour returns
  with no data migration - but signals created while it was on keep the
  distances they were created with, as they should.
- Because the H1 mode is a switch rather than a tag, "when was tight mode
  on" is not recorded in the database. The switch date must be noted by
  the operator, or inferred from the 10-point risk distance, when reading
  any before/after comparison.
- More trades on M5 means more EA executions and more spread paid.
  Spread is 5.2% of risk at a 5-point stop against 0.8% today, so this
  strategy needs a materially better win rate than the H1 one just to
  match it.
- No fixed stop survives a repeat of the 2026-09-16 18:00 candle, which
  ranged 112 points in an hour. That is an argument about position size,
  which this ADR does not address.
- `GET /admin/performance` (ADR-174) already breaks down by strategy and
  timeframe, so both variants are measurable from day one without any
  further work.

Alternatives Considered

- **5-point stop on the H1 trigger, as originally described.** Rejected
  on the measured numbers above: a quarter of one H1 candle's range, so
  it would stop out on noise and the resulting win rate would say nothing
  about whether the setup was any good. Offered to the operator with that
  caveat and declined in favour of splitting by timeframe.
- **An additive parallel `tight_h1` strategy, as BACKLOG §44 asked.**
  Rejected once the slot decision was made: sharing one ADR-125 slot with
  an identically-triggered strategy means the tight one never wins the
  race, so it would have been dead code that looked like a feature.
- **Giving a tight H1 variant its own ADR-125 slot.** Rejected by the
  operator: it permits two same-direction positions on one asset, and the
  EA would act on both.
- **Running the full AI pipeline on M5.** Rejected on cost: ~12× the
  current spend for narration on trades that live minutes.
- **Calling the AI only when a tight setup qualifies.** Rejected for now
  as unpredictable - a busy session could still be expensive, and the
  deterministic path is already proven.
- **A TP range (4265-4270) or partial take-profits.** Rejected, as in
  BACKLOG §44: `signals.take_profit` is a single column, and a range
  would need the schema, backend, frontend and MQL5 EA changed together.
- **Making the tight stop a smaller ATR multiple rather than a fixed
  distance.** Genuinely tempting, and it would self-adjust to volatility.
  Rejected because the operator asked for fixed, predictable distances,
  and because a multiple reintroduces the behaviour where the stop moves
  when volatility spikes - the opposite of what was requested. Worth
  revisiting if the fixed distances prove fragile across sessions.

---

# ADR-177

Title

Confirm Signals on M1: A Delay, Not a Filter

Status

Accepted

Context

ADR-166 holds every new signal as a DRAFT until M15 breaks structure in
its direction, within a 4-hour window. The operator noticed a draft
(2026-09-17 08:03, XAUUSD SELL, entry 4327.49) where price reached the
entry and then fell 17 points in their favour while the signal sat
unconfirmed, and asked why.

**The mechanism is working as designed, and the design is the problem.**

A bearish BOS requires an M15 close below the most recent *still-unbroken
swing low*, and a swing low is a fractal pivot: `FRACTAL_WINDOW = 2`, so
a candle needs two candles either side that do not go lower. In that
draft's case the M15 lows ran 4328 → 4324 → 4318 → 4314 → 4312 → 4310, a
clean staircase. **No candle can become a swing low while the next one
keeps making a new low**, so a fast one-way move in the signal's own
direction produces no pivot to break, and therefore no confirmation. The
faster and cleaner the move, the less likely confirmation fires.

Worse, the confirmation is measured *in the trade's own direction*, so
any move strong enough to confirm is a move that has already left the
entry behind. That draft's nearest confirming level (4286.30) sat 70% of
the way to its take profit, and by then price was already ten points
below a SELL entry it would never fill at.

**Measured across all 19 drafts of the confirmation era** (2026-09-11 to
2026-09-17, all XAUUSD, all SELL):

- 11 confirmed, 3 cancelled because price hit the stop or target before
  M15 confirmed, 3 cancelled as a same-setup repeat, 2 expired
  unconfirmed. Six of 19 drafts (32%) ever became a trade.
- Confirmation lag 20-255 minutes, median ~105.
- On the six where the confirming price is still readable, a median of
  22.4% of the target was already gone at confirmation, worst case 68.1%.
- The six that filled: one win (+21.64), one hand-closed (+23.18), four
  stopped out (-28.35, -21.68, -21.85, -33.40). Net -60.46 points.

Entering a fifth of the way into a move means carrying the full stop for
a reduced remaining target: the real risk/reward is worse than the 1:2
printed on the signal. This is the same class of error as ADR-145's
entry bug - the stated R:R is not the R:R being traded.

**Re-running the same decision on faster timeframes**, over the same 19
drafts, reconstructing `bos_analyzer` over each draft's candle window:

| Timeframe | Confirmed | Never | Median lag | Median % of target gone | ≥50% gone |
|---|---|---|---|---|---|
| M15 (today) | 14/19 | 5 | 101 min | 30.2% | 2 |
| M5 | 19/19 | 0 | 42 min | 12.9% | 1 |
| M1 | 19/19 | 0 | 6 min | 4.9% | 0 |

M1 solves the entry problem outright - and on six drafts it confirmed
*before* price even reached the entry, which is the ideal case.

**But M5 and M1 confirm 19 out of 19. A step that passes every candidate
is not a filter; it is a delay.** M15 rejected 5 of 19. Choosing M1
therefore means accepting the three trades M15 kept the operator out of
by cancelling them when price hit the stop first.

The operator was shown exactly this and chose M1 on those terms.

Decision

**1. Confirmation runs on M1, not M15.** `signal_confirmation_timeframe`
is a setting (default `m1`) rather than the module constant it was, so
returning to M15 is a configuration change and not a deploy.

**2. The confirmation task runs every five minutes**, replacing
`crontab(minute="3,18,33,48")`. M1 candles are collected on a 300-second
floor (`collect-market-data-m1`), so a 15-minute task cadence would have
throttled M1's six-minute advantage back to fifteen. The whole benefit
being bought here is latency; leaving the old cadence would have bought
almost none of it.

**3. The entry price is not re-priced at confirmation.** Re-pricing to
the confirming price was recommended and declined: the operator chose to
keep the entry the analysis proposed. With a median 4.9% of target gone
at M1 confirmation, the staleness this leaves is small - but it is not
zero, and it is the first thing to revisit if fills start missing.

**4. The 4-hour window is unchanged.** M1's median lag is six minutes, so
the window rarely binds; shortening it at the same time would make any
change in behaviour impossible to attribute to either knob.

**5. This ADR does not claim the filter still filters.** On this sample
it does not. It is recorded as a latency mechanism that also provides a
last-moment stop/target check (the `evaluate` step that cancels a draft
whose price already played out), and nothing more.

Consequences

- Signals become tradeable in minutes rather than hours, at close to the
  price the analysis intended.
- **The operator will take trades ADR-166 previously prevented** - three
  in this sample, all of which hit their stop. That is the accepted cost,
  not an oversight.
- More signals reach Telegram and the EA feed, because far fewer drafts
  are cancelled. Volume roughly triples on this sample (6 of 19 became
  trades; 19 of 19 now confirm, less whatever the same-setup and
  replacement rules still cancel).
- The confirmation task runs 3x more often. It is a database read plus an
  SMC analysis per asset with drafts, no AI call, so the cost is
  negligible - but it is no longer negligible if the draft count grows.
- ADR-166's premise is materially weakened, not formally superseded. **If
  a larger sample shows M1 rejecting nothing over a meaningful number of
  drafts, the honest next step is to delete the confirmation step rather
  than keep it as ceremony**, and that deserves its own decision.
- The evidence here is 19 signals, one week, one symbol, and every one of
  them a SELL. Directional bias is unmeasured. Nothing in this ADR should
  be read as established.

Alternatives Considered

- **Re-pricing the entry at confirmation** (recommended, declined by the
  operator). Keeps the filter's intent while removing the stale-entry
  arithmetic entirely, so the 1:2 on the signal is the 1:2 traded.
  Rejected in favour of keeping the analysis's own entry. Revisit first
  if fills start missing.
- **M5.** 42-minute lag, 12.9% of target gone, and still 19/19 - slower
  than M1 without buying any selectivity on this sample.
- **Dropping confirmation entirely.** Functionally close to what M1 does,
  and simpler. Kept for now because the stop/target pre-check still has
  value and because removing a safety step deserves more than a 19-signal
  sample.
- **Inverting it - publish immediately and let M1 structure *cancel* a
  pending signal.** The most defensible design on paper: trade by
  default, withdraw on contrary evidence. Rejected as the largest
  behavioural change of the four, and worth its own decision once M1
  confirmation has produced real outcomes.
- **Shortening the window instead.** Does not address the mechanism: a
  shorter window makes a draft expire sooner, it does not make structure
  break any earlier.

---

# ADR-178

Title

Strategy and Signal Settings Editable by the Super Admin at Runtime

Status

Accepted

Context

Every strategy and signal-pipeline knob lives in `backend/.env`. Changing
one - as on 2026-09-18, when the operator turned on the tight M5 strategy
(ADR-176) - means an SSH session, a hand edit of a file holding every
secret the platform has, and a service restart. The operator asked for
these to be manageable from the website instead.

Asked which controls, the operator chose three groups and declined a
fourth:

- **Strategies:** turn each of the eight Strategy Engine strategies on or
  off - for example to stop `bbma` or `breakout` competing for the primary
  slot while they keep losing.
- **Tight setups (ADR-176):** switch tight M5 and tight H1 mode on or off,
  and change their stop and target distances.
- **Signal pipeline:** confirmation on/off, confirmation timeframe (ADR-177)
  and window (ADR-166), AI risk-review mode (ADR-167), and the pending and
  live signal lifetimes (ADR-088, ADR-137).
- Declined: showing each strategy's results on the same page. They remain
  on `GET /admin/performance` (ADR-174).

Access: super admin only, chosen by the operator - the same boundary as
EA tokens (ADR-161), because these settings change what the EA trades.

Decision

**1. Database first, `.env` second - ADR-156's rule, reused.** The
credential resolver already established it: a stored value wins, and with
no stored value every caller gets exactly the `.env` value it always did.
The same rule applies here, so a deployment with no rows behaves
identically to today and the current `.env` stays the default.

**2. Stored in the existing `system_settings` table** (docs/03 §15), one
row per overridden setting, keyed `runtime.<setting>`. No new table and no
migration. The prefix keeps these apart from the table's only other use,
the Telegram poller's offset.

**3. Delivered by overlaying onto the `settings` object, not by changing
call sites.** Every consumer already reads `settings.<name>` at call time -
the check for this ADR found exactly one exception, the confirmation
timeframe resolved at import in `signal_confirmation_tasks`, which this ADR
moves to call time. So rather than thread a resolver through status
resolution, the repository's SQL status clause, the strategy engine, the
orchestrator and the worker tasks, one refresh function writes the stored
overrides onto the settings object:

- Called at the start of **every Celery task** (`task_prerun`) and on
  **every API request** (middleware).
- Cached for 30 seconds, as ADR-156's resolver is, so the cost is at most
  one small query per process per 30 seconds, and a change takes effect
  within 30 seconds without a restart. The admin page says so.
- It snapshots each managed setting's `.env` value before first touching
  it, and restores that value when an override is removed.
- **Fail-open.** If the table cannot be read, nothing is changed and the
  last known values stand. A settings lookup must never be the reason a
  signal task fails.
- It only ever writes the keys in its own registry, and only ever restores
  a key it previously overrode. With no rows, it changes nothing - which
  also keeps it from interfering with tests that set these values directly.

**4. Disabling a strategy is a ranking rule, not a scoring change.**
`ranking.rank` takes the set of disabled strategies and places each in
`rejected_strategies` with the reason "Disabled by an administrator." It is
still scored, so the analysis stays explainable; it simply can never be
primary. With every strategy disabled there is no primary and every
analysis is WAIT, which is the correct and visible outcome.

**5. Validation is strict, because these values move money.**

| Setting | Allowed |
|---|---|
| each strategy | on / off |
| tight M5 / H1 enabled | on / off |
| tight M5 stop | 1-50 points |
| tight H1 stop | 1-100 points |
| tight targets | at least 2 x their stop (`_MIN_RISK_REWARD_MULTIPLE`) |
| confirmation enabled | on / off |
| confirmation timeframe | m1, m5, m15 |
| confirmation window | 1-24 hours |
| AI risk review | off, shadow, enforce |
| pending signal lifetime | 1-72 hours |
| live trade lifetime | 1-336 hours |

Changes are submitted as one batch and validated together, so a stop and
its target can be changed in the same save without the first one failing
against the old value of the second. An invalid batch changes nothing.

**6. Every change is audit-logged** with the actor, the setting, the old
effective value and the new one - including a reset to the `.env` default.
`GET /admin/logs` (ADR-129) already shows these.

**7. Endpoints**, super admin only: `GET /admin/runtime-settings` returns
every managed setting with its effective value, its `.env` default,
whether it is overridden, and its allowed values; `PUT
/admin/runtime-settings` applies a batch, where `null` resets a setting to
its default.

Consequences

- Strategy and signal settings change from the website within 30 seconds,
  with no SSH, no hand-edited secrets file and no restart.
- The `.env` file stops being the whole truth. A value in `.env` can be
  silently outranked by a stored override. The admin page shows every
  override against its default, and the audit log records who set it, but
  anyone reading `.env` alone on the server will be misled. Documented in
  docs/27 alongside the deploy procedure.
- Changes are live immediately and affect every subsequent signal. There
  is no staging or preview; the confirmation dialog and the audit log are
  the safeguards.
- Mutating a shared settings object is only safe because every managed
  value is a plain immutable value (bool, int, str, Decimal, frozen list)
  assigned atomically. A managed setting that was a mutable object would
  break that; the registry forbids it.
- The Beat schedule itself is not configurable here. The tight M5 and
  confirmation tasks already run every five minutes regardless of their
  on/off state (ADR-176, ADR-177), so switching them needs no Beat restart.

Alternatives Considered

- **Keep `.env` and add a "restart services" button.** Rejected: it still
  edits the secrets file from the web, and a restart during a signal cycle
  is riskier than a 30-second propagation delay.
- **A resolver called at every read site, like the credential resolver.**
  Rejected for these settings: the reads are spread across a pure status
  function, a SQL expression builder and five services, and each would
  need a database session threaded into it. The overlay reaches all of
  them through the code path they already use.
- **A dedicated `strategy_settings` table with typed columns.** Rejected:
  a migration for what `system_settings` was designed for, and every new
  knob would need another one.
- **Any admin, not only the super admin.** Rejected by the operator.

---

# ADR-179

Title

BBMA Signals Are Priced by BBMA's Own Rules

Status

Accepted

Context

ADR-148 made BBMA the eighth strategy. Its detector finds an Extreme
(MA5 leaves the BB), its CS Reverse and its CS Retest, and computes an
entry, stop and target for the setup. **None of those three numbers ever
reached an order.** When BBMA won the strategy ranking, the order was
priced like every other strategy's - entry at the latest H1 close, stop at
1.5 x ATR or structure, target at 2 x risk - and its direction came from
the EMA-stack trend, not from the BBMA setup. A "BBMA" signal was the
generic trade with a BBMA label. On production: 7 BBMA signals, 2 filled,
0 wins, 1 loss.

A second defect: the freshness check ("the setup is recent enough to act
on") measured the newest setup against itself, so it always passed. An
Extreme from fifty candles earlier counted as current. That mattered little
while BBMA only chose a label; it matters a great deal once the order is
priced at the setup's own levels, because a stale setup would place an
order at a price the market has left.

The operator asked for BBMA orders to follow the BBMA lesson (docs/61) and,
while this was built, switched all eight strategies off on production
(ADR-178), so nothing trades on either the old or the new pricing until
they switch a strategy back on.

**What the lesson actually defines.** Read word for word, docs/61 fixes the
target but not the other two:

- **Target:** "TP is mandatory at MA5/MA10, at most Mid BB - no
  compromise" (§3.1, §3.2, §6.2).
- **Stop loss:** not defined anywhere in the source.
- **Entry:** defined twice, inconsistently - §3.1 "CS Retest - price
  returns to the marked level. This is the entry", and §2's law "sell only
  at MA5/10 High, buy only at MA5/10 Low".

The operator first chose the marked-level entry and a stop at the reverse
candle's wick. A backtest then compared six combinations on every fresh
BBMA Extreme on XAUUSD H1 since 2026-08-08 (candles exported read-only from
production; the monitor's own fill and stop rules on M1; one trade open at
a time):

| Entry | Stop | Target | Filled | W/L | Points |
|---|---|---|---|---|---|
| marked level | reverse wick | nearest band edge | 15 | 2/13 | -16.5 |
| marked level | Extreme high/low | nearest band edge | 15 | 8/7 | -7.2 |
| MA5/10 band | reverse wick | nearest band edge | 8 | 3/5 | +7.3 |
| MA5/10 band | Extreme high/low | nearest band edge | 10 | 5/5 | +13.1 |
| **MA5/10 band** | **Extreme high/low** | **Mid BB** | 10 | 5/5 | +72.1 |
| H1 close | 1.5 x ATR | 2 x risk | 19 | 7/12 | +7.5 |

The wick stop's median distance was 2.6 points against a 13.7-point ATR:
normal noise stopped it out on 13 of 15 fills, and the risk engine's
"stop tighter than 0.5 x ATR" check would have blocked 19 of 20 of those
setups live. The nearer band edge and Mid BB both satisfy "at MA5/MA10, at
most Mid BB"; Mid BB returned several times more. Shown this, the operator
changed both choices.

Re-run on the final detector (which finds 21 setups rather than 20, because
a setup whose levels are the wrong way round now moves on to the next
retest candidate instead of being dropped):

| Pricing | Filled | W/L | Points | Passing the risk checks |
|---|---|---|---|---|
| This ADR | 12 | 5/7 | +52.9 | 6 trades, 3/3, +67.2 |
| Generic (before) | 19 | 6/13 | -66.7 | 14 trades, 5/9, -34.1 |

Decision

**1. A BBMA signal is priced from the BBMA setup.** When BBMA is the
primary strategy, `candidate_setup_builder` takes direction, entry, stop
and target from the detector's latest setup. It never falls back to the
generic formula: with no fresh setup there is no BBMA trade, which is WAIT.
Every other strategy is untouched.

**2. The levels:**

- **Entry** - the MA5/10 band, as the mean of MA5 and MA10 at the retest
  bar (docs/61 §2's law).
- **Stop** - beyond the whole Extreme's high (sell) or low (buy), from the
  Extreme bar to the retest. Chosen by the operator; the source defines
  none.
- **Target** - Mid BB at the retest bar, the limit of TP Wajib.
- A setup whose stop is not beyond its entry, or whose target is on the
  wrong side of it, is skipped. The previous fallback of a 2 x risk target
  when the bands were missing is removed: it was not a BBMA rule.

**3. Direction comes from the setup**, not the EMA-stack trend. BBMA's own
trend filter - the setup must agree with the trend major, EMA50 - stays in
its requirements checklist and still counts toward whether BBMA wins.

**4. Freshness is measured against the newest candle.** `BBMAResult` now
carries the number of candles the detector saw; a setup is fresh if it
completed within the last three of them. An unknown count is not fresh.

**5. Every other gate still applies** - confidence, conflict, higher
timeframe, and the risk engine's R:R >= 2 and stop >= 0.5 x ATR checks.
They are not relaxed for BBMA.

Consequences

- BBMA signals now trade the structure BBMA found, at BBMA's levels.
- **Few trades.** The risk checks block 10 of 21 setups for R:R and 4 for
  a tight stop, so roughly 6 in six weeks - fewer still, since BBMA must
  also win the strategy ranking. That is the cost of keeping the risk
  engine's rules uniform across strategies.
- The evidence is small: 21 setups, one symbol, six weeks, only the
  Extreme setup. It favours this pricing clearly over the generic one; it
  does not validate BBMA.
- **Still not the lesson in full**, and recorded so it is not mistaken for
  it: only Extreme is detected (the lesson's primary entry, Re-entry, and
  MHV are not); the trend major is EMA50 on H1, where the lesson says D1
  minimum; and the TF1/TF2/TF3 multi-timeframe combination is not built.
- Nothing trades on this until the operator switches BBMA back on from
  Strategy Settings (ADR-178).

Alternatives Considered

- **The operator's first choice: marked-level entry, reverse-wick stop.**
  Rejected on the backtest - 2 wins in 15 fills, and 19 of 20 setups
  blocked by the risk engine's tight-stop check.
- **TP Wajib at the nearer MA5/10 edge.** Equally faithful to the lesson;
  rejected on the backtest (+13.1 against +72.1 on the same fills).
- **Relaxing the risk engine for BBMA** so more setups trade. Not done: a
  per-strategy exception to the R:R and stop checks deserves its own
  decision, with evidence.
- **Keeping the generic pricing.** Rejected: -66.7 points on the same 21
  setups.

---

# ADR-181

Title

Swing Strategy for EURUSD, GBPUSD and USDJPY (D1 Trend + H4 Pullback)

Status

Accepted - option A (paper trading only), chosen by the operator on
2026-09-19 and built as ADR-182. Options B and C were not taken.

Context

The operator wants BBMA on XAUUSD (live since ADR-179) and a swing strategy
on currencies. That widens the "XAUUSD first" scope set on 2026-09-09.

Today the `swing_trading` strategy cannot produce a signal: `market_match`
allows it only on H4/D1/W1, and signals are generated only on H1 (and M5
for the tight strategy, ADR-176). Even if it won, it would be priced by the
generic formula (latest close, 1.5 x ATR, 2R), the defect ADR-179 fixed for
BBMA. Strategy on/off (ADR-178) is global, not per symbol.

The operator's rules:

- Pairs: EURUSD, GBPUSD, USDJPY only, until the strategy is validated.
- D1 sets the main trend; H4 finds the pullback and the entry.
- Buy: stop below the relevant H4 swing low. Sell: above the swing high.
- Target: the previous significant swing high/low.
- R:R calculated for every trade; no entry without a reasonable R:R.
- Signals on H4, D1 as the higher timeframe. No M1 confirmation.
- Free Twelve Data plan; H4 and D1 data only for the currencies.

**What the rules leave open, fixed here before any result was seen:**

| Question | Choice |
|---|---|
| D1 trend | last closed D1 close above EMA50, EMA50 higher than 5 days ago = up (mirror down), else no trade |
| "Swing" / "significant" | H4 fractal pivot, 3 bars each side (known 3 bars after it forms) |
| The pullback | a swing low forming after the latest swing high, **above** the swing low before it (a higher low - structure intact) |
| Entry | market, at the close of the H4 bar that confirms the pullback low |
| Stop | beyond the pullback swing by 0.1 x ATR14(H4) |
| Target | the swing high the pullback came from |
| "Reasonable" R:R | the live risk engine's own rules: R:R >= 2 and stop >= 0.5 x ATR |

**Backtest.** D1, H4 and H1 candles for the three pairs were exported from
the operator's MT5 terminal (Exness cent, 2024-03-26 to 2026-09-18) - no
Twelve Data requests used. First trade 2024-07 once EMA50 had history.
Trades are walked on H1 with the stop taken first when a bar touches both
levels; one trade per pair at a time; closed at market after 20 days (no
trade reached that). Cost: the bar's own spread (0.8 - 1.0 pip) and today's
swap rates per night held. Results in R (multiples of the risk taken),
which is comparable across the three pairs; pips are not.

| Variant | Trades | W/L | Win % | Total | Avg/trade | Max drawdown |
|---|---|---|---|---|---|---|
| **Rules above (EMA trend, R:R >= 2)** | 91 | 28/63 | 30.8 | **+20.9R** | +0.23R | 19.9R |
| EMA trend, R:R >= 1.5 | 132 | 43/89 | 32.6 | +19.2R | +0.15R | 23.2R |
| EMA trend, no R:R filter | 351 | 176/175 | 50.1 | -2.4R | -0.01R | 37.8R |
| D1 structure trend (HH/HL), R:R >= 2 | 57 | 14/43 | 24.6 | -8.3R | -0.15R | 23.3R |

The main variant by pair and by year:

| | Trades | W/L | Total |
|---|---|---|---|
| EURUSD | 33 | 10/23 | +8.1R |
| GBPUSD | 37 | 10/27 | -1.1R |
| USDJPY | 21 | 8/13 | +13.9R |
| 2024 (Jul-Dec) | 29 | 13/16 | +18.6R |
| 2025 | 35 | 6/29 | -9.7R |
| 2026 (to Sep) | 27 | 9/18 | +12.0R |

What the evidence says:

1. **The R:R filter is the whole edge.** The same entries without it
   break even; with it they win about one in three at 2-6R.
2. **It is not robust.** The one other reasonable reading of "D1 sets the
   trend" (swing structure instead of EMA50) loses 8.3R. 2025 lost 9.7R
   with 29 losses in 35 trades, and the drawdown reached 19.9R - at 1%
   risk per trade, about 20% of the account.
3. **It is not statistically distinguishable from zero.** +0.23R average
   over 91 trades, with a standard deviation of 2.0R per trade, is about
   1.1 standard errors. Two and a half years is one sample.
4. **The trades are not swing-length.** The median hold is 11 hours; the
   stop, beyond an H4 swing, is 9-141 pips (median 26). 47 of the 63
   losses stopped out inside a day. It behaves like an H4 pullback trade,
   not a multi-week position.
5. GBPUSD is flat; almost the entire result comes from EURUSD and USDJPY.

Decision

**Option A was chosen (ADR-182).** The options put to the operator:

- **A. Build it for paper only.** Generate H4 swing signals for the three
  pairs, recorded and monitored like any signal, **never sent to the EA**,
  for at least 8-12 weeks; adopt for live trading only if the paper result
  holds. Recommended: the backtest is positive but fragile, and paper
  trading is the only cheap way to test it on data it has not seen.
- **B. Refine the rules first**, then backtest again, e.g. a wider stop
  (beyond the D1 swing rather than H4) for true swing holds, or a trigger
  candle instead of entering on the pivot confirmation. Every extra
  variant tried on the same 2.5 years makes the best one look better than
  it is; a refinement should be decided on reasoning, then tested once.
- **C. Do not build.** Keep XAUUSD/BBMA only.

**If A or B is chosen, the build needs** (each a separate change, none
started):

1. Activate EURUSD (exists, inactive) and add GBPUSD, USDJPY assets.
2. Market data for the currencies on **H4 and D1 only** - a per-asset
   timeframe list; today collection is per timeframe for every active
   asset, so this is new. At best 6 + 1 requests per pair per day (one
   per new candle), ~21 in total, against the ~49 left under Twelve Data's
   800/day after XAUUSD (ADR-140). The real count depends on the
   collection interval set for H4/D1, which polls more often than once
   per candle; it must be sized against the live usage counter first.
3. **Per-symbol strategies** in Strategy Settings (ADR-178):
   XAUUSD = BBMA, the three pairs = swing.
4. An **H4 signal job** (just after each H4 close), next to the H1 job.
5. **Swing pricing** in `candidate_setup_builder`, as ADR-179 did for BBMA:
   direction, entry, stop and target from the swing setup, never the
   generic formula; no setup = WAIT.
6. **No confirmation step** for H4 swing signals (no M1 data for the
   currencies), so they go ACTIVE directly - the confirmation pipeline
   must skip them rather than let them expire as drafts.
7. The EA (ADR-161): currency symbols (`EURUSDc` etc.), per-pair lot
   sizing (pip value differs per pair), and holding over nights and
   weekends. Only in option A's second stage.

Consequences

- Nothing changes until the operator chooses.
- Swap is charged on every night held: EURUSD long -0.58 pip/night,
  GBPUSD long -0.21 / short -0.06, USDJPY 0 at today's rates. Small at
  these hold times; material if holds get longer.
- The currencies bring EUR, GBP and JPY news into the risk filter
  automatically (the calendar is filtered by base and quote currency).
- The backtest script and data are in the session scratchpad, not the
  repo.

Alternatives Considered

- **Using the existing `swing_trading` strategy and its generic pricing on
  H4.** Rejected: it would repeat the defect ADR-179 fixed; its checklist
  (ADX strength, SMC structure, normal volatility) is not the operator's
  rule set.
- **The D1 structure trend.** Tested; -8.3R. The EMA50 trend is the
  proposal.
- **No R:R filter.** Tested; break-even. The filter stays at the risk
  engine's 2.0.
- **Upgrading Twelve Data.** Deferred by the operator until the strategy
  is shown to work.

---


# ADR-182

Title

Swing Strategy Paper Trading - Recorded Only, Never Sent to the EA

Status

Accepted

Context

The operator chose ADR-181's option A: run the swing strategy (D1 EMA50
trend + H4 higher-low / lower-high pullback, stop beyond the swing, target
the previous swing, R:R >= 2) on EURUSD, GBPUSD and USDJPY as **paper
trading only**, for 8-12 weeks, then compare it with the backtest before
any EA or real-money work. Their conditions:

- no order may reach MT5 or the EA;
- every signal and trade recorded - entry, stop, target, R:R, result in R,
  pair, direction, setup, holding time, and ADR (average daily range);
- D1 for the trend, H4 for signals, free Twelve Data plan, no M1;
- the rules do not change during the period except for a technical bug.

Decision

**1. A separate record, not `signals`.** Setups and paper trades go into a
new table, `paper_swing_trades`. The EA takes its orders from `signals`
(ADR-161) and the MetaApi path from `broker_orders`; neither is written,
nor is Telegram. There is no code path from this table to execution.

**2. The pairs stay inactive assets.** EURUSD (already present) and
GBPUSD, USDJPY (created by the task if missing) are `is_active = false`.
Everything in the live pipeline iterates active assets only - H1/M5
generation, all-timeframe collection, the EA feed - so none of it sees
them. The paper task collects their H4 and D1 candles itself (§6). If
an administrator activates one of these assets, the paper task logs `paper_swing.asset_is_active`: the live
pipeline would then trade it too, which this ADR does not intend.

**3. The rules are frozen code.** `app/services/paper_swing/rules.py` is a
port of the ADR-181 backtest, versioned `swing-v1` and stamped on every
row. Replayed over the same 2.5 years of MT5 candles, it reproduces the
backtest's trades exactly (91 of 91, same times, directions and
outcomes). A deliberate rule change is a new version and a new ADR, and
its trades are reported apart from `swing-v1`'s.

**4. Every candidate is recorded.** A taken setup is `open`, then `win`,
`loss` or `timeout`. A setup the filters stopped is `rejected`
(`rr_below_min`, `stop_below_min`, `no_room`); one arriving while the pair
already has a trade open is `skipped` (`trade_open`) - one trade per pair
at a time, as backtested. Unique on (pair, direction, pullback bar), so a
re-run records nothing twice.

**5. Paper fills follow the backtest's conventions.** Entry at the close
of the H4 bar that confirmed the pullback; stop or target on later H4
bars, stop first when one bar touches both; closed at the market after 20
days. Net of a fixed spread per pair (the broker's median: 0.8 / 1.0 /
1.0 pips) and swap per night held (the broker's 2026-09-19 rates). ADR is
the mean D1 high-low range of the last 14 closed days, in pips - recorded,
not used by any rule.

**6. Schedule and cost - driven by the data's own candle boundaries.**
Twelve Data's forex H4 bars open at 01:00, 05:00 ... UTC in summer and at
00:00, 04:00 ... in winter (seen across its whole history for all three
pairs); its D1 bar is labelled 00:00 UTC. `paper_swing.run` therefore runs
at minute 4 of every hour and fetches a timeframe only in the first hour
after the newest stored candle - the one still forming when fetched -
closes (or a 4-hour / 1-day step after that, when the provider had no new
bar, e.g. over a weekend). Decisions follow each close within minutes in
both seasons, at no more than 6 H4 and 1 D1 request per pair per day: 21
in total, on top of the ~751 XAUUSD uses (751 on 2026-09-18), so ~772 of
800. A first run, or a newest candle older than 10 days (H4) / 20 days
(D1), fetches 120 days of H4 and 450 of D1 in one request each. The startup
quota log includes these 21 when the paper run is on.

**7. Switch and view.** On/off is `paper_swing_enabled` (default off),
shown as "Swing paper trading" in Strategy Settings (ADR-178). The record
is Admin -> Paper Trading, super admin only, read only: the statistics
next to the backtest, by pair and direction, the rejection counts, and
every row.

**8. The comparison baseline is the backtest on Twelve Data's own candles.**
Validated before deployment (2026-09-19), because Twelve Data's candles
differ from the MT5 candles ADR-181 used in three ways:

- **H4 grid:** 01:00 UTC in summer, 00:00 UTC in winter (MT5: always 00:00).
- **D1 day:** labelled 00:00 UTC but closing about 20:00 UTC in winter and
  21:00-22:00 UTC in summer (MT5: 00:00-24:00 UTC; MT5's clock was checked
  to be UTC - H1 closes agree with Twelve Data's to a median 0.8 pips at
  offset 0, 3+ pips at any other).
- **Weekend bars:** Twelve Data has Saturday/Sunday forex bars - on H4 since
  January 2026, on D1 intermittently before that. MT5 has none.

So the backtest was re-run on Twelve Data's full history (H4 from
2024-03-01, D1 from 2023-06-02, fetched through the production provider,
12 requests), with exits on the same H4 bars and the same fixed spread and
swap as paper. The paper service, fed the same candles bar by bar through a
database as the live task would, reproduces it exactly: the same 108 trades
(time, pair, direction, outcome), R equal to 0.0001, and the same 624
setups not taken for the same reasons.

| | Trades | Win % | Avg | Total | Max DD | PF |
|---|---|---|---|---|---|---|
| **Twelve Data candles (the baseline)** | 108 | 27.8 | +0.086R | +9.3R | 28.5R | 1.11 |
| Twelve Data, same window as ADR-181 (from 2024-07-17) | 99 | 27.3 | +0.025R | +2.4R | 28.5R | 1.03 |
| Twelve Data, weekend bars removed (diagnostic) | 107 | 29.0 | +0.154R | +16.5R | 23.4R | 1.21 |
| MT5 candles (ADR-181) | 91 | 30.8 | +0.23R | +20.9R | 19.9R | 1.32 |

**On the data paper trading receives, the backtest is close to
break-even.** Most of ADR-181's result does not survive a change of data
feed; weekend bars explain only part of the gap. The paper page compares
against the Twelve Data row and shows the MT5 row for reference.

No look-ahead: pivots are computed on bars up to the decision bar only; a
bar counts as closed only one bar length after it opened, which for Twelve
Data's D1 is hours after it actually closes; exits use only bars opening at
or after the entry. Twelve Data sometimes returns a bar followed by a gap
of more than 4 hours (8 times in 2.5 years on EURUSD: holidays, a few
weekends); the rules treat it as a 4-hour bar, the same in backtest and
paper.

Consequences

- **8-12 weeks is about 7-10 trades.** At 0.86 a week, the paper
  period cannot, by itself, confirm or rule out an edge of +0.1 to +0.2R
  per trade: with a spread of about 2R per trade, ten trades leave a
  standard error of roughly 0.6R. What it *can* show: that the live data
  produces setups at the backtested rate, that the recorded levels match
  what a chart shows, and whether results fall far outside the backtest's
  range (for example, ten straight losses). The evaluation at the end of
  the period will say so plainly, and extending the period is the likely
  honest recommendation.
- The paper result is net of estimated costs, not a broker fill. Slippage
  and a spread wider than the median at news times are not modelled.
- EUR, GBP and JPY calendar events do not affect the paper trades: the
  news filter belongs to the live pipeline, and ADR-181's rules had none.
- Nothing is sent anywhere, so a bug here cannot lose money; it can only
  make the record wrong, which is why the rules are pinned by tests and by
  the backtest replay.

Alternatives Considered

- **Writing paper signals into `signals` with a flag.** Rejected: the EA,
  Telegram and the signal pages all read that table; one missed filter
  would send a paper trade to a real account.
- **Activating the pairs and switching the pipeline per symbol.** Rejected
  for now: it would also collect every timeframe for them (well over the
  free quota) and run the H1 strategy engine on them.
- **H1 candles for exact backtest parity.** 72 more requests a day - over
  the free plan's remaining headroom. H4 exits were shown not to change
  the result.

---


# Review Policy

Review ADRs:

- Before major releases
- When introducing new infrastructure
- When replacing providers
- When changing AI models
- During annual architecture reviews

# ADR-183

Title

SMC-ICT-CRT-v1 Runs as Its Own Production Path, and Replaces BBMA-v1

Status

Accepted - the operator's decision on 2026-09-23, with the negative
backtest known and accepted as a deployment risk.

Context

smc-ict-crt-v1 was specified, frozen and backtested as research
(`research/smc_ict_crt_v1/`, immutable, sha256-pinned in
BASELINE_FROZEN.md). Over 24 months of Exness XAUUSDc data it produced
2,168 CRT candidates and 198 trades; excluding the two known
specification defects, 151 valid trades, 16.6% win rate, -36.49R net,
profit factor 0.73, worst drawdown 36.49R. **It has no demonstrated
positive expectancy.** The operator has read that result and chosen to
replace BBMA-v1 with it in production anyway.

The frozen rules do not fit the existing signal pipeline. Routing them
through it would add an M1 confirmation the specification does not have,
a 24h pending expiry instead of its 12h one, a 168h force-close it does
not have, seven generic risk gates it does not have, and BBMA's own
pricing instead of the CRT levels. Each of those would change the
strategy. The operator's instruction was explicit: reproduce v1, do not
resolve a conflict by adding an existing production rule to it.

Decision

SMC runs as an **isolated production path** of its own:

- `app/services/smc_crt/rules.py` is a byte-for-byte copy of the frozen
  research module. `tests/test_smc_crt_parity.py` fails if it ever
  differs from the recorded sha256, so the production path cannot drift
  from v1.
- `app/services/smc_crt/service.py` holds the state machine
  (NO_SETUP -> CRT_ANCHOR_CONFIRMED -> RAID_CONFIRMED ->
  WAITING_FOR_M5_MSS -> MSS_CONFIRMED -> ENTRY_ZONE_CONFIRMED ->
  SIGNAL_CREATED, with EXPIRED/CANCELLED/TRADED terminal). Every
  transition is stored and logged.
- `smc_setups` (new table) is the memory: one row per evaluated setup,
  rejected ones included with their real reason, so a restart resumes
  instead of re-deciding.
- Closed candles are enforced **inside this path** (`closed_only`), not
  in the shared repository: BBMA's reads are deliberately unchanged, so
  ADR-180 is not needed for this deployment.
- The signal is written **ACTIVE**, never DRAFT, so the M1 confirmation
  task - which only looks at drafts - never sees it. Its confirmation is
  the M5 shift, as the specification says.
- The 12h expiry is enforced by this service, which cancels its own
  unfilled signal well before the generic 24h TTL could apply. A filled
  trade is left alone: it exits at its stop or the opposite CRT boundary
  and at nothing else.
- Entry, stop, target and R:R come from the frozen rules, never from
  `candidate_setup_builder`.
- News is recorded as `NEWS_UNKNOWN` whenever the data is unavailable,
  never as "no news".
- `smc_enabled` (runtime setting, default off) is switched on in the same
  change that adds `bbma` to `disabled_strategies`, so the two strategies
  are never both live.

Consequences

- The strategy in production is the strategy that was backtested, which
  is the point. Its expectancy is negative on that history, which the
  operator accepts; the first deployment is one controlled 0.01-lot live
  trade, after which the EA returns to dry run.
- A second production decision path now exists. It shares the candle
  tables, the signals table and the EA feed, and nothing else. BBMA's
  code, data and history are untouched and remain replayable.
- The generic 168h read-time rule still applies to a filled SMC signal's
  *display* status. It cannot close a position: the EA only ever deletes
  unfilled pending orders. The trade itself still exits at its stop or
  target at the broker. Excluding SMC from that read-time rule would mean
  editing a shared pure function, which this ADR deliberately does not do.
- Exits are detected from M1 candles by the existing monitor, where the
  research simulated them on M5. Stop and target levels are identical;
  only the detection granularity differs, and it is finer, not looser.

Addendum 2026-09-25 - execution plumbing (production audit D1-D4)

Operator-approved. Plumbing and execution safety only: the frozen rules,
`rules.py` (sha256 6363cdb6...9134) and every decision they make are
unchanged, and research/production parity was re-run on production
candles with identical decisions, entries, stops, targets and R:R.

- D1 - each created signal is handed to Telegram delivery once, only
  after the database commit. A Telegram failure is logged; it never rolls
  back or re-creates the signal.
- D2 - after the rules decide, an order a broker cannot hold (BUY needs
  SL < entry < TP, SELL needs TP < entry < SL) is not published: the
  signal is kept for audit as CANCELLED with reason
  `SMC_SIGNAL_REJECTED_BY_EXECUTION_SAFETY`, an audit-log row is written
  and the setup moves to the new state `EXECUTION_REJECTED`. The EA feed
  also refuses any signal with such geometry, for every strategy.
- D3 - an execution rejection is never a trade or a loss: never TRADED,
  STOPPED_OUT or SUCCESSFUL. A live EA `order_rejected`/`order_skipped`
  on an ACTIVE smc signal cancels it with reason
  `SMC_SIGNAL_REJECTED_BY_EXECUTION`. Operators are told on Telegram that
  no order was sent and that it is not a trade and not a loss. TRADED
  records whether a live broker position existed.
- D4 - a rejected signal is CANCELLED, so it never counts toward the one
  open trade. Only ACTIVE (pending order) and TRIGGERED (open position)
  block the next setup.
- Migration e7a4c19b3d52 adds only the `EXECUTION_REJECTED` label to
  `smc_setup_state` (PostgreSQL cannot drop an enum label, so its
  downgrade is a no-op).

Addendum 2026-09-25 - H4 history for key levels (production audit D8)

Operator-approved, data availability only. The frozen key-level rule
considers every confirmed H4 swing before the anchor with no lookback limit;
the former 200-candle H4 read dropped levels research uses (the 2026-09-24
05:00 BUY needed a swing from 2026-06-11, 603 candles back). The service now
reads all stored H4 candles stamped at or before `now` (the forming candle is
still excluded) and feeds them to the unchanged rules, while evaluating only
the latest 199 H4 raids - the span the old read covered - so no setup record
is back-filled for old anchors and no resolved setup is re-decided. M5 stays
at 1500 candles. Research/production parity on production candles: zero
decision, direction, entry, stop, target or R:R differences over 10 days
(apart from the existing NO_MSS / SETUP_EXPIRED label).

Addendum 2026-09-25 - decide on final candles only (production audit D9)

Operator-approved; data correctness, not a rule change. The collector
stores the forming candle and rewrites it in place, and `closed_only`
checked only the timestamp, so a candle whose period had ended could still
hold values from before its close. Production first wrote H4 at minute 44
of the candle and M5 247 s into it and rewrote them only a run later: every
decision at the close read partial values. The 2026-09-25 01:00 BUY setup
was built on its raid candle's 05:44 snapshot; the final candle swept both
sides of the anchor and is no CRT. M5 closes moved by up to 3.37 on re-fetch.

- `price_candles.fetched_at` (migration b2d6f0a8c914, nullable, no
  backfill) records when the request that last wrote a row was made,
  stamped before the request so it never claims a later moment.
- The SMC path uses a closed candle only once it was fetched at or after
  its close plus a 2-minute publication lag (measured on production M1).
  The newest closed candles that are not final are left out until the
  fetch that finalises them; a late or missed fetch keeps them out.
- M5 is collected at minute 3 after each close (`3-58/5`, 288 runs a day
  as before) and H4 at minute 3 of both the summer and winter boundary
  hours (12 runs a day instead of 6; 757 of 800 daily requests projected);
  `smc.run` moves to minute 4 (`4-59/5`). H1, M15, M1 and every other
  timeframe are unchanged.
- The frozen rules, `rules.py` and D1-D8 are unchanged; decisions come
  about 4 minutes after the close instead of at it.

Addendum 2026-09-29 - a live order that ended without a fill (production audit D10)

Operator-approved; execution plumbing only. Signal 400ee027 (2026-09-28
22:09) was placed live; the broker ended the order at 00:18:28
(`order_cancelled`, "rejected by the broker after it was placed"). Nothing
handled that event, so the signal stayed ACTIVE, the M1 monitor marked it
TRIGGERED from candles at 00:19, and it held the one-trade capacity - every
later setup became REJECT_OPEN_TRADE - for a trade the account never had.

- A live `order_cancelled` on an smc-ict-crt-v1 signal that is ACTIVE, or
  TRIGGERED from candles only (no live `position_opened` ever reported),
  cancels it: the EA never places an order for the same signal twice.
- The broker ending the order ("rejected by the broker after it was
  placed", "expired at the broker", "cancelled outside the EA") is an
  execution rejection on the D3 path (setup EXECUTION_REJECTED); the EA
  withdrawing its own pending order is an unfilled cancel (setup
  CANCELLED). Neither sends a subscriber message; the operator keeps the
  EA's own alert.
- A signal with a live broker position is never touched by a
  cancellation. Dry-run events and other strategies are unchanged.
- No migration, no rule change. 400ee027 itself is corrected separately.

---

# ADR-184

Title

A Server-Side One-Live-Order Canary Puts an EA Token Back in Dry Run

Status

Accepted - operator-approved on 2026-09-29, built disarmed; arming it is a
separate, audited decision.

Context

The one-live-trade test of smc-ict-crt-v1 (ADR-183) relied on
`canary_guard.sh`, a polling script run from a Claude session on the
operator's PC. It stopped whenever that session ended. On 2026-09-28 the
first live trade (c31527f6) opened and closed while the guard was down, so
nothing returned the EA to dry run, and the EA placed a second live order
(400ee027) - the one-trade rule broken. The broker happened to cancel it.
`max_open_trades = 1` does not help: it limits concurrent positions, not
the number of trades.

Decision

- A runtime setting `ea_one_live_order_canary` (ADR-178's
  `system_settings` overlay, group "pipeline"), default **off**. Arming
  and disarming by hand go through the Strategy Settings page like every
  other runtime setting, audited as `runtime_setting_changed`.
- When the backend stores a newly reported **live** (`dry_run = false`)
  `order_placed` or `position_opened` event while the canary is armed, the
  same request, in one transaction:
  1. disarms the canary (row set to off, audited `runtime_setting_changed`
     with no actor and reason "tripped by the first live order"), and
  2. switches the reporting token to `dry_run = true` through
     `EaService.update_settings` - the Settings page's own path: lot,
     max open trades, pause and slippage are kept, `settings_version` is
     bumped, and `ea_settings_updated` is audited. The lot is capped at the
     terminal's reported `MaxLotSize`, as `ea_revert.py` did.
- The canary reads its own `system_settings` row under a row lock, not the
  30-second settings cache, so two batches reported at once trip it
  exactly once and a fresh arm is honoured at once.
- Dry-run events, duplicates of stored events, other event types, and
  every event while the canary is off change nothing.

Consequences

- Nothing depends on a process staying alive: the state is a database row
  and the trigger is the EA's own report. A restarted backend, worker,
  server or operator PC changes nothing; an event reported after a
  backend outage (the EA re-sends until accepted) still trips it.
- The EA picks the change up on its next feed poll (InpPollSeconds,
  10 s). An order already at the broker is not withdrawn; a second order
  is possible only if a second signal reaches the EA inside that poll
  window - one smc signal at a time and the D4 one-trade check make this
  very unlikely, but not impossible.
- It is token-wide: any live order from that token trips it, whichever
  strategy sent the signal.
- `canary_guard.sh` is superseded for arming a live test; it may still be
  run as a second, independent check.

---

# ADR-185

Title

SMC-ICT-CRT v2 Design A Replaces v1's XAUUSD Signal Generation - an Operator
Decision After a Failed Backtest

Status

Accepted - operator decision, 2026-10-09. Experimental. The design's
pre-registered study did not pass; this records the decision to run it
anyway, with the EA in dry run.

Context

- `research/smc_ict_crt_v2_3signals/` pre-registered four v2 designs
  (2026-10-06) for "up to 3 XAUUSD signals a day". None passed its frequency
  or quality criteria. Design A - v1's CRT structure on H1 ranges, R:R >= 2 -
  measured 0.57 signals/day and -41.59 R (PF 0.75) over 24 months of MT5 data,
  after the two v1 defect fixes it adds. That verdict stands; nothing here
  turns it into a pass.
- The operator first declined deployment, then (2026-10-09, directly in the
  implementing session) asked for production to use design A in place of
  SMC-ICT-CRT v1 (ADR-183), keeping the EA in dry run.
- Production reads Twelve Data, which quotes XAUUSD 24/7 including
  low-activity weekend quotes (median M5 range 0.25 against ~3.6 on weekdays,
  2026-08/10), whereas the study used the execution broker's candles, which
  never exist while the broker is closed.

Decision

- A separate path, `app/services/smc_crt_v2/` with its own table
  `smc_v2_setups`, task `smc_v2.run` (every 5 minutes, minute 4) and runtime
  switch `smc_v2_enabled` (default off). Strategy identity
  `smc_ict_crt_v2_a`. v1's code, table, P20 and records are not changed.
- Design A exactly as frozen: H1 CRT anchor and raid, close back inside, key
  level within 0.10 x ATR(H1,14), first M5 close beyond the confirmed swing,
  FVG -> OB -> MSS entry, stop at the raid extreme +/- 0.10 x ATR(M5,14),
  target the opposite H1 boundary, R:R >= 2.0, expiry 3 H1 candles, reject
  reversed geometry (C10) and a modelled 0.26 spread above 10% of the stop
  (C11), at most one signal at a time (C13) and three per broker trading day
  (C14). The frozen v1 primitives are imported, not copied.
- Live data admission (new; not strategy thresholds):
  - only final M5 candles (ADR-183 D9), from broker-open periods: daily
    17:00-18:00 New York and Friday 17:00 to Sunday 18:00 New York are
    excluded - verified against 541,441 Exness M5 candles (2019-2026), none of
    which falls inside;
  - an H1 candle counts only with exactly its twelve on-grid M5 candles;
  - any other missing candle is a data gap; a decision whose own inputs
    cross one is recorded DATA_INCOMPLETE, never published; a gap after a
    decision does not undo it;
  - a setup waits for its M5 shift until expiry instead of being closed
    early; NO_MSS is concluded only from a complete, gap-free window.
- Publication: decision time and publication time are recorded separately.
  A decision older than 10 minutes (the D9 lag plus one missed run) is not
  published. The one slot counts pending and open signals of v1 and v2, so a
  remaining v1 signal blocks v2. Publication is serialised by a PostgreSQL
  advisory lock; the setup identity (asset, strategy, design, timeframe,
  anchor) and the signal link are unique.
- v2 publishes nothing while `smc_enabled` (v1) is on. The live-EA rules of
  ADR-183 D3/D10 (execution rejections, EA-cancelled orders) apply to v2
  signals too. The website labels v2 confidence "Rule-based - No Score".

Consequences

- Activation is a settings change, in this order: confirm the EA token is in
  dry run (set and effective); wait until no v1 signal is ACTIVE or
  TRIGGERED - nothing is cancelled or closed to make room; set
  `smc_enabled = false`; then `smc_v2_enabled = true`. Rollback is the
  reverse; v2's records and table stay.
- Expect few signals: the study measured 0.57/day on broker data, and data
  admission is stricter than the backtest (on the broker's 24-month history,
  42 of 323 qualified setups became DATA_INCOMPLETE, mostly holidays and the
  broker's irregular closures, which are not modelled). The cap of three is
  a ceiling, not a target.
- Market holidays are not modelled: a missing candle on a holiday is a data
  gap, the conservative side.
- No Twelve Data requests are added: v2 reads stored M5 candles only.
- A live (non-dry-run) test needs its own decision, including the EA's
  `max_open_trades` and the ADR-184 canary.

# ADR-186

Title

The Hourly H1 Job Keeps Analysing an Asset That Has a Signal Open, Without
Signalling It Again

Status

Accepted - operator request, 2026-10-23.

Context

- The hourly job skips an asset entirely while a signal for it is open: a
  live trade, or a draft inside its confirmation window (ADR-088/125/137/166).
  That gate exists so a second signal is never stacked on an open one.
- Skipping also stops the analysis. While a trade stays open - for hours or
  days - the AI Analysis page shows no new reading, and the operator twice
  took that for a fault (2026-10-16, 2026-10-23).

Decision

- The scheduled H1 job (`signals.generate_for_watchlist`) still never
  creates a signal for an asset with one open. It now runs and stores the
  analysis anyway, with the warning "Analysis only - not sent as a signal:
  this asset already has a signal open (one trade at a time)."
  (`SignalEngine.analyse_only`; `AIOrchestratorEngine.generate` takes
  `extra_warnings`, which change nothing but the stored warnings.)
- The tight M5 job (ADR-176) keeps skipping, as before. Nothing else changes:
  the gate itself, drafts, confirmation, replacement (ADR-168), monitoring,
  Telegram and the EA feed.

Consequences

- The analysis history stays hourly. An analysis made while a trade is open
  may read BUY or SELL; its warning says why no signal followed.
- The OpenAI calls for an asset are the same as when no trade is open:
  narration on every hourly run, risk review only on BUY/SELL.

# ADR-188

Title

Market Data Closes Its Own Gaps After Downtime, and Tells the Operator When
Prices Stop

Status

Accepted - operator request, 2026-11-06, after the 2026-11-05 outage
(docs/27 section 10.1).

Context

- Production went offline on 2026-11-05 at about 03:05 UTC (AWS billing
  suspension) and was rebuilt on 2026-11-06 from the nightly dump.
- **Nobody knew for about a day.** Nothing in the app reports that prices
  have stopped arriving: the EA watch (ADR-170) covers the terminal, and
  ingestion health (ADR-139) covers news and the calendar, both only on the
  admin page.
- **The gap did not close.** Each collection run fetches a fixed window
  (`lookback_for`, ADR-171: about five candles or three runs). After the
  restore, M1 and M5 were current within minutes, but H1 ended at
  5 Nov 02:00 and would have stayed a day short forever: the chart showed
  4129.59 against a live 4046, and the hourly AI engine would have read
  that hole as history. It was backfilled by hand (2,593 candles, M1-D1).
  The same hole follows any worker outage longer than the window.

Decision

1. **A run starts from the newest stored candle when that is older than
   its normal window** (`market_data_tasks.collection_start`). It is capped
   so one request never asks for more than a provider returns: 4,500
   candles (under Twelve Data's 5,000; M1 about three days) or 7 days,
   whichever is shorter. The cap never shortens the normal window (W1, MN).
   With nothing stored, the normal window is used, as before.
   - Still one request per run: the quota projection (ADR-140) is unchanged.
   - Upserts stay idempotent (docs/06 section 16).
2. **A stale-price alert** (`market_data.watch_freshness`, every
   `MARKET_DATA_WATCH_INTERVAL_SECONDS`, default 300).
   - For each active asset, if the newest M1 candle is older than
     `MARKET_DATA_STALE_ALERT_MINUTES` (default 90) and the market was open
     for that whole time, super admins get "PRICES STOPPED" on Telegram,
     once per episode, and "PRICES BACK" when candles return.
   - 90 minutes clears gold's daily one-hour break and the first stretch
     after the Sunday reopen (an hour later than the session rules' 22:00
     in winter).
   - Same delivery rules as the EA watch: super admins only, no-op while
     Telegram is unconfigured, and the marker is written only after a
     successful send, so a failed send is retried.
   - The per-asset marker lives in Redis like ingestion health, no
     migration. An unreadable marker skips the asset for that run rather
     than risking an alert every five minutes.

Consequences

- A restored or restarted server catches up on its first run of every
  timeframe; a gap longer than the cap still needs a manual backfill.
- Weekend and holiday runs re-request from Friday's last candle: a bigger
  response, the same request count.
- The alert cannot report its own server being down - the worker would be
  down with it. An outside uptime monitor is still needed for that.
- Market holidays the session rules do not know (ADR-066) can produce one
  false "PRICES STOPPED", followed by "PRICES BACK" at the reopen.

Alternatives Rejected

- **A bigger fixed window.** Every run would fetch days of data to cover a
  rare outage, and still miss one longer than the window.
- **A one-off backfill script in the runbook.** It relies on someone
  remembering it; it was forgotten on this rebuild until the chart looked
  wrong.
- **Storing the alert marker in a new table.** A migration for one flag
  per asset that is safe to lose.

# ADR-189

Title

Confidence Is Shown as an Evidence Score, Not a Percentage

Status

Proposed - 2026-12-10, awaiting the operator's decision. Presentation only:
no score, weight, threshold, gate or stored value changes.

Context

- `Signal.confidence` and `AIAnalysis.confidence_score` come from
  `AnalysisConfidenceEngine`: a hand-weighted sum of how far the engines
  agree (docs/45 section 7). Its weights and level bands are "starting-point
  thresholds ... not tuned against real outcomes" (docs/45 section 6).
- It is shown to users as a percentage ("78%", a gauge filled to 78, "78%
  confidence", Telegram "Confidence : 78%"). People read that as a 78% chance
  the trade works. Nothing supports that reading.
- ADR-174's hand query (28 fills) suggested win rate falls as confidence
  rises. An exploratory check on a year of AI-engine replay trades on Exness
  gold (research/ai_engine_v1/runs/year_exness, about 840 closed trades in
  four overlapping variants) found no relation: correlation of confidence
  with trade R between -0.08 and 0.00 in every variant, and the 70+ band
  never the best (report/20261210-signal-confidence-debate-report.md).
  That data was already used, so it decides nothing about gates; it is
  enough to stop presenting the score as odds.
- Rule-based strategies (smc-ict-crt-v1, v2 design A) have no score and are
  already shown as "Rule-based" (branch fix/v2-confidence-band).

Decision

- Wherever a person sees the analysis confidence, it is shown as an
  **evidence score level**, never a percentage:
  - label "Evidence score", value the existing `ConfidenceLevel` (docs/45
    section 6): Very high / High / Moderate / Low / Very low;
  - a short note on first use: "How strongly the analysis engines agree.
    Not a probability; not yet validated against trade results.";
  - the raw 0-100 number stays visible to super admins only (admin
    performance page, ADR-174), where it is studied.
- Surfaces: signal card and signal page, AI analysis summary gauge, market
  detail panel, the XAUUSD analysis dialog, and the Telegram trade-setup
  field (`message_sections.confidence_text`). The market-regime card's
  confidence (`RegimeConfidenceEngine`, ADR-049) is a different score and
  is out of scope.
- The level comes from the backend's `confidence_level` where the response
  carries it. Where it does not (`SignalResponse` carries only the number),
  the response gains `confidence_level`, computed by the backend's own
  `_LEVEL_BANDS`; the frontend never reimplements the bands.
- Rule-based signals keep "Rule-based".

Consequences

- No signal, gate, ranking or stored value changes; only wording and one
  derived response field. Reversible by reverting the presentation.
- Users lose a precise-looking number that had no measured meaning.
- A real win probability can return only through a separate ADR, after a
  pre-registered calibration study passes on an untouched time holdout
  (at least 200 resolved trades with at least 50 wins and 50 losses, Brier
  score better than the base rate with a 95% block-bootstrap interval
  above zero, prespecified reliability), with expected net R shown beside it.
- The three places the score acts on decisions (20 points of the strategy
  score, trend following's >= 65 requirement, the AI engine's WAIT on
  LOW/VERY_LOW) are unchanged here; they are judged by a registered shadow
  comparison and changed, if at all, by their own ADR.

Alternatives Rejected

- **Keep the percentage with a disclaimer.** A large "78%" outweighs small
  print; the misleading part is the number itself.
- **Invert or retune the score now.** That would fit the 28-fill sample or
  the already-used replay year.
- **Hide confidence entirely.** The level still tells a user whether the
  engines agreed or conflicted, which is true and useful.
