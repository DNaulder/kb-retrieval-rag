from datetime import date
from pathlib import Path
import re

KB_DIR = Path(__file__).resolve().parent.parent / "kb"

REQUIRED = {"id", "title", "audience", "owner", "last_updated"}
AUDIENCES = {"all", "staff", "it"}

def parse_article(path):
    text = Path(path).read_text(encoding="utf-8")
    parts = text.split("---", 2)
    if len(parts) < 3 or parts[0].strip():
        raise ValueError(f"{Path(path).name}: missing front matter")

    meta = {}
    for line in parts[1].strip().splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()

    missing = REQUIRED - meta.keys()
    if missing:
        raise ValueError(f"{Path(path).name}: missing fields {sorted(missing)}")
    if (meta["audience"].strip().lower()) not in AUDIENCES:
        raise ValueError(f"{Path(path).name}: unknown audience {meta['audience']!r}")
    if not re.fullmatch(r"KB-\d{3}", meta["id"]):
        raise ValueError(f"{Path(path).name}: bad id format {meta['id']!r}")
    meta["last_updated"] = date.fromisoformat(meta["last_updated"])
    return meta, parts[2].strip()

def load_articles(folder=KB_DIR):
    folder = Path(folder)
    if not folder.is_dir():
        raise FileNotFoundError(f"Knowledge base folder not found: {folder}")

    paths = sorted(folder.glob("*.md"))
    if not paths:
        raise ValueError(f"No .md articles found in {folder}")

    articles, seen, errors = [], set(), []
    for path in paths:
        try:
            meta, body = parse_article(path)
        except ValueError as e:
            errors.append(str(e))
            continue
        if meta["id"] in seen:
            errors.append(f"{path.name}: duplicate id {meta['id']}")
            continue
        seen.add(meta["id"])
        articles.append({**meta, "body": body, "source": path.name})

    if errors:
        raise ValueError("Problems found:\n  " + "\n  ".join(errors))
    return articles

if __name__ == "__main__":
    for a in load_articles():
        print(a["id"], a["audience"], a["last_updated"], a["title"])