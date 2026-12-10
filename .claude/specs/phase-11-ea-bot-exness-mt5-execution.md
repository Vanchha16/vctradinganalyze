# Build Spec — Phase 11: Automated Trade Execution ("EA Bot") via Exness/MT5

**Status:** DRAFT — planning only. Not approved. Do not implement any part of
this spec until the operator explicitly approves it, in a fresh message,
after reading the final version of this document.

**Trigger:** Operator asked to build an "EA Bot" — a system that places real
orders automatically, not just generates signals (2026-08-12). Confirmed
scope: single account the operator controls (not per-user brokerage
accounts). Broker choice **changed mid-planning**: originally OANDA, then
changed to **Exness, via MetaTrader 5** (2026-08-12) — a materially
different integration shape, covered in §2.

**⚠️ REAL MONEY, NOT DEMO — explicit operator override (2026-08-12).**
This spec was originally planned demo-account-first as a hard constraint.
The operator has since explicitly stated: *"let use real account"*, and
after being shown the account they'd registered was on a server named
`Exness-MT5Real19` (not a demo/trial server) and being asked to confirm
given that **zero code exists or has been tested at all yet**, confirmed
again: *"Yes, I understand the risk — use the real account."* This is
recorded here as an explicit, informed decision — the operator was told
directly that the first-ever execution of this untested pipeline would be
against real funds, with no prior demo validation, and chose to proceed
anyway. Every other safety guardrail in this spec (kill switch off by
default, max 1 position, 3% risk cap, XAUUSD-only, §12's added dry-run
requirement) stays in place, unweakened, specifically *because* real money
is now involved from the very first test, not despite it.

**Reverses a standing decision.** `docs/01_REQUIREMENTS.md` §3 and
`docs/51_SIGNAL_ARCHITECTURE.md` §10 both state, as an explicit prior user
constraint: *"The system will NOT execute trades automatically."* The
operator has now explicitly reversed that for this phase. This spec's own
scope (§3) stays deliberately narrow — single operator-owned account, no
per-user brokerage access — specifically so this reversal is the smallest
version of itself, not an open door to the *other* excluded item (`docs/01`
§3: "Manage user brokerage accounts"), which remains excluded unless the
operator separately, explicitly reverses that too.

---

## 0. Hard constraints — read before anything else

1. **Never read, write, or run anything outside `E:\VideCode\ClaudeTrading_ChatGPT`.**
2. **Read `CLAUDE.md` at the repo root first and obey it.**
3. **Do not implement, commit, or deploy anything from this spec until the
   operator says so explicitly**, in a fresh message, after reading the
   final version of this document.
4. **Real Exness account (`Exness-MT5Real19`), explicitly confirmed by the
   operator (see banner above) — not demo.** Every order this system ever
   places moves real money from the very first execution. §12 adds a
   mandatory dry-run requirement specifically to compensate for skipping
   the demo-validation phase — do not skip §12 as "redundant caution,"
   it is the only remaining safety net between untested code and real
   funds.
5. **Read the real, current Terms of Service for both Exness and whichever
   bridge service is used (§2) before writing any integration code.** A
   prior "OANDA ToS finding" was referenced elsewhere in this repo's
   history (`phase-10a-massive-provider-migration.md` line 376, as a
   precedent) but its actual content is **not recorded anywhere
   retrievable in this repo**. That finding was about OANDA specifically
   and may not transfer to Exness/MetaApi, but the underlying lesson does
   — read the real, current terms fresh for *this* broker and *this*
   bridge. This matters more, not less, now that real money is involved.
6. **A hard kill switch, off by default.** A single settings flag (e.g.
   `EXECUTION_ENABLED: bool = False`) must gate every order-placing code
   path. Default `False` in every environment including production, until
   the operator explicitly flips it after §12's dry-run passes cleanly.
