# Working agreements

<!--
  The canonical rules for Dialfa BI. Installed by /zero into the home of record (this repository);
  CLAUDE.md links here rather than restating any of it.

  This file is YOURS from the moment it lands. Edit it, argue with it, add to it. Zero
  updates never touch it.

  One home. Do not copy a rule into a repo, and do not summarize one: link. Copies drift, and a
  team running three versions of the same rule has no rule.

  Keep the zero:rule markers around each rule. They are invisible when rendered, and they are how a
  later /zero tells which rules this document already carries, so a rule the plugin adds afterwards
  can be proposed without rewriting a word of what is here. Edit the text between them freely.

  Rules declined at install, with the reason, are in .claude/zero.config.json under
  install.declinedRules: the four that need a tracker, because this repository has none.

  Fitted on 2026-12-01 from what the repository says about itself, with nobody interviewed. Read it
  and argue with it: a rulebook nobody argued with is one nobody owns.
-->

How work happens on Dialfa BI. These apply to everyone, and they apply identically whether a
person or an agent is doing the work. That symmetry matters: a rule that only binds the agent is a
rule the team does not actually believe.

`CLAUDE.md` links here and adds only what is true of this repository. If it disagrees with this
file, this file wins and the other one is the bug.

---

## 1. The loop: understand, plan, build, verify

Every change runs these four steps, in this order. They get more expensive as you go, so the cheap
ones at the front are the ones worth doing properly: **an hour of the wrong understanding is a day
of the wrong code.**

<!-- zero:rule loop.understand since=0.1.0 section=1 -->
### Understand it before you touch git

Read the request *and* whatever it builds on: `docs/mcp.md` for anything the MCP answers, the
analytics module and its SQL for anything a dashboard shows, the pull request it follows up. There
is no tracker here, so the request is the conversation, and a document's text is often older than
the code around it: when they disagree, the code and the newer one usually win.

Then **say the work back in plain language** before starting it: what actually gets built, what
belongs to someone else, what is still undecided. It costs two minutes against a day of building the
wrong thing.

Two answers end the loop here rather than continuing it, and both are cheap to miss:

- **The request is a question, not a work order.** Answer it and stop.
- **It has been overtaken.** A later commit resolved it differently, or the scope moved. Say so
  plainly and work from what is current rather than building the stale half.
<!-- /zero:rule -->

<!-- zero:rule loop.plan since=0.1.0 section=1 -->
### Plan before the first edit, and get an explicit go-ahead

A plan names:

- **The files that change, and the ones that do not.** Name the code you actually read to know that.
  "The medium is already classified in `cobranzas.medio_de_pago`" is a plan; "extend the analytics"
  is a guess.
- **The tests that will prove it**, and at which layer.
- **What is deliberately out of scope**, and what owns it instead.
- **Every open decision, with a recommendation.** Split them: ask about the ones that change what
  gets built; decide the rest yourself and say what you decided, rather than making someone
  adjudicate a naming choice.

Reading code and writing the plan need no approval. **Writing code does**, and "start this" is not
that approval.
<!-- /zero:rule -->

<!-- zero:rule loop.build since=0.1.0 section=1 -->
### Build it, with the failing test first

The test is written and watched fail **before the implementation exists**, and you check it failed
for the reason you expected. A test that passes before the code exists is testing nothing, and you
will not find that out later. A test written afterwards proves the code does what it does, which is
a statement about nothing.

Then the smallest thing that passes, then clean up while it is green, which is the only moment
cleanup is cheap and safe.

**Never weaken a test to make it pass.** Loosening an assertion, adding a skip, widening a
tolerance: each converts a real failure into a silent one. If a test is genuinely wrong, fix it as
its own deliberate change and say what you changed and why.
<!-- /zero:rule -->

<!-- zero:rule loop.verify since=0.1.0 section=1 -->
### Verify, then close

A merge is not verification. Neither is a build Railway reports as deployed, which says a container
started, not that it is the change.

Judge the result against **the plan that was agreed**, not against the diff. Recover the plan first:
read the diff first and you end up judging whether the code is good, which is a different and much
easier question than whether it is what was asked for.

Each acceptance criterion gets one of three verdicts, and the third is the one people collapse into
the first:

- **Proven.** You can name what proves it: a test you ran, output you observed, a row you checked.
- **Not delivered.**
- **Unproven.** Built, plausibly right, nothing demonstrates it.

