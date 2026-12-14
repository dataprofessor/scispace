"""Read-only helpers for the recorded walkthrough."""
import hashlib
import json
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "recordings"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:20]


def eligible_articles(cfg, records):
    end = date.fromisoformat(cfg["edition"])
    start = end - timedelta(days=cfg["days"] - 1)
    items = {}
    for row in records:
        published = (row.get("published_at") or "")[:10]
        if start.isoformat() <= published <= end.isoformat():
            items.setdefault(
                (row.get("doi") or row["id"]).lower(),
                dict(
                    ID=row["id"],
                    Title=row.get("title") or row["id"],
                    Type="journal_article",
                    Published=published,
                    DOI=row.get("doi"),
                    Summary=row.get("abstract") or row.get("tldr") or "",
                ),
            )
    return list(items.values())[: cfg["source_limit"]]


def available(workflow):
    return sorted(
        [
            p.parent
            for p in ROOT.glob(workflow + "-*/manifest.json")
            if read(p)["status"] == "completed"
        ],
        key=lambda f: read(f / "manifest.json")["saved"],
        reverse=True,
    )
