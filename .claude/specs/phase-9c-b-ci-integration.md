# Build Spec — Phase 9C-B: CI Integration for E2E + Coverage

**Status:** Approved, ready to build. Written by the planning session 2026-08-06.
**Depends on:** 9C (commits `349f2f7`, `84c677f`).
**Executor:** builder / CLI session. Read this file in full before writing any code.

---

## 0. Hard constraints

1. **Never read, write, or run anything outside `E:\VideCode\ClaudeTrading_ChatGPT`.**
2. **Read `CLAUDE.md` at the repo root first and obey it.**
3. **You may commit. Do NOT push. Do NOT amend existing commits.** Work on `main`.
   Note: **you cannot actually observe CI run** without pushing, so §7 defines
   what verification is possible locally and what must be confirmed by the
   operator afterwards. Be honest about that boundary.
4. **Do NOT deploy or touch production.**
5. **Do not weaken existing CI steps** to make a new one pass.

---

## 1. Item A — `uv.lock` is out of sync (do this first; it may already be breaking CI)

**`backend/pyproject.toml:26` declares `pytest-cov>=7.1.0`, but `pytest-cov`
does not appear in `backend/uv.lock` at all.** Phase 9C installed it with `pip`
directly into `.venv` because `uv` is unavailable in this sandbox (BACKLOG §4).

CI runs `uv sync --all-groups` (`ci.yml:40`). Depending on the uv version this
either re-locks silently or fails on the mismatch — **the state of the Backend
job on `main` right now is unknown**, and if `--cov-fail-under` is added later
without the dependency present, `pytest` will error outright.

**Do:**
- Check whether `uv` is available in your environment. **If it is**, run
  `uv lock` (or `uv sync`) in `backend/` to regenerate `uv.lock` properly and
  commit it.
- **If `uv` is still unavailable**, say so plainly, do **not** hand-edit
  `uv.lock` (it is a generated file with hashes — hand-editing it is worse than
  leaving it stale), and instead make this the loudest item in your report as
  something the operator must run in a real dev environment before merging.
- Either way, check `git log` for whether `httpx` and `email-validator` have the
  same stale-lock problem (BACKLOG §4/§11 record both) and report what you find.

**This item gates the rest.** A CI job that can't install its dependencies is
worse than no job.

---

## 2. Item B — add an `e2e` job to `.github/workflows/ci.yml`

The workflow currently has two jobs, `backend` and `frontend` (read the whole
file first). Add a third; do **not** restructure the existing two.

The job needs both Python and Node, plus a browser. Sequence:

1. `actions/checkout@v4`
2. `astral-sh/setup-uv@v4` (matching the `backend` job) and `uv sync --all-groups`
3. `actions/setup-node@v4` with `node-version: "22"` and npm cache, matching the
   `frontend` job's config exactly — including `cache-dependency-path`
4. `npm ci` in `frontend/`
5. Install Playwright's browser: **Chromium only**, with OS deps
   (`npx playwright install --with-deps chromium`). Do not install all browsers.
6. Seed the E2E database (`backend/scripts/seed_e2e_data.py`)
7. Build the frontend (see §3 — **`NEXT_PUBLIC_API_URL` must be set before this**)
8. Start backend and frontend, run `npm run test:e2e`
9. Upload traces/screenshots/report as artifacts **on failure**

**Cache the Playwright browser download** if it is straightforward
(`~/.cache/ms-playwright` keyed on the Playwright version). If it complicates
the job meaningfully, skip it and say so — correctness first.

---

## 3. Landmines specific to CI

These are the things that will make the job fail in ways that look mysterious.

**`NEXT_PUBLIC_API_URL` is inlined at build time.** Next.js bakes `NEXT_PUBLIC_*`
into the bundle during `npm run build`. Setting it only at runtime does nothing —
the app will call whatever was baked in. **It must be exported before the build
step**, not before the start step. This is the single most likely failure.

**CORS must match, or login fails silently.** `settings.backend_cors_origins`
defaults to `["http://localhost:3000"]`. If the frontend is served on any other
origin, every API call fails in the browser with a CORS error and the first test
dies at login with no useful message. 9C hit exactly this locally (README
documents it). Set `BACKEND_CORS_ORIGINS` on the backend process to the exact
origin the frontend is served from.

**Use a production build, not `next dev`.** 9C had to raise Playwright's `expect`
timeout to 10s (15s for login) specifically because `next dev` compiles each
route on first visit. `next build` + `next start` removes that cost. **Do not
lower the configured timeouts as part of this phase** — just use the production
build and note in your report whether it now looks comfortably fast, so a future
phase can tighten them with evidence.

**Server readiness.** Do not sleep an arbitrary number of seconds waiting for the
servers. Either use Playwright's `webServer` config (it accepts an array, and it
waits for readiness properly) or poll a readiness endpoint — `/api/v1/health`
exists and is deliberately excluded from rate limiting. `playwright.config.ts`
currently has **no `webServer` block**; adding one is likely the cleanest route,
but it must not break the local workflow documented in the README, where
developers start servers themselves. If you add it, make it conditional or
`reuseExistingServer` so local runs are unaffected. Say which you chose.

