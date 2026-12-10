# Build Spec — Symbol (Asset) Management for Admins

**Status:** Approved, ready to build. Written by the planning session 2026-08-07.
**Purpose:** Let an admin control which symbols the bot collects data for,
analyses, and generates signals on — from the UI, without DB access.
**Executor:** builder / CLI session. Read this file in full before writing any code.

---

## 0. Hard constraints

1. **Never read, write, or run anything outside `E:\VideCode\ClaudeTrading_ChatGPT`.**
2. **Read `CLAUDE.md` at the repo root first and obey it.**
3. **You may commit. Do NOT push. Do NOT deploy.**
4. **Do NOT read, print, or commit `backend/.env`.**
5. **Start the local backend only via `backend/scripts/run_dev.py api`.**
6. **Verification MUST include `ruff check .` and `mypy app`.**
7. **No migration should be needed** (§2). If you think one is, stop and report.

---

## 1. Why this matters beyond convenience

`Asset.is_active` already gates **three** production pipelines:

- `workers/market_data_tasks.py:50` — provider requests (Twelve Data free tier is
  800/day; the current schedule requests ~1,855 per asset per day, so asset count
  is the primary quota lever)
- `workers/signal_tasks.py:136` — hourly AI signal generation (real OpenAI spend
  per asset, per hour)
- `services/news_ingestion_pipeline.py:65` — news asset matching

So this feature is also the **cost and blast-radius control** for the whole
automated pipeline. Deactivating an asset immediately stops all three for it, with
no code change and no deploy. Treat correctness here as production-critical.

---

## 2. No migration

Verify before writing anything:
- `Asset.is_active` exists (`models/asset.py:35`, `Boolean`, default `True`)
- `AssetRepository` already has `get_by_id`, `get_by_symbol`, `list_active`,
  `list_filtered`, `count_filtered`, `create`
- `Asset.symbol` is already `unique=True, index=True`

What is missing is only write endpoints and a UI.

---

## 3. Backend

### 3.1 Repository

Extend `AssetRepository` with what is missing (an update/save path). Reuse
`list_filtered`/`count_filtered` for the admin list — do **not** write a second
filtering implementation.

### 3.2 Service — `AdminAssetService`

New service under `app/services/`, mirroring `AdminUserService`'s shape
(constructor takes repositories, one public method per use case, private
`_audit`/`_commit` helpers). **Read `admin_user_service.py` first.**

Operations:
- **list** — with `search` (symbol/name), `market_type`, `is_active` filters, and
  pagination
- **create** — symbol, name, market_type, optional exchange/base/quote currency
- **update** — name, market_type, exchange, currencies (**not** symbol — see below)
- **activate / deactivate** — the `is_active` toggle

**Symbol is immutable after creation.** It is the natural key every
`price_candle`, `indicator_result`, and `smc_event` row is tied to through
`asset_id`, and provider symbol mapping keys off it (docs/41). Renaming it would
silently orphan the meaning of all existing history. Reject the attempt with a
clear error; do not allow it.

**No hard delete.** `Asset` has cascading relationships to `candles`,
`indicator_results`, and `smc_events`. Deleting an asset would destroy the price
history that every past analysis was built on. Deactivation is the supported
"remove it" action. If you believe a delete is genuinely needed, report it rather
than building it.

**Audit every mutation.** Every admin mutation in this project writes an
`AuditLog` row (`AdminUserService._audit`, all seven operations; the two
maintenance actions in `AdminSystemService`). Follow that pattern for create,
update, activate, and deactivate. Phase 8F's Audit Logs page will surface them
immediately.

### 3.3 Routes

Add to a new `app/api/v1/routes/admin_assets.py`, mirroring `admin_users.py`.
Register in `app/api/v1/router.py`. **Gate with `require_admin`** from
`app/dependencies/rbac.py` — do not write a new role check.

```
GET    /admin/assets              list + search/filter/paginate
POST   /admin/assets              create
PATCH  /admin/assets/{id}         update mutable fields
POST   /admin/assets/{id}/activate
POST   /admin/assets/{id}/deactivate
```

**Match `GET /admin/users`' pagination convention exactly** (param names,
response envelope). Read it and copy; do not invent a second convention.

Note `apiPatch` already exists in the frontend client (added Phase 8D), so
`PATCH` is the natural verb here — unlike Watchlists, which needed `apiPut` added.

### 3.4 Behaviour on deactivate — decide and record

Deactivating stops *future* work automatically (all three consumers filter on
`is_active`). But existing `ACTIVE`/`TRIGGERED` signals for that asset will
remain open and continue to be monitored.

**Recommended:** leave them to resolve naturally — a live call should not vanish
because someone tidied the symbol list. Do **not** silently cancel them.

