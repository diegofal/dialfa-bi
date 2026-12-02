# Infrastructure runbook

<!--
  Installed by /zero (stage 2: memory). Yours to edit; Zero updates never touch it.
-->

The log of record for every **manual** infrastructure command run against Dialfa BI: anything
that changes infrastructure, data or configuration outside the normal deploy pipeline.

Automated deploys are not in here: a merge to `main` deploys by itself and the merge is its record.
This file exists for what a person did by hand, which is exactly what has no other trace.

## How to use it

Append at the moment the command runs, while the outcome is still in front of you, not at the end of
the session. Zero's `log-reminder` will prompt you when it notices one.

New entries go at the top, so the most recent state is the first thing a person reads during an
incident.

## What counts

Here: a Railway variable added, changed or removed (an MCP token's hash in `DIALFA_MCP_TOKENS`, a
database URL, a password), whether in the dashboard or with the `railway` CLI; a redeploy or a
rollback by hand; a service, a domain or a volume; a firewall rule on the Azure SQL Server for
Railway's outbound address. A change made in a web dashboard counts the same as a command: write
what was clicked. Anything the deny list stopped that a person then did deliberately. If you are
unsure, log it: an unnecessary entry costs a line, a missing one costs an afternoon.

**Never a secret's value.** The entry names the variable and says it changed; for a token, the
first 8 hex of its sha256 is enough to tell which one.

---

## Rolling production back

Written on 2026-12-02 from what the repository and Railway support. **Neither path has been
rehearsed here**: there is no staging to try one on, and no rollback is recorded before this date.
The first person to run one corrects this section with what actually happened.

**First, find out what is serving.** Step 1 of the `verify-production` skill prints the commit
production runs.

- It is an **older commit than `main`**: the bad build never started serving, and Railway kept the
  previous one. Production is already where a rollback would put it. Nothing to do on Railway; do
  path B so that `main` stops holding a commit that cannot deploy.
- It is **the bad commit**: the bad build is serving. Path A puts the previous build back in about
  the time a container takes to start, with no build; path B takes a review and a build. Do A when
  minutes matter, and then B either way.

### A. Railway puts the previous build back (Diego, by hand)

In the Railway dashboard: the service, its Deployments list, the last deployment that worked, its
menu, **Rollback**. Railway restarts that deployment's image. This is a manual change to
production: it goes through the `infra-change` skill and gets an entry under Executed below, with
the commit rolled back from and the one rolled back to.

Then run the `verify-production` skill and write down which commit `/api/health` answers.

What it does not do: `main` still holds the bad commit, so **the next merge deploys it again**. Path
B is what ends the incident.

### B. Revert on `main` (a pull request, like any change)

A change reaches `main` as a merge commit here (`Merge pull request #N ...`), so the revert names
the first parent with `-m 1`. Fill in the two values and run the block in order from the
repository; it works in its own worktree and pins the commit it undoes.

```bash
BAD=<full sha of the merge commit to undo, from git log origin/main>
NAME=revert-<short name of the change>
git fetch origin
git worktree add "../dialfa-bi-$NAME" -b "$NAME" origin/main
cd "../dialfa-bi-$NAME"
git revert -m 1 --no-edit "$BAD"
(cd dialfa-analytics && python -m pytest tests -q)
GH_TOKEN=$(gh auth token --user diegofal) git push -u origin "$NAME"
GH_TOKEN=$(gh auth token --user diegofal) gh pr create --base main --head "$NAME" --title "Revert: <the change>" --body "Reverts $BAD: <what broke>."
```

If the suite fails after the revert, stop: later changes depend on the one being undone, and the
revert needs a person. The pull request then goes through the code review like any other
(`docs/working-agreements.md`, section 3), and its merge is the deploy. Afterwards the
`verify-production` skill has to print `MATCH` for the new head of `main`.

What a revert does not undo: a Railway variable changed by hand (set the previous value again, from
its runbook entry). Neither base is written by this app, so there is no data to restore.

---

## Pending

<!--
  Commands that are planned but not yet run, so the next person does not run them twice or assume
  they already happened. Move an item to Executed the moment it runs, with its outcome.
-->

_Nothing pending._

---

## Executed

<!--
  Newest first. Every field earns its place: without the environment you cannot tell what was
  changed a year later, and without the verbatim command you cannot tell what actually ran from what
  somebody meant to run.
-->

_Nothing recorded yet. The manual changes made before 2026-12-01 (the Railway project, its
variables, the MCP tokens) were not logged anywhere in this repository._

The layout of an entry, to copy:

```markdown
### YYYY-MM-DD — what was done, in a few words

| | |
| --- | --- |
| **Environment** | production (Railway) |
| **Why** | The change, incident or decision that called for it |

    the verbatim command, exactly as run, or the dashboard steps

**Outcome.** What actually happened, including anything unexpected. If it failed, say so and say
what was done next. A runbook of successes only is a runbook nobody trusts during an incident.

**Reversible?** How to undo it, or a plain statement that it cannot be undone.
```
