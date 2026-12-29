from pathlib import Path

from ax_core.data import normalize_text, prepare_dataset


def test_normalize_text():
    assert normalize_text("  hello\tworld  \n\n\n next  ") == "hello world\n\nnext"


def test_prepare_dataset(tmp_path: Path):
    source = tmp_path / "source"
    source.mkdir()
    (source / "one.txt").write_text("First training document.", encoding="utf-8")
    (source / "two.txt").write_text("Second training document.", encoding="utf-8")
    output = tmp_path / "processed"

    manifest = prepare_dataset(source, output, validation_fraction=0.0)

    assert manifest["source_documents"] == 2
    assert manifest["training_documents"] == 2
    assert (output / "train.txt").exists()
    assert "First training document." in (output / "train.txt").read_text(encoding="utf-8")
