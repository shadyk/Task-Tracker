# Task: reconcile the supplied AI and manual findings using the prior repository evidence.

Files used: [README.md](/Users/shadyk/Desktop/AI AUB/task-tracker/README.md), [app/models.py](/Users/shadyk/Desktop/AI AUB/task-tracker/app/models.py), [app/storage.py](/Users/shadyk/Desktop/AI AUB/task-tracker/app/storage.py), [app/main.py](/Users/shadyk/Desktop/AI AUB/task-tracker/app/main.py), and [frontend/index.html](/Users/shadyk/Desktop/AI AUB/task-tracker/frontend/index.html).

Edit permission: not needed.

| Agreement | AI-only | You-only |
| --- | --- | --- |
| None confirmed. The manual claim that title creation lacks validation conflicts with [app/models.py (line 29)](/Users/shadyk/Desktop/AI AUB/task-tracker/app/models.py:29), which strips, requires, and limits titles to 200 characters. | SEC-01: unauthenticated API is a valid course-scope limitation before external deployment. | Public repository: needs evidence. A public Git remote/repository-page check is needed; repository code alone cannot establish public visibility. |
|  | SEC-02: nullable PATCH fields can conflict with the string-only response model; valid, pending a focused runtime test. | SQL injection in search: not confirmed / false positive based on visible code. Search filters an in-memory collection, not SQL ([app/storage.py (line 102)](/Users/shadyk/Desktop/AI AUB/task-tracker/app/storage.py:102)). |
|  | SEC-03: unbounded field and in-memory collection growth; valid as a future exposure/availability limitation. | No title validation: false positive; create-title validation exists in [app/models.py (line 29)](/Users/shadyk/Desktop/AI AUB/task-tracker/app/models.py:29). |
|  | SEC-04–05: AI-raised but previously graded as noise, not backlog items. |  |

AI coverage was strongest on code-level validation and production-readiness risks, including ones not surfaced in the manual scan.

The manual scan highlighted repository visibility, but that is a governance/exposure question requiring external evidence rather than a code-only conclusion.

| Rank | Finding | Why it matters | Suggested owner | Next action |
| --- | --- | --- | --- | --- |
| 1 | SEC-01: no authentication for reachable deployments | Anyone able to reach the service can read, create, modify, and delete tasks. | Course/project owner | Record it as accepted local-course scope; require authentication and authorization before shared deployment. |
| 2 | SEC-02: nullable PATCH type mismatch | A null update may violate the task response/storage type invariant and cause an error or invalid state. | Backend | Add focused tests for null title and description; then reject or normalize null values. |
| 3 | SEC-03: unbounded inputs and in-memory growth | Large inputs or repeated writes can exhaust memory or make list/search operations degrade if the app is exposed. | Backend | Define future deployment limits: field/request sizes, result pagination, activity retention, and rate limiting. |
