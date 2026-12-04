"""Simple Flask web application for Assignment 7 (Docker containerization)."""

import os
from flask import Flask

app = Flask(__name__)


@app.route("/")
def home() -> str:
    """Return a simple HTML welcome page."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Assignment 7 - Flask in Docker</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; margin: 3rem; background: #0f172a; color: #f8fafc; }
        .card { max-width: 640px; padding: 2rem; border-radius: 12px; background: #1e293b; border: 1px solid #334155; }
        h1 { color: #38bdf8; margin-top: 0; }
        code { background: #0f172a; padding: 0.2rem 0.4rem; border-radius: 4px; color: #a5f3fc; }
    </style>
</head>
<body>
    <div class="card">
        <h1>Flask App Live-Reloaded via Volume Mount!</h1>
        <p>Status: <strong>Debug Mode Active &amp; Updated Without Rebuilding Image</strong></p>
        <p>Assignment 7: Containerized Python Flask Application (Bind Mount Demo).</p>
    </div>
</body>
</html>
"""


@app.route("/health")
def health() -> dict[str, str]:
    """Return container health status."""
    return {"status": "ok"}


if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=5000, debug=debug_mode)
