
"""Shared WardLume application layout."""

import os
import streamlit as st


def setup_page(title: str):
    st.set_page_config(
        page_title=f"{title} | WardLume",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>
        .stApp {
            background-color: #F4F7FB;
            color: #10263B;
        }

        [data-testid="stSidebar"] {
            background-color: #10263B;
        }

        [data-testid="stSidebar"] * {
            color: #E2E8F0 !important;
        }

        [data-testid="stSidebar"] a:hover {
            background-color: #164E63;
            border-radius: 8px;
        }

        .block-container {
            max-width: 1500px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        [data-testid="stMetric"] {
            background-color: white;
            border: 1px solid #DFE7EF;
            border-radius: 12px;
            padding: 20px;
        }

        [data-testid="stMetricValue"] {
            color: #0F766E;
        }

        .wardlume-hero {
            background: linear-gradient(
                120deg, #10263B, #0F766E
            );
            color: white;
            padding: 36px;
            border-radius: 16px;
            margin-bottom: 24px;
        }

        .wardlume-hero h1 {
            color: white;
            margin: 0;
            font-size: 2.5rem;
        }

        .wardlume-hero p {
            color: #D5F5F0;
            margin-top: 10px;
        }

        .wardlume-footer {
            color: #64748B;
            font-size: 0.8rem;
            padding-top: 20px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.title("WardLume")
        st.caption("HEALTHCARE INTELLIGENCE")
        st.divider()

        if os.getenv("WARDLUME_MOCK") == "1":
            st.info("Demonstration mode")

        st.caption("10Alytics Global Data Hackathon 2026")
        st.caption("SDG 12 — Responsible Consumption and Production")


def page_header(title: str, description: str):
    st.title(title)
    st.caption(description)

    if os.getenv("WARDLUME_MOCK") == "1":
        st.info(
            "Synthetic demonstration data. "
            "Not actual healthcare performance findings."
        )


def footer():
    st.divider()
    st.markdown(
        """
        <div class="wardlume-footer">
        WardLume · Healthcare Resilience &
        Sustainable Resource Intelligence<br>
        Better Care. Less Waste. Greater Resilience.
        </div>
        """,
        unsafe_allow_html=True,
    )
