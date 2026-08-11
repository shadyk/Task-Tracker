# Final AI Review and Ownership Evidence

## AGENTS.md guardrails

- Repo-specific stack and commands included: yes — `AGENTS.md` "Tech stack" and "Confirmed commands" sections list the exact stack (Python, FastAPI, Pydantic, Uvicorn, Pytest) and exact install/run/test commands, each with a `Sources:` citation back to `README.md`, `requirements.txt`, `requirements-ci.txt`, and `app/`.

- Docs-first/read-first guardrail included: yes — `AGENTS.md` "Module 5 governance guardrails" states "Start with read-only inspection," "Prefer edits in `docs/`," and "Cite the actual repository files inspected for every repository-specific claim."

- Unexpected app/frontend edits rule included: yes — `AGENTS.md` states "Do not change `app/` unless the user explicitly approves one specific minimal fix," and "Keep changes narrowly scoped and report precisely which file changed."

## AI code review mini-log

| AI comment | Grade: Useful / Noise / Wrong | Reason | Verification or decision |
|---|---|---|---|
| Same-status PATCH bumps `updated_at` despite the code's "no-op" framing | Useful | `app/storage.py:164` shows the update dict is non-empty even on a same-status PATCH, so `model_copy` unconditionally sets `updated_at=now`; no test in `tests/test_tasks.py` or `test_activity.py` asserts `updated_at` stays unchanged on a no-op | Verified directly against `app/storage.py:164` and the test files. Logged as an action item: reconcile the "no-op" wording or skip the bump when nothing effectively changed (`docs/2.triage.md`, comment 1) |
| `CLAUDE.md`'s "do not add deployment configuration (Docker, cloud, etc.)" rule contradicts the `Dockerfile`/`.dockerignore`/CI workflow already in the repo | Useful | All four files confirmed as present via `git diff`; `CLAUDE.md`'s Do-Not line is unambiguous — a direct self-contradiction, not a stylistic nit | Confirmed against the actual files. Flagged for scope confirmation on whether Docker/CI is in-scope (`docs/2.triage.md`, comment 2) |
| `update_task`'s docstring `Raises` section omits the Pydantic-422 case that `create_task`'s `Raises` section states explicitly | Noise | `update_task`'s `Args` section already documents "unknown fields rejected" — it's just in a different docstring section than its sibling function, with no functional or reader-facing gap | No action taken — cosmetic docstring-section placement only (`docs/2.triage.md`, comment 5) |

## AI security mini-review

| Finding | File evidence | Grade: Valid / False Positive / Noise | Reason | Next action |
|---|---|---|---|---|
| SEC-01: all CRUD and activity routes are unauthenticated and publicly reachable | `README.md:4`, `app/main.py:30-233`, `Dockerfile:30` (binds `0.0.0.0`) | Valid | No-auth is an intentional, documented course-scope choice, but it is a real limitation for any reachable deployment | Record as an accepted course-scope limitation; require authentication before any shared deployment (`docs/4.security review.md`) |
| SEC-02: PATCH accepts `null` for `title`/`description` although `TaskResponse` requires strings; the update path writes the raw dict into storage unvalidated | `app/models.py:52`, `app/models.py:95`, `app/storage.py:163` | Valid | Concrete type-invariant gap; no test in `tests/test_tasks.py` covers a null-field PATCH | Add focused tests for `{"title": null}` / `{"description": null}`; decide reject-with-422 vs. normalize (`docs/4.security review.md`, `docs/6.reconcilation.md`) |
| SEC-04: `allow_credentials=True` in CORS config with no visible auth/cookies; frontend hard-codes a localhost API URL | `app/main.py:18`, `frontend/index.html:792`, `Dockerfile:26` | Noise | Only two localhost origins are allowed and no auth or cookies exist, so `allow_credentials` has no demonstrated current impact | No action now; revisit `allow_credentials`, origins, and API-base config together if auth or a non-local frontend is added (`docs/4.security review.md`) |

## Manual security check

I manually re-checked two claims against the actual code instead of accepting them at face value. A claim that the search endpoint was vulnerable to SQL injection was a false positive: `app/storage.py:102` filters an in-memory Python collection — there is no SQL anywhere in the app. A claim that task-title creation lacked validation was also a false positive: `app/models.py:29` already strips, requires, and caps titles at 200 characters. I also flagged that "is this repository public" is a governance/exposure question that code alone can't answer — it needs an external check of the actual GitHub repo visibility — so I left it open rather than guessing (`docs/6.reconcilation.md`). This matters because it kept two non-issues from being logged as real defects, and it separated a code-verifiable claim from one that genuinely needed outside evidence.

## One AI output I rejected or corrected

During the user-story phase, the AI produced acceptance criteria that looked reasonable but missed edge cases that matter in a real product: no rule for title validation after trimming whitespace, no status-transition constraints, and no case-insensitive assignee handling. I pushed back and explicitly asked it to add those rules instead of accepting the first draft. That review pass produced tighter acceptance criteria, which then shaped the backend validation directly — the `field_validator` that strips and rejects blank titles, and the `frozenset` transition guard in `app/business_rules.py`, both exist because the stories were reviewed critically rather than taken as-is. If implementation had started from the first draft, those constraints — and the tests that catch violations of them — would be missing (`docs/mid course/7.reflection.md`).

## Three AI usage rules

1. Never paste: client data, secrets, keys, or emails into an AI tool.

2. Always verify: AI-touched changes by running the test suite, reviewing the diff line by line, running the app in Docker, checking `/health`, and doing a manual scan of the affected code before accepting it.

3. Record AI contributions by: logging each AI-assisted review/decision pass as a numbered file under `docs/` (the mid-course `6.prompt-log.md` style, continued in this module's numbered `docs/` files), rather than folding AI's role silently into commit messages alone.

## Ownership statement


I'm comfortable submitting this repo as my own work because every AI claim was checked against the actual code before being accepte. <br>
The security findings AI raised were graded one by one. 
Some confirmed valid, two downgraded to Noise with enought evidence. <br>
 I ran my own manual check that caught two false positives that the triage would have missed if I'd stopped at the first pass.<br>
  When AI's first-draft output was not accepetable, (i.e the acceptance criteria), I pushed back and the resulting validation logic and tests exist because of that correction.
  <br> The final state of `app/`, the test suite, and the CI/Docker setup all trace back to a decision I reviewed and can explain, with the reasoning saved in `docs/`.
  <br>
Last and not least, the commits also shows the progres of the docs, and their validity. 
