import json

import pytest

from jun_raw_forensics import cli


@pytest.fixture
def mock_report(tmp_path, monkeypatch):

    source = tmp_path / "sample.ARW"
    source.write_bytes(b"original RAW")

    report = {
        "source": {
            "filename": source.name
        },
        "analyses": {
            "sensor": {
                "status": "PASS",
                "processing_time_seconds": 0.01
            }
        },
        "integrity": {
            "source_unchanged": True
        },
        "summary": {
            "status": "PASS",
            "authenticity_verdict": "NOT_EVALUATED",
            "total_processing_time_seconds": 0.01
        }
    }

    monkeypatch.setattr(
        cli,
        "analyze_raw",
        lambda _: report
    )

    return source, report


def test_help(capsys):

    with pytest.raises(SystemExit) as exc:
        cli.main(["--help"])

    assert exc.value.code == 0
    assert "analyze" in capsys.readouterr().out


def test_version(capsys):

    with pytest.raises(SystemExit) as exc:
        cli.main(["--version"])

    assert exc.value.code == 0
    assert cli.ENGINE_VERSION in capsys.readouterr().out


def test_missing_command():

    with pytest.raises(SystemExit) as exc:
        cli.main([])

    assert exc.value.code == 2


def test_analysis_success(mock_report, capsys):

    source, _ = mock_report

    assert cli.main([
        "analyze", str(source)
    ]) == 0

    assert "Status: PASS" in capsys.readouterr().out


def test_json_output(mock_report, capsys):

    source, report = mock_report

    assert cli.main([
        "analyze", str(source), "--json"
    ]) == 0

    result = json.loads(capsys.readouterr().out)

    assert result == report


def test_report_export(mock_report, tmp_path):

    source, report = mock_report
    output = tmp_path / "report.json"

    assert cli.main([
        "analyze", str(source),
        "--output", str(output)
    ]) == 0

    assert json.loads(output.read_text()) == report


def test_source_overwrite_blocked(mock_report):

    source, _ = mock_report

    original = source.read_bytes()

    assert cli.main([
        "analyze", str(source),
        "--output", str(source)
    ]) == 1

    assert source.read_bytes() == original


def test_existing_report_protected(
    mock_report, tmp_path
):

    source, _ = mock_report
    output = tmp_path / "report.json"

    output.write_text("existing report")

    assert cli.main([
        "analyze", str(source),
        "--output", str(output)
    ]) == 1

    assert output.read_text() == "existing report"


@pytest.mark.parametrize(
    "status,expected",
    [
        ("PASS", 0),
        ("ERROR", 1),
        ("PARTIAL", 3),
        ("INTEGRITY_ERROR", 4)
    ]
)
def test_exit_codes(mock_report, status, expected):

    source, report = mock_report

    report["summary"]["status"] = status

    assert cli.main([
        "analyze", str(source)
    ]) == expected


def test_analysis_exception(
    mock_report, monkeypatch, capsys
):

    source, _ = mock_report

    def fail(_):
        raise RuntimeError("Simulated error")

    monkeypatch.setattr(cli, "analyze_raw", fail)

    assert cli.main([
        "analyze", str(source)
    ]) == 1

    assert "Simulated error" in capsys.readouterr().err


def test_keyboard_interrupt(
    mock_report, monkeypatch
):

    source, _ = mock_report

    def interrupt(_):
        raise KeyboardInterrupt

    monkeypatch.setattr(
        cli, "analyze_raw", interrupt
    )

    assert cli.main([
        "analyze", str(source)
    ]) == 130