7. **Never expose the Exness account login/password or the bridge
   service's API token.** Same handling as every other vendor credential
   in this codebase (`TWELVE_DATA_API_KEY` etc.) — `.env`-sourced, never
   logged, never printed, never committed. An MT5 account password
   controlling a **real-money** account is one of the most sensitive
   secrets this codebase will ever hold — treat it accordingly; raise
   with the operator during implementation whether it belongs in the same
   flat `.env` file as everything else or needs tighter handling (e.g. a
   secrets manager) rather than deciding silently.
8. **Keep the project buildable after every change** (existing rule) — this
   is additive (new module, new table, new task), not a rewrite of
   `SignalEngine`/`AIOrchestratorEngine`/the strategy engines. None of
   those are touched by this spec.
9. **`EXECUTION_ENABLED` may only ever be flipped to `true` by the operator,
   after personally reviewing §12's dry-run output.** Not the builder, not
   as part of a "deploy and enable" step — a separate, later, explicit
   operator action once they've seen proof the pipeline computes correct
   orders.

---

## 1. What already exists (read before designing anything new)

- **`SignalEngine.generate()`** (`app/services/signal_engine.py`) — thin
  wrapper over `AIOrchestratorEngine`, persists a `Signal` row only for an
  actionable BUY/SELL (never WAIT). This is the trigger point for
  execution (§4) — no new decision logic, this spec only adds "and also
  place the order" after a `Signal` already exists.
- **`RiskManagementEngine`** — already computes stop-loss/take-profit
  distances, risk/reward validation, and a qualitative risk level. It does
  **not** currently compute a position *size* in lots backed by real
  account equity — nothing in this codebase has ever needed to, since
  signals were display-only. This is the one genuinely new piece of
  domain logic this spec requires (§5), and — given §0.4 — the single
  highest-stakes piece of new code in this entire spec.
- **`Signal.status` lifecycle** (`SignalStatus`: DRAFT/ACTIVE/TRIGGERED/
  EXPIRED/CANCELLED/CLOSED/SUCCESSFUL/STOPPED_OUT) — ADR-137 already
  treats an `ACTIVE` signal as *"a pending order, not a live trade"* and
  `TRIGGERED` as a live trade being monitored for SL/TP. This maps
  cleanly onto MT5's own pending-order model (§4) — this spec reuses that
  existing state machine rather than inventing a parallel one.
- **`signal_monitoring_tasks.py`** (`monitor_active_signals_task`, every
  60s) — currently the *only* source of truth for whether a signal has
  triggered/closed, simulated from our own M1 candle data. Once real
  orders exist, MT5's own fill/close events (surfaced through the bridge,
  §2) become a second, more authoritative source of truth for the same
  transitions on execution-enabled signals (§6) — this spec must not
  leave two disagreeing sources of truth unreconciled.
- **`app/dependencies/market_data.py`'s provider-factory pattern**
  (`_PROVIDER_FACTORIES`, `RateLimitedProvider` wrapping) — the
  established convention for adding a new external vendor integration in
  this codebase. The new MT5 execution provider should follow the same
  shape: an interface (`OrderExecutionProvider`), one concrete
  implementation (§2's bridge-specific class), assembled via
  `app/dependencies/execution.py`.
- **`scripts/run_dev.py` / `scripts/local_env.py`'s safe-mode pattern** —
  local dev must default to execution disabled/mocked, same as market
  data/news/telegram already do, for the same reason (a past real-quota
  incident, BACKLOG §11/§16). A `MockExecutionProvider` is required for
  local dev and tests, mirroring `MockMarketDataProvider` — this matters
  even more now: local dev must never be capable of accidentally touching
  the real Exness account.

---

## 2. Why not a direct connection, and the bridge decision

**MetaTrader 5 has no cloud REST API of its own.** The official
`MetaTrader5` Python package only works by talking to an actual MT5
terminal application running on the *same Windows machine* — it cannot be
called remotely the way OANDA's v20 REST API could have been. This
project's production server is Ubuntu Linux (confirmed via direct SSH
access this same session), so a direct connection doesn't drop in without
a bridge of some kind.

