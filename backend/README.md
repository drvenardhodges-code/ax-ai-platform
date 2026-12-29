# AX Backend

FastAPI service that provides a protected API boundary between the AX web application and AX's own model engine.

## Local setup

```bash
cd backend
python -m venv .venv
# Activate the environment
pip install -e ".[dev]"
cp .env.example .env
```

Set a long random `AX_API_KEY` in your local environment. Do not commit the real value.

Run the API:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Health: `GET /healthz`
- Readiness: `GET /readyz`
- Model list: `GET /v1/models` (Bearer key required)
- Chat: `POST /v1/chat/completions` (Bearer key required)

## Model integration

The backend only loads AX Core when `AX_ENABLE_EXPERIMENTAL_MODEL=true` and a valid checkpoint exists at `AX_CHECKPOINT_PATH`. Keep this disabled until a checkpoint has been trained and tested. The first model is a byte-level experimental language model, not yet a capable assistant; its output may be incoherent.

## Security and deployment notes

- Keep `AX_API_KEY` server-side. Never put it in browser JavaScript or a public `NEXT_PUBLIC_*` variable.
- The web application should call this API through a server-side route that authenticates the user, checks quotas, and forwards requests with the server-held key.
- CORS defaults to localhost and must be set to exact production origins.
- The included in-memory request guard is only a local/single-process safety net. Before public multi-instance deployment, replace it with shared rate limiting (for example Redis) and add Supabase JWT verification, per-user quotas, abuse monitoring, and request logging with personal data minimised.
- Health endpoints do not expose secrets or local file paths.
- Do not expose the model service directly to the public internet.

## Deployment

Deploy this folder as a separate Python service only after configuring environment variables and a persistent, secure location for model checkpoints. Do not use a short-lived serverless function to train the model. Training and inference have different compute requirements; training should run as a controlled job, while inference runs on a GPU-capable service when available.
