import json

from receiver import receiver
from scripts.build_report import create_report


def test_report_counts_passed_and_failed_tests():
    report = create_report(
        {
            "exitcode": 1,
            "tests": [
                {"nodeid": "a", "outcome": "passed"},
                {
                    "nodeid": "b",
                    "outcome": "failed",
                    "call": {"outcome": "failed", "longrepr": "assert 1 == 2"},
                },
            ],
        },
        {"BUILD_NUMBER": "7"},
    )

    assert report["status"] == "failed"
    assert report["build_number"] == "7"
    assert report["test_counts"] == {"total": 2, "passed": 1, "failed": 1, "skipped": 0}
    assert report["tests"][1]["failure_message"] == "assert 1 == 2"


def test_report_is_failed_when_pytest_never_ran():
    assert create_report({})["status"] == "failed"


def test_receiver_saves_report(tmp_path, monkeypatch):
    monkeypatch.setattr(receiver, "REPORT_DIR", tmp_path)
    report = {"build_number": "7", "status": "passed"}

    response = receiver.app.test_client().post("/report", json=report)

    assert response.status_code == 201
    assert json.loads((tmp_path / "build-7-report.json").read_text()) == report
    assert json.loads((tmp_path / "latest-report.json").read_text()) == report


def test_receiver_rejects_invalid_json(tmp_path, monkeypatch):
    monkeypatch.setattr(receiver, "REPORT_DIR", tmp_path)

    response = receiver.app.test_client().post("/report", data="not-json")

    assert response.status_code == 400
    assert not list(tmp_path.iterdir())
