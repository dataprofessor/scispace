"""Curated reading aids tied to the exact December CSVs. Other runs use the report."""
from datetime import timedelta
import hashlib
import json
import altair as alt
import pandas as pd
import streamlit as st

DIGESTS = {
    "wide": "346feff47905a0b41a8f72a9add70c436a4841e241a999cf9b6c0f58427400a8",
    "expanded": "f4f34ca7f9dacf54b3351da51e47b75f75c4f59153c20115a0d510068230b363",
    "brief": "8435a8645fc5468e9d056442d3d76c816aa14da24ad8259d7281026871019def",
}


def saved_table(folder, workflow):
    allowed = {DIGESTS.get(workflow)}
    if workflow == "expanded":
        allowed.add(DIGESTS["wide"])
    for path in (folder / "artifacts").glob("*.csv"):
        if hashlib.sha256(path.read_bytes()).hexdigest() in allowed:
            data = pd.read_csv(path, keep_default_na=False)
            if workflow == "expanded":
                sources = json.loads((folder / "sources.json").read_text(encoding="utf-8"))
                names = {r["ID"]: r["Title"] for r in sources}
                data = data.rename(
                    columns={"Source ID": "source_id", "Limitations": "limitations", "DOI": "doi"}
                )
                data["title"] = data.source_id.map(names).map(lambda t: t[:1].upper() + t[1:])
                data["doi"] = data.doi.str.replace("https://doi.org/", "", regex=False)
                data["Type"] = data.Type.str.lower().str.strip()
            return data.set_index("source_id")


def safe_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def publication_metrics(rows, edition, days=90, total=None, analysis_days=None, full=None):
    st.html(
        """<style>
    [class*="st-key-pubcard-"] {padding-bottom: 5px !important; gap: 4px !important;}
    [class*="st-key-pubcard-"] [data-testid="stVegaLiteChart"] {line-height: 0;}
    </style>"""
    )
    end = pd.Timestamp(edition)
    months = pd.period_range(end=end, periods=12, freq="M")
    dates = pd.to_datetime([r["Published"] for r in rows], format="%Y-%m-%d", errors="coerce")
    dated = dates <= end
    recent = dated & (dates > end - timedelta(days=days))
    analyzed = pd.Index([r["Analyzed"] for r in rows], dtype=bool).to_numpy()
    cards = [
        ("Papers Retrieved", len(rows), dates[dated].to_period("M"), months),
        (
            "Papers Within Window",
            recent.sum(),
            dates[recent].to_period("D"),
            pd.period_range(end=end, periods=days, freq="D"),
        ),
        (
            "Papers Analyzed",
            total if total is not None else "—",
            dates[dated & analyzed].to_period("M"),
            months,
        ),
    ]
    badges = [
        ":blue-badge[Search API]",
        ":gray-badge[Python · Date filter]",
        ":violet-badge[Task API]",
    ]
    descriptions = [
        "Ranked by relevance",
        f"Published in last {days} days",
        f"Saved {analysis_days or days}-day analysis.",
    ]
    if full is not None and days == analysis_days:
        abstracts = total - full
        descriptions[2] = (
            f"{full} full texts · {abstracts} abstracts"
            if total != 5
            else "3 full texts · 2 abstract-level records"
        )
    colors = ["#14aa9b", "#e62c99", "#1685ff"]
    for col, (label, total, periods, bins), badge, description, color in zip(
        st.columns(3), cards, badges, descriptions, colors
    ):
        counts = periods.value_counts().reindex(bins, fill_value=0)
        unit = "day" if isinstance(bins.freq, pd.offsets.Day) else "month"
        step = days // 15 if unit == "day" and days in (90, 120, 180, 240, 300, 360) else 1
        if step > 1:
            counts = counts.to_numpy().reshape(15, step).sum(axis=1)
            unit = f"{step} days"
        card = col.container(border=True, key="pubcard-" + str(len(label)) + "-" + label.split()[0])
        card.markdown(badge)
        if total == "—":
            card.metric(label, total)
            card.caption("See the saved report for coverage.")
            continue
        card.metric(
            label,
            int(total),
            help=f"Papers published per {unit} from {bins[0]} through {edition}. "
            "Undated papers and dates outside this range are omitted from the chart.",
        )

        card.caption(description)
        labels = []
        for i in range(0, len(bins), step):
            start = bins[i].start_time
            stop = min(end, bins[i + step - 1].end_time)
            labels.append(f"{start:%b %d, %Y} – {stop:%b %d, %Y}")
        frame = pd.DataFrame({"Published": labels, "Papers": counts.tolist()})
        hover = alt.selection_point(
            fields=["Published"], on="pointerover", clear="pointerout", empty=False
        )
        base = alt.Chart(frame).encode(x=alt.X("Published:O", sort=None, axis=None))
        curve = base.mark_area(
            color=color, fillOpacity=0.26, line={"color": color, "strokeWidth": 2}
        ).encode(
            y=alt.Y("Papers:Q", axis=None, scale=alt.Scale(domain=[0, max(1, int(max(counts)))]))
        )
        targets = (
            base.mark_rect(color=color)
            .encode(
                opacity=alt.condition(hover, alt.value(0.24), alt.value(0.001)),
                tooltip=["Published:N", "Papers:Q"],
            )
            .add_params(hover)
        )
        chart = (
            (curve + targets)
            .properties(height=62, padding={"top": 3, "bottom": 2, "left": 1, "right": 1})
            .configure_view(stroke=None)
        )
        card.altair_chart(chart, use_container_width=True, theme=None, key="spark-" + label)


