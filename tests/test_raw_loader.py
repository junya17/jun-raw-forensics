import hashlib

import pytest

from engine import raw_loader


def test_sha256(tmp_path):

    path = tmp_path / "sample.bin"

    content = b"RAW forensic integrity test"

    path.write_bytes(content)

    expected = hashlib.sha256(
        content
    ).hexdigest()

    assert raw_loader.sha256_file(
        path
    ) == expected


def test_missing_file(tmp_path):

    path = tmp_path / "missing.ARW"

    with pytest.raises(FileNotFoundError):

        raw_loader.load_raw(path)


def test_directory_input(tmp_path):

    with pytest.raises(FileNotFoundError):

        raw_loader.load_raw(tmp_path)


def test_empty_file(tmp_path):

    path = tmp_path / "empty.ARW"

    path.touch()

    with pytest.raises(
        ValueError,
        match="Invalid RAW file size"
    ):

        raw_loader.load_raw(path)


def test_oversized_file(tmp_path, monkeypatch):

    monkeypatch.setattr(
        raw_loader,
        "MAX_FILE_SIZE",
        1024
    )

    path = tmp_path / "oversized.ARW"

    path.write_bytes(b"\x00" * 1025)

    with pytest.raises(
        ValueError,
        match="Invalid RAW file size"
    ):

        raw_loader.load_raw(path)


def test_invalid_raw_file(tmp_path):

    path = tmp_path / "invalid.ARW"

    content = b"This is not a RAW image."

    path.write_bytes(content)

    with pytest.raises(
        raw_loader.rawpy.LibRawError
    ):

        raw_loader.load_raw(path)

    assert path.read_bytes() == content


def test_truncated_raw_header(tmp_path):

    path = tmp_path / "truncated.ARW"

    content = b"II\x2a\x00"

    path.write_bytes(content)

    with pytest.raises(
        raw_loader.rawpy.LibRawError
    ):

        raw_loader.load_raw(path)

    assert path.read_bytes() == content


def test_hash_detects_change(tmp_path):

    path = tmp_path / "sample.bin"

    path.write_bytes(b"original")

    before = raw_loader.sha256_file(path)

    path.write_bytes(b"modified")

    after = raw_loader.sha256_file(path)

    assert before != after
