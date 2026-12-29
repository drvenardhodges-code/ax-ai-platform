"""Dataset preparation utilities for AX's byte-level language model."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


def normalize_text(text: str) -> str:
    """Normalize whitespace while preserving paragraph boundaries."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\x00", "")
    text = re.sub(r"[\t\f\v ]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def collect_documents(source: Path) -> list[tuple[str, str]]:
    """Read .txt files from a file or directory in stable path order."""
    paths = [source] if source.is_file() else sorted(source.rglob("*.txt"))
    documents: list[tuple[str, str]] = []
    for path in paths:
        if path.suffix.lower() != ".txt":
            continue
        try:
            raw = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            print(f"Skipping non-UTF-8 file: {path}")
            continue
        cleaned = normalize_text(raw)
        if cleaned:
            documents.append((str(path), cleaned))
    return documents


def prepare_dataset(source: Path, output: Path, validation_fraction: float = 0.05) -> dict:
    if not 0.0 <= validation_fraction < 0.5:
        raise ValueError("validation_fraction must be between 0 and 0.5")
    if not source.exists():
        raise FileNotFoundError(f"Source not found: {source}")

    documents = collect_documents(source)
    if not documents:
        raise ValueError("No usable UTF-8 .txt documents were found")

    # Stable hash split prevents the same document appearing in both sets.
    train_docs: list[str] = []
    validation_docs: list[str] = []
    for path, content in documents:
        digest = hashlib.sha256(path.encode("utf-8")).digest()
        fraction = int.from_bytes(digest[:8], "big") / (2**64)
        if validation_fraction and fraction < validation_fraction:
            validation_docs.append(content)
        else:
            train_docs.append(content)

    # Keep at least one training document and, when possible, one validation
    # document so small curated corpora still produce a useful validation split.
    if not train_docs and validation_docs:
        train_docs.append(validation_docs.pop())
    if validation_fraction and len(documents) >= 2 and not validation_docs:
        validation_docs.append(train_docs.pop())

    output.mkdir(parents=True, exist_ok=True)
    train_text = "\n\n".join(train_docs) + "\n"
    validation_text = "\n\n".join(validation_docs) + ("\n" if validation_docs else "")
    (output / "train.txt").write_text(train_text, encoding="utf-8")
    if validation_docs:
        (output / "validation.txt").write_text(validation_text, encoding="utf-8")
    elif (output / "validation.txt").exists():
        (output / "validation.txt").unlink()

    manifest = {
        "source_documents": len(documents),
        "training_documents": len(train_docs),
        "validation_documents": len(validation_docs),
        "training_bytes": len(train_text.encode("utf-8")),
        "validation_bytes": len(validation_text.encode("utf-8")),
        "validation_fraction_requested": validation_fraction,
        "note": "Use only material you have permission to use for model training.",
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare clean AX text datasets")
    parser.add_argument("--source", required=True, help="A .txt file or directory of .txt files")
    parser.add_argument("--output", default="data/processed")
    parser.add_argument("--validation-fraction", type=float, default=0.05)
    args = parser.parse_args()
    manifest = prepare_dataset(
        Path(args.source), Path(args.output), args.validation_fraction
    )
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
