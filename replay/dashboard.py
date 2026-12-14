"""Explore saved SciSpace research runs."""
from datetime import date, datetime, timedelta
from urllib.parse import quote
import hashlib
import re
import pandas as pd
import streamlit as st
import hub_store as db
import evidence_views as views
import brief_examples
import gap_map

state = st.session_state
BRIEF, GAPS = "Morning Brief", "Knowledge Gap Finder"
PAPERS, API = "Browse Research Papers", "API Inputs & Outputs"
SEARCH, TASK = ":blue-badge[Search API]", ":violet-badge[Task API]"
PYTHON = ":gray-badge[Python]"
WINDOWS = [90, 120, 180, 240, 300, 360]
GAP_CARDS = [
    (
        "Missing data",
        "Do two other studies meet the target?",
        "Two experimental papers lack pressure values in the accessible text. Either could be a useful lead.",
        "Check the full methods and supplements before ruling either out.",
        ["pap_8rti710q9eaj", "pap_1je4ptjrffr1"],
    ),
    (
        "Benchmark reliability",
        "Can we rely on 4.9 MPa?",
        "The contact area used in the calculation could change whether the cell meets the target.",
        "Confirm which area the authors used before setting a benchmark.",
        ["pap_mq9kzgn4jj35"],
    ),
    (
        "Research opportunity",
        "Can ceramic cells run at low pressure?",
        "None of these five papers directly reports sulfide or halide ceramic cell cycling at 5 MPa or less.",
        "Widen the search for primary studies reporting both pressure and cycling.",
        ["pap_fogxwzgngipc", "pap_syz5muzcja4q"],
    ),
]


EXPANDED_GAPS = [
    (
        "Operating conditions",
        "Which cells cycle at 5 MPa or less?",
        "None of the abstracts confirms operating pressure. One reports 19.40 MPa for material strength instead.",
        "Check the methods for stack pressure during cycling.",
        ["pap_4okicxspubhq", "pap_mq9kzgn4jj35"],
    ),
    (
        "Materials",
        "How thick was the lithium?",
        "The reported 5 and 10 µm values describe electrolyte layers. Lithium thickness remains unknown.",
        "Verify lithium foil thickness before comparing energy density.",
        ["pap_ryu2wiy8c1qt", "pap_04mwg9oon0m5"],
    ),
    (
        "Durability",
        "How long did pouch cells last?",
        "Several abstracts describe pouch cells without giving cycle counts for that format.",
        "Request pouch-cell retention curves under comparable conditions.",
        ["pap_ryu2wiy8c1qt", "pap_ffpwux4bw1zb", "pap_psj1bgwg1ta7"],
    ),
]


WIDE_GAPS = [
    (
        "Pressure",
        "Was pressure maintained?",
        "An et al. reported 4.9 MPa at setup. Another abstract cited about 0.5 MPa but gave no cycle count.",
        "Check pressure readings throughout each cycling test.",
        ["pap_mq9kzgn4jj35", "pap_uotrobf6trho"],
    ),
    (
        "Durability",
        "How long did the cells last?",
        "One design reached 573 Wh/kg before packaging. Its high-loading cell retained 73% after 150 cycles.",
        "Compare cells at equal cathode loading and lithium thickness.",
        ["pap_ryu2wiy8c1qt", "pap_8h20lkestmzg"],
    ),
    (
        "Materials",
        "Can ceramics meet the target?",
        "All three qualifying pouch cells used polymer electrolytes. The sample leaves ceramic performance unclear.",
        "Check sulfide and garnet cycling tests at 5 MPa or less.",
        ["pap_fogxwzgngipc", "pap_jke0i21e3aym"],
    ),
]


FILTER_KEYS = (
    "study_scope",
    "collection",
    "paper_period",
    "paper_query",
    "payload_choice",
    "paper",
)


def reset_filters():
    for key in FILTER_KEYS:
        state.pop(key, None)


def select_window(expanded):
    reset_filters()
    if isinstance(state.edition, int):
        state.active_brief = expanded
        state.preview_days = state.edition
    else:
        state.active_brief = state.edition
        state.pop("preview_days", None)


