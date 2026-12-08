"""Archive Series Search."""
import argparse
import json
import sys
from pathlib import Path
import re
import sqlite3
from contextlib import closing
from difflib import SequenceMatcher


def tokens(value):
    """Extract normalized word tokens for the search strategy."""
    return re.findall(r"[^\W_]+", value.casefold())


def by_title(series, words):
    """Return similar published titles in score and identifier order."""
    phrase = " ".join(words)
    ranked = []
    for item in series:
        title = " ".join(tokens(item["title"]))
        score = SequenceMatcher(None, phrase, title, autojunk=False).ratio()
        if score >= 0.65:
            ranked.append((-score, item["id"], item["title"]))
    return [(item_id, title) for _, item_id, title in sorted(ranked)]


def by_description(series, words):
    """Query the published descriptions through an FTS5 index."""
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE VIRTUAL TABLE descriptions USING fts5(id UNINDEXED, title UNINDEXED, description)")
        db.executemany("INSERT INTO descriptions VALUES (?, ?, ?)",
                       ((item["id"], item["title"], item["description"]) for item in series))
        expression = " AND ".join(f'"{word}"' for word in words)
        return db.execute(
            "SELECT id, title FROM descriptions WHERE descriptions MATCH ? ORDER BY rank, id",
            (expression,),
        ).fetchall()


def run(data):
    """Choose one published search strategy and return its requested page."""
    words = tokens(data["query"])
    page, size = data["page"], data["page_size"]
    if not words or len(words) > 24 or type(page) is not int or type(size) is not int or page < 1 or not 1 <= size <= 100:
        raise ValueError("invalid query or pagination")
    visible = [item for item in data["series"] if item["published"] is True]
    if len({item["id"] for item in visible}) != len(visible):
        raise ValueError("duplicate published series ID")
    if len(words) <= 2:
        mode, ranked = "title_similarity", by_title(visible, words)
    else:
        mode, ranked = "description_text", by_description(visible, words)
    start = (page - 1) * size
    return {"mode": mode, "total": len(ranked), "page": page,
            "results": [{"id": item_id, "title": title} for item_id, title in ranked[start:start + size]]}


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
