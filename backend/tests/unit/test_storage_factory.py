from unittest.mock import MagicMock

import pytest
from botocore.exceptions import ClientError

from backend.modules.core.config import Settings
from backend.modules.storage import BaseStorage, S3Storage, StorageKeyBuilder, create_storage


def test_create_storage_returns_s3_storage() -> None:
    settings = Settings(
        _env_file=None,
        storage_provider="s3",
        aws_s3_bucket="examforces-test",
    )
    mock_client = MagicMock()
    storage = S3Storage(settings, client=mock_client)
    assert storage.provider_name == "s3"

    key = storage.upload("/gate/da/2025/paper.pdf", b"pdf-bytes", content_type="application/pdf")
    assert key == "gate/da/2025/paper.pdf"
    mock_client.put_object.assert_called_once()

    mock_client.get_object.return_value = {"Body": MagicMock(read=lambda: b"hello")}
    assert storage.get("gate/da/2025/paper.pdf") == b"hello"

    assert storage.exists("gate/da/2025/paper.pdf") is True
    mock_client.head_object.side_effect = ClientError(
        {"Error": {"Code": "404", "Message": "Not Found"}},
        "HeadObject",
    )
    assert storage.exists("gate/da/2025/missing.pdf") is False

    storage.delete("gate/da/2025/paper.pdf")
    mock_client.delete_object.assert_called_once()

    mock_client.generate_presigned_url.return_value = "https://example.com/signed"
    assert storage.get_url("gate/da/2025/paper.pdf") == "https://example.com/signed"


def test_s3_storage_requires_bucket() -> None:
    settings = Settings(_env_file=None, storage_provider="s3", aws_s3_bucket="")
    with pytest.raises(ValueError, match="AWS_S3_BUCKET"):
        create_storage(settings)


def test_generate_key_is_deterministic_with_hash_prefix() -> None:
    key1 = BaseStorage.generate_key("gate/da/2025", "figures", "q46-fig1.png")
    key2 = BaseStorage.generate_key("/gate/da/2025/", "/figures/", "q46-fig1.png")
    assert key1 == key2
    parent, filename = key1.rsplit("/", 1)
    assert parent == "gate/da/2025/figures"
    prefix, rest = filename.split("-", 1)
    assert len(prefix) == 4
    assert all(ch in "0123456789abcdef" for ch in prefix)
    assert rest == "q46-fig1.png"

    with pytest.raises(ValueError, match="must not be empty"):
        BaseStorage.generate_key("", "///")


def test_storage_key_builder_paths() -> None:
    paper_key = StorageKeyBuilder.paper_pdf("GATE", "DA", 2025)
    assert paper_key.startswith("gate/da/2025/") and paper_key.endswith("-paper.pdf")

    set_key = StorageKeyBuilder.answer_key_pdf("GATE", "CSE", 2024, set_no=2)
    assert set_key.startswith("gate/cse/2024/set-2/") and set_key.endswith("-answer_key.pdf")

    crop_key = StorageKeyBuilder.question_crop("GATE", "DA", 2025, 7)
    assert crop_key.startswith("gate/da/2025/crops/") and crop_key.endswith("-q07.png")

    fig_key = StorageKeyBuilder.question_figure("CAT", "VARC", 2025, 12, 1)
    assert fig_key.startswith("cat/varc/2025/figures/") and fig_key.endswith("-q12-fig1.png")
