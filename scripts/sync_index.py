import json
import re
from pathlib import Path

PAPERS = Path(__file__).parent.parent / "data" / "papers"
INDEX_FILE = PAPERS / "index.json"

old = json.loads(INDEX_FILE.read_text(encoding="utf-8")) if INDEX_FILE.exists() else []
by_file = {e["file"]: e for e in old}

new_index = []
for pdf in sorted(PAPERS.glob("*.pdf")):
    if pdf.name in by_file:
        new_index.append(by_file[pdf.name])
        continue
    m = re.match(r"(\d{4}\.\d{4,5}(?:v\d+)?)_(.*)\.pdf$", pdf.name)
    arxiv_id = m.group(1) if m else ""
    title = m.group(2).replace("_", " ") if m else pdf.stem
    new_index.append({"arxiv_id": arxiv_id, "title": title, "file": pdf.name, "query": None})

INDEX_FILE.write_text(json.dumps(new_index, indent=2), encoding="utf-8")
print(f"{len(new_index)} papers in index")