def window_label(folder):
    cfg = db.read(folder / "settings.json")
    table = views.saved_table(folder, "expanded" if cfg.get("cached_search") else "brief")
    count = f" · {len(table)} papers" if table is not None else ""
    topic = "" if table is not None else " · " + cfg["topic"]
    return f'{cfg["days"]} days{count} · Search + Task{topic}'


def task_prompt(folder):
    with st.expander("Task prompt", icon=":material/code:"):
        prompt = db.read(folder / "create-request.json")["input"]["query"]
        instructions, sep, _ = prompt.rpartition('\n[{"ID":')
        full = False
        if sep:
            full = st.checkbox("Include paper records", key="full_prompt")
            st.caption(
                "The original prompt included excerpts. This teaching copy keeps only the paper metadata."
            )
        st.code(
            prompt if full or not sep else instructions, language=None, wrap_lines=True, height=350
        )


def settings(folders):
    st.subheader(":material/tune: Research settings")
    st.html(
        """<style>
    .st-key-edition [data-baseweb="select"] > div:first-child {height:auto; min-height:2.5rem;}
    .st-key-edition [data-baseweb="select"] [value] {white-space:normal;}
    </style>"""
    )
    folder = state.get("active_brief")
    if folder not in folders:
        folder = folders[0] if folders else None
    if folder:
        state.active_brief = folder
        cfg = db.read(folder / "settings.json")
        st.caption("Research topic")
        st.write(cfg["topic"])
        expanded = max(
            (f for f in folders if views.saved_table(f, "expanded") is not None),
            key=lambda f: db.read(f / "settings.json")["days"],
            default=None,
        )
        previews = {}
        if expanded:
            base = db.read(expanded / "settings.json")
            records = db.read(expanded / "journal_article.json")["data"]
            for days in WINDOWS:
                if days <= base["days"]:
                    continue
                count = len(
                    db.eligible_articles(dict(base, days=days, source_limit=len(records)), records)
                )
                previews[days] = f"{days} days · {count} papers · Search only"
        options = sorted(folders, key=lambda f: db.read(f / "settings.json")["days"]) + list(
            previews
        )
        st.selectbox(
            "Publication window",
            options,
            index=options.index(state.get("preview_days", folder)),
            format_func=lambda x: previews[x] if isinstance(x, int) else window_label(x),
            key="edition",
            on_change=select_window,
            args=(expanded,),
            help="Longer windows filter the saved search. Search-only windows reuse the largest saved analysis.",
        )
        if "preview_days" in state:
            st.caption(f'Search only · Analysis covers {cfg["days"]} days')
        st.caption(f'Saved search · {cfg["edition"]}')
        st.caption("Research question")
        st.write(
            cfg.get("question")
            or f'Can these cells cycle at a stack pressure of {cfg["pressure"]} MPa or less?'
        )
        if not cfg.get("question") and cfg["pressure"] == 5:
            with st.expander("Why 5 MPa?"):
                st.write(
                    "Stack pressure is the force per unit area holding cell layers together during cycling. "
                    "Our initial landscape brief suggested 5 MPa or less as a screening target for thin lithium pouch cells. "
                    "Lower pressure could reduce the need for heavy compression hardware."
                )
                st.markdown(
                    "Targets depend on the design. [Doux et al.](https://doi.org/10.1002/aenm.201903253) tested 5 MPa. "
                    "[A DOE research project](https://www.energy.gov/sites/default/files/2021-06/bat422_nanda_2021_p_5-14_1157am_KF_TM.pdf#page=9) targeted less than 1 MPa."
                )
        st.caption(":material/cloud_off: Saved results · $0 to replay")
    return folder


def paper_rows(folder, cfg, analyzed):
    start = date.fromisoformat(cfg["edition"]) - timedelta(days=cfg["days"] - 1)
    rows = []
    for item in db.read(folder / "journal_article.json")["data"]:
        published = (item.get("published_at") or "")[:10]
        try:
            day = date.fromisoformat(published)
            period = (
                "Older" if day < start else "Recent" if published <= cfg["edition"] else "Future"
            )
        except ValueError:
            published, period = "", "Undated"
        title = item.get("title") or item["id"]
        rows.append(
            dict(
                Title=title[:1].upper() + title[1:],
                Published=published,
                Window=period,
                Analyzed=item["id"] in analyzed,
                DOI=item.get("doi") or "",
            )
        )
    return rows


