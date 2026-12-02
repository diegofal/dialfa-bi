# Changelog

<!--
  Installed by /zero (stage 2: memory). Yours to edit; Zero updates never touch it.
-->

What changed in Dialfa BI, and **why**. The why is the part that has value in six months; the
what is recoverable from git.

## The rule that makes this worth keeping

**The changelog is the record. A pull request body is not.**

A PR body is written before review and nothing requires it to still be true at merge. Review changes
designs regularly, and the fix lands in the same PR with the body untouched. So when you write
history from a merged change, for a work log entry or a status update, read the changelog entry and
the merged code. Use the PR body for narrative only.

The corollary for authors: **when review changes your design, update the changelog entry in the same
pull request.** That is the moment the record either becomes true or becomes a trap.

## Format

Newest first, grouped by date: production deploys on every merge, so there are no releases to group
by. An entry belongs in the same PR as the change it describes, with these fields:

- **What.** The change, in a sentence a reader outside this repo would understand.
- **Why.** The problem it solves, or the decision it implements. If a review changed the approach,
  this is where the final approach is recorded, not the original one.
- **Decisions.** Anything deliberately chosen against an alternative, with the reason.
- **Breaking.** What an existing caller must change (an MCP client, a Retool screen), or "none".
- **Links.** The pull request, and any decision record.

Mark anything that changes behaviour for an existing caller as **Breaking**, and say what the caller
has to do.

---

## Unreleased

### The deployment documents say what the code does, and print no credential

**What.** `DEPLOY_NOW.md` is deleted. `RAILWAY_SETUP.md` and `dialfa-analytics/README.md` are
rewritten against `config.py`, `auth/models.py`, `routes/mcp.py` and `cache_config.py`: how a deploy
happens, one table of every variable and what happens without it, how to run locally.
`dialfa-analytics/setup.py` no longer prints a login and password when the connection fails.
`docs/runbook.md` gains "Rolling production back", which names the two supported paths and no
procedure yet. `Database_Analysis_Report.md` names its
customers "Customer A" to "Customer J".

**Why.** The three documents described an Azure-only setup, variables the code does not read
(`DB_HOST`, `DB_NAME`, `DB_PORT`, `FLASK_ENV`), a Railway project "not connected to GitHub yet", an
endpoint that does not exist, and they printed a database login, its password and a session key as
the values to set. What a rollback is was written nowhere. The report listed real customers, two of
them private persons, with what each owed.

**Decisions.** `DEPLOY_NOW.md` was a one-time guide to a step that is done, so it is gone rather
than corrected. The README's list of endpoints is replaced by where the routes are defined: the
hand-kept list had already drifted. Its "key business insights" (totals from September 2025) are
cut. The rollback section says what Railway and git support and that neither path was rehearsed.
Removing the values from the files does not remove them from the history of a public repository:
the rotation is Diego's and `docs/debt-register.md` lists it, value by value, without the values.
The customer names in the tests and in the MCP's texts were left: changing what the router model
reads is a decision (same register).

**Breaking.** None: `setup.py` is not imported by anything and documents are not in the image.

**Links.** Branch `debt-cleanup`; no pull request yet.

### `/api/health` answers the deployed commit

