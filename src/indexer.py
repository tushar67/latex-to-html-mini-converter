import json
import re
from pathlib import Path

from .utils import load_config, save_json, tokenize

CONFIG_PATH = Path(__file__).parent / "config.yaml"

def build_index():
    config = load_config(CONFIG_PATH)
    build_dir = Path(__file__).parent.joinpath(config['output']['build_dir']).resolve()
    intermediate_path = build_dir / "intermediate.json"
    if not intermediate_path.exists():
        raise FileNotFoundError("Run convert.py first (intermediate.json missing).")
    intermediate = json.loads(intermediate_path.read_text(encoding='utf-8'))
    pieces = intermediate.get('pieces', [])
    inverted = {}  # token -> list of (piece_idx, count)
    docs = []
    for i, p in enumerate(pieces):
        text = ''
        if p['type'] in ('paragraph', 'display_math', 'section', 'subsection'):
            text = p.get('content') or p.get('title','')
        # small cleanup
        text = re.sub(r'\\[A-Za-z]+\{[^}]*\}', '', text)  # remove commands
        tokens = tokenize(text)
        docs.append({'id': i, 'type': p['type'], 'text': text})
        freq = {}
        for t in tokens:
            freq[t] = freq.get(t, 0) + 1
        for t, c in freq.items():
            inverted.setdefault(t, []).append({'doc': i, 'count': c})
    index = {'inverted': inverted, 'docs': docs}
    save_json(str(build_dir / "index.json"), index)
    print("Index built at", str(build_dir / "index.json"))
    return index

if __name__ == "__main__":
    build_index()
