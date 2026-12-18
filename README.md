# AI Customer Support & Complaint Handling System

A starter hybrid Agentic AI application. It combines deterministic workflows for business operations with an optional Ollama LLM for natural-language response generation.

## Features

- Customer chat interface
- Complaint classification (delivery, payment, refund, product issue, general)
- Demo order lookup
- Automatic support-ticket creation
- Human review boundary for refunds
- SQLite persistence
- Optional local Ollama integration

## Requirements

- Python 3.10+
- pip

## Run locally

```bash
python -m venv .venv
```

Activate the environment:

**Windows**
```powershell
.venv\Scripts\activate
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Install dependencies and start the API:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

- App: http://127.0.0.1:8000
- API docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

## Demo data

The database is initialized automatically on startup.

- Customer: `CUST-1001`
- Order `ORD-5001`: Laptop, Shipped
- Order `ORD-5002`: Wireless Headphones, Processing

Try these messages:

- `Where is my order ORD-5001?`
- `My order ORD-5002 has not arrived`
- `I want a refund`
- `I was charged twice`

## Optional Ollama

Install and run Ollama separately, then pull a model:

```bash
ollama pull llama3.1:8b
```

Copy `.env.example` to `.env`, set `USE_OLLAMA=true`, and export the variables in your shell before starting the app. The current starter uses deterministic responses for transactional cases; the LLM is only used for general inquiries.

## Architecture

- `app/agent.py`: agent decision layer and optional LLM call
- `app/workflows.py`: deterministic business workflows and tools
- `app/models.py`: database models
- `app/database.py`: SQLite setup and seed data
- `app/main.py`: FastAPI routes
- `static/index.html`: chat frontend

## Important limitations

This is a development starter, not a production customer-support platform. It uses a demo customer identity and sample data. Before production, add authentication, authorization, input/rate limiting, audit logs, robust tests, privacy controls, real integrations, and human approval for refunds or other financial actions. Do not expose customer records based only on a client-supplied customer ID.
