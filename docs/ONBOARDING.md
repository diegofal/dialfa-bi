# Onboarding

<!--
  Playbook artifact, installed by /zero. Yours to edit; Zero updates never touch it.
-->

How to start working on Dialfa BI. Written for someone joining a repository that already runs
this way, so it explains the parts that are not obvious from the code.

## 1. Read these three, in this order

1. **The working agreements**, [working-agreements.md](working-agreements.md), linked from
   `CLAUDE.md`. Fifteen minutes, and the only document here you are expected to have actually read
   before your first pull request.
2. **[OPERATING-MODEL.md](OPERATING-MODEL.md)**, who holds what. Shorter. Explains why some things
   need an explicit yes.
3. **The last week of `docs/work-log/`.** Not for the detail. It shows you what is actually being
   worked on and what has been getting in the way, which no architecture document does.

Then `CLAUDE.md`'s gotchas, and [mcp.md](mcp.md) for what the numbers mean.

## 2. Get it running

```bash
git clone <this repo>
cd dialfa-bi/dialfa-analytics
pip install -r requirements.txt
python -m pytest tests -q
```

The push checks are not active on a fresh clone. `.githooks/pre-push` runs Zero's push gates only
where the Zero plugin is installed and `git config core.hooksPath .githooks` has been set in that
clone; without either, a push goes through with a warning at most. Until both are in place, treat
your pushes as unchecked.

The suite passing on a fresh clone is the bar, and it needs no database. If it does not pass, that
is a bug in the setup and worth fixing as your first contribution, because you are the only person
who can still see it.

`python app.py` starts the app with no base, which is enough for most work. You do not need the
database URL, and nothing here asks you to have it: see section 5.

## 3. Understand the loop before your first change

Every change, whoever makes it, runs the same four steps. They are in the working agreements, not in
a set of commands you have to remember.

| Step | What it settles |
| --- | --- |
| Understand | Read it, then say the work back in plain language before touching git |
| Plan | Files that change, the tests that will prove it, scope. Then an explicit go-ahead |
| Build | The failing test written and watched fail, then the implementation |
| Verify, then close | Judged against the plan, recorded, cleaned up |

Plus the local gate between building and opening the pull request. There is no CI here, so that run
is the only one the change gets.

Two things surprise people:

- **The failing test comes first**, and you watch it fail before writing the implementation. Not a
  formality: a test that passes before the code exists is testing nothing, and this is how you find
  out.
- **A merge waits on a recorded code review and on nobody's yes** (working agreements, section 3),
  and **a merge is a production deploy**.

## 4. Where the record lives

| File | Holds |
| --- | --- |
| `docs/work-log/{date}.md` | What happened, by day |
| `docs/runbook.md` | Every manual infrastructure command and its outcome |
| `CHANGELOG.md` | What changed and why, including decisions review changed |
| `docs/debt-register.md` | What was knowingly deferred, and its trigger |

These are not admin overhead, they are how someone resumes your work when you are away. A session
will remind you when an entry is owed.

## 5. The environments

One: **production**, on Railway. A merge to `main` deploys it. There is no staging.

Never point anything at production data. Not to debug, not to check one value. Here that means: do
not start the app with the real database URL, and do not call the deployed `/mcp` with a client's
token to do your work. The data is Dialfa's customers, what they owe and what they paid. The working
agreements explain the boundary; the short version is that it is about access, not discretion. Test
data comes from fake rows (the `seed-test-data` skill).

## 6. Your first change

Pick something small and real. Then:

- Read the request, and **say it back** in your own words before planning. This catches the case
  where it has been overtaken by a later decision, which is more common than it sounds.
- Work in a worktree cut from `origin/main`, never from a local copy that may have drifted, and
  never by switching the main checkout's branch.
- Write the failing test first.
- Ask when you are unsure. **A question is not a work order**, and asking one costs nothing; the
  same rule protects you when someone asks you one.

## 7. If something blocks you

A blocked command is the guardrail working, not a bug. Bring it to a person rather than looking for
the phrasing that gets past it. Everything in that deny list was put there deliberately: here, the
commands that would deploy past review, take production down, change its secrets or drop a table.