**Decided (operator, 2026-08-12): a cloud bridge service (MetaApi.cloud),
not a self-hosted Windows terminal.** A self-hosted bridge means standing
up and maintaining a *second* server (Windows updates, terminal-crash
recovery, RDP security, uptime monitoring), on top of the existing Ubuntu
production box, which this same session already demonstrated can silently
break for days without anyone noticing (the `MARKET_DATA_PROVIDERS=[]`
incident, 2026-08-07 to 2026-08-12). A managed cloud bridge trades a real
recurring fee for someone else owning that specific operational burden.

**Confirmed during planning (2026-08-12, live check against MetaApi's own
site, docs, real Python SDK source on GitHub, and the operator's own live
account-creation flow):**
- MetaApi advertises support for "any MetaTrader broker" (not an
  Exness-specific integration).
- Real pip package: **`metaapi-cloud-sdk`** (PyPI, current version
  29.1.1) — official Node.js, Python, and Java SDKs exist.
- **MetaApi's cloud service itself stores/holds the MT5 account
  login+password** — confirmed from the real SDK example
  (`examples/mt5/provisioning_profile.py`): the account is registered
  with MetaApi via `api.metatrader_account_api.create_account({'login':
  ..., 'password': ..., 'server': ..., 'provisioningProfileId': ...})`.
  Given §0.4, this means MetaApi now holds credentials capable of trading
  a **real** account — not a minor implementation detail. §0.5's ToS
  review is non-optional.
- Confirmed real method signatures from the actual example code
  (`examples/mt5/rpc.py`), directly matching this spec's planned design:
  - `connection.get_account_information()` — balance/equity source for
    §5's position sizing.
  - `connection.get_positions()` — for §3D's "already has an open
    position" pre-order check.
  - `connection.create_limit_buy_order(symbol, volume, open_price,
    stop_loss, take_profit, options)` — matches §4.1's decided "pending
    limit order with attached SL/TP" design almost exactly; a mirrored
    `create_limit_sell_order` should exist for SELL signals (confirm
    exact name during implementation, not assumed).
  - Connection lifecycle: `account.get_streaming_connection()` →
    `connection.connect()` → `connection.wait_synchronized(...)` before
    any read/write call — likely needs to be a persistent connection the
    provider keeps alive rather than reconnecting per call.
- **Pricing confirmed (operator, 2026-08-12, live in the MetaApi "Add
  Account" wizard):** usage-based, **$0.0126/hour for this one Forex API
  + MT5 account** (~$9.07/month, ~$110/year if left running
  continuously).
- **Account already registered by the operator** (2026-08-12): MetaApi
  account ID `7d607c2b-0dff-4bfe-a139-0b49de06e8b8`, type "MT5 : STANDARD
  CENT", server `Exness-MT5Real19`, region `london`, reliability `high`,
  currently `Disconnected`/`Draft` (not yet deployed — normal until a
  connection is actually opened). **"STANDARD CENT" matters for §5**:
  Exness Cent accounts denominate balance/trades in cents, not dollars —
  a displayed balance of e.g. "10,000" on a Cent account is real-money
  value of roughly $100, not $10,000. §7's pre-flight must confirm exactly
  how the bridge reports this account's balance (already cent-adjusted,
  or raw cents needing conversion) before §5's position-sizing math is
  trusted with real orders.
- **Confirmed (operator, via Exness support chat, 2026-08-13): algo/API
  trading is permitted** on this Standard Cent account, no restrictions
  specific to Cent accounts. Exness support's exact answer: EAs are "the
  official method for automated trading on MT5," any algo solution "must
  be compatible with the MT5 platform." Support also noted a local-terminal
  setting (`Tools > Options > Expert Advisors > Allow algorithmic trading`,
  plus `Allow DLL imports`/`Allow WebRequest` if needed, terminal restart
  required) — this instruction is written for locally-run EAs; MetaApi's
  cloud bridge connects to the broker server directly rather than through
  the operator's local terminal, so **confirm during §7 whether this
  terminal-side toggle has any bearing on a MetaApi-mediated connection,
  or is a no-op for this integration path** — not assumed either way.

**Instrument availability:** Exness (like most MT5 brokers) typically
offers forex, metals, *and* crypto CFDs on the same MT5 account — unlike
OANDA, where `BTCUSD` availability was uncertain.

