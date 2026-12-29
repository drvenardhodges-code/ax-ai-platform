# AX Core

AX Core is the independent model-training workspace for AX. It is intentionally separate from the Next.js product interface.

## Design goals
- Own model architecture and training code.
- Start with a small decoder-only Transformer and scale through configuration.
- Use a byte-level tokenizer initially, so the first prototype does not depend on a pretrained tokenizer.
- Train only on text that we have permission to use.
- Keep checkpoints, datasets, and secrets out of Git.

## Requirements
- Python 3.11+
- PyTorch 2.2+
- A CPU can run smoke tests and tiny experiments. Meaningful training will require a capable GPU; free notebook GPU availability is limited and not guaranteed.

## Setup
```bash
cd ax-core
python -m venv .venv
# Activate the environment, then install:
pip install -e ".[dev]"
```

## Prepare data
Put a plain-text training file at `data/train.txt`. Do not commit private, copyrighted, personal, or otherwise unauthorized data. A validation file at `data/validation.txt` is optional.

## Run a tiny training experiment
```bash
python -m ax_core.train --config config/model.yaml --data data/train.txt --steps 100
```

The default configuration is a research prototype, not a production assistant. The training script saves checkpoints under `checkpoints/` (ignored by Git).

## Model design
AX starts with a causal language model: token embeddings + positional embeddings + stacked causal Transformer blocks + next-token prediction head. The configuration is the scaling interface; increasing model size also increases memory and compute requirements.

## Current limitations
This is the first trainable foundation, not a finished intelligent assistant. It does not yet have a tokenizer trained on a corpus, instruction tuning, evaluation suite, retrieval, tools, safety testing, or production serving. Those will be developed as separate stages.
