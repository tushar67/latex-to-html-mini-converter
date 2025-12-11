import json
import os
import re
import shutil
from pathlib import Path

import yaml


def load_config(path: str):
    return yaml.safe_load(Path(path).read_text())

def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)

# simple tokenization (whitespace + basic punctuation removal)
def tokenize(text):
    text = re.sub(r'[\W_]+', ' ', text)
    tokens = [t.lower() for t in text.split() if t.strip()]
    return tokens

# naive sentence splitter for chunking
def split_sentences(text):
    import re
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p.strip() for p in parts if p.strip()]

# copy image referenced (tex_path is Path to tex root)
def copy_image(image_path, dest_dir, tex_base):
    src = Path(tex_base) / image_path
    if not src.exists():
        # try relative path
        src = Path(image_path)
    if not src.exists():
        return None
    ensure_dir(dest_dir)
    dst = Path(dest_dir) / src.name
    shutil.copy(src, dst)
    return dst.name

def save_json(path, data):
    ensure_dir(Path(path).parent)
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False))