**Confirmed real symbol name (operator, checked directly in the MT5
terminal's Market Watch, 2026-08-13): `XAUUSDc`** — the `c` suffix marks it
as the Cent-account variant, consistent with §2's "STANDARD CENT" account
type finding above. This is the exact string to hardcode wherever this
spec references XAUUSD (§3A, §4.3, §5, §7) — not `XAUUSD` or `XAUUSDm`.

---

## 3. Scope

**In scope:**
- **A.** Real Exness account order placement via MetaApi — a real pending
  limit order at the signal's entry price (§4.1), with attached SL/TP,
  for `XAUUSDc` only (§4.3, confirmed real symbol name — §2) once §7
  confirms algo-trading permission on the operator's actual account.
- **B.** A new `BrokerOrder` (or similarly named) table linking one row
  per placed order to its originating `Signal`, storing the bridge's own
  order/position/deal IDs, requested vs. filled price, and status.
- **C.** A new position-sizing calculation, reusing
  `RiskManagementEngine`'s existing stop-distance output, backed by real
  Exness account balance (fetched live via the bridge, not assumed,
  cent-account-aware per §2) and the operator-set 3% risk-per-trade
  figure (§4.2).
- **D.** The kill switch (`EXECUTION_ENABLED`) and a per-asset allow-list,
  both defaulting to fully disabled.
- **E.** Reconciling `signal_monitoring_tasks.py` so an execution-enabled
  signal's TRIGGERED/CLOSED transitions are driven by the bridge's real
  fill/close data, not the existing candle-simulated touch logic (§6).
- **F.** Admin-visible order/execution status (reuse the existing
  admin-panel patterns, e.g. `admin_system_service.py`'s shape) — an
  operator must be able to see every order this bot has ever placed
  without SSHing into the box.
- **G. (added — §12) A dry-run/shadow mode**: with `EXECUTION_ENABLED`
  still `false`, the full pipeline runs and logs exactly what order it
  *would* place (symbol, direction, lot size, entry/SL/TP, computed from
  real live account balance) without ever calling
  `create_limit_buy_order`/`create_limit_sell_order`. This is the
  compensating control for skipping demo validation (§0.4) — required,
  not optional, before `EXECUTION_ENABLED` is ever set `true`.

**Out of scope (explicitly, this phase):**
- Per-user brokerage accounts / trading on behalf of other users
  (`docs/01` §3's other excluded item — unchanged, not reversed by this
  spec).
- Any broker other than Exness, and any connection method other than
  MetaApi (§2) — no self-hosted Windows terminal this phase.
- Manually closing/modifying a live order from the dashboard (view-only
  per §3F this phase).
- Position sizing sophistication beyond a flat risk-percent model
  (no Kelly criterion, no volatility-scaled sizing, etc.) unless the
  operator asks for it later.

---

## 4. Open design questions — status

1. **Decided: real pending limit order at the signal's entry price**
   (operator, 2026-08-12), not an immediate market order.
2. **Decided: 3% of account balance per trade** (operator, 2026-08-12).
   Given §2's Cent-account finding, this 3% must be computed against the
   bridge-reported balance in whatever unit it's actually returned in —
   confirm during §7 whether that's already real-dollar-equivalent or
   needs cent-to-dollar conversion before the 3% math runs.
3. **Decided: XAUUSD only** (operator, 2026-08-12). Real Exness symbol
   name confirmed: **`XAUUSDc`** (§2, §7).
4. **Decided: max 1 concurrent open position, no daily-loss circuit
   breaker yet** (operator, 2026-08-12). Given real money is now involved
   from day one (§0.4), strongly recommend revisiting the "no daily-loss
   cap yet" part of this decision — flag back to the operator during
   implementation rather than silently building without one.
5. **Decided: MetaApi cloud bridge** (operator, 2026-08-12, §2) — account
   already created and registered against the real Exness account.

---

## 5. Part A — Position sizing (new domain logic)

New module, `app/services/execution/position_sizing.py` (naming
illustrative, confirm during implementation):
- Input: real Exness account balance (fetched live via the bridge, never
  assumed/cached long-term, cent-account-adjusted per §2/§7),
  `Signal.entry_price`/`stop_loss` (existing, already risk-validated by
  `RiskManagementEngine`), the 3% risk-per-trade figure (§4.2).
- Output: order size in MT5 **lots** (confirm the exact lot-size/
  contract-size convention for the specific XAUUSD symbol against the
  real bridge API and Exness's own contract specifications during §7's
  pre-flight — do not assume from general MT5 knowledge, since exact pip
  value and minimum lot step are broker/symbol-specific, and getting this
  wrong on a real account directly mis-sizes a real position).
- Must reject (no order placed, logged, signal stays `ACTIVE` un-executed)
  rather than guess if balance or stop distance is unavailable — same
  "never fabricate a price" discipline `candidate_setup_builder.py`
  already follows elsewhere in this codebase (§1). Given §0.4, "reject
  and log" is the only acceptable failure mode anywhere in this module —
  never a fallback default size.
- **Given real money, this module needs the heaviest unit-test coverage
  of anything in this spec** (§8) — every edge case (zero/negative
  balance, missing stop distance, cent-account conversion, lot-step
  rounding direction) must have an explicit test, not just the "happy
  path."

---

## 6. Part B — Reconciliation with existing monitoring

`signal_monitoring_tasks.py`'s `_monitor_pending_signals`/
`_monitor_triggered_signals` currently assume candle-simulated touch
detection is the only truth. For an execution-enabled signal, the
bridge's own order/position state is more authoritative (it's the actual
MT5 fill, not a simulation). Needs a clear, single rule for which source
wins per signal — recommend: if `BrokerOrder` exists for a signal, bridge
state drives its status transitions and the existing candle-based check
is skipped for that signal; otherwise, existing behavior is completely
unchanged. State this explicitly as an ADR once implemented — a real
behavioral fork in an existing, already-subtle piece of logic (ADR-137's
own same-candle-trigger-and-stop-out edge case — re-verify that edge case
still holds correctly once a second status-transition path exists).

---

## 7. Part C — Exness/bridge integration pre-flight (before writing provider code)

1. ~~Operator creates an Exness demo account~~ — **superseded by §0.4**:
   operator is using the real account already registered (MetaApi ID
   `7d607c2b-0dff-4bfe-a139-0b49de06e8b8`, server `Exness-MT5Real19`).
2. Operator confirms whether a free/trial MetaApi tier applies or the
   $0.0126/hour rate (§2) is what's actually being billed.
   **MetaApi API token generated and stored in `.env` (operator,
   2026-08-13)** — not shared in chat, per §0.7. Scope (read-only vs.
   trading-capable) to be verified during implementation before assuming
   it covers order-placement calls.
3. **Funded (operator, 2026-08-13): $1,000 real-money deposit** into the
   Exness-MT5Real19 account — balance is no longer $0.00. Confirm exactly
   how this account's **Cent** balance is reported through the bridge
   (§2/§4.2) — raw cents, or already converted — before §5 is trusted with
   real math. Given the Cent account type, expect the bridge/terminal to
   report a balance figure much larger than 1,000 (commonly ~100,000 for a
   $1,000 deposit) — §5's position-sizing module must not assume the raw
   reported number is already dollar-equivalent without verifying this
   against the real account during implementation.
4. ~~Confirm Exness's real symbol name for gold~~ — **done**: `XAUUSDc`
   (§2). ~~Confirm algo/API trading is actually permitted on this
   account~~ — **done**: confirmed via Exness support, no restrictions
   (§2). Still open: whether the local-terminal "Allow algorithmic
   trading" toggle Exness support mentioned has any bearing on a
   MetaApi-mediated (cloud, non-local-terminal) connection.
5. Confirm `create_limit_buy_order`'s (and its SELL counterpart's) exact
   parameter list and the lot-size/contract/pip conventions for the real
   XAUUSD symbol against MetaApi's actual current SDK docs.
