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
