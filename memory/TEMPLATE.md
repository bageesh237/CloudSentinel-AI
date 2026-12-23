# Development Context Capsule

- Project: CloudSentinel AI.
- Frontend: React + TypeScript + Vite, port 3000, API proxy to backend port 8001.
- Backend: FastAPI, port 8001, MongoDB through Motor.
- Start backend from `backend/` with `uvicorn server:app --host 0.0.0.0 --port 8001`.
- Start frontend from `frontend/` with `npm install && npm run dev`.
- API routes are mounted under `/api`.
- Keep demo mode functional without AWS credentials.
- Keep AWS credentials server-side; live adapter must be opt-in.
- Do not auto-run Terraform apply or perform automatic remediation.
- TypeScript strict mode; maintain backend Pydantic and frontend TypeScript schema parity.
- Failed API requests should show a useful partial page rather than a blank screen.
- Check `npm run typecheck`, `npm run build`, and backend tests before calling a change verified.
- Original Emergent environment capsule was summarized from conversation; this recovery copy is reconstructed.