def inspect(data, fields):
    with st.container(border=True):
        st.caption("Choose a study to inspect its reported measurements and limitations.")
        ids = data.index.tolist()
        slot = "paper"
        if st.session_state.get(slot) not in ids:
            st.session_state[slot] = ids[0]
        source = st.selectbox(
            "Choose a paper", ids, key=slot, format_func=lambda key: data.at[key, "title"]
        )
        row = data.loc[source]
        st.markdown("**" + row.title + "**")
        st.caption("DOI: " + row.doi)
        st.markdown("**Limitations**")
        st.warning(row.limitations)
        details = st.container()
        with details:
            for label, field in fields:
                st.markdown("**" + label + "**")
                st.write(row[field])
        link = "https://doi.org/" + row.doi
        if link.startswith("https://"):
            st.link_button("Open source online ↗", link)


def csv_buttons(all_rows, filtered, name):
    def download(label, frame, suffix, disabled=False):
        st.download_button(
            label,
            frame.map(safe_cell).to_csv(index=False).encode("utf-8-sig"),
            f"{name}-{suffix}.csv",
            "text/csv",
            icon=":material/download:",
            disabled=disabled,
            key=f"{name}-{suffix}",
        )

    with st.container(horizontal=True, gap="small"):
        noun = "Evidence" if name == "study-evidence" else "Papers"
        if len(filtered) < len(all_rows):
            download(f"Download Filtered {noun} (CSV)", filtered, "filtered", filtered.empty)
        download(f"Download All {noun} (CSV)", all_rows, "complete")


def evidence_rows(data):
    # This interpretation applies only to the three checksum-verified recordings.
    frame = data.rename(
        columns={
            "material": "Material",
            "cycles": "Cycles",
            "pressure": "Pressure",
            "meets_5MPa": "Pressure check vs 5 MPa",
        }
    ).copy()
    if "Type" not in frame:
        reviews = {"pap_fogxwzgngipc", "pap_syz5muzcja4q"}
        frame["Type"] = ["review" if uid in reviews else "experimental" for uid in frame.index]
    full = {"pap_fogxwzgngipc", "pap_syz5muzcja4q", "pap_mq9kzgn4jj35"}

    def access(row):
        if len(frame) == 5:
            if row.name == "pap_1je4ptjrffr1":
                return "Abstract + highlights"
            return "Full text" if row.name in full else "Abstract only"
        if len(frame) == 19 and row.name in {"pap_p2f5dagyg310", "pap_70peygvy7k1a"}:
            return "Partial abstract"
        return (
            "Full text" if row.limitations.startswith("Access: full text read") else "Abstract only"
        )

    def verdict(row):
        if row.Type == "review":
            return "Review"
        if len(frame) == 43:
            check = row["Pressure check vs 5 MPa"]
            if check.startswith("Meets ("):
                return "Meets target"
            if check.startswith(("Unclear", "Meets on abstract")):
                return "Unclear"
        if len(frame) == 5 and row.name == "pap_mq9kzgn4jj35":
            return "Unclear"
        return "Unknown"

    table = pd.DataFrame(
        {
            "Paper": frame.title.map(lambda t: t[:1].upper() + t[1:]),
            "Study Type": frame.Type.str.capitalize(),
            "Material": frame.Material,
            "Stack Pressure": frame.Pressure,
            "≤5 MPa": frame.apply(verdict, axis=1),
            "Cycles": frame.Cycles,
            "Access": frame.apply(access, axis=1),
            "DOI": frame.doi,
            "Original API assessment": frame["Pressure check vs 5 MPa"],
            "Limitations": frame.limitations,
        }
    )
    table["Source ID"] = frame.index
    table["Reported pressure"] = frame.Pressure
    table["Cell format"] = frame["format" if len(frame) == 5 else "Format"]
    table["Lithium thickness"] = frame[
        "lithium_thickness" if len(frame) == 5 else "Lithium thickness"
    ]
    table["Evidence"] = frame[
        "reported_values" if len(frame) == 5 else "Reported values / evidence"
    ]
    # Keep the reported text in the inspector and make long pressure claims readable in the table.
    table.loc[table["≤5 MPa"] == "Meets target", "Stack Pressure"] = "No external pressure"
    if len(frame) in (5, 43):
        table.loc["pap_mq9kzgn4jj35", "Stack Pressure"] = "4.9 MPa at setup"
    if len(frame) == 43:
        table.loc["pap_uotrobf6trho", "Stack Pressure"] = "~0.5 MPa claimed"
    order = ["Meets target", "Exceeds target", "Unclear", "Unknown", "Review"]
    return table.sort_values(
        "≤5 MPa", key=lambda col: col.map(dict(zip(order, range(len(order))))), kind="stable"
    )