Check scope in both directions. Less than agreed is a dropped criterion. **More than agreed** is an
unrequested refactor or a "while I was in here" fix, which was never reviewed against a plan and
widens the blast radius of a change somebody sized as small.
<!-- /zero:rule -->

---

## 2. The local gate: the only gate there is, before the pull request exists

<!-- zero:rule gate.local since=0.1.0 section=2 -->
This repository has no CI: no workflow runs on a pull request or on `main`. So the local gate is not
a preview of a later check, it is the only run the change gets before it merges, and a merge to
`main` deploys to production by itself.

```bash
cd dialfa-analytics && python -m pytest tests -q
```

Three things worth knowing:

- **The suite needs no database.** The analytics functions take a query callable and the tests
  inject fake rows; `create_app()` is also started with no base. That is by design, and it means the
  suite proves the arithmetic and the transport, not that a SQL statement runs on the real base.
  Say that part is unproven rather than reporting it as passed.
- **Read-only checks only.** A gate that rewrites files, a formatter in write mode, turns a check
  into an edit, and then the thing you tested is not the thing you have.
- **Match production's environment where it matters.** Railway builds the `Dockerfile` and installs
  whatever `requirements.txt` allows on the day of the build, which may be newer than what is
  installed here. A range that is open at the top is a version nobody tested.

If something genuinely cannot run locally, say which check that is and that it remains unproven. Do
not report the gate as passed.
<!-- /zero:rule -->

---

## 3. Branch, change, PR: one of each

<!-- zero:rule branch.one-each since=0.1.0 section=3 -->
One change, one branch, one pull request, cut from an up-to-date `origin/main`.
Naming: `{slug}`, a short name for the change (`security-local-only`, `psycopg2-explicito`).

`origin/main`, never a local copy. Local branches drift behind, and branching off a stale one
produces missing files and conflicts that look like real problems and waste an afternoon.

This repository uses **merge** commits (`Merge pull request #N from diegofal/<branch>`). Branches
are deleted and any worktree removed in the same session the pull request merges. Before removing
anything, confirm nothing is lost: no uncommitted changes, no unpushed commits (`git log @{u}..`),
no stash you care about.
<!-- /zero:rule -->

<!-- zero:rule pr.review-before-merge since=0.94.184 section=3 -->
**Review before merge.** Nothing merges to `main` until its pull request's head commit carries a
recorded code review, or a skip with its reason. That review is the only gate on a merge: since
2026-12-02, by Diego's decision, a merge needs neither his sign-off on the head nor his saying
"merge" (`.claude/rules/approvers.json`: `required` and `protected` are false, and the names stay
as who would sign if it is turned back on). Under autopilot the session goes from a green review to
the merge by itself. Here that has one plain consequence: the merge is the deploy, so a green review
followed by the autopilot merge is a production deploy with no person in between.
<!-- /zero:rule -->

<!-- zero:rule review.rounds-are-a-persons since=0.94.200 section=3 -->
**A review round past the budget is a person's to buy.** The review stops at its round budget and
names two ways on: one more round, or a recorded skip. An assistant never passes `--another-round` or
`--skip` itself, on the code review's rounds, the plan review's or a hand-run pass's: past the budget
it reports the series (the rounds, the findings, what each fix changed) and asks the person, in one
message, which of the two they want. Splitting the change is the third answer, and often the better
one.
<!-- /zero:rule -->

<!-- zero:rule branch.one-worktree since=0.4.0 section=3 -->
**One change, one worktree, never a `git checkout -b` or `git switch` in a shared checkout.** A
change is whatever you are about to commit.

A branch is cut with `git worktree add`, in its own directory, under `vcs.worktrees.root` in
`.claude/zero.config.json` (relative to the repository, its parent by default), in a folder named to
match the branch. Type the path itself:

```bash
git worktree add <the path> -b <branch> origin/main
```

Never inside the repository, `.claude/worktrees` included: the unattended policy refuses that
target, and a nested worktree is what `/zero check` reports as broken.

A second session sharing that `HEAD` loses its working tree the moment the first one switches
branches, and it loses it silently: the files simply become another change's, and its next commit
lands on a branch it never chose. This is about how many sessions share a working tree, not how big
the team is: one person running several agents in one clone is several sessions. The worktree is
what makes that safe, so it is the rule rather than a convenience.

Changes reach `main` through a pull request here. Should one ever reach it without, a finished
branch is fast-forwarded in, never merged by switching a checkout to `main`:
`git -C <the checkout that has main> merge --ff-only <branch>`. If `main` moved meanwhile, rebase the
branch in its worktree and fast-forward again.

