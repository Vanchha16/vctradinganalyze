# Build Spec — News Ingestion Cadence/Lookback + Mock URL Collision

**Status:** Approved, ready to build. Written by the planning session 2026-08-07.
**Size:** Small. Two independent fixes, both with concrete arithmetic behind them.
**Executor:** builder / CLI session. Read this file in full before writing any code.

---

## 0. Hard constraints

1. **Never read, write, or run anything outside `E:\VideCode\ClaudeTrading_ChatGPT`.**
2. **Read `CLAUDE.md` at the repo root first and obey it.**
3. **You may commit. Do NOT push. Do NOT deploy.**
4. **Do NOT read, print, or commit `backend/.env`.**
5. **NEVER call a real news or calendar vendor.** Three accidental real-vendor
   calls have already happened in this project (9C Twelve Data, 7D-C NewsAPI,
   9G NewsAPI + Finnhub). **Start the backend only via `run_dev.py api`**, and if
   you run `scripts/diagnose_ingestion.py` at all, only with mock providers
   forced. See §4 — you are also hardening that script.
6. **Verification MUST include `ruff check .` and `mypy app`.**
7. **No migration.**

---

## 1. Item A — the news schedule cannot work on the free tier

Two independent settings are each wrong for the documented NewsAPI free
Developer plan, and together they guarantee zero articles forever.

### 1.1 The request-quota problem

`NewsApiProvider.fetch_latest` (`providers/newsapi.py:62`) makes **one** request
per run (`pageSize: 100`, single call — verify this yourself).

```
news_ingestion_interval_seconds = 300   →  86400 / 300 = 288 runs/day
                                        →  288 requests/day
NewsAPI free Developer plan             →  100 requests/day
```

So the daily quota is exhausted after roughly **8 hours, every day** — before
counting `health_check` calls or admin-triggered `POST /admin/news` refreshes.
Same class of arithmetic error as the market-data schedule (1,855 requests/asset/
day against an 800/day cap).

### 1.2 The lookback problem

`news_lookback_hours = 24`, while NewsAPI's free Developer plan **delays article
availability by roughly 24 hours**. The query window is precisely the window the
free tier has not published yet — so a successful, authorized call returns zero.

This matches exactly what 9G's diagnostic observed: NewsAPI returned **0
articles**, not an auth error.

### 1.3 Change the defaults

- **`news_lookback_hours`: 24 → 72.** Covers the free tier's delay with margin.
  Re-ingesting an overlapping window is already safe — `dedup_detector` skips
  articles seen before, and `ingest_news_task`'s docstring states idempotency
  explicitly. **Confirm that still holds at the wider window** and say so.
- **`news_ingestion_interval_seconds`: 300 → 1800** (48 runs/day). That fits
  inside 100/day with headroom for health checks and manual refreshes. Polling
  every 5 minutes is pointless anyway against a feed delayed 24 hours.

These are **defaults**, overridable per-environment via `.env`. Update the
docstring/comment beside each so the reasoning is visible at the point of change,
not only in an ADR. If `.env.example` carries either key, update it too.

**Do not build a request-quota enforcer for news.** `RateLimitedProvider`
(ADR-025) is market-data specific, and a news equivalent is a larger design
question. Record it in `BACKLOG.md` §16 as a real gap: news has **no** provider
quota enforcement, so a misconfigured interval silently burns the vendor budget
with nothing stopping it.

---

## 2. Item B — `MockNewsProvider` URL collisions

`providers/mock.py:106`:

```python
url = f"{_TEMPLATE_SOURCE_URLS[source_name]}/article/{slug}-{index}"
```

`slug` comes from the template title and `index` is the position within
`rng.sample(_TEMPLATE_ARTICLES, k=count)`, seeded by `_seed_for(since)`.

**The URL contains nothing derived from the window.** Two runs with different
`since` values produce different seeds, but with a small template pool the same
template lands at the same index often enough that identical URLs recur across
windows. `dedup_detector` compares within the fetched window and does not catch
it, so the insert reaches the DB and fails with
`UNIQUE constraint failed: news_articles.url`.

Discovered in 9G by calling `POST /admin/news` repeatedly in a short period.

**Fix:** include a window-derived component in the generated URL so it is unique
per window.

