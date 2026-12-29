import torch

from ax_core.model import AXConfig, AXLanguageModel


def test_forward_shape_and_loss():
    config = AXConfig(vocab_size=260, max_seq_len=16, d_model=32, n_heads=4, n_layers=2)
    model = AXLanguageModel(config)
    inputs = torch.randint(0, config.vocab_size, (2, 12))
    targets = torch.randint(0, config.vocab_size, (2, 12))
    logits, loss = model(inputs, targets)
    assert logits.shape == (2, 12, config.vocab_size)
    assert loss is not None and torch.isfinite(loss)


def test_generation_adds_tokens():
    config = AXConfig(vocab_size=260, max_seq_len=16, d_model=32, n_heads=4, n_layers=1)
    model = AXLanguageModel(config)
    prompt = torch.randint(0, config.vocab_size, (1, 4))
    generated = model.generate(prompt, max_new_tokens=3)
    assert generated.shape == (1, 7)
