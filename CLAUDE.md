# Dialfa BI

## What this is

The business-intelligence dashboard for Dialfa: a Flask app (`dialfa-analytics/`) that reads the
company's sales base (Postgres on Railway, the `SPISA_PG_URL` variable) and the old xERP (Azure SQL
Server) and shows finance, collections, inventory, sales and purchase-order analytics behind a
login. It also answers agents: `POST /mcp` exposes the same commercial facts (sales, stock, purchase
orders, collections, debt, post-dated cheques) as read-only MCP tools, which is how Jarvis, Finanzas
and Claude Code ask "how much did we collect in October" ([docs/mcp.md](docs/mcp.md)). It writes
nothing to either base. If it stopped, the dashboards and every agent answer about Dialfa's numbers
would stop with it.

## Working agreements

**Canonical: [docs/working-agreements.md](docs/working-agreements.md). Read it before starting work.**

The loop (understand, plan, build, verify), branching and pull requests, the local gate, verify
before you assert, what needs explicit approval, the records that must stay current, and the data
boundaries all live there and apply here.

**Do not add a rule back into this file, and do not summarize one: link.** What stays below is what
is true of this repository and nowhere else.

## Commands

| What | Command |
| --- | --- |
| Install | `cd dialfa-analytics && pip install -r requirements.txt` |
| Tests (no database needed) | `cd dialfa-analytics && python -m pytest tests -q` |
| Run locally, Diego's PC | `cd dialfa-analytics && pocs-secrets run dialfa-bi python app.py` → http://localhost:5000. **This reads the live sales base**; see the agreements, section 6 |
| Run with no base | `cd dialfa-analytics && python app.py`: the app starts, `/mcp` and the dashboards answer that the base is not configured |
| A new MCP token | `cd dialfa-analytics && python scripts/mcp_token.py` (prints the token once and its sha256) |
| Health | `curl http://localhost:5000/api/health` |

The environment variables are read in `dialfa-analytics/config.py`, `auth/models.py`,
`routes/mcp.py` and `cache_config.py`, and the table in `RAILWAY_SETUP.md` says what each one does:
`SPISA_PG_URL`, `DIALFA_MCP_TOKENS`, `ADMIN_USERNAME` / `ADMIN_PASSWORD_HASH`, `SECRET_KEY`,
`DB_SERVER` / `DB_USER` / `DB_PASSWORD` (xERP), `FLASK_DEBUG`, `DIALFA_HOST`, `REDIS_URL`.

## Layout

Everything that runs is under `dialfa-analytics/`; the root holds what Railway reads.

- `app.py`: `create_app()`, the health and system routes, and the wiring of every blueprint.
- `routes/mcp.py`: the MCP transport, the Spanish texts and the brief, over `analytics/cobranzas.py`
  (collections, debt, cheques, data quality) and `analytics/ventas.py` (sales, stock, orders).
- `analytics/financial.py`, `inventory.py`, `sales.py`, `purchase.py` + `routes/` of the same names:
  the dashboards. `database/queries.py` holds their SQL.
- `database/readonly.py`: the read-only query to the sales base, `q(sql, params) -> [dict]`. Every
  connection opens read-only and anything but a single `SELECT`/`WITH` is refused.
  `database/connection.py` is the older manager the dashboards use, and the xERP probe.
- `auth/`: the login (flask-login). `/mcp` is outside it and has its own bearer tokens.
- `routes/retool_compat.py`: the endpoints the old Retool screens called. `routes/cache_admin.py` and
  `cache_config.py`: the cache (in memory, or Redis when `REDIS_URL` is set).
- `tests/`: pytest, with fake rows keyed by each module's `SQL_*` constants (`conftest.py`).
- `translations/`: Flask-Babel, Spanish and English.
- Root: `Dockerfile` (what production builds), `railway.json` (builder and health check),
  `Procfile`, `runtime.txt`, `.railwayignore`.

## Conventions

- Python, no linter or formatter configured, no CI. The test suite is the only check.
- Docs and commit messages are in English; the newer modules (`cobranzas`, `ventas`, `readonly`,
  the tests) keep names, docstrings and comments in Spanish, and everything the MCP says to a person
  is Spanish. A commit subject says what changed and why
  (`Name the Postgres driver: SQLAlchemy 2.1 broke the deploy`); the body lists the files.
- Tests land in the same commit as the code they cover, and `docs/mcp.md` in the same commit as the
  tool it describes.
- Numbers are facts with a source: every MCP answer carries `datos_al` and `fuente`, and what cannot
  be computed as a fact (how much the overdue debt grew) is said, not estimated.
- One definition per business rule, used by the MCP and the dashboard alike
  (`cobranzas.medio_de_pago` for the payment medium).
