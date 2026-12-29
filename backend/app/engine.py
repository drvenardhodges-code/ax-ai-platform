"""Adapter between the HTTP API and AX's independently trained model."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import torch

MODEL_ID = "ax-core-experimental"


class ModelEngine:
    def __init__(self) -> None:
        self.model = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        enabled = os.getenv("AX_ENABLE_EXPERIMENTAL_MODEL", "false").lower() == "true"
        checkpoint_path = os.getenv("AX_CHECKPOINT_PATH", "../ax-core/checkpoints/ax-latest.pt")
        if not enabled:
            return

        repo_root = Path(__file__).resolve().parents[2]
        ax_core_src = repo_root / "ax-core" / "src"
        if ax_core_src.exists():
            sys.path.insert(0, str(ax_core_src))

        from ax_core.model import AXConfig, AXLanguageModel

        checkpoint = torch.load(checkpoint_path, map_location=self.device, weights_only=True)
        config = AXConfig(**checkpoint["config"])
        self.model = AXLanguageModel(config).to(self.device)
        self.model.load_state_dict(checkpoint["model_state"])
        self.model.eval()

    @property
    def ready(self) -> bool:
        return self.model is not None

    def generate(self, prompt: str, max_new_tokens: int) -> str:
        if not self.ready:
            raise RuntimeError("AX model checkpoint is not enabled or available")
        encoded = [byte + 4 for byte in prompt.encode("utf-8")]
        input_ids = torch.tensor([encoded], dtype=torch.long, device=self.device)
        with torch.inference_mode():
            generated = self.model.generate(input_ids, max_new_tokens=max_new_tokens)[0]
        output_bytes = []
        for token in generated[len(encoded):].tolist():
            if 4 <= token <= 259:
                output_bytes.append(token - 4)
        return bytes(output_bytes).decode("utf-8", errors="replace").strip()
