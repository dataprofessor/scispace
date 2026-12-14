"""Copyable Python examples for the SciSpace Search and Task workflows."""
from textwrap import dedent
import streamlit as st
import hub_store as db


def setup_code(folder, imports, evidence=False):
    version = db.read(folder / "settings.json")["version"]
    imports.append("from pathlib import Path")
    if evidence:
        imports.append("import pandas as pd")
    imports.append("import requests")
    return (
        "\n".join(imports)
        + "\n\n"
        + dedent(
            f"""\
        # Choose the saved run and the API address for live requests.
        folder = Path("recordings") / "{folder.name}"
        base = "https://api.scispace.com/v1"
        live = False  # Keep False for offline replay.

        # Read the API key from your environment only in live mode.
        if live:
            headers = {{"api-key": os.environ["SCISPACE_API_KEY"],
                       "SciSpace-Version": "{version}"}}
        """
        )
    )


EXISTING_TASK = dedent(
    """\
            # Use the same completed Task as the brief.
            if live:
                # Reuse the ID saved by the brief example to avoid creating a new Task.
                task_id = Path("live-task-id.txt").read_text(encoding="utf-8").strip()
                response = requests.get(f"{base}/tasks/{task_id}",
                                        headers=headers, timeout=60)
                response.raise_for_status()
                task = response.json()
            else:
                # Replay the saved response without spending credits.
                task = json.loads((folder / "task.json").read_text(encoding="utf-8"))

            # Check that the Task finished before reading its results.
            if task["status"] != "completed":
                raise RuntimeError(task["status"])
            output = task["runs"]["data"][0]["output"]
        """
)


def example(folder, evidence=False):
    imports = ["import json", "import os"]
    if evidence:
        imports.insert(0, "import io")
    else:
        imports.append("import time")
    setup = setup_code(folder, imports, evidence)
    if evidence:
        body = EXISTING_TASK + dedent(
            """\
            # Find the CSV among the files attached to the report.
            csv_file = next(file for file in output["artifacts"]
                            if file["name"].lower().endswith(".csv"))
            if live:
                # Download the table using the file ID returned by SciSpace.
                file_id = csv_file["id"]
                response = requests.get(f"{base}/files/{file_id}/content",
                                        headers=headers, timeout=90)
                response.raise_for_status()
                content = response.content
            else:
                # Read the same CSV from the local recording.
                content = next((folder / "artifacts").glob("*.csv")).read_bytes()

            # Turn the CSV bytes into a table and preserve labels such as NA.
            table = pd.read_csv(io.BytesIO(content), keep_default_na=False)
            print(table.to_string(index=False))
            """
        )
    else:
        body = dedent(
            """\
            # The saved input includes the prompt and metadata without the original excerpts.
            payload = json.loads((folder / "create-request.json").read_text(encoding="utf-8"))
            if live:
                # A new POST creates a Task. Save its ID for the CSV example.
                response = requests.post(f"{base}/tasks", headers=headers,
                                         json=payload, timeout=90)
                response.raise_for_status()
                task_id = response.json()["id"]
                Path("live-task-id.txt").write_text(task_id, encoding="utf-8")

                # Check progress every five seconds while the Task is queued or running.
                for _ in range(120):
                    response = requests.get(f"{base}/tasks/{task_id}",
                                            headers=headers, timeout=60)
                    response.raise_for_status()
                    task = response.json()

                    # Check that the Task finished before reading its results.
                    if task["status"] not in ("queued", "running"):
                        break
                    time.sleep(5)
            else:
                # Replay the saved response without spending credits.
                task = json.loads((folder / "task.json").read_text(encoding="utf-8"))

            # Check that the Task finished before reading its results.
            if task["status"] != "completed":
                raise RuntimeError(task["status"])
            output = task["runs"]["data"][0]["output"]

            # Display the original report before any edits for the dashboard.
            print(output["text"])
            """
        )
    return setup + "\n" + body


