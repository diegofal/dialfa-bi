# Dialfa Business Intelligence Dashboard

A Flask app that reads Dialfa's sales base (Postgres on Railway) and the old xERP (Azure SQL
Server) and shows finance, collections, inventory, sales and purchase-order analytics behind a
login. It also answers agents: `POST /mcp` exposes the same commercial facts as read-only MCP tools
([../docs/mcp.md](../docs/mcp.md)). It writes nothing to either base.

The repository's rules and commands are in [../CLAUDE.md](../CLAUDE.md); the deployment and every
variable are in [../RAILWAY_SETUP.md](../RAILWAY_SETUP.md).

## What it shows

- **Executive dashboard** (`/`): key indicators, charts, alerts, system status.
- **Financial** (`/financial/`): credit risk, cash flow, collections and expected collections,
  receivables aging, customer profitability, billing by day and month.
- **Inventory** (`/inventory/`): stock value and its evolution, slow-moving and out-of-stock
  analysis, ABC analysis, reorder recommendations.
- **Sales** (`/sales/`): monthly trends, customer segmentation, product performance, seasonality,
  forecast.
- **Purchase** (`/purchase/`): reorder analysis and supplier performance.

## Technology

- Python 3.11 in production (`../Dockerfile`), Flask, gunicorn
- SQLAlchemy with psycopg2 for the sales base; pyodbc with the ODBC Driver 17 for SQL Server for xERP
- pandas and numpy for the analysis, Plotly.js and Bootstrap 5 in the browser
- Flask-Login for the login, Flask-Babel for Spanish and English, Flask-Caching (memory, or Redis)

## Run it locally

Each block starts from the repository root.

Install:

```bash
cd dialfa-analytics && pip install -r requirements.txt
```

Tests (no database needed):

```bash
cd dialfa-analytics && python -m pytest tests -q
```

Start with no base: the app starts, and the dashboards and `/mcp` answer that the base is not
configured.

```bash
cd dialfa-analytics && python app.py
```

Then open http://localhost:5000. It listens on `127.0.0.1` only; `DIALFA_HOST=0.0.0.0` shares it
on the network on purpose, and the debugger is on only with `FLASK_DEBUG=true`.

On Diego's PC the database URL is not in a `.env`: it lives in Windows Credential Manager
(`pocs/dialfa-bi/SPISA_PG_URL`, see jarvisx `tools/secrets`), so the app is started with
`pocs-secrets run dialfa-bi python app.py`. **That reads the live sales base**: see
`../docs/working-agreements.md`, section 6.

xERP needs the ODBC Driver 17 for SQL Server on the machine and an address its Azure firewall
allows; without `DB_USER` and `DB_PASSWORD` it is "no configurado" and the app still starts.

## Configuration

Everything comes from environment variables, read in `config.py`, `auth/models.py`,
`routes/mcp.py` and `cache_config.py`. There are no default credentials and no secret in the code.
The full table, with what happens without each one, is in
[../RAILWAY_SETUP.md](../RAILWAY_SETUP.md), "Variables". The ones a local run meets first:

- `SPISA_PG_URL`: the sales base.
- `ADMIN_USERNAME` and `ADMIN_PASSWORD_HASH` (a hash from `python scripts/admin_hash.py`): without
  them there is no admin and every login is refused. See `AUTHENTICATION.md`.
- `SECRET_KEY`: signs the session cookie. Without it the app uses a random key and says so at
  startup.
- `DB_USER`, `DB_PASSWORD` (and `DB_SERVER`, which has a default): xERP.

The business thresholds are constants in `config.py`:

```python
HIGH_RISK_THRESHOLD = 0.5    # 50% overdue
MEDIUM_RISK_THRESHOLD = 0.2  # 20% overdue
SLOW_MOVING_DAYS = 180       # days without sales
DEAD_STOCK_DAYS = 365        # days without sales
```

## Layout

```
dialfa-analytics/
├── app.py              # create_app(), the health and system routes, the blueprints
├── config.py           # the environment variables and the business constants
├── cache_config.py     # the cache: memory, or Redis when REDIS_URL is set
├── requirements.txt
├── auth/               # the login (flask-login); the admin comes from the environment
├── database/
│   ├── readonly.py     # the read-only query to the sales base, used by /mcp and collections
│   ├── connection.py   # the older manager the dashboards use, and the xERP probe
│   └── queries.py      # the dashboards' SQL
├── analytics/          # cobranzas.py and ventas.py (the MCP's numbers); financial, inventory,
│                       # sales and purchase (the dashboards)
├── routes/             # one blueprint per dashboard, mcp.py, retool_compat.py, cache_admin.py
├── scripts/            # admin_hash.py, mcp_token.py
├── templates/, static/ # the pages
├── translations/       # Spanish and English
└── tests/              # pytest, with fake rows; no database
```

## Routes

Each dashboard's JSON endpoints are under its prefix (`/api/dashboard/...`, `/financial/api/...`,
`/inventory/api/...`, `/sales/api/...`, `/purchase/api/...`), defined in the blueprint of the same
name in `routes/`. `/api/retool/...` (`routes/retool_compat.py`) keeps the endpoints the old Retool
screens called. `/mcp` is described in `../docs/mcp.md`.

Health:

```bash
curl http://localhost:5000/api/health
```

It always answers 200 while the app answers, with `database` (`connected`, `disconnected` or
`not configured`), `xerp` (`ok`, `no responde` or `no configurado`) and `version`: the commit the
container was built from on Railway, `unknown` anywhere else.

## Troubleshooting

1. **`database: disconnected` or `not configured`**: `SPISA_PG_URL` is wrong or missing in the
   environment. Nothing is configured in `config.py` itself.
2. **xERP "no responde"**: the Azure SQL firewall does not allow this address, or the ODBC Driver
   17 is not installed. "no configurado" means `DB_USER` or `DB_PASSWORD` is missing.
3. **Every login refused**: the log says which of `ADMIN_USERNAME` and `ADMIN_PASSWORD_HASH` is
   missing or malformed.
4. **Import errors**: install the requirements again; production runs Python 3.11.
5. **Charts not loading**: check the browser console and that the dashboard's `/api/...` endpoints
   answer.

## More

- `AUTHENTICATION.md`, `AUTH_SUMMARY.md`, `TESTING_AUTH.md`: the login.
- `CACHING.md`, `CACHE_SUMMARY.md`: the cache.
- `FILTROS_DATOS_REPORTES.md`: which rows each report filters.

Internal use only: Dialfa.