**What.** The `version` field of `/api/health` is now the commit the container was built from
(Railway's `RAILWAY_GIT_COMMIT_SHA`), or `unknown` when the variable is not there. It used to be a
hard-coded `1.0.0`. The `verify-production` skill compares it with the head of `main`.

**Why.** Nobody could prove which commit production ran: on 2026-11-05 a build died at startup, the
previous one kept answering and the health check stayed green (`82d38f5`).

**Decisions.** The field keeps its name: the dashboard's status badge reads only `status`, and
nothing in the repository reads `version`. `unknown` rather than a failure when the variable is
missing, because the health check must never block a deploy. That Railway sets the variable on this
service is taken from Railway's documentation, not observed: the first deploy of this change shows
it, and `unknown` there means the commit stays unproven.

**Breaking.** A caller that compared `version` with `1.0.0` would have to stop; none is known.

**Links.** Branch `debt-cleanup`; no pull request yet.

### No session key in the code: random when `SECRET_KEY` is not set

**What.** `config.py` and `app.py` no longer carry a literal `SECRET_KEY`. With the variable set,
nothing changes. Without it the app still starts, signs sessions with a random key and warns at
startup (`SECRET_KEY is not set...`), never printing the key.

**Why.** The fallback was a constant in a public repository: on any deployment without the
variable, anyone could sign themselves an admin session. The key that used to be the fallback, and
the one `DEPLOY_NOW.md` printed as the value to set, are both public for good (they stay in the
history): `docs/debt-register.md` says what Diego has to rotate.

**Decisions.** Startup does not fail without the variable: production's variables cannot be read
from the repository, and a merge deploys by itself. The random key is one per container, not one per
process: gunicorn runs 4 workers that each import `config.py`, so a per-process key would have a
session signed by one worker refused by the next. The first worker writes the key to a file only its
user can read in the temp directory, atomically, and the others read it. If that fails in any way
(no temp directory, no permission, no hard links, a file there that is empty, partial, unreadable
or somebody else's) the key is per process and nothing raises: `config.py` is imported at startup.
The workers then sign with different keys and logins fail from one request to the next, so startup
logs a different warning for it, with the reason and the fix (set `SECRET_KEY`); no second sharing
mechanism was added. A gunicorn `--preload` would also share it and was not taken: it changes how every
worker gets its database engines. The suite ran here (Windows, Python 3.12) and in a
`python:3.11-slim` container as a non-root user, where the POSIX permission check is exercised.

**Breaking.** If production has no `SECRET_KEY`, everyone is logged out once by this deploy and
again by every later one, until the variable is set. If it has one, nothing.

**Links.** Branch `debt-cleanup`; no pull request yet.

### The human sign-off before a merge is off

**What.** `.claude/rules/approvers.json` now says `required: false` and `protected: false`. A merge
needs a recorded code review on its head commit and nothing from a person: no sign-off, no "merge".
Under autopilot a session goes from a green review to the merge by itself. The working agreements
(section 3) carry the rule; the operating model, onboarding and `CLAUDE.md` point at it.

**Why.** Diego, the only developer and the named approver, decided it in session on 2026-12-02.

**Decisions.** The code review before a merge, the deny list and the worker ceiling's lists are
unchanged. A merge to `main` deploys to production by itself, so a green review followed by the
autopilot merge is a production deploy with no person in between. That consequence is recorded in
`docs/debt-register.md` for Diego to confirm; the decision was not changed on its account.

**Breaking.** None.

**Links.** Branch `zero-no-signoff`; no pull request yet.

### Zero adopted: working agreements, records, gates and procedures

**What.** The repository now carries its rules (`docs/working-agreements.md`, `CLAUDE.md`), a deny
list for the commands that would destroy something, the work log, runbook, changelog and debt
register, the push hook, two skills (`verify-production`, `infra-change`) and the operating model.
No application code changed.

**Why.** A merge to `main` deploys to production with no CI and no staging in between, and the app
reads Dialfa's real commercial data. The rules that make that safe lived in habit; now a session
opens with them in front of it.

**Decisions.** Installed without an interview, from what the repository says: what it could not
answer is written as not known rather than guessed (`docs/debt-register.md`). The four rules that
need a tracker were declined. The rollback gate is off because there is no staging to rehearse on.
The human sign-off before a merge is on, by `diegofal` (turned off on 2026-12-02: the entry above).

**Breaking.** None.

**Links.** Branch `zero-adopt`; no pull request yet.

---

## Before this file

Everything up to 2026-11-05 is in `git log` only. The three merged pull requests: #1 the read-only
`/mcp`, #2 the dashboard listening on `127.0.0.1` with the debugger off, #3 the Postgres driver
named after SQLAlchemy 2.1 broke the deploy.