def papers(rows, folder, days):
    selected = None
    with st.container(border=True, gap="small"):
        st.markdown(SEARCH + " " + PYTHON)
        st.subheader(":material/library_books: Research Paper Library", anchor=False)
        st.caption(
            "SciSpace returned ranked records. Python applies the date and keyword filters to the saved results without another API call."
        )
        recent = db.ROOT / "recent-2026-12-13" / "results.json"
        collection = "Original search"
        if recent.exists() and (
            views.saved_table(folder, "expanded") is not None
            or views.saved_table(folder, "brief") is not None
        ):
            expanded = db.read(recent)
            new_leads = [r for r in expanded if r["Status"] == "New lead"]
            labels = {
                "Original search": f"Original Search · {len(rows)}",
                "Expanded 90-day search": f"Expanded 90-Day Search · {len(expanded)}",
                "New papers only": f"New Papers Only · {len(new_leads)}",
            }
            collection = st.radio(
                "Search results",
                list(labels),
                format_func=labels.get,
                horizontal=True,
                key="collection",
            )
        if collection == "Original search":
            periods = ["All dates"] + [
                p
                for p in ["Recent", "Older", "Undated", "Future"]
                if any(r["Window"] == p for r in rows)
            ]
            a, b = st.columns([1, 2])
            period = a.selectbox(
                "Publication date",
                periods,
                key="paper_period",
                index=1 if "preview_days" in state else 0,
                format_func=lambda p: f"Recent · {days} days" if p == "Recent" else p,
            )
            columns = ["Title", "Published", "Window"]
        else:
            rows = new_leads if collection == "New papers only" else expanded
            st.caption(
                f"Fixed window · Sep 15–Dec 13, 2026. Five additional searches found {len(new_leads)} new papers after deduplication. Task has not analyzed these new papers."
            )
            columns = ["Title", "Published", "Status", "Searches"]
            period, b = "All dates", st
        query = (
            b.text_input("Filter papers", key="paper_query", placeholder="Title or DOI")
            .strip()
            .casefold()
        )
        subset = [
            r
            for r in rows
            if (period == "All dates" or r["Window"] == period)
            and query in " ".join([r["Title"], r["DOI"]]).casefold()
        ]
        if not subset:
            st.info("No matching papers. Try clearing a filter.")
        else:
            st.caption(
                f"{len(subset)} of {len(rows)} papers · Select a row to see the paper details below."
            )
            chosen = st.dataframe(
                pd.DataFrame(subset)[columns],
                hide_index=True,
                width="stretch",
                on_select="rerun",
                selection_mode="single-row",
                key="papers-" + db.fingerprint([folder.name, collection, period, query, days]),
            )
            if chosen.selection.rows:
                selected = subset[chosen.selection.rows[0]]

        def export_frame(items):
            return pd.DataFrame(items).drop(columns=["Analyzed"], errors="ignore")

        views.csv_buttons(export_frame(rows), export_frame(subset), "papers")
    if selected:
        with st.container(border=True, gap="small"):
            st.markdown(SEARCH)
            st.subheader(":material/article: Paper Details", anchor=False)
            st.caption(
                "The replay includes bibliographic details. Use the DOI link to check the original publication."
            )
            st.write("**" + selected["Title"] + "**")
            st.caption("Published · " + (selected["Published"] or "Unknown"))
            if selected["DOI"]:
                st.link_button("Open paper", "https://doi.org/" + quote(selected["DOI"], safe="/"))
    brief_examples.show_search(folder, days, collection, period, query)


def duration(seconds):
    if seconds < 60:
        return f"{seconds:.1f} sec"
    minutes, seconds = divmod(round(seconds), 60)
    return f"{minutes} min {seconds} sec"


