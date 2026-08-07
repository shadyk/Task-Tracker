Comment summary: 1. Same-status PATCH bumps updated_at despite three "no-op" doc claims
Bucket: Useful
Evidence needed or evidence found: Found: storage.py:164 — updates={"status":"ToDo"} is non-empty, so line 168's
model_copy unconditionally sets updated_at=now, even when the status didn't change. Re-checked test files myself —
tests/test_tasks.py and test_activity.py never assert updated_at on a same-status PATCH; only assert "updated_at" in
body exists (line 20), which doesn't check the value. Claim holds.
Action: Action item: reconcile the "no-op" wording with the real updated_at bump, or make the code skip the bump when
nothing effectively changed.
────────────────────────────────────────
Comment summary: 2. CLAUDE.md "no Docker" rule contradicts Dockerfile/.dockerignore/CI added in the same diff
Bucket: Useful
Evidence needed or evidence found: Found: all four files verified as new in git diff main...HEAD; CLAUDE.md's Do-Not line
is unambiguous. This is a direct self-contradiction, not a stylistic nit.
Action: Action item: get scope confirmation (is Docker/CI in-scope for Module 4?) and update CLAUDE.md accordingly.
────────────────────────────────────────
Comment summary: 3. CLAUDE.md says pytest 8.3.5, requirements-ci.txt/CI actually use 9.1.1
Bucket: Useful
Evidence needed or evidence found: Found: confirmed both file contents directly. Small fix, real inconsistency — a
student or grader following CLAUDE.md's stated mismatch in CI.
Action: Action item: update CLAUDE.md's pytest version to match requirements-ci.txt.
────────────────────────────────────────
Comment summary: 4. TaskUpdate.validate_title [VERIFY] note has no test for {"title": null}
Bucket: Useful
Evidence needed or evidence found: Found: re-ran the grep myself — no test in tests/*.py sends an explicit null title.
The docstring itself already flags this as unrculative risk.
Action: Action item: add the test, then remove [VERIFY] once behavior is locked in.
────────────────────────────────────────
Comment summary: 5. update_task docstring's Raises section omits the Pydantic-422 case that create_task's Raises section

states explicitly
Bucket: Noise
Evidence needed or evidence found: Found: verified — update_task's Args section already documents Unknown fields are
rejected (extra="forbid"), just not repeated uon isn't missing from the docstring, only
placed in a different section than its sibling. No functional or reader-facing gap.
Action: No action — cosmetic docstring-sectionff.
────────────────────────────────────────
Comment summary: 6. README's run command omitscludes it
Bucket: Noise
Evidence needed or evidence found: Found: conft --port is 8000, so the two commands are
behaviorally identical. Pure wording variance with zero functional impact.
Action: No action.
────────────────────────────────────────
Comment summary: 7. README's Project Structurei.txt, Dockerfile, .dockerignore,
.github/workflows/
Bucket: Noise
Evidence needed or evidence found: Found: confirmed all four are absent from the tree and present in the diff. But this
is a cosmetic completeness gap in an illustraton that misleads about behavior — and it's a
downstream symptom of comment #2 (fix the scope question there, and whether these files stay is the real decision).
Action: No action as a standalone item — resolther this even needs updating.

Summary: 4 Useful, 3 Noise, 0 Wrong. Nothing hnvents a problem — every comment's factualclaims checked out against the actual files. The Noise items (5, 6, 7) are all real-but-trivial nits where the practical impact is zero or the information already exisending diff review time on.