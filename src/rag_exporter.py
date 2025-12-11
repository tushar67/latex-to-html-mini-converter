import json
from pathlib import Path

from .utils import load_config, save_json, split_sentences

CONFIG_PATH = Path(__file__).parent / "config.yaml"

def chunk_text(text, max_words=200):
    # naive chunk by accumulating sentences until word limit
    sents = split_sentences(text)
    chunks = []
    current = []
    current_words = 0
    for s in sents:
        w = len(s.split())
        if current_words + w > max_words and current:
            chunks.append(' '.join(current).strip())
            current = [s]
            current_words = w
        else:
            current.append(s)
            current_words += w
    if current:
        chunks.append(' '.join(current).strip())
    return chunks

def export_rag():
    config = load_config(CONFIG_PATH)
    build_dir = Path(__file__).parent.joinpath(config['output']['build_dir']).resolve()
    intermediate = json.loads((build_dir / "intermediate.json").read_text(encoding='utf-8'))
    pieces = intermediate.get('pieces', [])
    all_chunks = []
    chunk_id = 0
    for i,p in enumerate(pieces):
        if p['type'] in ('paragraph', 'display_math', 'section', 'subsection'):
            text = p.get('content') or p.get('title','')
            txt_chunks = chunk_text(text, max_words=config['options']['chunk_size_words'])
            for c in txt_chunks:
                meta = {'source_piece_index': i, 'type': p['type']}
                all_chunks.append({'id': f"chunk-{chunk_id}", 'text': c, 'meta': meta})
                chunk_id += 1
    # Save rag chunks
    save_json(str(build_dir / "rag_chunks.json"), all_chunks)
    print("RAG chunks written to", str(build_dir / "rag_chunks.json"))
    return all_chunks

if __name__ == "__main__":
    export_rag()
