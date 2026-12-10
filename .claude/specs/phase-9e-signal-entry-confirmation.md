# Build Spec — Signal Entry Confirmation, Price Precision, and Delivery Cadence

**Status:** Approved, ready to build. Written by the planning session 2026-08-07.
**Severity: HIGH.** This fixes a live production defect that is broadcasting
incorrect trade signals to real Telegram subscribers right now.
**Executor:** builder / CLI session. Read this file in full before writing any code.

---

## 0. Hard constraints

1. **Never read, write, or run anything outside `E:\VideCode\ClaudeTrading_ChatGPT`.**
2. **Read `CLAUDE.md` at the repo root first and obey it.**
3. **You may commit. Do NOT push. Do NOT deploy.** The operator handles §2 and
   the eventual deploy.
4. **Do NOT read, print, or commit `backend/.env`.**
5. **Start the local backend only via `backend/scripts/run_dev.py api`.**
6. **Verification MUST include `ruff check .` and `mypy app`** — CI runs both.
7. **No migration should be needed** (§3.1). If you think one is, stop and report.

---

## 1. The defect, with proof

`app/services/signal_monitoring_service.py:26-31` evaluates stop-loss and
take-profit the instant a signal exists:

```python
if signal.signal_type == SignalType.BUY:
    hit_sl = candle.low <= signal.stop_loss
    hit_tp = candle.high >= signal.take_profit
```

**Nothing checks that price ever reached `entry_price`.** Signals are created
with entry at a *structural level* (order block / support), which is often not
the current market price. If the live candle's range is already beyond the stop
loss, the signal closes as a loss without the trade ever being entered.

Real production example, 2026-08-07:

| | |
|---|---|
| XAU/USD signal generated 00:44 | entry 4275.00, SL 4243.62, TP 4337.76 |
| Live H1 candle | low **4231.37**, high **4252.50** |
| `4231.37 <= 4243.62` | true → stopped out 00:45, one minute later |
| Reported P&L | `4243.62 − 4275.00 = −31.38` — matches exactly |

Price never came within 22 points of the 4275 entry. **Every outcome in
production so far is −1.0R for this reason.** The analysis engines have never
once been evaluated against a real result.

**ADR-088 anticipated this** — it defined a `TRIGGERED` state for "price reached
entry." The monitoring work in `9b57a68` shipped without it.

---

## 2. Item A — pause the broadcast (operator, do first)

**Before any code lands**, the operator must stop signals reaching subscribers.
Cheapest reversible option: stop the `claudetrading-beat` service on the
production box (this halts generation *and* monitoring). Unsetting the Telegram
token also works but leaves generation running.

**Report this as the first instruction to the operator.** Do not attempt it
yourself. Real people are currently receiving signals with a stop loss equal to
the entry price and a 100% instant-loss rate.

---

## 3. Item B — entry confirmation (`TRIGGERED`)

### 3.1 No migration needed — the schema is already there

Verify this yourself before writing anything:
- `SignalStatus.TRIGGERED` **already exists** (`models/enums/signal_status.py`),
  documented as "reserved for a future phase that builds live price-monitoring /
  trigger detection."
- `Signal.triggered_at` **already exists** (`models/signal.py:49`), nullable,
  never populated.

Phase 6B designed for this and left it unused. Use them.

### 3.2 The state machine to implement

```
ACTIVE      published, waiting for price to reach entry (NOT a live trade)
   │
   ├── price touches entry ──► TRIGGERED  (trade is live; set triggered_at)
   │                              │
   │                              ├── price hits TP ──► SUCCESSFUL
   │                              └── price hits SL ──► STOPPED_OUT
   │
   └── TTL elapses first ──────► EXPIRED  (never filled — NOT a loss, no P&L)
```

**SL/TP must only be evaluated for `TRIGGERED` signals.** An `ACTIVE` signal is
a pending order; it can only expire, never win or lose.

### 3.3 The trigger rule — needs deciding, and an ADR

BACKLOG §21 records that *"a defined trigger rule (touch vs. close, tolerance)
[that] no document specifies"* is required. So this is inferred; ADR-137 must
say so.

**Recommended:** *touch* — `candle.low <= entry <= candle.high`. That mirrors how
a limit order actually fills and is symmetric with the existing touch-based SL/TP
check. No tolerance band; a bare touch counts.