- Changes reach `main` through a pull request with a recorded code review, merged with a merge commit.

## Deployment

One environment, production, on Railway. A merge to `main` deploys by itself: Railway's GitHub
integration builds the `Dockerfile` and starts gunicorn (`RAILWAY_SETUP.md`); `railway.json` makes
`/api/health` the health check. Nothing is deployed by hand and there is no deploy skill.

`/api/health` answers the commit the container was built from in `version` (Railway's
`RAILWAY_GIT_COMMIT_SHA`; `unknown` when the variable is not there). The **verify-production** skill
(`.claude/skills/verify-production/`) compares it with the head of `main`, then exercises the
changed behaviour on the deployed app. The production host is `dialfa-bi-production.up.railway.app`
(`RAILWAY_SETUP.md`); it answered on 2026-12-02. Going back to the previous build has no written procedure yet:
`docs/runbook.md`, "Rolling production back", names the two supported paths.

The variables live in the Railway project (the table in `RAILWAY_SETUP.md`). Changing
one, or anything else by hand on Railway, goes through the **infra-change** skill.

## The runbook, for this repository

The runbook is [docs/runbook.md](docs/runbook.md). What reaches it here: every change made by hand
on Railway, whether through the dashboard or the `railway` CLI: a variable added or changed (a new
MCP token's hash in `DIALFA_MCP_TOKENS`, a revoked one, a database URL or password), a redeploy or a
rollback by hand, a service or a domain. And a firewall rule on the Azure SQL Server for Railway's
outbound address. The automatic deploy on a merge is not runbook-worthy; a local run and the test
suite are not either.

## Gotchas and known rough edges

Written at install from the commits and the docs; nobody was asked. Add what surprised you.

- **A merge to `main` is a production deploy.** There is no staging and no CI in between, and no
  person either: see the working agreements, section 3.
- **A failed build looks like a healthy production.** When the new container does not start, Railway
  keeps the previous build serving, and `/api/health` stays green (`82d38f5`: the April build kept
  answering after the November one died at startup).
- **`requirements.txt` ranges are open at the top**, so Railway installs whatever is newest on the
  day it builds. SQLAlchemy 2.1 arrived that way and broke the deploy; only `sqlalchemy` is capped
  now. The suite passing here says nothing about a version that is not installed here.
- **`dialfa-analytics/.gitignore` ignores `test_*`, `debug_*`, `dev_*`, `local_*`, `lib/`, `data/`
  and more.** Only `tests/` is let back in. A new file with one of those names outside `tests/` is
  silently left out of the commit.
- **`.railwayignore` drops every `*.md` except the README**, and the `Dockerfile` copies the whole
  repository, so the docs are not in the image and anything else in the root is.
- **A local run with the real URL is production data.** It listens on `127.0.0.1` only;
  `DIALFA_HOST=0.0.0.0` shares it on the network on purpose, and the debugger is on only with
  `FLASK_DEBUG=true` (`5eef13f`: it used to be reachable from the network).
- **Without `DIALFA_MCP_TOKENS` nobody gets into `/mcp`; without `DB_USER`/`DB_PASSWORD` xERP reads
  "no configurado"**, its dashboard cards stay empty and the app still starts. Neither is an error
  in the logs.
- **xERP answers only to addresses its Azure firewall allows.** `/api/my-ip` and `get_railway_ip.py`
  exist to find Railway's outbound address for that rule.
- **Collections, debt and cheques are a day old by design**: they come from the `sync_*` tables,
  filled from each customer's spreadsheet around 02:00 Buenos Aires time by another system. Sales,
  invoices and orders are live. `libro` is the ledger book (0/1), not cash versus electronic.
- **Costs are today's**: a new proforma changes old months' margins, because the base keeps no cost
  history. `sync_balances` is rewritten on every sync, so debt growth cannot be computed.
- **Credential values were committed and stay in the history** of a public repository
  (`docs/debt-register.md` says which, and what Diego rotates). The files no longer print them; do
  not copy them from the history anywhere.
- **Without `SECRET_KEY` the app runs on a random key** shared by the workers of one container, and
  every deploy logs everyone out. The startup log says so. If that key cannot be shared (no
  writable temp directory, say) each worker draws its own and logins fail from one request to the
  next: the startup log has a different warning for that, with the reason.
- **The older documents under `dialfa-analytics/`** (`AUTH*.md`, `CACH*.md`, `TESTING_AUTH.md`,
  `FILTROS_DATOS_REPORTES.md`) and `Database_Analysis_Report.md` were written with the features they
  describe and were not re-read against the code on 2026-12-02. `README.md`, `RAILWAY_SETUP.md`,
  `docs/mcp.md` and `config.py` are current.
- **The suite runs on the Python installed here, production on 3.11** (`Dockerfile`).
