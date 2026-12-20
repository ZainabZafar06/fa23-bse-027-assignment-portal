"""Local report receiver: runs on the host (outside Docker) on port 5001."""
import json
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, request

REPORT_DIR = Path(__file__).resolve().parent.parent / "received_reports"

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024


@app.get("/health")
def health():
    return jsonify(status="ready")


@app.post("/report")
def receive_report():
    report = request.get_json(silent=True)
    if not isinstance(report, dict):
        return jsonify(error="Request body must be a JSON object."), 400

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    text = json.dumps(report, indent=2) + "\n"
    # int() keeps the build number safe to use in a file name.
    try:
        name = f"build-{int(report.get('build_number'))}-report.json"
    except (TypeError, ValueError):
        name = f"report-{datetime.now():%Y%m%d-%H%M%S}.json"
    (REPORT_DIR / name).write_text(text, encoding="utf-8")
    (REPORT_DIR / "latest-report.json").write_text(text, encoding="utf-8")

    counts = report.get("test_counts") or {}
    print(
        f"[{datetime.now():%Y-%m-%d %H:%M:%S}] REPORT RECEIVED "
        f"job={report.get('job_name')} build=#{report.get('build_number')} "
        f"status={report.get('status')} passed={counts.get('passed')} "
        f"failed={counts.get('failed')} -> {name}",
        flush=True,
    )
    return jsonify(status="saved", file=name), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
