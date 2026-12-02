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

## Found at install, waiting on a decision

Found on 2026-12-01 by reading the repository. Nobody has decided to defer these yet, so they are
not debt until Diego says "later" (move it to Open, with a trigger) or fixes it.

### Nobody can prove which commit production runs

| | |
| --- | --- |
| **Added** | 2026-12-01 |
| **Where** | `dialfa-analytics/app.py`, `/api/health` |
| **Decided by** | Nobody yet |

**What it is.** `/api/health` answers a hard-coded `version: 1.0.0`, and nothing the app serves
names the commit it was built from.

**What it costs while it stands.** A deploy that changed nothing cannot be told from one that
landed. It already happened once: on 2026-11-05 the new build died at startup, the April build kept
answering and the health check stayed green (`82d38f5`).

**A trigger to consider.** The next merge whose effect cannot be seen from outside (a refactor, a
dependency change).

**Estimated cost to pay.** Small: serve the commit from an environment variable in `/api/health`.
Which variable Railway sets for it is not known from this repository.

### Credential values in committed files

| | |
| --- | --- |
| **Added** | 2026-12-01 |
| **Where** | `DEPLOY_NOW.md`, `dialfa-analytics/README.md`, `dialfa-analytics/auth/models.py`, and the fallback `SECRET_KEY` in `dialfa-analytics/config.py` and `app.py` |
| **Decided by** | Nobody yet |

**What it is.** Two documents print a database user and password and a Flask secret key as the
values to set; the login module defines the dashboard's users with their passwords in the source;
the secret key has a literal fallback. Whether any of them is still valid was not checked: no
service was touched at install.

**What it costs while it stands.** Anyone who can read the repository or its history reads them.
Removing the lines does not remove them from history, and rewriting history is denied here; if a
value is live, rotating it is the fix.

**A trigger to consider.** Now, for any value that is still live. Otherwise, before anyone else is
given access to the repository.

**Estimated cost to pay.** Not known: it depends on which values are live and where each is used.

### What a rollback is, is not written down

| | |
| --- | --- |
| **Added** | 2026-12-01 |
| **Where** | Production on Railway |
| **Decided by** | Nobody yet |

**What it is.** No document says how production goes back to the previous build: a revert merged to
`main`, or something in Railway. Nothing in the repository shows it was ever rehearsed, and there is
no staging to rehearse it on, which is why Zero's rollback gate is off.

**What it costs while it stands.** The first rollback is improvised, during an incident.

**A trigger to consider.** The first bad deploy, or the first time the dashboard matters on a
deadline.

**Estimated cost to pay.** An hour to try a revert and write the steps into `docs/runbook.md`.

### Dependency ranges open at the top

| | |
| --- | --- |
| **Added** | 2026-12-01 |
| **Where** | `dialfa-analytics/requirements.txt` |
| **Decided by** | Nobody yet |

**What it is.** Every dependency but `sqlalchemy` is `>=` with no ceiling and there is no lock file,
so each Railway build installs whatever is newest that day.

**What it costs while it stands.** A build can break on a release nobody chose, as SQLAlchemy 2.1
did, and the local suite cannot see it because it runs on what is installed here.

**A trigger to consider.** The next deploy broken by a dependency.

**Estimated cost to pay.** Small: pin to the versions the suite runs on.

### Documents older than the code

| | |
| --- | --- |
| **Added** | 2026-12-01 |
| **Where** | `dialfa-analytics/README.md`, `RAILWAY_SETUP.md`, `DEPLOY_NOW.md` |
| **Decided by** | Nobody yet |

**What it is.** They describe the Azure-only setup, variable names `config.py` does not read
(`DB_HOST`, `DB_NAME`), and a Railway project "not connected to GitHub yet" beside "automatic
deployment is now configured". `docs/mcp.md` and `config.py` are the current ones.

**What it costs while it stands.** A new reader configures the wrong variables, and the install
could not tell from them alone which production facts are current: the production host and the
automatic deploy are recorded as those documents state them.

**A trigger to consider.** The next change to the deploy or the configuration.

**Estimated cost to pay.** An hour, most of it deleting.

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
below it, nobody can prove which commit production runs, and what a rollback is, is not written
down (the entries above).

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

_Nothing yet._