def show(folder, evidence=False):
    label = "Read the evidence CSV" if evidence else "Generate the research brief"
    with st.expander("Python example · " + label, icon=":material/code:"):
        st.caption(
            "Run from the replay directory with the saved recordings. The default uses local files."
        )
        if evidence:
            st.write(
                "For live retrieval, set `live = True` after the first example finishes. "
                "The saved Task ID lets you download the CSV without submitting another Task."
            )
        else:
            st.write(
                "For a new Task, set `SCISPACE_API_KEY` in your environment and change `live` to `True`. "
                "This teaching copy omits source excerpts. For fresh papers, use the live app. The example polls for completion and prints the original report text. The card summarizes that report."
            )
        code = example(folder, evidence)
        st.code(code, language="python", height=340)
        name = "study_evidence.py" if evidence else "research_highlights.py"
        st.download_button("Download Python example", code, name, "text/x-python")


def show_gaps(folder, cards):
    with st.expander("Python example · Find gaps in the Task report", icon=":material/code:"):
        st.caption(
            "Run from the replay directory with the saved recordings. This reads the Gaps section "
            "and connects our three editorial questions to the limitations in the evidence CSV."
        )
        st.write(
            "The brief and gaps share one Task. For live retrieval, set `SCISPACE_API_KEY` and use "
            "`live = True` after generating the brief. This example only reads an existing Task."
        )
        code = gap_example(folder, cards)
        st.code(code, language="python", height=340)
        st.download_button("Download Python example", code, "knowledge_gaps.py", "text/x-python")


def gap_example(folder, cards):
    setup = setup_code(folder, ["import csv", "import io", "import json", "import os", "import re"])
    code = (
        setup
        + "\n"
        + EXISTING_TASK
        + dedent(
            r"""

        # Find a Task attachment by its file extension.
        def read_file(suffix):
            item = next(f for f in output["artifacts"]
                        if f["name"].lower().endswith(suffix))
            if live:
                # Fetch the file and decode its contents as text.
                url = f"{base}/files/{item['id']}/content"
                response = requests.get(url, headers=headers, timeout=90)
                response.raise_for_status()
                return response.content.decode("utf-8-sig")

            # For offline replay, open the matching file on disk.
            path = next((folder / "artifacts").glob("*" + suffix))
            return path.read_text(encoding="utf-8-sig")

        # The detailed report may be a separate Markdown file.
        report = output["text"]
        if any(f["name"].lower().endswith(".md") for f in output.get("artifacts", [])):
            report = read_file(".md")

        # Read from the Gaps heading to the next heading or the end of the report.
        match = re.search(r"^## (?:Knowledge )?Gaps\s*$(.*?)(?=^## |\Z)",
                          report, re.I | re.M | re.S)
        # Show the full report if it has no separate Gaps section.
        print(match.group(1).strip() if match else report)
    """
        )
    )
    if cards:
        questions = "\n".join(f"    {title!r}: {ids!r}," for _, title, _, _, ids in cards)
        code += dedent(
            """
            # These questions and paper links were selected by the presenter.
            # Only apply them to the original, saved edition.
            questions = {
            QUESTIONS
            }
            if not live:
                # Index each limitation by paper ID. Saved CSVs use two header styles.
                rows = csv.DictReader(io.StringIO(read_file(".csv")))
                limitations = {r.get("Source ID") or r.get("source_id"):
                               r.get("Limitations") or r.get("limitations") for r in rows}

                # Use the same IDs to look up the paper titles.
                sources = json.loads((folder / "sources.json").read_text(encoding="utf-8"))
                titles = {s["ID"]: s["Title"] for s in sources}

                # Show each question alongside the studies that explain the gap.
                for question, ids in questions.items():
                    print(question)
                    for uid in ids:
                        print(titles[uid], limitations[uid])
        """
        ).replace("QUESTIONS", questions)
    return code


