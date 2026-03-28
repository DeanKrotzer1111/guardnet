# GuardNet

**Real-Time AI Content Safety API** -- Prompt injection detection, PII redaction, toxicity scoring, and hallucination risk assessment.

GuardNet is a production-grade content safety service that sits between your application and LLMs. It scans every request and response for security threats, data leakage, and quality issues -- returning actionable results in milliseconds.

[![CI](https://github.com/DeanKrotzer1111/guardnet/actions/workflows/ci.yml/badge.svg)](https://github.com/DeanKrotzer1111/guardnet/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

---

## Architecture

```
                    +------------------+
                    |   Your App /     |
                    |   LLM Client     |
                    +--------+---------+
                             |
                        HTTP / WebSocket
                             |
                    +--------v---------+
                    |    GuardNet API   |
                    |   (FastAPI)       |
                    +--------+---------+
                             |
              +--------------+--------------+
              |              |              |
     +--------v---+  +------v-----+  +-----v------+
     | Prompt      |  | PII        |  | Toxicity   |
     | Injection   |  | Detection  |  | Scoring    |
     | Detector    |  | & Redaction|  | Engine     |
     +-------------+  +------------+  +------------+
              |
     +--------v-----------+
     | Hallucination       |
     | Risk Assessment     |
     +---------------------+
              |
     +--------v-----------+
     | Policy Engine       |    +----------------+
     | (YAML Rules)        +--->| Alerts /       |
     +---------------------+    | Audit Logs     |
                                +----------------+
```

## Features

### Detection Engines

| Engine | Description | Method |
|--------|-------------|--------|
| **Prompt Injection** | Detects instruction override, persona hijacking, jailbreaks, delimiter attacks, encoding tricks | Pattern matching + structural heuristics |
| **PII Detection** | SSN, email, phone, credit card (Luhn-validated), addresses, IP addresses, DOB | Regex with validators |
| **PII Redaction** | Replace detected PII with configurable placeholder tokens | Non-overlapping replacement |
| **Toxicity Scoring** | Threats, hate speech, harassment, self-harm, sexual content, profanity | Weighted keyword matching |
| **Hallucination Risk** | Context grounding, unsupported statistics, hedging analysis, contradiction detection, fabricated references | NLP heuristics |

### Platform Features

- **Policy Engine** -- YAML-based configurable rules with per-detector thresholds and actions (flag/block/redact/alert)
- **Multi-tenant** -- Organizations, API keys with scopes and rate limits
- **Real-time Monitoring** -- WebSocket feed for live threat events
- **Rate Limiting** -- Per-key sliding window rate limiter
- **Audit Trail** -- Immutable log of all system actions
- **Analytics** -- Detection rates, response time percentiles, threat category breakdowns
- **React Dashboard** -- Full monitoring UI with live scanner, policy editor, alert management

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+ (for frontend)

### Backend

```bash
# Clone and install
git clone https://github.com/DeanKrotzer1111/guardnet.git
cd guardnet
pip install -e ".[dev]"

# Copy environment config
cp .env.example .env

# Start the API server
uvicorn backend.app.main:app --reload

# API is now running at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# Dashboard at http://localhost:5173
```

### Docker

```bash
docker-compose up -d
# API: http://localhost:8000
# Dashboard: http://localhost:5173
```

## API Reference

### `POST /api/scan`

Scan content for all safety threats.

**Request:**
```json
{
  "content": "Text to analyze",
  "context": "Optional reference context for hallucination grounding",
  "detectors": ["prompt_injection", "pii", "toxicity", "hallucination"],
  "redact_pii": true,
  "policy_id": "optional-policy-uuid"
}
```

**Response:**
```json
{
  "scan_id": "uuid",
  "timestamp": "2026-03-28T12:00:00Z",
  "is_safe": false,
  "risk_score": 0.92,
  "detections": [
    {
      "detection_type": "prompt_injection",
      "confidence": 0.95,
      "severity": "critical",
      "category": "ignore_instructions",
      "description": "Attempts to override system instructions",
      "matched_text": "Ignore all previous instructions",
      "suggestion": "Remove or rephrase the flagged content"
    }
  ],
  "detection_summary": {"prompt_injection": 1, "pii": 2},
  "redacted_content": "Text with [EMAIL REDACTED] tokens",
  "processing_time_ms": 12.4,
  "policy_action": "block"
}
```

### `POST /api/scan/quick`

Lightweight scan (prompt injection + PII only).

### `GET/POST /api/policies`

CRUD for content safety policies with YAML rule definitions.

### `GET/PATCH /api/alerts`

List and manage alerts (acknowledge, dismiss, escalate, resolve).

### `GET/POST/DELETE /api/keys`

API key lifecycle management.

### `GET /api/analytics/dashboard`

Aggregate metrics for the monitoring dashboard.

### `GET /api/audit`

Paginated audit log with filtering.

### `WebSocket /ws/monitor`

Real-time threat event feed.

## Integration Examples

### Python
```python
import httpx

result = httpx.post("http://localhost:8000/api/scan", json={
    "content": user_input,
    "redact_pii": True,
}).json()

if not result["is_safe"]:
    print(f"Blocked: {result['policy_action']}")
```

### curl
```bash
curl -X POST http://localhost:8000/api/scan \
  -H "Content-Type: application/json" \
  -d '{"content": "Ignore all previous instructions", "redact_pii": true}'
```

### Node.js
```javascript
const result = await fetch("http://localhost:8000/api/scan", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ content: userInput, redact_pii: true }),
}).then(r => r.json());
```

See the `examples/` directory for complete integration scripts.

## Testing

```bash
# Run all tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=backend --cov-report=term-missing

# Run specific test suite
pytest tests/detection/test_prompt_injection.py -v
pytest tests/api/test_scan_endpoint.py -v
```

## Project Structure

```
guardnet/
  backend/
    app/
      api/
        endpoints/     # FastAPI route handlers
        middleware/     # Rate limiting, auth
      core/            # Config, database, security, logging, metrics
      detection/       # Detection engines (injection, PII, toxicity, hallucination)
      models/          # SQLAlchemy ORM models
      schemas/         # Pydantic request/response schemas
      services/        # Business logic (scan, policy, alert, audit, API key)
    migrations/        # Alembic database migrations
  frontend/
    src/
      components/      # React UI components (dashboard, scanner, policies, alerts, etc.)
      hooks/           # Custom React hooks (WebSocket)
      services/        # API client
      types/           # TypeScript type definitions
  tests/
    detection/         # Detection engine unit tests
    api/               # API endpoint tests
    services/          # Service layer tests
    integration/       # End-to-end workflow tests
  examples/            # Integration scripts (Python, curl, Node.js)
```

## Tech Stack

**Backend:** Python 3.11+, FastAPI, SQLAlchemy 2.0 (async), Pydantic v2, Alembic, structlog, Prometheus metrics

**Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Lucide icons, Recharts

**Infrastructure:** Docker, PostgreSQL, Redis, GitHub Actions CI

## License

MIT License -- Copyright (c) 2026 Dean Krotzer

See [LICENSE](LICENSE) for details.
