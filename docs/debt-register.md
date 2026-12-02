# Technical debt register

<!--
  Installed by /zero (stage 2: memory). Yours to edit; Zero updates never touch it.
-->

What was knowingly deferred on Dialfa BI, why, and what would make it urgent.

This is not a list of everything imperfect. It is a list of **decisions to defer**, made
deliberately, by someone, at a known time. If nobody decided it, it is not debt, it is just code
that could be better.

## Why this file exists

Debt that lives in people's heads is indistinguishable from debt nobody knows about, right up until
the person leaves. Written down, it can be traded against new work honestly: "we can ship this in
two days if we accept the shortcut in row 4" is a conversation, and "it'll be fine" is not.

The field that does the real work is **the trigger**. Debt without a trigger accumulates forever,
because there is never a day when paying it is obviously more important than shipping. A trigger
turns it into a decision with a date attached.

## How entries move

Added when the decision to defer is made, in the same pull request as the shortcut. Removed when
paid, with a link to the change that paid it. Reviewed when its trigger fires, which is the only
scheduled event this file has.

An entry has a table (**Added**, **Where**, **Decided by**) and then: *What was deferred*, *Why it
was the right call then*, *What it costs while it stands*, *The trigger*, *Estimated cost to pay*.

---

## Found, waiting on a decision

Found by reading the repository, at install on 2026-12-01 or in the debt pass of 2026-12-02 (each
entry says which). Nobody has decided to defer these yet, so they are not debt until Diego says
"later" (move it to Open, with a trigger) or fixes it.

### Credential values are public in the history: three things to rotate

| | |
| --- | --- |
| **Added** | 2026-12-01; made exact on 2026-12-02 |
| **Where** | The history of a public repository. File and line numbers below are as of `96cfab4`, the `main` before the values were removed |
| **Decided by** | Nobody yet. Rotating is Diego's: it is a change on Azure and on Railway |

**What it is.** The files no longer print the values (2026-12-02), and the app no longer ships a
session key. That does not make any of them secret again: the repository is public, every value
below is in its history, and rewriting history is denied here. Whether each one is still live was
not checked, because production's variables and the Azure server cannot be read from a session.
Each item is closed by rotating, or by Diego confirming the value is dead.

1. **The Azure SQL Server login's password** (the server `DB_SERVER` defaults to; xERP and the old
   SPISA live on it). The login name and its password were printed together in:
   - `DEPLOY_NOW.md` lines 25 and 26 (since `4076b4d`, 2025-10-01; the file is now deleted)
   - `dialfa-analytics/README.md` lines 184 and 185 (since `e91d684`, 2025-09-26)
   - `dialfa-analytics/setup.py` lines 72 and 73 (since `e91d684`)
   - `dialfa-analytics/config.py` lines 12 and 13, as defaults (from `e91d684` until `35682af`,
     2026-11-04)

   **To rotate:** change that login's password on the Azure SQL Server (as the server admin, on
   `master`: `ALTER LOGIN [<the login>] WITH PASSWORD = '<new>'`; if it is a user contained in
   each database instead, `ALTER USER` in xERP and in SPISA). Then set the new value in the Railway
   variable `DB_PASSWORD` (the `infra-change` skill; the service restarts) and in anything else
   that signs in with that login, which this repository cannot list. The Azure firewall limits who
   can try the password; it does not make the password unknown.

2. **The session key, `SECRET_KEY`.** Two values are public:
   - the one `DEPLOY_NOW.md` line 22 gave as the value to set in Railway (since `4076b4d`)
   - the fallback the code used when the variable was not set: `dialfa-analytics/app.py` line 45
     and `dialfa-analytics/config.py` line 35 (since `e91d684`, until 2026-12-02)

   With either of them a person can sign a session cookie for the dashboard's admin without knowing
   its password, and read everything behind the login. **If Railway's `SECRET_KEY` is the value from
   `DEPLOY_NOW.md`, the change of 2026-12-02 does not help: the variable wins.** If the variable
   was never set, production has been on the fallback, and that change replaces it with a random
   key on its first deploy.

   **To rotate:** in his own terminal, `python -c "import secrets; print(secrets.token_hex(32))"`,
   and set the output as the Railway variable `SECRET_KEY` (the `infra-change` skill). Everyone is
   logged out once. Do this whatever the variable holds today: it also stops every deploy logging
   everyone out.

