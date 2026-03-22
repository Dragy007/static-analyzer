"""
Flask web UI for the static analyzer (STEP 7).

Run from the `static-analyzer` directory:

  python webapp.py

Or:

  flask --app webapp run

Then open http://127.0.0.1:5000
"""

from __future__ import annotations

import sys
from pathlib import Path

from flask import Flask, render_template, request

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from pipeline import analyze_source
from reporter.report import format_report

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 512 * 1024  # 512 KiB max paste


@app.route("/", methods=["GET", "POST"])
def index():
    source = ""
    analyzed = False
    report_text = ""
    issue_count = 0

    if request.method == "POST":
        source = request.form.get("source", "")
        analyzed = True
        issues = analyze_source(source)
        issue_count = len(issues)
        report_text = format_report(issues, title="Analysis report", source_hint="<web>")

    return render_template(
        "index.html",
        source=source,
        analyzed=analyzed,
        report_text=report_text,
        issue_count=issue_count,
    )


def main() -> None:
    app.run(host="127.0.0.1", port=5000, debug=False)


if __name__ == "__main__":
    main()