def developer(folder):
    manifest = db.read(folder / "manifest.json")
    reused = manifest.get("searches") == 0

    st.html(
        """<style>
    .st-key-api-cards [data-testid="stColumn"] [data-testid="stVerticalBlock"]:has([data-testid="stExpander"]) {height:100%;}
    .st-key-api-cards [data-testid="stLayoutWrapper"]:has(> [data-testid="stExpander"]) {margin-top:auto;}
    </style>"""
    )
    with st.container(key="api-cards"):
        meta = db.read(folder / "journal_article-meta.json")
        run = db.read(folder / "task.json")["runs"]["data"][0]

        def seconds(start, end):
            return (
                datetime.fromisoformat(end.replace("Z", "+00:00"))
                - datetime.fromisoformat(start.replace("Z", "+00:00"))
            ).total_seconds()

        search_col, task_col = st.columns(2, border=True)
        with search_col:
            st.markdown(SEARCH)
            st.subheader(":material/search: Find Papers", anchor=False)
            st.caption(
                "Python sent a topic, a publication year and a journal article filter to `POST /search`. SciSpace returned up to 100 papers ranked by relevance."
            )
            elapsed = duration(seconds(meta["started"], meta["received"]))
            st.write(f"POST /search · {elapsed} · $0.015 estimated")
            st.caption(
                "Reused the original Search response. No new Search charge."
                if reused
                else "This Search supplied the records for the saved analysis."
            )
            with st.expander("Search query", icon=":material/code:"):
                search = db.read(folder / "journal_article-request.json")
                st.code(search["query"], language=None, wrap_lines=True)
        if run.get("created_at") and run.get("completed_at"):
            with task_col:
                st.markdown(TASK)
                st.subheader(":material/analytics: Analyze the Evidence", anchor=False)
                st.caption(
                    "Python sent the prompt and selected paper records to `POST /tasks`. SciSpace returned a task ID that Python used to follow progress and retrieve the results."
                )
                elapsed = duration(seconds(run["created_at"], run["completed_at"]))
                cost = (run.get("usage") or {}).get("cost")
                price = f"${cost:.3f} recorded" if cost is not None else "Cost unavailable"
                st.write(f"POST /tasks · {elapsed} · {price}")
                st.caption("One Task produced both the research brief and the evidence table.")
                task_prompt(folder)
            if cost is not None:
                st.caption(
                    f"**Estimated cost with a fresh Search · ${cost+0.015:.3f}** · Based on this Task. Replay is free."
                )
    with st.container(border=True, gap="small"):
        st.markdown(SEARCH + " " + TASK)
        st.subheader(":material/data_object: API Requests and Responses", anchor=False)
        st.caption(
            "Compare the saved requests and responses. This teaching copy omits abstracts and uses placeholder Task and file IDs."
        )
        files = {
            "Search request": "journal_article-request.json",
            "Search response": "journal_article.json",
            "Task request": "create-request.json",
            "Task ID response": "create.json",
            "Completed Task response": "task.json",
        }
        choice = st.selectbox(
            "Select an API request or response", list(files), key="payload_choice"
        )
        st.json(db.read(folder / files[choice]), expanded=1)
    with st.container(border=True, gap="small"):
        st.markdown(TASK)
        st.subheader(":material/folder_open: Reports and Downloads", anchor=False)
        st.caption(
            "The original report comes from the final Task response. File downloads preserve SciSpace’s original attachments."
        )
        if not manifest.get("terminal_event") or manifest.get("event_gaps"):
            st.warning(
                "The Task completed, but the event index ends before the final status. It lists sequence numbers and event types only."
            )
        else:
            st.caption(
                "The recording reached the final status. The index keeps only sequence numbers and event types."
            )
        with st.container(horizontal=True, gap="small"):
            st.download_button(
                "Download original report", (folder / "answer.md").read_bytes(), "brief.md"
            )
            for md in (folder / "artifacts").glob("*.md"):
                st.download_button("Download detailed brief", md.read_bytes(), md.name)
            for csv_file in sorted((folder / "artifacts").glob("*.csv")):
                st.download_button(
                    "Download original CSV",
                    csv_file.read_bytes(),
                    csv_file.name,
                    "text/csv",
                    key="api-" + csv_file.name,
                )
            st.download_button(
                "Download event index", (folder / "events.jsonl").read_bytes(), "events.jsonl"
            )
        if st.button("Verify Saved Files"):
            ok = all(
                (folder / k).is_file()
                and hashlib.sha256((folder / k).read_bytes()).hexdigest() == v
                for k, v in manifest["checksums"].items()
            )
            (st.success if ok else st.error)(
                "Saved files match the teaching copy checksums."
                if ok
                else "Saved files are missing or changed."
            )


