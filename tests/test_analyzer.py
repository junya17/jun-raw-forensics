import json
import hashlib

import pytest

from engine import analyzer


@pytest.fixture
def mock_source(
    tmp_path,
    monkeypatch,
    raw_data
):
    path = tmp_path / "sample.ARW"

    content = b"mock RAW source"

    path.write_bytes(content)

    digest = hashlib.sha256(
        content
    ).hexdigest()

    raw_data["metadata"]["sha256"] = digest

    raw_data["metadata"]["filename"] = path.name

    monkeypatch.setattr(
        analyzer,
        "load_raw",
        lambda _: raw_data
    )

    return path


def failing_module(raw_data):

    raise RuntimeError("Simulated failure")


def test_integrated_success(mock_source):

    report = analyzer.analyze_raw(
        mock_source
    )

    assert report["summary"]["status"] == "PASS"

    assert report["summary"]["passed_modules"] == 7

    assert report["summary"]["failed_modules"] == 0


def test_integrated_json(mock_source):

    report = analyzer.analyze_raw(
        mock_source
    )

    json.dumps(
        report,
        allow_nan=False
    )


def test_partial_failure(
    mock_source,
    monkeypatch
):
    monkeypatch.setitem(
        analyzer.ANALYZERS,
        "noise",
        failing_module
    )

    report = analyzer.analyze_raw(
        mock_source
    )

    assert report["summary"]["status"] == "PARTIAL"

    assert report["summary"]["passed_modules"] == 6

    assert report["summary"]["failed_modules"] == 1

    assert (
        report["analyses"]["noise"]["status"]
        == "ERROR"
    )

    assert (
        report["analyses"]["residual"]["status"]
        == "PASS"
    )


def test_all_modules_fail(
    mock_source,
    monkeypatch
):
    for name in analyzer.ANALYZERS:

        monkeypatch.setitem(
            analyzer.ANALYZERS,
            name,
            failing_module
        )

    report = analyzer.analyze_raw(
        mock_source
    )

    assert report["summary"]["status"] == "ERROR"

    assert report["summary"]["failed_modules"] == 7


def test_nonfinite_result(
    mock_source,
    monkeypatch
):
    monkeypatch.setitem(
        analyzer.ANALYZERS,
        "noise",
        lambda _: {"value": float("nan")}
    )

    report = analyzer.analyze_raw(
        mock_source
    )

    assert report["summary"]["status"] == "PARTIAL"

    assert (
        report["analyses"]["noise"]["status"]
        == "ERROR"
    )


def test_integrity_success(mock_source):

    report = analyzer.analyze_raw(
        mock_source
    )

    assert report["integrity"]["source_unchanged"]

    assert report["integrity"]["sensor_read_only"]


def test_integrity_failure(
    mock_source,
    monkeypatch
):
    def modified_source(raw_data):

        mock_source.write_bytes(
            b"modified source"
        )

        return {"simulated": True}

    monkeypatch.setitem(
        analyzer.ANALYZERS,
        "noise",
        modified_source
    )

    report = analyzer.analyze_raw(
        mock_source
    )

    assert not report["integrity"]["source_unchanged"]

    assert (
        report["summary"]["status"]
        == "INTEGRITY_ERROR"
    )


def test_missing_source_after_analysis(
    mock_source,
    monkeypatch
):
    def removed_source(raw_data):

        mock_source.unlink()

        return {"simulated": True}

    monkeypatch.setitem(
        analyzer.ANALYZERS,
        "noise",
        removed_source
    )

    report = analyzer.analyze_raw(
        mock_source
    )

    assert (
        report["summary"]["status"]
        == "INTEGRITY_ERROR"
    )

    assert report["integrity"]["final_sha256"] is None

    assert report["integrity"]["error"] is not None


def test_no_authenticity_claim(mock_source):

    report = analyzer.analyze_raw(
        mock_source
    )

    assert (
        report["summary"]["authenticity_verdict"]
        == "NOT_EVALUATED"
    )


def test_load_only_once(
    mock_source,
    monkeypatch,
    raw_data
):
    calls = []

    def tracked_loader(path):

        calls.append(path)

        return raw_data

    monkeypatch.setattr(
        analyzer,
        "load_raw",
        tracked_loader
    )

    analyzer.analyze_raw(mock_source)

    assert len(calls) == 1