**Same-candle ambiguity you must handle explicitly:** if one candle both touches
entry *and* breaches the stop loss, treat it as triggered-then-stopped-out. That
is consistent with the existing convention in `evaluate_signal_outcome`'s
docstring ("Stop Loss takes precedence — the conservative assumption, consistent
with never overstating a win"). **Test this case.**

### 3.4 TTL semantics change — surface this decision

Today `status_resolver.effective_status` turns `ACTIVE` into `EXPIRED` after
`signal_ttl_hours`. That stays correct for pending signals.

**But a `TRIGGERED` signal is a live trade and must not silently expire into
nothing.** If it never reaches TP or SL it would otherwise stay open forever —
which also permanently blocks ADR-125's dedup gate for that asset, stopping any
new signal from ever being generated for it.

**Recommended:** a separate, longer `signal_triggered_ttl_hours` setting, after
which a still-open `TRIGGERED` signal closes as `CLOSED` (neither win nor loss,
`profit_loss` recorded against the last known price or left null — your call,
state which and why). Do **not** reuse the pending TTL for both.

If you disagree with this shape, say so in your report rather than picking
silently — it is the one genuinely open design question here.

### 3.5 Knock-on checks

- **`status_resolver.effective_status`** currently passes every non-`ACTIVE`
  status through unchanged. It now needs to handle `TRIGGERED` per §3.4.
- **ADR-125's `_has_open_signal`** (`workers/signal_tasks.py`) treats only
  `ACTIVE` as "open." A `TRIGGERED` signal is *more* open than an `ACTIVE` one —
  it must also block regeneration. **This is a real bug the new state
  introduces if missed.**
- **Telegram delivery:** decide whether a `TRIGGERED` transition sends its own
  message. **Recommended: no** — it would roughly double message volume for
  little benefit. The entry notification already told the subscriber the level;
  the outcome message closes the loop. Say what you chose.
- **`GET /signals` and the frontend signal pages** must render the new state
  sensibly. Check `frontend/features/signals/` for a status timeline or badge
  mapping that needs a `TRIGGERED` case.

---

## 4. Item C — price precision

`app/services/telegram/message_sections.py:28` hardcodes
`_PRICE_QUANTIZE = Decimal("0.01")` for every asset.

Stored data has full precision (`Numeric(20, 8)`; production EURUSD close is
`1.15241000`), but Telegram renders both entry and stop loss as **"1.15"** and
P&L as **"−0.00"**. A forex signal whose stop loss equals its entry reads as
broken.

**Fix:** derive decimal places from the asset. `MarketType` is
`FOREX | METAL | CRYPTO | INDEX`.

- **FOREX → 5 decimals**, except JPY-quoted pairs → **3** (standard FX
  convention; `Asset` carries the quote currency — check the model and use it)
- **METAL / CRYPTO / INDEX → 2** (current behaviour, already correct)

Keep it a simple lookup. Do not build a general-purpose formatting framework.

**Constraint:** this is display only. **The stored `Decimal` must not change** —
the existing docstring at `_format_price` already says so; keep that true.

**Check whether the frontend has the same bug** while you are here — if signal
prices are formatted anywhere in `frontend/`, report what you find. Fix it only
if it is the same trivial shape; otherwise report it for a follow-up.

---

## 5. Item D — delivery cadence

**Do not change the interval in this phase.**

Most of the message flood was two things this work already fixes: legacy
duplicate signals accumulated before ADR-125 deployed, and instant stop-outs
from §1. With entry confirmation in place, most signals will sit pending instead
of closing within a minute, so volume should drop sharply on its own.

**What to do instead:**
- Move `_SIGNAL_GENERATION_INTERVAL_SECONDS` (currently a module constant in
  `workers/signal_tasks.py`) into **settings**, so the operator can retune the
  cadence via `.env` and a restart, without a code change and deploy.
- Keep the default at 3600 for now.
- Record in BACKLOG that cadence should be revisited **after** a week of real
  post-fix data, and that "notify only on state change" is the shape to consider
  if volume is still too high.

---

## 6. Existing production data

On deploy, current `ACTIVE` signals were created under the old semantics and were
never entry-confirmed. Under the new logic they would be treated as pending
orders at levels the market may have long since passed.

**Recommended:** the operator marks all existing open signals `CANCELLED` for a
clean slate — `CANCELLED` already exists in the enum and is otherwise unused.

Provide this as a **small, idempotent script** under `backend/scripts/` (follow
`seed_e2e_data.py`'s conventions), which reports how many rows it would change
and requires an explicit confirmation flag to actually write. **Do not run it
against production yourself.** Do not auto-run it as part of a migration.

---

## 7. ADR-137

Append to `docs/36_DECISION_RECORDS.md` after ADR-136, matching the neighbouring
format. Cover:
- The entry-confirmation state machine, and that it **corrects a live production
  defect** where signals closed as losses without ever being entered
- The touch-based trigger rule as **inferred** (BACKLOG §21 records that no
  document specifies it), and the same-candle SL precedence
- The separate triggered-TTL decision (§3.4) and its reasoning
- That `_has_open_signal` now treats `TRIGGERED` as open too
- Per-market-type price precision as display-only
- That this **supersedes the relevant part of ADR-088's deferral** — live
  monitoring is now genuinely complete, where `9b57a68` had built only half of it

Also update `docs/51_SIGNAL_ARCHITECTURE.md`, `docs/57` if the Telegram message
behaviour changes, `docs/30`, `BACKLOG.md` §21, and `CHANGELOG.md`.

---

## 8. Tests

Follow `tests/test_signal_monitoring_tasks.py` and `tests/test_signal_tasks.py`.

- an `ACTIVE` signal whose candle is beyond SL but never touched entry
  **stays ACTIVE** — this is the regression test for the production bug, and the
  most important test in this phase
- price touching entry → `TRIGGERED`, `triggered_at` set
- `TRIGGERED` + TP touched → `SUCCESSFUL`; + SL touched → `STOPPED_OUT`
- one candle touching both entry and SL → triggered **and** stopped out
- `ACTIVE` past TTL → `EXPIRED` with **no** P&L recorded
- `TRIGGERED` past the triggered-TTL → closes per §3.4
- `_has_open_signal` returns true for a `TRIGGERED` signal (regeneration blocked)
- SELL-side equivalents of the trigger and outcome cases
- price formatting: EURUSD renders 5 dp, a JPY pair 3 dp, XAU and BTC 2 dp
- the stored `Decimal` is unchanged by formatting

---

## 9. Verification

```
cd backend && .venv/Scripts/python.exe -m ruff check .
cd backend && .venv/Scripts/python.exe -m mypy app
cd backend && .venv/Scripts/python.exe -m pytest -q --cov=app --cov-report=term --cov-fail-under=90
cd backend && .venv/Scripts/python.exe -m alembic check
```
**Baseline: 994 passed, 93.04%, both linters clean** (`a9f0bd9`). Expect only the
known pre-existing `telegram_accounts` drift from `alembic check`.

Frontend: run `npm run typecheck && npm run lint && npm run build` **only if you
touched `frontend/`**; say which.

**Manual — reproduce the production bug and prove it is fixed.** Using the local
E2E/dev database, construct a signal whose entry is above the current candle
range and whose stop loss is inside it (i.e. the exact XAU shape from §1), run
the monitoring task, and confirm it **stays ACTIVE** rather than stopping out.
Then move price to touch entry and confirm `TRIGGERED`. Paste what you observed.

Also paste a rendered Telegram message for a forex signal showing 5-decimal
prices.

---

## 10. Done criteria

- `ACTIVE` signals are never evaluated for SL/TP; only `TRIGGERED` are.
- `triggered_at` populated on entry; `TRIGGERED` blocks regeneration.
- Pending signals that never fill expire with **no P&L**.
- Forex prices render at correct precision; stored values untouched.
- Generation interval moved to settings, default unchanged.
- Cancellation script provided, idempotent, not run.
- No migration. ADR-137 + docs updated.
- Ruff clean, mypy clean, coverage ≥ 90%, all new tests passing.
- **Commits:** one for entry confirmation (Item B), one for precision + cadence
  setting (Items C/D). `fix:` prefix on the first — it is a production defect.
  Each ending with:

```
Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
```

---

## 11. Report back

Both commit SHAs, exact ruff/mypy/pytest/coverage output, **what you observed in
the manual reproduction** (the ACTIVE-stays-ACTIVE case especially), your decision
on §3.4's triggered-TTL and whether you agreed with the recommendation, whether
you send a Telegram message on `TRIGGERED`, what you found in the frontend for
price formatting, and **anything in this spec that turned out to be wrong about
the repo, or any judgment call you had to make.**

**Lead your report with the operator instructions:** that beat must be paused
before deploy (§2), and that existing open signals should be cancelled (§6).

**If the regression test in §8 (ACTIVE stays ACTIVE) does not pass, nothing else
in this phase matters — say so plainly rather than reporting partial success.**
