# Build Spec — Ingestion Health: Make News/Calendar Failures Visible

**Status:** Approved, ready to build. Written by the planning session 2026-08-07.
**Trigger:** Production has **zero news articles** while the economic calendar is
silently serving **mock** data. Both pipelines report success.
**Executor:** builder / CLI session. Read this file in full before writing any code.

---

## 0. Hard constraints

1. **Never read, write, or run anything outside `E:\VideCode\ClaudeTrading_ChatGPT`.**
2. **Read `CLAUDE.md` at the repo root first and obey it.**
3. **You may commit. Do NOT push. Do NOT deploy. Do NOT SSH anywhere.**
4. **Do NOT read, print, or commit `backend/.env`.**
5. **Start the local backend only via `backend/scripts/run_dev.py api`** —
   mock providers only. **Never call a real news/calendar vendor** from this
   work; a live NewsAPI call already leaked once during 7D-C.
6. **Verification MUST include `ruff check .` and `mypy app`.**
7. **Do not choose a news vendor.** §6 explains why that is the operator's call.

---

## 1. The actual defect

`services/news_ingestion_pipeline.py:72-73`:

```python
except NewsProviderError as exc:
    logger.warning("News provider %s failed: %s", provider.name, exc)
```

The pipeline swallows a provider failure, logs a **warning**, continues, and
returns the ingested count — which is `0`. `ingest_news_task` returns that `0`
and completes successfully. Celery reports success. Beat looks healthy.

**So a totally broken provider is indistinguishable from "no news today."** Both
produce zero articles and a green task. That is why production has been running
with an empty news pipeline without anything surfacing it.

The economic calendar has the mirror-image problem: it *is* producing data, but
`GET /calendar` shows `"source":"mock"` — synthetic events being served as real,
with nothing indicating that the configured provider is a mock.

**Why this matters beyond observability:** News Sentiment and Economic Calendar
are both evidence inputs to the AI Orchestrator's signal context. Every signal
generated so far has been built on empty news and fake economic events.

Note `dependencies/news.py:25` already raises when `newsapi` is configured
without `NEWS_API_KEY`. Since production shows zero articles rather than a
startup failure, **the key is almost certainly set and the vendor is rejecting or
returning nothing** — which §6 addresses.

---

## 2. Scope

**In scope** (vendor-independent engineering):
- **A.** Distinguish "provider failed" from "nothing to ingest" (§3)
- **B.** Surface ingestion health in `GET /admin/system` (§4)
- **C.** Make mock-provider usage explicit, never silent (§5)
- **D.** A diagnostic the operator can run against production (§6)

**Out of scope:**
- **Choosing or integrating a new news vendor.** ADR-050 deliberately left vendor
  selection open (NewsAPI, Benzinga, Alpha Vantage, GDELT were all candidates)
  and it is a cost decision. §6 produces the evidence; the operator decides.
- **Activating Finnhub for the calendar.** `providers/economic_calendar/finnhub.py`
  and `finnhub_http.py` already exist (Phase 7E-B) — activation is config plus a
  key, not code. Report what is required; do not change defaults.
- **Any silent fallback to mock.** See §5 — this is forbidden, not deferred.

---

## 3. Item A — failures must be distinguishable and loud

Rework the ingestion pipelines (news **and** economic calendar — both share this
shape) so a caller can tell these three cases apart:

1. provider succeeded, returned N articles/events
2. provider succeeded, returned zero (genuinely nothing in the window)
3. **provider failed** (network, auth, plan restriction, malformed response)

Requirements:
- A provider failure logs at **ERROR**, not `warning`. It is not a routine event.
- The task's return value must carry enough for case 3 to be detected — a count
  alone cannot. Return a small result object (per-provider outcome + error
  message) rather than a bare `int`. Update the callers.
- **If every configured provider fails, that is a failed run.** It must be
  visibly distinct from a successful run that found nothing. Whether you raise or
  return a failed-status result is your call — but Celery must not report a clean
  success when no provider worked. State which you chose and why.
- Keep the existing per-provider resilience: one provider failing must not stop
  the others in a multi-provider configuration.

Follow the structured-logging style already used elsewhere (see
`market_data.provider_call` for the established shape).

---

## 4. Item B — surface it in `GET /admin/system`

That endpoint already exists (Phase 7D-C, ADR-116/130) and already reports
DB/Redis liveness plus today's counts. Extend it — do not build a new endpoint.

Add, for **news and economic calendar** each:
- the configured provider name(s)
- **whether the active provider is a mock**
- timestamp of the last successful ingestion
- the last error, if the most recent run failed

**Where does this come from?** There is no ingestion-run table. Do **not** add a
migration for one in this phase. Redis is already a dependency and already used
by `rate_limit`/`quota` — writing a small last-run/last-error key per pipeline is
the lightest option, and consistent with how those modules already work. If you
see a better approach that needs no schema, take it and explain.