def report_sections(folder):
    report = (folder / "answer.md").read_text(encoding="utf-8")
    parts = re.split(r"(?im)^#{1,4}\s+(.+?)\s*$", report)
    sections = {k.casefold(): v.strip() for k, v in zip(parts[1::2], parts[2::2])}
    return report, sections


def morning(folder, cfg, data):
    ids = set(data.index) if data is not None else set()
    rows = paper_rows(folder, cfg, ids)
    analysis_days = db.read(folder / "settings.json")["days"]
    full = None if data is None else int((views.evidence_rows(data)["Access"] == "Full text").sum())
    views.publication_metrics(
        rows,
        cfg["edition"],
        cfg["days"],
        len(ids) if data is not None else None,
        analysis_days,
        full,
    )
    with st.container(border=True, gap="small"):
        st.markdown(TASK)
        st.subheader(":material/summarize: Research Highlights", anchor=False)
        if data is not None:
            st.caption(
                f"One Task analyzed {len(data)} papers and produced a brief, research gaps and an evidence table. We edited the highlights below."
            )
        else:
            st.caption(
                "Python filtered the Search API results by publication date and sent selected records to the Task API for a research brief."
            )
        if "preview_days" in state:
            recent = [r for r in rows if r["Window"] == "Recent"]
            st.info(
                f"{len(recent)} papers in this window. The brief and gaps cover the {len(ids)} analyzed papers from the {analysis_days}-day run."
            )

        if data is not None and len(data) == 43:
            st.markdown(
                "**Three polymer-based pouch-cell studies reported cycling without external stack pressure.**"
            )
            st.write(
                "**Energy density.** [Lan et al.](https://doi.org/10.1093/nsr/nwag511) reported **573 Wh/kg** "
                "before packaging. Their high-loading cell retained 73% after 150 cycles."
            )
            st.write(
                "**Cycle life.** [Another study](https://doi.org/10.1002/advs.76224) reported **93–95% retention after 500 cycles** "
                "at a low rate. Lithium thickness was missing, so the two designs cannot be ranked directly."
            )
            st.write(
                "**Pressure.** For 24 of 29 experimental papers, the available text gave no operating pressure. "
                "[An et al.](https://doi.org/10.1038/s41467-026-77650-6) reported 4.9 MPa during setup. "
                "Whether it was maintained during cycling remains unclear."
            )
            st.info(
                "**Recommendation for Monday** · Compare the three pouch designs at matched loading and lithium thickness. "
                "Check pressure throughout cycling before choosing a performance target.",
                icon=":material/assignment_turned_in:",
            )
            if "preview_days" in state:
                with st.expander(f"Browse {len(recent)-len(ids)} additional papers"):
                    st.dataframe(
                        pd.DataFrame([r for r in recent if not r["Analyzed"]])[
                            ["Title", "Published", "DOI"]
                        ],
                        hide_index=True,
                        width="stretch",
                    )
        elif data is not None and len(data) == 19:

            def study(author, uid):
                return f"[{author}](https://doi.org/{data.at[uid,'doi']})"

            lan = study("Lan et al.", "pap_ryu2wiy8c1qt")
            hu = study("Hu et al.", "pap_04mwg9oon0m5")
            yu = study("Yu et al.", "pap_psj1bgwg1ta7")
            zhang = study("Zhang et al.", "pap_ffpwux4bw1zb")
            an = study("An et al.", "pap_mq9kzgn4jj35")
            st.markdown(
                "**Two studies warrant a closer look before we set a battery performance target.**"
            )
            st.write(
                f"**Energy density.** {lan} reported **573 Wh/kg** in a pouch cell with a 5 µm electrolyte. "
                f"{hu} reported **521.6 Wh/kg** with a 10 µm electrolyte. Neither abstract says how thick "
                "the lithium anode was or how much pressure the cell needed during operation."
            )
            st.write(
                f"**Cycle life.** {yu} reported **90.5% capacity retention after 1,500 cycles** in a quasi-solid system. "
                f"{zhang} reported **86.8% after 1,000 cycles**. The studies used different test conditions, "
                "so these figures alone cannot tell us which design lasts longer."
            )
            st.write(
                f"**Can we stay at or below 5 MPa?** None of the 19 abstracts gives the operating pressure. "
                f"Our earlier full-text review of {an} found **4.9 MPa** for pouch cells. "
                "The methods describe setup pressure. Operating pressure during cycling remains unclear."
            )
            st.info(
                "**Recommendation for Monday** · Review the full methods in Lan and Hu first. "
                "Confirm operating pressure, lithium thickness and pouch-cell cycle life before adopting either energy-density figure as a target.",
                icon=":material/assignment_turned_in:",
            )
            st.caption(
                "Note: 120 days · 11 experimental papers and 8 reviews · Two abstracts were incomplete. "
                "The 4.9 MPa finding comes from the 90-day edition."
            )
        elif data is not None:
            st.markdown("**One pouch-cell study reported 4.9 MPa during setup.**")
            st.write(
                "An et al. reported **4.9 MPa and 93% capacity retention after 200 cycles**. "
                "The 13,000-cycle result came from coin cells with unspecified pressure."
            )
            st.write(
                "**Before setting a benchmark**, confirm the pressure was maintained during cycling. "
                "Two other studies lacked pressure data in the available text."
            )

        else:
            report, sections = report_sections(folder)
            st.text(sections.get("three takeaways") or sections.get("takeaways") or report[:1000])
        if data is None:
            st.caption(f'Saved report · {cfg["edition"]}')
        brief_examples.show(folder)
    with st.container(border=True):
        st.markdown(TASK)
        st.subheader(":material/table_chart: Study Evidence", anchor=False)
        if data is not None:
            st.caption(
                f"SciSpace extracted one CSV row per paper ({len(data)} rows). Python matched titles by source ID. "
                "Our pressure labels assess cycling at 5 MPa or less. API Inputs & Outputs has the original CSV."
            )
            views.study_evidence(data)
        else:
            st.caption(
                "Python selected recent papers from the SciSpace Search API results. "
                "The app asked the SciSpace Task API for supporting evidence and limitations for each paper and displays the saved report below."
            )
            report, sections = report_sections(folder)
            st.text(sections.get("evidence table") or report)
            for path in (folder / "artifacts").glob("*.csv"):
                st.download_button("Download " + path.name, path.read_bytes(), path.name)
        if any((folder / "artifacts").glob("*.csv")):
            brief_examples.show(folder, evidence=True)


