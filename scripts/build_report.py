"""Turn pytest's JSON output into the report that is archived and sent.

Uses only the standard library, so it still works if installing the project
dependencies failed.
"""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path


def create_report(pytest_data, env=None):
    env = env or {}
    counts = {"total": 0, "passed": 0, "failed": 0, "skipped": 0}
    tests = []
    for test in pytest_data.get("tests", []):
        outcome = test.get("outcome", "unknown")
        counts["total"] += 1
        counts[outcome if outcome in ("passed", "skipped") else "failed"] += 1
        message = None
        for phase in ("setup", "call", "teardown"):
            if test.get(phase, {}).get("outcome") == "failed":
                message = str(test[phase].get("longrepr"))
                break
        tests.append(
            {
                "name": test.get("nodeid", "unknown"),
                "result": outcome,
                "failure_message": message,
            }
        )

    exit_code = pytest_data.get("exitcode")
    return {
        "student_name": "Zainab Zafar",
        "registration_number": "FA23-BSE-027",
        "job_name": env.get("JOB_NAME", "local"),
        "build_number": env.get("BUILD_NUMBER", "local"),
        "build_url": env.get("BUILD_URL"),
        "agent_name": env.get("NODE_NAME", "local"),
        "commit_sha": env.get("GIT_COMMIT", "unknown"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        # No exit code means that pytest never ran: that is a failure too.
        "status": "passed" if exit_code == 0 and not counts["failed"] else "failed",
        "pytest_exit_code": exit_code,
        "test_counts": counts,
        "tests": tests,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="reports/pytest-report.json")
    parser.add_argument("--output", default="reports/test-report.json")
    args = parser.parse_args()

    source = Path(args.input)
    data = json.loads(source.read_text(encoding="utf-8")) if source.exists() else {}
    report = create_report(data, os.environ)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Report: {report['status']} {report['test_counts']} -> {output}")


if __name__ == "__main__":
    main()
