# AX — Independent AI Platform

AX is a public AI platform built around an independently developed model and training stack. The product interface, private API service, and model research code are separate layers in this repository.

## Repository structure

- `app/` — Next.js web workspace
- `backend/` — FastAPI gateway for authenticated API and model inference requests
- `ax-core/` — AX's own Transformer architecture, data preparation, training and evaluation code

## Web application

- Next.js 15 + React 19 + TypeScript
- Tailwind CSS
- Responsive workspace with adaptive theme

Run locally:

```bash
npm install
npm run dev
```

Open http://localhost:3000.

## AX Core

See [ax-core/README.md](ax-core/README.md) for Python setup, dataset preparation, training and evaluation. AX Core begins with a small decoder-only Transformer using byte-level tokens and random initial weights.

## Backend

See [backend/README.md](backend/README.md) for the FastAPI setup, health/readiness endpoints, protected model API, and deployment notes.

The backend is deliberately separate from the web app. Its API key must remain server-side and must never be exposed in browser code. Before public production launch, add Supabase JWT verification, shared rate limiting, per-user quotas, abuse monitoring, and a server-side web-to-API proxy.

## Current status

The website is a frontend foundation. The AX Core architecture and initial training/data pipeline have been added. The FastAPI gateway is scaffolded but is not deployed or connected to the website. No trained, capable conversational model is available yet.

## Security and data

- Never commit API keys, credentials, datasets, or model checkpoints.
- Train only on material you created, public-domain material, or data whose licence permits model training.
- Do not enable experimental inference until a checkpoint has been trained and evaluated.
- Training and inference need separate compute planning; do not run model training inside the web frontend deployment.
