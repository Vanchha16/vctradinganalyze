# Deploy Spec — Phase 7D/8/9 to Production

**Status:** Approved. Written by the planning session 2026-08-06.
**Target:** `vcanalyzetrading.site` — AWS EC2, Ubuntu 24.04, **native** deployment
(systemd + venv + apt Postgres/Redis, behind Nginx). **Not Docker** — the
`docker-compose.yml` in this repo is dev-only and must not be used here.
**Executor:** CLI session with SSH access to the box.

> **The code is already pushed.** `origin/main` is at `a9f0bd9`. This spec covers
> deploying it. It is 22 commits ahead of what is running in production.

---

## 0. Hard constraints — read before anything else

1. **This is a live production system.** Every step below is reversible or has a
   stated rollback. If something is not reversible and not covered here,
   **stop and ask the operator.**
2. **Never print, echo, `cat`, or commit the contents of the production `.env`.**
   You will need to *add* keys to it (§5). Add them without dumping the file.
   Never paste a secret value into your report.
3. **Do not `git push` from the box.** The box pulls; it never publishes.
4. **Do not run `git reset --hard`, force-push, or drop/recreate any database.**
5. **Do not disable or bypass the firewall, Nginx auth, or systemd security
   settings** to make something work.
6. **The box is severely resource-constrained** — 911MB RAM (~330MB already in
   swap) and roughly **1.2GB free disk** as of the last deployment (BACKLOG §10).
   §6 exists because of this. Take it seriously; a full disk mid-build is the
   most likely way to take the site down today.
7. If the operator has not confirmed **CI is green** on `a9f0bd9`, stop and ask.

---

## 1. Discover before you assume

**Do not assume service names, paths, or unit files.** The only thing recorded in
this repo is that `claudetrading-worker` and `claudetrading-beat` exist
(BACKLOG §10). The API service name, the app directory, the Nginx site file, and
the Node/frontend process manager are **not** documented.

First, establish and report:
- `systemctl list-units --type=service | grep -i claude` (or similar) — the real
  unit names
- The app checkout directory and which user owns it
- The API unit's current `ExecStart` line
- The Nginx site config path and its current `server` block for this domain
- How the frontend is served (systemd unit? `next start`? static?)
- `df -h` and `free -h` — **record these before you change anything**
- The currently deployed commit (`git -C <dir> rev-parse --short HEAD`)

**Report all of this before proceeding to §2.** If anything is ambiguous, ask.

---

## 2. Back up first

- **Database dump** before any migration: `pg_dump` to a file **outside** the app
  directory, and confirm its size is non-zero. Note where you put it.
- **Copy the current systemd unit file(s) and the Nginx site file** to `.bak`
  alongside, so §4/§7 are one `cp` away from being undone.
- Record the current commit SHA (§1) — that is the rollback target.

**Check free disk before dumping.** If the dump would not comfortably fit, stop
and report rather than filling the disk.

---

## 3. Pull and install backend

```
git -C <app_dir> fetch origin
git -C <app_dir> log --oneline HEAD..origin/main    # review what is landing
git -C <app_dir> pull --ff-only origin main
```

`--ff-only` deliberately: if the box has local commits, **stop and report** —
do not merge or rebase production.

Then install backend dependencies with `uv sync` (the lockfile was regenerated
this session and now correctly includes `pytest-cov`, `prometheus-client`, and a
corrected `httpx` entry).

---

## 4. Migration

One new migration landed this session (Phase 9B: `failed_login_attempts` /
`locked_until` on `users`). It uses `batch_alter_table`, which on Postgres is a
plain `ALTER` — fast, and safe on a table this size.

```
alembic upgrade head
alembic check
```

Report both outputs. `alembic check` may flag a **pre-existing**
`telegram_accounts` drift (BACKLOG §26) — that is a known SQLite-rendering
artifact and has been passing in CI against Postgres; report it but do not
"fix" it here.

**Rollback:** `alembic downgrade -1` restores the prior schema; the §2 dump is
the backstop.

---

## 5. Configuration — the part that makes Phase 9A actually work

**Without these, the deploy is worse than not deploying**: the rate limiter
collapses into a single global bucket for all traffic, and the frontend breaks
outright on CORS.

Add/update in the production `.env` (do not print the file):

1. **`BACKEND_CORS_ORIGINS`** — must list the **real production origin(s)**, e.g.
   the `https://` domain the frontend is served from. The code default is
   `["http://localhost:3000"]`. If this is wrong, every API call from the
   deployed frontend fails in the browser. **Confirm the exact value with the
   operator before setting it.**
2. **`METRICS_AUTH_TOKEN`** — a fresh random value the operator supplies. **You
   must not invent, generate, or choose this.** Ask for it. If the operator
   declines to set one, that is fine — `/metrics` returns 404 when unset, which
   is the intended fail-closed default.
3. **Leave every existing key alone.** Do not "tidy" the file.