6. Confirm the bridge's real API rate limits and size
   `RateLimitedProvider`'s wrapping accordingly, same convention as every
   other vendor in `app/dependencies/market_data.py`.

---

## 8. Testing plan

```
cd backend && uv run ruff check . && uv run mypy app && uv run pytest -q --cov=app --cov-fail-under=90
cd frontend && npm run typecheck && npm run lint && npm run build
```
Plus:
- `MockExecutionProvider`-backed unit tests for the position-sizing
  formula (§5) — cover every "reject, don't guess" path explicitly, and
  the cent-account conversion specifically (§2/§4.2).
- Unit tests for the reconciliation fork (§6) — an execution-enabled
  signal's status must never be advanced by both paths in the same tick.
- **§12's dry-run mode, run against the real account's real live balance,
  reviewed by the operator personally, before `EXECUTION_ENABLED` is ever
  set `true`.** This replaces the demo-account manual verification this
  spec would otherwise have relied on.
- Confirm `EXECUTION_ENABLED=false` (the default) results in zero bridge
  order-placement calls anywhere (read-only calls like
  `get_account_information` for dry-run purposes are fine) — verify by
  asserting no order-placement network call occurs in the default-config
  test run.

---

## 9. Explicitly deferred to a later, separate spec

- Per-user brokerage accounts (`docs/01`'s other still-excluded item).
- Any broker other than Exness, or a self-hosted Windows bridge instead
  of MetaApi (§2) — could be revisited later purely as a cost
  optimization, not required for this phase.
- Manual order management from the dashboard.
- A daily-loss circuit breaker (§4.4 flags this should probably be
  reconsidered given real money, but isn't yet a locked-in requirement).

---

## 10. ADR

Append to `docs/36_DECISION_RECORDS.md` once implemented (next number
after ADR-140). Must cover: the explicit reversal of `docs/01`/`docs/51`'s
prior "no auto-execution" constraint; the broker/bridge pivot from OANDA
to Exness+MT5 mid-planning (§2); **the demo-to-real-account override and
the operator's explicit, informed confirmation of it (banner above)**;
the limit-vs-market order decision (§4.1); the reconciliation rule (§6);
confirmed-vs-assumed Exness/bridge API specifics (§7); and §12's dry-run
mode as the compensating control for skipping demo validation.

## 11. Report back (once approved and built)

Confirm: algo trading is permitted on the real Exness account, and the
real XAUUSD symbol name; how the Cent account's balance is actually
reported through the bridge and how §5 handles it; which API specifics
were verified against real docs vs. assumed during planning and what
changed as a result; **the full dry-run output reviewed before
`EXECUTION_ENABLED` was ever discussed being set `true`**; that
`EXECUTION_ENABLED=false` provably makes zero order-placement network
calls; and any judgment call made that §4's open questions didn't already
resolve.

---

## 12. Mandatory dry-run mode (compensating control for §0.4)

Because this spec skips demo-account validation (§0.4, operator's explicit
choice), this section is not optional polish — it is the substitute safety
net.

- With `EXECUTION_ENABLED=false` (the only state that exists until the
  operator says otherwise, §0.9), the execution pipeline must still run
  end-to-end in a **dry-run mode**: fetch the real live account balance,
  compute the real position size (§5), compute the real limit price/SL/TP
  from the real signal, and **log the complete, exact order it would have
  placed** — then stop, without calling any order-placement method.
- This must run against the **real** account's real live balance (read-only
  calls only — `get_account_information`, `get_positions` — are safe and
  in scope even with execution disabled; only order-*placement* calls are
  gated by §0.4/§0.9).
- The operator reviews this dry-run output personally — real computed lot
  sizes, real computed prices, against the real account's real balance —
  before ever having the conversation about setting `EXECUTION_ENABLED`
  to `true`. This is the point where a position-sizing bug (§5) gets
  caught on paper instead of with a real order.
- Only after the operator has reviewed dry-run output and explicitly says
  so, in a fresh message, does flipping `EXECUTION_ENABLED=true` become
  something the builder may do.
