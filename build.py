#!/usr/bin/env python3
import argparse
from pathlib import Path

import yaml

from src.convert import convert_all
from src.indexer import build_index
from src.rag_exporter import export_rag
from src.utils import ensure_dir, load_config


def main():
    parser = argparse.ArgumentParser(description="Build the LaTeX -> HTML site + index + RAG JSON")
    parser.add_argument('--all', action='store_true', help='Run full pipeline (convert, index, rag)')
    parser.add_argument('--convert', action='store_true', help='Convert LaTeX to HTML / intermediate JSON')
    parser.add_argument('--index', action='store_true', help='Build search index')
    parser.add_argument('--rag', action='store_true', help='Export RAG chunks')
    args = parser.parse_args()

    if not any(vars(args).values()):
        args.all = True

    # ensure build dir exists
    config = load_config('src/config.yaml')
    ensure_dir(Path(__file__).parent.joinpath(config['output']['build_dir']))

    if args.convert or args.all:
        print("Running conversion...")
        intermediate = convert_all()
    if args.index or args.all:
        print("Building index...")
        idx = build_index()
    if args.rag or args.all:
        print("Exporting RAG chunks...")
        chunks = export_rag()

    print("Build complete.")

if __name__ == "__main__":
    main()