Cleanup is per change, in the session it merges, not the one that notices later. Confirm the branch
is in `main` first, then delete it with `-D`: `git branch -d` measures against whatever the current
checkout is on, which in a shared clone is someone else's branch, and refuses a branch that is
merged.

```bash
git merge-base --is-ancestor <branch> main && git worktree remove <the path> && git branch -D <branch>
```
<!-- /zero:rule -->

---

## 4. Verify before you assert, and ask before you act

<!-- zero:rule assert.verified since=0.1.0 section=4 -->
**Report only what you have checked.** Not what should work, not what the code appears to do.

- "The tests pass" means you ran them and watched them pass, in this working tree, now.
- "It is deployed" means you asserted the running version equals the intended commit: `/api/health`
  answers the commit it was built from in `version`, and the `verify-production` skill compares it
  with the head of `main`. When it answers `unknown` or another commit, the honest sentence is
  "merged, not verified". A health endpoint returning 200 survives a deploy that changed nothing,
  and here a failed build leaves the previous one serving.
- **A failed test is reported as a failure.** Never as "should work once X".

When you cannot verify something, say so explicitly and say what would be needed. An honest "I could
not check this" is worth more than a confident guess, because the guess is indistinguishable from
knowledge until it is expensive.
<!-- /zero:rule -->

<!-- zero:rule ask.reversibility since=0.1.0 section=4 -->
The line for asking is not difficulty, it is **reversibility and reach**:

- **A question is not a work order.** "Could we...?" gets an answer, not an unrequested change.
- **Merging waits on the review, not on a person.** Section 3 has the rule. A passing suite is
  never consent, the recorded code review is, and a merge here is a production deploy.
- **Every write to a shared surface gates separately.** The pull request on GitHub, the Railway
  project and its variables, production. Approval for one write is not approval for the next, and a
  broad "close this out" authorizes the work and the draft, not the posting. Nothing on production
  is pre-approved: the config declares no standing operation on it.
- **A denial is the guard working.** When something is blocked, hand it to a person. Never retry it,
  never route around it, never look for the variant the pattern misses. A blocked command reworded
  until it runs has turned every guardrail here into decoration.
<!-- /zero:rule -->

<!-- zero:rule ask.credentials-per-command since=0.94.117 section=4 -->
**Name the account on the command, not on the machine.** Where one machine holds more than one forge
account, the active one is a single machine-wide setting that every session shares, and another
session can switch it between your dry run and your write. Then a sign-off, a push or a merge runs as
whichever account was active last, or fails as the one that cannot see the repository. So a command
that writes to GitHub carries its account itself, `GH_TOKEN=$(gh auth token --user diegofal) gh ...`
or the same prefix on `git push`, rather than relying on `gh auth switch`. Switching is for a
person at a terminal, not for a session that shares the machine.
<!-- /zero:rule -->

---

## 5. Keep the record current, in the same change

<!-- zero:rule records.same-change since=0.1.0 section=5 -->
Documentation is part of the work. **A stale doc is a bug**, filed against whoever made it stale.

If a change makes any of these untrue, update it in the same pull request: a new or renamed
environment variable, a changed route or MCP tool, a different deploy flow, a setup step, a business
rule (what counts as a sale, a payment medium, a cheque in portfolio), an architecture fact.

| Record | Holds | When |
| --- | --- | --- |
| `docs/work-log/{date}.md` | What happened, by day | A meaningful piece of work finishes |
| `docs/runbook.md` | Every manual infra command and its outcome | The moment it runs |
| `CHANGELOG.md` | What changed and **why** | In the same PR as the change |
| `docs/debt-register.md` | What was knowingly deferred, and its trigger | When you decide to defer it |
<!-- /zero:rule -->

<!-- zero:rule records.changelog-is-record since=0.1.0 section=5 -->
**The changelog is the record; a PR body is not.** A PR body is written before review and nothing
requires it to still be true at merge. Review changes designs, and the fix lands in the same PR with
the body untouched. So when you write history from a merged change, read the changelog entry and the
merged code, and use the body for narrative only. The corollary for authors: when review changes
your design, update the changelog entry in the same PR.
<!-- /zero:rule -->

<!-- zero:rule records.debt-trigger since=0.1.0 section=5 -->
Debt without a **trigger** is not tracked debt, it is a wish. Name the condition that makes it
urgent.
<!-- /zero:rule -->

---

