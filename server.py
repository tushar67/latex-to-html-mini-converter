import json
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from src.utils import tokenize

app = Flask(__name__, static_folder=None)

BASE = Path(__file__).parent
BUILD_DIR = BASE / "output"
SITE_DIR = BUILD_DIR / "site"


# -------------------------
# Serve the generated site
# -------------------------
@app.route('/')
def serve_index():
    return send_from_directory(SITE_DIR, "index.html")


@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory(SITE_DIR, path)


# -------------------------
# Return index.json (keyword index)
# -------------------------
@app.route('/api/index')
def api_index():
    idx = json.loads((BUILD_DIR / "index.json").read_text())
    return jsonify(idx)


# -------------------------
# Return raw RAG chunks (no embeddings)
# -------------------------
@app.route('/api/rag')
def api_rag():
    rag = json.loads((BUILD_DIR / "rag_chunks.json").read_text())
    return jsonify(rag)


# -------------------------
# Simple keyword search
# -------------------------
@app.route('/api/search')
def api_search():
    query = request.args.get("q", "").strip().lower()
    if not query:
        return jsonify([])

    idx = json.loads((BUILD_DIR / "index.json").read_text())
    terms = tokenize(query)

    scores = {}
    for t in terms:
        postings = idx["inverted"].get(t, [])
        for p in postings:
            doc_id = p["doc"]
            scores[doc_id] = scores.get(doc_id, 0) + p["count"]

    ranked = sorted(scores.items(), key=lambda x: -x[1])
    docs = idx["docs"]

    results = [{
        "score": score,
        "doc": docs[doc_id]
    } for doc_id, score in ranked]

    return jsonify(results[:20])


if __name__ == "__main__":
    print("\n🔵 Starting Flask server at http://127.0.0.1:5000\n")
    app.run(debug=True)
