# Build Spec — Phase 9D: `GET /metrics`

**Status:** Approved, ready to build. Written by the planning session 2026-08-06.
**Depends on:** 9A–9C-B complete (head `a643bb0`).
**Executor:** builder / CLI session. Read this file in full before writing any code.

---

## 0. Hard constraints

1. **Never read, write, or run anything outside `E:\VideCode\ClaudeTrading_ChatGPT`.**
2. **Read `CLAUDE.md` at the repo root first and obey it.**
3. **You may commit. Do NOT push. Do NOT amend existing commits.** Work on `main`.
4. **Do NOT deploy or touch production.** Report what the operator must do.
5. **Do NOT read, print, or commit `backend/.env`.**
6. **Verification must include `ruff check .` and `mypy app`** — CI runs both and
   they were missed for sixteen commits before being caught. Do not skip them.

---

## 1. Scope, and an honest note on why this is worth building

`docs/04` says, in full: *"GET /metrics — Internal monitoring."* `docs/06` §25
lists four bare bullets (Metrics Endpoint, Prometheus Ready, Structured Logs,
Error Tracking, Background Task Monitoring). **There is no contract anywhere** —
everything concrete here is inferred and needs ADR-136.

**There is no Prometheus or Grafana deployed.** So the near-term consumer is
*not* a scraper. It is:

1. **`GET /admin/system`.** ADR-116 explicitly limited that endpoint to liveness
   plus counts because *"genuine telemetry is gated on the pre-existing
   `GET /metrics` gap."* This phase removes that gate.
2. **Manual inspection** — being able to curl real request counts, error rates,
   and latency distributions off the live box.

Surfacing metrics in the Admin UI is **follow-up work, not this phase.** Record
it as the next step.

**Explicitly out of scope:**
- **Celery worker/beat metrics.** Those are separate processes; exporting them
  needs a multi-process registry or a pushgateway, which is its own design pass.
  The worker also cannot run on this Windows machine at all (BACKLOG §9), so it
  could not be verified here anyway. `docs/06` §25's "Background Task
  Monitoring" stays open — record it.
- **CPU/memory/queue-length gauges** from `docs/25` §12–13. Process-level
  resource metrics come free with the standard Prometheus client's default
  collectors; **do not hand-roll `psutil`-style sampling.** Queue length needs
  Celery introspection — out of scope, per above.
- Alerting (`docs/25` §16), dashboards, and any new infrastructure.

---

## 2. Implementation

Use the standard **`prometheus-client`** library, or an equivalent well-maintained
FastAPI integration. State which you chose and why. **`uv` is available in this
sandbox as `python -m uv`** (discovered in 9C-B — it is not on PATH as a bare
binary), so add the dependency properly and **regenerate `uv.lock`**. Do not
pip-install it and leave the lock stale — that is exactly the drift 9C-B just
cleaned up.

Expose at least:
- HTTP request count by method, **route template**, and status
- HTTP request latency histogram
- Whatever the client library's default process/GC collectors provide

### 2.1 The landmine: label cardinality

**Label by the route template (`/analysis/technical/{symbol}`), never the raw
path (`/analysis/technical/EURUSD`).** Raw paths create one time series per
symbol per timeframe per status — unbounded cardinality, growing forever, held
in memory. On a **911MB box already ~330MB into swap** (BACKLOG §10) that is a
real availability risk, not a theoretical tidiness concern.

FastAPI exposes the matched route; use it. **Verify this explicitly** by hitting
the same endpoint with two different symbols and confirming they collapse into
one series (§5).

---

## 3. Access control — fail closed

`/metrics` leaks operational internals: route names, error rates, traffic
volumes, latency. It must not be world-readable on a public site.

**Required design:**
- A `metrics_auth_token` setting, **empty by default**.
- **When no token is configured, the endpoint returns `404`** — not `403`, not an
  empty 200. It should not advertise its own existence on a deployment that has
  not deliberately enabled it.
- When a token is configured, require it as a bearer token; anything else gets
  the same `404`.

A static token rather than `require_admin` because scrapers cannot hold a user
session — and because this must keep working when the database is unhealthy,
which is exactly when you most want metrics. **Do not couple `/metrics` to a DB
lookup.**