def gaps(folder, data):
    cards = []
    if data is None:
        st.markdown(TASK)
        _, sections = report_sections(folder)
        st.caption("Use the uncertainties in this report to choose a follow-up question.")
        st.text(
            sections.get("gaps")
            or sections.get("knowledge gaps")
            or "No separate gaps section found. Check the original report in Morning Brief."
        )
    else:
        gap_map.show(data)
        st.caption(
            f"We used the Task API report on {len(data)} papers to choose three questions for the team to investigate next."
        )
        cards = {43: WIDE_GAPS, 19: EXPANDED_GAPS, 5: GAP_CARDS}[len(data)]
        # Share the six content rows across cards while letting mobile cards stack naturally.
        st.html(
            """<style>
        @media (min-width: 641px) {
            .st-key-gap-row > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {
                display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); row-gap:1rem;
            }
            .st-key-gap-row [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
            .st-key-gap-row [data-testid="stColumn"] > [data-testid="stVerticalBlock"] {
                display:grid; grid-template-rows:subgrid; grid-row:span 6; width:100%; min-width:0;
            }
        }
        </style>"""
        )
        with st.container(key="gap-row"):
            columns = st.columns(3, border=True)
        icons = {
            "Pressure": "tune",
            "Operating conditions": "tune",
            "Durability": "query_stats",
            "Materials": "science",
            "Missing data": "find_in_page",
            "Benchmark reliability": "fact_check",
            "Research opportunity": "lightbulb",
        }
        for col, (category, title, detail, action, ids) in zip(columns, cards):
            with col:
                st.markdown(TASK)
                icon = icons[category]
                st.subheader(f":material/{icon}: {category}", anchor=False)
                st.markdown("**" + title + "**")
                st.write(detail)
                st.write("**Next step** · " + action)
                with st.expander("Supporting evidence"):
                    st.caption(
                        "Python used the source IDs to pair each paper with the limitation SciSpace recorded in the evidence CSV."
                    )
                    for uid in ids:
                        title_text = data.at[uid, "title"]
                        st.write(title_text[:1].upper() + title_text[1:])
                        st.text(data.at[uid, "limitations"])
                        st.link_button("Read paper", "https://doi.org/" + data.at[uid, "doi"])
    brief_examples.show_gaps(folder, cards)


