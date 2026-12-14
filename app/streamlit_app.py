"""Search papers and analyze evidence with the SciSpace API."""
import requests
import streamlit as st

import scispace_api
from research_form import main


if __name__ == "__main__":
    st.set_page_config(page_title="Live research | SciSpace", page_icon="🔬", layout="wide")
    try:
        main(scispace_api)
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
        st.error(
            "Could not complete the request. Check your SciSpace dashboard before trying again."
        )