def study_evidence(data):
    table = evidence_rows(data)
    scope = st.radio(
        "Study type", ["All papers", "Experimental", "Review"], key="study_scope", horizontal=True
    )
    selected = table if scope == "All papers" else table[table["Study Type"] == scope]
    st.caption(
        f"{len(selected)} of {len(table)} papers · Source Access shows what SciSpace read. Unclear means a claim needs verification. Unknown means no usable pressure was reported."
    )
    badges = {
        "≤5 MPa": (
            148,
            {
                "Meets target": "#10b981",
                "Exceeds target": "#ef4444",
                "Unclear": "#f59e0b",
                "Unknown": "#94a3b8",
                "Review": "#3b82f6",
            },
            "Unclear means the reported pressure needs verification. Unknown means the available text lacks a usable value. Reviews are listed separately.",
        ),
        "Study Type": (
            145,
            {"Experimental": "#7c3aed", "Review": "#3b82f6"},
            "Experimental studies report original results. Reviews summarize earlier studies.",
        ),
        "Access": (
            185,
            {
                "Full text": "#0f766e",
                "Abstract only": "#64748b",
                "Partial abstract": "#b45309",
                "Abstract + highlights": "#0369a1",
            },
            "Which parts of the paper SciSpace used for this analysis.",
        ),
    }
    shown = selected[
        ["Paper", "≤5 MPa", "Study Type", "Access", "Material", "Stack Pressure", "Cycles"]
    ].copy()
    config = {"Paper": st.column_config.TextColumn(width=315)}
    labels = {"≤5 MPa": "Pressure ≤5 MPa", "Access": "Source Access"}
    # Only the display copy needs lists for badges. CSV exports keep plain text.
    for column, (width, colors, description) in badges.items():
        shown[column] = shown[column].map(lambda value: [value])
        config[column] = st.column_config.MultiselectColumn(
            label=labels.get(column, column),
            width=width,
            options=list(colors),
            color=list(colors.values()),
            help=description,
        )
    st.dataframe(shown, hide_index=True, width="stretch", column_config=config)
    if "pap_mq9kzgn4jj35" in selected.index and len(table) == 5:
        st.caption(
            "The original Task marked An et al. as a match. We show Unclear because the 4.9 MPa setup pressure was not confirmed during cycling."
        )
    csv_buttons(table, selected, "study-evidence")
    with st.expander("Examine Study Evidence", icon=":material/article:"):
        fields = [
            ("Original API assessment", "Pressure check vs 5 MPa"),
            ("Reported pressure", "Pressure"),
            ("Cell format", "Format"),
            ("Lithium thickness", "Lithium thickness"),
            ("Cycling", "Cycles"),
            ("Evidence", "Reported values / evidence"),
        ]
        if len(data) == 5:
            fields = [
                ("Original API assessment", "meets_5MPa"),
                ("Reported pressure", "pressure"),
                ("Cell format", "format"),
                ("Lithium thickness", "lithium_thickness"),
                ("Cycling", "cycles"),
                ("Other reported values", "reported_values"),
                ("Source coverage", "evidence"),
            ]
        inspect(data.loc[selected.index], fields)
