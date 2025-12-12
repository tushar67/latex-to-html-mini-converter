import json
from pathlib import Path

import pdfkit
from flask import Flask, Response, abort, jsonify, request, send_from_directory

app = Flask(__name__, static_folder=None)

# MkDocs output directory
SITE_DIR = Path(__file__).parent / "site"


# ------------------------------------------------------------
# Serve MkDocs static site (HTML, CSS, JS)
# ------------------------------------------------------------
@app.route("/", defaults={"path": "index.html"})
@app.route("/<path:path>")
def serve_files(path):
    requested = SITE_DIR / path

    # Serve file directly if exists
    if requested.exists() and requested.is_file():
        return send_from_directory(SITE_DIR, path)

    # If directory → serve index.html inside it
    if requested.exists() and requested.is_dir():
        if (requested / "index.html").exists():
            return send_from_directory(requested, "index.html")

    # If path/page → try path/page/index.html
    maybe = SITE_DIR / path / "index.html"
    if maybe.exists():
        return send_from_directory(SITE_DIR / path, "index.html")

    return abort(404, f"Path not found: {path}")


# ------------------------------------------------------------
# PDF EXPORT ROUTE  (wkhtmltopdf)
# ------------------------------------------------------------
@app.route("/api/pdf")
def export_pdf():
    page_url = request.args.get("path", "")

    if not page_url:
        return "Missing ?path=/page/", 400

    # Remove initial slash if present
    if page_url.startswith("/"):
        page_url = page_url[1:]

    # Convert /introduction/ -> site/introduction/index.html
    html_path = SITE_DIR / page_url / "index.html"

    if not html_path.exists():
        return abort(404, f"HTML page not found: {html_path}")

    # Generate PDF from HTML using wkhtmltopdf
    try:
        pdf_bytes = pdfkit.from_file(str(html_path), False)
    except Exception as e:
        return f"PDF generation error: {e}", 500

    filename = html_path.parent.name + ".pdf"

    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# ------------------------------------------------------------
# Start server
# ------------------------------------------------------------
if __name__ == "__main__":
    print("\n🔵 Flask server running at http://127.0.0.1:5000")
    print("📄 PDF export available via: /api/pdf?path=/page/")
    app.run(debug=True)