## 6. Data boundaries and secrets

<!-- zero:rule data.production since=0.1.0 section=6 -->
**Production data is not readable.** Not "do not paste it", do not look at it. The boundary is
access, not discretion, because a rule that depends on remembering to be careful fails on the day
somebody is busy.

Production data here is Dialfa's real commercial record: the sales base (Postgres on Railway, behind
`SPISA_PG_URL`) and xERP (Azure SQL Server), with customers by name, what each owes, their payments
and cheques, invoices, costs and margins. Three things reach it, and a session uses none of them to
do its work: the deployed app, the deployed `/mcp` endpoint with a client's token, and **a local run
started with the real URL** (`pocs-secrets run dialfa-bi python app.py`), which is production data
on this machine whatever the port says. There is no test copy of the base: nothing in this
repository is safe to write to, and both connections are read-only by design.

Needs are met from synthetic data: the fake rows the tests inject (`tests/conftest.py`), written to
the shape the SQL returns. If a question genuinely requires production rows ("does this query run on
the real base", "is this number right"), it goes to Diego, who runs it and says what he saw.

Note that a dump, an export or a spreadsheet taken from that base **is** production data wearing a
different name, whatever it is called.
<!-- /zero:rule -->

<!-- zero:rule data.secrets since=0.1.0 section=6 -->
**Secrets live in Railway's variables and in Windows Credential Manager, never in the repository.**
There is no CI to hold them, so on Diego's PC the database URL comes from Credential Manager through
`pocs-secrets` by design, and an MCP token is shown once by `scripts/mcp_token.py` and stored by the
client; the server keeps only its sha256. What must not happen is a value in a committed file, a
test fixture, a log line, a doc example or a command line a session types. `.env` is gitignored;
keep it that way, and do not read one into a prompt.

This rule is not yet true of the history: older documents and one module carry credential values
(see the debt register). Do not copy them anywhere, and do not add another.
<!-- /zero:rule -->

---

## 7. Deploying and promoting

<!-- zero:rule deploy.sequence since=0.1.0 section=7 -->
There is one environment, production: the Railway service that serves this app, built from the
`Dockerfile`. Promotion is automatic: a merge to `main` is the deploy, through Railway's GitHub
integration. There is no rung below it and nothing to fire by hand, so the sequence folds into the
merge:

1. **Preflight.** Before the merge: the branch is up to date with `origin/main` and the full local
   gate passed on it. Stop if anything fails.
2. **Parity with the rung below.** There is none here; say so rather than skipping the step silently.
3. **The irreversible step is `gh pr merge`, and nobody confirms it.** It waits on the recorded
   code review only (section 3). Before it runs, the session says which pull request, which head
   commit, and that merging deploys it.
4. **Then assert the version**, not the badge, with the `verify-production` skill: the commit
   `/api/health` answers against the head of `main`, and then the changed behaviour answering on
   production. Say which of the two you have.
5. **Record it.** A work-log entry for the merge. A manual Railway change (a variable, a redeploy
   by hand) goes in the runbook, through the `infra-change` skill.
<!-- /zero:rule -->

<!-- zero:rule deploy.red-default-branch since=0.3.0 section=7 -->
**A failed build is not a deploy.** When Railway's build or its health check fails on a merge to
`main`, the new version never started serving and production is still on the previous build: on
2026-11-05 the app died at startup and the April build kept answering (`82d38f5`). So a healthy
`/api/health` after a merge proves nothing about the merge, and redeploying the same commit is not
the fix: `main` gets fixed or reverted first.
<!-- /zero:rule -->

---

## 8. Every process claim traces to something committed here

<!-- zero:rule provenance since=0.1.0 section=8 -->
A rule, a workflow step or a named practice belongs in these documents **only if this team actually
does it**. If you cannot point at the commit, the doc or the practice it came from, it does not
ship, however good it sounds.

Borrowed process is the easiest thing in the world to absorb by accident: a methodology someone
read about, a vocabulary from another team's tooling, a step suggested because it appears in a
model's training data. It arrives sounding authoritative, gets written down, and from then on is
indistinguishable from something you decided.

The cost lands twice. A loop with a step nobody performs trains people to skip steps, and once
skipping is normal they skip the ones that mattered. And a process described to a customer that the
team does not follow is the most expensive kind of thing to be caught not doing.

The same test applies to anything extracted **out** of here into a framework, a deck or a template:
if a slide says you do it, a committed file here has to show it.
<!-- /zero:rule -->
