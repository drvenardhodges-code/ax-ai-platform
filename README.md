# AX — Independent AI Platform

AX is an AI platform built around an independently developed model and training stack. The product interface and model research code live in the same repository but are developed as separate layers.

## Product interface
- Next.js 15 + React 19 + TypeScript
- Tailwind CSS
- Responsive workspace with adaptive theme

## Independent model foundation
The `ax-core/` directory contains the first trainable decoder-only Transformer language-model prototype, byte-level input encoding, configurable model dimensions, a training loop, and smoke tests.

This is an early research foundation, not yet a capable conversational assistant. It starts with random weights and must be trained on appropriately licensed data. No external AI inference provider is connected.

## Local web development
```bash
npm install
npm run dev
```

Open http://localhost:3000.

## Model development
See [ax-core/README.md](ax-core/README.md) for Python setup, data preparation, and a first small training run.

## Important
- Do not commit datasets, model checkpoints, private information, or credentials.
- Training a useful large language model requires substantial compute. The starter configuration is deliberately small for architecture validation.
- Use data only when you have permission to train on it.
