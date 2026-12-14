"""Research form shared by the SciSpace app and practice mode."""
import os
from types import ModuleType, SimpleNamespace

import streamlit as st


BATTERY_TOPIC = "Solid-state lithium-metal batteries"
GENERAL_QUESTION = "What are the main findings, limitations and research gaps across these studies?"


def main(api: ModuleType | SimpleNamespace, practice: bool = False) -> None:
    """Use the same form with either a live API client or the offline simulator."""
    state = st.session_state
    if practice:
        st.badge("Practice · Offline", icon=":material/cloud_off:")
    else:
        st.badge("Live · SciSpace API", icon=":material/cloud:")
    st.title("R&D Intelligence Hub")
    if practice:
        st.caption(
            "Saved battery search · Dec 13, 2026 · Simulated Task. All buttons are offline and use zero credits."
        )
    else:
        st.caption("Search and Task are separately billed. Results stay in this browser session.")
    if not practice and not os.getenv("SCISPACE_API_KEY", "").strip():
        st.info(
            "Set SCISPACE_API_KEY in your terminal and restart Streamlit to enable live research."
        )
        return

    task = state.get("task")
    pending = task and task["status"] in ("queued", "running")
    with st.form("search"):
        st.subheader("1. Find journal articles")
        topic = st.text_input("Research topic", BATTERY_TOPIC, disabled=practice)
        days = st.selectbox("Publication window in days", [30, 90, 180, 365], index=2)
        search = st.form_submit_button(
            "Practice Search" if practice else "Run Search", disabled=bool(pending)
        )
    if search:
        # Invalidate old results before the request, even if it fails or times out.
        for key in ("result", "task", "body", "files", "limit", "question"):
            state.pop(key, None)
        if not topic.strip():
            st.warning("Enter a topic.")
            return
        state.result = api.search(topic.strip(), days)
        task = None
    if "result" not in state:
        return

    result = state.result
    papers = result["papers"]
    st.write(
        f'{result["topic"]} · {len(papers)} unique papers in the last '
        f'{result["days"]} days from {result["count"]} results'
    )
    with st.expander("Search request"):
        st.json(result["request"])
    if not papers:
        st.info("Try a longer publication window or a broader topic.")
        return
    st.dataframe(papers, hide_index=True, width="stretch")
    st.subheader("2. Analyze the evidence")
    if task is None:
        default = GENERAL_QUESTION
        if result["topic"].casefold() == BATTERY_TOPIC.casefold():
            default = "Which studies report a stack pressure of 5 MPa or less during cycling?"
        question = st.text_area("Research question", default, key="question", max_chars=1000)
        n = st.number_input(
            "Top papers to include", 1, len(papers), min(5, len(papers)), key="limit"
        )
        try:
            body = api.task_body(question.strip(), papers[:n])
        except ValueError as error:
            st.warning(str(error))
            return
        with st.expander(
            "Review the Task prompt and paper metadata"
            if practice
            else "Review the Task prompt and source excerpts"
        ):
            st.text(body["input"]["query"])
        if not st.button(
            "Practice Task" if practice else "Run Task", disabled=not question.strip()
        ):
            return
        # Submit once. Later reruns only check the ID stored in this session.
        task_id = api.submit(body)
        state.body = body
        state.files = {}
        state.task = {"id": task_id, "status": "queued"}
        st.rerun()

    st.caption(f'Task ID · {task["id"]}')
    with st.expander("Submitted Task prompt"):
        st.text(state.body["input"]["query"])
    if pending:
        st.info(f'Task {task["status"]}. Check progress without submitting another Task.')
        if st.button("Check status"):
            state.task = api.status(task["id"])
            st.rerun()
        return

    if task["status"] == "completed":
        st.subheader("Morning brief")
        output = task["runs"]["data"][0].get("output") or {}
        st.markdown(output.get("text") or "See attached files for results.")
        if output.get("citations"):
            with st.expander("Citations"):
                st.json(output["citations"])
        for item in output.get("artifacts") or []:
            uid = item["id"]
            name = item.get("name") or uid
            if uid not in state.files and st.button(f"Retrieve {name}", key="get-" + uid):
                state.files[uid] = api.download(uid)
            if uid in state.files:
                st.download_button(f"Download {name}", state.files[uid], name, key="save-" + uid)
    else:
        st.warning(f'Task status · {task["status"]}. Check the SciSpace dashboard.')
    if st.button("Clear Task and keep search results"):
        for key in ("task", "body", "files"):
            state.pop(key, None)
        st.rerun()
