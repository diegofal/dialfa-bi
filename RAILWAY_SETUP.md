# Railway deployment

How Dialfa BI reaches production and what it needs there. One environment, production, on Railway:
`https://dialfa-bi-production.up.railway.app` (it answered `/api/health` on 2026-12-02).

## How a deploy happens

A merge to `main` is the deploy. Railway's GitHub integration watches `diegofal/dialfa-bi`, builds
the image and replaces the running container. Nothing is deployed by hand, and there is no staging
and no CI in between.

What Railway reads from this repository:

- `railway.json`: build with the `Dockerfile`; health check on `/api/health` (100 s to answer);
  restart on failure, up to 10 times.
- `Dockerfile`: Python 3.11, the Microsoft ODBC Driver 17 for SQL Server (xERP), the packages in
  `dialfa-analytics/requirements.txt`, then gunicorn with 4 workers on `$PORT`.
- `.railwayignore`: what is left out of the upload (every `*.md` except a `README.md`).
- `Procfile` repeats the gunicorn line and `runtime.txt` names Python 3.11.

A build takes a few minutes. **When the new container does not start or fails its health check,
Railway keeps the previous build serving**, so a healthy `/api/health` after a merge proves nothing
by itself. `/api/health` answers the commit it was built from in `version`; the `verify-production`
skill (`.claude/skills/verify-production/SKILL.md`) compares it with the head of `main`.

## Variables

They live in the Railway service and nowhere in this repository. The code that reads each one is
named; `dialfa-analytics/config.py` and `docs/mcp.md` are the source if this table and the code
ever disagree. Never write a value in a file, a commit, a command a session types or a runbook
entry.

| Variable | What | Without it |
| --- | --- | --- |
| `SPISA_PG_URL` | The sales base (Postgres on Railway), read-only. `config.py` | `/api/health` says `database: not configured`; the dashboards and `/mcp` answer that the base is not configured |
| `DIALFA_MCP_TOKENS` | sha256 hex of each MCP token, comma-separated. `routes/mcp.py`, `docs/mcp.md` | Nobody gets into `/mcp` |
| `ADMIN_USERNAME`, `ADMIN_PASSWORD_HASH` | The dashboard's one login; the hash comes from `python scripts/admin_hash.py`. `auth/models.py` | Every login is refused, with a log line that says why |
| `SECRET_KEY` | Signs the login session cookie. `config.py` | The app starts on a random key and warns in the log; every deploy logs everyone out |
| `DB_USER`, `DB_PASSWORD` | The xERP login on the Azure SQL Server. `config.py` | xERP is "no configurado", its dashboard cards stay empty, the app still starts |
| `DB_SERVER`, `SPISA_DB`, `XERP_DB` | The Azure SQL Server host and database names. They have defaults in `config.py` | The defaults are used |
| `REDIS_URL` (or `REDIS_PRIVATE_URL`) | The cache. `cache_config.py` | The cache is in memory, one per worker |
| `FLASK_DEBUG` | `true` turns the debugger on. Never in production. `config.py`, `app.py` | Off |
| `RAILWAY_GIT_COMMIT_SHA` | Set by Railway on a deploy from GitHub, not by a person. `app.py` | `/api/health` says `version: unknown` |

`PORT` comes from Railway (the `Dockerfile` defaults it to 8000). `DIALFA_HOST` matters only for a
local `python app.py`.

A new value for `SECRET_KEY` is any long random string, for example the output of
`python -c "import secrets; print(secrets.token_hex(32))"`, run by the person who will paste it
into Railway, in their own terminal.

Changing a variable restarts the service. It is a manual change to production: it goes through the
`infra-change` skill (`.claude/skills/infra-change/SKILL.md`) and is recorded in `docs/runbook.md`.

## xERP and the Azure firewall

xERP answers only to addresses its Azure SQL firewall allows. `GET /api/my-ip` on the deployed app
(and `get_railway_ip.py`, run inside the container) report the address Railway is calling from, for
that rule. When the address changes, `/api/health` says `xerp: no responde`.

## Looking at a deploy

The Railway dashboard shows each deployment, its commit, and its build and runtime logs. With the
CLI, linked to the project, `railway status` and `railway logs` only read.

Every other `railway` command changes production (`up` deploys a working tree past review, `down`
removes the deployment, `variables` with `--set` changes a secret): those are Diego's to run,
through the `infra-change` skill. This repository's deny list refuses the destructive ones to a
session.

## Going back to the previous build

Not written as a procedure yet. `docs/runbook.md`, "Rolling production back", names the two
supported paths.
