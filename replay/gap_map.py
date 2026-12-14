"""Format-specific coverage of the three verified battery recordings."""
import json
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from evidence_views import evidence_rows

# An editorial crosswalk for mixed-format rows in the saved Task CSVs.
# Only count measurements explicitly attributed to that format.
POUCH_CYCLES = {"pap_ryu2wiy8c1qt", "pap_8h20lkestmzg", "pap_mq9kzgn4jj35"}
POUCH_LI = {"pap_ryu2wiy8c1qt", "pap_jke0i21e3aym", "pap_mq9kzgn4jj35"}
COIN_LI = {"pap_jke0i21e3aym", "pap_mq9kzgn4jj35"}
FIELDS = ["Cycle count", "Li thickness", "≤5 MPa", "All three"]


def coverage(data):
    """Use only checked editions. Never infer pouch values from a coin-cell test."""
    evidence = evidence_rows(data)
    experiments = evidence[evidence["Study Type"] == "Experimental"]
    groups = {"Pouch": [], "Coin": [], "Unspecified": []}
    for uid, row in experiments.iterrows():
        fmt = row["Cell format"].lower()
        formats = [name for name in ("Pouch", "Coin") if name.lower() in fmt]
        has_cycles = bool(re.search(r"\d[\d,]*\s+cycles?\b", row["Cycles"], re.I))
        has_li = bool(re.match(r"\d+(?:\.\d+)?\s*(?:um|µm|μm)", row["Lithium thickness"]))
        for name in formats or ["Unspecified"]:
            cycles = has_cycles and (name != "Pouch" or uid in POUCH_CYCLES)
            li = has_li and (
                name == "Unspecified" or uid in (POUCH_LI if name == "Pouch" else COIN_LI)
            )
            pressure = name == "Pouch" and row["≤5 MPa"] == "Meets target"
            groups[name].append(
                dict(
                    title=row["Paper"],
                    doi=row["DOI"],
                    access=row["Access"],
                    flags=[cycles, li, pressure, cycles and li and pressure],
                    values=[row["Cycles"], row["Lithium thickness"], row["Reported pressure"]],
                    limitation=row["Limitations"],
                )
            )
    return {k: v for k, v in groups.items() if v}, len(experiments)


def show(data):
    groups, n = coverage(data)
    with st.container(border=True, gap="small"):
        st.markdown(":violet-badge[Task API] :gray-badge[Python]")
        st.subheader(":material/grid_view: Evidence Gap Map", anchor=False)
        pouch = groups["Pouch"]
        count = sum(r["flags"][3] for r in pouch)
        st.markdown(
            f"**Pouch cells · {count} of {len(pouch)} papers** cover all three measures. Select a cell to see the papers behind it."
        )
        st.caption(
            f"Python groups the Task CSV by cell format for {n} experimental papers. "
            f"We excluded {len(data)-n} reviews and checked which measurements belong to each format."
        )
        payload = dict(groups=groups, fields=FIELDS, theme=st.context.theme.type)
        html = Path(__file__).with_name("gap_map.html").read_text(encoding="utf-8")
        components.html(
            html.replace("/*DATA*/", json.dumps(payload).replace("<", r"\u003c")),
            height=108 + len(groups) * 76,
            scrolling=True,
        )
        st.caption(
            "A paper can appear in both format rows. Unspecified means the CSV names neither format. "
            "All three counts papers reporting a cycle count, lithium thickness and confirmed cycling at ≤5 MPa for that format."
        )
