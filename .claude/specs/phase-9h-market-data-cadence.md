# Build Spec — Market Data Collection Cadence

**Status:** Approved, ready to build. Written by the planning session 2026-08-07.
**Severity: HIGH.** Production market data stops roughly four hours into every
day. Everything downstream — entry confirmation, TP/SL detection, outcome data —
is inert for the other twenty.
**Executor:** builder / CLI session. Read this file in full before writing any code.

---

## 0. Hard constraints

1. **Never read, write, or run anything outside `E:\VideCode\ClaudeTrading_ChatGPT`.**
2. **Read `CLAUDE.md` at the repo root first and obey it.**
3. **You may commit. Do NOT push. Do NOT deploy.**
4. **Do NOT read, print, or commit `backend/.env`.**
5. **NEVER call a real market-data vendor.** Start the backend only via
   `run_dev.py api` (mock providers forced). Three accidental real-vendor calls
   have already happened in this project.
6. **Verification MUST include `ruff check .` and `mypy app`.**
7. **No migration.**

---

## 1. The problem, with arithmetic

`workers/market_data_tasks.py:20-21`:

```python
BEAT_SCHEDULE_SECONDS: dict[Timeframe, float] = {
    timeframe: duration.total_seconds() for timeframe, duration in TIMEFRAME_DURATIONS.items()
}
```

The Celery Beat interval **is** each timeframe's own duration, so M1 collects
every 60 seconds. Each run iterates `asset_repository.list_active(limit=1000)`
and makes **one provider request per asset**.

| Timeframe | Interval | Runs/day |
|---|---|---|
| M1 | 60s | 1,440 |
| M5 | 300s | 288 |
| M15 | 900s | 96 |
| H1 | 3,600s | 24 |
| H4 | 14,400s | 6 |
| D1 | 86,400s | 1 |
| **Total** | | **1,855 per asset** |

Twelve Data's free tier is **800/day** (`settings.market_data_rate_limits_per_day`).
`RateLimitedProvider` enforces it with a UTC-midnight reset (ADR-025), so
collection resumes at 00:00, exhausts the quota in roughly four hours, and goes
dark. **Observed in production: latest M1 candle 03:04 UTC against a 06:12 UTC
server clock.**

### Why this is worse than stale charts

`workers/signal_monitoring_tasks.py:19` sets `_PRICE_TIMEFRAME = Timeframe.M1`.
Entry confirmation and TP/SL detection both read the latest **M1** candle. So for
~20 hours a day the monitoring task runs every 60 seconds against hours-old
data — meaning ADR-137's entry-confirmation fix, and outcome tracking generally,
are **effectively switched off**. No valid outcomes accumulate, so no calibration
data ever exists.

---

## 2. Why reducing frequency is safe — verify this yourself first

`providers/twelve_data.py:86` requests `"outputsize": "5000"`. A single fetch
returns thousands of candles, not just the newest one, and
`PriceCandleRepository` upserts on `(asset_id, timeframe, timestamp)` (ADR-024).

**So collecting less often loses no data** — each fetch backfills everything since
the last one, with overlap absorbed by the upsert. The only cost is **latency**:
the newest candle may be up to one interval old.

**Confirm this holds** for every registered provider (mock included) before
relying on it, and say so in your report. If any provider returns only the latest
candle, this changes the design — stop and report.

---

## 3. The fix

Introduce a **minimum collection interval** so the beat interval becomes
`max(timeframe_duration, floor)` rather than the raw duration.

- New setting, e.g. `market_data_min_collection_interval_seconds`, **default 300**.
- Apply it when building `BEAT_SCHEDULE_SECONDS`. Timeframes longer than the
  floor are unaffected.
- Document the reasoning at the point of change, not only in the ADR.

Resulting per-asset load at a 300s floor:

| | Runs/day |
|---|---|
| M1 (floored to 300s) | 288 |
| M5 | 288 |
| M15 | 96 |
| H1 | 24 |
| H4 | 6 |
| D1 | 1 |
| **Total** | **703 per asset** |

**703 < 800, so one asset fits with headroom. Two do not (1,406).** State that
plainly in your report — the operator needs to know this is a one-symbol
configuration until the plan or provider changes.

**Trade-off to record:** monitoring detection latency goes from ≤60s to ≤5min.
For H1 signals that is immaterial. Do **not** try to preserve 60-second M1
collection — that is the whole cause of the problem.

