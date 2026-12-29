# AX training data

Place local training text in this directory or another folder outside Git, then prepare it with the AX data tool.

## What AX can learn from

Use text that you wrote, public-domain material, or datasets whose licence explicitly permits machine-learning training and redistribution of derived model weights. Keep a record of the source, licence, download date, and any required attribution for every source.

Good first domains for AX include:
- General explanations and educational material.
- Writing, reasoning, and coding examples that you have the right to use.
- Carefully reviewed question-and-answer examples written specifically for AX.

Do not copy private conversations, personal records, copyrighted books or websites without permission, credentials, or sensitive personal information into the corpus.

## Folder layout example

Keep source data local and out of Git:

```text
my-ax-corpus/
  general-knowledge/
    science.txt
    mathematics.txt
  writing/
    examples.txt
  coding/
    python.txt
```

Only UTF-8 `.txt` files are currently ingested. The preparation tool normalizes whitespace and creates a document-level training/validation split.

## Prepare and inspect

From `ax-core/`:

```bash
python -m ax_core.data --source ../my-ax-corpus --output data/processed
cat data/processed/manifest.json
```

Review the source count and byte counts before training. The manifest is a summary, not a licence audit. Keep your source and licence notes separately.

## Important limitation

The first AX model uses byte-level tokens and a small context window. A small corpus is useful for verifying that the training pipeline works, but it will not produce a capable general-purpose assistant. Scale the dataset, tokenizer, context length, model, and evaluation only after a reproducible baseline works.
