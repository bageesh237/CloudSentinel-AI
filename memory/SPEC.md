# CloudSentinel AI — Living Specification

## Purpose
A demo-safe cloud monitoring and incident response command center for a Cloud Engineer portfolio.

## Stack
FastAPI + MongoDB (Motor), React + TypeScript + TanStack Query, optional server-only Boto3 adapter, Terraform reference infrastructure.

## Product boundaries
- Demo mode is the default and uses deterministic synthetic telemetry labelled DEMO.
- AWS live mode is opt-in and server-side only; no credentials enter the browser.
- AI Assistant is deterministic incident-grounded guidance, not autonomous AI execution.
- Human approval is mandatory before remediation.
- Terraform is reference infrastructure only. Review `plan`; never auto-apply.
- No authentication, roles, or seeded accounts are included in this demo.

## API
`/api/health`, `/api/dashboard/summary`, `/api/incidents`, `/api/incidents/{id}`, `/api/incidents/{id}/status`, `/api/security/events`, `/api/resources`, `/api/simulate-incident`, `/api/integration/status`.

## Frontend routes
`/`, `/incidents`, `/security`, `/infrastructure`, `/ai-assistant`, `/settings`.

## Safety
Synthetic events are not real compromise evidence. Live adapter is optional and read-only. Remediation actions are advisory.