3. **The two dashboard passwords that used to be in the code.** `dialfa-analytics/auth/models.py`
   lines 35 and 43 defined two users with literal passwords (from `4076b4d`, 2025-10-01, until
   `6700ddb`, 2026-11-05), and `AUTHENTICATION.md`, `TESTING_AUTH.md` and the README of those
   commits repeat them. The code no longer accepts them: the only user is the one in
   `ADMIN_USERNAME` and `ADMIN_PASSWORD_HASH`.

   **To check:** that the password behind `ADMIN_PASSWORD_HASH` is not one of those two. If it is,
   `cd dialfa-analytics && python scripts/admin_hash.py` with a new password, and set the hash in
   Railway.

Not a secret, for completeness: `DEPLOY_NOW.md` line 6 carried the Railway project's id in a URL.

**What it costs while it stands.** Item 2 is the one with reach: the dashboard is on a public host
and shows customers by name, what each owes and their payments. Item 1 is a database login to the
company's ERP data, behind a firewall rule.

**A trigger to consider.** Now.

**Estimated cost to pay.** Minutes each for items 2 and 3. Item 1 depends on what else uses that
login.

### The rollback is not written

| | |
| --- | --- |
| **Added** | 2026-12-01; rewritten 2026-12-02 when a drafted procedure was withdrawn |
| **Where** | `docs/runbook.md`, "Rolling production back" |
| **Decided by** | Nobody yet |

**What it is.** The runbook names the two paths the repository and Railway support (Railway's
rollback of an earlier deployment, and a revert merged to `main`) and no steps. A step-by-step
procedure was drafted on 2026-12-02 and withdrawn: three review rounds each found a case its
decision block got wrong. Neither path was ever run: there is no staging to rehearse on, which is
why Zero's rollback gate stays off, and a rehearsal on production is a production change.

**What it costs while it stands.** The first rollback tests the instructions during an incident.

**A trigger to consider.** The first bad deploy; or a quiet hour in which Diego rolls production
back one deployment and forward again, and corrects the section with what he saw.

**Estimated cost to pay.** Half an hour.

### Dependency ranges open at the top

| | |
| --- | --- |
| **Added** | 2026-12-01 |
| **Where** | `dialfa-analytics/requirements.txt` |
| **Decided by** | Nobody yet |

**What it is.** Every dependency but `sqlalchemy` is `>=` with no ceiling and there is no lock file,
so each Railway build installs whatever is newest that day.

**What it costs while it stands.** A build can break on a release nobody chose, as SQLAlchemy 2.1
did, and the local suite cannot see it because it runs on what is installed here. One data point:
on 2026-12-02 the suite passed in a `python:3.11-slim` container with the newest versions the
ranges allowed that day. It says nothing about the next day's.

**A trigger to consider.** The next deploy broken by a dependency.

**Estimated cost to pay.** Small: pin to the versions the suite runs on. The versions were left
alone on 2026-12-02 on purpose: choosing them is a decision, and a pin that differs from what
production runs today is itself a deploy risk.

### Real customer names in the tests, the MCP's texts and the history

| | |
| --- | --- |
| **Added** | 2026-12-02 |
| **Where** | `dialfa-analytics/tests/test_cobranzas.py`, `tests/test_mcp.py`, `routes/mcp.py`, `analytics/cobranzas.py`, `docs/mcp.md`; the history of `Database_Analysis_Report.md` |
| **Decided by** | Nobody yet |

**What it is.** `Database_Analysis_Report.md` listed ten customers by name, two of them private
persons, with their balances and revenue. The names were replaced with "Customer A" to "Customer J"
on 2026-12-02; they remain in the history, and the report still carries the company's totals. The
fake rows in the tests, the examples in the MCP's tool descriptions and `docs/mcp.md` use the names
of some of the same customers, with invented amounts.

**What it costs while it stands.** A public repository names who Dialfa sells to, and its history
says how much some of them owed in September 2025.

**The decision wanted.** Two, both Diego's. Whether the repository stays public (changing its
visibility is denied to a session). And whether the tests and the MCP's texts move to invented
names: the examples in `routes/mcp.py` are what the router model reads in production, so that is a
change to what agents see, not a rename.

**Estimated cost to pay.** An hour for the rename, with the suite as the check.

### Three small things in the code, seen while reading

