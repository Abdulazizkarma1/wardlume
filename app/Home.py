"""WardLume starter page."""

import os

import streamlit as st

from wardlume.api import get_scorecard

st.set_page_config(page_title="WardLume")
st.title("WardLume")
if os.getenv("WARDLUME_MOCK") == "1":
    st.caption("Synthetic country scorecard")
    st.dataframe(get_scorecard(), hide_index=True)
else:
    st.info("Launch with WARDLUME_MOCK=1 to preview the synthetic scorecard.")
