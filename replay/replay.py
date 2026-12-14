"""Run with python replay.py from replay/. Reads local files only."""
from datetime import date, timedelta
import io
import json
import pandas as pd
from hub_store import ROOT, eligible_articles
from evidence_views import saved_table, evidence_rows
from gap_map import coverage


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


folder = next(
    path.parent for path in ROOT.glob("brief-*/settings.json") if read(path)["days"] == 180
)
cfg = read(folder / "settings.json")
payload = read(folder / "journal_article-request.json")
records = read(folder / "journal_article.json")["data"]
print("Query:", payload["query"])
print("Page size:", payload["page_size"], "Records:", len(records))
end = date.fromisoformat(cfg["edition"])
start = end - timedelta(days=cfg["days"] - 1)
selected = eligible_articles(cfg, records)
print(start, "through", end, "Eligible:", len(selected))
task = read(folder / "task.json")
if task["status"] != "completed":
    raise RuntimeError(task["status"])
output = task["runs"]["data"][0]["output"]
print("Report preview:", output["text"][:120])
content = next((folder / "artifacts").glob("*.csv")).read_bytes()
table = pd.read_csv(io.BytesIO(content), keep_default_na=False)
print("Evidence CSV:", table.shape)
data = saved_table(folder, "expanded")
# The app curates display labels. The downloaded CSV keeps the original values.
evidence = evidence_rows(data)
experiments = evidence[evidence["Study Type"] == "Experimental"]
matches = experiments[experiments["≤5 MPa"] == "Meets target"]
print("Experimental:", len(experiments), "Pressure matches:", len(matches))
groups, n = coverage(data)
pouch = groups["Pouch"]
all_three = sum(row["flags"][3] for row in pouch)
print("Pouch:", len(pouch), "All three measures:", all_three)
assert (len(records), len(selected), table.shape, n, len(matches), len(pouch), all_three) == (
    100,
    43,
    (43, 11),
    29,
    3,
    10,
    1,
)
