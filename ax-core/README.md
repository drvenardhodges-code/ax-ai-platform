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
Put source text files in a local folder such as `my-text-corpus/`. Use only material that you created, that is public domain, or whose licence explicitly permits model training.

```bash
python -m ax_core.data --source my-text-corpus --output data/processed
```

This creates `train.txt`, an optional `validation.txt`, and a `manifest.json` with basic counts. Dataset files are intentionally ignored by Git.

## Run a tiny training experiment
```bash
python -m ax_core.train --config config/model.yaml --data data/processed/train.txt --validation data/processed/validation.txt --steps 100
```

The default configuration is a research prototype, not a production assistant. The script saves `checkpoints/ax-latest.pt` and, when validation data is available, the best observed checkpoint as `checkpoints/ax-best.pt`. Both are ignored by Git. Validation loss is estimated on random batches; use the separate evaluation command for a more stable evaluation run.\n\nContinue training from the latest checkpoint with:\n\n```bash\npython -m ax_core.train --config config/model.yaml --data data/processed/train.txt --validation data/processed/validation.txt --steps 100 --resume\n```\n\n`--steps` is the number of additional steps when resuming. The current resume implementation restores model weights but restarts the optimizer state.

## Evaluate a checkpoint
If the preparation step created a validation file:

```bash
python -m ax_core.evaluate --checkpoint checkpoints/ax-latest.pt --data data/processed/validation.txt
```

Validation loss and perplexity help track whether training is improving. They do not, by themselves, prove that a model is useful or safe.

## Model design
AX starts with a causal language model: token embeddings + positional embeddings + stacked causal Transformer blocks + next-token prediction head. The configuration is the scaling interface; increasing model size also increases memory and compute requirements.

## Current limitations
This is the first trainable foundation, not a finished intelligent assistant. It does not yet have a tokenizer trained on a corpus, instruction tuning, robust evaluation suite, retrieval, tools, safety testing, or production serving. Those will be developed as separate stages.


## First free training run (Google Colab)

A starter corpus of original AX-authored educational text is in `data/seed/`. It covers general reasoning, mathematics, basic science, programming, and writing. This is deliberately small and is only for verifying the training pipeline; it is not enough to produce a capable assistant.

Open the notebook in Google Colab:

[AX First Training Run](https://colab.research.google.com/github/drvenardhodges-code/ax-ai-platform/blob/main/ax-core/notebooks/AX_First_Training_Run.ipynb)

In Colab, choose **Runtime → Change runtime type → GPU** if a free GPU is offered, then run the cells from top to bottom. Free GPU access is not guaranteed. The notebook trains 500 steps and downloads the latest and best checkpoints to your device.

Do not commit checkpoints or private datasets to GitHub. Keep a record of each dataset's origin and licence. A successful starter run validates the pipeline only; it does not make AX production-ready.