**Mock providers.** The E2E backend must never call a real vendor. Reuse the
existing mechanism (`scripts/local_env.py` / `run_dev.py`) rather than
hand-listing environment variables in the workflow YAML — one canonical
definition, the same principle 9C's `e2e_db.py` followed.

**The seed guard.** `scripts/e2e_db.py::assert_safe_e2e_target` requires the
target to be `sqlite:///` with the filename exactly `e2e.db`. The CI job must
satisfy that, not work around it. **Do not relax the guard for CI.**

**Rate limits.** 9A's engine tier is 20 req/60s per IP. In CI everything shares
one IP. If the suite trips it, report that — the fix is the test suite, not
raising the production limit.

---

## 4. Item C — enforce the coverage floor

9C measured **93%** backend coverage but deliberately set no gate, so the number
can silently rot.

`docs/06` §21 already documents a **90%** coverage goal. Enforcing the
already-documented goal is not inventing architecture — it is making an existing
requirement real, and 93% clears it with headroom.

- Add `--cov-fail-under=90` to the CI pytest invocation (the `backend` job).
  **Keep the local default gate-free** so developers running `pytest` casually
  are not blocked — CI is the enforcement point.
- Do **not** raise it to `docs/31` §10's 95% aspiration; that would fail today.
  Record the gap between the two documented goals in BACKLOG rather than picking
  one silently.
- This depends entirely on Item A: without `pytest-cov` installed from the lock
  file, this step errors.

---

## 5. Should `e2e` block merges?

**Yes — treat it as a required check like the other two jobs**, i.e. a normal job
in the same workflow, failing the run when it fails. That is the default if you
simply add the job; do not add `continue-on-error`.

If the job proves flaky in practice, the correct response is fixing the tests
(9C's suite passed twice locally with no waits), not making the check advisory.
Say so in the docs so a future maintainer does not quietly downgrade it.

---

## 6. Documentation

- `docs/60_PHASE_9_HARDENING_ARCHITECTURE.md` — update §7: CI integration is no
  longer deferred; record what CI runs, and that E2E is a blocking check.
- `BACKLOG.md` — close the "E2E is local-only, will rot" follow-up; record the
  90% vs 95% documented-goal discrepancy (§4); update the stale-`uv.lock` entry
  with whatever you found in Item A.
- `README.md`/`CONTRIBUTING.md` — note that E2E runs in CI and how to reproduce a
  CI failure locally.
- `CHANGELOG.md` — entry.
- **No ADR** unless you make a genuine architectural decision. Adding a CI job is
  not one. Making E2E a blocking merge check arguably is — use judgment; if you
  write one it is ADR-135.

---

## 7. Verification — and its honest limits

**You cannot run GitHub Actions locally**, and you must not push. So:

**What you must do locally:**
```
cd backend && .venv/Scripts/python.exe -m pytest -q --cov=app --cov-report=term --cov-fail-under=90
```
Confirm it passes at the real number (baseline **986 passed, 93%**).

Reproduce the CI sequence by hand as closely as you can: seed the E2E DB, build
the frontend with `NEXT_PUBLIC_API_URL` exported, `next start` it, start the
backend with the right `BACKEND_CORS_ORIGINS` and mock providers, and run
`npm run test:e2e` against the **production build**. Report exact results and
runtime, and whether the production build was noticeably faster than `next dev`.

Validate the workflow YAML syntactically (e.g. a YAML parse, or `actionlint` if
available). Say which you used.

**What you cannot verify:** that the job actually passes on GitHub's runners.
Ubuntu vs Windows path handling, browser install, and service startup can all
differ. **Say this plainly in your report** and list what the operator should
watch for on the first real run.

**Do not claim CI passes.** You will not have seen it.

---

## 8. Done criteria

- `uv.lock` regenerated, or the blocker escalated clearly (Item A).
- `e2e` job added; existing `backend`/`frontend` jobs unchanged apart from §4's
  coverage flag.
- Chromium only; artifacts uploaded on failure; no arbitrary sleeps.
- `NEXT_PUBLIC_API_URL` set before build; CORS origin matched; production build used.
- Seed guard satisfied, not relaxed.
- `--cov-fail-under=90` in CI only.
- Local reproduction of the CI sequence passes.
- Docs updated.
- **One commit**, `ci:` or `chore:` prefix, ending with:

```
Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
```

---

## 9. Report back

The commit SHA, whether `uv` was available and what happened to `uv.lock`, exact
local pytest+coverage output, exact E2E results against the **production build**
plus runtime and how it compared to `next dev`, how you validated the YAML, which
readiness approach you chose and why, and — most importantly — **anything in this
spec that turned out to be wrong about the repo, or any judgment call you had to
make.**

**State explicitly that you did not observe CI run**, and list what the operator
should check on the first push.