**Fail-open:** if the health lookup itself errors, `/admin/system` must still
return 200 with the rest of its payload — same rule ADR-130 set for the Redis
liveness check. Test this.

Surface it on the existing **Admin → System Health** page (7D-D). Reuse the
existing components; **no new UI primitives.** A mock provider in use should be
visually obvious — an operator glancing at that page should never mistake
synthetic data for real.

---

## 5. Item C — mock usage must be explicit, never a silent fallback

**Do not add automatic fallback to the mock provider when a real one fails.**
Injecting synthetic news or fake economic events into real analysis — and into
signals broadcast to subscribers — is worse than having none. An empty pipeline
is honest; a fake one is not.

Instead:
- Log clearly at **startup** which providers are active and whether any is a mock
- Make it visible in `/admin/system` (§4)

This is a correctness rule, not a preference. If you think a fallback is
warranted, report it rather than building it.

---

## 6. Item D — a diagnostic for the operator

The root cause in production cannot be determined from this repo. Provide a small
read-only script under `backend/scripts/` (follow `seed_e2e_data.py`'s
conventions) that reports, without printing any secret:

- which news/calendar providers are configured
- whether the required API key is **present** (boolean only — never the value)
- the result of a **single** provider fetch attempt, with the full error if it
  fails
- the count of articles/events currently stored, and the newest timestamp

**It must make exactly one call per provider**, and must print a clear warning
that it will contact a real vendor if one is configured. It is a manual operator
tool, never scheduled, never run in tests.

Also give the operator, in your report, the log command to run on the box:

```bash
journalctl -u claudetrading-worker --since "2 hours ago" | grep -i "news\|calendar"
```

**Context worth stating in your report:** NewsAPI's free Developer plan is
commonly restricted to development/localhost and rejects requests from deployed
servers. That fits the symptom exactly — a builder's accidental call from a local
machine succeeded during 7D-C, while production returns nothing. **Do not assume
this is the cause**; the diagnostic exists to confirm or rule it out.

---

## 7. ADR-139

Append to `docs/36_DECISION_RECORDS.md`, matching the neighbouring format. Cover:
- Silent ingestion failure as a real production defect, and the case-1/2/3
  distinction
- Why mock fallback is forbidden (§5)
- Where ingestion health is stored and why no migration was added
- That vendor selection remains open per ADR-050, and Finnhub activation is
  config-only

Update `docs/46` (news architecture), `docs/47` (calendar), `docs/30`,
`BACKLOG.md` §16/§17, and `CHANGELOG.md`.

---

## 8. Tests

- provider raises → run reports **failure**, logged at ERROR, distinguishable
  from an empty success
- provider returns zero → reports **success with zero**, not failure
- one of two providers fails → the other still ingests; run reports partial
- `/admin/system` reports provider names, mock status, last success, last error
- **`/admin/system` still returns 200 when the health lookup itself fails**
- no code path substitutes mock data when a real provider fails

Use mock providers throughout — **no test may make a real network call** (the
`conftest.py` guard will fail it anyway).

---

## 9. Verification

```
cd backend && .venv/Scripts/python.exe -m ruff check .
cd backend && .venv/Scripts/python.exe -m mypy app
cd backend && .venv/Scripts/python.exe -m pytest -q --cov=app --cov-report=term --cov-fail-under=90
cd backend && .venv/Scripts/python.exe -m alembic check
```
**Baseline: 1034 passed, 93.11%, both linters clean.** Expect only the known
`telegram_accounts` drift. **No migration in this phase.**

```
cd frontend && npm run typecheck && npm run lint && npm run build
```

**Manual, via `run_dev.py api`:** force a provider failure locally (monkeypatch
or a deliberately bad config — **not** a real vendor call), confirm the run is
reported as failed, and confirm `/admin/system` shows the error and flags mock
usage. Paste what you observed, including the Admin → System Health rendering.

---

## 10. Done criteria

- Provider failure is loud, distinguishable from an empty result, and cannot be
  reported as a clean success.
- `/admin/system` exposes provider name, mock status, last success, last error —
  for both pipelines — and fails open.
- Admin System Health page shows it; mock usage is visually obvious.
- No silent mock fallback anywhere.
- Operator diagnostic script provided; not scheduled, not run in tests.
- No migration, no new dependency, no new UI primitives, no vendor chosen.
- ADR-139 + docs updated.
- Ruff clean, mypy clean, coverage ≥ 90%, frontend builds.
- **Two commits**: backend, then frontend. `fix:` prefix on the first — this is a
  production observability defect. Each ending with:

```
Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
```

---

## 11. Report back

Both commit SHAs, exact ruff/mypy/pytest/coverage and frontend output, **what you
observed when you forced a provider failure**, where you stored ingestion health
and why, how you handled the "all providers failed" case, exactly what the
operator must do to activate Finnhub for the calendar, and **anything in this
spec that turned out to be wrong about the repo, or any judgment call you had to
make.**

**Confirm explicitly that no real vendor call was made during your work.**
