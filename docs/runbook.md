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

**First, find out whether the bad commit is in what is serving.** Three things are needed: the
commit production runs (step 1 of the `verify-production` skill prints it as `got`), the bad commit
(the merge commit on `main` that brought the defect), and whether the first contains the second.
That production runs a commit older than the head of `main` proves nothing by itself: if the bad
commit deployed and a later merge then failed to build, production is behind `main` and is still
serving the bad commit.

Fill in the two values and run the block. It fetches `main` first and stops if that fails, so it
never answers from a `main` this clone already had.

```bash
(
set -eu
SERVING=<the full sha /api/health answers in version>
BAD=<full sha of the merge commit that brought the defect>
FIX=<full sha of the merge commit that reverted or fixed it, or leave empty if there is none yet>
git fetch origin main || { echo "STOP: git fetch failed. Nothing was decided."; exit 1; }
git cat-file -e "$SERVING^{commit}" || { echo "STOP: this clone does not have the serving commit. Nothing was decided."; exit 1; }
git merge-base --is-ancestor "$BAD" FETCH_HEAD || { echo "STOP: the bad commit is not on the main just fetched. Check the sha."; exit 1; }
if [ -n "$FIX" ]; then
  git merge-base --is-ancestor "$BAD" "$FIX" || { echo "STOP: the fix does not come after the bad commit. Check the shas."; exit 1; }
fi
if ! git merge-base --is-ancestor "$BAD" "$SERVING"; then
  echo "NOT SERVING IT: production runs $SERVING, which does not contain $BAD"
elif [ -n "$FIX" ] && git merge-base --is-ancestor "$FIX" "$SERVING"; then
  echo "NOT SERVING IT: production runs $SERVING, which contains $BAD and its fix $FIX"
else
  echo "SERVING THE BAD COMMIT: production runs $SERVING, which contains $BAD and no fix for it"
fi
)
```

- **`SERVING THE BAD COMMIT`**: the bad build is serving, whether production is at the head of
  `main` or behind it. Path A puts an earlier build back in about the time a container takes to
  start, with no build; path B takes a review and a build. Do A when minutes matter, and then B
  either way. The deployment to roll back to is the last one known to be good: one built from a
  commit that does not contain the bad one, or that contains it together with its fix (the same
  block, with that deployment's commit as `SERVING`, has to print `NOT SERVING IT`). Containing the
  bad commit is not the defect by itself: once a revert or a fix has merged, every later commit
  contains both, which is why the block asks for `FIX`.
- **`NOT SERVING IT`**: the bad build never started serving and Railway kept an earlier one.
  Nothing to do on Railway; do path B so that `main` stops holding a commit that cannot deploy.
  This says the serving build does not have this defect, not that it is good in every other way.
- **`STOP`, or `version` answers `unknown` or `1.0.0`**: what is serving is not known. Ask Diego
  to read the serving deployment's commit in the Railway dashboard and run the block with it. Do
  not assume either answer.

### A. Railway puts the previous build back (Diego, by hand)

In the Railway dashboard: the service, its Deployments list, the last deployment known to be good
(above: its commit does not contain the bad one), its menu, **Rollback**. Railway restarts that deployment's image. This is a manual change to
production: it goes through the `infra-change` skill and gets an entry under Executed below, with
the commit rolled back from and the one rolled back to.

Then run the `verify-production` skill and write down which commit `/api/health` answers.

What it does not do: `main` still holds the bad commit, so **the next merge deploys it again**. Path
B is what ends the incident.

### B. Revert on `main` (a pull request, like any change)

A change reaches `main` as a merge commit here (`Merge pull request #N ...`), so the revert names
the first parent with `-m 1`. Fill in the two values and run the block from the
repository as one block. It works in its own worktree, cut from the `main` it fetches at that
moment, and pins the commit it undoes. **Every step runs only if the one before it worked**: a
failed fetch, worktree, revert or test run stops the block there, and nothing is pushed.

```bash
(
set -eu
BAD=<full sha of the merge commit to undo>
NAME=revert-<short name of the change>
git fetch origin main || { echo "STOP: git fetch failed. Nothing was created."; exit 1; }
BASE=$(git rev-parse --verify 'FETCH_HEAD^{commit}') || { echo "STOP: the fetched commit does not resolve. Nothing was created."; exit 1; }
echo "main, fetched just now: $(git log -1 --format='%H %s' "$BASE")"
git merge-base --is-ancestor "$BAD" "$BASE" || { echo "STOP: $BAD is not on the main just fetched. Nothing was created."; exit 1; }
git worktree add "../dialfa-bi-$NAME" -b "$NAME" "$BASE" || { echo "STOP: the worktree was not created."; exit 1; }
cd "../dialfa-bi-$NAME" || { echo "STOP: the worktree is not there."; exit 1; }
git revert -m 1 --no-edit "$BAD" || { echo "STOP: the revert did not apply. Nothing was pushed; it needs a person."; exit 1; }
(cd dialfa-analytics && python -m pytest tests -q) || { echo "STOP: the suite fails after the revert. Nothing was pushed; it needs a person."; exit 1; }
GH_TOKEN=$(gh auth token --user diegofal) git push -u origin "$NAME" || { echo "STOP: the push failed. No pull request was opened."; exit 1; }
GH_TOKEN=$(gh auth token --user diegofal) gh pr create --base main --head "$NAME" --title "Revert: <the change>" --body "Reverts $BAD: <what broke>."
)
```

A line starting with `STOP` means the block ended there and nothing after it ran. When the suite
fails after the revert, later changes depend on the one being undone, and the revert needs a
person; the worktree stays for them to look at. The pull request then goes through the code review like any other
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