def main():
    def order(f):
        if views.saved_table(f, "expanded") is not None:
            return -db.read(f / "settings.json")["days"]
        return 1 if views.saved_table(f, "brief") is not None else 2

    folders = sorted(db.available("brief"), key=order)
    # Keep widget values when another tab temporarily hides the controls.
    for key in FILTER_KEYS:
        if key in state:
            state[key] = state[key]
    with st.sidebar:
        st.badge("Replay · Saved results", icon=":material/cloud_off:")
        folder = settings(folders)
    st.html(
        """<style>
    [data-testid="stMainBlockContainer"] {padding-top:3.75rem;padding-inline:clamp(1rem,2.2vw,3rem);}
    </style>"""
    )
    st.title(":material/science: R&D Intelligence Hub")
    if not folder:
        st.info("Missing saved results. Check replay/recordings.")
        return
    cfg = db.read(folder / "settings.json")
    st.html(
        """<style>
    .st-key-section {width:100%;}
    .st-key-section [role=radiogroup] {gap:.25rem .65rem;border-bottom:1px solid #85858544;}
    .st-key-section [role=radiogroup] label {padding:.35rem 0 .55rem;border-bottom:3px solid transparent;}
    .st-key-section [role=radiogroup] label:has(input:checked) {border-color:#14aa9b;}
    .st-key-section [role=radiogroup] label:has(input:focus-visible) {outline:2px solid #14aa9b;}
    .st-key-section [role=radiogroup] label>div:first-child {position:absolute;opacity:0;}
    .st-key-section [role=radiogroup] p {font-size:.92rem;font-weight:600;}
    </style>"""
    )
    icons = {BRIEF: "wb_sunny", GAPS: "manage_search", PAPERS: "library_books", API: "code"}
    page = st.radio(
        "Research view",
        list(icons),
        key="section",
        horizontal=True,
        label_visibility="collapsed",
        format_func=lambda p: f":material/{icons[p]}: {p}",
    )
    st.header(f":material/{icons[page]}: {page}", anchor=False)
    descriptions = {
        BRIEF: "Search finds papers, Python filters by date, and Task analyzes the evidence.",
        PAPERS: "Browse the ranked records returned by the Search API before Python selected papers for analysis.",
        API: "Follow the saved Search and Task requests from the original query to the finished report. Replaying them here uses no credits.",
    }
    if page in descriptions:
        st.caption(descriptions[page])
    if "preview_days" in state:
        if page in (GAPS, API):
            st.caption(
                f"Showing the saved {cfg['days']}-day analysis of {cfg['source_limit']} papers. The wider window applies to search results only."
            )
        cfg = dict(cfg, days=state.preview_days)
    if page == PAPERS:
        papers(paper_rows(folder, cfg, set()), folder, cfg["days"])
        return
    if page == API:
        developer(folder)
        return
    data = views.saved_table(folder, "expanded" if cfg.get("cached_search") else "brief")
    if page == GAPS:
        with st.container(gap="small"):
            gaps(folder, data)
    else:
        morning(folder, cfg, data)


def run():
    """Render the saved dashboard on each Streamlit rerun."""
    st.set_page_config(page_title="R&D Intelligence Hub", page_icon="🔬", layout="wide")
    try:
        main()
    except (ValueError, OSError, KeyError, IndexError) as exc:
        st.error(str(exc) if isinstance(exc, ValueError) else "Check the local recording.")