def search_example(folder, days, collection, period, query):
    cfg = db.read(folder / "settings.json")
    expanded = collection != "Original search"
    imports = ["import json", "import os"]
    if expanded:
        imports.extend(["import re", "import unicodedata"])
    imports.append("from datetime import date, timedelta")
    code = setup_code(folder, imports)
    payload = db.read(folder / "journal_article-request.json")
    code += dedent(
        f"""
        # The Search API ranks results by relevance. Python checks exact dates.
        payload = {payload!r}
        if live:
            # One live search. The app reuses the saved results by default.
            response = requests.post(f"{{base}}/search", headers=headers,
                                     json=payload, timeout=90)
            response.raise_for_status()
            records = response.json()["data"]
        else:
            # Load the saved list of papers without making an API request.
            records = json.loads((folder / "journal_article.json").read_text(encoding="utf-8"))["data"]

        # Count the final day as part of the selected publication window.
        end = date.fromisoformat({cfg["edition"]!r})
        days = {90 if expanded else days}
        start = end - timedelta(days=days - 1)

        # Reuse the filters selected in the paper library.
        keyword = {query!r}
        period = {period!r}

        # Classify each paper by date. Keep missing or invalid dates separate.
        def window(paper):
            try:
                day = date.fromisoformat((paper.get("published_at") or "")[:10])
            except ValueError:
                return "Undated"
            if day < start:
                return "Older"
            return "Recent" if day <= end else "Future"
    """
    )
    if expanded:
        code += dedent(
            r"""
            # Combine the original results with five cached Search API responses.
            cache = Path("recordings/recent-2026-12-13")
            batches = [records]
            for name in ["pressure", "broad", "sulfide", "oxide", "polymer"]:
                batches.append(json.loads((cache / f"{name}.json").read_text(encoding="utf-8"))["data"])

            # Group duplicate IDs, DOIs and equivalent titles.
            seen, unique = {}, []
            for batch, papers in enumerate(batches):
                for p in papers:
                    if window(p) != "Recent":
                        continue

                    # Ignore differences in case and punctuation when comparing titles.
                    title = unicodedata.normalize("NFKC", p["title"]).casefold()
                    keys = ["id:" + p["id"], "title:" + re.sub(r"\W+", "", title)]
                    doi = (p.get("doi") or "").lower()
                    if doi:
                        keys.append("doi:" + doi)

                    # Reuse an existing row if any identifier matches a paper we have seen.
                    idx = next((seen[k] for k in keys if k in seen), None)
                    if idx is None:
                        idx = len(unique)
                        unique.append((batch, p))
                    elif "anie." in doi:  # Preferred edition of a paired publication
                        unique[idx] = (unique[idx][0], p)

                    # Link all identifiers to this row for later matches.
                    for key in keys:
                        seen[key] = idx
        """
        )
        code += f'\n# Batch zero is the original search. Skip it to show only new papers.\nnew_only = {collection=="New papers only"}\n'
        code += dedent(
            """\
            records = [p for batch, p in unique if not new_only or batch > 0]
            # List the most recent papers first.
            records.sort(key=lambda p: p["published_at"][:10], reverse=True)
        """
        )
    return code + dedent(
        """

        # Keep papers in the selected date group, or include all dates.
        matches = []
        for paper in records:
            if period != "All dates" and window(paper) != period:
                continue

            # Search the title, DOI and abstract, using the short summary as a fallback.
            title = paper.get("title") or paper["id"]
            abstract = paper.get("abstract") or paper.get("tldr") or ""
            text = " ".join([title, paper.get("doi") or "", abstract])
            # Ignore capitalization. An empty keyword matches every paper.
            if keyword.casefold() in text.casefold():
                matches.append(paper)
                print(paper.get("published_at"), title, paper.get("doi"))

        # Count the papers that passed both filters.
        print(len(matches), "matching papers")
    """
    )


def show_search(folder, days, collection, period, query):
    with st.expander("Python example · Search and filter papers", icon=":material/code:"):
        st.caption(
            "Run from the replay directory with the saved recordings. This example follows the filters above. "
            "Python checks publication dates and keywords locally."
        )
        st.write(
            "With `live = True` and `SCISPACE_API_KEY` set, the example sends one Search request that uses API credits. "
            "Leave it off to replay the saved results."
        )
        if collection != "Original search":
            st.caption(
                "The five additional queries always use cached responses. Python merges duplicates by ID, DOI or title."
            )
        code = search_example(folder, days, collection, period, query)
        st.code(code, language="python", height=340)
        st.download_button("Download Python example", code, "browse_papers.py", "text/x-python")
