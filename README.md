# LaTeX to HTML Mini Converter (Extreme Edition)

A prototype pipeline that demonstrates:
- LaTeX parsing and structure extraction
- HTML documentation generation with MathJax rendering
- Image extraction and inclusion
- Inverted search index generation (index.json)
- RAG-ready chunk export (rag_chunks.json)
- Simple modular architecture & config-driven

## Quick start

1. Create the folder structure as described and place files accordingly.
2. Install Python deps (optional):
3. Place a sample image at `sample/images/example.png`.
4. Run the full build:
This will produce:
- `output/intermediate.json`
- `output/index.json`
- `output/rag_chunks.json`
- `output/site/index.html` (+ images + css)

Open `output/site/index.html` in your browser.

## What to show CERN
- Link to GitHub repo with this project
- `output/site/index.html` demo
- `output/rag_chunks.json` (RAG-ready, chunked text)
- `output/index.json` (search index)
- short README describing how the pipeline scales to multi-file LaTeX projects

## Next steps (suggested)
- Integrate with a static-site generator (Hugo) or build multi-page outputs
- Add a small REST API to serve index + RAG chunks
- Hook RAG chunks to an embeddings pipeline (OpenAI, HuggingFace) to build semantic search
- Add unit tests and CI workflow
