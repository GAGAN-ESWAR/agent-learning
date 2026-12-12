import json
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

OUT_DIR = Path(__file__).parent.parent / "data" / "papers"
TARGET = 30
PER_QUERY = 8
NS = {"a": "http://www.w3.org/2005/Atom"}

QUERIES = [
    'all:PatchCore',
    'all:"MVTec AD"',
    'all:"anomaly detection" AND all:industrial',
    'all:"surface defect" AND all:detection',
    'all:"wafer map" AND all:defect',
    'all:semiconductor AND all:"defect inspection"',
    'all:"anomaly localization" AND all:"feature embedding"',
]


def search(query, n):
    for attempt in range(3):
        try:
            r = requests.get(
                "http://export.arxiv.org/api/query",
                params={"search_query": query, "start": 0, "max_results": n, "sortBy": "relevance"},
                timeout=60,
            )
            r.raise_for_status()
            break
        except Exception as e:
            if attempt == 2:
                raise
            wait = 10 * (attempt + 1)
            print(f"  retrying in {wait}s ({e.__class__.__name__})")
            time.sleep(wait)
    root = ET.fromstring(r.text)
    found = []
    for entry in root.findall("a:entry", NS):
        abs_url = entry.find("a:id", NS).text
        arxiv_id = abs_url.rsplit("/abs/", 1)[1]
        title = " ".join(entry.find("a:title", NS).text.split())
        found.append((arxiv_id, title))
    return found


def base_id(arxiv_id):
    return re.sub(r"v\d+$", "", arxiv_id)


def filename(arxiv_id, title):
    slug = re.sub(r"[^A-Za-z0-9]+", "_", title)[:60].strip("_")
    return f"{arxiv_id.replace('/', '_')}_{slug}.pdf"


def download(arxiv_id, path):
    r = requests.get(f"https://arxiv.org/pdf/{arxiv_id}", timeout=60)
    r.raise_for_status()
    if not r.content.startswith(b"%PDF"):
        raise ValueError("not a PDF")
    path.write_bytes(r.content)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    seen = set()
    index = []

    for query in QUERIES:
        if len(index) >= TARGET:
            break
        try:
            results = search(query, PER_QUERY)
        except Exception as e:
            print(f"search failed for {query}: {e}")
            continue
        time.sleep(5)

        for arxiv_id, title in results:
            if len(index) >= TARGET:
                break
            if base_id(arxiv_id) in seen:
                continue
            seen.add(base_id(arxiv_id))
            path = OUT_DIR / filename(arxiv_id, title)
            if not path.exists():
                try:
                    download(arxiv_id, path)
                except Exception as e:
                    print(f"skip {arxiv_id}: {e}")
                    continue
                time.sleep(5)
            index.append({"arxiv_id": arxiv_id, "title": title, "file": path.name, "query": query})
            print(f"[{len(index)}] {title}")

    (OUT_DIR / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    print(f"\nDownloaded {len(index)} papers to {OUT_DIR}")


if __name__ == "__main__":
    main()