**Critical constraint — preserve determinism.** The same `since` must still yield
the same URLs. That is what makes re-running an overlapping window idempotent,
and `_seed_for`'s docstring states this is deliberate ("a given [window] ...
mirrors `market_data.providers.mock._seed_for`"). A random or clock-based
component would break idempotency and is **not** an acceptable fix. Derive it
from `since` — the seed itself is the obvious candidate.

Check whether `MockEconomicCalendarProvider` has the same shape and report what
you find. Fix it only if it is the same trivial pattern; otherwise report it.

---

## 3. Tests

- calling the mock provider twice with **different** `since` values produces **no
  duplicate URLs** — the regression test for this bug
- calling it twice with the **same** `since` produces **identical** URLs
  (idempotency preserved — equally important, and the one a careless fix breaks)
- ingesting two overlapping windows back-to-back does not raise a unique-
  constraint error and does not double-count articles

For Item A, assert the new default values so a future edit is deliberate rather
than accidental.

---

## 4. Item C — harden the diagnostic script

`scripts/diagnose_ingestion.py` currently *warns* that it may contact a real
vendor (around line 108) but does not gate on it. A warning printed alongside the
call is documentation, not a control — and it is exactly how 9G's accidental
NewsAPI and Finnhub calls happened.

**Add a required `--allow-real-calls` flag.** Without it, the script must refuse
to contact any non-mock provider and say plainly why, while still reporting
everything it can offline (configured providers, key present as a boolean, stored
counts, newest timestamp).

Same rule as before: **never print a secret value** — presence only.

---

## 5. Documentation

- **No new ADR.** ADR-139 already covers ingestion health; these are corrections
  to values and a mock-provider bug fix, not architecture. If you think Item A's
  default change is architectural, say so rather than writing one unasked.
- `BACKLOG.md` §16 — record the mock URL collision as fixed, and record the
  missing news provider-quota enforcement as an open gap (§1.3).
- `CHANGELOG.md` — one entry.
- If `docs/46` documents the ingestion interval or lookback, update it to match.

---

## 6. Verification

```
cd backend && .venv/Scripts/python.exe -m ruff check .
cd backend && .venv/Scripts/python.exe -m mypy app
cd backend && .venv/Scripts/python.exe -m pytest -q --cov=app --cov-report=term --cov-fail-under=90
cd backend && .venv/Scripts/python.exe -m alembic check
```
**Baseline: 1051 passed, 93.05%, both linters clean.** Expect only the known
`telegram_accounts` drift.

**Manual, mock providers only, via `run_dev.py api`:** call `POST /admin/news`
three times in quick succession and confirm **no** unique-constraint error and
that repeat runs do not duplicate articles. Paste what you observed, including
the ingested counts per call.

Then run `scripts/diagnose_ingestion.py` **without** `--allow-real-calls` and
confirm it refuses to contact anything. Paste that output.

Frontend untouched — say so; do not run the frontend checks.

---

## 7. Done criteria

- `news_lookback_hours = 72`, `news_ingestion_interval_seconds = 1800`, each with
  the reasoning documented at the point of change.
- Mock URLs unique across windows, identical within a window.
- Repeated `POST /admin/news` no longer raises a unique-constraint error.
- `diagnose_ingestion.py` refuses real calls without an explicit flag.
- BACKLOG records the fix and the missing news-quota gap.
- No migration, no new dependency, no ADR.
- Ruff clean, mypy clean, coverage ≥ 90%.
- **One commit**, `fix:` prefix, ending with:

```
Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
```

---

## 8. Report back

The commit SHA, exact ruff/mypy/pytest/coverage output, **what you observed
calling `POST /admin/news` three times**, how you derived the window component
for mock URLs and how you confirmed determinism still holds, what you found for
`MockEconomicCalendarProvider`, and **anything in this spec that turned out to be
wrong about the repo, or any judgment call you had to make.**

**Confirm explicitly that no real vendor call was made.**

Operator note to include in your report: these are defaults only — production
`.env` values take precedence, so the operator must update `NEWS_LOOKBACK_HOURS`
and `NEWS_INGESTION_INTERVAL_SECONDS` on the box (or remove the overrides) for
the fix to take effect there.
