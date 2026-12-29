"""Train AX's decoder-only language model from randomly initialized weights."""

import argparse
import random
from pathlib import Path

import torch
import yaml

from ax_core.model import AXConfig, AXLanguageModel


def encode_bytes(text: str) -> torch.Tensor:
    """Map UTF-8 bytes to token IDs 4..259."""
    return torch.tensor([byte + 4 for byte in text.encode("utf-8")], dtype=torch.long)


def make_batch(data: torch.Tensor, batch_size: int, seq_len: int, device: torch.device):
    if data.numel() < seq_len + 2:
        raise ValueError(f"Training text needs at least {seq_len + 2} bytes")
    starts = torch.randint(0, data.numel() - seq_len - 1, (batch_size,))
    x = torch.stack([data[i : i + seq_len] for i in starts])
    y = torch.stack([data[i + 1 : i + seq_len + 1] for i in starts])
    return x.to(device), y.to(device)


@torch.no_grad()
def estimate_loss(model, data, batch_size, seq_len, device, batches=10):
    if data is None:
        return None
    model.eval()
    losses = []
    for _ in range(batches):
        inputs, targets = make_batch(data, batch_size, seq_len, device)
        _, loss = model(inputs, targets)
        losses.append(float(loss.item()))
    model.train()
    return sum(losses) / len(losses)


def save_checkpoint(path, model, config, step, train_loss, validation_loss):
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "config": config.__dict__,
            "model_state": model.state_dict(),
            "step": step,
            "train_loss": train_loss,
            "validation_loss": validation_loss,
        },
        path,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Train AX Core from scratch")
    parser.add_argument("--config", default="config/model.yaml")
    parser.add_argument("--data", default="data/processed/train.txt")
    parser.add_argument("--validation", default="data/processed/validation.txt")
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--output", default="checkpoints/ax-latest.pt")
    parser.add_argument("--resume", action="store_true", help="Continue from --output")
    args = parser.parse_args()

    if args.steps < 1:
        raise ValueError("--steps must be at least 1")
    config_path, data_path = Path(args.config), Path(args.data)
    if not config_path.exists():
        raise FileNotFoundError(f"Config not found: {config_path}")
    if not data_path.exists():
        raise FileNotFoundError(f"Training text not found: {data_path}")

    settings = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    model_config = AXConfig(**settings["model"])
    training = settings["training"]
    random.seed(training["seed"])
    torch.manual_seed(training["seed"])
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(training["seed"])

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tokens = encode_bytes(data_path.read_text(encoding="utf-8"))
    validation_path = Path(args.validation)
    validation_tokens = (
        encode_bytes(validation_path.read_text(encoding="utf-8"))
        if validation_path.exists()
        else None
    )
    model = AXLanguageModel(model_config).to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=training["learning_rate"],
        weight_decay=training["weight_decay"],
    )

    start_step = 0
    output = Path(args.output)
    if args.resume:
        if not output.exists():
            raise FileNotFoundError(f"Cannot resume; checkpoint not found: {output}")
        checkpoint = torch.load(output, map_location=device, weights_only=True)
        if checkpoint["config"] != model_config.__dict__:
            raise ValueError("Checkpoint model configuration does not match the selected config")
        model.load_state_dict(checkpoint["model_state"])
        start_step = int(checkpoint.get("step", 0))
        print(f"Resuming from step {start_step}; optimizer state restarts.")

    print(f"AX training device: {device}")
    print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")
    print(f"Training bytes: {tokens.numel():,}")
    print(f"Validation: {'available' if validation_tokens is not None else 'not provided'}")

    best_validation = float("inf")
    model.train()
    for step in range(start_step + 1, start_step + args.steps + 1):
        inputs, targets = make_batch(
            tokens, training["batch_size"], model_config.max_seq_len, device
        )
        _, loss = model(inputs, targets)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        log_every = int(training.get("log_every", 10))
        checkpoint_every = int(training.get("checkpoint_every", 100))
        if step == start_step + 1 or step % log_every == 0:
            print(f"step {step:>6} | train loss {loss.item():.4f}")

        if step % checkpoint_every == 0 or step == start_step + args.steps:
            validation_loss = estimate_loss(
                model, validation_tokens, training["batch_size"],
                model_config.max_seq_len, device
            )
            save_checkpoint(output, model, model_config, step, float(loss.item()), validation_loss)
            print(f"Saved latest checkpoint: {output}")
            if validation_loss is not None and validation_loss < best_validation:
                best_validation = validation_loss
                best_path = output.with_name("ax-best.pt")
                save_checkpoint(best_path, model, model_config, step, float(loss.item()), validation_loss)
                print(f"New best validation loss: {validation_loss:.4f} ({best_path})")
            if validation_loss is not None:
                print(f"validation loss: {validation_loss:.4f}")

    print(f"Training complete. Latest checkpoint: {output}")


if __name__ == "__main__":
    main()
