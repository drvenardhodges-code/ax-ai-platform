"""Minimal next-token training loop for the AX language-model prototype."""

import argparse
import random
from pathlib import Path

import torch
import yaml

from ax_core.model import AXConfig, AXLanguageModel


def encode_bytes(text: str) -> torch.Tensor:
    # IDs 4..259 map directly to byte values 0..255.
    return torch.tensor([byte + 4 for byte in text.encode("utf-8")], dtype=torch.long)


def make_batch(data: torch.Tensor, batch_size: int, seq_len: int, device: torch.device):
    if data.numel() < seq_len + 2:
        raise ValueError(f"Training text needs at least {seq_len + 2} bytes")
    starts = torch.randint(0, data.numel() - seq_len - 1, (batch_size,))
    x = torch.stack([data[i : i + seq_len] for i in starts])
    y = torch.stack([data[i + 1 : i + seq_len + 1] for i in starts])
    return x.to(device), y.to(device)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/model.yaml")
    parser.add_argument("--data", default="data/train.txt")
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--output", default="checkpoints/ax-latest.pt")
    args = parser.parse_args()

    config_path = Path(args.config)
    data_path = Path(args.data)
    if not config_path.exists():
        raise FileNotFoundError(f"Config not found: {config_path}")
    if not data_path.exists():
        raise FileNotFoundError(f"Training text not found: {data_path}")

    settings = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    model_config = AXConfig(**settings["model"])
    training = settings["training"]
    random.seed(training["seed"])
    torch.manual_seed(training["seed"])

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tokens = encode_bytes(data_path.read_text(encoding="utf-8"))
    model = AXLanguageModel(model_config).to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=training["learning_rate"],
        weight_decay=training["weight_decay"],
    )

    print(f"AX training device: {device}")
    print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")
    model.train()
    for step in range(1, args.steps + 1):
        inputs, targets = make_batch(
            tokens, training["batch_size"], model_config.max_seq_len, device
        )
        _, loss = model(inputs, targets)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        if step == 1 or step % training["log_every"] == 0:
            print(f"step {step:>6} | loss {loss.item():.4f}")
        if step % training["checkpoint_every"] == 0:
            output = Path(args.output)
            output.parent.mkdir(parents=True, exist_ok=True)
            torch.save(
                {"config": model_config.__dict__, "model_state": model.state_dict(), "step": step},
                output,
            )
            print(f"Saved checkpoint: {output}")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {"config": model_config.__dict__, "model_state": model.state_dict(), "step": args.steps},
        output,
    )
    print(f"Training complete. Checkpoint: {output}")


if __name__ == "__main__":
    main()
