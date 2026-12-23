# CloudSentinel AI

A demo-safe cloud monitoring and incident response command center built for a Cloud Engineer portfolio.

## Features
- FastAPI API and MongoDB persistence.
- React/TypeScript dashboard, incident queue, security stream, infrastructure inventory, incident assistant and integration settings.
- Deterministic demo telemetry with visible DEMO source labels.
- Optional server-side, read-oriented AWS adapter (disabled by default).
- Terraform reference infrastructure; no automatic apply or remediation.

## Requirements
Python 3.10+, Node.js 20+, and npm. MongoDB is optional: when it is unavailable the backend uses clearly labelled, process-local demo storage. No AWS account, Docker, or paid service is required for demo mode.

## Run locally
1. (Optional) Start MongoDB locally for persistent demo data.
2. Backend:
   ```bash
   cd backend
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   copy .env.example .env  # Windows; use cp on macOS/Linux
   uvicorn server:app --reload --host 0.0.0.0 --port 8001
   ```
3. Frontend in another terminal:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
4. Open http://localhost:3000. API docs: http://localhost:8001/docs.

## Demo mode
Set `MONITORING_MODE=demo` explicitly and `AWS_LIVE_ENABLED=false` (as configured in `.env.example`). Synthetic telemetry is not live AWS data. If MongoDB cannot be reached, the backend reports `persistence_mode: "memory-demo"` through `/api/health` and `/api/integration/status`; edits work for that server process but are lost when it stops.

## Optional AWS mode
Set `MONITORING_MODE=live` and `AWS_LIVE_ENABLED=true` only when you have an authorized AWS account and least-privilege read permissions. LIVE mode requires a reachable MongoDB and a configured server-side AWS credential source; startup fails clearly if either requirement is unavailable. Demo collections are isolated from LIVE collections. Never put AWS keys in frontend variables. The adapter is not a production-grade inventory or security product.

## Terraform
`infrastructure/` is an illustrative reference. Run `terraform fmt -check`, `terraform validate`, and inspect `terraform plan` only after supplying variables and a packaged Lambda. Do not run `terraform apply` as part of this demo.

## Tests
Backend: `cd backend && pytest`. Frontend: `cd frontend && npm run typecheck && npm run build`. E2E scaffold: `cd tests && npm install && npx playwright test`.

## Limitations
No authentication, RBAC, production alerting, autonomous AI, or automatic remediation. Validate and review all recommendations.