---

## 4. Item B — make the quota arithmetic visible

This class of error (a schedule that cannot fit its provider's documented limit)
has now occurred **twice**: here, and in news ingestion (288 runs/day against a
100/day NewsAPI cap, fixed in `5ca5985`). Both were set by cadence intuition
rather than checked against the cap.

At worker/beat startup, log the **projected daily request count** — runs/day
summed across timeframes, multiplied by the current active-asset count — and
**log a WARNING if it exceeds the configured
`market_data_rate_limits_per_day`** for any provider that declares one.

Keep it simple: a computed number and a comparison at startup. **Do not build a
budget-aware scheduler** — that is a much larger design question and is not
approved here.

Optional, only if it falls out cleanly: surface the same projection in
`GET /admin/system` beside 9G's ingestion health. Skip it if it adds meaningful
complexity, and say so.

---

## 5. ADR-140

This changes a documented rule — that the collection interval *is* the timeframe
duration — so it needs an ADR, unlike the news value corrections in `5ca5985`.

Append to `docs/36_DECISION_RECORDS.md`, matching the neighbouring format. Cover:
- The interval floor and the arithmetic that forced it (§1, §3)
- Why it is lossless (`outputsize: 5000` + upsert semantics, §2)
- The latency trade-off, and that monitoring reads M1 (`_PRICE_TIMEFRAME`)
- That 703/asset/day means **one active symbol** on the current Twelve Data tier
- The startup quota projection as a recurrence guard (§4)
- That the floor is a hand-picked starting point, not calibrated — same caveat
  every threshold ADR in this project carries

Update `docs/38_MARKET_DATA_ARCHITECTURE.md` if it documents the schedule,
plus `docs/30`, `BACKLOG.md` §11, and `CHANGELOG.md`.

---

## 6. Tests

- `BEAT_SCHEDULE_SECONDS` applies the floor to M1 and M5 and leaves M15/H1/H4/D1
  unchanged
- changing the floor setting changes the schedule accordingly
- the projected-request calculation is correct for a known asset count and
  schedule
- the warning fires when the projection exceeds a provider's configured daily cap,
  and does not fire when it is under
- assert the new default value, so a future edit is deliberate

Mock providers only — the `conftest.py` network guard will fail any real call.

---

## 7. Verification

```
cd backend && .venv/Scripts/python.exe -m ruff check .
cd backend && .venv/Scripts/python.exe -m mypy app
cd backend && .venv/Scripts/python.exe -m pytest -q --cov=app --cov-report=term --cov-fail-under=90
cd backend && .venv/Scripts/python.exe -m alembic check
```
**Baseline: 1056 passed, 93.05%, both linters clean.** Expect only the known
`telegram_accounts` drift. No migration.

**Manual, mock providers only:** start beat via `run_dev.py beat`, confirm the
startup projection line appears with sensible numbers, and confirm the M1 entry
in the registered schedule is 300s rather than 60s. Paste both.

Frontend untouched unless you did §4's optional part — say which.

---

## 8. Done criteria

- Beat interval is `max(duration, floor)`; default floor 300s.
- Verified lossless for every registered provider (§2).
- Startup logs the projected daily request count and warns when it exceeds a
  configured cap.
- No budget-aware scheduler, no migration, no new dependency.
- ADR-140 + docs updated.
- Ruff clean, mypy clean, coverage ≥ 90%.
- **One commit**, `fix:` prefix — this addresses a live production outage of the
  data pipeline. Ending with:

```
Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
```

---

## 9. Report back

The commit SHA, exact ruff/mypy/pytest/coverage output, **confirmation that every
provider returns a batch rather than a single candle** (§2), the startup
projection output you observed, whether you did §4's optional `/admin/system`
part, and **anything in this spec that turned out to be wrong about the repo, or
any judgment call you had to make.**

**Operator instructions to lead your report with:**
1. After deploying, **deactivate all but one symbol** via Admin → Assets. At 703
   requests/asset/day against an 800/day cap, two active symbols still exhaust
   the quota.
2. Verify the fix by checking that the newest M1 candle stays within ~5 minutes
   of the current time **throughout the day**, not just after a restart. That is
   the real proof — the previous failure only became visible hours in.
