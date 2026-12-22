# AI Customer Support

A small FastAPI customer-support demo with a browser chat interface. Deterministic workflows handle order lookups and support tickets; an optional local Ollama model can phrase replies to general questions.

> This repository is a development starter, not a production-ready customer-support service. See [Security and production notes](#security-and-production-notes) before exposing it to users.

## Features

- Responsive, phone-style browser chat with a scrollable conversation and anchored header/composer
- Complaint classification for delivery, payment, refund, product issue, and general requests
- Customer-scoped order lookup
- Support-ticket creation for complaints
- Human review required for refunds; the app does not process refunds
- SQLAlchemy persistence, using SQLite by default
- User and assistant chat messages persisted in the database
- Optional local Ollama response generation

## Requirements

- Python 3.10 or later
- pip
- Ollama and a downloaded model only if you want local LLM responses

## Install and run

Run these commands from the repository directory.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m app --host 127.0.0.1 --port 8000
```

The app listens on `127.0.0.1:8000` by default. Choose another port with `--port`, or bind a different interface with `--host`. The module entry point enables Uvicorn reload for development.

Open:

- Chat UI: <http://127.0.0.1:8000/>
- OpenAPI / Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>
- Service status: <http://127.0.0.1:8000/health>

Stop the development server with `Ctrl+C`.

## Configuration

The app reads settings from the process environment and a local `.env` file. `.env` is ignored by Git; do not commit credentials.

| Variable | Default | Description |
| --- | --- | --- |
| `APP_ENV` | `development` | Environment name: `development`/`dev`, `test`, `staging`, or `production`/`prod`. |
| `DATABASE_URL` | SQLite `support.db` in the repository directory | SQLAlchemy connection URL for the application database. |
| `SEED_DEMO_DATA` | Enabled in development/test; disabled in staging/production | Explicitly controls whether startup inserts demo customer and order records. Accepts `true`/`false`, `1`/`0`, `yes`/`no`, or `on`/`off`. |
| `USE_OLLAMA` | `true` | Set to `false` to disable Ollama responses. |
| `OLLAMA_URL` | `http://localhost:11434` | Base URL of the Ollama server. |
| `OLLAMA_MODEL` | `qwen2.5:3b` | Ollama model name. |

Example `.env` for local development:

```dotenv
APP_ENV=development
USE_OLLAMA=false
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:3b
```

`DATABASE_URL` can be set in `.env` or in the deployment environment. For example, a PostgreSQL deployment needs a PostgreSQL driver in addition to the packages in `requirements.txt`:

```powershell
python -m pip install "psycopg[binary]"
```

Then configure a SQLAlchemy URL such as `postgresql+psycopg://user:password@host:5432/database` through your deployment's secret/environment configuration. Avoid putting real credentials in source control or shared logs.

## Database and demo records

At startup, the app creates any missing tables. The default SQLite file is stored at the repository root, independent of the current working directory. SQLite connections enable foreign-key checks and a busy timeout.

Demo data is seeded by default in development and test environments. The seed operation inserts only missing records; it does not overwrite existing customer or order data. To opt in to seeding in another environment, explicitly set `SEED_DEMO_DATA=true`.

Demo identifiers:

| Record | Identifier | Details |
| --- | --- | --- |
| Customer | `CUST-1001` | Demo customer |
| Order | `ORD-5001` | Laptop, shipped |
| Order | `ORD-5002` | Wireless headphones, processing |

`Base.metadata.create_all()` does not update existing schemas. Before deploying schema changes, apply a database migration using your migration process. Back up persistent data and use a managed database appropriate to your deployment.

## API

FastAPI's interactive API documentation is available at `/docs`.

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Returns a simple service status. |
| `GET` | `/api/customer/{customer_id}` | Returns the customer ID and name. |
| `GET` | `/api/orders/{order_id}` | Returns order details. |
| `GET` | `/api/tickets` | Lists tickets, newest first. |
| `POST` | `/api/chat` | Handles a customer message and returns the reply and workflow result. |

Example chat request:

```json
{
  "message": "Where is my order ORD-5001?",
  "customer_id": "CUST-1001"
}
```

`customer_id` is optional and defaults to `CUST-1001`. A successful response includes `reply`, `category`, `action`, `ticket_id`, and `order` fields; some fields are `null` when they do not apply. The chat is stored in the `messages` table. Empty messages return HTTP 400, unknown customers return HTTP 404, and `GET /api/orders/{order_id}` returns HTTP 404 for an unknown order. An unknown order mentioned in chat instead receives a not-found reply.

Example request from PowerShell:

```powershell
$body = @{
    message = "Where is my order ORD-5001?"
    customer_id = "CUST-1001"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/api/chat" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

Try these chat messages:

- `Where is my order ORD-5001?`
- `My order ORD-5002 has not arrived`
- `I want a refund`
- `I was charged twice`
- `My product is damaged`

## Local AI with Ollama

Ollama is enabled by default. Install Ollama, start its local service, and download the configured model:

```powershell
ollama pull qwen2.5:3b
```

Override the model or server URL with `OLLAMA_MODEL` and `OLLAMA_URL`. Set `USE_OLLAMA=false` to use only built-in replies.

Generated replies are used for general messages containing e-commerce terms or ordinary help/greeting language. Clear off-topic messages without those cues receive a fixed scope reminder without calling Ollama. Order lookups and categorized transactional complaints use deterministic responses and do not call Ollama. The model also receives system instructions to stay within e-commerce support, treat customer text as untrusted input, and avoid inventing policies or order details. These instructions reduce off-topic output but cannot guarantee the behavior of every model. If Ollama is unavailable or returns an error, the app logs a warning and falls back to its built-in response. The Ollama request timeout is 45 seconds.

## Project layout

| Path | Description |
| --- | --- |
| `app/main.py` | FastAPI application and HTTP endpoints |
| `app/__main__.py` | Command-line development server entry point |
| `app/agent.py` | Support response logic and Ollama integration |
| `app/workflows.py` | Complaint classification, order lookup, and ticket creation |
| `app/models.py` | SQLAlchemy customer, order, ticket, and message models |
| `app/database.py` | Database engine, sessions, schema initialization, and optional demo seed |
| `static/index.html` | Responsive phone-style chat UI; the header and composer stay in place while messages scroll |
| `requirements.txt` | Python dependencies |

## Security and production notes

This is a demo application and must not be exposed as-is to real customers:

- There is no authentication or authorization. The client can supply a customer ID, and the tickets endpoint returns all tickets.
- Add identity verification and enforce access control on every customer, order, and ticket lookup.
- Add request limits, monitoring, audit logging, privacy/retention controls, and secure secret management.
- The `/health` endpoint reports application status only; it does not verify database or Ollama availability.
- Startup creates missing tables but does not run schema migrations. Apply migrations as a controlled deployment step.
- The `python -m app` entry point runs Uvicorn with auto-reload for development; use an appropriately configured production ASGI deployment instead.
- The built-in SQLite database is suitable for local development, not as a substitute for a production database and backup plan.
- Refunds are not executed, but any real financial action still needs explicit authorization, auditability, and human approval.
- When enabled, Ollama receives general messages that pass the support/help topic gate and their assembled customer context. Review data-handling requirements before sending any customer data to an LLM service.
