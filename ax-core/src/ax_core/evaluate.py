"""Evaluate a trained AX checkpoint using held-out text."""

import argparse
from pathlib import Path

import torch

from ax_core.model import AXConfig, AXLanguageModel
from ax_core.train import encode_bytes, make_batch


@torch.no_grad()
def evaluate(model, tokens, batch_size: int, seq_len: int, batches: int, device):
    model.eval()
    losses = []
    for _ in range(batches):
        inputs, targets = make_batch(tokens, batch_size, seq_len, device)
        _, loss = model(inputs, targets)
        losses.append(float(loss.item()))
    return sum(losses) / len(losses)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", default="checkpoints/ax-latest.pt")
    parser.add_argument("--data", default="data/processed/validation.txt")
    parser.add_argument("--batches", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=8)
    args = parser.parse_args()

    checkpoint_path = Path(args.checkpoint)
    data_path = Path(args.data)
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")
    if not data_path.exists():
        raise FileNotFoundError(f"Validation file not found: {data_path}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=True)
    config = AXConfig(**checkpoint["config"])
    model = AXLanguageModel(config).to(device)
    model.load_state_dict(checkpoint["model_state"])
    tokens = encode_bytes(data_path.read_text(encoding="utf-8"))

    mean_loss = evaluate(
        model, tokens, args.batch_size, config.max_seq_len, args.batches, device
    )
    perplexity = torch.exp(torch.tensor(mean_loss)).item()
    print(f"Validation loss: {mean_loss:.4f}")
    print(f"Validation perplexity: {perplexity:.2f}")


if __name__ == "__main__":
    main()