| | |
| --- | --- |
| **Added** | 2026-12-02 |
| **Where** | `dialfa-analytics/cache_config.py`, `dialfa-analytics/app.py` |
| **Decided by** | Nobody yet |

**What it is.**

- `cache_config.py` logs the first 20 characters of `REDIS_URL` at startup. For a URL shaped
  `redis://default:<password>@host` that is the first four characters of the password, in the log.
- `/api/system-info`, `/clear_session` and `/api/my-ip` answer without a login. The first one
  counts customers and transactions through the old SQL Server connection; the last one calls three
  outside services on every request and, on an error, answers with the request's headers.
- `app.py` sets `DEBUG = True` one line before `config.py` overrides it. It has no effect, and it
  reads as if it did.

**What it costs while it stands.** Little each. The first is a piece of a secret in a log; the
second is a public route that costs outbound calls.

**A trigger to consider.** The next change that touches either file.

**Estimated cost to pay.** Under an hour for the three, with a test for each route.

### Production's `database` answered "disconnected" once on 2026-12-02

| | |
| --- | --- |
| **Added** | 2026-12-02 |
| **Where** | Production, `GET /api/health` |
| **Decided by** | Nobody yet |

**What it is.** Two reads of the public health check eight minutes apart: `database: disconnected`
at 10:18 and `database: connected` at 10:26 (the timestamps the app answered, its own clock), both
`xerp: ok`. Nothing was deployed in between. The health check runs a real `SELECT 1` in whichever
of the 4 workers takes the request, so one worker with a broken connection would look like this.
It was not investigated: the logs are on Railway.

**What it costs while it stands.** Not known. If one worker loses the sales base, a share of the
dashboard's and the MCP's requests fail.

**The decision wanted.** Diego reads the Railway log around that time for the warning
`Health probe` or a connection error, and says whether it is worth a change.

### A green review now deploys to production with no person in between

| | |
| --- | --- |
| **Added** | 2026-12-02 |
| **Where** | `.claude/rules/approvers.json`, `docs/working-agreements.md` section 3 |
| **Decided by** | Diego decided the sign-off off on 2026-12-02; he has not yet confirmed this consequence of it |

**What it is.** Not found at install: it follows from the decision of 2026-12-02. The sign-off
before a merge is off, and under autopilot a session merges on a green code review without anyone
saying "merge". On this repository a merge to `main` is the production deploy (Railway builds and
deploys it by itself), so the code review is the only thing between a change and production.
Autopilot's stop before "a production deploy" is not a stop here unless it is applied to the merge
itself: nothing is deployed by hand, the deploy is the merge.

**What it costs while it stands.** A change the review passed and that is wrong reaches the app
that reads Dialfa's commercial data before a person has looked. There is no CI and no staging
below it, and the rollback has never been rehearsed (the entry above).

**A trigger to consider.** Diego reading this entry: confirm it (move it to Open with a trigger,
such as the first bad deploy that a person's look would have caught), or turn the sign-off back on
for this repository alone (`required: true` in `.claude/rules/approvers.json`).

**Estimated cost to pay.** Minutes: one line in `.claude/rules/approvers.json` and the sentence in
the working agreements, section 3.

---

## Open

_Nothing deferred by decision yet._

---

## Paid

<!--
  Kept rather than deleted. A record of debt actually being paid is the thing that makes the team
  believe entries here are real and not a graveyard.
-->

- **Nobody can prove which commit production runs** (found 2026-12-01). Paid 2026-12-02:
  `/api/health` answers the deployed commit and `verify-production` asserts it. `CHANGELOG.md`,
  "`/api/health` answers the deployed commit". Still to be seen on the first deploy: that Railway
  hands the variable to this service.
- **Documents older than the code** (found 2026-12-01). Paid 2026-12-02: `DEPLOY_NOW.md` deleted,
  `RAILWAY_SETUP.md` and `dialfa-analytics/README.md` rewritten against `config.py`. `CHANGELOG.md`,
  "The deployment documents say what the code does".
- **What a rollback is, is not written down** (found 2026-12-01). Not paid: the two supported
  paths are named in `docs/runbook.md` since 2026-12-02, and the open entry is "The rollback is
  not written".
- **A session key in the code** (part of the credentials finding of 2026-12-01). Paid 2026-12-02:
  `CHANGELOG.md`, "No session key in the code". The rotation is still open, above.