**Note on the Telegram token:** the value in git history is compromised and must
be revoked by the operator via BotFather. **Do not deploy a Telegram token
yourself.** If `TELEGRAM_BOT_TOKEN` is currently set on the box to that old
value, flag it and let the operator decide — do not silently clear it.

---

## 6. systemd — add the proxy-header flags

The API runs behind Nginx. Without these flags, `request.client.host` resolves to
the proxy's loopback address for every request, which means:
- the per-IP rate limit becomes one shared global bucket, and
- the audit trail keeps recording the wrong IP (a pre-existing bug 9A fixes).

Edit the API unit's `ExecStart` to include:

```
--proxy-headers --forwarded-allow-ips 127.0.0.1
```

`127.0.0.1` assumes Nginx and the app share a host, per `docs/27`. **Verify that
is actually true on this box** (§1) — if Nginx runs elsewhere, this value must
be the proxy's real address instead, and you should stop and confirm.

Then `systemctl daemon-reload`. Do not restart yet if the frontend build (§7)
still has to run — sequence restarts in §8.

---

## 7. Frontend build — the disk-risk step

**`npm ci` + `npm run build` are the most dangerous commands in this deploy.**
`node_modules` and `.next` are the box's main disk consumers and there was
~1.2GB free at last check.

Before running anything:
- `df -h` again. If free space is under a comfortable margin for a full
  `node_modules` + `.next` rebuild, **stop and report** rather than trying.
  Clearing `npm` cache (`npm cache clean --force`) and the old `.next` are the
  usual reclaims — do those deliberately, one at a time, reporting space
  recovered.

**`NEXT_PUBLIC_API_URL` is inlined at build time.** It must be exported/set to
the production API URL **before** `npm run build`, not before starting the
server. Getting this wrong ships a bundle pointing at the wrong API and the
symptom is a site that loads but cannot log in.

---

## 8. Nginx — restrict `/metrics`

`/api/v1/metrics` exposes route names, error rates, traffic volume, and
latencies. The token is defence in depth; **Nginx is the real boundary.**

Add a location rule denying external access to `/api/v1/metrics` (allow
localhost only, or deny outright). Then `nginx -t` **before** reloading — a bad
config plus a reload takes the whole site down. Only `systemctl reload nginx`
after `nginx -t` passes.

---

## 9. Restart and verify

Restart the API, worker, and beat services. Watch `journalctl -u <unit> -n 50`
for each and confirm clean startup — especially beat, which schedules the hourly
signal job.

Then verify from **outside** the box where noted:

1. `GET /api/v1/health` → 200, and response carries `x-content-type-options`,
   `x-frame-options`, `referrer-policy`
2. **Load the real site in a browser.** Log in. Confirm no CORS errors in the
   console. This is the single most important check — §5's CORS value is the
   most likely thing to be wrong.
3. **Real client IP:** perform a login, then check the newest `audit_logs` row's
   `ip_address` is your **actual public IP**, not `127.0.0.1`. This proves §6
   worked. If it says `127.0.0.1`, the flags did not take effect — fix before
   considering the deploy done.
4. **Rate limiting:** a burst against one `/analysis/*` endpoint eventually
   returns `429` with `{"error":"quota_exceeded",...}`, while `/health` keeps
   returning 200. **Do this deliberately and briefly** — you are throttling your
   own production site for the duration of the window.
5. `/api/v1/metrics` from **outside** → blocked by Nginx. From localhost with no
   token → 404. With the token (if set) → Prometheus text.
6. `free -h` / `df -h` again — compare against §1's numbers and report the delta.

---

## 10. Rollback

If anything in §9 fails and cannot be fixed quickly:

1. `git -C <app_dir> checkout <previous SHA>` (recorded in §1)
2. `alembic downgrade -1` if the migration is implicated
3. Restore the `.bak` systemd unit and Nginx site file, `daemon-reload`,
   `nginx -t`, reload
4. Rebuild the frontend from that commit if it was rebuilt
5. Restart services and re-verify `/health` plus a browser login

**Prefer rolling back over debugging live.** Report what failed; the fix can be
made properly and redeployed.

---

## 11. Report back

- Everything discovered in §1 (unit names, paths, before/after `df -h`/`free -h`)
- Where the DB backup is and its size
- `alembic upgrade`/`check` output
- Confirmation that `BACKEND_CORS_ORIGINS` was set to the real origin (state the
  origin — that is not a secret — but **never** print the `.env`)
- The exact final `ExecStart` line
- The Nginx rule added, and that `nginx -t` passed before reload
- **The result of every check in §9**, especially #3's audit-log IP
- Whether the old Telegram token is still present on the box
- Anything you had to stop and ask about, and anything in this spec that turned
  out to be wrong about the actual box

**If you are not confident a step is safe, stop and ask rather than improvising
on production.** A half-finished deploy that is reported honestly is recoverable;
a "successful" one that quietly broke CORS or the rate limiter is not.
