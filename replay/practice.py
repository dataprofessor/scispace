"""Exercise the live form offline using the saved Search and a simulated Task."""
import sys
from types import SimpleNamespace
from datetime import date, timedelta
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from research_form import main
from scispace_api import select_papers, task_body
from hub_store import ROOT, read


def search(topic, days):
    folder = next(p.parent for p in ROOT.glob("brief-*/settings.json") if read(p)["days"] == 180)
    end = date.fromisoformat(read(folder / "settings.json")["edition"])
    records = read(folder / "journal_article.json")["data"]
    return dict(
        topic=topic,
        days=days,
        count=len(records),
        papers=select_papers(records, end - timedelta(days=days - 1), end),
        request=read(folder / "journal_article-request.json"),
    )


def submit(body):
    return "practice-only"


def status(task_id):
    text = (
        "**Simulation complete.** No prompt was sent. Inspect the submitted prompt "
        "above. Would it distinguish assembly pressure from pressure during cycling?"
    )
    return {"id": task_id, "status": "completed", "runs": {"data": [{"output": {"text": text}}]}}


st.set_page_config(page_title="Offline practice", layout="wide")
offline = SimpleNamespace(search=search, task_body=task_body, submit=submit, status=status)
main(offline, practice=True)