State what you chose in the ADR. If you expose anything in the UI about this,
make it explicit rather than implied.

---

## 4. Frontend

New admin page at `frontend/app/(protected)/admin/assets/page.tsx`.

- Add a nav entry to the existing **role-gated Admin group** in
  `components/layout/nav-config.ts` (the group already exists and is gated —
  extend `NAV_GROUPS`, do not create a new structure).
- **Reuse the existing admin table/filter-bar/pagination components** in
  `features/admin/components/` (`user-table.tsx`, `user-filter-bar.tsx`,
  `audit-log-filter-bar.tsx` are your models). **No new UI primitives.**
- Columns: symbol, name, market type, active status, and actions.
- Create dialog and edit dialog — reuse `add-user-dialog.tsx` /
  `edit-user-dialog.tsx` as structural models.
- **Deactivate must be behind a confirmation** using the existing
  `confirm-action-dialog.tsx`, and the copy must say plainly what stops: market
  data collection, AI signal generation, and news matching for that symbol.
  This is not a cosmetic toggle.
- Extend `services/admin.ts` (do **not** create a second admin service module)
  and add types to `services/types.ts` alongside the existing `Admin*` types.
- Hooks following `use-admin-users.ts` / `use-admin-logs.ts`. Mutations must
  invalidate the asset list query.
- Loading / error / empty states consistent with the rest of the admin area.

---

## 5. ADR-138

Append to `docs/36_DECISION_RECORDS.md` after the current highest ADR, matching
the neighbouring format. Cover:
- Symbol immutability after creation and why (natural key for all history +
  provider mapping, docs/41)
- No hard delete; deactivation is the removal path, and why (cascading history)
- That `is_active` is the single control point for three pipelines, making this
  the operational cost lever
- The §3.4 decision on existing open signals
- That contracts are inferred — `docs/04` has no admin asset endpoints

Also update `docs/04` (add the endpoints), `docs/30`, `BACKLOG.md`, `CHANGELOG.md`.

---

## 6. Tests

Follow `tests/test_admin_users_api.py` and `tests/test_admin_system_api.py`.

- each endpoint returns its documented shape
- **every endpoint rejects a non-admin with 403 and unauthenticated with 401**
- create rejects a duplicate symbol (the unique constraint) with a clean error,
  not a 500
- **symbol cannot be changed via update** — explicit test
- deactivate sets `is_active=False`; activate reverses it
- **`AssetRepository.list_active` excludes a deactivated asset** — this is the
  test that proves the pipelines are actually gated, and is the most important
  one here
- every mutation writes an `AuditLog` row with the correct actor
- pagination and each filter work, including the empty case

---

## 7. Verification

```
cd backend && .venv/Scripts/python.exe -m ruff check .
cd backend && .venv/Scripts/python.exe -m mypy app
cd backend && .venv/Scripts/python.exe -m pytest -q --cov=app --cov-report=term --cov-fail-under=90
cd backend && .venv/Scripts/python.exe -m alembic check
```
**Baseline: 994 passed, 93.04%, both linters clean.** Expect only the known
pre-existing `telegram_accounts` drift.

```
cd frontend && npm run typecheck && npm run lint && npm run build
```

**Manual — backend via `run_dev.py api`, logged in as admin.** Report what you
actually observed:
- create a new symbol; it appears in the list
- deactivate an existing symbol; confirm it disappears from `GET /assets`
  (the public list filters on active) and that the confirmation copy is accurate
- reactivate it
- attempt to change a symbol → rejected
- attempt a duplicate symbol → clean error, not a 500
- the resulting audit rows appear in Admin → Audit Logs
- a non-admin cannot see the nav entry or reach the page

**Do not run the E2E suite** unless you touched a flow it covers; say which.

---

## 8. Done criteria

- Five endpoints live, `require_admin`-gated, matching `/admin/users` conventions.
- Symbol immutable; no hard delete; every mutation audited.
- Admin Assets page reusing existing components; deactivate behind an accurate
  confirmation.
- `list_active` exclusion proven by test.
- No migration, no new dependency, no new UI primitives.
- ADR-138 + docs updated.
- Ruff clean, mypy clean, coverage ≥ 90%, frontend builds.
- **Two commits**: backend, then frontend. `feat:` prefix, each ending with:

```
Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
```

---

## 9. Report back

Both commit SHAs, exact ruff/mypy/pytest/coverage and frontend output, **what you
observed in the manual walkthrough**, your §3.4 decision, and **anything in this
spec that turned out to be wrong about the repo, or any judgment call you had to
make.**

Note for the operator in your report: once this ships, deactivating all but one
symbol is the supported way to run a low-cost single-symbol test, and it reduces
Twelve Data quota consumption and OpenAI spend proportionally.
