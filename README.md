# LaTeX to HTML Mini Converter

A prototype pipeline that demonstrates:
- LaTeX parsing and structure extraction
- HTML documentation generation with MathJax rendering
- Image extraction and inclusion
- Inverted search index generation (index.json)
- RAG-ready chunk export (rag_chunks.json)
- Simple modular architecture & config-driven

## Quick start

1. Create the folder structure as described and place files accordingly.
2. Install Python 
3. Place a sample image at `sample/images/example.png`.
4. Run the full build:
This will produce:
- `output/intermediate.json`
- `output/index.json`
- `output/rag_chunks.json`
- `output/site/index.html` (+ images + css)

Open `output/site/index.html` in your browser.
