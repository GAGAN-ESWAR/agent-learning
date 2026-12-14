import json
from pathlib import Path

import fitz  # PyMuPDF

ROOT = Path(__file__).parent.parent.parent
PAPERS_DIR = ROOT / "data" / "papers"
OUT_FILE = ROOT / "data" / "processed" / "pages.jsonl"


def load_index():
    text = (PAPERS_DIR / "index.json").read_text(encoding="utf-8")
    return {e["file"]: e for e in json.loads(text)}


def extract_pages(pdf_path):
    pages = []
    with fitz.open(pdf_path) as doc:
        for i, page in enumerate(doc, start=1):
            text = page.get_text().strip()
            if text:
                pages.append({"page": i, "text": text})
    return pages


def main():
    index = load_index()
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    total_pages = 0

    with open(OUT_FILE, "w", encoding="utf-8") as out:
        for pdf in sorted(PAPERS_DIR.glob("*.pdf")):
            title = index.get(pdf.name, {}).get("title", pdf.stem)
            try:
                pages = extract_pages(pdf)
            except Exception as e:
                print(f"skip {pdf.name}: {e}")
                continue
            if not pages:
                print(f"NO TEXT in {pdf.name} (scanned?)")
            for p in pages:
                record = {"paper": title, "file": pdf.name, "page": p["page"], "text": p["text"]}
                out.write(json.dumps(record, ensure_ascii=False) + "\n")
            total_pages += len(pages)
            print(f"{len(pages):3d} pages  {title[:70]}")

    print(f"\n{total_pages} pages written to {OUT_FILE}")


if __name__ == "__main__":
    main()