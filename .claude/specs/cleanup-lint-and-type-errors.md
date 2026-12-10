# Build Spec — Cleanup: Fix Ruff and Mypy Failures Before First Push

**Status:** Approved, ready to build. Written by the planning session 2026-08-06.
**Size:** Small. Nine failures across two tools.
**Why now:** CI's Backend job runs `ruff check .` and `mypy app` (`ci.yml:42-46`).
Both currently fail on `main`. Nothing has been pushed in sixteen commits, so
this has been red since Phase 9A without anyone being able to see it.
**Executor:** builder / CLI session. Read this file in full before writing any code.

---

## 0. Hard constraints

1. **Never read, write, or run anything outside `E:\VideCode\ClaudeTrading_ChatGPT`.**
2. **Read `CLAUDE.md` at the repo root first and obey it.**
3. **You may commit. Do NOT push. Do NOT amend existing commits.** Work on `main`.
4. **Do NOT relax the tooling to make errors disappear.** Specifically: do not
   raise `line-length` in the Ruff config, do not add blanket `# noqa` or
   `# type: ignore` without a specific error code and a reason, and do not add
   files to an ignore list. The point is a green signal that still means
   something.
5. **Behaviour must not change.** This is formatting and typing only. If a fix
   would alter runtime behaviour, stop and report.

---

## 1. Context — three of these are ours, six are older

Worth knowing so the fixes get the right care. Verified via
`git log --diff-filter=A`:

| Failure | File | Origin |
|---|---|---|
| mypy ×2 | `app/dependencies/rate_limit.py:65`, `app/dependencies/quota.py:71` | `0a347fc` (9A) and `a276b83` (ADR-127) — **this session** |
| E501 ×1 | `app/exceptions/quota.py:11` | `a276b83` — **this session** |
| E501 ×2 | `app/services/telegram/message_sections.py:81,148` | pre-existing |
| E501 ×1 | `tests/test_signal_monitoring_tasks.py:25` | pre-existing |
| E501 ×3 | `tests/test_telegram_message_sections.py:53,182,200` | pre-existing |

The two mypy errors sit in the rate-limiting and quota modules — the most
security-relevant code shipped this session. Treat them as real, not cosmetic.

---

## 2. Item A — the two mypy errors

Both are the same root cause:

```
error: Unsupported operand types for < ("int" and "Awaitable[Any]")  [operator]
note: Left operand is of type "Awaitable[Any] | Any"
```

`_redis_client.incr(key)` is typed `ResponseT`, which redis-py defines as a union
covering both the sync and async clients. So mypy cannot prove `count` is an
`int`, and `count > limit` fails to typecheck.

**This is a typing gap, not a runtime bug** — the sync client genuinely returns
an `int`, the tests pass, and the 429 behaviour was verified by hand. But it
blocks CI.

**Preferred fix:** the two modules currently contain a near-identical
Redis fixed-window counter (`incr`, then `expire` when the count is 1, wrapped in
a fail-open `try/except`). **Read both first.** If they are as similar as they
appear, extract one shared, correctly-typed helper and have both call it. That:

- fixes both errors at a single site rather than papering over each,
- removes real duplication, and
- follows the precedent this project has now chosen three times —
  `app/utils/time.py::as_aware_utc`, `scripts/local_env.py`, `scripts/e2e_db.py`.

**Acceptable alternative** if the two differ more than they look: a narrow
`cast(int, ...)` at each site with a short comment explaining why the cast is
sound (sync client, `ResponseT` union covers the async variant we do not use).

**Not acceptable:** a bare `# type: ignore`, or changing the fail-open semantics,
or altering what happens at the limit boundary. `count > limit` must keep meaning
exactly what it means today — 9A's manual verification confirmed the limit fires
on request 21 of 20, and that must not shift.

If you extract a shared helper, **both modules' tests must still pass unchanged**
(`test_quota.py`, `test_rate_limit.py`). Do not rewrite the tests to fit a new
shape; if they need changes, that is a signal the refactor changed behaviour —
stop and report.

---

## 3. Item B — the seven E501 line-length violations

Ruff's configured `line-length` is 100. Wrap each line. Exact locations:

```
app/exceptions/quota.py:11
app/services/telegram/message_sections.py:81
app/services/telegram/message_sections.py:148
tests/test_signal_monitoring_tasks.py:25
tests/test_telegram_message_sections.py:53
tests/test_telegram_message_sections.py:182
tests/test_telegram_message_sections.py:200
```

Wrap them the way surrounding code already wraps — match local style rather than
imposing a new one. The test-file cases are long call arguments; the
`message_sections.py` ones are worth reading carefully, since that module builds
user-facing Telegram message text and **an accidental change to a string literal
would change what users receive.** Wrap the code, never the message content.

**Do not run `ruff format` across the repo.** It would reformat far beyond these
seven lines and bury the fix in noise — the same reasoning that has kept
`npm run format:check`'s ~55 pre-existing frontend failures out of scope all
session (BACKLOG §23).

---

## 4. Item C — record the process gap

Sixteen commits landed this session without `ruff` or `mypy` ever being run
locally, even though CI runs both. That is why this surfaced incidentally, while
writing an unrelated CI spec.

Add a short `BACKLOG.md` entry recording it, and — more usefully — note in
`CONTRIBUTING.md` (or `README.md`, follow whichever already documents the local
workflow) that **`ruff check .` and `mypy app` are part of the local
pre-commit check**, alongside `pytest`. Keep it to the existing documented-commands
style; do not add a pre-commit hook or new tooling in this phase.

---

## 5. Verification — report exact output

```
cd backend && .venv/Scripts/python.exe -m ruff check .
cd backend && .venv/Scripts/python.exe -m mypy app
```
**Both must report zero errors.** This is the whole point of the task.

```
cd backend && .venv/Scripts/python.exe -m pytest -q --cov=app --cov-report=term --cov-fail-under=90
```
**Baseline: 986 passed, 93%.** The count and the coverage percentage must not
drop. If extracting a shared helper (§2) moves coverage even slightly, say so
and explain.

Frontend is untouched — say so explicitly rather than running the checks.

**Do not run the E2E suite** for this change; it exercises no path this touches.

---

## 6. Done criteria

- `ruff check .` and `mypy app` both clean.
- No tooling config relaxed; no blanket ignores; `line-length` unchanged at 100.
- Telegram message *content* byte-identical — only code layout changed.
- `test_quota.py` / `test_rate_limit.py` pass **unmodified** if you refactored.
- Coverage still ≥ 93%, tests still 986.
- `BACKLOG.md` + contributor docs updated per §4.
- `CHANGELOG.md` entry.
- **No ADR** — this is cleanup, not a decision. (If you extract the shared Redis
  helper, that is arguably a small design choice; a sentence in the CHANGELOG and
  a docstring is sufficient, same as `app/utils/time.py` got.)
- **One commit**, `fix:` prefix (it unblocks a failing CI gate, not routine
  polish), ending with:

```
Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
```

---

## 7. Report back

Exact `ruff`/`mypy` output (both should be empty/zero-error), exact pytest +
coverage numbers, which approach you took for Item A and why, confirmation that
the Telegram message strings are unchanged, the commit SHA, and **anything in
this spec that turned out to be wrong about the repo, or any judgment call you
had to make.**

**If any fix required changing behaviour to satisfy the type checker, stop and
report instead of committing it.** A green checker bought with a behavioural
change in the rate limiter is a bad trade — that module is what stands between a
911MB production box and an unthrottled public API.
