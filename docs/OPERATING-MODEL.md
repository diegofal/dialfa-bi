# Operating model

<!--
  Installed by /zero (stage 5: autonomy). Yours to edit; Zero updates never touch it.

  Written on 2026-12-01 without an interview: the division below is the one Zero recommends, taken
  under Diego's standing instruction to take the recommended option. Read it and change what is not
  how you work.
-->

Who does what on Dialfa BI, written down rather than assumed. The division below is the whole
basis on which agent-driven work is safe to accept: not because the agent is trusted to be right,
but because what is irreversible passes through a gate first. One of those gates is not a person:
a merge, which here is the production deploy, passes through a recorded code review and nobody
else (working agreements, section 3).

The team is one developer, Diego, and the agents he runs. He is the named approver, as `diegofal`
on GitHub (`.claude/rules/approvers.json`), and since 2026-12-02 that file asks for no sign-off.

---

## The AI carries the work

**Build.** Implements and tests the change, red to green. Writes the failing test first and watches
it fail for the reason it expected.

**Verify.** Runs the suite and reports failures as failures. Says what the suite cannot prove: that
a SQL statement runs on the real base, and that a merge reached production (the
`verify-production` skill reads the deployed commit for that).

**Remember.** Keeps the changelog, the docs (`docs/mcp.md` above all), the debt register and the
work log current, in the same change rather than as a follow-up.

**Operate.** Drives the recurring operations through the skills (`verify-production`,
`infra-change`, `seed-test-data`), stopping at every confirm point rather than through them.

## People hold the gates

**Direction.** What gets built, and in what order. An agent proposing work is a proposal.

**Merges and releases.** Not held by a person since 2026-12-02: the working agreements, section 3,
have the rule. They are the same act here, a merge to `main` deploys to production. A passing
suite is never consent.

**Shared surfaces.** Nothing posts to a pull request, changes a Railway variable or touches
production on momentum. Approval for one write is not approval for the next.

**Data boundaries.** Dialfa's commercial data stays behind hard rules: a session does not read the
sales base, xERP, or a local run connected to them. A question that needs real rows is Diego's to
run. See the working agreements, section 6.

**Judgment calls the rules do not cover.** When something falls outside what is written down, the
answer is to ask, and then to write down what was decided.

---

## What this means in practice

| Moment | Who decides | What the other party does |
| --- | --- | --- |
| A request's scope is ambiguous | Diego | Agent explains it back and names the ambiguity |
| A test fails | Agent | Fixes it, or reports it unfixed; never reports around it |
| A design changes during review | Diego | Agent updates the changelog entry in the same PR |
| A PR is ready | The recorded code review | Agent merges on a green review and reports what verified it, and that the merge deployed |
| The merge deployed | Diego reads the build in Railway | Agent runs `verify-production` and says what it could not prove |
| A number has to be checked on the real base | Diego runs it | Agent says exactly what to ask and what to compare |
| A Railway variable has to change | Diego runs it | Agent prepares it through `infra-change` and records it |
| A guardrail blocks something | Diego | Agent hands it over, does not route around it |

## What an unattended worker may do

`.claude/rules/worker-ceiling.json` is the list. Open: the bookkeeping after a merge (the handover
move, the work-log pull request, pushing the review ledger's rows). Closed: the sign-off, the merge,
decisions, and everything that reaches production. That list is about a headless board worker; a
merge by a person's session follows the working agreements, section 3.

## Shared resources

None. One person works here and nobody queues for production, so there is nothing to claim or
release.

## The environment ladder

One rung: **production**, on Railway, deployed automatically by a merge to `main`. No staging and no
CI below it; the local suite is the only place a change runs before production.

## Why this is written down at all

An operating model that lives in habit works until the week somebody is busy, and then it silently
stops working with no signal that it has. Written down, it can be pointed at, argued with, and
handed to a new person on their first day. It is also the artifact to show when someone asks what
the agent was actually allowed to do with the company's data.
