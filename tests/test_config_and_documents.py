from unittest.mock import patch

import pytest

from utils.config_loader import load_config
from utils.save_to_document import save_document


def test_load_config_reads_yaml_file(tmp_path):
    config_file = tmp_path / "config.yaml"
    config_file.write_text("llm:\n  provider: groq\n", encoding="utf-8")

    assert load_config(str(config_file)) == {"llm": {"provider": "groq"}}


def test_load_config_raises_for_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_config(str(tmp_path / "missing.yaml"))


def test_save_document_creates_nested_directory_and_utf8_markdown(tmp_path):
    output_dir = tmp_path / "nested" / "output"

    saved_path = save_document("Visit Pune — enjoy the trip!", str(output_dir))

    assert saved_path is not None
    saved_file = output_dir / saved_path.split("/")[-1]
    assert saved_file.exists()
    assert "Visit Pune — enjoy the trip!" in saved_file.read_text(encoding="utf-8")


def test_save_document_returns_none_if_write_fails(tmp_path):
    with patch("builtins.open", side_effect=OSError("disk full")):
        assert save_document("plan", str(tmp_path / "output")) is None
