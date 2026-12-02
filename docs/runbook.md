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

There is no written procedure yet, and nothing here has been rehearsed: there is no staging to try
one on, and no rollback is recorded before 2026-12-02.

What the platform and the repository support, stated and not proven here:

- Railway can put an earlier deployment back from its dashboard, without a build.
- A revert of the bad merge can go to `main` through a pull request like any other change; the
  merge deploys it.

A step-by-step procedure, with a block deciding whether production is serving a bad commit, was
drafted on 2026-12-02 and withdrawn the same day: three review rounds in a row each found a case
it decided wrongly (a failed build that leaves production behind `main`, a revert that keeps the
bad commit in its history, a repaired deployment sent to be reverted again). A procedure for an
incident has to be right the first time it is read, so it will be written from a rehearsal or a
real rollback, not from reasoning (`docs/debt-register.md`, "The rollback is not written").

Until then: ask Diego before either path, and record what was actually done under Executed, so the
procedure can be written from it.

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
