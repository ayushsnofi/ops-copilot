import os
from pathlib import Path
import tiktoken

DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"

def main():
    enc = tiktoken.get_encoding("cl100k_base")
    rows = []
    total = 0

    for md in sorted(DOCS_DIR.rglob("*.md")):
        text = md.read_text()
        tokens = len(enc.encode(text))
        total += tokens
        rel = md.relative_to(DOCS_DIR)
        rows.append((str(rel), tokens))

    header = f"{'File':<45} {'Tokens':>8}"
    print(header)
    print("-" * len(header))
    for name, tokens in rows:
        print(f"{name:<45} {tokens:>8}")
    print("-" * len(header))
    print(f"{'TOTAL':<45} {total:>8}")

if __name__ == "__main__":
    main()
