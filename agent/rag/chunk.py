import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
PAGES_FILE = ROOT / "data" / "processed" / "pages.jsonl"
CHUNKS_FILE = ROOT / "data" / "processed" / "chunks.jsonl"

CHUNK_WORDS = 384    # about 512 tokens
OVERLAP_WORDS = 48   # about 64 tokens


def load_pages():
    papers = defaultdict(list)
    with open(PAGES_FILE, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            papers[rec["file"]].append(rec)
    return papers


def chunk_paper(file, pages):
    words = []
    for p in pages:
        for w in p["text"].split():
            words.append((w, p["page"]))

    chunks = []
    step = CHUNK_WORDS - OVERLAP_WORDS
    start = 0
    n = 0
    while start < len(words):
        window = words[start:start + CHUNK_WORDS]
        chunks.append({
            "chunk_id": f"{file.split('_')[0]}_c{n:03d}",
            "paper": pages[0]["paper"],
            "file": file,
            "page_start": window[0][1],
            "page_end": window[-1][1],
            "text": " ".join(w for w, _ in window),
        })
        n += 1
        if start + CHUNK_WORDS >= len(words):
            break
        start += step
    return chunks


def main():
    papers = load_pages()
    all_chunks = []
    for file, pages in papers.items():
        all_chunks.extend(chunk_paper(file, pages))

    with open(CHUNKS_FILE, "w", encoding="utf-8") as out:
        for c in all_chunks:
            out.write(json.dumps(c, ensure_ascii=False) + "\n")

    sizes = [len(c["text"].split()) for c in all_chunks]
    print(f"{len(papers)} papers -> {len(all_chunks)} chunks")
    print(f"words per chunk: min {min(sizes)}, avg {sum(sizes) // len(sizes)}, max {max(sizes)}")
    print(f"written to {CHUNKS_FILE}")


if __name__ == "__main__":
    main()