Also:
- **Exclude `/metrics` from 9A's rate limiting**, same as `/health` — a scraper
  polling every 15s must never be throttled.
- **Exclude `/metrics` from its own request metrics**, or scrapes will pollute
  the data they report.
- Document that the real production boundary is **Nginx denying external access**
  to the path; the token is defence in depth, not a substitute.

---

## 4. Wiring and documentation

- Add the token to `.env.example` as a **placeholder** (`your_metrics_token`) —
  never a real value. `.env.example` had a real Telegram token committed until
  `9ccd471`; do not repeat that.
- `scripts/local_env.py` — set a known dev token so the endpoint is usable
  locally via `run_dev.py`, following that module's existing pattern.
- **ADR-136** in `docs/36_DECISION_RECORDS.md` after ADR-135, matching the
  neighbouring format. Cover: the contract is inferred from a one-line doc; the
  route-template cardinality decision and why; fail-closed 404 access control and
  why a static token over `require_admin`; worker metrics excluded and why;
  and that this unblocks ADR-116's telemetry limitation on `GET /admin/system`.
- Update `docs/04` (fill in the real contract), `docs/06` §25 (note what is and
  is not built), `docs/60` (9D), `docs/30`, `CHANGELOG.md`.
- `BACKLOG.md` §3 — close the `GET /metrics` gap; **record the two follow-ups**:
  surfacing metrics in `GET /admin/system`/Admin UI, and worker/queue metrics.

---

## 5. Tests

Follow `tests/test_rate_limit.py` / `tests/test_quota.py`.

- returns Prometheus text format with a valid content type when a token is set
- **returns 404 when no token is configured** (the fail-closed default)
- **returns 404 with a wrong or missing token** when one is configured
- request counters increment across requests
- **two requests to the same route with different path params produce ONE series,
  not two** — the cardinality guard, and the most important test here
- `/metrics` itself does not appear in its own request metrics
- `/metrics` is not rate limited

---

## 6. Verification — report exact output

```
cd backend && .venv/Scripts/python.exe -m ruff check .
cd backend && .venv/Scripts/python.exe -m mypy app
cd backend && .venv/Scripts/python.exe -m pytest -q --cov=app --cov-report=term --cov-fail-under=90
```
**Baseline: 986 passed, 93%, both linters clean** (`a643bb0`). Coverage must not
fall below 90%.

```
cd backend && .venv/Scripts/python.exe -m alembic check
```
No migration in this phase.

**Manual, via `run_dev.py api`:**
- Curl `/metrics` **without** a token configured → 404
- With the dev token configured → valid Prometheus output
- Hit `/analysis/technical/{symbol}` with **two different symbols**, then confirm
  the output shows **one** series for that route, with the count summed — paste
  the relevant lines
- Confirm a burst of scrapes is not rate limited
- Confirm `/metrics` does not appear in its own output

Frontend untouched — say so; do not run the E2E suite.

---

## 7. Done criteria

- `/metrics` serves Prometheus format, gated by a token, **404 when unconfigured**.
- Route-template labels; cardinality test proves it.
- Excluded from rate limiting and from its own metrics.
- Dependency added **and `uv.lock` regenerated**.
- `.env.example` placeholder only; `local_env.py` sets a dev token.
- ADR-136 written; docs/04, docs/06, docs/30, docs/60, BACKLOG, CHANGELOG updated.
- Ruff clean, mypy clean, 986+ tests passing, coverage ≥ 90%.
- **One commit**, `feat:` prefix, ending with:

```
Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
```

---

## 8. Report back

The commit SHA, which library you chose and why, exact ruff/mypy/pytest/coverage
output, **the pasted metrics lines proving two symbols collapse to one series**,
confirmation that `uv.lock` was regenerated, what the operator must configure on
the live box (token + Nginx rule), and — most importantly — **anything in this
spec that turned out to be wrong about the repo, or any judgment call you had to
make.**

**If you cannot get route-template labelling working, stop and report rather than
shipping raw-path labels.** Unbounded cardinality on a swap-constrained
production box turns a monitoring endpoint into an outage cause, which is a
strictly worse outcome than having no metrics at all.
